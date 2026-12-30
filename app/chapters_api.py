# The Reaper (Auto B-Roll Studio) - (c) 2026 Papa Tahibou TALL, Griovo. Proprietary software; see LICENSE.
"""My videos -> "Copy chapters" (studio/chapters.py): the YouTube chapters of a finished long-form video, timed on its real voice-over.

  GET /api/chapters?video=<slug>/out/<video>.mp4   -> {text: "0:00 Title\\n...", n, why}   (also writes out/CHAPTERS.txt)
video = the path My videos plays (relative to projects/)."""
import os as _yo, sys as _ys; _ys.path.insert(0, _yo.path.dirname(_yo.path.dirname(_yo.path.abspath(__file__))))  # licence: also when run by path
from yta_license import require as _yta_require; _yta_require()
import traceback

from flask import Blueprint, jsonify, request

from app.premiere_api import _video
from studio import chapters as CH

bp = Blueprint("chapters", __name__)


@bp.get("/api/chapters")
def chapters():
    rel = _video()
    if not rel:
        return jsonify(text="", n=0, why="That video is not in your projects folder any more - refresh the page."), 400
    try:
        r = CH.write(rel.split("/")[0], say=lambda *_: None)
    except SystemExit as e:
        return jsonify(text="", n=0, why=str(e)), 400
    except Exception:
        traceback.print_exc()
        return jsonify(text="", n=0, why="the chapters could not be made - ask Claude: make the chapters of my video"), 500
    return jsonify(text=r["text"], n=len(r["chapters"]) if r["text"] else 0, why=r["why"])
