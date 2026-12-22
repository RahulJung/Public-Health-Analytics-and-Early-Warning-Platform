"""Eastern reporting dates and display times. Refresh instants are stored in UTC."""
from datetime import date, datetime
from zoneinfo import ZoneInfo

EASTERN = ZoneInfo("America/New_York")


def reporting_date(instant: datetime | None = None) -> date:
    if instant is None:
        return datetime.now(EASTERN).date()
    if instant.tzinfo is None:
        raise ValueError("Refresh timestamps must include a time zone")
    return instant.astimezone(EASTERN).date()


def display_refresh(timestamp: str) -> str:
    return datetime.fromisoformat(timestamp).astimezone(EASTERN).strftime("%Y-%m-%d %H:%M %Z")
