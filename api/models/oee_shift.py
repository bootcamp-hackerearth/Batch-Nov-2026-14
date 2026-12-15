from api.extensions import db


class OeeShift(db.Model):

    __tablename__ = "oee_shift"

    machine_id = db.Column(
        db.String(50),
        db.ForeignKey("machine.machine_id"),
        primary_key=True
    )

    shift_date = db.Column(
        db.Date,
        primary_key=True
    )

    shift = db.Column(
        db.String(1),
        primary_key=True
    )

    planned_min = db.Column(
        db.Numeric(8, 2),
        nullable=False
    )

    run_min = db.Column(
        db.Numeric(8, 2),
        nullable=False
    )

    total_count = db.Column(
        db.Integer,
        nullable=False
    )

    good_count = db.Column(
        db.Integer,
        nullable=False
    )

    availability = db.Column(
        db.Numeric(5, 4),
        nullable=False
    )

    performance = db.Column(
        db.Numeric(5, 4),
        nullable=False
    )

    quality = db.Column(
        db.Numeric(5, 4),
        nullable=False
    )

    oee = db.Column(
        db.Numeric(5, 4),
        nullable=False
    )