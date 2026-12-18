from datetime import datetime, timedelta, timezone
from typing import Optional

from sqlalchemy import select

from crud import StopRepo
from app.domain.classify import (CATEGORIES, InvalidCategoryError, MinorStopError, OpenStopError,
                             StopNotFoundError)
from app.domain.pareto import pareto
from extensions import db
from models import StopModel
from services.mappers import stop_to_domain


class StopService:
    def __init__(self):
        self.repo = StopRepo()

    def list_stops(self, machine_id: Optional[str] = None, unclassified_only: bool = False,
                   now: Optional[datetime] = None) -> list[dict]:
        return [s.to_dict() for s in self.repo.find_stops(machine_id, unclassified_only, now)]

    def classify(self, stop_id: str, category: str, reason_code: str, operator_id: str) -> dict:
        row = self.repo.get(stop_id)
        if row is None:
            raise StopNotFoundError(stop_id)
        if row.end_ts is None:
            raise OpenStopError("stop has not ended yet")
        if row.is_minor:                                    # API: 409
            raise MinorStopError("minor stops are not classified")
        if category not in CATEGORIES:                      # API: 422
            raise InvalidCategoryError(category)
        self.repo.update(row, category=category, reason_code=reason_code,
                         classified_by=operator_id)
        return row.to_dict()

    def pareto(self, machine_id: Optional[str] = None, days: int = 7,
               now: Optional[datetime] = None) -> list[dict]:
        now = now or datetime.now(timezone.utc)
        rows = db.session.scalars(select(StopModel).where(
            StopModel.end_ts.is_not(None), StopModel.end_ts >= now - timedelta(days=days))).all()
        return pareto([stop_to_domain(r) for r in rows], machine_id, days, now)