import time
import requests
from bs4 import BeautifulSoup
import database

BASE_URL = "https://quotes.toscrape.com"
HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/120.0.0.0 Safari/537.36"
    )
}
MAX_RETRIES = 3
REQUEST_DELAY = 1  # seconds


def fetch_page(url: str) -> str | None:
    """Fetch a page with retry logic. Returns HTML text or None on failure."""
    for attempt in range(1, MAX_RETRIES + 1):
        try:
            resp = requests.get(url, headers=HEADERS, timeout=10)
            resp.raise_for_status()
            return resp.text
        except requests.RequestException as e:
            print(f"  [WARNING] Attempt {attempt}/{MAX_RETRIES} failed for {url}: {e}")
            if attempt < MAX_RETRIES:
                time.sleep(2)  # wait a bit longer between retries
    print(f"  [WARNING] Skipping {url} after {MAX_RETRIES} failed attempts.")
    return None


def parse_quotes(html: str) -> list[dict]:
    """Parse quote divs from HTML and return a list of quote dicts."""
    soup = BeautifulSoup(html, "html.parser")
    quotes = []
    for div in soup.select("div.quote"):
        text_el = div.select_one("span.text")
        author_el = div.select_one("small.author")
        tag_els = div.select("a.tag")

        text = text_el.get_text(strip=True) if text_el else ""
        author = author_el.get_text(strip=True) if author_el else ""
        tags = ",".join(tag.get_text(strip=True) for tag in tag_els)

        quotes.append({"text": text, "author": author, "tags": tags})
    return quotes


def get_next_page_url(soup: BeautifulSoup) -> str | None:
    """Extract the next page URL, or None if there is no next page."""
    next_el = soup.select_one("li.next > a")
    if next_el and next_el.get("href"):
        return BASE_URL + next_el["href"]
    return None


def crawl():
    """Main crawl entry point. Scrapes all pages and saves to DB."""
    database.init_db()
    url = BASE_URL
    page_num = 1

    while url:
        print(f"Crawling page {page_num}: {url}")
        html = fetch_page(url)
        if html is None:
            # Build next URL manually to skip the failed page
            next_page_num = page_num + 1
            url = f"{BASE_URL}/page/{next_page_num}/"
            page_num += 1
            time.sleep(REQUEST_DELAY)
            continue

        quotes = parse_quotes(html)
        print(f"  Found {len(quotes)} quotes on page {page_num}")
        database.save_quotes(quotes)

        # Determine next URL
        soup = BeautifulSoup(html, "html.parser")
        url = get_next_page_url(soup)
        page_num += 1

        if url:
            time.sleep(REQUEST_DELAY)

    print(f"Crawl completed. Total pages crawled: {page_num - 1}")


if __name__ == "__main__":
    crawl()