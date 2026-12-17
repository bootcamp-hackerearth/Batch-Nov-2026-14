from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()  # created ONCE here; attached to an app inside create_app()
