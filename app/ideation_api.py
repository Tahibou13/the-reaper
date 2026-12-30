# The Reaper (Auto B-Roll Studio) - (c) 2026 Papa Tahibou TALL, Griovo. Proprietary software; see LICENSE.
"""Ideation tab (http://localhost:8765/ideation): one page with 3 steps for beginners - 1 Niche Finder (/niche), 2 Script Reaper
(/scripts), 3 My voices (/voices) - each shown in a frame under the studio header (?embed=1 hides the step page's own header).
Deep links: /ideation#niche, #scripts, #voices; /ideation#niche:sat=<key> opens /niche?embed=1#sat=<key> (anything after the
colon is passed to the step page as its own #hash). The standalone /niche, /scripts and /voices pages keep working on their own.
/voices = the My voices manager (static/voices.html): it only calls the existing /api/voices... endpoints (app/voices_api.py)."""
import os as _yo, sys as _ys; _ys.path.insert(0, _yo.path.dirname(_yo.path.dirname(_yo.path.abspath(__file__))))  # licence: also when run by path
from yta_license import require as _yta_require; _yta_require()
import os

from flask import Blueprint, send_from_directory

bp = Blueprint("ideation", __name__)
STATIC = os.path.join(os.path.dirname(os.path.abspath(__file__)), "static")


@bp.get("/ideation")
def ideation():
    return send_from_directory(STATIC, "ideation.html")


@bp.get("/voices")
def voices_page():
    return send_from_directory(STATIC, "voices.html")
