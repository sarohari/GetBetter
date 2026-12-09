from __future__ import annotations

from datetime import date, datetime, timedelta
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

from flask import current_app


def configured_timezone() -> ZoneInfo:
    try:
        return ZoneInfo(current_app.config["APP_TIMEZONE"])
    except (KeyError, ZoneInfoNotFoundError) as error:
        raise RuntimeError("APP_TIMEZONE must name a valid IANA timezone.") from error


def current_date() -> date:
    return datetime.now(configured_timezone()).date()


def current_week(today: date | None = None) -> tuple[date, date]:
    today = today or current_date()
    start = today - timedelta(days=today.weekday())
    return start, start + timedelta(days=6)


def recent_dates(days: int = 7, today: date | None = None) -> list[date]:
    today = today or current_date()
    return [today - timedelta(days=offset) for offset in range(days - 1, -1, -1)]


def parse_iso_date(value: str) -> date | None:
    try:
        parsed = date.fromisoformat(value)
    except (TypeError, ValueError):
        return None
    if parsed.isoformat() != value:
        return None
    return parsed
