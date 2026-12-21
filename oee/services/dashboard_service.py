from datetime import datetime, timedelta
from sqlalchemy import func
from database_models import Machine, StopEvent

def get_stop_time_by_category(db, machine_id, days):
    start_time = datetime.utcnow() - timedelta(days=days)
    results = (
        db.query(
            func.coalesce(
                StopEvent.category, "Unclassified"
            ).label("category"),
            func.sum(
                StopEvent.duration_s
            ).label("total_stop_time")
        )
        .join(
            Machine,
            Machine.machine_id == StopEvent.machine_id
        )
        .filter(
            Machine.machine_id == machine_id,
            StopEvent.start_ts >= start_time
        )
        .group_by(
            StopEvent.category
        )
        .order_by(
            func.sum(StopEvent.duration_s).desc()
        )
        .all()
    )
    return [
        {
            "category": row.category,
            "total_stop_time": int(row.total_stop_time)
        }
        for row in results
    ]