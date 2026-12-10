import requests

POSTS_URL = "https://jsonplaceholder.typicode.com/posts"

def classify_status(code: int) -> str:
    """Return the status-code family in simple words."""
    if 200 <= code < 300:
        return "success"
    if 400 <= code < 500:
        return "client error"
    if 500 <= code < 600:
        return "server error"
    return "unknown"

def main():
    get_first = requests.get(POSTS_URL, timeout=5)
    get_second = requests.get(POSTS_URL, timeout=5)

    print("--- Idempotency check ---")
    print("First GET status:", get_first.status_code)
    print("Second GET status:", get_second.status_code)
    print("GET responses identical:", get_first.json() == get_second.json())

    payload = {
        "title": "Day 16 assignment",
        "body": "Testing POST idempotency",
        "userId": 1,
    }

    post_first = requests.post(POSTS_URL, json=payload, timeout=5)
    post_second = requests.post(POSTS_URL, json=payload, timeout=5)

    first_id = post_first.json().get("id")
    second_id = post_second.json().get("id")

    print("First POST returned id:", first_id)
    print("Second POST returned id:", second_id)

    # If the two POST requests return different IDs, that shows that two resources were created, which demonstrates why POST is not idempotent.
    # Note: JSONPlaceholder is a testing API and does not permanently save POST data; it may return the same simulated ID for repeated requests.

    existing_response = requests.get(f"{POSTS_URL}/1", timeout=5)  # 200
    missing_response = requests.get(f"{POSTS_URL}/999999", timeout=5)  # 404

    created_response = post_first

    # Use an invalid latitude value to send a malformed query to the public API.
    # Open-Meteo should reject this value with a 400 Bad Request response.
    malformed_response = requests.get(
        "https://api.open-meteo.com/v1/forecast",
        params={"latitude": 999, "longitude": 0, "current": "temperature_2m"},
        timeout=5,
    )

    responses = [
        ("200 - existing resource", existing_response),
        ("201 - resource created", created_response),
        ("404 - resource not found", missing_response),
        ("400 - invalid request parameter", malformed_response),
    ]

    print("\n--- Status codes ---")
    for label, response in responses:
        print(label + ":", response.status_code, "-", classify_status(response.status_code))

    print("\n--- Status classification tests ---")
    for _, response in responses:
        code = response.status_code
        print(code, "->", classify_status(code))

if __name__ == "__main__":
    main()

# Reflection:
# Automatically retrying every failed request can be dangerous for POST.
# If the first POST succeeded but its response was lost, retrying it may create a duplicate resource. GET, PUT and DELETE are idempotent, so repeating them does not change the final state in the same way.