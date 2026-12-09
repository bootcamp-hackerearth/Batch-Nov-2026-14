import requests
# 1. Make a GET request
url = "https://jsonplaceholder.typicode.com/posts/1"
resp = requests.get(url)

# Request details
print("========== REQUEST DETAILS ==========")
print("Method:", resp.request.method)
print("URL:", resp.request.url)
print("Request Headers:", dict(resp.request.headers))

# Response details
print("\n========== RESPONSE DETAILS ==========")
print("Status Code:", resp.status_code)
print("Response Headers:", dict(resp.headers))
print("Response Body:", resp.json())


# 2. Make a POST request using json=
print("\n========== POST USING JSON ==========")
post_url = "https://jsonplaceholder.typicode.com/posts"
payload = {
    "title": "Python HTTP Assignment",
    "body": "Learning REST API",
    "userId": 1
}
json_resp = requests.post(post_url, json=payload)
print("Status Code:", json_resp.status_code)
print("Response Body:", json_resp.json())
print("Content-Type Sent:",
      json_resp.request.headers.get("Content-Type"))

# Make a POST request using data=
print("\n========== POST USING DATA ==========")
data_resp = requests.post(post_url, data=payload)
print("Status Code:", data_resp.status_code)
print("Response Body:", data_resp.json())
print("Content-Type Sent:",
      data_resp.request.headers.get("Content-Type"))

# Difference:
# json= sends JSON data with application/json.
# data= sends form-encoded data 

# 3. Headers controlling the response format:
# Accept: tells the server which response format the client prefers.
# Content-Type: tells the server the format of the request body.
