from sqlalchemy import text
from app import create_app, db

app = create_app()

with app.app_context():
    result = db.session.execute(text("SELECT DATABASE()"))
    print("Connected database:", result.scalar())
