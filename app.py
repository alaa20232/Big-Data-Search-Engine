from flask import Flask, render_template, request, jsonify
import json
import requests
from bs4 import BeautifulSoup
import difflib
import re

app = Flask(__name__)

# =========================
# LOAD INVERTED INDEXmml..,,,
# =========================

with open("inverted_index.json", "r", encoding="utf-8") as f:
    database = json.load(f)

print(f"Loaded {len(database)} words")


# =========================
# LOAD CONTENT
# =========================

with open("content.json", "r", encoding="utf-8") as f:
    content_db = json.load(f)

print(f"Loaded {len(content_db)} pages")


# =========================
# PAGE CACHE
# =========================

page_cache = {}


# =========================
# EXACT WORD MATCH
# =========================

def exact_word_match(sentence, query):
    if " " not in query:
        words = re.split(r'[\s،,\.!?؟:؛;()\[\]]+', sentence.lower())
        return query in words
    else:
        return query in sentence.lower()


# =========================
# SEARCH ENGINE
# =========================

def search_engine(query):

    if not query:
        return []

    words = query.lower().split()
    word_urls_list = []

    for search_word in words:

        current_word_urls = {}

        for db_word, urls in database.items():

            if search_word == db_word:

                for url, freq in urls.items():

                    if url not in current_word_urls:
                        current_word_urls[url] = 0

                    current_word_urls[url] += freq

        word_urls_list.append(current_word_urls)

    if not word_urls_list:
        return []

    if not word_urls_list[0]:
        return []

    common_urls = set(word_urls_list[0].keys())

    for current_urls in word_urls_list[1:]:
        common_urls = common_urls.intersection(set(current_urls.keys()))

    results = []

    for url in common_urls:

        score = sum(
            d.get(url, 0)
            for d in word_urls_list
        )

        results.append({
            "url": url,
            "score": score
        })

    results = sorted(
        results,
        key=lambda x: x["score"],
        reverse=True
    )

    return results


# =========================
# HOME
# =========================

@app.route("/")
def home():
    return render_template("index.html")


# =========================
# SEARCH API
# =========================

@app.route("/search")
def search():

    query = request.args.get("q", "")
    results = search_engine(query)

    suggestion = None

    if not results and query:

        matches = difflib.get_close_matches(
            query,
            database.keys(),
            n=1
        )

        if matches:
            suggestion = matches[0]

    return jsonify({
        "results": results,
        "suggestion": suggestion
    })


# =========================
# AUTOCOMPLETE
# =========================

@app.route("/suggest")
def suggest():

    q = request.args.get("q", "").lower()

    suggestions = [
        w for w in database.keys()
        if w.startswith(q)
    ]

    return jsonify(suggestions[:5])


# =========================
# STATS
# =========================

@app.route("/stats")
def stats():
    total_words = len(database)
    total_pages = len(content_db)
    return jsonify({
        "words": total_words,
        "pages": total_pages,
        "links": 2000,
        "speed": 8

    })


# =========================
# VIEW PAGE
# =========================

@app.route("/view")
def view():

    url = request.args.get("url")
    query = request.args.get("q", "")

    content = ""

    try:
        headers = {
            "User-Agent": "Mozilla/5.0"
        }

        page = requests.get(
            url,
            headers=headers,
            timeout=5
        )

        soup = BeautifulSoup(page.text, "html.parser")

        for tag in soup(["script", "style"]):
            tag.decompose()

        content = soup.get_text()

    except:
        content = "Error loading page"

    return render_template(
        "view.html",
        content=content,
        query=query
    )


# =========================
# SNIPPET PAGE
# =========================

@app.route("/snippet")
def snippet():
    return render_template("snippet.html")


# =========================
# SNIPPET DATA
# =========================

@app.route("/snippet-data")
def snippet_data():

    url = request.args.get("url", "")
    query = request.args.get("q", "").lower()

    sentences = []
    try:
        if url in page_cache:
            text = page_cache[url]
        else:
            headers = {"User-Agent": "Mozilla/5.0"}
            page = requests.get(url, headers=headers, timeout=5)
            soup = BeautifulSoup(page.text, "html.parser")
            for tag in soup(["script", "style"]):
                tag.decompose()
            text = soup.get_text(separator=" ")
            page_cache[url] = text

        sentences = re.split(r'(?<=[.!?؟])\s+', text)
        sentences = [s.strip() for s in sentences if s.strip()]
    except:
        sentences = []

    matched = [
        s for s in sentences
        if exact_word_match(s, query)
    ]

    return jsonify({
        "sentences": matched
    })


# =========================
# RUN
# =========================

if __name__ == "__main__":
    app.run(debug=True, port=5000)