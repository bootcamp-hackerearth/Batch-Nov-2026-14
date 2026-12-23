from flask import Blueprint

batches_bp = Blueprint("batches", __name__)

@batches_bp.route("", methods=["GET"])
def list_batches():
    return {"data": []}, 200