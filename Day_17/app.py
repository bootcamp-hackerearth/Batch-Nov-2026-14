# Assignment 1, Task 1: smallest possible Flask app
# Run with:  flask run --debug
from flask import Flask

app = Flask(__name__)

@app.route('/', methods=['GET'])
def index():
    return {'message': 'Trainee API is running'}  # dict -> JSON automatically

# With --debug: edit the message, save, refresh -> page updates (auto-reload).
# Without --debug: edit, save, refresh -> OLD message still shows; you must restart the server.
