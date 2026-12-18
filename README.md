# VERITAS — Scientific Integration Hub

A Python-based ETL prototype that retrieves scientific publication metadata from the Europe PMC REST API, validates and normalizes incoming records, and stores them in SQLite with duplicate prevention and conditional updates.

## Project overview

External research APIs can return incomplete, inconsistent or temporarily unavailable data. VERITAS demonstrates how to integrate such a service while preserving record identity, protecting existing data and making validation failures traceable.

The project focuses on API integration, data quality, database integrity, resilience and repeatable testing rather than large-scale data ingestion.

## Architecture

```mermaid
flowchart TD
    API[Europe PMC REST API] --> E[extract.py: HTTP and ETL orchestration]
    E --> A[adapter.py: Mapping and validation]
    A --> E
    E --> D[database.py: Conditional UPSERT]
    D --> DB[(SQLite: veritas.db)]
    E --> L[logger.py: Validation error logging]
    L --> F[veritas_errors.jsonl]
    T[test_integration.py] -. Mock HTTP response .-> E
    U[test_database.py] -. Isolated database tests .-> D
```

| File | Responsibility |
| --- | --- |
| `extract.py` | Fetches API records, retries HTTP 503 responses and orchestrates the ETL transaction. |
| `adapter.py` | Maps external fields to the internal schema, converts publication years and assigns validation statuses. |
| `database.py` | Creates the SQLite table and saves records using parameterized SQL and conditional UPSERT. |
| `logger.py` | Appends timestamped validation events to a JSON Lines file. |
| `test_database.py` | Tests duplicate prevention, protection of existing data and detection of conflicting years. |
| `test_integration.py` | Exercises the complete ETL pipeline twice with mocked API responses and isolated temporary storage. |

## Data model

| Field | SQLite type | Purpose |
| --- | --- | --- |
| `source` | TEXT, NOT NULL | Source database identifier |
| `article_id` | TEXT, NOT NULL | Publication record identifier |
| `article_title` | TEXT | Publication title |
| `publication_year` | INTEGER | Normalized year, nullable when invalid or missing |
| `status` | TEXT | `ACCEPT`, `REVIEW` or `ERROR` |

The composite primary key `(source, article_id)` prevents duplicate source records without assuming that identifiers are globally unique across source databases. It does not deduplicate the same scientific work across different source records.

### Validation and update policy

- Valid years within the project's configured range and not later than the current year receive `ACCEPT`.
- Future years within that range receive `REVIEW` rather than being automatically discarded.
- Missing, non-convertible or out-of-range years produce `ERROR`, a null normalized year and a validation log entry.
- Records without a usable source or identifier are rejected by the load engine.
- An incoming null year does not overwrite an existing non-null year. Conflicting non-null years retain the stored year and mark the record for review.
- Repeated invalid-year records with no previously stored year retain their `ERROR` status.

The 1900–2100 year range is a project-specific demonstration policy, not an official Europe PMC validation standard.

## Reliability and security

- Up to three HTTP attempts for HTTP 503, with exponential delays of two and four seconds between attempts.
- HTTPS certificate verification remains enabled.
- Parameterized SQL statements separate values from SQL code.
- Transaction commit and rollback protect the database during the load stage.
- UTC timestamps and append-mode JSONL logging preserve validation events across runs.
- Mocked HTTP responses and temporary or in-memory databases isolate automated tests from live data.

## Getting started

**Requirements:** Python 3.12 (tested with 3.12.4 on macOS), internet access for live ingestion, and optionally the SQLite command-line tool. The Python application uses only the standard library.

From the project directory:

```bash
python3 database.py
python3 test_database.py
python3 test_integration.py
python3 extract.py
```

The live extraction currently requests five results for the search term `cancer` from the [Europe PMC REST API](https://www.ebi.ac.uk/europepmc/webservices/rest/search?query=cancer&format=json&pageSize=5).

Inspect stored records with the SQLite CLI:

```bash
sqlite3 -header -column veritas.db "SELECT source, article_id, publication_year, status FROM articles;"
```

Runtime outputs are `veritas.db` and, when validation errors are logged, `veritas_errors.jsonl`. Run commands from the project directory because runtime paths are relative to the current working directory.

## Verification results

The following checks passed in the development environment:

| Verification | Result |
| --- | --- |
| Database duplicate prevention | PASS |
| Existing year protection | PASS |
| Conflicting year detection | PASS |
| Mocked full ETL integration | PASS |
| Duplicate prevention across two ETL runs | PASS |
| Invalid-year handling | PASS |
| Persistent error logging and preservation across runs | PASS |

### Live API run — 18 December 2026

```text
Articles received: 5
Articles processed: 5
Articles rejected: 0
Validation errors: 0
Error Log: []
```

A subsequent SQLite query confirmed five stored records. All five were flagged `REVIEW` because the API returned publication years of 2027 or 2028. The cause of those future publication years was not independently established; the pipeline preserved the records instead of discarding them.

Earlier live requests encountered HTTP 503 responses. The configured retry mechanism was observed to retry twice and stop after the third failed attempt. Mock testing allowed development to continue independently of external service availability.

These results describe the observed development runs, not a guarantee of API availability or exhaustive test coverage.

## Known limitations and next steps

- The current ingestion is limited to five results per request; pagination, scheduling and configurable queries are not implemented.
- Retry handling is limited to HTTP 503; broader transient-error handling, `Retry-After`, jitter and monitoring are future improvements.
- The validation logic is intentionally simplified and does not fully enforce all input types or metadata semantics.
- Missing identity records are counted as rejected but are not yet captured in a persistent rejection log. The current error log primarily covers publication-year validation, not all system failures.
- The database transaction and JSONL log are separate writes, not an atomic audit transaction. Review flags do not constitute a complete conflict-resolution history.
- Automated tests cover selected scenarios; additional regression cases, schema validation and CI would be needed for production use.

## Technologies and engineering concepts

Python · REST APIs · JSON · SQLite · SQL · ETL · Adapter-style mapping · Composite primary keys · UPSERT · Exponential backoff · Exception handling · Mock testing · Data integrity · Technical documentation

**Project maturity:** Engineering prototype / portfolio project, not a production-ready scientific data platform. Publication metadata is sourced from Europe PMC; this project is not affiliated with or endorsed by Europe PMC.

## Postman API Testing

Import [VERITAS Postman Collection](postman/VERITAS.postman_collection.json) into Postman to run four API smoke tests covering HTTP status, response time, record count and source-record uniqueness.

These live tests depend on external API availability.
