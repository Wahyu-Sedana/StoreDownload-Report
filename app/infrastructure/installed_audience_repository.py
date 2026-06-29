from __future__ import annotations

import csv
import io
from datetime import date, datetime

from app.domain.entities import DailyActiveInstalls
from app.domain.repositories import InstalledAudienceRepository
from app.infrastructure.play_client import PlayConsoleStorageClient

DATE_COLUMN = "Date"
ACTIVE_DEVICE_INSTALLS_COLUMN = "Active Device Installs"


def _parse_int(value: str) -> int:
    try:
        return int(value.strip())
    except (ValueError, AttributeError):
        return 0


def _months_between(start: date, end: date) -> list[str]:
    months = []
    year, month = start.year, start.month
    while (year, month) <= (end.year, end.month):
        months.append(f"{year:04d}{month:02d}")
        if month == 12:
            year, month = year + 1, 1
        else:
            month += 1
    return months


def _parse_csv(raw: bytes) -> list[dict[str, str]]:
    text = raw.decode("utf-16")
    return list(csv.DictReader(io.StringIO(text)))


class PlayInstalledAudienceRepository(InstalledAudienceRepository):
    def __init__(self, client: PlayConsoleStorageClient):
        self._client = client

    def active_installs(self, start: date, end: date) -> list[DailyActiveInstalls]:
        by_date: dict[str, int] = {}
        for year_month in _months_between(start, end):
            raw = self._client.installs_overview(year_month)
            if raw is None:
                continue
            for row in _parse_csv(raw):
                raw_date = row.get(DATE_COLUMN, "").strip()
                try:
                    parsed = datetime.strptime(raw_date, "%Y-%m-%d").date()
                except ValueError:
                    continue
                if parsed < start or parsed > end:
                    continue
                by_date[raw_date] = _parse_int(row.get(ACTIVE_DEVICE_INSTALLS_COLUMN, ""))

        return [
            DailyActiveInstalls(date=key, active_installs=by_date[key])
            for key in sorted(by_date)
        ]
