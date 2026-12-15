from flask import jsonify


def success(data=None, message=None, code=200):
    body = {
        "status": "success",
        "data": data
    }

    if message:
        body["message"] = message

    return jsonify(body), code


def failure(message, code=400):
    return jsonify({
        "status": "error",
        "data": None,
        "message": message
    }), code