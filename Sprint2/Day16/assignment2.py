import requests
BASE_URL = "https://jsonplaceholder.typicode.com"

# 1. Test GET idempotency
print("========== GET IDEMPOTENCY ==========")
url = f"{BASE_URL}/posts/1"
response1 = requests.get(url)
response2 = requests.get(url)
print("First GET:", response1.json())
print("Second GET:", response2.json())
print("Both GET responses are identical:",
      response1.json() == response2.json())
# GET is idempotent because repeating the same request does not change server state.

# Test POST idempotency
print("\n========== POST IDEMPOTENCY ==========")
post_url = f"{BASE_URL}/posts"
payload = {
    "title": "Testing POST",
    "body": "Checking idempotency",
    "userId": 1
}
post1 = requests.post(post_url, json=payload)
post2 = requests.post(post_url, json=payload)
print("First POST status:", post1.status_code)
print("First POST ID:", post1.json().get("id"))
print("Second POST status:", post2.status_code)
print("Second POST ID:", post2.json().get("id"))
# POST is generally not idempotent because repeating it can create multiple resources.


# 2. Trigger different HTTP status codes
print("\n========== STATUS CODES ==========")

# 200 - Existing resource
r200 = requests.get(f"{BASE_URL}/posts/1")
print("200:", r200.status_code, "- Success: Existing resource")

# 201 - Successful POST
r201 = requests.post(post_url, json=payload)
print("201:", r201.status_code, "- Success: Resource created")

# 404 - Resource not found
r404 = requests.get(f"{BASE_URL}/invalid-resource")
print("404:", r404.status_code, "- Client Error: Resource not found")

# 400 - Bad Request
# This endpoint intentionally returns HTTP 400.
r400 = requests.get("https://httpbin.org/status/400")
print("400:", r400.status_code, "- Client Error: Bad request")


# 3. Classify status codes
def classify_status(code: int) -> str:
    if 200 <= code < 300:
        return "success"
    elif 400 <= code < 500:
        return "client error"
    elif 500 <= code < 600:
        return "server error"
    else:
        return "unknown"
print("\n========== STATUS CLASSIFICATION ==========")
codes = [
    r200.status_code, r201.status_code, r404.status_code, r400.status_code
]
for code in codes:
    print(f"classify_status({code}) --> '{classify_status(code)}'")