"""Deprecated compatibility endpoint; no external membership status is queried."""
from flask import Blueprint, jsonify

bp = Blueprint("membership", __name__)

@bp.get("/api/membership")
def membership():
    return jsonify(ending=False, source="local licence")
