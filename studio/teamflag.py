# The Reaper (Auto B-Roll Studio) - (c) 2026 Papa Tahibou TALL, Griovo. Proprietary software; see LICENSE.
"""Team mode (BETA): the one cheap test every hook makes first - stdlib only, no git, no network, no studio.team import.

A PC that never linked has no team.json in its team folder: every hook here returns after ONE os.path.isfile (guard, yt_turn,
the app.status hooks) or with no IO at all (guard_job on a request without a "team" block; yt_check while this process holds no
YouTube turn). Only a linked PC imports studio.team / studio.teamturn, lazily, inside the hook. A bug in the team code never
breaks a plan or a render: only the team's own refusals (SystemExit) go through - anything else is printed once and the step
goes on as it would without Team mode. The YouTube turn FAILS CLOSED: a download never goes on without it on a linked PC (an
error of the team code stops the download with the line that carries it on) - unless "run alone" is on, or the team code
cannot be loaded at all.

  home()       this studio install's team folder (never created here): YTA_TEAM_HOME (selftests only), else
               Windows %LOCALAPPDATA%\\yta\\team\\<root8>\\, macOS ~/Library/Application Support/yta/team/<root8>/,
               Linux ~/.local/share/yta/team/<root8>/ - root8 = sha256 of this studio folder's path (worktrees are separate)
  linked()     True when team.json is there (the ONLY "linked" test)
  CTX          the active studio.team.Ctx (selftests set one per simulated PC; production: none = this install)
"""
import os as _yo, sys as _ys; _ys.path.insert(0, _yo.path.dirname(_yo.path.dirname(_yo.path.abspath(__file__))))  # licence: also when run by path
from yta_license import require as _yta_require; _yta_require()
import contextlib, contextvars, hashlib, json, os, sys, time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CTX = contextvars.ContextVar("yta_team_ctx", default=None)
HELD = []                       # the YouTube turns this process holds (studio.teamturn adds / removes them): yt_check's no-IO test
_SAID = set()                   # a team bug is printed once per hook, never once per shot


def base():
    """the folder that holds every studio install's team folder (never created here)"""
    if os.name == "nt":
        return os.path.join(os.environ.get("LOCALAPPDATA") or os.path.join(os.path.expanduser("~"), "AppData", "Local"), "yta", "team")
    if sys.platform == "darwin":
        return os.path.join(os.path.expanduser("~"), "Library", "Application Support", "yta", "team")
    return os.path.join(os.environ.get("XDG_DATA_HOME") or os.path.join(os.path.expanduser("~"), ".local", "share"), "yta", "team")


_R8 = {}


def root8(root=None):
    """8 hex of this studio folder's REAL path (a junction / symlink / another spelling of it is the same folder; macOS folds
    case too): two installs (or a worktree) on one PC keep separate team folders"""
    r = root or ROOT
    if r not in _R8:
        p = os.path.normcase(os.path.realpath(os.path.abspath(r)))
        if sys.platform == "darwin":
            p = p.casefold()
        _R8[r] = hashlib.sha256(p.encode("utf-8")).hexdigest()[:8]
    return _R8[r]


def home(root=None):
    """this install's team folder (a path - never created here: only link / join make it)"""
    h = os.environ.get("YTA_TEAM_HOME")
    if h:
        return os.path.abspath(h)
    return os.path.join(base(), root8(root))


def ctx_home():
    c = CTX.get()
    return c.home if c is not None else home()


def linked():
    """one os.path.isfile: the team folder holds team.json"""
    return os.path.isfile(os.path.join(ctx_home(), "team.json"))


def _bug(where, e):
    if where not in _SAID:
        _SAID.add(where)
        print(f"[team] note: Team mode skipped {where} ({type(e).__name__}: {str(e)[:160]}) - this step goes on without it",
              flush=True)


def guard(slug, doing, project_dir=None):
    """a step that writes this video's files (a plan writer, a fetch, a render...): refuses (SystemExit) a video sent to the
    other PC, or one that came from it and is not started / was taken back. Unlinked: one isfile, nothing else."""
    if not linked():
        return
    try:
        from studio import team as T
        T.guard(slug, doing, project_dir)
    except SystemExit:
        raise
    except Exception as e:                                # noqa: BLE001 - never stops the step for a team bug
        _bug("guard", e)


