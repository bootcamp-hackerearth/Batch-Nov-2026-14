from flask import Blueprint

home_bp = Blueprint("home", __name__)

@home_bp.route("/", methods=["GET"])
def index():
    return {"message": "Trainee API is running"}, 200