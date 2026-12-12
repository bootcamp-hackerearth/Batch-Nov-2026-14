from dataclasses import dataclass, field
from datetime import datetime, timezone
from flask import Flask, jsonify, request, Blueprint
trainees_bp = Blueprint("trainees", __name__)

@dataclass
class Trainee:
    id: int
    name: str
    score: int
    joined: datetime = field(default_factory=lambda: datetime.now(timezone.utc))
    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "name": self.name,
            "score": self.score,
            "joined": self.joined.isoformat(),
        }
# in memory store with sample trainees
TRAINEES: list[Trainee] = [
    Trainee(id=1, name="Parvathy", score=99),
    Trainee(id=2, name="Athira", score=95),
]

def success(data=None, message=None, code=200, **extra):
    payload = {"status": "success", "data": data, "message": message}
    payload.update(extra)
    return jsonify(payload), code 

def failure(message, code=400):
    return jsonify({"status":"error", "data":None, "message": message}), code 

def find_trainee(trainee_id: int) -> Trainee | None:
  return next((t for t in TRAINEES if t.id == trainee_id), None)

# Hook attached only to trainees_bp
@trainees_bp.before_request
def log_trainee_request():
    print(f"[Trainees Hook] {request.method} {request.path}")

def validate_trainee_payload(data: dict | None) -> str | None:
    # Rule 1: Body should be present (must be a json object/dict)
    if data is None or not isinstance(data, dict):
        return "request body is required"

    # Rule 2: 'name' and 'score' both should be present
    if "name" not in data or "score" not in data:
        return "name and score are required fields"

    # Rule 3: 'name' has to be a non empty string
    name = data["name"]
    if not isinstance(name, str) or not name.strip():
        return "name must be a non empty string"

    # Rule 4: 'score' is an int in the range 0-100
    score = data["score"]
    if isinstance(score,bool) or not isinstance(score, int):
        return f"score must be an integer, got {type(score).__name__}"
    if not(0 <= score <= 100):
        return f"score must be 0-100, got {score}"
    return None


def validate_partial_payload(data: dict | None) -> str | None:
    # Rule 1: Body should be present (must be a json object/dict)
    if data is None or not isinstance(data, dict) or not data:
        return "request body with atleast one field is required"

    # Rule 2: 'name' and 'score' both should be present
    if "name" not in data and "score" not in data:
        return "atleast one of name or score must be provided"

    # Rule 3: 'name' has to be a non empty string
    if "name" in data:
        name = data["name"]
        if not isinstance(name, str) or not name.strip():
            return "name must be a non empty string"
    
    # Rule 4: 'score' is an int in the range 0-100
    if "score" in data:
        score = data["score"]
        if isinstance(score,bool) or not isinstance(score, int):
            return f"score must be an integer, got {type(score).__name__}"
        if not(0 <= score <= 100):
            return f"score must be 0-100, got {score}"
    return None

# List all trainees
@trainees_bp.route("", methods=["GET"])
def list_trainees():
    status = request.args.get("status")
    sort_by = request.args.get("sort_by")
    page = request.args.get("page", default=1, type=int)
    per_page = request.args.get("per_page", default=10, type=int)
    if page < 1 or per_page<1:
        return failure("page and per_page must be positive integers", cpde=400)
    filtered = list(TRAINEES)
    if status == "passing":
        filtered = [t for t in filtered if t.score >= 60]
    elif status is not None:
        return failure(f"Unknown status filter: '{status}', code=400")
    if sort_by is not None:
        if sort_by == "score":
            filtered.sort(key=lambda t: t.score, reverse=True)
        elif sort_by == "name":
            filtered.sort(key=lambda t: t.name.lower())
        else:
            return failure(f"Invalid sort_by value: '{sort_by}'. Allowed score, name", code=400)
    total=len(filtered)
    start = (page-1) * per_page
    end = start + per_page
    paginated = filtered[start:end]
    return success(data=[t.to_dict() for t in paginated], page=page, per_page=per_page, total=total)

# Get one trainee
@trainees_bp.route("/<int:trainee_id>", methods=["GET"])
def get_trainee(trainee_id: int):
    trainee = find_trainee(trainee_id)
    if not trainee:
        return failure(f"Trainee {trainee_id} not found", code=404)
    return success(data=trainee.to_dict())

# Create a trainee
@trainees_bp.route("", methods=["POST"])
def create_trainee():
    data = request.get_json(silent=True)
    error = validate_trainee_payload(data)
    if error:
        return failure(error, code=400)
    clean_name = data["name"].strip()
    if any(t.name.lower() == clean_name.lower() for t in TRAINEES):
        return failure(f"Trainee '{clean_name}' already exists", code=409)
    next_id = max((t.id for t in TRAINEES), default=0) + 1
    new_trainee = Trainee(id=next_id, name=data["name"].strip(), score=data["score"])
    TRAINEES.append(new_trainee)
    return success(data=new_trainee.to_dict(), message="Trainee created", code=201)
    # return success(data=data, message="Trainee created", code=201)

