from flask import Flask, render_template, request
import json
import os
from datetime import datetime
from summarizer import summarize_article

app = Flask(__name__)

HISTORY_FILE = "history.json"

def load_history():
    if not os.path.exists(HISTORY_FILE):
        return []
    with open(HISTORY_FILE, "r", encoding="utf-8") as f:
        try:
            return json.load(f)
        except json.JSONDecodeError:
            return []

def save_to_history(article, summary, word_count, readability):
    history = load_history()
    history_entry = {
        "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "article_preview": article[:200],
        "summary": summary,
        "word_count": word_count,
        "readability": readability
    }
    history.insert(0, history_entry)
    with open(HISTORY_FILE, "w", encoding="utf-8") as f:
        json.dump(history, f, indent=2, ensure_ascii=False)

@app.route("/", methods=["GET", "POST"])
def index():
    summary = None
    word_count = None
    readability = None
    article_text = ""
    history = load_history()

    if request.method == "POST":
        article_text = request.form.get("article", "")
        if article_text.strip():
            summary, word_count, readability = summarize_article(article_text)
            save_to_history(article_text, summary, word_count, readability)

    return render_template(
        "index.html",
        article_text=article_text,
        summary=summary,
        word_count=word_count,
        readability=readability,
        history=history
    )

if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=True)
