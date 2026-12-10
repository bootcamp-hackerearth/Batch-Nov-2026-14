from flask import Blueprint, request

trainees_bp = Blueprint('trainees', __name__)

@trainees_bp.before_request
def log_request():  # runs ONLY for trainees routes
    print(f'LOG: {request.method} {request.path}')

@trainees_bp.route('', methods=['GET'])
def list_trainees():
    status = request.args.get('status')  # ?status=active (optional filter)
    return {'data': [], 'status_filter': status}

@trainees_bp.route('/<int:trainee_id>', methods=['GET'])
def get_trainee(trainee_id: int):
    return {'id': trainee_id}

@trainees_bp.route('', methods=['POST'])
def create_trainee():
    return {'message': 'created'}, 201

@trainees_bp.route('/<int:trainee_id>', methods=['PUT'])
def replace_trainee(trainee_id: int):
    return {'message': f'trainee {trainee_id} replaced'}, 200

@trainees_bp.route('/<int:trainee_id>', methods=['DELETE'])
def delete_trainee(trainee_id: int):
    return '', 204  # 204 = success, no body
