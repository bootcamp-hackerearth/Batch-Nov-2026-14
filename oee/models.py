from datetime import date, datetime, timezone
from decimal import Decimal
from typing import Optional

from sqlalchemy import (BigInteger, CheckConstraint, Date, DateTime, ForeignKey, Index,
                        Numeric, String)
from sqlalchemy.dialects import mysql
from sqlalchemy.orm import Mapped, mapped_column
from sqlalchemy.types import TypeDecorator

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


def _iso(dt: Optional[datetime]) -> Optional[str]:
    return dt.isoformat().replace("+00:00", "Z") if dt else None


class MachineModel(db.Model):
    __tablename__ = "machine"

    machine_id: Mapped[str] = mapped_column(String(64), primary_key=True)
    line_id: Mapped[str] = mapped_column(String(64), nullable=False)
    ideal_cycle_s: Mapped[Decimal] = mapped_column(Numeric(12, 4), nullable=False)
    opc_endpoint: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)

    def to_dict(self) -> dict:
        return {
            "machine_id": self.machine_id,
            "line_id": self.line_id,
            "ideal_cycle_s": float(self.ideal_cycle_s),
            "opc_endpoint": self.opc_endpoint,
        }


class StateModel(db.Model):
    """machine_state_ts: one row per machine per second."""
    __tablename__ = "machine_state_ts"

    machine_id: Mapped[str] = mapped_column(
        String(64), ForeignKey("machine.machine_id"), primary_key=True)
    ts: Mapped[datetime] = mapped_column(UTCDateTime, primary_key=True)
    state: Mapped[str] = mapped_column(String(32), nullable=False)
    total_count: Mapped[int] = mapped_column(BigInteger, nullable=False)
    reject_count: Mapped[int] = mapped_column(BigInteger, nullable=False, default=0)
    increment: Mapped[int] = mapped_column(BigInteger, nullable=False, default=0)

    __table_args__ = (
        CheckConstraint("state IN ('RUN','STOP','PLANNED_STOP','OFF','UNKNOWN')",
                        name="ck_state_valid"),
    )

    def to_dict(self) -> dict:
        return {
            "machine_id": self.machine_id,
            "ts": _iso(self.ts),
            "state": self.state,
            "total_count": self.total_count,
            "reject_count": self.reject_count,
            "increment": self.increment,
        }


class StatusModel(db.Model):
    """Per-machine memory the ingest service needs between requests."""
    __tablename__ = "machine_status"

    machine_id: Mapped[str] = mapped_column(
        String(64), ForeignKey("machine.machine_id"), primary_key=True)
    first_ts: Mapped[Optional[datetime]] = mapped_column(UTCDateTime, nullable=True)
    last_ts: Mapped[Optional[datetime]] = mapped_column(UTCDateTime, nullable=True)
    last_state: Mapped[Optional[str]] = mapped_column(String(32), nullable=True)
    last_count: Mapped[Optional[int]] = mapped_column(BigInteger, nullable=True)
    silence_alerted: Mapped[bool] = mapped_column(nullable=False, default=False)


class StopModel(db.Model):
    __tablename__ = "stop_event"

    stop_id: Mapped[str] = mapped_column(String(64), primary_key=True)
    machine_id: Mapped[str] = mapped_column(
        String(64), ForeignKey("machine.machine_id"), nullable=False, index=True)
    start_ts: Mapped[datetime] = mapped_column(UTCDateTime, nullable=False)
    end_ts: Mapped[Optional[datetime]] = mapped_column(UTCDateTime, nullable=True)
    duration_s: Mapped[Optional[int]] = mapped_column(nullable=True)
    is_minor: Mapped[Optional[bool]] = mapped_column(nullable=True)
    category: Mapped[Optional[str]] = mapped_column(String(64), nullable=True)
    reason_code: Mapped[Optional[str]] = mapped_column(String(64), nullable=True)
    classified_by: Mapped[Optional[str]] = mapped_column(String(64), nullable=True)

    __table_args__ = (
        CheckConstraint("category IS NULL OR category IN "
                        "('equipment','material','changeover','operator','quality','other')",
                        name="ck_stop_category"),
        Index("ix_stop_machine_start", "machine_id", "start_ts"),
    )

    def to_dict(self) -> dict:
        return {
            "stop_id": self.stop_id,
            "machine_id": self.machine_id,
            "start_ts": _iso(self.start_ts),
            "end_ts": _iso(self.end_ts),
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
        String(64), ForeignKey("machine.machine_id"), nullable=False, index=True)
    start_ts: Mapped[datetime] = mapped_column(UTCDateTime, nullable=False)
    end_ts: Mapped[Optional[datetime]] = mapped_column(UTCDateTime, nullable=True)


