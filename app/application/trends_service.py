from __future__ import annotations

from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass, field
from datetime import date, timedelta

from app.domain.entities import ContentUnits, DailyUnits, TrendsUnits
from app.domain.exceptions import DateRangeError, NoDataError
from app.domain.repositories import SalesReportRepository

MAX_RANGE_DAYS = 31
FETCH_WORKERS = 8


@dataclass
class _ContentAccumulator:
    name: str
    apple_id: str
    type: str
    platform: str
    units: int = 0


@dataclass
class _RangeAggregate:
    total: int = 0
    per_day: dict[str, int] = field(default_factory=dict)
    per_content: dict[str, _ContentAccumulator] = field(default_factory=dict)


def _pct_change(current: int, previous: int) -> float | None:
    if previous == 0:
        return None
    return (current - previous) / previous * 100


class TrendsService:
    def __init__(self, repository: SalesReportRepository, fetch_workers: int = FETCH_WORKERS):
        self._repository = repository
        self._fetch_workers = fetch_workers

    def units(self, start: date, end: date) -> TrendsUnits:
        if end < start:
            raise DateRangeError("'to' must not be before 'from'")
        span = (end - start).days + 1
        if span > MAX_RANGE_DAYS:
            raise DateRangeError("date range exceeds maximum of one month (31 days)")

        previous_to = start - timedelta(days=1)
        previous_from = previous_to - timedelta(days=span - 1)

        current = self._aggregate(start, end)
        previous = self._aggregate(previous_from, previous_to)

        units_per_day = []
        cursor = start
        while cursor <= end:
            key = cursor.strftime("%Y-%m-%d")
            units_per_day.append(DailyUnits(date=key, units=current.per_day.get(key, 0)))
            cursor += timedelta(days=1)

        by_content = []
        for apple_id, content in current.per_content.items():
            previous_units = (
                previous.per_content[apple_id].units if apple_id in previous.per_content else 0
            )
            by_content.append(
                ContentUnits(
                    name=content.name,
                    apple_id=content.apple_id,
                    type=content.type,
                    platform=content.platform,
                    units=content.units,
                    previous_units=previous_units,
                    change_percent=_pct_change(content.units, previous_units),
                )
            )
        by_content.sort(key=lambda c: c.units, reverse=True)

        return TrendsUnits(
            measure="units",
            date_from=start.strftime("%Y-%m-%d"),
            date_to=end.strftime("%Y-%m-%d"),
            total_units=current.total,
            previous_from=previous_from.strftime("%Y-%m-%d"),
            previous_to=previous_to.strftime("%Y-%m-%d"),
            previous_total_units=previous.total,
            change_percent=_pct_change(current.total, previous.total),
            units_per_day=units_per_day,
            by_content=by_content,
        )

    def _aggregate(self, start: date, end: date) -> _RangeAggregate:
        days = []
        cursor = start
        while cursor <= end:
            days.append(cursor)
            cursor += timedelta(days=1)

        def fetch(day: date):
            try:
                return day, self._repository.daily_records(day)
            except NoDataError:
                return day, []

        aggregate = _RangeAggregate()
        with ThreadPoolExecutor(max_workers=self._fetch_workers) as pool:
            for day, records in pool.map(fetch, days):
                key = day.strftime("%Y-%m-%d")
                for record in records:
                    if not record.is_download:
                        continue
                    aggregate.total += record.units
                    aggregate.per_day[key] = aggregate.per_day.get(key, 0) + record.units
                    content = aggregate.per_content.get(record.apple_identifier)
                    if content is None:
                        content = _ContentAccumulator(
                            name=record.title,
                            apple_id=record.apple_identifier,
                            type="App",
                            platform=record.supported_platforms,
                        )
                        aggregate.per_content[record.apple_identifier] = content
                    content.units += record.units
        return aggregate
