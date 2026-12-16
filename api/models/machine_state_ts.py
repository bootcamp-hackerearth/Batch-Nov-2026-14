from api.extensions import db


class MachineStateTS(db.Model):

    __tablename__ = "machine_state_ts"

    machine_id = db.Column(
        db.String(50),
        db.ForeignKey("machine.machine_id"),
        primary_key=True
    )

    ts = db.Column(
        db.DateTime(timezone=True),
        primary_key=True
    )

    state = db.Column(
        db.Text,
        nullable=False
    )

    total_count = db.Column(
        db.BigInteger,
        nullable=False
    )

    good_count = db.Column(
        db.BigInteger,
        nullable=False,
        default=0
    )