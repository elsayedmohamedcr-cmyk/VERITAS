import sqlite3


def create_table(connection):
    connection.execute("""
        CREATE TABLE IF NOT EXISTS articles (
            source TEXT NOT NULL,
            article_id TEXT NOT NULL,
            article_title TEXT,
            publication_year INTEGER,
            status TEXT,
            PRIMARY KEY (source, article_id)
        )
    """)


def save_article(connection, article):

    if not article["source"] or not article["article_id"]:
        return False

    connection.execute("""
        INSERT INTO articles (
            source,
            article_id,
            article_title,
            publication_year,
            status
        )
        VALUES (?, ?, ?, ?, ?)

        ON CONFLICT(source, article_id)
        DO UPDATE SET
            article_title = COALESCE(
                excluded.article_title,
                articles.article_title
            ),
            publication_year = COALESCE(
                articles.publication_year,
                excluded.publication_year
            ),
            status = CASE
             WHEN excluded.status = 'ERROR'
    AND articles.publication_year IS NULL
    THEN 'ERROR'

WHEN excluded.status = 'ERROR'
    THEN 'REVIEW'
                WHEN articles.publication_year IS NOT NULL
                    AND excluded.publication_year IS NOT NULL
                    AND articles.publication_year != excluded.publication_year
                    THEN 'REVIEW'
                ELSE excluded.status
            END
    """, (
        article["source"],
        article["article_id"],
        article["article_title"],
        article["publication_year"],
        article["status"]
    ))

    return True


if __name__ == "__main__":
    connection = sqlite3.connect("veritas.db")
    create_table(connection)
    connection.commit()
    connection.close()

    print("VERITAS Load Engine ready")