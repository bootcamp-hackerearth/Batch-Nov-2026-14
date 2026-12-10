import pytest
from api import create_app
from api.models.trainee import Trainee
from api.routes import trainees

@pytest.fixture
def client():
    trainees.TRAINEES[:] = [Trainee(1, 'Alice', 92), Trainee(2, 'Bob', 55)]  # fresh data
    trainees.next_id = 3
    return create_app('config.TestConfig').test_client()

def test_validation_messages(client):
    url = '/api/v1/trainees'
    assert client.post(url).get_json()['message'] == 'request body must be valid JSON'
    assert client.post(url, json={}).get_json()['message'] == 'name and score are required fields'
    assert client.post(url, json={'name': '', 'score': 5}).get_json()['message'] == 'name must be a non-empty string'
    assert client.post(url, json={'name': 'A', 'score': 200}).get_json()['message'] == 'score must be 0-100, got 200'

def test_create_get_delete(client):
    r = client.post('/api/v1/trainees', json={'name': 'Cara', 'score': 70})
    assert r.status_code == 201 and r.get_json()['data']['id'] == 3
    assert client.get('/api/v1/trainees/3').status_code == 200
    assert client.delete('/api/v1/trainees/3').status_code == 204
    assert client.get('/api/v1/trainees/3').status_code == 404

def test_put_vs_patch(client):
    assert client.put('/api/v1/trainees/1', json={'score': 85}).status_code == 400
    r = client.patch('/api/v1/trainees/1', json={'score': 85})
    assert r.status_code == 200 and r.get_json()['data']['name'] == 'Alice'

def test_filter_then_paginate(client):
    body = client.get('/api/v1/trainees?status=passing&page=1&per_page=1').get_json()
    assert body['total'] == 1 and len(body['data']) == 1  # total = FILTERED count
