import requests


# Part 1: GET request, each printed line labelled with its anatomy part
resp = requests.get('https://jsonplaceholder.typicode.com/posts/1', timeout=5)
print('METHOD       :', resp.request.method)
print('PATH / URL   :', resp.request.url)
print('REQ HEADERS  :', dict(resp.request.headers))
print('STATUS LINE  :', resp.status_code)
print('RESP HEADERS :', dict(resp.headers))
print('BODY         :', resp.json())


# Part 2: json= vs data=
url = 'https://jsonplaceholder.typicode.com/posts'
a = requests.post(url, json={'title': 'x'}, timeout=5)
b = requests.post(url, data={'title': 'x'}, timeout=5)
print(a.request.headers['Content-Type'])      # application/json
print(b.request.headers.get('Content-Type'))  # application/x-www-form-urlencoded
# Difference: json= sets Content-Type to application/json; data= sends form encoding.


# Part 3: Content-Type (response) told me the body format.
# The Accept header would tell the server which format I want back.
# Reflection: seeing my own request lets me rule out MY mistakes (wrong method, URL, headers) before blaming the server.
