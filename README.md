# ASC Sales & Report

A Python **Streamlit** dashboard that shows App Store **units (downloads)** from the
[App Store Connect API](https://developer.apple.com/documentation/appstoreconnectapi/download_sales_and_trends_reports),
shaped like the App Store Connect **Trends → Units** view (total, % change vs the
previous period, units-per-day, and a per-app breakdown).

## Architecture

Clean architecture, dependencies point inward:

```
app/
├── domain/            entities, repository interface, errors (no dependencies)
├── application/       TrendsService use case (depends on domain only)
├── infrastructure/    App Store Connect client, config, repository implementation
└── presentation/      Streamlit dashboard
streamlit_app.py       composition root
```

## Setup

You need three things from App Store Connect (the key ID is taken from the `.p8`
filename):

| Value | Where to find it |
| ----- | ---------------- |
| **Key ID** + `.p8` file | Users and Access → Integrations → App Store Connect API |
| **Issuer ID** | Same page, shown above the keys table (a UUID) |
| **Vendor Number** | Payments and Financial Reports (8-digit number) |

```bash
cp .env.example .env

pip install -r requirements.txt
streamlit run streamlit_app.py
```

The dashboard runs at http://localhost:8501.

> The `.env` file is loaded automatically on startup. The `.p8` key and `.env`
> are git-ignored — never commit them.

## Docker

```bash
docker compose up --build
```

The `.env` file and the `.p8` key are mounted into the container; the dashboard is
exposed on port `8501`.

## Notes

- Units are first-time downloads, excluding updates and in-app purchases.
- `changePercent` compares against the immediately preceding period of equal
  length. It is empty when the previous period had zero units.
- Daily reports are fetched concurrently; days with no data (`404`) are skipped.
- The selected range is capped at one month (maximum 31 days).
- Apple keeps daily reports for 365 days only — older days return no data.
