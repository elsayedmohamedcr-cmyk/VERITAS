import time
import json
import sqlite3
import urllib.request
from logger import write_errors
from urllib.error import HTTPError
from adapter import map_article, errors
from database import create_table, save_article

url = "https://www.ebi.ac.uk/europepmc/webservices/rest/search?query=cancer&format=json&pageSize=5"


def fetch_articles():
    for attempt in range(3):
        try:
            with urllib.request.urlopen(url, timeout=60) as response:
                data = json.load(response)

            return data["resultList"]["result"]

        except HTTPError as e:
            if e.code != 503 or attempt == 2:
                raise

            print("Service unavailable. Retrying...")
            time.sleep(2 ** (attempt + 1))


def main():
    errors.clear()
    articles = fetch_articles()

    connection = sqlite3.connect("veritas.db")

    saved = 0
    rejected = 0

    try:
        create_table(connection)

        for article in articles:
            mapped = map_article(article, "pubYear")

            if save_article(connection, mapped):
                saved += 1
            else:
                rejected += 1

        connection.commit()

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()

    print("Articles received:", len(articles))
    print("Articles processed:", saved)
    print("Articles rejected:", rejected)
    print("Validation errors:", len(errors))
    print("Error Log:", errors)
    write_errors(errors)

if __name__ == "__main__":
    main()