import requests
from bs4 import BeautifulSoup
from urllib.parse import urljoin, urlparse
import time
import random

SEED_URLS = [
    "https://quotes.toscrape.com/",
    "https://books.toscrape.com/",
    "https://www.aljazeera.net/",
    "https://www.bbc.com/arabic",
    "https://www.skynewsarabia.com/",
    "https://www.youm7.com/",
    "https://www.alarabiya.net/",
]


def crawl_links():
    crawled_urls = set()
    urls_to_crawl = SEED_URLS.copy()

    with open('links.txt', 'w', encoding='utf-8') as f:
        while urls_to_crawl and len(crawled_urls) < 2000:
            url = urls_to_crawl.pop(0)

            if url in crawled_urls:
                continue

            print(f"[{len(crawled_urls)}/2000] {url}")

            try:
                headers = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'}
                response = requests.get(url, timeout=15, headers=headers)

                if response.status_code == 404:
                    print(f"  skipped: page not found (404)")
                    continue

                response.raise_for_status()
                html_content = response.text

                f.write(url + '\n')
                f.flush()

                soup = BeautifulSoup(html_content, 'html.parser')
                for link in soup.find_all('a', href=True):
                    full_url = urljoin(url, link['href'])
                    # مش بيخرج برا الموقع
                    if (urlparse(full_url).netloc == urlparse(url).netloc
                            and full_url not in crawled_urls
                            and len(urls_to_crawl) + len(crawled_urls) < 3000):
                        urls_to_crawl.append(full_url)

                crawled_urls.add(url)

                wait_time = random.uniform(0.3, 0.8)
                time.sleep(wait_time)

            except Exception as e:
                print(f"  error: {e}")
                continue

            if len(crawled_urls) % 100 == 0:
                print(f"--- collected {len(crawled_urls)} links so far ---")

    print(f"\nDone! {len(crawled_urls)} links saved to links.txt")


if __name__ == "__main__":
    crawl_links()