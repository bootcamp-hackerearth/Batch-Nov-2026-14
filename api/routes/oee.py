from flask import Blueprint

oee_bp = Blueprint("oee", __name__)

@oee_bp.route("", methods=["GET"])
def get_oee():
    return {
        "message": "OEE endpoint"
    }