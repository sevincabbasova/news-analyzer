import sqlite3

conn = sqlite3.connect("news.db")
cursor = conn.cursor()

tables = ["rss_news", "scraped_articles", "articles"]

for table in tables:
    cursor.execute(f"SELECT COUNT(*) FROM {table}")
    count = cursor.fetchone()[0]

    print(f"{table}: {count} qeyd")

conn.close()