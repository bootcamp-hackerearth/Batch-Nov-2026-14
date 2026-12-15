from typing import Any
from flask import Blueprint, jsonify, request
from api.models.trainee import Trainee

trainees_bp = Blueprint('trainees', __name__)

# In-memory store (Milestone 4 mock data)
TRAINEES: list[Trainee] = [
    Trainee(id=1, name='Alice', score=92),
    Trainee(id=2, name='Bob', score=55),
    Trainee(id=3, name='Charlie', score=78),
]
_next_id: int = 4


# --- Envelope Helpers (Assignment 2) ---
def success(data: Any = None, message: str | None = None, code: int = 200):
    body: dict[str, Any] = {'status': 'success', 'data': data}
    if message is not None:
        body['message'] = message
    return jsonify(body), code


def failure(message: str, code: int = 400):
    return jsonify({'status': 'error', 'data': None, 'message': message}), code


# --- Lookup & Validation Helpers (Assignments 1 & 3) ---
def find_trainee(trainee_id: int) -> Trainee | None:
    return next((t for t in TRAINEES if t.id == trainee_id), None)


def _is_strict_int(value: Any) -> bool:
    """Reject strings like '92' and booleans (since bool subclasses int in Python)."""
    return isinstance(value, int) and not isinstance(value, bool)


def validate_trainee_payload(data: dict[str, Any] | None) -> str | None:
    """Return an error message, or None if the full payload is valid."""
    if data is None or not isinstance(data, dict):
        return 'request body must be valid JSON'
    if 'name' not in data or 'score' not in data:
        return 'name and score are required fields'
    if not isinstance(data['name'], str) or not data['name'].strip():
        return 'name must be a non-empty string'
    if len(data['name'].strip()) > 50:
        return 'name must be 50 characters or fewer'
    if not _is_strict_int(data['score']):
        return f"score must be an integer, got {type(data['score']).__name__}"
    if not 0 <= data['score'] <= 100:
        return f"score must be 0-100, got {data['score']}"
    return None


# --- CRUD Routes (Assignments 1–4) ---
@trainees_bp.route('', methods=['GET'])
def list_trainees():
    # 1. Filter FIRST
    status = request.args.get('status')
    if status == 'passing':
        filtered = [t for t in TRAINEES if t.score >= 60]
    elif status == 'failing':
        filtered = [t for t in TRAINEES if t.score < 60]
    else:
        filtered = list(TRAINEES)

    # 2. Sort SECOND (Assignment 4 Stretch: ?sort_by=score or ?sort_by=name)
    sort_by = request.args.get('sort_by')
    if sort_by is not None:
        if sort_by == 'score':
            filtered = sorted(filtered, key=lambda t: (-t.score, t.name.lower()))
        elif sort_by == 'name':
            filtered = sorted(filtered, key=lambda t: t.name.lower())
        else:
            return failure("sort_by must be 'score' or 'name'", code=400)

    # 3. Paginate LAST (total reflects the FILTERED count)
    page = request.args.get('page', default=1, type=int)
    per_page = request.args.get('per_page', default=10, type=int)
    if page < 1 or per_page < 1:
        return failure('page and per_page must be >= 1', code=400)

    total = len(filtered)
    start = (page - 1) * per_page
    page_items = filtered[start:start + per_page]

    return jsonify({
        'status': 'success',
        'data': [t.to_dict() for t in page_items],
        'page': page,
        'per_page': per_page,
        'total': total,
    }), 200


@trainees_bp.route('/<int:trainee_id>', methods=['GET'])
def get_trainee(trainee_id: int):
    trainee = find_trainee(trainee_id)
    if trainee is None:
        return failure('trainee not found', code=404)
    return success(data=trainee.to_dict(), code=200)


@trainees_bp.route('', methods=['POST'])
def create_trainee():
    global _next_id
    data = request.get_json(silent=True)
    error = validate_trainee_payload(data)
    if error:
        return failure(error, code=400)

    assert data is not None
    # Assignment 3 Stretch: 409 Conflict if duplicate trainee name exists (case-insensitive)
    normalized_name = data['name'].strip().lower()
    if any(t.name.lower() == normalized_name for t in TRAINEES):
        return failure(f"trainee '{data['name'].strip()}' already exists", code=409)

    new_trainee = Trainee.from_dict(_next_id, data)
    TRAINEES.append(new_trainee)
    _next_id += 1
    return success(data=new_trainee.to_dict(), message='trainee created', code=201)


@trainees_bp.route('/<int:trainee_id>', methods=['PUT'])
def replace_trainee(trainee_id: int):
    trainee = find_trainee(trainee_id)
    if trainee is None:
        return failure('trainee not found', code=404)

    data = request.get_json(silent=True)
    error = validate_trainee_payload(data)
    if error:
        return failure(error, code=400)

    assert data is not None
    trainee.name = data['name'].strip()
    trainee.score = data['score']
    return success(data=trainee.to_dict(), message='trainee replaced', code=200)


