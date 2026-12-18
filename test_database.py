import sqlite3
from database import create_table, save_article

connection = sqlite3.connect(":memory:")
create_table(connection)

article = {
    "source": "MED",
    "article_id": "TEST1",
    "article_title": "Cancer Research",
    "publication_year": 2025,
    "status": "ACCEPT"
}

save_article(connection, article)
save_article(connection, article)

count = connection.execute(
    "SELECT COUNT(*) FROM articles"
).fetchone()[0]

assert count == 1
print("PASS: Duplicate prevention")

article["publication_year"] = None
article["status"] = "ERROR"

save_article(connection, article)

year = connection.execute(
    "SELECT publication_year FROM articles"
).fetchone()[0]

assert year == 2025
print("PASS: Existing data protected")

article["publication_year"] = 2026
article["status"] = "ACCEPT"

save_article(connection, article)

status = connection.execute(
    "SELECT status FROM articles"
).fetchone()[0]

assert status == "REVIEW"
print("PASS: Conflicting year detected")

connection.close()

print("ALL DATABASE TESTS PASSED")