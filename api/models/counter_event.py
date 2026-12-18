from api.extensions import db


class CounterEvent(db.Model):

    __tablename__ = "counter_event"

    id = db.Column(
        db.BigInteger().with_variant(db.Integer, "sqlite"),
        primary_key=True,
        autoincrement=True
    )

    machine_id = db.Column(
        db.String(50),
        db.ForeignKey("machine.machine_id"),
        nullable=False
    )

    ts = db.Column(
        db.DateTime(timezone=True),
        nullable=False
    )

    event = db.Column(
        db.Text,
        nullable=False
    )