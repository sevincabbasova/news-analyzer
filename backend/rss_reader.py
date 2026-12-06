
import feedparser
import requests

from db import init_db, save_rss_news
from vector_db import add_news


rss_feeds = {
    "BBC": "https://feeds.bbci.co.uk/news/rss.xml",
    "Oxu.az": "https://oxu.az/feed",
    "AZƏRTAC": "http://azertag.az/rss?v=1/",
    "Milli.az": "http://news.milli.az/rss/",
     # Yeni mənbələr
    "Publika.az": "https://publika.az/rss",
    "SİA": "https://sia.az/feed.php",
    "AzerNews": "https://www.azernews.az/feed.php",
    "Day.az": "http://news.day.az/rss/all.rss",
    "AzadlıqRadiosu": "https://www.azadliq.org/api/z_-jql-vomx-tpevyrqi",
    "Yeni Sabah": "https://yenisabah.az/rss/latest-posts",
}


def read_rss(rss_content: bytes) -> list[dict]:
    feed = feedparser.parse(rss_content)
    articles = []

    for entry in feed.entries:
        article = {
            "title": entry.get("title", ""),
            "url": entry.get("link", ""),
            "published": entry.get("published", ""),
            "summary": entry.get("summary", ""),
        }
        articles.append(article)
    return articles


def main():
    init_db()

    for source, rss_url in rss_feeds.items():
        try:
            response = requests.get(
                rss_url,
                timeout=15,
                headers={"User-Agent": "Mozilla/5.0"},
            )
            response.raise_for_status()

            articles = read_rss(response.content)

            print(f"\nMənbə: {source}")
            print("HTTP status:", response.status_code)

            saved_count = 0

            for article in articles:
                if not article["url"] or not article["title"]:
                    continue

                # Xəbəri SQLite-ə yazırıq və ID-sini əldə edirik
                news_id = save_rss_news(
                    url=article["url"],
                    source=source,
                    title=article["title"],
                    summary=article["summary"],
                    published=article["published"],
                )

                # Başlıq və xülasədən embedding yaradıb ChromaDB-yə yazırıq
                add_news(
                    news_id=news_id,
                    title=article["title"],
                    summary=article["summary"],
                    url=article["url"],
                )

                saved_count += 1

            print(
                f"{source}: {len(articles)} RSS xəbəri oxundu; "
                f"{saved_count} xəbər SQLite və ChromaDB-yə göndərildi."
            )

        except requests.RequestException as error:
            print(f"{source} RSS xətası:", error)


if __name__ == "__main__":
    main()