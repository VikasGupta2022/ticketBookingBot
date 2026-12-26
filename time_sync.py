"""IST timezone parsing and lightweight HTTP Date header clock-offset sync."""

from __future__ import annotations

from datetime import datetime, timedelta, timezone
from email.utils import parsedate_to_datetime
import time
import urllib.error
import urllib.request
from zoneinfo import ZoneInfo

IST = ZoneInfo("Asia/Kolkata")
DEFAULT_SYNC_URLS = (
    "https://www.google.com/generate_204",
    "https://www.cloudflare.com/cdn-cgi/trace",
)


def parse_ist_target(raw: str, now_ist: datetime | None = None) -> datetime:
    """Parse 'HH:MM:SS', 'HH:MM', or 'YYYY-MM-DD HH:MM:SS' into an IST-aware datetime."""
    value = raw.strip()
    if not value:
        raise ValueError("Target time cannot be empty.")

    base = now_ist.astimezone(IST) if now_ist else datetime.now(IST)

    for fmt in ("%Y-%m-%d %H:%M:%S", "%Y-%m-%d %H:%M"):
        try:
            dt = datetime.strptime(value, fmt)
            return dt.replace(tzinfo=IST)
        except ValueError:
            pass

    for fmt in ("%H:%M:%S", "%H:%M"):
        try:
            parsed = datetime.strptime(value, fmt)
            return base.replace(
                hour=parsed.hour,
                minute=parsed.minute,
                second=parsed.second,
                microsecond=0,
            )
        except ValueError:
            pass

    raise ValueError(
        f"Invalid time format '{raw}'. Use HH:MM:SS (today IST) or YYYY-MM-DD HH:MM:SS."
    )


def estimate_clock_offset_seconds(
    urls: tuple[str, ...] = DEFAULT_SYNC_URLS, timeout: float = 3.0
) -> tuple[float, str | None]:
    """Estimate (server_time - local_time) in seconds using an HTTPS Date header.

    Returns (offset_seconds, source_url). Falls back to (0.0, None) if unreachable.
    """
    for url in urls:
        req = urllib.request.Request(url, method="HEAD")
        t0 = time.time()
        try:
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                t1 = time.time()
                date_header = resp.headers.get("Date")
                if not date_header:
                    continue
                server_dt = parsedate_to_datetime(date_header)
                if server_dt.tzinfo is None:
                    server_dt = server_dt.replace(tzinfo=timezone.utc)
                midpoint = (t0 + t1) / 2.0
                # HTTP Date has 1-second resolution; +0.5s centers the rounding interval.
                server_ts = server_dt.timestamp() + 0.5
                return server_ts - midpoint, url
        except (urllib.error.URLError, TimeoutError, ValueError, OSError):
            continue
    return 0.0, None


def synced_now_ist(offset_seconds: float = 0.0) -> datetime:
    """Return current IST datetime adjusted by clock offset."""
    return datetime.fromtimestamp(time.time() + offset_seconds, tz=IST)


def format_ist_ms(dt: datetime) -> str:
    """Format an aware datetime as 'HH:MM:SS.fff IST'."""
    ist_dt = dt.astimezone(IST)
    return ist_dt.strftime("%H:%M:%S.") + f"{ist_dt.microsecond // 1000:03d} IST"


def format_countdown(seconds: float) -> str:
    """Format remaining seconds as HH:MM:SS."""
    total = max(0, int(round(seconds)))
    return str(timedelta(seconds=total))
