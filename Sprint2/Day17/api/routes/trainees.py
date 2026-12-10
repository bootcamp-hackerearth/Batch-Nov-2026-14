from flask import Flask, jsonify, request, Blueprint
trainees_bp = Blueprint("trainees", __name__)

# Hook attached only to trainees_bp
@trainees_bp.before_request
def log_trainee_request():
    print(f"[Trainees Hook] {request.method} {request.path}")

# List all trainees
@trainees_bp.route("", methods=["GET"])
def list_trainees():
    status = request.args.get("status")
    print(f"Query param status: {status}")
    return jsonify({"trainees": [], "filter_status": status}), 200

# Get one trainee
@trainees_bp.route("/<int:trainee_id>", methods=["GET"])
def get_trainee(trainee_id: int):
    print(f"Path param trainee_id: {trainee_id}")
    return jsonify({"trainee_id": trainee_id}), 200

# Create a trainee
@trainees_bp.route("", methods=["POST"])
def create_trainee():
    return jsonify({"message":"Trainee created"}), 201

# Replace a trainee
@trainees_bp.route("/<int:trainee_id>", methods=["PUT"])
def replace_trainee(trainee_id: int):
    print(f"Replacing trainee_id: {trainee_id}")
    return jsonify({"message": f"Trainee {trainee_id} replaced"}), 200

# Delete a trainee
@trainees_bp.route("/<int:trainee_id>", methods=["DELETE"])
def delete_trainee(trainee_id:int):
    print(f"Deleting trainee_id {trainee_id}")
    return "", 204

#--------------------------------------------------------------------
# Assignment:3 - Task:1 (checking for deletion using non defined url)
#--------------------------------------------------------------------
# proving the automatic 405
# command-----
# $ curl -i -X DELETE http://localhost:5000/api/v1/trainees
# Terminal output------
# HTTP/1.1 405 METHOD NOT ALLOWED
# Server: Werkzeug/3.1.3 Python/3.12.2
# Date: Thu, 10 Dec 2026 08:56:27 GMT
# Content-Type: text/html; charset=utf-8
# Allow: OPTIONS, POST, GET, HEAD
# Content-Length: 153
# Connection: close

# <!doctype html>
# <html lang=en>
# <title>405 Method Not Allowed</title>
# <h1>Method Not Allowed</h1>
# <p>The method is not allowed for the requested URL.</p> 