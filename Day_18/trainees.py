from flask import Blueprint, request, jsonify
from api.helpers import success, failure, validate_trainee_payload
from api.models.trainee import Trainee

trainees_bp = Blueprint('trainees', __name__)
TRAINEES = [Trainee(1, 'Alice', 92), Trainee(2, 'Bob', 55)]  # mock data
next_id = 3

def find_trainee(trainee_id):  # ONE lookup used by every id route
    return next((t for t in TRAINEES if t.id == trainee_id), None)

@trainees_bp.route('', methods=['GET'])
def list_trainees():
    passing = request.args.get('status') == 'passing'
    page = request.args.get('page', default=1, type=int)
    per_page = request.args.get('per_page', default=10, type=int)
    filtered = [t for t in TRAINEES if t.score >= 60] if passing else TRAINEES  # 1) filter
    start = (page - 1) * per_page
    items = [t.to_dict() for t in filtered[start:start + per_page]]            # 2) paginate
    return jsonify({'status': 'success', 'data': items, 'page': page,
                    'per_page': per_page, 'total': len(filtered)})

@trainees_bp.route('/<int:trainee_id>', methods=['GET'])
def get_trainee(trainee_id):
    t = find_trainee(trainee_id)
    return success(t.to_dict()) if t else failure('trainee not found', 404)

@trainees_bp.route('', methods=['POST'])
def create_trainee():
    global next_id
    data = request.get_json(silent=True)
    error = validate_trainee_payload(data)
    if error:
        return failure(error, 400)
    t = Trainee(next_id, data['name'], data['score'])
    TRAINEES.append(t)
    next_id += 1
    return success(t.to_dict(), 'created', 201)

@trainees_bp.route('/<int:trainee_id>', methods=['PUT'])
def replace_trainee(trainee_id):  # PUT = full payload required
    t = find_trainee(trainee_id)
    if t is None:
        return failure('trainee not found', 404)
    data = request.get_json(silent=True)
    error = validate_trainee_payload(data)
    if error:
        return failure(error, 400)
    t.name, t.score = data['name'], data['score']
    return success(t.to_dict(), 'replaced')

@trainees_bp.route('/<int:trainee_id>', methods=['PATCH'])
def update_trainee(trainee_id):  # PATCH = only the fields sent
    t = find_trainee(trainee_id)
    if t is None:
        return failure('trainee not found', 404)
    data = request.get_json(silent=True) or {}
    if 'score' in data:
        if not isinstance(data['score'], int) or not 0 <= data['score'] <= 100:
            return failure('score must be 0-100', 400)
        t.score = data['score']
    return success(t.to_dict(), 'updated')

@trainees_bp.route('/<int:trainee_id>', methods=['DELETE'])
def delete_trainee(trainee_id):
    t = find_trainee(trainee_id)
    if t is None:
        return failure('trainee not found', 404)
    TRAINEES.remove(t)
    return '', 204
