import requests

base = 'https://jsonplaceholder.typicode.com/posts'

def classify_status(code: int) -> str:
    first = code // 100  # first digit
    if first == 2: return 'success'
    if first == 4: return 'client error'
    if first == 5: return 'server error'
    return 'unknown'

# Part 1: GET twice -> identical responses (idempotent)
print(requests.get(base + '/1', timeout=5).json() == requests.get(base + '/1', timeout=5).json())  # True
# POST twice -> different ids? (jsonplaceholder returns a new id each time = not idempotent)
print(requests.post(base, json={'title': 'x'}, timeout=5).json()['id'])
print(requests.post(base, json={'title': 'x'}, timeout=5).json()['id'])


# Part 2: trigger different status codes
codes = {
    '200 OK (existing)': requests.get(base + '/1', timeout=5).status_code,
    '201 Created (POST)': requests.post(base, json={'title': 'x'}, timeout=5).status_code,
    '404 Not Found': requests.get(base + '/99999', timeout=5).status_code,
    '400 Bad Request': requests.get('https://httpbin.org/status/400', timeout=5).status_code,
}


# Part 3: classify every code we triggered
for label, code in codes.items():
    print(label, '->', code, classify_status(code))
