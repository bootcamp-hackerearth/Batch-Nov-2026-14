
from api.extensions import db


class ShiftOee(db.Model):

    __tablename__ = "shift_oee"

    id = db.Column(
        db.Integer,
        primary_key=True,
        autoincrement=True
    )

    machine_id = db.Column(
        db.String(50),
        db.ForeignKey("machine.machine_id"),
        nullable=False
    )

    shift_name = db.Column(
        db.String(20),
        nullable=False
    )

    shift_date = db.Column(
        db.Date,
        nullable=False
    )

    total_count = db.Column(
        db.Integer,
        nullable=False,
        default=0
    )

    good_count = db.Column(
        db.Integer,
        nullable=False,
        default=0
    )

    availability = db.Column(
        db.Float,
        nullable=False,
        default=0
    )

    performance = db.Column(
        db.Float,
        nullable=False,
        default=0
    )

    quality = db.Column(
        db.Float,
        nullable=False,
        default=0
    )

    oee = db.Column(
        db.Float,
        nullable=False,
        default=0
    )

    calculated_at = db.Column(
        db.DateTime,
        nullable=False,
        default=db.func.current_timestamp()
    )

    machine = db.relationship(
        "Machine",
        backref="shift_oee_records"
    )

    __table_args__ = (
        db.UniqueConstraint(
            "machine_id",
            "shift_name",
            "shift_date",
            name="uq_machine_shift_date"
        ),
    )
