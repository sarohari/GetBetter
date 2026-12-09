from flask import Blueprint

rewards_bp = Blueprint("rewards", __name__, url_prefix="/rewards")

from . import routes  # noqa: E402,F401
