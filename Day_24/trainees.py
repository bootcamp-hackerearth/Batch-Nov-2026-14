from flask import Blueprint, request, jsonify
from api.extensions import db
from api.helpers import success, validate_trainee_payload, check_score
from api.models.trainee import Trainee
from api.exceptions import TraineeNotFoundError

trainees_bp = Blueprint('trainees', __name__)

def find_trainee(trainee_id):  # ONE lookup; raises -> the global handler returns the 404 JSON
    trainee = db.session.get(Trainee, trainee_id)
    if trainee is None:
        raise TraineeNotFoundError(trainee_id)
    return trainee

@trainees_bp.route('', methods=['GET'])
def list_trainees():
    page = request.args.get('page', default=1, type=int)
    per_page = request.args.get('per_page', default=10, type=int)
    stmt = db.select(Trainee)
    if request.args.get('status') == 'passing':
        stmt = stmt.where(Trainee.score >= 60)                                         # 1) filter
    total = db.session.scalar(db.select(db.func.count()).select_from(stmt.subquery()))  # filtered count
    rows = db.session.scalars(stmt.order_by(Trainee.id).limit(per_page).offset((page - 1) * per_page)).all()  # 2) paginate
    return jsonify({'status': 'success', 'data': [t.to_dict() for t in rows],
                    'page': page, 'per_page': per_page, 'total': total})

@trainees_bp.route('/<int:trainee_id>', methods=['GET'])
def get_trainee(trainee_id):
    return success(find_trainee(trainee_id).to_dict())

@trainees_bp.route('', methods=['POST'])
def create_trainee():
    data = request.get_json(silent=True)
    validate_trainee_payload(data)
    trainee = Trainee(name=data['name'], score=data['score'])
    db.session.add(trainee)
    db.session.commit()
    return success(trainee.to_dict(), 'created', 201)

@trainees_bp.route('/<int:trainee_id>', methods=['PUT'])
def replace_trainee(trainee_id):  # PUT = full payload required
    trainee = find_trainee(trainee_id)
    data = request.get_json(silent=True)
    validate_trainee_payload(data)
    trainee.name, trainee.score = data['name'], data['score']
    db.session.commit()
    return success(trainee.to_dict(), 'replaced')

@trainees_bp.route('/<int:trainee_id>', methods=['PATCH'])
def update_trainee(trainee_id):  # PATCH = only the fields sent
    trainee = find_trainee(trainee_id)
    data = request.get_json(silent=True) or {}
    if 'score' in data:
        check_score(data['score'])
        trainee.score = data['score']
    db.session.commit()
    return success(trainee.to_dict(), 'updated')

@trainees_bp.route('/<int:trainee_id>', methods=['DELETE'])
def delete_trainee(trainee_id):
    db.session.delete(find_trainee(trainee_id))
    db.session.commit()
    return '', 204
