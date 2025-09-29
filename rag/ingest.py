import os
import threading
from langchain_community.document_loaders import PyPDFLoader
from langchain.text_splitter import CharacterTextSplitter
from langchain_openai import OpenAIEmbeddings
from langchain_openai import ChatOpenAI
from langchain.prompts import PromptTemplate
from langchain_chroma import Chroma
from chromadb import PersistentClient
from chromadb.config import Settings
from pathlib import Path


os.environ["ANONYMIZED_TELEMETRY"] = "false"

OPENAI_API_KEY = os.environ["OPENAI_API_KEY"]

BASE = Path(__file__).resolve().parent
DATA = BASE / "PPH_research"

CHROMA_DIR = os.getenv("CHROMA_DIR", "/tmp/chroma")
COLLECTION_NAME = "pph"

pdf_paths = list(DATA.glob("*.pdf"))

docs = []
for p in pdf_paths:
    pages = PyPDFLoader(str(p)).load()
    docs.extend(pages)

text_splitter = CharacterTextSplitter(
    chunk_size=1000,
    chunk_overlap=200,
    separator="\n"
)
splitted_pages = text_splitter.split_documents(docs)

# プロンプト
template = """
あなたは産科領域の研究アシスタントです。
以下の質問に対して、取得した学術文献をもとに、日本語で回答してください。
【文献内容】：\n{context}
【質問】：\n{question}
【指示】：\n
・複数の文献を要約してください。
・抜粋した箇所の最後に出典を明記してください。出典は(筆頭著者名, (出版年))を原語で記載してください。
・最低でも2つ以上の論文から抽出してください。
・参照できる症例があれば出典を明記して、提示してください。
・参照した論文はまとめて、APAスタイルで回答とは別に記載してください。
・回答は300~400字程度にしてください。
"""

qa_prompt = PromptTemplate(
    input_variables=["context", "question"],
    template=template,
)

_lock = threading.Lock()
_chain = None

def build_chain():
    embeddings = OpenAIEmbeddings(api_key=OPENAI_API_KEY)
    os.makedirs(CHROMA_DIR, exist_ok=True)
    client = PersistentClient(
    path=CHROMA_DIR, 
    settings=Settings(anonymized_telemetry=False),
    )

    db = Chroma(
        client=client,
        embedding_function=embeddings, 
        persist_directory=CHROMA_DIR,
        collection_name=COLLECTION_NAME
    )
    try:
        if db._collection.count() == 0:
            db.add_documents(splitted_pages)
            db.persist()
    except Exception:
        pass


    retriever = db.as_retriever(search_kwargs={"k": 8})


    llm = ChatOpenAI(model="gpt-4o-mini", temperature=0, api_key=OPENAI_API_KEY)
    from langchain.chains import RetrievalQA
    chain = RetrievalQA.from_chain_type(
        llm=llm,
        chain_type="stuff",
        retriever=retriever,
        chain_type_kwargs={"prompt": qa_prompt},
        return_source_documents=True
    )
    return chain

def get_chain():
    global _chain
    if _chain is None:
        with _lock:
            if _chain is None:
                _chain = build_chain()
    return _chain


def run_rag(query: str):
    chain = get_chain()
    out = chain.invoke({"query": query})
    answer = out.get("result") or out.get("output_text") or ""
    return {"answer": answer}

if __name__ == "__main__":
    demo_q = "周産期のリスク因子や関連因子について、日本語で教えてください"
    print(run_rag(demo_q)["answer"])