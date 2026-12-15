from decimal import Decimal
from typing import Optional

from sqlalchemy import Date, DateTime, ForeignKey, Numeric, String, TypeDecorator
from sqlalchemy.orm import Mapped, mapped_column

from extensions import db

class UTCDateTime(TypeDecorator):
    """Stores timezone-aware datetimes as naive UTC DATETIME(6); returns aware UTC."""
    impl = DateTime
    cache_ok = True

    def load_dialect_impl(self, dialect):
        if dialect.name == "mysql":
            return dialect.type_descriptor(mysql.DATETIME(fsp=6))
        return dialect.type_descriptor(DateTime())

    def process_bind_param(self, value, dialect):
        if value is None:
            return None
        if value.tzinfo is None:
            raise ValueError("naive datetime not allowed; use timezone-aware values")
        return value.astimezone(timezone.utc).replace(tzinfo=None)

    def process_result_value(self, value, dialect):
        return None if value is None else value.replace(tzinfo=timezone.utc)


class MachineModel(db.Model):
    __tablename__ = "machine"

    machine_id: Mapped[str] = mapped_column(String(64), primary_key=True)
    line_id: Mapped[str] = mapped_column(String(64), nullable=False)
    ideal_cycle_s: Mapped[Decimal] = mapped_column(
        Numeric(12, 4),
        nullable=False,
    )

    def to_dict(self) -> dict:
        return {
            "machine_id": self.machine_id,
            "line_id": self.line_id,
            "ideal_cycle_s": float(self.ideal_cycle_s),
        }


class StateModel(db.Model):
    __tablename__ = "machine_state_ts"

    id: Mapped[int] = mapped_column(primary_key=True)
    machine_id: Mapped[str] = mapped_column(
        String(64),
        ForeignKey("machine.machine_id"),
        nullable=False,
        index=True,
    )
    ts: Mapped[object] = mapped_column(DateTime(timezone=True), nullable=False)
    state: Mapped[str] = mapped_column(String(32), nullable=False)
    total_count: Mapped[int] = mapped_column(nullable=False)
    reject_count: Mapped[int] = mapped_column(nullable=False, default=0)
    increment: Mapped[int] = mapped_column(nullable=False, default=0)

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "machine_id": self.machine_id,
            "ts": self.ts.isoformat() if self.ts else None,
            "state": self.state,
            "total_count": self.total_count,
            "reject_count": self.reject_count,
            "increment": self.increment,
        }


class StatusModel(db.Model):
    __tablename__ = "machine_status"

    machine_id: Mapped[str] = mapped_column(
        String(64),
        ForeignKey("machine.machine_id"),
        primary_key=True,
    )
    first_ts: Mapped[Optional[object]] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
    )
    last_ts: Mapped[Optional[object]] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
    )
    last_state: Mapped[Optional[str]] = mapped_column(String(32), nullable=True)
    last_count: Mapped[Optional[int]] = mapped_column(nullable=True)
    silence_alerted: Mapped[bool] = mapped_column(nullable=False, default=False)


class StopModel(db.Model):
    __tablename__ = "stop_event"

    stop_id: Mapped[str] = mapped_column(String(64), primary_key=True)
    machine_id: Mapped[str] = mapped_column(
        String(64),
        ForeignKey("machine.machine_id"),
        nullable=False,
        index=True,
    )
    start_ts: Mapped[object] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
    )
    end_ts: Mapped[Optional[object]] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
    )
    duration_s: Mapped[Optional[int]] = mapped_column(nullable=True)
    is_minor: Mapped[Optional[bool]] = mapped_column(nullable=True)
    category: Mapped[Optional[str]] = mapped_column(String(64), nullable=True)
    reason_code: Mapped[Optional[str]] = mapped_column(String(64), nullable=True)
    classified_by: Mapped[Optional[str]] = mapped_column(String(64), nullable=True)

    def to_dict(self) -> dict:
        return {
            "stop_id": self.stop_id,
            "machine_id": self.machine_id,
            "start_ts": self.start_ts.isoformat() if self.start_ts else None,
            "end_ts": self.end_ts.isoformat() if self.end_ts else None,
            "duration_s": self.duration_s,
            "is_minor": self.is_minor,
            "category": self.category,
            "reason_code": self.reason_code,
            "classified_by": self.classified_by,
        }