# Replace a trainee
@trainees_bp.route("/<int:trainee_id>", methods=["PUT"])
def replace_trainee(trainee_id: int):
    trainee = find_trainee(trainee_id)
    if not trainee:
        return failure(f"Trainee {trainee_id} not found", code=404)
    data = request.get_json(silent=True)
    error = validate_trainee_payload(data)
    if error:
        return failure(error, code=400)
    trainee.name = data["name"].strip()
    trainee.score = data["score"]
    return success(data=trainee.to_dict(), message=f"Trainee {trainee_id} replaced")

# Patch update
@trainees_bp.route("/<int:trainee_id>", methods=["PATCH"])
def update_trainee(trainee_id: int):
    trainee = find_trainee(trainee_id)
    if not trainee:
        return failure(f"Trainee {trainee_id} not found", code=404)
    data = request.get_json(silent=True)
    error=validate_partial_payload(data)
    if error:
        return failure(error, code=400)
    if "name" in data:
        trainee.name = data["name"].strip()
    if "score" in data:
        trainee.score = data["score"]
    return success(data=trainee.to_dict(), message=f"Trainee {trainee_id} updated")

# Delete a trainee
@trainees_bp.route("/<int:trainee_id>", methods=["DELETE"])
def delete_trainee(trainee_id:int):
    trainee = find_trainee(trainee_id)
    if not trainee:
        return failure(f"Trainee {trainee_id} not found", code=404)
    TRAINEES.remove(trainee)
    return "", 204


#---------------------------------------------------------------------------------
# Assignment:1 - Task:1 (Checking outcomes for request with body and without body)
#---------------------------------------------------------------------------------
# command : Request with body
# "r1=requests.post(url, json={'name': 'Parvathy', 'track': 'Python'}); "
# "print('WITH body:', r1.status_code, r1.json()); "
# Response :
# WITH body: 200 {'Recieved': {'name': 'Parvathy', 'track': 'Python'}}

# command : Request without body
# "r2=requests.post(url); "
# "print('WITHOUT body:', r2.status_code, r2.json())"
# Response :
# WITHOUT body: 200 {'Recieved': None}


#----------------------------------------------------------------------------------
# Assignment:1 - Task:2 (Triggering all 4 distinct error conditions)
#----------------------------------------------------------------------------------
# command for triggering 4 distinct errors : 
# payloads=[None, {}, {'name': '   ', 'score': 85}, {'name': 'Alice', 'score': 200}]; 
# [print(p, '-->', 
# r.status_code, r.json()) for p in payloads for r in [requests.post(url, json=p)]]"
# Triggered error messages : 
# 1. None --> 400 {'error': 'request body is required'}
# 2. {} --> 400 {'error': 'name and score are required fields'}
# 3. {'name': '   ', 'score': 85} --> 400 {'error': 'name must be a non empty string'}
# 4. {'name': 'Alice', 'score': 200} --> 400 {'error': 'score must be 0-100, got 200'}


#------------------------------------------------------------------------------------------------
# Assignment:2 - Task:1 (Proof for envelope is identical in shape for success and error response)
#------------------------------------------------------------------------------------------------
# command for success response :
# print('SUCCESS:', requests.post(url, json={'name': 'Alice', 'score': 90}).json());
# Response :
# SUCCESS: {'data': {'name': 'Alice', 'score': 90}, 'message': 'Trainee created', 'status': 'success'}

# command for error response : 
# print('ERROR:', requests.post(url, json={}).json())"
# Response :
# ERROR: {'data': None, 'message': 'name and score are required fields', 'status': 'error'}


#------------------------------------------------------------------
# Assignment:2 - Task:2 (Triggering TypeError)
#------------------------------------------------------------------
# Calling jsonify(TRAINEES[0]) without .to_dict() raised:
# json.dumps(TRAINEES[0])"
# Terminal Output :
# TypeError: Object of type Trainee is not JSON serializable


#-----------------------------------------------------------------------
# Assignment:3 - Task:1
#-----------------------------------------------------------------------
# command for checking put : 
# r_put=requests.put(url, json={'score': 85}); 
# print('PUT:', r_put.status_code, r_put.json()); 
# Terminal Output : 
# PUT: 400 {'data': None, 'message': 'name and score are required fields', 'status': 'error'}

# command for checking patch : 
# r_patch=requests.patch(url, json={'score': 85}); 
# print('PATCH:', r_patch.status_code, r_patch.json())"
# Terminal Output : 
# PATCH: 200 {'data': {'id': 1, 'joined': '2026-12-11T09:26:40.752190+00:00', 'name': 'Parvathy', 'score': 85}, 'message': 'Trainee 1 updated', 'status': 'success'}


#--------------------------------------------------------------
# Assignment:4 - Task:1  (Proof: Wrong Order vs Correct Order)
#--------------------------------------------------------------
# wrong order (paginate first then filter) :
# If the first record in TRAINEES fails (score < 60), slicing page=1&per_page=1 grabs only that
# failing record, and filtering afterward returns an empty list (`data: []`) while reporting
# an unfiltered `total` (e.g., 3), misleading the client into thinking Page 1 has no passing trainees.

# correct order (filter first then paginate) :
# GET /api/v1/trainees?status=passing&page=1&per_page=1
# {
#   "data": [
#     {
#       "id": 1,
#       "joined": "2026-12-11T09:48:30.758293+00:00",
#       "name": "Parvathy",
#       "score": 99
#     }
#   ],
#   "message": null,
#   "page": 1,
#   "per_page": 1,
#   "status": "success",
#   "total": 2
# }