from datetime import datetime, date
from uuid import uuid4
from sqlalchemy import (String, Text, Numeric, BigInteger, 
                        Integer, Boolean, Date, DateTime, 
                        ForeignKey, CheckConstraint, CHAR)
from sqlalchemy.dialects.mysql import DATETIME, BIGINT
from sqlalchemy.orm import Mapped, mapped_column
from database import Base


# 1. Machine table
class Machine(Base):
    __tablename__ = "machine"
    machine_id: Mapped[str] = mapped_column(
        String(50), primary_key = True
    )
    line_id: Mapped[str | None] =  mapped_column(
        String(50), nullable = True
    )
    ideal_cycle_s: Mapped[float | None] = mapped_column(
        Numeric(8, 2), nullable = True
    )
    opc_endpoint: Mapped[str | None] = mapped_column(
        Text, nullable = True
    )

# 2. Machine state time-series table
class MachineStateTS(Base):
    __tablename__ = "machine_state_ts"
    __table_args__ = (
        CheckConstraint(
            "state IN ('RUN', 'STOP', 'PLANNED_STOP', 'OFF', 'UNKNOWN')",
            name = "chk_machine_state"
        ),
    )
    machine_id: Mapped[str] = mapped_column(
        String(50), 
        ForeignKey("machine.machine_id"),
        primary_key = True, 
        nullable = False
    )
    ts: Mapped[datetime] = mapped_column(
        DATETIME(fsp=6), 
        primary_key = True, 
        nullable = False
    )
    state: Mapped[str] = mapped_column(
        String(20), 
        nullable = False
    )
    total_count: Mapped[int] = mapped_column(
        BigInteger, 
        nullable = False
    )

# 3. Stop event table
class StopEvent(Base):
    __tablename__ = "stop_event"
    __table_args__ = (
        CheckConstraint(
            "is_minor = (duration_s < 15)",
            name="chk_stop_is_minor"
        ),
    )
    stop_id: Mapped[int] = mapped_column(
        Integer,
        primary_key = True,
        autoincrement=True
    )
    machine_id: Mapped[str] = mapped_column(
        String(50), 
        ForeignKey("machine.machine_id"),
        nullable = False
    )
    start_ts: Mapped[datetime] = mapped_column(
        DATETIME(fsp=6), nullable = False
    )
    end_ts: Mapped[datetime] = mapped_column(
        DATETIME(fsp=6), nullable = False
    )
    duration_s: Mapped[int] = mapped_column(
        Integer, nullable = False
    )
    is_minor: Mapped[bool] = mapped_column(
        Boolean, nullable = False
    )
    category: Mapped[str | None] = mapped_column(
        Text, nullable = True
    )
    reason_code: Mapped[str | None] = mapped_column(
        Text, nullable = True
    )
    classified_by: Mapped[str | None] = mapped_column(
        Text, nullable = True
    )
    classification_status = mapped_column(
        String(30),
        nullable=True
    )
# 4. Data gap table
class DataGap(Base):
    __tablename__ = "data_gap"
    gap_id: Mapped[int] = mapped_column(
        Integer,
        primary_key = True,
        autoincrement=True
    )
    machine_id: Mapped[str] = mapped_column(
        String(50),
        ForeignKey("machine.machine_id", name="fk_data_gap_machine"),
        nullable = False
    )
    start_ts: Mapped[datetime] = mapped_column(
        DATETIME(fsp=6),
        nullable = False
    )
    end_ts: Mapped[datetime] = mapped_column(
        DATETIME(fsp=6),
        nullable = False
    )
    status: Mapped[str] = mapped_column(
        String(20),
        default = "unknown",
        nullable = False
    )

# 5. OEE shift model
class OeeShift(Base):
    __tablename__ = "oee_shift"
    __table_args__ = (
        CheckConstraint(
            "shift IN ('A', 'B', 'C')",
            name="chk_oee_shift"
        ),
    )
    machine_id: Mapped[str] = mapped_column(
        String(50),
        ForeignKey("machine.machine_id", name = "fk_oee_machine"),
        primary_key = True
    )
    shift_date: Mapped[date] = mapped_column(
        Date,
        primary_key = True
    )
    shift: Mapped[str] = mapped_column(
        String(1),
        primary_key = True
    )
    planned_min: Mapped[float] = mapped_column(
        Numeric(8, 2),
        nullable = False
    )
    run_min: Mapped[float] = mapped_column(
        Numeric(8, 2),
        nullable = False
    )
    total_count: Mapped[int] = mapped_column(
        Integer,
        nullable = False
    )
    good_count: Mapped[int] = mapped_column(
        Integer,
        nullable = False
    )
    availability: Mapped[float] = mapped_column(
        Numeric(5, 4),
        nullable = False
    )
    performance: Mapped[float] = mapped_column(
        Numeric(5, 4),
        nullable = False
    )
    quality: Mapped[float] = mapped_column(
        Numeric(5, 4),
        nullable = False
    )
    oee: Mapped[float] = mapped_column(
        Numeric(5, 4),
        nullable = False
    )

# 6. Counter event model
class CounterEvent(Base):
    __tablename__ = "counter_event"
    id: Mapped[int] = mapped_column(
        BIGINT(unsigned = True),
        primary_key = True,
        autoincrement = True
    )
    machine_id: Mapped[str] = mapped_column(
        String(50),
        ForeignKey("machine.machine_id", name = "fk_counter_event_machine"),
        nullable = False
    )
    ts: Mapped[datetime] = mapped_column(
        DATETIME(fsp=6),
        nullable = False
    )
    event: Mapped[str] = mapped_column(
        Text,
        nullable = False
    )