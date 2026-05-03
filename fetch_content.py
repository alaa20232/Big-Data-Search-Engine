import json
import requests
from bs4 import BeautifulSoup
import re

with open("inverted_index.json", "r", encoding="utf-8") as f:
    index = json.load(f)

# جمع كل الـ URLs
all_urls = set()
for word, urls in index.items():
    for url in urls:
        all_urls.add(url)

print(f"عدد الصفحات: {len(all_urls)}")

content = {}

for i, url in enumerate(all_urls):
    try:
        print(f"بيجيب: {i+1}/{len(all_urls)} - {url}")
        resp = requests.get(url, timeout=10, headers={"User-Agent": "Mozilla/5.0"})
        soup = BeautifulSoup(resp.text, "html.parser")

        for tag in soup(["script", "style", "nav", "footer", "header"]):
            tag.decompose()

        # جيب كل الـ paragraphs والـ text elements
        sentences = []
        for tag in soup.find_all(["p", "li", "h1", "h2", "h3", "td"]):
            text = tag.get_text(strip=True)
            # قسّم على النقطة
            parts = re.split(r'(?<=[.!?])\s+', text)
            for part in parts:
                part = part.strip()
                if len(part) > 30:  # جملة معقولة
                    sentences.append(part)

        content[url] = sentences

    except Exception as e:
        print(f"فشل: {url} - {e}")
        content[url] = []

with open("content.json", "w", encoding="utf-8") as f:
    json.dump(content, f, ensure_ascii=False, indent=2)

print("خلص! اتحفظ في content.json ✅")