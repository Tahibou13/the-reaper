# The Reaper (Auto B-Roll Studio) - (c) 2026 Papa Tahibou TALL, Griovo. Proprietary software; see LICENSE.
"""What's new popup for the page (shown once per new release, after `git pull`)."""
import os as _yo, sys as _ys; _ys.path.insert(0, _yo.path.dirname(_yo.path.dirname(_yo.path.abspath(__file__))))  # licence: also when run by path
from yta_license import require as _yta_require; _yta_require()
from flask import Blueprint, jsonify

from studio import whatsnew as W

bp = Blueprint("whatsnew", __name__)


@bp.get("/api/whatsnew")
def unseen():
    return jsonify(W.latest())                      # the newest update only - never a wall of every past release


@bp.post("/api/whatsnew/seen")
def seen():
    W.mark_seen()
    return jsonify(ok=True)
