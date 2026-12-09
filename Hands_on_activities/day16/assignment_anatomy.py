import requests

BASE_URL = 'https://jsonplaceholder.typicode.com'


def inspect_get_anatomy() -> None:
    resp = requests.get(f'{BASE_URL}/posts/1', timeout=5)

    print('=== OUTGOING REQUEST ANATOMY ===')
    print(f'[Request Method]  {resp.request.method}')
    print(f'[Request URL/Path] {resp.request.url}')
    print(f'[Request Headers] {dict(resp.request.headers)}')
    print(f'[Request Body]    {resp.request.body}')

    print('\n=== INCOMING RESPONSE ANATOMY ===')
    print(f'[Status Line]     {resp.status_code} {resp.reason}')
    print(f'[Response Headers] {dict(resp.headers)}')
    print(f'[Response Body]   {resp.json()}')


def compare_post_headers() -> None:
    payload = {'title': 'REST Anatomy', 'body': 'Testing headers', 'userId': 1}

    resp_json = requests.post(f'{BASE_URL}/posts', json=payload, timeout=5)
    resp_data = requests.post(f'{BASE_URL}/posts', data=payload, timeout=5)

    print('\n=== POST Content-Type COMPARISON ===')
    print("With json= ->", resp_json.request.headers.get('Content-Type'))
    print("With data= ->", resp_data.request.headers.get('Content-Type'))

    # Recorded difference:
    # - `json=payload` automatically serializes the dict to a JSON string and sets
    #   `Content-Type: application/json`.
    # - `data=payload` form-encodes the dict and sets
    #   `Content-Type: application/x-www-form-urlencoded`, which causes JSON-only
    #   APIs (like Flask's `request.get_json()`) to fail or return `None`.

    # Response & Accept headers note:
    # - The single response header that tells us the body's format on the way back is
    #   `Content-Type` (e.g., `'application/json; charset=utf-8'`).
    # - The request header that tells the server what format WE want back is `Accept`
    #   (e.g., `headers={'Accept': 'application/json'}`).


def stretch_content_negotiation() -> None:
    resp_xml = requests.get(
        f'{BASE_URL}/posts/1',
        headers={'Accept': 'application/xml'},
        timeout=5,
    )
    print('\n=== STRETCH: CONTENT NEGOTIATION ===')
    print('Sent Accept: application/xml')
    print('Received Content-Type:', resp_xml.headers.get('Content-Type'))
    # Note on jsonplaceholder & content negotiation:
    # JSONPlaceholder ignores `Accept: application/xml` and still returns
    # `Content-Type: application/json; charset=utf-8` because it only supports JSON.
    # Under strict HTTP content negotiation, a server either honors the requested format
    # by returning `Content-Type: application/xml` or rejects it with `406 Not Acceptable`.


if __name__ == '__main__':
    inspect_get_anatomy()
    compare_post_headers()
    stretch_content_negotiation()

# Reflection:
# Inspecting `resp.request` before `resp` lets you verify the exact wire request
# `requests` actually sent (final URL with query params, auto-generated `Content-Type`,
# `Authorization` headers, and serialized body). This immediately rules out client-side
# bugs—such as sending form-encoded `data=` instead of `json=` or malformed URLs—so
# you know whether the issue is in your client code or on the server side.