class PlannedModel(db.Model):
    __tablename__ = "planned_interval"

    id: Mapped[int] = mapped_column(primary_key=True)
    machine_id: Mapped[str] = mapped_column(
        String(64),
        ForeignKey("machine.machine_id"),
        nullable=False,
        index=True,
    )
    start_ts: Mapped[object] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
    )
    end_ts: Mapped[Optional[object]] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
    )


class GapModel(db.Model):
    __tablename__ = "data_gap"

    gap_id: Mapped[str] = mapped_column(String(64), primary_key=True)
    machine_id: Mapped[str] = mapped_column(
        String(64),
        ForeignKey("machine.machine_id"),
        nullable=False,
        index=True,
    )
    start_ts: Mapped[object] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
    )
    end_ts: Mapped[object] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
    )
    status: Mapped[str] = mapped_column(String(32), nullable=False, default="unknown")

    def to_dict(self) -> dict:
        return {
            "gap_id": self.gap_id,
            "machine_id": self.machine_id,
            "start_ts": self.start_ts.isoformat() if self.start_ts else None,
            "end_ts": self.end_ts.isoformat() if self.end_ts else None,
            "status": self.status,
        }


class AlertModel(db.Model):
    __tablename__ = "alert"

    id: Mapped[int] = mapped_column(primary_key=True)
    type: Mapped[str] = mapped_column(String(32), nullable=False)
    machine_id: Mapped[str] = mapped_column(
        String(64),
        ForeignKey("machine.machine_id"),
        nullable=False,
        index=True,
    )
    raised_at: Mapped[object] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
    )
    gap_minutes: Mapped[float] = mapped_column(nullable=False)

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "type": self.type,
            "machine_id": self.machine_id,
            "raised_at": self.raised_at.isoformat() if self.raised_at else None,
            "gap_minutes": self.gap_minutes,
        }


class CounterEventModel(db.Model):
    __tablename__ = "counter_event"

    id: Mapped[int] = mapped_column(primary_key=True)
    machine_id: Mapped[str] = mapped_column(
        String(64),
        ForeignKey("machine.machine_id"),
        nullable=False,
        index=True,
    )
    ts: Mapped[object] = mapped_column(DateTime(timezone=True), nullable=False)
    event: Mapped[str] = mapped_column(
        String(32),
        nullable=False,
        default="counter_reset",
    )

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "machine_id": self.machine_id,
            "ts": self.ts.isoformat() if self.ts else None,
            "event": self.event,
        }


class OeeShiftModel(db.Model):
    __tablename__ = "oee_shift"

    machine_id: Mapped[str] = mapped_column(
        String(64),
        ForeignKey("machine.machine_id"),
        primary_key=True,
    )
    shift_date: Mapped[object] = mapped_column(Date, primary_key=True)
    shift: Mapped[str] = mapped_column(String(1), primary_key=True)
    planned_min: Mapped[float] = mapped_column(nullable=False)
    run_min: Mapped[float] = mapped_column(nullable=False)
    total_count: Mapped[int] = mapped_column(nullable=False)
    good_count: Mapped[int] = mapped_column(nullable=False)
    availability: Mapped[float] = mapped_column(nullable=False)
    performance: Mapped[float] = mapped_column(nullable=False)
    quality: Mapped[float] = mapped_column(nullable=False)
    oee: Mapped[float] = mapped_column(nullable=False)

    def to_dict(self) -> dict:
        return {
            "machine_id": self.machine_id,
            "shift_date": self.shift_date.isoformat(),
            "shift": self.shift,
            "planned_min": round(self.planned_min, 2),
            "run_min": round(self.run_min, 2),
            "total_count": self.total_count,
            "good_count": self.good_count,
            "availability": round(self.availability, 4),
            "performance": round(self.performance, 4),
            "quality": round(self.quality, 4),
            "oee": round(self.oee, 4),
            "oee_pct": round(float(self.oee) * 100, 1),
        }
