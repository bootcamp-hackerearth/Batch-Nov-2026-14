import os
import pytest
from flask import url_for
from api import create_app
from config import MissingConfigError


@pytest.fixture
def client():
    app = create_app('config.TestConfig')
    return app.test_client()


def test_health_endpoint(client):
    resp = client.get('/health')
    assert resp.status_code == 200
    assert resp.get_json() == {'status': 'ok'}


def test_independent_app_instances():
    app1 = create_app('config.DevelopmentConfig')
    app2 = create_app('config.TestConfig')
    assert app1 is not app2
    assert app1.config['TESTING'] is False
    assert app2.config['TESTING'] is True


def test_production_config_fails_fast_when_env_missing(monkeypatch):
    monkeypatch.delenv('DATABASE_URL', raising=False)
    with pytest.raises(MissingConfigError, match='DATABASE_URL'):
        create_app('config.ProductionConfig')


def test_trainees_routes_and_auto_405(client):
    # GET list with query param
    r_list = client.get('/api/v1/trainees?status=active')
    assert r_list.status_code == 200
    assert r_list.get_json()['status_filter'] == 'active'

    # POST create -> 201
    r_post = client.post('/api/v1/trainees', json={'name': 'Alice'})
    assert r_post.status_code == 201

    # GET one -> 200
    r_get = client.get('/api/v1/trainees/7')
    assert r_get.status_code == 200
    assert r_get.get_json()['id'] == 7

    # PUT replace -> 200
    r_put = client.put('/api/v1/trainees/7', json={'name': 'Alice Updated'})
    assert r_put.status_code == 200

    # DELETE -> 204
    r_del = client.delete('/api/v1/trainees/7')
    assert r_del.status_code == 204

    # Automatic 405 on unlisted method
    r_405 = client.delete('/api/v1/trainees')
    assert r_405.status_code == 405

    # Stretch <path:filepath> converter with slashes
    r_path = client.get('/api/v1/trainees/files/2026/sprint2/report.pdf')
    assert r_path.status_code == 200
    assert r_path.get_json()['filepath'] == '2026/sprint2/report.pdf'


def test_batches_blueprint_and_url_for(client):
    r_batches = client.get('/api/v1/batches')
    assert r_batches.status_code == 200
    assert r_batches.get_json()['resource'] == 'batches'

    app_v1 = create_app('config.TestConfig')
    with app_v1.test_request_context():
        assert url_for('trainees.get_trainee', trainee_id=7) == '/api/v1/trainees/7'

    class V2TestConfig:
        TESTING = True
        API_PREFIX = '/api/v2'

    app_v2 = create_app(V2TestConfig)
    with app_v2.test_request_context():
        assert url_for('trainees.get_trainee', trainee_id=7) == '/api/v2/trainees/7'