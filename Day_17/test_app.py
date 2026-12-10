from api import create_app

def test_two_independent_apps():
    a = create_app('config.DevelopmentConfig')
    b = create_app('config.TestConfig')
    assert a.config['DEBUG'] is True      # dev has DEBUG
    assert b.config['TESTING'] is True    # test has TESTING
    assert a.config['TESTING'] is False   # ...and they don't share settings

def test_routes_and_405():
    client = create_app('config.TestConfig').test_client()
    assert client.get('/api/v1/trainees?status=active').status_code == 200
    assert client.post('/api/v1/trainees').status_code == 201
    assert client.delete('/api/v1/trainees/7').status_code == 204
    assert client.delete('/api/v1/trainees').status_code == 405  # automatic 405
    assert client.patch('/api/v1/trainees/7').status_code == 405
    assert client.get('/api/v1/batches').status_code == 200

def test_url_for():
    app = create_app('config.TestConfig')
    with app.test_request_context():
        from flask import url_for
        assert url_for('trainees.get_trainee', trainee_id=7) == '/api/v1/trainees/7'
