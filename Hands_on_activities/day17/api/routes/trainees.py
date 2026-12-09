from flask import Blueprint, jsonify, request

trainees_bp = Blueprint('trainees', __name__)


@trainees_bp.before_request
def log_trainee_request() -> None:
    """Blueprint-scoped hook: runs ONLY for routes registered on trainees_bp."""
    print(f'[TRAINEES HOOK] {request.method} {request.path}')


@trainees_bp.route('', methods=['GET'])
def list_trainees():
    status_filter = request.args.get('status')
    return jsonify({
        'data': [],
        'status_filter': status_filter,
    }), 200


@trainees_bp.route('', methods=['POST'])
def create_trainee():
    payload = request.get_json(silent=True) or {}
    return jsonify({
        'message': 'created',
        'received': payload,
    }), 201


@trainees_bp.route('/<int:trainee_id>', methods=['GET'])
def get_trainee(trainee_id: int):
    return jsonify({
        'id': trainee_id,
    }), 200


@trainees_bp.route('/<int:trainee_id>', methods=['PUT'])
def replace_trainee(trainee_id: int):
    payload = request.get_json(silent=True) or {}
    return jsonify({
        'id': trainee_id,
        'message': 'replaced',
        'received': payload,
    }), 200


@trainees_bp.route('/<int:trainee_id>', methods=['DELETE'])
def delete_trainee(trainee_id: int):
    return '', 204


# Stretch (Assignment 3): <path:filepath> converter allows slashes in the URL segment
@trainees_bp.route('/files/<path:filepath>', methods=['GET'])
def get_trainee_file(filepath: str):
    return jsonify({
        'filepath': filepath,
    }), 200


# Automatic 405 Proof (Assignment 3, Task 1.3):
# Request:  curl -i -X DELETE http://127.0.0.1:5000/api/v1/trainees
# Response: HTTP/1.1 405 METHOD NOT ALLOWED
#           {"error": "Method Not Allowed", "message": "The method is not allowed for the requested URL."}
#
# Reflection (Assignment 3):
# Following Day 16's resource-vs-filter distinction, path segments identify WHICH
# resource you are addressing (e.g., `/trainees/7` selects trainee #7), whereas
# query parameters filter or narrow a collection (e.g., `/trainees?status=active`).
# Putting `active` in the path (`/trainees/active`) would collide with `<int:trainee_id>`
# and falsely treat a filter state as a sub-resource identifier.