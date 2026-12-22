from datetime import date, datetime, timedelta
from decimal import Decimal
from typing import Optional

from sqlalchemy import func, select
from sqlalchemy.exc import IntegrityError

from extensions import db
from models import (
    AlertModel,
    CounterEventModel,
    GapModel,
    MachineModel,
    OeeShiftModel,
    PlannedModel,
    StateModel,
    StatusModel,
    StopModel,
)


class MachineConflictError(Exception):
    """Raised when a machine cannot be deleted because it has related records."""


class MachineRepo:
    def create(
        self,
        machine_id: str,
        line_id: str,
        ideal_cycle_s: Decimal,
        opc_endpoint: Optional[str] = None,
    ) -> MachineModel:
        row = db.session.get(MachineModel, machine_id)
        if row is not None:
            return row

        row = MachineModel(
            machine_id=machine_id,
            line_id=line_id,
            ideal_cycle_s=ideal_cycle_s,
            opc_endpoint=opc_endpoint,
        )
        db.session.add(row)
        db.session.commit()
        return row

    def seed_defaults(self) -> None:
        for machine_id in ("M1", "M2", "M3"):
            self.create(machine_id, "L1", Decimal("60"))

    def get(self, machine_id: str) -> Optional[MachineModel]:
        return db.session.get(MachineModel, machine_id)

    def find(self) -> list[MachineModel]:
        return list(
            db.session.scalars(
                select(MachineModel).order_by(MachineModel.machine_id)
            ).all()
        )

    def update(
        self,
        row: MachineModel,
        line_id: str,
        ideal_cycle_s: Decimal,
        opc_endpoint: Optional[str],
    ) -> MachineModel:
        row.line_id = line_id
        row.ideal_cycle_s = ideal_cycle_s
        row.opc_endpoint = opc_endpoint
        db.session.commit()
        return row

    def delete(self, row: MachineModel) -> None:
        related_models = (
            AlertModel,
            CounterEventModel,
            GapModel,
            OeeShiftModel,
            PlannedModel,
            StateModel,
            StatusModel,
            StopModel,
        )
        for model in related_models:
            has_related_rows = db.session.scalar(
                select(model.machine_id)
                .where(model.machine_id == row.machine_id)
                .limit(1)
            )
            if has_related_rows is not None:
                raise MachineConflictError(row.machine_id)

        db.session.delete(row)
        try:
            db.session.commit()
        except IntegrityError as exc:
            db.session.rollback()
            raise MachineConflictError(row.machine_id) from exc

    def find_with_states(
        self,
        machine_id: str,
        start: datetime,
        end: datetime,
    ) -> list[tuple[MachineModel, StateModel]]:
        return list(
            db.session.execute(
                select(MachineModel, StateModel)
                .join(StateModel, StateModel.machine_id == MachineModel.machine_id)
                .where(
                    MachineModel.machine_id == machine_id,
                    StateModel.ts >= start,
                    StateModel.ts <= end,
                )
                .order_by(StateModel.ts)
            ).all()
        )


class StateRepo:
    def between(
        self,
        machine_id: str,
        start: datetime,
        end: datetime,
    ) -> list[StateModel]:
        return list(
            db.session.scalars(
                select(StateModel)
                .where(
                    StateModel.machine_id == machine_id,
                    StateModel.ts >= start,
                    StateModel.ts <= end,
                )
                .order_by(StateModel.ts)
            ).all()
        )

    def summary(self, machine_id: str) -> dict:
        rows = db.session.execute(
            select(
                StateModel.state,
                func.count(),
                func.coalesce(func.sum(StateModel.increment), 0),
            )
            .where(StateModel.machine_id == machine_id)
            .group_by(StateModel.state)
        ).all()

        total_rows = db.session.scalar(
            select(func.count()).where(
                StateModel.machine_id == machine_id
            )
        ) or 0

        first_ts = db.session.scalar(
            select(func.min(StateModel.ts)).where(
                StateModel.machine_id == machine_id
            )
        )
        last_ts = db.session.scalar(
            select(func.max(StateModel.ts)).where(
                StateModel.machine_id == machine_id
            )
        )

        return {
            "machine_id": machine_id,
            "rows": total_rows,
            "from_ts": first_ts.isoformat() if first_ts else None,
            "to_ts": last_ts.isoformat() if last_ts else None,
            "states": [
                {
                    "state": state,
                    "rows": count,
                    "parts": int(parts),
                }
                for state, count, parts in rows
            ],
        }


