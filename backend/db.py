
import sqlite3

DB_NAME = "news.db"


def init_db():
    with sqlite3.connect(DB_NAME) as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS articles (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                url TEXT UNIQUE,
                source TEXT,
                title TEXT,
                body TEXT,
                published TEXT,
                scraped_at TEXT DEFAULT CURRENT_TIMESTAMP
            )
        """)

        conn.execute("""
            CREATE TABLE IF NOT EXISTS rss_news (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                url TEXT UNIQUE NOT NULL,
                source TEXT,
                title TEXT NOT NULL,
                summary TEXT,
                published TEXT,
                image_url TEXT
            )
        """)

        conn.execute("""
            CREATE TABLE IF NOT EXISTS scraped_articles (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                url TEXT UNIQUE NOT NULL,
                body TEXT NOT NULL,
                image_url TEXT,
                scraped_at TEXT DEFAULT CURRENT_TIMESTAMP
            )
        """)
        try:
            conn.execute("""
                ALTER TABLE scraped_articles
                ADD COLUMN image_url TEXT
            """)
        except sqlite3.OperationalError:
            pass

def save_rss_news(
    url: str,
    source: str,
    title: str,
    summary: str = "",
    published: str = "",
    image_url: str = "",
):
    with sqlite3.connect(DB_NAME) as conn:
        conn.execute(
            """
            INSERT OR IGNORE INTO rss_news
                (url, source, title, summary, published, image_url)
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (url, source, title, summary, published, image_url),
        )

        row = conn.execute(
            "SELECT id FROM rss_news WHERE url = ?",
            (url,),
        ).fetchone()

        return row[0]


def add_summary_column():
    with sqlite3.connect(DB_NAME) as conn:
        columns = conn.execute("PRAGMA table_info(articles)").fetchall()
        column_names = [column[1] for column in columns]

        if "summary" not in column_names:
            conn.execute("ALTER table articles ADD COLUMN summary TEXT")


def add_image_url_column():
    with sqlite3.connect(DB_NAME) as conn:
        columns = conn.execute(
            "PRAGMA table_info(articles)"
        ).fetchall()

        column_names = [column[1] for column in columns]

        if "image_url" not in column_names:
            conn.execute(
                "ALTER TABLE articles ADD COLUMN image_url TEXT"
            )


def save_article(
    url: str,
    source: str,
    title: str,
    body: str,
    published: str,
    summary: str = "",
):



    with sqlite3.connect(DB_NAME) as conn:
        conn.execute(
            """
            INSERT OR IGNORE INTO articles
                (url, source, title, body, published, summary)
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (url, source, title, body, published, summary),
        )


def search_articles(query: str, limit: int = 5) -> list[dict]:
    with sqlite3.connect(DB_NAME) as conn:
        conn.row_factory = sqlite3.Row

        rows = conn.execute(
            """
            SELECT title, url, source, body, published
            FROM articles
            WHERE title LIKE ? OR body LIKE ?
            LIMIT ?
            """,
            (f"%{query}%", f"%{query}%", limit),
        ).fetchall()

        return [dict(row) for row in rows]

def get_all_articles(limit: int = 50) -> list[dict]:
    with sqlite3.connect(DB_NAME) as conn:
        conn.row_factory = sqlite3.Row

        rows = conn.execute(
            """
            SELECT id, title, source, url, published, summary
            FROM articles
            ORDER BY id DESC
            LIMIT ?
            """,
            (limit,),
        ).fetchall()

        return [dict(row) for row in rows]


def get_article_by_id(news_id: int) -> dict | None:
    with sqlite3.connect(DB_NAME) as conn:
        conn.row_factory = sqlite3.Row

        row = conn.execute(
            """
            SELECT id, title, source, url, published, summary, body
            FROM articles
            WHERE id = ?
            """,
            (news_id,),
        ).fetchone()

        return dict(row) if row else None






def count_articles() -> int:
    with sqlite3.connect(DB_NAME) as conn:
        result = conn.execute(
            "SELECT COUNT(*) FROM articles"
        ).fetchone()

        return result[0]
        
        

if __name__ == "__main__":
    init_db()
    add_summary_column()
    add_image_url_column()

    with sqlite3.connect(DB_NAME) as conn:
        columns = conn.execute(
            "PRAGMA table_info(articles)"
        ).fetchall()

        print("Bazadaki sutunlar:")
        for column in columns:
            print(column[1])

        tables = conn.execute("""
            SELECT name
            FROM sqlite_master
            WHERE type = 'table'
        """).fetchall()

        print("\nBazadaki cedveller:")
        for table in tables:
            print(table[0])

    save_rss_news(
        url="https://example.com/test-news",
        source="Test",
        title="Test xəbəri",
        summary="Bu, sınaq üçün qısa xülasədir.",
    )

    print("Test xəbəri bazaya əlavə edildi.")

    # Xəbərin bazada olub-olmadığını yoxlayırıq
    with sqlite3.connect(DB_NAME) as conn:
        row = conn.execute(
            "SELECT title FROM rss_news WHERE url = ?",
            ("https://example.com/test-news",),
        ).fetchone()

        print("Bazadan oxunan test:", row)



    print("Bazadaki umumi xeber sayi:", count_articles())

def get_rss_news(limit: int = 20):
    with sqlite3.connect(DB_NAME) as conn:
        conn.row_factory = sqlite3.Row

        rows = conn.execute(
            """
            SELECT id, url, source, title, summary, published, image_url
            FROM rss_news
            ORDER BY id DESC
            LIMIT ?
            """,
            (limit,),
        ).fetchall()

        return [dict(row) for row in rows]

def get_rss_news_by_id(news_id: int) -> dict | None:
    """ID üzrə RSS xəbərini əldə edir."""

    with sqlite3.connect(DB_NAME) as conn:
        conn.row_factory = sqlite3.Row

        row = conn.execute(
            """
            SELECT id, url, source, title, summary, published, image_url
            FROM rss_news
            WHERE id = ?
            """,
            (news_id,),
        ).fetchone()

        return dict(row) if row else None


def get_scraped_article(url: str) -> dict | None:
    with sqlite3.connect(DB_NAME) as conn:
        row = conn.execute(
            """
            SELECT body, image_url
            FROM scraped_articles
            WHERE url = ?
            """,
            (url,),
        ).fetchone()

        if row:
            return {
                "body": row[0],
                "image_url": row[1]
            }

        return None


def save_scraped_article(url: str, body: str, image_url: str | None):
    with sqlite3.connect(DB_NAME) as conn:
        conn.execute(
            """
            INSERT INTO scraped_articles (url, body, image_url)
            VALUES (?, ?, ?)
            ON CONFLICT(url) DO UPDATE SET
                body = excluded.body,
                image_url = excluded.image_url,
                scraped_at = CURRENT_TIMESTAMP
            """,
            (url, body, image_url),
        )



if __name__ == "__main__":
    with sqlite3.connect(DB_NAME) as conn:
        rows = conn.execute(
            """
            SELECT source, title, length(summary), length(body)
            FROM articles
            ORDER BY id DESC
            LIMIT 10
            """
        ).fetchall()

        for row in rows:
            print(row)
    news = get_rss_news()

    print("RSS xəbərlərinin sayı:", len(news))

    for article in news[:5]:
        print(article["source"], "-", article["title"])

def check_tables():
    with sqlite3.connect(DB_NAME) as conn:
        tables = conn.execute(
            "SELECT name FROM sqlite_master WHERE type='table'"
        ).fetchall()

        return [row[0] for row in tables]
