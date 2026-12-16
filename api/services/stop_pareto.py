from datetime import datetime, timedelta, timezone

from sqlalchemy import or_

from api.models import StopEvent


def calculate_overlap(start1, end1, start2, end2):

    overlap_start = max(start1, start2)
    overlap_end = min(end1, end2)

    if overlap_end <= overlap_start:
        return 0

    return (overlap_end - overlap_start).total_seconds()


def generate_stop_pareto(machine_id=None, days=7):

    now = datetime.now(timezone.utc).replace(tzinfo=None)

    period_start = now - timedelta(days=days)

    query = StopEvent.query.filter(
        StopEvent.start_ts < now,
        or_(
            StopEvent.end_ts.is_(None),
            StopEvent.end_ts > period_start
        )
    )

    if machine_id:
        query = query.filter_by(
            machine_id=machine_id
        )

    stops = query.all()

    category_times = {}

    for stop in stops:

        stop_end = stop.end_ts or now

        duration = calculate_overlap(
            stop.start_ts,
            stop_end,
            period_start,
            now
        )

        if duration <= 0:
            continue

        category = stop.category or "unclassified"

        category_times[category] = (
            category_times.get(category, 0) + duration
        )

    total_seconds = sum(category_times.values())

    results = []

    for category, seconds in sorted(
        category_times.items(),
        key=lambda item: item[1],
        reverse=True
    ):

        minutes = seconds / 60

        share = (
            (seconds / total_seconds) * 100
            if total_seconds > 0 else 0
        )

        results.append({
            "category": category,
            "minutes": round(minutes, 2),
            "share": round(share, 1)
        })

    return results