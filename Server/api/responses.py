from flask import jsonify


def success(data=None, message="Success", code=200):
    if isinstance(data, dict) and "message" in data:
        data = dict(data)
        message = data.pop("message")
        data = data or None

    return jsonify({
        "data": data,
        "message": message,
        "status_code": code
    }), code


def error(message, code=400):
    return jsonify({
        "data": None,
        "message": message,
        "status_code": code
    }), code
