from __future__ import annotations

from dataclasses import asdict
from datetime import date, timedelta
from typing import Callable

import pandas as pd
import streamlit as st

from app.application.installed_audience_service import InstalledAudienceService
from app.application.trends_service import TrendsService
from app.domain.entities import InstalledAudience, TrendsUnits
from app.domain.exceptions import DateRangeError, UpstreamError


def _trends_per_day(trends: TrendsUnits) -> pd.DataFrame:
    frame = pd.DataFrame([asdict(item) for item in trends.units_per_day])
    if frame.empty:
        return frame
    frame["date"] = pd.to_datetime(frame["date"])
    return frame.set_index("date")


def _trends_by_content(trends: TrendsUnits) -> pd.DataFrame:
    frame = pd.DataFrame([asdict(item) for item in trends.by_content])
    if frame.empty:
        return frame
    return frame.rename(
        columns={
            "name": "Name",
            "apple_id": "Apple ID",
            "type": "Type",
            "platform": "Platform",
            "units": "Units",
            "previous_units": "Previous units",
            "change_percent": "Change %",
        }
    )


def _audience_per_day(audience: InstalledAudience) -> pd.DataFrame:
    frame = pd.DataFrame([asdict(item) for item in audience.per_day])
    if frame.empty:
        return frame
    frame["date"] = pd.to_datetime(frame["date"])
    return frame.set_index("date")


def _render_app_store(build_service: Callable[[], TrendsService], start: date, end: date) -> None:
    try:
        service = build_service()
        with st.spinner("Fetching reports from App Store Connect…"):
            trends = service.units(start, end)
    except FileNotFoundError as error:
        st.error(f"Private key (.p8) not found: {error.filename}. Set ASC_KEY_PATH.")
        return
    except UpstreamError as error:
        st.error(f"App Store Connect request failed ({error.status_code}): {error.body}")
        return
    except (DateRangeError, ValueError) as error:
        st.error(str(error))
        return

    change = trends.change_percent
    delta = f"{change:+.0f}% vs previous period" if change is not None else None

    metric_total, metric_previous, metric_period = st.columns(3)
    metric_total.metric("Total downloads", f"{trends.total_units:,}", delta=delta)
    metric_previous.metric("Previous period", f"{trends.previous_total_units:,}")
    metric_period.metric(
        "Period",
        f"{trends.date_from} → {trends.date_to}",
        help=f"Compared against {trends.previous_from} → {trends.previous_to}",
    )

    st.subheader("Units per day")
    per_day = _trends_per_day(trends)
    if per_day.empty:
        st.write("No data for this range.")
    else:
        st.bar_chart(per_day["units"])

    st.subheader("By content")
    by_content = _trends_by_content(trends)
    if by_content.empty:
        st.write("No content with downloads in this range.")
    else:
        st.dataframe(
            by_content,
            hide_index=True,
            use_container_width=True,
            column_config={
                "Change %": st.column_config.NumberColumn(format="%.0f%%"),
            },
        )


def _render_play_store(
    build_service: Callable[[], InstalledAudienceService], start: date, end: date
) -> None:
    try:
        service = build_service()
        with st.spinner("Fetching install reports from Google Play…"):
            audience = service.audience(start, end)
    except FileNotFoundError as error:
        st.error(f"Service account JSON not found: {error.filename}. Set PLAY_SA_KEY_PATH.")
        return
    except (DateRangeError, ValueError) as error:
        st.error(str(error))
        return
    except Exception as error:
        st.error(f"Google Play request failed: {error}")
        return

    change = audience.change_percent
    delta = f"{change:+.0f}% over period" if change is not None else None

    metric_latest, metric_first, metric_period = st.columns(3)
    metric_latest.metric("Installed audience", f"{audience.latest_active_installs:,}", delta=delta)
    metric_first.metric("Start of period", f"{audience.first_active_installs:,}")
    metric_period.metric(
        "Period",
        f"{audience.date_from} → {audience.date_to}",
        help=audience.package_name,
    )

    st.subheader("Active device installs per day")
    per_day = _audience_per_day(audience)
    if per_day.empty:
        st.write("No data for this range.")
    else:
        st.line_chart(per_day["active_installs"])


def render(
    build_app_store_service: Callable[[], TrendsService],
    build_installed_audience_service: Callable[[], InstalledAudienceService],
) -> None:
    st.set_page_config(page_title="Sales & Report", page_icon="📲", layout="wide")
    st.title("Sales & Report")
    st.caption("App Store downloads and Google Play installed audience.")

    default_to = date.today() - timedelta(days=1)
    default_from = default_to - timedelta(days=9)

    left, right, _ = st.columns([1, 1, 2])
    with left:
        start = st.date_input("From", value=default_from, format="YYYY-MM-DD")
    with right:
        end = st.date_input("To", value=default_to, format="YYYY-MM-DD")

    st.info("Pick any range up to one month (max 31 days).")

    if start > end:
        st.error("'From' must not be after 'To'.")
        st.stop()

    if (end - start).days + 1 > 31:
        st.error("Date range exceeds the maximum of one month (31 days).")
        st.stop()

    tab_app_store, tab_play_store = st.tabs(["App Store", "Play Store"])
    with tab_app_store:
        _render_app_store(build_app_store_service, start, end)
    with tab_play_store:
        _render_play_store(build_installed_audience_service, start, end)
