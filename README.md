# Sales & Report

A Python **Streamlit** dashboard with two tabs:

- **App Store** — units (first-time downloads) from the
  [App Store Connect API](https://developer.apple.com/documentation/appstoreconnectapi/download_sales_and_trends_reports),
  shaped like the **Trends → Units** view (total, % change vs the previous period,
  units-per-day, and a per-app breakdown).
- **Play Store** — installed audience (Active Device Installs) read from the Google
  Play Console install reports in Cloud Storage, with a daily time series and the
  growth over the selected period.

## Architecture

Clean architecture, dependencies point inward:

```
app/
├── domain/            entities, repository interfaces, errors (no dependencies)
├── application/       TrendsService + InstalledAudienceService use cases
├── infrastructure/    App Store Connect + Google Play clients, config, repositories
└── presentation/      Streamlit dashboard
streamlit_app.py       composition root
```

## Setup

### App Store

You need three things from App Store Connect (the key ID is taken from the `.p8`
filename):

| Value | Where to find it |
| ----- | ---------------- |
| **Key ID** + `.p8` file | Users and Access → Integrations → App Store Connect API |
| **Issuer ID** | Same page, shown above the keys table (a UUID) |
| **Vendor Number** | Payments and Financial Reports (8-digit number) |

### Play Store

| Value | Where to find it |
| ----- | ---------------- |
| **Bucket** (`PLAY_BUCKET`) | Play Console → Download reports → Statistics (the `gs://pubsite_prod_rev_...` link) |
| **Package name** (`PLAY_PACKAGE_NAME`) | The app's application id (e.g. `com.example.app`) |
| **Service account JSON** (`PLAY_SA_KEY_PATH`) | A GCP service account granted read access to the reporting bucket |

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

The `.env` file, the `.p8` key and the `play-sa.json` service account are mounted
into the container; the dashboard is exposed on port `8501`.

## Notes

- **App Store** units are first-time downloads, excluding updates and in-app
  purchases. The change compares against the immediately preceding period of equal
  length, and is empty when the previous period had zero units. Daily reports are
  fetched concurrently; days with no data (`404`) are skipped. Apple keeps daily
  reports for 365 days only.
- **Play Store** installed audience uses the `Active Device Installs` column from
  the monthly install overview CSV (UTF-16, all countries). The headline is the
  install base at the end of the range; the change is its growth over the period.
- The selected range is capped at one month (maximum 31 days).
