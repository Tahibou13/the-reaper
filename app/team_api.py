# The Reaper (Auto B-Roll Studio) - (c) 2026 Papa Tahibou TALL, Griovo. Proprietary software; see LICENSE.
"""HOME -> Team mode (BETA): the Team card and the video card's "Send to my other PC" (studio/team.py, studio/teamsend.py).

  GET  /api/team                -> {linked: false, beta: true} (a PC that never linked: no git, no gh, no team module imported)
                                   or every PC with what it does (studio.team.state(): from the last sync's files, no network)
  POST /api/team/link           {check: true} -> {login} | {} -> {ok, label} | {error: no_git | no_gh | no_login | net | gh |
                                   private | linked}
  POST /api/team/code           -> {code} (Cache-Control: no-store) - the join code, page to page only (never printed, logged,
                                   put in an argv or stored anywhere but secret.json)
  POST /api/team/join           {code, check: true} -> {owner, login, mine} (nothing accepted or written: the page asks "this
                                   team is in the GitHub account <owner> - yours?") | {code} -> {ok, label} | {error: bad_code |
                                   linked | no_access (+ login) | net | licence (+ why: expired / revoked / devices / missing /
                                   other) | same_pc | full | other_licence | licence_differs | no_team | ...}
  POST /api/team/invite         {login} -> {ok} | {error}
  POST /api/team/remove         {node} -> {ok, label} | {error: alive | net | not_found | me} - a PC gone for good (a day without
                                   a sign of life) frees its place
  POST /api/team/drop           {path} ("" clears it) -> {ok, path} | {error: drop_bad, why}
  GET  /api/team/send?slug=     -> send_check (cached 30 s): {ok, why: [codes], size, files, plan, graphics, style, target, ...}
  POST /api/team/send           {slug} -> {state: "sending"} | {error: "refused", why: [codes]}
  POST /api/team/takeback       {slug, force?} -> {ok} | {error: started | net | sending | alive | not_sent}
  POST /api/team/giveback       {slug} -> {ok} | {error: started | net | not_got}
  POST /api/team/alone          {hours: 6} | {off: true} -> {ok, alone_until}
  POST /api/team/unlink         {} -> {ok, note?} | {error: "busy", title}
Every POST only from the studio page (like app/gemkeys_api.py): an Origin other than this PC is refused and the X-Studio header
is required (a form on another web site can send neither); bodies at most 1 KB, a JSON object. Answers are codes - the page words
them with t(); none ever holds the team secret or the join code (except /code's own answer)."""
import re
import threading
import time

from flask import Blueprint, abort, jsonify, request

bp = Blueprint("team", __name__)
MAX_BODY = 1024
SLUG_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]{0,90}$")
_CHECK = {}                                          # slug -> (time, send_check answer): the card asks every few seconds
_CHK_LOCK = threading.Lock()


def _from_page():
    from urllib.parse import urlsplit
    o = request.headers.get("Origin")
    if (o and urlsplit(o).hostname not in ("localhost", "127.0.0.1", "::1")) or request.headers.get("X-Studio") != "1":
        abort(403)


def _body():
    """the POST body: a JSON object of at most 1 KB (else a 413 / 400 answer is raised)"""
    _from_page()
    if (request.content_length or 0) > MAX_BODY:
        abort(413)
    raw = request.get_data(cache=False, as_text=False)[:MAX_BODY + 1]
    if len(raw) > MAX_BODY:
        abort(413)
    try:
        import json
        d = json.loads(raw.decode("utf-8") or "{}")
    except (ValueError, UnicodeDecodeError):
        abort(400)
    if not isinstance(d, dict):
        abort(400)
    return d


def _linked():
    from studio import teamflag
    return teamflag.linked()


def _slug(d):
    s = str(d.get("slug") or "")
    if not SLUG_RE.match(s):
        abort(400)
    return s


@bp.get("/api/team")
def team_state():
    if not _linked():
        return jsonify(linked=False, beta=True)
    from studio import team as T
    return jsonify(T.state())


@bp.post("/api/team/link")
def team_link():
    d = _body()
    from studio import team as T
    return jsonify(T.link(check=bool(d.get("check"))))


@bp.post("/api/team/code")
def team_code():
    _body()
    if not _linked():
        return jsonify(error="not_linked")
    from studio import team as T
    c = T.code()
    r = jsonify(code=c) if c else jsonify(error="not_linked")
    r.headers["Cache-Control"] = "no-store"
    return r


@bp.post("/api/team/join")
def team_join():
    d = _body()
    from studio import team as T
    return jsonify(T.join(str(d.get("code") or ""), check=bool(d.get("check"))))


@bp.post("/api/team/remove")
def team_remove():
    d = _body()
    if not _linked():
        return jsonify(error="not_linked")
    from studio import team as T
    return jsonify(T.remove_node(str(d.get("node") or "")))


@bp.post("/api/team/invite")
def team_invite():
    d = _body()
    from studio import team as T
    return jsonify(T.invite(str(d.get("login") or "")))


@bp.post("/api/team/drop")
def team_drop():
    d = _body()
    from studio import team as T
    return jsonify(T.set_drop(str(d.get("path") or "")))


@bp.get("/api/team/send")
def team_send_check():
    s = str(request.args.get("slug") or "")
    if not SLUG_RE.match(s):
        abort(400)
    if not _linked():
        return jsonify(ok=False, why=["not_linked"])
    with _CHK_LOCK:
        hit = _CHECK.get(s)
        if hit and time.time() - hit[0] < 30:
            return jsonify(hit[1])
    from studio import teamsend as TS
    c = TS.send_check(s)
    with _CHK_LOCK:
        _CHECK[s] = (time.time(), c)
    return jsonify(c)


@bp.post("/api/team/send")
def team_send():
    d = _body()
    s = _slug(d)
    if not _linked():
        return jsonify(error="refused", why=["not_linked"])
    from studio import teamsend as TS
    with _CHK_LOCK:
        _CHECK.pop(s, None)
    try:
        return jsonify(TS.send(s))
    except SystemExit as e:                                  # the project lock: a step runs for it right now
        return jsonify(error="refused", why=["busy"], msg=str(e)[:300])


@bp.post("/api/team/takeback")
def team_takeback():
    d = _body()
    s = _slug(d)
    if not _linked():
        return jsonify(error="not_sent")
    from studio import team as T, teamsend as TS
    with _CHK_LOCK:
        _CHECK.pop(s, None)
    return jsonify(TS.takeback(T.here(), s, force=bool(d.get("force"))))


@bp.post("/api/team/giveback")
def team_giveback():
    d = _body()
    s = _slug(d)
    if not _linked():
        return jsonify(error="not_got")
    from studio import team as T, teamsend as TS
    return jsonify(TS.giveback(T.here(), s))


@bp.post("/api/team/alone")
def team_alone():
    d = _body()
    if not _linked():
        return jsonify(error="not_linked")
    from studio import team as T
    return jsonify(T.alone(hours=d.get("hours"), off=bool(d.get("off"))))


@bp.post("/api/team/unlink")
def team_unlink():
    _body()
    if not _linked():
        return jsonify(error="not_linked")
    from studio import team as T
    return jsonify(T.unlink())
