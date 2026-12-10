import requests

POSTS_URL = "https://jsonplaceholder.typicode.com/posts"


def main():
    response = requests.get(f"{POSTS_URL}/1", timeout=5)

    print("--- GET request and response ---")
    print("Request method:", response.request.method)
    print("Request path / URL:", response.request.url)
    print("Request headers:", dict(response.request.headers))

    print("Response status line:", response.status_code, response.reason)
    print("Response headers:", dict(response.headers))
    print("Response body:", response.json())

    payload = {
        "title": "Day 16",
        "body": "Learning HTTP and REST",
        "userId": 1,
    }

    json_response = requests.post(POSTS_URL, json=payload, timeout=5)
    data_response = requests.post(POSTS_URL, data=payload, timeout=5)

    json_content_type = json_response.request.headers.get("Content-Type")
    data_content_type = data_response.request.headers.get("Content-Type")

    print("\n--- POST Content-Type comparison ---")
    print("Content-Type sent with json=:", json_content_type)
    print("Content-Type sent with data=:", data_content_type)

    # json= sends the payload as JSON and automatically sets Content-Type to application/json.
    # data= sends dictionary data as form-encoded data by default, so its Content-Type is application/x-www-form-urlencoded.

    # Content-Type tells us the format of the response body.
    # Accept tells the server what response format the client wants.

if __name__ == "__main__":
    main()

# Reflection:
# Inspecting response.request helps check what the client actually sent: the method, URL and headers. This helps rule out client-side request mistakes before assuming that the server is the problem.