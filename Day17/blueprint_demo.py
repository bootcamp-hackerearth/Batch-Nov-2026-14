from contextlib import redirect_stdout
from io import StringIO
from flask import Flask, url_for
from api import create_app
from api.routes.trainees import trainees_bp

app_v1 = create_app()
with app_v1.test_request_context():
    print("url_for with v1 prefix:", url_for("trainees.get_trainee", trainee_id=7))

app_v2 = Flask(__name__)
app_v2.register_blueprint(trainees_bp, url_prefix="/api/v2/trainees")
with app_v2.test_request_context():
    print("url_for with v2 prefix:", url_for("trainees.get_trainee", trainee_id=7))

# Expected output:
# url_for with v1 prefix: /api/v1/trainees/7
# url_for with v2 prefix: /api/v2/trainees/7

client = app_v1.test_client()

trainee_output = StringIO()
with redirect_stdout(trainee_output):
    client.get("/api/v1/trainees")
print("Trainees request log:", trainee_output.getvalue().strip())

batches_output = StringIO()
with redirect_stdout(batches_output):
    client.get("/api/v1/batches")
print("Batches request log:", batches_output.getvalue().strip() or "No trainee hook log")

# Expected: trainee request logs its method/path; batches request does not.

# Reflection: If a route path changes but the endpoint name remains the same, url_for builds the new path. Hardcoded URL strings would still point to the old path.