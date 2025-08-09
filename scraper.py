# scraper.py
import csv, time
from urllib.parse import urljoin
import requests
from bs4 import BeautifulSoup

BASE = "https://books.toscrape.com/"
HEADERS = {"User-Agent": "Week2Scraper/1.0 (+https://example.com)"}

def extract_book(card, page_url):
    title = card.h3.a.get('title', '').strip()
    price = card.select_one('p.price_color').get_text(strip=True)
    rating = [c for c in card.p['class'] if c != 'star-rating'][0]
    link = urljoin(page_url, card.h3.a['href'])
    stock = card.select_one('p.instock.availability').get_text(strip=True)
    return {"title": title, "price": price, "rating": rating, "availability": stock, "url": link}

def main(max_pages=5, delay=1.0):
    import os, json
    os.makedirs("data", exist_ok=True)

    rows, page_url = [], urljoin(BASE, "catalogue/page-1.html")
    s = requests.Session(); s.headers.update(HEADERS)

    for _ in range(max_pages):
        r = s.get(page_url, timeout=20); r.raise_for_status()
        soup = BeautifulSoup(r.text, "html.parser")
        for card in soup.select("article.product_pod"):
            rows.append(extract_book(card, page_url))
        nxt = soup.select_one("li.next > a")
        if not nxt: break
        page_url = urljoin(page_url, nxt['href'])
        time.sleep(delay)

    # save
    with open("data/books.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=rows[0].keys()); w.writeheader(); w.writerows(rows)
    with open("data/books.json", "w", encoding="utf-8") as f:
        import json; json.dump(rows, f, ensure_ascii=False, indent=2)

if __name__ == "__main__":
    main()
