
URL = '/api/v1/trainees'

def make(client, name='Alice', score=92):
    return client.post(URL, json={'name': name, 'score': score})

def test_list_trainees_empty(client):
    r = client.get(URL)
    assert r.status_code == 200 and r.get_json()['data'] == [] and r.get_json()['total'] == 0

def test_create_trainee(client):
    r = make(client)
    assert r.status_code == 201 and r.get_json()['data']['name'] == 'Alice'

def test_lifecycle(client):                                  # create -> get -> update -> delete -> 404
    tid = make(client).get_json()['data']['id']
    assert client.get(f'{URL}/{tid}').get_json()['data']['score'] == 92
    r = client.patch(f'{URL}/{tid}', json={'score': 50})
    assert r.status_code == 200 and r.get_json()['data']['score'] == 50
    assert client.delete(f'{URL}/{tid}').status_code == 204
    assert client.get(f'{URL}/{tid}').status_code == 404

