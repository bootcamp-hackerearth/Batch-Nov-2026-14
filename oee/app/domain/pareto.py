from collections import defaultdict
from datetime import datetime, timedelta, timezone
from typing import Optional

from app.domain.stops import StopEvent


def pareto(stops: list[StopEvent], machine_id: Optional[str] = None, days: int = 7,
           now: Optional[datetime] = None) -> list[dict]:
    """F-07: stop minutes by category (stops of >= 300 s only), largest first."""
    now = now or datetime.now(timezone.utc)
    cutoff = now - timedelta(days=days)
    totals: dict[str, float] = defaultdict(float)
    for s in stops:
        if s.is_open or s.is_minor or s.end_ts < cutoff:
            continue
        if machine_id and s.machine_id != machine_id:
            continue
        totals[s.category or "unclassified"] += s.duration_s / 60
    grand = sum(totals.values())
    rows = [{"category": c, "minutes": round(m, 2),
             "share": round(m / grand, 4) if grand else 0.0}
            for c, m in totals.items()]
    return sorted(rows, key=lambda r: r["minutes"], reverse=True)