def guard_job(slug, j, doing):
    """the same on a job.json already loaded (app.status): no IO at all when the request has no "team" block"""
    if not isinstance(j, dict) or not isinstance(j.get("team"), dict):
        return
    try:
        from studio import team as T
        T.guard_job(slug, j, doing)
    except SystemExit:
        raise
    except Exception as e:                                # noqa: BLE001
        _bug("guard_job", e)


def alone_here():
    """"run alone" is on for this install (local.json, read with the standard library: also when the team code is broken)"""
    try:
        with open(os.path.join(ctx_home(), "local.json"), encoding="utf-8") as fh:
            return float((json.load(fh) or {}).get("alone_until") or 0) > time.time()
    except (OSError, ValueError, TypeError, AttributeError):
        return False


class _Safe:
    """the team's YouTube turn around a download: FAILS CLOSED - an unexpected error of the team code stops the download (a
    SystemExit with the line that carries it on) instead of letting it run beside the other PC; "run alone" on = it goes on"""

    def __init__(self, cm, slug=None, what=""):
        self.cm, self.on, self.slug, self.what = cm, False, slug, what

    def __enter__(self):
        try:
            r = self.cm.__enter__()
            self.on = True
            return r
        except (SystemExit, KeyboardInterrupt):
            raise
        except Exception as e:                            # noqa: BLE001
            if alone_here():
                _bug("the YouTube turn (running alone)", e)
                return None
            raise SystemExit(
                f"[team] Team mode could not check the team's YouTube turn ({type(e).__name__}: {str(e)[:160]}) - this download "
                "stops so your 2 PCs never download from YouTube at the same time. Run it again"
                + (f" (python -m app.status check {self.slug} prints the command that carries it on)" if self.slug else "")
                + "; if it keeps failing: on the Team card, Run alone (only when your other PC is NOT downloading footage), or "
                  "unlink this PC") from None

    def __exit__(self, *exc):
        if not self.on:
            return False
        try:
            return self.cm.__exit__(*exc)
        except (SystemExit, KeyboardInterrupt):
            raise
        except Exception as e:                            # noqa: BLE001
            _bug("the YouTube turn's release", e)
            return False


def yt_turn(slug, what, say=None, keep=None):
    """the team's YouTube turn around a YouTube download (studio.fetch / studio.rushes / studio.ytlock.downloading): a no-op
    context when unlinked. slug None = a download that belongs to no project (the GTA 6 pack, a gameplay link ...). keep
    "sourcing": the turn stays this PC's while the video's sourcing grace lasts (its redo comes next - studio/teamturn.py)"""
    if not linked():
        return contextlib.nullcontext()
    try:
        from studio import teamturn as TT
    except Exception as e:                                # noqa: BLE001 - the team code cannot load at all: nothing to wait on
        _bug("the YouTube turn", e)
        return contextlib.nullcontext()
    return _Safe(TT.yt_turn(slug, what, say=say or (lambda m: print(m, flush=True)), keep=keep), slug, what)


def yt_check():
    """before each shot / film: no IO while this process holds no YouTube turn; holding one, it blocks while the turn is fenced
    (no contact with the team for 5 min, or the other PC took it over) - studio/teamturn.py"""
    if not HELD:
        return
    from studio import teamturn as TT                     # (holding a turn = teamturn is imported already)
    TT.yt_check()


def before_start(slug, root, j):
    """app.status start: a sent video refuses; a received one is claimed with the team first"""
    if not isinstance(j.get("team"), dict):
        return
    from studio import team as T
    T.before_start(slug, root, j)


def after_done(slug, j, video):
    """app.status done on the PC that made a received video: its result goes back (never fails done)"""
    if not isinstance(j.get("team"), dict):
        return
    try:
        from studio import team as T
        T.after_done(slug, j, video)
    except Exception as e:                                # noqa: BLE001
        _bug("the result", e)


def after_error(slug, j, msg):
    if not isinstance(j.get("team"), dict):
        return
    try:
        from studio import team as T
        T.after_error(slug, j, msg)
    except Exception as e:                                # noqa: BLE001
        _bug("the result", e)
