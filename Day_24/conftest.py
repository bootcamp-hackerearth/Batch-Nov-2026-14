import pytest
from api import create_app
from api.extensions import db

@pytest.fixture
def app():
    app = create_app('config.TestConfig')
    with app.app_context():
        db.create_all()       # fresh tables before every test
        yield app
        db.session.remove()
        db.drop_all()         # nothing left behind after every test

@pytest.fixture
def client(app):
    return app.test_client()