class StopRepo:
    def get(self, stop_id: str) -> Optional[StopModel]:
        return db.session.get(StopModel, stop_id)

    def find_stops(
        self,
        machine_id: Optional[str] = None,
        unclassified_only: bool = False,
        now: Optional[datetime] = None,
        classification_minutes: int = 15,
    ) -> list[StopModel]:
        query = select(StopModel)

        if machine_id:
            query = query.where(StopModel.machine_id == machine_id)

        if unclassified_only:
            query = query.where(
                StopModel.end_ts.is_not(None),
                StopModel.category.is_(None),
                StopModel.is_minor.is_(False),
            )
            if now:
                query = query.where(
                    StopModel.end_ts
                    <= now - timedelta(minutes=classification_minutes)
                )

        query = query.order_by(StopModel.start_ts.desc())
        return list(db.session.scalars(query).all())

    def update(
        self,
        row: StopModel,
        category: str,
        reason_code: str,
        classified_by: str,
    ) -> StopModel:
        row.category = category
        row.reason_code = reason_code
        row.classified_by = classified_by
        db.session.commit()
        return row


class GapRepo:
    def for_machine(self, machine_id: Optional[str] = None) -> list[GapModel]:
        query = select(GapModel).order_by(GapModel.start_ts.desc())
        if machine_id:
            query = query.where(GapModel.machine_id == machine_id)
        return list(db.session.scalars(query).all())


class AlertRepo:
    def find_alerts(
        self,
        type: Optional[str] = None,
        machine_id: Optional[str] = None,
    ) -> list[AlertModel]:
        query = select(AlertModel).order_by(AlertModel.raised_at.desc())

        if type:
            query = query.where(AlertModel.type == type)
        if machine_id:
            query = query.where(AlertModel.machine_id == machine_id)

        return list(db.session.scalars(query).all())


class CounterEventRepo:
    def find(self, machine_id: Optional[str] = None) -> list[CounterEventModel]:
        query = select(CounterEventModel).order_by(
            CounterEventModel.ts.desc(),
            CounterEventModel.id.desc(),
        )
        if machine_id:
            query = query.where(CounterEventModel.machine_id == machine_id)
        return list(db.session.scalars(query).all())


class OeeRepo:
    def upsert(self, result) -> OeeShiftModel:
        row = db.session.scalar(
            select(OeeShiftModel).where(
                OeeShiftModel.machine_id == result.machine_id,
                OeeShiftModel.shift_date == result.shift_date,
                OeeShiftModel.shift == result.shift,
            )
        )

        values = {
            "machine_id": result.machine_id,
            "shift_date": result.shift_date,
            "shift": result.shift,
            "planned_min": result.planned_min,
            "run_min": result.run_min,
            "total_count": result.total_count,
            "good_count": result.good_count,
            "availability": result.availability,
            "performance": result.performance,
            "quality": result.quality,
            "oee": result.oee,
        }

        if row is None:
            row = OeeShiftModel(**values)
            db.session.add(row)
        else:
            for field, value in values.items():
                setattr(row, field, value)

        db.session.commit()
        return row

    def find_range(
        self,
        machine_id: str,
        start: date,
        end: date,
    ) -> list[OeeShiftModel]:
        return list(
            db.session.scalars(
                select(OeeShiftModel)
                .where(
                    OeeShiftModel.machine_id == machine_id,
                    OeeShiftModel.shift_date >= start,
                    OeeShiftModel.shift_date <= end,
                )
                .order_by(
                    OeeShiftModel.shift_date,
                    OeeShiftModel.shift,
                )
            ).all()
        )