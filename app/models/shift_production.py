
from app import db


class ShiftProduction(db.Model):

    __tablename__ = "shift_production"

    id = db.Column(
        db.Integer,
        primary_key=True,
        autoincrement=True
    )

    machine_id = db.Column(
        db.String(10),
        db.ForeignKey("machines.machine_id"),
        nullable=False
    )

    shift_date = db.Column(
        db.Date,
        nullable=False
    )

    shift = db.Column(
        db.String(20),
        nullable=False
    )

    total_count = db.Column(
        db.Integer,
        nullable=False,
        default=0
    )

    rejected_count = db.Column(
        db.Integer,
        nullable=False,
        default=0
    )

    good_count = db.Column(
        db.Integer,
        nullable=False,
        default=0
    )

    planned_stop_minutes = db.Column(
        db.Float,
        nullable=False,
        default=0
    )

    major_stop_minutes = db.Column(
        db.Float,
        nullable=False,
        default=0
    )

    gap_minutes = db.Column(
        db.Float,
        nullable=False,
        default=0
    )

    __table_args__ = (
        db.UniqueConstraint(
            "machine_id",
            "shift_date",
            "shift",
            name="unique_machine_shift"
        ),
    )
