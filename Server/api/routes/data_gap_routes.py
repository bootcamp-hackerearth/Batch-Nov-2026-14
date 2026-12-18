
from flask import Blueprint
from api.responses import success

from api.services.data_gap_service import detect_data_gaps, get_all_data_gaps

data_gap_bp = Blueprint("data_gaps", __name__)


@data_gap_bp.route("/detect", methods=["POST"])
def detect_gaps():

    result = detect_data_gaps()

    return success(result)

@data_gap_bp.route("/", methods=["GET"])
def get_gaps():

    gaps = get_all_data_gaps()
    return success(gaps)
