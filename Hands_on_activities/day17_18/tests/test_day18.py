import pytest
from api import create_app


@pytest.fixture
def client():
    app = create_app('config.TestConfig')
    return app.test_client()


def test_create_validation_and_conflict(client):
    # 1. Missing JSON body -> 400
    r1 = client.post('/api/v1/trainees')
    assert r1.status_code == 400
    assert r1.get_json()['message'] == 'request body must be valid JSON'

    # 2. Missing required fields -> 400
    r2 = client.post('/api/v1/trainees', json={})
    assert r2.status_code == 400
    assert r2.get_json()['message'] == 'name and score are required fields'

    # 3. String score rejected (Stretch) -> 400
    r3 = client.post('/api/v1/trainees', json={'name': 'Diana', 'score': '92'})
    assert r3.status_code == 400
    assert 'integer' in r3.get_json()['message']

    # 4. Out-of-range score -> 400
    r4 = client.post('/api/v1/trainees', json={'name': 'Diana', 'score': 200})
    assert r4.status_code == 400
    assert r4.get_json()['message'] == 'score must be 0-100, got 200'

    # 5. Valid creation -> 201
    r5 = client.post('/api/v1/trainees', json={'name': 'Diana', 'score': 88})
    assert r5.status_code == 201
    assert r5.get_json()['status'] == 'success'
    assert r5.get_json()['data']['name'] == 'Diana'

    # 6. Duplicate name -> 409 Conflict (Stretch)
    r6 = client.post('/api/v1/trainees', json={'name': 'diana', 'score': 90})
    assert r6.status_code == 409


def test_put_vs_patch_and_delete(client):
    # PUT with partial body fails validation -> 400
    r_put = client.put('/api/v1/trainees/1', json={'score': 85})
    assert r_put.status_code == 400

    # PATCH with partial body succeeds -> 200
    r_patch = client.patch('/api/v1/trainees/1', json={'score': 85})
    assert r_patch.status_code == 200
    assert r_patch.get_json()['data']['score'] == 85
    assert r_patch.get_json()['data']['name'] == 'Alice'

    # DELETE -> 204, then GET -> 404
    r_del = client.delete('/api/v1/trainees/2')
    assert r_del.status_code == 204
    assert client.get('/api/v1/trainees/2').status_code == 404


def test_filter_sort_and_pagination(client):
    resp = client.get('/api/v1/trainees?status=passing&sort_by=score&page=1&per_page=1')
    assert resp.status_code == 200
    body = resp.get_json()
    assert body['page'] == 1
    assert body['per_page'] == 1
    assert body['total'] >= 2
    assert len(body['data']) == 1