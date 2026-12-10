from api.routes.trainees import trainees_bp
from api.routes.batches import batches_bp
from flask import Flask, jsonify
from dotenv import load_dotenv

load_dotenv()

def create_app(config_object: str = "config.DevelopmentConfig") -> Flask:
    app = Flask(__name__)
    if config_object:
        app.config.from_object(config_object)
    @app.route("/", methods=["GET"])
    def home():
        return jsonify({"message": "Hello from Flask App Factory!"})
    app.register_blueprint(trainees_bp, url_prefix="/api/v1/trainees")
    app.register_blueprint(batches_bp, url_prefix="/api/v1/batches")
    return app

#--------------------------------------------
# throw away script (Assignment: 1 - Task: 2)
#--------------------------------------------
# from api import create_app
# class DevConfig:
#     DEBUG = True
#     APP_ENV = "development"
# class TestConfig:
#     DEBUG = False
#     APP_ENV = "testing"
# app1 = create_app(DevConfig)
# app2 = create_app(TestConfig)
# print("Are app1 and app2 the same object? :", app1 is app2)
# print("app1 config: ", app1.config["DEBUG"], app1.config["APP_ENV"])
# print("app1 config: ", app2.config["DEBUG"], app2.config["APP_ENV"])

#----------------------------------------------------------------------------------------------------------
# Terminal Output (Assignment:1 - Task:2)  (checking app.config is independent for different configuration)
#----------------------------------------------------------------------------------------------------------
# $ python test_factory.py
# Are app1 and app2 the same object? : False
# app1 config:  True development
# app1 config:  False testing


#-------------------------------------------------------------
# Assignment:2 - Task:1  (proving all 3 config load correctly)
#-------------------------------------------------------------
# command 
# python -c "from api import create_app; d = create_app('config.DevelopmentConfig'); t = create_app('config.TestConfig'); p = create_app('config.ProductionConfig'); print('Dev DEBUG:', d.config['DEBUG'], '| Test DEBUG:', t.config['DEBUG'], '| Prod DEBUG:', p.config['DEBUG'])"
# output
# Dev DEBUG: True | Test DEBUG: False | Prod DEBUG: False


#--------------------------------------------------
# Assignment:4 - Task:1 (changing url prefixes)
#--------------------------------------------------
# command : 
# url_for('trainees.get_trainee', trainee_id=7) with v1 prefix --> '/api/v1/trainees/7'
# output : /api/v1/trainees/7

# command :
# url_for('trainees.get_trainee', trainee_id=7) with v2 prefix --> '/api/v2/trainees/7'
# output : /api/v2/trainees/7


#----------------------------------------------------------------
# Assignment:4 - Task:2 (prooving blueprints exists individually)
#----------------------------------------------------------------
# command :
# curl http://localhost:5000/api/v1/trainees
# Terminal Output : 
# [Trainees Hook] GET /api/v1/trainees
# Query param status: None
# 127.0.0.1 - - [10/Dec/2026 16:04:13] "GET /api/v1/trainees HTTP/1.1" 200 -

# command :
# curl http://localhost:5000/api/v1/batches
# Terminal Output :
# 127.0.0.1 - - [10/Dec/2026 16:04:16] "GET /api/v1/batches HTTP/1.1" 200 -