from __future__ import annotations

from datetime import date

from app.domain.entities import SalesRecord
from app.domain.repositories import SalesReportRepository
from app.infrastructure.appstore_client import AppStoreConnectClient


def _parse_int(value: str) -> int:
    try:
        return int(value.strip())
    except (ValueError, AttributeError):
        return 0


def _parse_tsv(raw: bytes) -> list[dict[str, str]]:
    rows: list[dict[str, str]] = []
    headers: list[str] | None = None
    for line in raw.decode("utf-8", "replace").splitlines():
        line = line.rstrip("\r")
        if not line:
            continue
        fields = line.split("\t")
        if headers is None:
            headers = fields
            continue
        rows.append(
            {header: (fields[i] if i < len(fields) else "") for i, header in enumerate(headers)}
        )
    return rows


class AppStoreSalesRepository(SalesReportRepository):
    def __init__(self, client: AppStoreConnectClient):
        self._client = client

    def daily_records(self, report_date: date) -> list[SalesRecord]:
        raw = self._client.sales_report(report_date.strftime("%Y-%m-%d"))
        return [
            SalesRecord(
                title=row.get("Title", ""),
                product_type_id=row.get("Product Type Identifier", ""),
                units=_parse_int(row.get("Units", "")),
                country_code=row.get("Country Code", ""),
                apple_identifier=row.get("Apple Identifier", ""),
                supported_platforms=row.get("Supported Platforms", ""),
            )
            for row in _parse_tsv(raw)
        ]
