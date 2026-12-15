from decimal import Decimal

import pytest

from app import create_app
from crud import MachineRepo
from extensions import db


@pytest.fixture
def app():
    app = create_app("sqlite://")
    with app.app_context():
        db.create_all()
        repo = MachineRepo()
        repo.seed_defaults()
        repo.create(machine_id="T01", line_id="L1", ideal_cycle_s=Decimal("60"))
        yield app
        db.session.remove()
        db.drop_all()


@pytest.fixture
def client(app):
    return app.test_client()