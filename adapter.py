from datetime import datetime

errors = []
current_year = datetime.now().year


def map_article(article, year_field):
    raw_year = article.get(year_field)

    try:
        year = int(raw_year)

        if year < 1900 or year > 2100:
            raise ValueError("Year outside valid range")

        if year > current_year:
            status = "REVIEW"
        else:
            status = "ACCEPT"

    except (ValueError, TypeError):
        year = None
        status = "ERROR"

        errors.append({
            "article_id": article.get("id"),
            "invalid_value": raw_year,
            "error": "Invalid publication year"
        })

    return {
        "source": article.get("source"),
        "article_id": article.get("id"),
        "article_title": article.get("title"),
        "publication_year": year,
        "status": status
    }


if __name__ == "__main__":
    for value in ["2025", "2028", "Unknown", "9999"]:
        print(map_article({"pubYear": value}, "pubYear"))

    print("Error Log:", errors)