from __future__ import annotations

from dataclasses import dataclass, field


@dataclass(frozen=True)
class SalesRecord:
    title: str
    product_type_id: str
    units: int
    country_code: str
    apple_identifier: str
    supported_platforms: str

    @property
    def is_download(self) -> bool:
        pt = self.product_type_id.strip().upper()
        if pt.startswith("IA"):
            return False
        if pt.startswith("3") or pt.startswith("7"):
            return False
        return True


@dataclass(frozen=True)
class DailyUnits:
    date: str
    units: int


@dataclass(frozen=True)
class ContentUnits:
    name: str
    apple_id: str
    type: str
    platform: str
    units: int
    previous_units: int
    change_percent: float | None


@dataclass
class TrendsUnits:
    measure: str
    date_from: str
    date_to: str
    total_units: int
    previous_from: str
    previous_to: str
    previous_total_units: int
    change_percent: float | None
    units_per_day: list[DailyUnits] = field(default_factory=list)
    by_content: list[ContentUnits] = field(default_factory=list)


@dataclass(frozen=True)
class DailyActiveInstalls:
    date: str
    active_installs: int


@dataclass
class InstalledAudience:
    package_name: str
    date_from: str
    date_to: str
    latest_active_installs: int
    first_active_installs: int
    change_percent: float | None
    per_day: list[DailyActiveInstalls] = field(default_factory=list)
