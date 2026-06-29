from __future__ import annotations

from abc import ABC, abstractmethod
from datetime import date

from app.domain.entities import SalesRecord


class SalesReportRepository(ABC):
    @abstractmethod
    def daily_records(self, report_date: date) -> list[SalesRecord]:
        ...
