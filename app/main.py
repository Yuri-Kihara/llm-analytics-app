import os
import json
from dotenv import load_dotenv
from langchain_openai import ChatOpenAI
from langchain.prompts import PromptTemplate
from langchain.schema import SystemMessage, HumanMessage
from pathlib import Path

OPENAI_API_KEY = os.environ["OPENAI_API_KEY"]

BASE = Path(__file__).resolve().parents[1]
OUT = BASE / "outputs"

# JSONで解析結果を受け取り
def load_analysis_outputs():
    desc_path = OUT / "descriptive.json"
    stats_path = OUT / "stats.json"
    desc = json.loads(desc_path.read_text())
    stats = json.loads(stats_path.read_text())
    return desc, stats


# LLMに渡すプロンプト
template = """
以下の分娩データの解析結果を元に、母集団の傾向と出血の関連因子を提示し、わかりやすく300字程度で解説してください。
「関連がある」「影響する」などの直接的な表現は避け、「示唆された」など婉曲表現を用いてください。
わからない場合には、無理に答えようとせずに「データ不足のため詳細不明」と返答してください。
分娩データの解析結果
【記述統計】：{desc}
【単回帰・重回帰分析】：{regression}
""".strip()

prompt = PromptTemplate(
    input_variables = ["desc", "regression"],
    template = template,
)

# JSONを読み込んで、プロンプトを組み立てる
def generate_answer() -> str:
    desc, stats = load_analysis_outputs()
    message = prompt.format (
        desc=json.dumps(desc, ensure_ascii=False),
        regression=json.dumps(stats, ensure_ascii=False)
    )

    llm = ChatOpenAI(model="gpt-4o-mini", temperature=0, api_key=OPENAI_API_KEY)
    messages = [
        SystemMessage(content="あなたは優秀な産科医療データの解析結果から解釈をするアシスタントです。300字程度でデータから読み取れる傾向をまとめてください"),
        HumanMessage(content=message),
     ]
    result = llm.invoke(messages)
    return result.content


if __name__ == "__main__":
    print(generate_answer())