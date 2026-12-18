from app.domain.gaps import DataGap
from app.domain.stops import PlannedInterval, StopEvent
from models import GapModel, PlannedModel, StopModel


def stop_to_domain(m: StopModel) -> StopEvent:
    return StopEvent(m.stop_id, m.machine_id, m.start_ts, m.end_ts, m.duration_s,
                     m.is_minor, m.category, m.reason_code, m.classified_by)


def planned_to_domain(m: PlannedModel) -> PlannedInterval:
    return PlannedInterval(m.machine_id, m.start_ts, m.end_ts)


def gap_to_domain(m: GapModel) -> DataGap:
    return DataGap(m.gap_id, m.machine_id, m.start_ts, m.end_ts, m.status)