import sqlite3
from db import DB_NAME

with sqlite3.connect(DB_NAME) as conn:
    rows = conn.execute("""
        SELECT id, source, title
        FROM rss_news
        ORDER BY id DESC
        LIMIT 5
    """).fetchall()

    for row in rows:
        print(row)