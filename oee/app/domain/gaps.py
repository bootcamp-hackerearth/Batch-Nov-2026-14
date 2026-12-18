import uuid
from dataclasses import dataclass
from datetime import datetime, timedelta
from typing import Optional

from app.config import Settings
from app.domain.machine_state import MachineStateRecord


@dataclass
class DataGap:
    gap_id: str
    machine_id: str
    start_ts: datetime
    end_ts: datetime
    status: str = "unknown"

    @property
    def duration_s(self) -> float:
        return (self.end_ts - self.start_ts).total_seconds()


@dataclass
class Alert:
    type: str                    # "data_gap"
    machine_id: str
    raised_at: datetime
    gap_minutes: float


@dataclass
class QualityWarning:
    machine_id: str
    ts: datetime
    interval_s: float            # R-07


class GapDetector:
    """F-05 / R-04 / R-07."""

    def __init__(self, settings: Optional[Settings] = None):
        self.settings = settings or Settings()
        self.last_seen: dict[str, datetime] = {}
        self.gaps: list[DataGap] = []
        self.alerts: list[Alert] = []
        self.warnings: list[QualityWarning] = []
        self._alerted: set[str] = set()      # machines with a silence alert already raised

    def process(self, rec: MachineStateRecord) -> Optional[DataGap]:
        s = self.settings
        mid = rec.machine_id
        last = self.last_seen.get(mid)
        self.last_seen[mid] = rec.ts
        already_alerted = mid in self._alerted
        self._alerted.discard(mid)

        if last is None:
            return None

        delta = (rec.ts - last).total_seconds()
        if delta > s.GAP_SECONDS:
            # The last record covers 1 more second; the unknown time starts after that.
            gap = DataGap(str(uuid.uuid4()), mid,
                          last + timedelta(seconds=s.SAMPLE_INTERVAL_S), rec.ts)
            self.gaps.append(gap)
            if gap.duration_s >= s.GAP_ALERT_MINUTES * 60 and not already_alerted:
                self.alerts.append(Alert("data_gap", mid, rec.ts, gap.duration_s / 60))
            return gap

        if delta > s.SAMPLE_WARN_S:                       # R-07
            self.warnings.append(QualityWarning(mid, rec.ts, delta))
        return None

    def check_silence(self, now: datetime) -> list[Alert]:
        """T-06: call periodically. Raises an alert for machines silent >= 10 minutes."""
        new_alerts = []
        for mid, last in self.last_seen.items():
            silent_s = (now - last).total_seconds()
            if silent_s >= self.settings.GAP_ALERT_MINUTES * 60 and mid not in self._alerted:
                alert = Alert("data_gap", mid, now, silent_s / 60)
                self.alerts.append(alert)
                self._alerted.add(mid)
                new_alerts.append(alert)
        return new_alerts

    def resume(self, machine_id: str, last_ts: Optional[datetime], alerted: bool = False) -> None:
        if last_ts is not None:
            self.last_seen[machine_id] = last_ts
        if alerted:
            self._alerted.add(machine_id)