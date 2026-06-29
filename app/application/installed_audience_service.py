from __future__ import annotations

from datetime import date

from app.domain.entities import InstalledAudience
from app.domain.exceptions import DateRangeError
from app.domain.repositories import InstalledAudienceRepository

MAX_RANGE_DAYS = 31


def _pct_change(current: int, previous: int) -> float | None:
    if previous == 0:
        return None
    return (current - previous) / previous * 100


class InstalledAudienceService:
    def __init__(self, repository: InstalledAudienceRepository, package_name: str):
        self._repository = repository
        self._package_name = package_name

    def audience(self, start: date, end: date) -> InstalledAudience:
        if end < start:
            raise DateRangeError("'to' must not be before 'from'")
        span = (end - start).days + 1
        if span > MAX_RANGE_DAYS:
            raise DateRangeError("date range exceeds maximum of one month (31 days)")

        points = self._repository.active_installs(start, end)

        first = points[0].active_installs if points else 0
        latest = points[-1].active_installs if points else 0

        return InstalledAudience(
            package_name=self._package_name,
            date_from=start.strftime("%Y-%m-%d"),
            date_to=end.strftime("%Y-%m-%d"),
            latest_active_installs=latest,
            first_active_installs=first,
            change_percent=_pct_change(latest, first),
            per_day=points,
        )
