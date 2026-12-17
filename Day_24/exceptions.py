class TraineeError(Exception):
    """Base class for every trainee-related error."""

class RecordFormatError(TraineeError):      # missing or badly formed data  -> 400
    pass

class ScoreRangeError(TraineeError):        # score outside 0-100           -> 422
    def __init__(self, value):
        super().__init__(f'score must be 0-100, got {value}')

class TraineeNotFoundError(TraineeError):   # no trainee with that id        -> 404
    def __init__(self, trainee_id):
        super().__init__(f'trainee {trainee_id} not found')
