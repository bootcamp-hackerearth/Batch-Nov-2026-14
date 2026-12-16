import pytest

from api import create_app
from api.extensions import db
from api.models import Machine, MachineStateTS


@pytest.fixture
def app():
    """Create an isolated test app using an in-memory SQLite database."""

    app = create_app("config.TestConfig")

    with app.app_context():
        db.create_all()

        yield app

        db.session.remove()
        db.drop_all()


@pytest.fixture
def client(app):
    """Provide Flask's test client."""
    return app.test_client()


@pytest.fixture
def create_machine(app):
    """Create a machine for testing."""

    def _create_machine(
        machine_id="M-001",
        line_id="L-01",
        ideal_cycle_s=60,
        opc_endpoint=None
    ):
        machine = Machine(
            machine_id=machine_id,
            line_id=line_id,
            ideal_cycle_s=ideal_cycle_s,
            opc_endpoint=opc_endpoint
        )

        db.session.add(machine)
        db.session.flush()

        return machine

    return _create_machine


@pytest.fixture
def add_reading(app):
    """Add a machine state and production count reading."""

    def _add_reading(
        machine_id,
        timestamp,
        state,
        total_count,
        good_count
    ):
        reading = MachineStateTS(
            machine_id=machine_id,
            ts=timestamp,
            state=state,
            total_count=total_count,
            good_count=good_count
        )

        db.session.add(reading)

        return reading

    return _add_reading