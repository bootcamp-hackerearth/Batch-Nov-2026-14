import requests

BASE_URL = 'https://jsonplaceholder.typicode.com'


def prove_idempotency() -> None:
    print('=== IDEMPOTENCY: GET vs POST ===')
    get_1 = requests.get(f'{BASE_URL}/posts/1', timeout=5)
    get_2 = requests.get(f'{BASE_URL}/posts/1', timeout=5)
    print('GET 1 status:', get_1.status_code, '| title:', get_1.json()['title'])
    print('GET 2 status:', get_2.status_code, '| title:', get_2.json()['title'])
    assert get_1.json() == get_2.json()
    # Confirmed: Firing the exact same GET request twice returns identical responses
    # and leaves server state completely unchanged (GET is idempotent).

    new_post = {'title': 'Idempotency Check', 'body': 'Same payload', 'userId': 1}
    post_1 = requests.post(f'{BASE_URL}/posts', json=new_post, timeout=5)
    post_2 = requests.post(f'{BASE_URL}/posts', json=new_post, timeout=5)
    print('POST 1 status:', post_1.status_code, '| created id:', post_1.json().get('id'))
    print('POST 2 status:', post_2.status_code, '| created id:', post_2.json().get('id'))
    # Note: In a real stateful REST API, firing the same POST twice creates two separate
    # resources with two distinct IDs, proving POST is NOT idempotent. (Note: JSONPlaceholder
    # is a mock API that simulates creation and returns id=101 for every POST, whereas a
    # real database-backed API generates sequential/unique IDs like 101 and 102.)


def classify_status(code: int) -> str:
    family = code // 100
    if family == 2:
        return 'success'
    if family == 4:
        return 'client error'
    if family == 5:
        return 'server error'
    return 'unknown'


def trigger_status_codes() -> None:
    print('\n=== TRIGGERING & CLASSIFYING STATUS CODES ===')
    # 1. 200 OK (2xx success)
    r_200 = requests.get(f'{BASE_URL}/posts/1', timeout=5)
    print(f'{r_200.status_code} (2xx - OK: existing resource retrieved) -> {classify_status(r_200.status_code)}')

    # 2. 201 Created (2xx success)
    r_201 = requests.post(f'{BASE_URL}/posts', json={'title': 'New', 'body': 'Body', 'userId': 1}, timeout=5)
    print(f'{r_201.status_code} (2xx - Created: new resource created) -> {classify_status(r_201.status_code)}')

    # 3. 404 Not Found (4xx client error)
    r_404 = requests.get(f'{BASE_URL}/posts/999999', timeout=5)
    print(f'{r_404.status_code} (4xx - Not Found: resource ID does not exist) -> {classify_status(r_404.status_code)}')

    # 4. 400 Bad Request (4xx client error - malformed JSON syntax sent with application/json header)
    r_400 = requests.post(
        f'{BASE_URL}/posts',
        data='{malformed_json:',
        headers={'Content-Type': 'application/json'},
        timeout=5,
    )
    print(f'{r_400.status_code} (4xx - Bad Request: malformed JSON body) -> {classify_status(r_400.status_code)}')


# --- Stretch: Safe Retry Policy ---
def would_retry(method: str, status_code: int) -> bool:
    idempotent_methods = {'GET', 'PUT', 'DELETE'}
    transient_server_errors = {500, 502, 503, 504}
    return method.upper() in idempotent_methods and status_code in transient_server_errors


# Justification for three decisions in `would_retry`:
# 1. `would_retry('GET', 503) -> True`: GET is idempotent (read-only), and 503 Service
#    Unavailable is a transient server error, so retrying cannot corrupt or duplicate state.
# 2. `would_retry('POST', 503) -> False`: POST is non-idempotent—if the server processed
#    the first request before dropping the response, retrying would create duplicate records.
# 3. `would_retry('GET', 404) -> False`: 4xx codes indicate a client-side mistake (missing
#    resource or invalid input); retrying the exact same request will deterministically fail again.


if __name__ == '__main__':
    prove_idempotency()
    trigger_status_codes()

    print('\n=== STRETCH: RETRY DECISIONS ===')
    print("would_retry('GET', 503)  ->", would_retry('GET', 503))
    print("would_retry('POST', 503) ->", would_retry('POST', 503))
    print("would_retry('GET', 404)  ->", would_retry('GET', 404))

# Reflection:
# Automatically retrying every failed request three times is dangerous for `POST` (and
# non-idempotent `PATCH` operations like incrementing a counter). Because `POST` is not
# idempotent, a network timeout or 502/504 response can occur *after* the server has
# already committed the new record to the database; blind retries will then execute the
# creation three times, resulting in duplicate entries or multiple financial charges.