@trainees_bp.route('/<int:trainee_id>', methods=['PATCH'])
def update_trainee(trainee_id: int):
    trainee = find_trainee(trainee_id)
    if trainee is None:
        return failure('trainee not found', code=404)

    data = request.get_json(silent=True)
    if data is None or not isinstance(data, dict):
        return failure('request body must be valid JSON', code=400)

    if 'name' in data:
        if not isinstance(data['name'], str) or not data['name'].strip():
            return failure('name must be a non-empty string', code=400)
        if len(data['name'].strip()) > 50:
            return failure('name must be 50 characters or fewer', code=400)
        trainee.name = data['name'].strip()

    if 'score' in data:
        if not _is_strict_int(data['score']):
            return failure(f"score must be an integer, got {type(data['score']).__name__}", code=400)
        if not 0 <= data['score'] <= 100:
            return failure(f"score must be 0-100, got {data['score']}", code=400)
        trainee.score = data['score']

    return success(data=trainee.to_dict(), message='trainee updated', code=200)


@trainees_bp.route('/<int:trainee_id>', methods=['DELETE'])
def delete_trainee(trainee_id: int):
    trainee = find_trainee(trainee_id)
    if trainee is None:
        return failure('trainee not found', code=404)

    TRAINEES.remove(trainee)
    return '', 204


# ==============================================================================
# CAPTURED OUTPUTS & REFLECTIONS (Assignments 1–4)
# ==============================================================================
#
# --- Assignment 1: Reading Body & Four Distinct Validation Errors ---
# 1. With JSON body:    requests.post(url, json={'name': 'Diana', 'score': 88})
#    -> request.get_json() receives {'name': 'Diana', 'score': 88}
# 2. Without JSON body: requests.post(url)
#    -> request.get_json(silent=True) receives None
#
# Four distinct 400 error messages triggered independently:
# - Missing body:       400 -> {"status": "error", "data": null, "message": "request body must be valid JSON"}
# - Missing field ({}): 400 -> {"status": "error", "data": null, "message": "name and score are required fields"}
# - Empty name:         400 -> {"status": "error", "data": null, "message": "name must be a non-empty string"}
# - Out-of-range score: 400 -> {"status": "error", "data": null, "message": "score must be 0-100, got 200"}
#
# Reflection (Assignment 1):
# Returning `str | None` fits an HTTP validation boundary because malformed user input
# is an expected client outcome (400 Bad Request), not an unexpected system failure.
# Returning an error string keeps route control flow flat and readable (`if error: return failure(error)`)
# without the overhead of raising and catching exceptions for routine input validation.
#
# --- Assignment 2: Envelope Consistency & Trainee Serialisation ---
# Identical outer shape across success and error:
# - Success (201): {"status": "success", "data": {"id": 4, "name": "Diana", "score": 88, "joined": "2026-12-10T20:00:00"}, "message": "trainee created"}
# - Error (400):   {"status": "error", "data": null, "message": "name and score are required fields"}
#
# Raw dataclass error before adding to_dict():
# `jsonify(TRAINEES[0])` -> `TypeError: Object of type Trainee is not JSON serializable`
#
# Reflection (Assignment 2):
# `to_dict()` encapsulates how a `Trainee` object maps its attributes (`id`, `name`, `score`,
# `joined.isoformat()`) into JSON-safe primitives. When a SQLAlchemy model replaces the
# `@dataclass` next week with the exact same column attribute names, the route layer
# simply continues calling `trainee.to_dict()` without changing a single line of view code.
#
# --- Assignment 3: PUT vs PATCH & Stretch 409 Conflict ---
# Sending the SAME partial body `{'score': 85}` to `/api/v1/trainees/1`:
# - `PUT /api/v1/trainees/1`   -> 400: {"status": "error", "data": null, "message": "name and score are required fields"}
# - `PATCH /api/v1/trainees/1` -> 200: {"status": "success", "data": {"id": 1, "name": "Alice", "score": 85, ...}, "message": "trainee updated"}
#
# Stretch justification (409 vs 400):
# `409 Conflict` fits duplicate trainee names better than `400 Bad Request` because the
# client's JSON syntax and field types are completely valid—the request conflicts with the
# current state of the resource collection on the server.
#
# Reflection (Assignment 3):
# Duplicating the `find_trainee()` lookup and `None` check across four routes would mean
# editing four separate functions next week when replacing the list search with a
# SQLAlchemy `db.session.get(Trainee, trainee_id)` query, risking inconsistent 404
# messages or missed updates in one of the routes.
#
# --- Assignment 4: Filter-Then-Paginate Bug vs Fix ---
# - Wrong order (paginate first with per_page=1, then filter status=passing):
#   Slice `TRAINEES[0:1]` -> `[Alice]`, filter -> `[Alice]`, `total` reports `1` (or if
#   Bob [score=55] was first in the list, `TRAINEES[0:1]` -> `[Bob]`, filter -> `[]`,
#   returning an empty page `data: []` even though passing trainees exist on page 2!).
# - Corrected order (`GET /api/v1/trainees?status=passing&page=1&per_page=1`):
#   Filter `[Alice, Charlie]` (total=2) -> slice `[0:1]` ->
#   {"status": "success", "data": [{"id": 1, "name": "Alice", "score": 92, ...}], "page": 1, "per_page": 1, "total": 2}
#
# Reflection (Assignment 4):
# `total` must reflect the filtered count rather than the entire store so the client knows
# how many pages of matching results actually exist. If `total` reported the unfiltered
# store size (e.g., 100 total records when only 12 are passing), a frontend pagination bar
# would render 10 page buttons where pages 2–10 are completely empty.