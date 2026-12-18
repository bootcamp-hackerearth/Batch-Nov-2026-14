from datetime import datetime, timedelta, timezone
from typing import Optional

from app.config import Settings
from app.domain.stops import StopEvent

CATEGORIES = ("equipment", "material", "changeover", "operator", "quality", "other")


class StopNotFoundError(Exception):
    pass


class OpenStopError(Exception):
    pass


class MinorStopError(Exception):          # API: 409
    pass


class InvalidCategoryError(Exception):    # API: 422
    pass


class StopClassifier:
    """F-04 / R-05. Works on the same list object that StopDetector fills."""

    def __init__(self, stops: list[StopEvent], settings: Optional[Settings] = None):
        self.stops = stops
        self.settings = settings or Settings()

    def get(self, stop_id: str) -> StopEvent:
        for s in self.stops:
            if s.stop_id == stop_id:
                return s
        raise StopNotFoundError(stop_id)

    def classify(self, stop_id: str, category: str, reason_code: str,
                 operator_id: str) -> StopEvent:
        stop = self.get(stop_id)
        if stop.is_open:
            raise OpenStopError("stop has not ended yet")
        if stop.is_minor:
            raise MinorStopError("minor stops are not classified")
        if category not in CATEGORIES:
            raise InvalidCategoryError(category)
        stop.category, stop.reason_code, stop.classified_by = category, reason_code, operator_id
        return stop

    def list_stops(self, machine_id: Optional[str] = None) -> list[StopEvent]:
        return [s for s in self.stops if machine_id is None or s.machine_id == machine_id]

    def unclassified(self, machine_id: Optional[str] = None,
                     now: Optional[datetime] = None) -> list[StopEvent]:
        """T-04: stops of >= 300 s still without a category 15 minutes after ending."""
        now = now or datetime.now(timezone.utc)
        deadline = timedelta(minutes=self.settings.CLASSIFY_DEADLINE_MINUTES)
        return [s for s in self.list_stops(machine_id)
                if not s.is_open and not s.is_minor and s.category is None
                and now >= s.end_ts + deadline]