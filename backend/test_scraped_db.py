
import sqlite3

from db import init_db, get_rss_news
from scraper import get_full_article

# Bazanı başladırıq
init_db()

# Bazadan 20 xəbər götürürük
news_list = get_rss_news(limit=20)

# Bazadakı xəbərləri göstəririk
for news in news_list:
    print("Mənbə:", news["source"])
    print("Başlıq:", news["title"])
    print("URL:", news["url"])
    print("-" * 50)

# Milli.az xəbərini tapırıq
if news_list:
    selected_news = next(
        (news for news in news_list if news["source"] == "Milli.az"),
        None
    )

    if selected_news:
        url = selected_news["url"]
        source = selected_news["source"]

        print("\nTest edilən sayt:", source)
        print("Seçilmiş URL:", url)

        # Əvvəlki məqalə mətnini bazadan silirik
        conn = sqlite3.connect("news.db")
        conn.execute(
            "DELETE FROM scraped_articles WHERE url = ?",
            (url,)
        )
        conn.commit()
        conn.close()

        # Birinci sorğu: saytdan yenidən çəkirik
        article = get_full_article(url, source)

        print("\nXəbərin tam mətni:")
        print(article["body"])

        print(
            "\nBirinci sorğu — bazadan götürülüb:",
            article["from_database"]
        )

        # İkinci sorğu: bazadakı mətni götürürük
        article2 = get_full_article(url, source)

        print(
            "\nİkinci sorğu — bazadan götürülüb:",
            article2["from_database"]
        )

    else:
        print("\nMilli.az xəbəri tapılmadı.")

else:
    print("Bazadan xəbər tapılmadı.")



