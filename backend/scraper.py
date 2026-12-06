
import trafilatura
from bs4 import BeautifulSoup

from db import (
    get_scraped_article,
    save_scraped_article,
)

def get_article_text(html):
    """HTML kodundan məqalənin əsas mətnini çıxarır."""

    body = trafilatura.extract(html)

    if not body:
        raise ValueError("Məqalənin mətni tapılmadı.")

    return body




def get_full_article(url: str, source: str) -> dict:
    """Xəbərin mətnini və şəklini bazadan və ya saytdan əldə edir."""

    # 1. Əvvəlcə SQLite bazasını yoxlayırıq
    saved_article = get_scraped_article(url)

    if saved_article:
        return {
            "url": url,
            "body": saved_article["body"],
            "image_url": saved_article["image_url"],
            "from_database": True,
        }

    # 2. Xəbər bazada yoxdursa, səhifəni yükləyirik
    downloaded = trafilatura.fetch_url(url)

    if not downloaded:
        raise ValueError("Xəbər səhifəsi yüklənmədi.")

    # 3. HTML-dən tam mətni çıxarırıq
    body = get_article_text(downloaded)

    # 4. HTML-dən şəkil linkini çıxarırıq
    image_url = get_article_image(downloaded)

    # 5. Mətn və şəkil linkini SQLite-da saxlayırıq
    save_scraped_article(url, body, image_url)

    return {
        "url": url,
        "body": body,
        "image_url": image_url,
        "from_database": False,
    }

def get_article_image(html: str) -> str | None:
    soup = BeautifulSoup(html, "html.parser")

    image = soup.find(
        "meta",
        property="og:image"
    )

    if image:
        return image.get("content")

    return None



















