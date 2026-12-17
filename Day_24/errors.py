from sqlalchemy.exc import IntegrityError
from werkzeug.exceptions import HTTPException
from api.extensions import db
from api.helpers import failure
from api.exceptions import (TraineeError, RecordFormatError, ScoreRangeError, TraineeNotFoundError)

def register_error_handlers(app):
    @app.errorhandler(RecordFormatError)
    def handle_format(e):
        return failure(str(e), 400)

    @app.errorhandler(ScoreRangeError)
    def handle_score(e):
        return failure(str(e), 422)

    @app.errorhandler(TraineeNotFoundError)
    def handle_not_found(e):
        return failure(str(e), 404)
