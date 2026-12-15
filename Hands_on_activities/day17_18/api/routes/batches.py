from flask import Blueprint, jsonify

batches_bp = Blueprint('batches', __name__)


@batches_bp.route('', methods=['GET'])
def list_batches():
    return jsonify({
        'data': [],
        'resource': 'batches',
    }), 200