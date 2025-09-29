import os
from pathlib import Path
from flask import Flask, render_template, request, send_from_directory, jsonify
from app.main import generate_answer
from rag.ingest import run_rag
from app.descriptive import load_data, run_descriptive
import json

app = Flask(__name__)
base = Path(__file__).resolve().parent
df = load_data(base / "data" / "delivery_data.csv")
_stats_cache = run_descriptive(df)

# ホーム画面
@app.route("/")
def top_page():
    return render_template("top.html")

# 分娩データ集計と傾向を見るページ
@app.route("/llm", methods=["GET"])
def llm_page():
    return render_template("llm.html")

@app.get("/api/stats")
def stats_api():
    return jsonify(_stats_cache)

@app.route("/api/llm", methods=["GET"])
def llm_api():
    try:
        answer = generate_answer()
        return jsonify({"answer": answer})
    except Exception as e:
        app.logger.exception("generate_answer failed")
        return jsonify({"error": str(e)}), 500

# 「文献を読む」の画面
@app.route("/rag")
def rag_page():
    return render_template("rag.html")

@app.route("/api/rag", methods=["POST"])
def api_rag():
    try:
        data  = request.get_json(force=True) or {}
        query = (data.get("query") or "").strip()
        if not query:
            return jsonify({"error": "質問を入力してください"}), 400
        result = run_rag(query)

        if isinstance(result, str):
            try:
                obj = json.loads(result)
                if isinstance(obj, dict):
                    result = obj.get("answer") or obj.get("text") or result
            except Exception:
                pass
        elif isinstance(result, dict):
            result = result.get("answer") or result.get("text") or str(result)
        
        if not result:
            return jsonify({"error": "回答を生成できませんでした"}), 500

        return jsonify({"answer": str(result)}), 200
    except Exception as e:
        app.logger.exception("RAG failed")
        return jsonify({"error": str(e)}), 500
    

@app.route("/guide")
def guide():
    return render_template("guide.html")

@app.get("/healthz")
def healthz():
    return {"status": "ok"}, 200

if __name__ == "__main__":
    app.run(debug=True, host="127.0.0.1", port=5000)