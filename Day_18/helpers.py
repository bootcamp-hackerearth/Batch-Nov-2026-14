from flask import jsonify

def validate_trainee_payload(data: dict | None) -> str | None:
    """Return an error message, or None if everything is fine."""
    if data is None:
        return 'request body must be valid JSON'
    if 'name' not in data or 'score' not in data:
        return 'name and score are required fields'
    if not isinstance(data['name'], str) or not data['name'].strip():
        return 'name must be a non-empty string'
    if not isinstance(data['score'], int):
        return 'score must be an integer'
    if not 0 <= data['score'] <= 100:
        return f"score must be 0-100, got {data['score']}"
    return None

def success(data=None, message=None, code=200):
    body = {'status': 'success', 'data': data}
    if message:
        body['message'] = message
    return jsonify(body), code

def failure(message, code=400):
    return jsonify({'status': 'error', 'data': None, 'message': message}), code