class GapModel(db.Model):
    __tablename__ = "data_gap"

    gap_id: Mapped[str] = mapped_column(String(64), primary_key=True)
    machine_id: Mapped[str] = mapped_column(
        String(64), ForeignKey("machine.machine_id"), nullable=False, index=True)
    start_ts: Mapped[datetime] = mapped_column(UTCDateTime, nullable=False)
    end_ts: Mapped[datetime] = mapped_column(UTCDateTime, nullable=False)
    status: Mapped[str] = mapped_column(String(32), nullable=False, default="unknown")

    def to_dict(self) -> dict:
        return {
            "gap_id": self.gap_id,
            "machine_id": self.machine_id,
            "start_ts": _iso(self.start_ts),
            "end_ts": _iso(self.end_ts),
            "status": self.status,
        }


class AlertModel(db.Model):
    __tablename__ = "alert"

    id: Mapped[int] = mapped_column(primary_key=True)
    type: Mapped[str] = mapped_column(String(32), nullable=False)
    machine_id: Mapped[str] = mapped_column(
        String(64), ForeignKey("machine.machine_id"), nullable=False, index=True)
    raised_at: Mapped[datetime] = mapped_column(UTCDateTime, nullable=False)
    gap_minutes: Mapped[Optional[Decimal]] = mapped_column(Numeric(8, 2), nullable=True)

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "type": self.type,
            "machine_id": self.machine_id,
            "raised_at": _iso(self.raised_at),
            "gap_minutes": float(self.gap_minutes) if self.gap_minutes is not None else None,
        }


class CounterEventModel(db.Model):
    __tablename__ = "counter_event"

    id: Mapped[int] = mapped_column(primary_key=True)
    machine_id: Mapped[str] = mapped_column(
        String(64), ForeignKey("machine.machine_id"), nullable=False, index=True)
    ts: Mapped[datetime] = mapped_column(UTCDateTime, nullable=False)
    event: Mapped[str] = mapped_column(String(32), nullable=False, default="counter_reset")

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "machine_id": self.machine_id,
            "ts": _iso(self.ts),
            "event": self.event,
        }


class OeeShiftModel(db.Model):
    __tablename__ = "oee_shift"

    machine_id: Mapped[str] = mapped_column(
        String(64), ForeignKey("machine.machine_id"), primary_key=True)
    shift_date: Mapped[date] = mapped_column(Date, primary_key=True)
    shift: Mapped[str] = mapped_column(String(1), primary_key=True)
    planned_min: Mapped[float] = mapped_column(nullable=False)
    run_min: Mapped[float] = mapped_column(nullable=False)
    total_count: Mapped[int] = mapped_column(nullable=False)
    good_count: Mapped[int] = mapped_column(nullable=False)
    availability: Mapped[float] = mapped_column(nullable=False)
    performance: Mapped[float] = mapped_column(nullable=False)
    quality: Mapped[float] = mapped_column(nullable=False)
    oee: Mapped[float] = mapped_column(nullable=False)

    __table_args__ = (CheckConstraint("shift IN ('A','B','C')", name="ck_oee_shift"),)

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