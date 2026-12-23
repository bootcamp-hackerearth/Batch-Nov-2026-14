from flask import Blueprint, request

trainees_bp = Blueprint("trainees", __name__)

@trainees_bp.route("", methods=["GET"])
def list_trainees():
    status = request.args.get("status")
    return {"data": [], "status_filter": status}, 200

@trainees_bp.route("", methods=["POST"])
def create_trainee():
    return {"message": "created"}, 201

@trainees_bp.route("/<int:trainee_id>", methods=["GET"])
def get_trainee(trainee_id: int):
    return {"id": trainee_id}, 200

@trainees_bp.route("/<int:trainee_id>", methods=["PUT"])
def replace_trainee(trainee_id: int):
    return {"id": trainee_id, "message": "replaced"}, 200

@trainees_bp.route("/<int:trainee_id>", methods=["DELETE"])
def delete_trainee(trainee_id: int):
    print(f"Deleting trainee: {trainee_id}")
    return "", 204

@trainees_bp.before_request
def log_trainee_request():
    print(f"Trainee Blueprint: {request.method} {request.path}")

# Reflection: status is a filter on the trainee collection, so it belongs in the query string (?status=active). The path identifies a resource, such as /trainees/7, while the query string filters the collection.

# Assignment 3 check: DELETE /api/v1/trainees returns 405 because the collection route only allows GET and POST. Response: 405 Method Not Allowed.
