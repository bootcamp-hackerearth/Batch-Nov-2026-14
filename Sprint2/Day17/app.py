# Assignment: 1 -- Task: 1

from flask import Flask, jsonify
app = Flask(__name__)
@app.route("/", methods=["GET"])
def home():
    return jsonify({"message": "A message from Flask"})

# 1. When run using 'flask run --debug' :
# When i edited the message and saved app.py, flask detected the file change, 
# automatically reloaded the server in the terminal and browser showed the new message on refreshing.

# 2. When run using 'flask run' without '--debug' : 
# When i edited the message and saved app.py, flask did not detect the change or auto-reload.
# Refreshing the browser still showed the old message until i manually stopped the current running window
# and restarted the server.