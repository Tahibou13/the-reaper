# The Reaper (Auto B-Roll Studio) - (c) 2026 Papa Tahibou TALL, Griovo. Proprietary software; see LICENSE.
"""Team mode (BETA): a member's own 2 PCs make videos at the same time - one queue in a private GitHub repo of their own.

HOME -> Team mode (BETA) -> Link another PC makes a PRIVATE repo yta-team-<8 hex> in the member's own GitHub account with their
gh login and shows a join code ON THE PAGE (copy button); on the other PC, HOME -> Team mode -> Join a team -> paste it. The
code (the repo + a team secret) goes page to page only: never printed here, never in an argv, an environment, a log, state.json or
git. A PC that never linked has no team.json and does nothing new (studio/teamflag.py: one isfile per hook, no git, no network).

What travels: a waiting video sent BEFORE its footage step (studio/teamsend.py: the voice-over, words.json, the plan, a merged
graphics pass, the member's own style when the other PC lacks it) and the results back (state, progress line, the finished video's
place; the MP4 itself goes through the drop folder when one is set). What never travels: .env (Gemini / cloud keys, proxies),
cookies, proxy lanes, voices, licence and device files (teamgit.gate refuses them before any push). The two PCs on one licence
take turns downloading footage from YouTube (studio/teamturn.py: one team-wide YouTube turn).

  python -m studio.team status                 each PC (online, the video it makes + its [progress] line, GPU, free disk), the
                                               YouTube turn, the drop folder, the videos sent and received
  python -m studio.team send <slug>            a dry run: what would go (size, files), what never goes, the other PC's login
  python -m studio.team send <slug> --yes      send it (only after the member's yes)
  python -m studio.team takeback <slug>        take a sent video back (only before the other PC starts it; --force: that PC is
                                               gone - no sign of life for 24 h, or it left the team)
  python -m studio.team giveback <slug>        a received video that was not started goes back
  python -m studio.team sync                   one sync now (when the studio page is not running; it syncs every minute itself)
  python -m studio.team serve                  the same loop in this console (no studio page on this PC)
  python -m studio.team alone [--yes|--off]    run alone for 6 hours (GitHub down - only when the other PC is NOT downloading;
                                               without --yes: a dry run, ask the member first)
  python -m studio.team remove <PC> [--yes]    a PC of the team that is gone for good (no sign of life for a day): its place frees
                                               up (dry run without --yes)
  python -m studio.team unlink [--yes]         unlink this PC (refused while it makes or sent a video that is not settled)
There is no link / join command and no command that prints the join code: both happen on the page.

Local files (home(), never in git): team.json (the link - its existence is the only "linked" test), secret.json (owner-only),
keys.json (the hashes of the licence files this PC sealed with: a renewal keeps the old one readable),
repo.git/ (a bare clone), state.json (the last sync), seen.json (what this PC observed, by its own clock), local.json (drop
folder, run alone), outbox/ (main writes that wait for the internet), waits/ (videos waiting for the YouTube turn), held/ (the
turn this PC holds), git.lock / duty.lock / loop.lock, team.log (scrubbed).
"""
import os as _yo, sys as _ys; _ys.path.insert(0, _yo.path.dirname(_yo.path.dirname(_yo.path.abspath(__file__))))  # licence: also when run by path
from yta_license import require as _yta_require; _yta_require()
import base64, glob, hashlib, json, os, random, re, secrets, shutil, subprocess, sys, threading, time
from contextlib import contextmanager

from studio import teamflag
from studio import teamgit as G

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# ------------------------------------------------------------------ constants (module attributes: the selftest shrinks them)
LOOP_S = 60                  # the loop's period (+ 0-10 s jitter)
BEAT_S = 120                 # this PC's beat (force-pushed)
ONLINE_S = 360               # the other PC is online when its beat counter changed within this, by THIS PC's clock
LEASE_BEAT_S = 60            # the YouTube turn's heartbeat by the process that holds it
FENCE_S = 300                # the holder stops its YouTube work when its last successful lease push is older than this
LEASE_DEAD_S = 1200          # another PC may take a turn over only after its tip stayed unchanged this long (by its own clock)
FRESH_S = 120                # ... and only right after a successful fetch of its own
LEASE_STALL_S = 1800         # the holder stops beating when its footage step shows no progress this long
POLL_S = 20                  # a wait for the turn polls this often
FAIR_S = 45                  # a PC that released the turn waits this long before taking it again (2 x POLL_S + a fetch): the
#                              other PC, waiting, goes first
REGAIN_MAX_S = 6 * 3600      # how long a paused footage step waits to get the turn back
STALL_GIVEBACK_S = 3 * 3600  # a started video that sat this long before its footage step, nothing running: it goes back
FORCE_BACK_S = 24 * 3600     # "take it back anyway": the other PC showed no sign of life this long (or it left the team)
SEND_STUCK_S = 3600          # a "sending" whose sender is gone (or older than this): settled by the loop
NET_TIMEOUT = 15             # the network part of start / done / error
PRIVATE_CHECK_S = 86400      # the repo's "private" is checked once a day (and at every send)
CLEAN_AFTER_S = 86400        # claim refs of settled videos are deleted a day after
PAYLOAD_KEEP_S = 7 * 86400   # a payload nobody unpacked is deleted after a week
SEND_MAX = 300 << 20         # one send
STYLE_MAX = 150 << 20        # one style
FREE_MIN_GB = 10             # the receiving PC needs this much free disk
ALONE_H = 6                  # "run alone"
TEAM_V = 1                   # protocol version: a beat / file of another version is ignored ("update both PCs")
REJOIN_S = 300               # a join of a PC that is in the team already: refused while its beat is younger than this (another
#                              studio folder of the same PC is live) - else a re-join (its studio folder moved / was cloned again)
AUTO_LOOP = True             # link / join start the loop thread (the selftest drives sync() itself)
LOCK_WAIT_S = 120            # the YouTube turn's sync waits this long for the team folder's git lock (then: "net", it waits on)
WANT_REFRESH_S = 300         # a PC that waits for the YouTube turn says so (team-yt/want-<node>) again this often ...
WANT_DEAD_S = 900            # ... and a "want" whose tip did not move this long (by the looking PC's clock) is a dead waiter's
LICENCE_CHECK_S = 3600       # the loop checks this PC's licence again this often (a console `serve` runs for days)

CODE_RE = re.compile(r"^YTA-TEAM-1-([A-Za-z0-9_-]{20,400})-([0-9a-f]{6})$")
REPO_RE = re.compile(r"^[A-Za-z0-9-]{1,39}/yta-team-[0-9a-f]{8}$")
LOGIN_RE = re.compile(r"^[A-Za-z0-9-]{1,39}$")
KEY_RE = re.compile(r"^[A-Za-z0-9_-]{1,64}$")
LABELS = ("PC 1", "PC 2")
TURN = "team-yt/turn"


# ------------------------------------------------------------------ the context (one per simulated PC in the selftest)
class Ctx:
    """one studio install as Team mode sees it: its root (projects/, user_styles/), its team folder, and the licence facts
    (the selftest passes its own; production reads yta_license, read-only)"""

    def __init__(self, root=None, home=None, device=None, licence=None, tokens=None, remote_base="https://github.com/", code=None,
                 lic_code=None):
        self.root = os.path.abspath(root or ROOT)
        self.home = os.path.abspath(home) if home else teamflag.home(self.root)
        self._device, self._licence, self._tokens = device, licence, tokens
        self._lic_code = lic_code
        self._given = licence is not None                        # (a selftest PC: its licence + tokens are given, never read)
        self._given_tokens = list(tokens) if tokens is not None else None
        self._lic_cache = None
        self.remote_base = remote_base
        self.code = code
        self.upd = None                                          # (a selftest PC: True / False = the 48-hour update rule stops it)
        self._sec = None
        self._hide = None

    @property
    def proj(self):
        return os.path.join(self.root, "projects")

    def p(self, *a):
        return os.path.join(self.home, *a)

    def device(self):
        if self._device is None:
            import yta_license as YL
            self._device = YL.device_code()
        return self._device

    def licence(self):
        if self._licence is None:
            import yta_license as YL
            self._licence = YL.check()
        return self._licence

    def tokens(self):
        if self._tokens is None:
            import yta_license as YL
            out = []
            try:
                with open(YL.KEY_FILE, encoding="utf-8") as fh:
                    out.append(fh.read().strip())
            except OSError:
                pass
            try:
                out += YL._roots()
            except Exception:                                  # noqa: BLE001
                pass
            self._tokens = [t for t in dict.fromkeys(out) if t][:5]
        return self._tokens

    def email(self):
        try:
            return str(self.licence().get("member") or "").strip() or None
        except Exception:                                      # noqa: BLE001
            return None

    def member_hash(self):
        import yta_license as YL
        return YL.member_hash(self.licence())

    def licence_now(self):
        """this PC's licence checked AGAIN now (the loop's re-check: expired / revoked stops Team mode) - raises LicenseError"""
        if self._given:
            return self._licence                                # (a selftest PC: its licence is given)
        import yta_license as YL
        self._licence = YL.check()
        return self._licence

    def lic_code(self):
        """this PC's licence code (yta-license.key, the "YTA-LICENSE:" prefix off) - the second half of the team's sealing key:
        a join code alone never seals a team file (the selftest passes one, or its first token)"""
        if self._lic_code is not None:
            return self._lic_code
        if self._given_tokens is not None:
            return self._given_tokens[0] if self._given_tokens else ""
        import yta_license as YL
        try:
            st = os.stat(YL.KEY_FILE)
            key = (st.st_mtime_ns, st.st_size)
            if not self._lic_cache or self._lic_cache[0] != key:
                with open(YL.KEY_FILE, encoding="utf-8") as fh:
                    c = re.sub(r"(?i)^\s*YTA-LICENSE:\s*", "", fh.read()).strip()
                self._lic_cache = (key, c)
            return self._lic_cache[1]
        except OSError:
            return ""

    def lic_hash(self):
        c = self.lic_code()
        return hashlib.sha256(("yta-team-lic|" + c).encode("utf-8")).hexdigest() if c else ""

    def seal_key(self, secret=None):
        """the key every team file but team.json is sealed with: HMAC(team secret, this PC's licence code)"""
        return seal_key_of(secret or self.secret(), self.lic_hash())

    def open_keys(self, secret=None):
        """[the sealing key, the keys of this PC's licences before (a renewal - keys.json, at most 2)]: a team file opens with
        any of them (index 0 = sealed with this PC's licence of today)"""
        s = secret or self.secret()
        out, cur = [seal_key_of(s, self.lic_hash())], self.lic_hash()
        for h in ((_jload(self.p("keys.json"), {}) or {}).get("lic") or [])[:3]:
            if isinstance(h, str) and h and h != cur:
                out.append(seal_key_of(s, h))
        return [k for k in out[:3] if k]

    def secret(self):
        """the team secret (bytes) or None - secret.json read again only when it changed"""
        p = self.p("secret.json")
        try:
            st = os.stat(p)
        except OSError:
            self._sec = None
            return None
        key = (st.st_mtime_ns, st.st_size)
        if not self._sec or self._sec[0] != key:
            d = _jload(p, {}) or {}
            try:
                self._sec = (key, _b64d(d["secret"]), d)
            except (KeyError, TypeError, ValueError):
                self._sec = (key, None, {})
            self._hide = None
        return self._sec[1]

    def meta(self):
        return _jload(self.p("team.json"), {}) or {}

    def repo_name(self):
        r = self.meta().get("repo")
        if not r and self.secret() is not None:
            r = (self._sec[2] or {}).get("repo")
        return r or ""

    def url(self):
        return self.remote_base + self.repo_name() + ".git"

    def node(self):
        return self.meta().get("node") or (node_id(self) if self.secret() else "")

    def secrets(self):
        """the strings no log / error / file may show: the team secret (b64 + hex), the join code, the licence codes"""
        s = self.secret()
        if self._hide is None or self._hide[0] != (s, len(self._tokens or [])):
            out = [t for t in (self._tokens if self._tokens is not None else self._safe_tokens())]
            if s:
                out += [_b64e(s), s.hex()]
                d = (self._sec or (None, None, {}))[2] or {}
                if d.get("team") and d.get("repo"):
                    out.append(_make_code(d["team"], d["repo"], s))
            self._hide = ((s, len(self._tokens or [])), [x for x in out if x])
        return self._hide[1]

    def _safe_tokens(self):
        try:
            return self.tokens()
        except Exception:                                      # noqa: BLE001
            return []


_DEF = {}


def here():
    """the active Ctx (a selftest's) or this install's"""
    c = teamflag.CTX.get()
    if c is not None:
        return c
    if "c" not in _DEF:
        _DEF["c"] = Ctx()
    return _DEF["c"]


@contextmanager
def context(ctx):
    """with team.context(ctx): every hook in this thread sees that PC (threads get their ctx passed explicitly)"""
    tok = teamflag.CTX.set(ctx)
    try:
        yield ctx
    finally:
        teamflag.CTX.reset(tok)


def linked(ctx=None):
    return os.path.isfile((ctx or here()).p("team.json"))


_UPDC = {}


def update_stopped(ctx=None):
    """the 48-hour update rule (yta_license.py, 2026-11-15) stops this install now: no video is sent from it, taken in by it or
    claimed on it until it updates (its beat says so: the other PC sends it none). Inside the studio: the studio's own decision
    (app.jobs, kept current by its update-watch); a console (sync / serve): the rule's local decision - a desk's pass for its own
    child steps never hides the stop from Team mode. A selftest PC: ctx.upd. Never raises: a bug here never stops a member."""
    ctx = ctx or here()
    if ctx.upd is not None:
        return bool(ctx.upd)
    if ctx.root != ROOT:
        return False
    try:
        J = sys.modules.get("app.jobs")
        if J is not None and isinstance(getattr(J, "UPDATE", None), dict) and J.UPDATE.get("g") is not None:
            return bool(J.update_stopped())
        c = _UPDC.get(ROOT)
        if c and 0 <= time.time() - c[0] < 60:
            return c[1]
        import yta_license as YL
        f = getattr(YL, "_update_stop", None)
        v = bool(f(YL.check(), ROOT)) if callable(f) else bool(YL.update_stop())
    except Exception:                                          # noqa: BLE001
        v = False
    _UPDC[ROOT] = (time.time(), v)
    return v


# ------------------------------------------------------------------ small helpers
def _b64e(b):
    return base64.urlsafe_b64encode(b).decode("ascii").rstrip("=")


def _b64d(s):
    return base64.urlsafe_b64decode(str(s) + "=" * (-len(str(s)) % 4))


def _jload(path, default=None):
    try:
        with open(path, encoding="utf-8") as fh:
            return json.load(fh)
    except (OSError, ValueError):
        return default


def _jsave(path, obj):
    """write + rename through a tmp name of this process and thread (readers never see half a file)"""
    os.makedirs(os.path.dirname(path), exist_ok=True)
    tmp = f"{path}.{os.getpid()}.{threading.get_ident()}.tmp"
    try:
        with open(tmp, "w", encoding="utf-8") as fh:
            json.dump(obj, fh, indent=1, ensure_ascii=False)
        for i in range(20):
            try:
                os.replace(tmp, path)
                return
            except PermissionError:
                if i == 19:
                    raise
                time.sleep(0.05 * (i + 1))
    finally:
        if os.path.exists(tmp):
            try:
                os.remove(tmp)
            except OSError:
                pass


def _rm(path):
    G.rmtree(path)


def _now_iso():
    return time.strftime("%Y-%m-%dT%H:%M:%S%z")


def _iso_age(s):
    """seconds since an ISO time this PC wrote (its own clock) - None when unreadable"""
    try:
        import datetime as dt
        t = dt.datetime.strptime(str(s), "%Y-%m-%dT%H:%M:%S%z").timestamp()
        return time.time() - t
    except (TypeError, ValueError):
        return None


def clocks():
    """(wall, monotonic, boot id): boot = round(wall - monotonic) - it moves when the PC restarted (or its clock was set)"""
    w, m = time.time(), time.monotonic()
    return w, m, round(w - m)


def since(mark, conservative=True):
    """seconds since a [wall, mono, boot] mark by this PC's clocks: the smaller of the two (an observer never hurries a
    take-over; conservative=False = the larger: the holder's own fence) - None when the boot changed (the clocks differ)"""
    try:
        w0, m0, b0 = mark[0], mark[1], mark[2]
    except (TypeError, IndexError):
        return None
    w, m, b = clocks()
    if abs(b - b0) > 60:
        return None
    dw, dm = w - w0, m - m0
    return min(dw, dm) if conservative else max(dw, dm)


def _owner_only(path, folder=False):
    """only this Windows / Mac user can read it (icacls / chmod), like studio/cloudssh.py - without a console window"""
    try:
        if os.name == "nt":
            user = os.environ.get("USERNAME") or ""
            if user:
                grant = f"{user}:(OI)(CI)F" if folder else f"{user}:F"
                subprocess.run(["icacls", path, "/inheritance:r", "/grant:r", grant], capture_output=True, timeout=30,
                               creationflags=0x08000000)
        else:
            os.chmod(path, 0o700 if folder else 0o600)
    except (OSError, subprocess.SubprocessError):
        pass


def scrub_paths(ctx, text):
    """a message for the team repo: this PC's folders out of it (the studio folder, the user's home) - the gate refuses them"""
    t = str(text or "")
    for p, rep in ((ctx.root, "<studio>"), (os.path.expanduser("~"), "~")):
        for form in {p, p.replace("\\", "/"), p.replace("\\", "\\\\")}:
            if form and len(form) > 3:
                t = re.sub(re.escape(form), rep, t, flags=re.I)
    t = re.sub(r"(?i)([\\/]+)(users|home)([\\/]+)[^\\/\s\"']+", r"\1\2\3<user>", t)
    return t


def _scrub(ctx, text):
    t = G.hide(text, ctx.secrets() if ctx else ())
    t = re.sub(r"YTA-TEAM-\S+", "YTA-TEAM-[hidden]", t)
    em = ctx.email() if ctx else None
    if em:
        t = re.sub(re.escape(em), "[email hidden]", t, flags=re.I)
    return t


def _log(ctx, msg):
    """team.log in the team folder (never creates it): every line scrubbed, trimmed at 2 MB"""
    try:
        if not os.path.isdir(ctx.home):
            return
        p = ctx.p("team.log")
        try:
            if os.path.getsize(p) > 2 * 2 ** 20:
                with open(p, "rb") as fh:
                    fh.seek(-256 * 1024, os.SEEK_END)
                    tail = fh.read()
                with open(p, "wb") as fh:
                    fh.write(tail)
        except OSError:
            pass
        with open(p, "a", encoding="utf-8") as fh:
            fh.write(time.strftime("%Y-%m-%d %H:%M:%S ") + _scrub(ctx, msg).replace("\n", " | ") + "\n")
    except Exception:                                          # noqa: BLE001 - a log line never breaks anything
        pass


def jkey(j):
    """a request's id as the team names it (refs, file names)"""
    jid = str(j.get("id") or j.get("slug") or "")
    return jid if KEY_RE.match(jid) else hashlib.sha256(jid.encode("utf-8")).hexdigest()[:16]


def _local(ctx):
    d = _jload(ctx.p("local.json"), {}) or {}
    return {"drop": d.get("drop") or "", "alone_until": float(d.get("alone_until") or 0), "public": bool(d.get("public")),
            "private_at": float(d.get("private_at") or 0)}


def _local_set(ctx, **kw):
    d = _jload(ctx.p("local.json"), {}) or {}
    d.update(kw)
    _jsave(ctx.p("local.json"), d)


def alone_on(ctx):
    return _local(ctx)["alone_until"] > time.time()


# ------------------------------------------------------------------ identity (all derived with the team secret: nothing raw in git)
def node_id(ctx, secret=None):
    return G.hid(secret or ctx.secret(), "node", ctx.device(), 12)


def lic_id(ctx, secret=None):
    return G.hid(secret or ctx.secret(), "lic", ctx.member_hash(), 16)


def _lic_or_none(ctx, secret=None):
    try:
        return lic_id(ctx, secret)
    except Exception:                                          # noqa: BLE001
        return None


def seal_key_of(secret, lic_hash):
    """HMAC(team secret, sha256 of a licence code): a team file sealed with it proves BOTH (the member's own 2 PCs have the same
    licence file; a join code that reached someone else seals nothing)"""
    if not secret or not lic_hash:
        return None
    import hmac as _hm
    return _hm.new(secret, b"yta-team-key|" + bytes.fromhex(lic_hash), hashlib.sha256).digest()


def _keys_save(ctx, hashes):
    """keys.json: the licence hashes this PC sealed with (newest first, at most 3) - a renewal keeps the old one readable"""
    out = []
    for h in hashes:
        if isinstance(h, str) and h and h not in out:
            out.append(h)
    _jsave(ctx.p("keys.json"), {"v": 1, "lic": out[:3], "at": time.time()})


def _lic_rotate(ctx, repo=None):
    """this PC's licence file changed (a renewal): keys.json gets the new one first and this PC's node file is sealed again (the
    other PC reads it once it has the same licence) -> True when it changed"""
    cur = ctx.lic_hash()
    old = [h for h in ((_jload(ctx.p("keys.json"), {}) or {}).get("lic") or []) if isinstance(h, str)]
    if not cur:
        return False
    if not old:
        _keys_save(ctx, [cur])
        return False
    if old[0] == cur:
        return False
    _keys_save(ctx, [cur] + old)
    me, secret = ctx.node(), ctx.secret()
    d = (active_nodes(ctx, every=True).get(me) or {})
    if me and secret and d.get("state") != "left":
        oc = write_main(ctx, {f"nodes/{me}.json": G.dumps(_node_doc(ctx, secret, me, ctx.meta().get("label") or "PC",
                                                                  joined=d.get("joined")))}, "team: licence renewed")
        _log(ctx, f"this PC's licence file changed: its node file was sealed again ({oc})")
    return True


def _os_name():
    return "win" if os.name == "nt" else "mac" if sys.platform == "darwin" else "linux"


def _node_doc(ctx, secret, me, label, state="active", joined=None):
    """this PC's node file: sealed with the team's sealing key (the team secret AND this PC's licence code - a PC of another
    licence can neither forge it nor pass the join's check of it); "lic" = the member's hash (a hint: the same member with
    another licence file)"""
    return G.seal(ctx.seal_key(secret), "node", {"v": TEAM_V, "node": me, "lic": lic_id(ctx, secret), "label": label,
                                                 "os": _os_name(), "state": state, "joined": joined or _now_iso()})


# ------------------------------------------------------------------ the join code (page to page only)
def _make_code(team8, repo, secret):
    b = _b64e(json.dumps({"t": team8, "r": repo, "k": _b64e(secret)}, separators=(",", ":")).encode("utf-8"))
    return f"YTA-TEAM-1-{b}-{hashlib.sha256(('yta-team|' + b).encode()).hexdigest()[:6]}"


def _parse_code(text):
    """-> (team8, "owner/yta-team-<team8>", secret bytes) or None. Every space / line break inside is dropped (a code carried
    over in a note or an email to oneself often comes back wrapped)"""
    m = CODE_RE.match(re.sub(r"\s+", "", str(text or "")))
    if not m:
        return None
    b, chk = m.groups()
    if hashlib.sha256(("yta-team|" + b).encode()).hexdigest()[:6] != chk:
        return None
    try:
        d = json.loads(_b64d(b).decode("utf-8"))
        t, r, k = str(d["t"]), str(d["r"]), _b64d(d["k"])
    except (KeyError, TypeError, ValueError, UnicodeDecodeError):
        return None
    if not re.fullmatch(r"[0-9a-f]{8}", t) or not REPO_RE.match(r) or not r.endswith("/yta-team-" + t) or len(k) != 32:
        return None
    return t, r, k


def code(ctx=None):
    """the join code, rebuilt from secret.json - for POST /api/team/code ONLY (never printed, logged or stored elsewhere)"""
    ctx = ctx or here()
    if not linked(ctx):
        return None
    s = ctx.secret()
    d = (ctx._sec or (None, None, {}))[2] or {}
    if not s or not d.get("team") or not d.get("repo"):
        return None
    return _make_code(d["team"], d["repo"], s)


def _write_secret(ctx, team8, repo, secret):
    """secret.json, owner-only, written whole under a temp name and renamed in (a reader never sees half of it: an unreadable
    secret would make every team file look forged)"""
    p = ctx.p("secret.json")
    tmp = f"{p}.{os.getpid()}.{threading.get_ident()}.tmp"
    data = json.dumps({"v": 1, "team": team8, "repo": repo, "secret": _b64e(secret)}).encode("utf-8")
    try:
        if os.name == "nt":
            with open(tmp, "wb") as fh:
                fh.write(data)
        else:
            fd = os.open(tmp, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
            with os.fdopen(fd, "wb") as fh:
                fh.write(data)
        _owner_only(tmp)
        for i in range(20):
            try:
                os.replace(tmp, p)
                break
            except PermissionError:
                if i == 19:
                    raise
                time.sleep(0.05 * (i + 1))
    finally:
        if os.path.exists(tmp):
            try:
                os.remove(tmp)
            except OSError:
                pass
    _owner_only(p)


# ------------------------------------------------------------------ GitHub CLI checks
def _tools_missing():
    """"no_git" / "no_gh" / None"""
    git = shutil.which("git")
    if not git:
        return "no_git"
    if sys.platform == "darwin" and git == "/usr/bin/git":          # without the Command Line Tools it opens an installer dialog
        try:
            if subprocess.run(["xcode-select", "-p"], capture_output=True, timeout=10).returncode != 0:
                return "no_git"
        except (OSError, subprocess.SubprocessError):
            return "no_git"
    if G._gh(["--version"], timeout=20).rc != 0:
        return "no_gh"
    return None


def _gh_err(r):
    """a failed gh call -> {"error": code} (the page words the code; "why" = GitHub's own words for the console / a bug report,
    never shown on the page)"""
    e = (r.err or "") + " " + (r.text() if r.rc else "")
    if re.search(r"HTTP 401|auth login|not logged|authentication|bad credentials|gh auth", e, re.I):
        return {"error": "no_login"}
    if re.search(r"dial tcp|connect|timed? ?out|no such host|network|resolve|unreachable|EOF", e, re.I):
        return {"error": "net"}
    return {"error": "gh", "why": G.hide(e.strip())[:160]}


def _lic_why(e):
    """a LicenseError -> a code the page words (expired / revoked / devices / missing / other)"""
    s = str(e).lower()
    return ("expired" if "expired" in s else "revoked" if "revoked" in s else "missing" if "no licence file" in s
            else "devices" if ("computer" in s or "device" in s) else "other")


def _login():
    r = G._gh(["api", "user", "-q", ".login"], timeout=30)
    login = r.text() if r.rc == 0 else ""
    if not LOGIN_RE.match(login):
        return None, _gh_err(r) if r.rc else {"error": "no_login"}
    return login, None


class _Fail(Exception):
    def __init__(self, **kw):
        super().__init__(kw.get("error", "error"))
        self.d = kw


def _cleanup_failed(ctx, made):
    for f in ("repo.git", "repo.git.tmp", "secret.json", "team.json", "keys.json"):
        _rm(ctx.p(f))
    if made:
        G.rmtree(ctx.home)
    ctx._sec = None


# ------------------------------------------------------------------ link / join / invite / unlink
def link(check=False, ctx=None):
    """POST /api/team/link: a private repo in the member's GitHub account + this PC as "PC 1". check=True: only the gh login
    (the page's ask names it). Errors are codes: no_git, no_gh, no_login, net, gh, private, linked"""
    ctx = ctx or here()
    if linked(ctx):
        return {"error": "linked"}
    miss = _tools_missing()
    if miss:
        return {"error": miss}
    login, err = _login()
    if err:
        return err
    if check:
        return {"login": login}
    team8, secret = secrets.token_hex(4), secrets.token_bytes(32)
    r = G._gh(["api", "-X", "POST", "user/repos", "-f", f"name=yta-team-{team8}", "-F", "private=true",
               "-f", "description=Team mode of the YTA studio (private, written by the studio - do not edit)",
               "-F", "has_issues=false", "-F", "has_projects=false", "-F", "has_wiki=false", "-F", "auto_init=false"], timeout=60)
    if r.rc != 0:
        return _gh_err(r)
    d = G.loads(r.out) or {}
    if d.get("private") is not True:
        return {"error": "private"}
    full = str(d.get("full_name") or "")
    if not REPO_RE.match(full) or not full.endswith("/yta-team-" + team8):
        return {"error": "gh", "why": "GitHub answered with another repository name"}
    made = not os.path.isdir(ctx.home)
    try:
        os.makedirs(ctx.home, exist_ok=True)
        _owner_only(ctx.home, folder=True)
        _write_secret(ctx, team8, full, secret)
        _keys_save(ctx, [ctx.lic_hash()])
        repo = G.Repo(ctx, url=ctx.remote_base + full + ".git")
        repo.init()
        me = node_id(ctx, secret)
        files = {"team.json": G.dumps(G.seal(secret, "team", {"v": TEAM_V, "team": team8, "made": _now_iso(), "by": me})),
                 f"nodes/{me}.json": G.dumps(_node_doc(ctx, secret, me, "PC 1"))}
        with G.lock(ctx.home):
            oc, why = repo.write_main(files, "team: link")        # main first: it becomes the repo's default branch
        if oc != G.OK:
            raise _Fail(error="no_login" if oc == G.AUTH else "net", why=why[:160])
        _jsave(ctx.p("team.json"), {"v": 1, "team": team8, "repo": full, "node": me, "label": "PC 1", "joined": _now_iso()})
    except _Fail as f:
        _cleanup_failed(ctx, made)
        return f.d
    except G.Refused as e:
        _cleanup_failed(ctx, made)
        return {"error": "gh", "why": str(e)[:160]}
    except Exception as e:                                     # noqa: BLE001
        _cleanup_failed(ctx, made)
        return {"error": "gh", "why": _scrub(ctx, f"{type(e).__name__}: {e}")[:160]}
    _log(ctx, f"linked: team {team8}, this PC = PC 1")
    sync(ctx)
    if AUTO_LOOP:
        start_loop(ctx)
    return {"ok": True, "label": "PC 1"}


def _read_nodes(repo, keys, ref=G.MAIN, raw_out=None):
    """{node: its node file} of every node file the team's sealing key sealed (this PC's licence - or one before a renewal: its
    index in "_k", 0 = today's) and of this protocol version; raw_out (a dict): every other node file as JSON says it (a forged
    one, another licence, another version: hints only, never trusted - the YouTube turn counts them, the page names them)"""
    paths = [p for p in repo.ls("nodes/", ref) if p.endswith(".json")]
    got = repo.read_many([(ref, p) for p in paths])
    out = {}
    for (_, p), raw in got.items():
        nid = os.path.basename(p)[:-5]
        d, k = G.unseal_k(keys, "node", raw) if raw else (None, None)
        if d and d.get("node") == nid and d.get("v") == TEAM_V:
            out[nid] = dict(d, _k=k)
        elif raw is not None and raw_out is not None:
            r = G.loads(raw) or {}
            raw_out[nid] = {"label": str(r.get("label") or "PC")[:40], "state": r.get("state"), "lic": r.get("lic"),
                            "v": r.get("v"), "sealed": d is not None}
    return out


def raw_nodes(repo):
    """{node: what its node file says} of EVERY node file on main, sealed or not (studio/teamturn.py: a PC of the team that this
    PC cannot verify - another licence file, another version - still counts as there: the turn waits for it)"""
    paths = [p for p in repo.ls("nodes/") if p.endswith(".json")]
    got = repo.read_many([(G.MAIN, p) for p in paths])
    return {os.path.basename(p)[:-5]: (G.loads(raw) or {}) for (_, p), raw in got.items() if raw is not None}


def join(code_text, ctx=None, check=False):
    """POST /api/team/join: this PC joins the team the code names. check=True: nothing is accepted or written - only
    {owner, login, mine} (the page asks "this team is in the GitHub account <owner> - yours?" before the join). The join itself
    needs a PC of the team that PROVES it is on this PC's licence (its node file opens with this PC's sealing key: the team
    secret + this PC's licence code) - a code from someone else joins nothing. Errors: bad_code, linked, no_git, no_gh,
    no_login, no_access (+ login), net, licence (+ why: expired / revoked / devices / missing / other), same_pc, full,
    other_licence, licence_differs (the same member, another licence file), no_team (no PC in that team any more)"""
    ctx = ctx or here()
    parsed = _parse_code(code_text)
    if not parsed:
        return {"error": "bad_code"}
    team8, full, secret = parsed
    if linked(ctx):
        return {"error": "linked"}
    miss = _tools_missing()
    if miss:
        return {"error": miss}
    login, err = _login()
    if err:
        return err
    owner = full.split("/", 1)[0]
    if check:
        return {"owner": owner, "login": login, "mine": owner.casefold() == login.casefold()}
    try:
        ctx.licence()
    except Exception as e:                                     # noqa: BLE001 - LicenseError: the PC's own licence check
        return {"error": "licence", "why": _lic_why(e)}
    if not ctx.lic_hash():
        return {"error": "licence", "why": "missing"}
    r = G._gh(["api", "user/repository_invitations"], timeout=30)      # the first PC added this PC's GitHub account: accept it
    if r.rc == 0:
        try:
            invs = json.loads(r.out or "[]")
        except ValueError:
            invs = []
        for inv in invs if isinstance(invs, list) else []:
            fn = str(((inv or {}).get("repository") or {}).get("full_name") or "")
            if fn.casefold() == full.casefold() and str(inv.get("id") or "").isdigit():
                G._gh(["api", "-X", "PATCH", f"user/repository_invitations/{inv['id']}"], timeout=30)
    made = not os.path.isdir(ctx.home)
    label = None
    try:
        os.makedirs(ctx.home, exist_ok=True)
        _owner_only(ctx.home, folder=True)
        repo = G.Repo(ctx, url=ctx.remote_base + full + ".git")
        repo.init()
        with G.lock(ctx.home):
            oc, why = repo.fetch()
        if oc in (G.GONE, G.AUTH):
            raise _Fail(error="no_access", login=login)
        if oc != G.OK:
            raise _Fail(error="net")
        tj = G.unseal(secret, "team", repo.read("team.json") or b"")
        if not tj or tj.get("team") != team8:
            raise _Fail(error="bad_code")
        me, my_lic = node_id(ctx, secret), lic_id(ctx, secret)
        rawn = {}
        nodes = _read_nodes(repo, [ctx.seal_key(secret)], raw_out=rawn)    # (only this PC's licence of today proves a node)
        mine = nodes.get(me)
        active = {n: d for n, d in nodes.items() if d.get("state") == "active" and n != me}
        if mine and mine.get("state") == "active":
            # this PC is in the team already: its studio folder moved or was cloned again (a re-join keeps its label) -
            # unless another studio folder of this PC is live in the team right now (its beat is fresh by this PC's own clock)
            b = G.loads(repo.ref_read(f"team-beat/{me}", "beat.json") or b"")
            age = _iso_age((b or {}).get("at"))
            if age is not None and age < REJOIN_S:
                raise _Fail(error="same_pc")
        if not active and not (mine and mine.get("state") == "active"):
            # no PC of this team proves this PC's licence: a code from someone else (another member's team), the same member
            # with another licence file, or a team whose PCs all left - nothing is joined
            others = {n: d for n, d in rawn.items() if n != me and d.get("state") != "left"}
            if others:
                raise _Fail(error="licence_differs" if any(d.get("lic") == my_lic for d in others.values()) else "other_licence")
            raise _Fail(error="no_team")
        if len(active) >= 2:
            raise _Fail(error="full")
        taken = {d.get("label") for d in active.values()}
        mine = mine or rawn.get(me)
        label = (mine or {}).get("label") if (mine or {}).get("label") not in taken else None
        label = label or next((x for x in LABELS if x not in taken), "PC 2")
        _write_secret(ctx, team8, full, secret)
        _keys_save(ctx, [ctx.lic_hash()])
        with G.lock(ctx.home):
            oc, why = repo.write_main({f"nodes/{me}.json": G.dumps(_node_doc(ctx, secret, me, label,
                                                                                joined=(mine or {}).get("joined")))},
                                      "team: join")
        if oc != G.OK:
            raise _Fail(error="no_access", login=login) if oc in (G.AUTH, G.GONE) else _Fail(error="net")
        _jsave(ctx.p("team.json"), {"v": 1, "team": team8, "repo": full, "node": me, "label": label, "joined": _now_iso()})
    except _Fail as f:
        _cleanup_failed(ctx, made)
        return f.d
    except G.Refused as e:
        _cleanup_failed(ctx, made)
        return {"error": "gh", "why": str(e)[:160]}
    except Exception as e:                                     # noqa: BLE001
        _cleanup_failed(ctx, made)
        return {"error": "gh", "why": _scrub(ctx, f"{type(e).__name__}: {e}")[:160]}
    _log(ctx, f"joined team {team8} as {label}" + (" (a re-join of this PC)" if mine else ""))
    sync(ctx)
    if AUTO_LOOP:
        start_loop(ctx)
    return {"ok": True, "label": label}


def invite(login, ctx=None):
    """POST /api/team/invite: the other PC uses another GitHub account - give it push access (only while 1 PC is linked)"""
    ctx = ctx or here()
    if not linked(ctx):
        return {"error": "not_linked"}
    login = str(login or "").strip().lstrip("@")
    if not LOGIN_RE.match(login):
        return {"error": "bad_login"}
    if len(active_nodes(ctx)) > 1:
        return {"error": "full"}
    r = G._gh(["api", "-X", "PUT", f"repos/{ctx.repo_name()}/collaborators/{login}", "-f", "permission=push"], timeout=30)
    if r.rc != 0:
        return _gh_err(r)
    _log(ctx, "invited another GitHub account to the team repo")
    return {"ok": True, "login": login}


def alone(hours=None, off=False, ctx=None):
    """run alone (no YouTube turn) for ALONE_H hours, or off"""
    ctx = ctx or here()
    if not linked(ctx):
        return {"error": "not_linked"}
    try:
        h = min(max(float(hours or ALONE_H), 0.1), ALONE_H)    # never longer than ALONE_H (the page asks for 6 hours)
    except (TypeError, ValueError):
        h = ALONE_H
    until = 0 if off else time.time() + h * 3600
    _local_set(ctx, alone_until=until)
    _log(ctx, "run alone " + ("off" if off else f"until {time.strftime('%Y-%m-%d %H:%M', time.localtime(until))}"))
    return {"ok": True, "alone_until": until}


def set_drop(path, ctx=None):
    """the drop folder (this PC's own path: never sent to git) - "" clears it"""
    ctx = ctx or here()
    if not linked(ctx):
        return {"error": "not_linked"}
    path = str(path or "").strip().strip('"')
    if not path:
        _local_set(ctx, drop="")
        return {"ok": True, "path": ""}
    p = os.path.abspath(os.path.expanduser(path))
    if not os.path.isdir(p):
        return {"error": "drop_bad", "why": "no_folder"}                 # (codes: the page words them)
    probe = os.path.join(p, f".yta-team-probe-{os.getpid()}")
    try:
        with open(probe, "w", encoding="utf-8") as fh:
            fh.write("ok")
        os.remove(probe)
    except OSError as e:
        _log(ctx, f"drop folder: this PC cannot write there ({e.strerror or e})")
        return {"error": "drop_bad", "why": "no_write"}
    _local_set(ctx, drop=p)
    return {"ok": True, "path": p}


def _turn_mine(ctx):
    """this PC holds the YouTube turn now (a live process of it)"""
    h = _jload(ctx.p("held", "turn.json"))
    if not isinstance(h, dict):
        return None
    age = since(h.get("mark"))
    if age is None or age > 3 * LEASE_BEAT_S or not G._pid_alive(h.get("pid", -1)):
        return None
    return h


def _unlink_busy(ctx):
    h = _turn_mine(ctx)
    if h:
        return h.get("title") or h.get("slug") or "a footage download"
    for j in _team_jobs(ctx):
        b = j["team"]
        if b.get("role") == "worker" and b.get("claimed") and j.get("status") in ("running", "waiting"):
            return j.get("title") or j.get("slug")
        if b.get("role") == "home" and j.get("status") == "sent" and b.get("state") in ("sending", "sent", "got", "running"):
            return j.get("title") or j.get("slug")
    return None


def unlink(ctx=None):
    """this PC leaves the team: its node file says "left", its beat goes, the local team files go (team.log stays). Refused while
    it holds the YouTube turn, makes a received video or sent one that is not settled ({"error": "busy", "title"})"""
    ctx = ctx or here()
    if not linked(ctx):
        return {"error": "not_linked"}
    busy = _unlink_busy(ctx)
    if busy:
        return {"error": "busy", "title": busy}
    from studio import teamsend as TS
    note = ""
    try:
        TS.giveback_all(ctx)
    except Exception as e:                                     # noqa: BLE001
        _log(ctx, f"unlink: give back failed ({e})")
    secret, me = ctx.secret(), ctx.node()
    repo = G.Repo(ctx)
    try:
        with G.lock(ctx.home, wait=60):
            d = (active_nodes(ctx, every=True).get(me) or {})
            oc, why = repo.write_main({f"nodes/{me}.json": G.dumps(_node_doc(ctx, secret, me, ctx.meta().get("label") or "PC",
                                                                                state="left", joined=d.get("joined")))},
                                      "team: unlink")
            tip = repo.ref_tip(f"team-beat/{me}")
            if oc == G.OK and tip:
                repo.ref_delete(f"team-beat/{me}", tip)
            want = repo.ref_tip(f"team-yt/want-{me}")
            if oc == G.OK and want:
                repo.ref_delete(f"team-yt/want-{me}", want)
            kept = (_jload(ctx.p("turn.json"), {}) or {}).get("kept") or {}
            if oc == G.OK and kept.get("sha") and repo.ref_tip(TURN) == kept["sha"]:
                repo.ref_delete(TURN, kept["sha"])             # a YouTube turn this PC kept for a redo: the other PC need not wait
    except Exception as e:                                     # noqa: BLE001
        oc, why = G.NET, str(e)
    if oc != G.OK:
        note = "repo_unreachable"
    try:
        TS.clean_blocks(ctx)
    except Exception as e:                                     # noqa: BLE001
        _log(ctx, f"unlink: could not clean the team blocks ({e})")
    stop_loop(ctx)
    _log(ctx, "unlinked" + (" (the repo could not be reached: only this PC's side)" if note else ""))
    _rm(ctx.p("team.json"))                                    # the linked flag first: every hook stops now
    for f in ("secret.json", "keys.json", "repo.git", "state.json", "seen.json", "outbox", "waits", "held", "local.json",
              "beat.json", "turn.json"):
        _rm(ctx.p(f))
    ctx._sec = None
    return {"ok": True, **({"note": note} if note else {})}


# ------------------------------------------------------------------ what the last sync saw (local reads, no network)
def active_nodes(ctx, every=False):
    """{node: node file} from the last fetch (state.json's copy; every=True: left ones too)"""
    st = _jload(ctx.p("state.json"), {}) or {}
    nodes = st.get("nodes") or {}
    return {n: d for n, d in nodes.items() if every or d.get("state") == "active"}


def other_node(ctx, any_key=False):
    """(node id, node file) of the other active PC that proves THIS PC's licence of today (its node file opened with the
    sealing key of index 0 - videos go only there), or (None, None). any_key: also one proven with an older licence of this PC
    (the other PC has not got the renewed licence file yet: "licence_old")"""
    me = ctx.node()
    for n, d in active_nodes(ctx).items():
        if n != me and (d.get("_k") == 0 or (any_key and d.get("_k") is not None)):
            return n, d
    return None, None


def remove_node(which, ctx=None):
    """POST /api/team/remove, `python -m studio.team remove <PC> --yes`: a PC of the team that is GONE (after a fresh fetch, its
    beat has not moved for FORCE_BACK_S by this PC's clock, or it has none) is marked "left" - its place frees up for the PC that
    replaced it (a licence moved by Papa Tahibou TALL, a PC sold). Its videos sent from here: take them back (takeback --force).
    -> {ok, label} | {error: not_linked | not_found | me | alive | net}"""
    ctx = ctx or here()
    if not linked(ctx):
        return {"error": "not_linked"}
    me = ctx.node()
    nodes = active_nodes(ctx)
    node = next((n for n, d in nodes.items() if n == which or str(d.get("label") or "").casefold() == str(which or "").casefold()),
                None)
    if not node:
        return {"error": "not_found"}
    if node == me:
        return {"error": "me"}
    try:
        ok, oc, why = sync_refs(ctx)
    except G.Busy:
        ok = False
    if not ok:
        return {"error": "net"}
    from studio import teamsend as TS
    d = nodes[node]
    try:
        with G.lock(ctx.home, wait=60):
            if not TS._gone(ctx, node, G.Repo(ctx)):
                return {"error": "alive"}
    except G.Busy:
        return {"error": "net"}
    body = {k: v for k, v in d.items() if not k.startswith("_") and k != "mac"}
    body.update(state="left", removed_by=me, removed=_now_iso())
    oc = write_main(ctx, {f"nodes/{node}.json": G.dumps(G.seal(ctx.seal_key(), "node", body))}, "team: a PC that is gone was "
                    "removed", queue=False)
    if oc != G.OK:
        return {"error": "net"}
    _log(ctx, f"removed {d.get('label') or 'a PC'} from the team (no sign of life for {int(FORCE_BACK_S // 3600)} h)")
    sync(ctx, copies="none")
    return {"ok": True, "label": d.get("label") or "PC"}


def label_of(ctx, node, default="your other PC"):
    if not node:
        return default
    d = active_nodes(ctx, every=True).get(node) or {}
    return d.get("label") or default


def _team_jobs(ctx):
    """every local request with a team block"""
    out = []
    for p in glob.glob(os.path.join(ctx.proj, "*", "job.json")):
        j = _jload(p)
        if isinstance(j, dict) and isinstance(j.get("team"), dict):
            j["slug"] = j.get("slug") or os.path.basename(os.path.dirname(p))
            j["_p"] = p
            out.append(j)
    return out


def save_job(j):
    p = j.pop("_p", None)
    if p:
        _jsave(p, j)
        j["_p"] = p


# ------------------------------------------------------------------ the sync (one loop iteration)
def sync_refs(ctx, timeout=30):
    """fetch the team repo (main + beats + YouTube turn + claims, --prune) and note what changed by THIS PC's clock (seen.json)
    -> (ok, outcome, why). Read state only from refs/remotes/origin/* after it."""
    repo = G.Repo(ctx)
    with G.lock(ctx.home, wait=LOCK_WAIT_S):
        oc, why = repo.fetch(timeout=timeout)
        seen = _jload(ctx.p("seen.json"), {}) or {}
        mark = list(clocks())
        seen["last_fetch"] = {"ok": oc == G.OK, "outcome": oc, "why": why[:200], "at": mark}
        if oc == G.OK:
            seen["last_fetch_ok"] = mark
            beats, sb = repo.refs("team-beat/"), seen.setdefault("beats", {})
            got = repo.read_many([(f"refs/remotes/origin/{name}", "beat.json") for name in beats])
            for (ref, _), raw in got.items():
                node = ref.rsplit("/", 1)[-1]
                b = G.loads(raw or b"") or {}
                n, old = b.get("n"), sb.get(node)
                if not old or old[0] != n or since(old[1:]) is None:
                    sb[node] = [n] + mark
            for node in [x for x in sb if f"team-beat/{x}" not in beats]:
                sb.pop(node, None)
            leases, sl = repo.refs("team-yt/"), seen.setdefault("leases", {})
            for name, sha in leases.items():
                old = sl.get(name)
                if not old or old[0] != sha or since(old[1:]) is None:   # a new tip (or the PC restarted): its clock starts now
                    sl[name] = [sha] + mark
            for name in [x for x in sl if x not in leases]:
                sl.pop(name, None)
        _jsave(ctx.p("seen.json"), seen)
    return oc == G.OK, oc, why


def fetch_fresh(ctx):
    """this PC's last successful fetch was within FRESH_S (by its own clock)"""
    seen = _jload(ctx.p("seen.json"), {}) or {}
    age = since(seen.get("last_fetch_ok"), conservative=False)
    return age is not None and age <= FRESH_S


def _flush_outbox(ctx):
    """main writes that waited for the internet (results, node file): the newest content of each path, one push"""
    d = ctx.p("outbox")
    items = sorted(glob.glob(os.path.join(d, "*.json")))
    if not items:
        return True
    files, done = {}, []
    for f in items:
        o = _jload(f)
        if isinstance(o, dict) and isinstance(o.get("files"), dict):
            for path, b64 in o["files"].items():
                files[path] = _b64d(b64) if b64 is not None else None
        done.append(f)
    if not files:
        for f in done:
            _rm(f)
        return True
    try:
        with G.lock(ctx.home):
            oc, why = G.Repo(ctx).write_main(files, "team: queued results")
    except G.Refused as e:
        _log(ctx, str(e))
        oc = G.OK                                               # a refused file never goes: dropped from the outbox
    except Exception as e:                                     # noqa: BLE001
        _log(ctx, f"outbox: {e}")
        return False
    if oc == G.OK:
        for f in done:
            _rm(f)
        return True
    return False


def _outbox_drop(ctx, files):
    """these paths out of every queued write (a newer copy of them just landed)"""
    for f in glob.glob(ctx.p("outbox", "*.json")):
        o = _jload(f)
        if not isinstance(o, dict) or not isinstance(o.get("files"), dict):
            continue
        left = {k: v for k, v in o["files"].items() if k not in files}
        if len(left) == len(o["files"]):
            continue
        if left:
            _jsave(f, {"files": left})
        else:
            _rm(f)


def queue_main(ctx, files):
    """a main write for later (no internet now): outbox/<time>.json"""
    _jsave(ctx.p("outbox", f"{time.time():.6f}-{os.getpid()}-{threading.get_ident()}.json"),
           {"files": {k: (_b64e(v) if v is not None else None) for k, v in files.items()}})


def write_main(ctx, files, msg, queue=True, timeout_lock=NET_TIMEOUT * 4, timeout=30):
    """one main write now -> outcome; queue=True: on a network failure it waits in the outbox (never for claims)"""
    try:
        with G.lock(ctx.home, wait=timeout_lock):
            oc, why = G.Repo(ctx).write_main(files, msg, timeout=timeout)
    except G.Busy as e:
        oc, why = G.NET, str(e)
    except G.Refused as e:                                     # never queued: it would be refused again
        _log(ctx, f"{msg}: {e}")
        return "refused"
    if oc == G.OK:
        _outbox_drop(ctx, files)                               # an older queued copy of these files never overwrites them later
    if oc != G.OK:
        _log(ctx, f"{msg}: not written now ({oc}: {why})" + (" - it waits in the outbox" if queue else ""))
        if queue:
            queue_main(ctx, files)
    return oc


def read_main(ctx, path):
    try:
        with G.lock(ctx.home, wait=30):
            return G.Repo(ctx).read(path)
    except G.Busy:
        return None


# ------------------------------------------------------------------ the beat
_GPU = {}
_LAST_BEAT = {}


def _gpu():
    """an NVIDIA card is used here (studio.reapchannel.an_device, cached 6 h)"""
    if _GPU.get("t", 0) > time.time() - 6 * 3600:
        return _GPU.get("v")
    try:
        from studio import reapchannel as RC
        v = RC.an_device() == "cuda"
    except Exception:                                          # noqa: BLE001
        v = None
    _GPU.update(t=time.time(), v=v)
    return v


def _proxies(ctx):
    if ctx.root != ROOT:
        return 0
    try:
        from studio import netproxy
        return len([l for l in netproxy.lanes() if l.get("proxy")])
    except Exception:                                          # noqa: BLE001
        return 0


def style_sha(folder):
    """12 hex of a style's theme.py ("" without one): the same id with another look is another style"""
    try:
        with open(os.path.join(folder, "theme.py"), "rb") as fh:
            return hashlib.sha256(fh.read()).hexdigest()[:12]
    except OSError:
        return ""


def style_dirs(ctx):
    """{style id: its folder} of every member / pack / add-on style this install has"""
    out = {}
    for base in (os.path.join(ctx.root, "library", "style_pack"), os.path.join(ctx.root, "user_styles")):
        if os.path.isdir(base):
            for x in os.listdir(base):
                if os.path.isdir(os.path.join(base, x)) and not x.startswith("."):
                    out[x] = os.path.join(base, x)
    if ctx.root == ROOT:
        try:
            from studio import addons
            for d in addons.installed_dirs("style"):
                out.setdefault(os.path.basename(d), d)
        except Exception:                                      # noqa: BLE001
            pass
    return out


def _code_here(ctx):
    """the tool's code ON DISK as the 2 PCs compare it: the git trees of studio/ and app/ at HEAD (an update that changed only
    docs or What's new changes neither; re-read once a minute - never the commit a running studio started with: a studio that
    restarted for any reason never makes the 2 PCs "different versions")"""
    if ctx.code:
        return ctx.code
    if ctx.root != ROOT:
        return None
    c = _GPU.get("code")
    if isinstance(c, tuple) and time.time() - c[0] < 60:
        return c[1]
    try:
        r = subprocess.run(["git", "-C", ctx.root, "rev-parse", "HEAD:studio", "HEAD:app"], capture_output=True, text=True,
                           timeout=10, **G.NO_WINDOW)
        v = "".join(x[:6] for x in r.stdout.split()) if r.returncode == 0 and r.stdout.strip() else None
    except (OSError, subprocess.SubprocessError):
        v = None
    _GPU["code"] = (time.time(), v)
    return v


def _progress_line(ctx, slug):
    try:
        if ctx.root != ROOT:
            d = _jload(os.path.join(ctx.proj, slug, "progress.json"))
            if not isinstance(d, dict):
                return "", 0
            from studio import progress as PG
            return PG.line(slug, d), PG.overall(d)
        from studio import progress as PG
        if not os.path.isfile(os.path.join(ctx.proj, slug, "progress.json")):
            return "", 0
        d = PG.load(slug)
        return PG.line(slug, d), PG.overall(d)
    except Exception:                                          # noqa: BLE001
        return "", 0


def beat_doc(ctx, n):
    """what this PC tells the other one every BEAT_S (no path, no IP, no key)"""
    now, jobs, newest = None, [], 0
    for p in glob.glob(os.path.join(ctx.proj, "*", "job.json")):
        j = _jload(p)
        if not isinstance(j, dict) or j.get("kind"):
            continue
        slug = j.get("slug") or os.path.basename(os.path.dirname(p))
        b = j.get("team") if isinstance(j.get("team"), dict) else None
        if j.get("status") == "running" and not (b and b.get("role") == "home"):
            t = os.path.getmtime(p)
            if t > newest:
                newest = t
                line, _ = _progress_line(ctx, slug)
                now = {"slug": slug, "title": str(j.get("title") or slug)[:120], "line": scrub_paths(ctx, line)[:200]}
        if b and b.get("role") == "worker" and j.get("status") != "returned":
            line, pct = _progress_line(ctx, slug)
            st = {"done": "done", "error": "error", "running": "running"}.get(j.get("status"), "got")
            jobs.append({"job": b.get("job"), "home": b.get("home"), "epoch": b.get("epoch"), "slug": slug, "state": st,
                         "line": scrub_paths(ctx, line)[:200], "pct": pct})
    try:
        free = round(shutil.disk_usage(ctx.proj if os.path.isdir(ctx.proj) else ctx.root).free / 1e9, 1)
    except OSError:
        free = None
    held = _turn_mine(ctx)
    waits = []
    for f in glob.glob(ctx.p("waits", "*.json")):
        w = _jload(f)
        if isinstance(w, dict) and G._pid_alive(w.get("pid", -1)):
            waits.append(w)
    yt = ({"slug": held.get("slug"), "title": str(held.get("title") or "")[:120], "waiting": False} if held else
          {"slug": waits[0].get("slug"), "title": str(waits[0].get("title") or "")[:120], "waiting": True} if waits else None)
    styles = {sid: style_sha(d) for sid, d in sorted(style_dirs(ctx).items())[:200]}
    return {"v": TEAM_V, "node": ctx.node(), "n": n, "at": _now_iso(), "tv": TEAM_V, "code": _code_here(ctx), "studio": True,
            "gpu": _gpu(), "free_gb": free, "login": os.path.isfile(os.path.join(ctx.root, "cookies.txt")),
            "proxies": _proxies(ctx), "styles": styles, "now": now, "jobs": jobs[:50], "yt": yt,
            **({"upd": "stopped"} if update_stopped(ctx) else {})}       # (the 48-hour update rule: the other PC sends it nothing)


def push_beat(ctx, force=False):
    """force-push this PC's beat (every BEAT_S; force: now)"""
    if not force and time.time() - _LAST_BEAT.get(ctx.home, 0) < BEAT_S:
        return None
    me, secret = ctx.node(), ctx.secret()
    key = ctx.seal_key(secret) if secret else None
    if not me or not secret or not key:
        return None
    bn = _jload(ctx.p("beat.json"), {}) or {}
    n = int(bn.get("n") or 0) + 1
    doc = beat_doc(ctx, n)
    oc = G.NET
    for attempt in (1, 2):
        try:
            with G.lock(ctx.home, wait=60):
                oc, why, _ = G.Repo(ctx).ref_force(f"team-beat/{me}", {"beat.json": G.dumps(G.seal(key, "beat", doc))}, "beat")
            break
        except G.Busy:
            oc = G.NET
            break
        except G.Refused as e:                         # a title / progress line the gate refuses: never a PC that looks offline
            _log(ctx, f"beat: refused ({e.why}) - " + ("sent again without its titles and progress lines" if attempt == 1 else
                                                      "not sent"))
            doc, oc = _bare_beat(doc), G.NET
    if oc == G.OK:
        _jsave(ctx.p("beat.json"), {"n": n})
        _LAST_BEAT[ctx.home] = time.time()
    return oc


def _bare_beat(doc):
    """a beat without any title, slug or progress line (the gate refused the full one): the other PC still sees this one alive"""
    b = {k: v for k, v in doc.items() if k not in ("now", "jobs", "yt")}
    b["now"] = {"slug": "", "title": "", "line": ""} if doc.get("now") else None
    b["jobs"] = [{k: x.get(k) for k in ("job", "home", "epoch", "state", "pct")} for x in doc.get("jobs") or []]
    b["yt"] = {"slug": "", "title": "", "waiting": bool((doc.get("yt") or {}).get("waiting"))} if doc.get("yt") else None
    return b


def _read_beats(ctx, keys):
    repo = G.Repo(ctx)
    names = repo.refs("team-beat/")
    got = repo.read_many([(f"refs/remotes/origin/{n}", "beat.json") for n in names])
    out = {}
    for (ref, _), raw in got.items():
        node = ref.rsplit("/", 1)[-1]
        b = G.unseal(keys, "beat", raw) if raw else None
        if b and b.get("node") == node:
            out[node] = b
        elif raw:
            out[node] = {"node": node, "bad": True, "tv": (G.loads(raw) or {}).get("tv")}
    return out


def _read_lease(ctx, keys):
    repo = G.Repo(ctx)
    tip = repo.ref_tip(TURN)
    if not tip:
        return None
    raw = repo.ref_read(TURN, "lease.json")
    d = G.unseal(keys, "lease", raw) if raw else None
    return dict(d or {"unverified": True}, sha=tip)


def _privacy(ctx, now=False):
    """once a day (now=True: at a send): the team repo is still private (an explicit "false" stops every send until it is private
    again; no answer from gh changes nothing)"""
    loc = _local(ctx)
    if not now and time.time() - loc["private_at"] < PRIVATE_CHECK_S and not loc["public"]:
        return
    r = G._gh(["api", f"repos/{ctx.repo_name()}", "-q", ".private"], timeout=30)
    if r.rc == 0 and r.text() in ("true", "false"):
        _local_set(ctx, public=r.text() == "false", private_at=time.time())
        if r.text() == "false":
            _log(ctx, "the team repo is NOT private any more - nothing is sent until it is private again")


def repo_public(ctx):
    return _local(ctx)["public"]


def sync(ctx=None, copies="thread"):
    """one loop iteration: fetch, the outbox, the home and worker duties, this PC's beat, state.json -> state() or None.
    copies: "thread" (the loop: receive / drop copies in threads), "inline" (a console sync: all of them here), "none" (only
    the state: the page's remove)"""
    ctx = ctx or here()
    if not linked(ctx):
        return None
    try:
        with G.lock(ctx.home, wait=5, name="duty.lock"):
            from studio import teamsend as TS
            todo = []
            with G.lock(ctx.home):                             # ONE hold for the reads + decisions (its read cache: few git calls)
                ok, oc, why = sync_refs(ctx)
                secret = ctx.secret()
                keys = ctx.open_keys(secret)
                repo = G.Repo(ctx)
                repo.prefetch()
                rawn = {}
                nodes = _read_nodes(repo, keys, raw_out=rawn) if repo.ref_tip("main") else {}
                beats = _read_beats(ctx, keys)
                lease = _read_lease(ctx, keys)
                old = _jload(ctx.p("state.json"), {}) or {}
                have = bool(repo.ref_tip("main"))
                st = {"v": TEAM_V, "at": time.time(), "sync": {"ok": ok, "outcome": oc, "why": _scrub(ctx, why)[:200],
                                                               "at": time.time()},
                      "nodes": nodes if have else (old.get("nodes") or {}), "raw": rawn if have else (old.get("raw") or {}),
                      "beats": beats or old.get("beats") or {}, "lease": lease, "lic": _lic_or_none(ctx, secret)}
                _jsave(ctx.p("state.json"), st)
                if ok:
                    _flush_outbox(ctx)
                    TS.home_duties(ctx, nodes, beats)
                    todo = TS.worker_duties(ctx, nodes, beats)
                    try:
                        from studio import teamturn as TT
                        TT.turn_tick(ctx)                      # a kept YouTube turn whose grace ended goes, a dead "want" of mine too
                    except Exception as e:                     # noqa: BLE001
                        _log(ctx, f"turn tick: {type(e).__name__}: {e}")
            if ok:                                             # the network-heavy part without the lock (payloads, gh)
                _lic_rotate(ctx)
                _privacy(ctx)
                if copies != "none":
                    TS.worker_after(ctx, todo, copies=copies)
            push_beat(ctx, force=copies == "inline")
    except G.Busy:
        return state(ctx)                                       # another iteration runs right now (the studio's loop / a sync)
    except Exception as e:                                     # noqa: BLE001 - never crashes the studio
        _log(ctx, f"sync: {type(e).__name__}: {e}")
    return state(ctx)


# ------------------------------------------------------------------ the loop (a thread of the studio; `serve` in a console)
_LOOPS = {}


def _loop_lock(ctx):
    """take loop.lock {pid, beat} (one loop per install) -> True"""
    lp = ctx.p("loop.lock")
    info = _jload(lp)
    if isinstance(info, dict) and info.get("pid") != os.getpid() and G._pid_alive(info.get("pid", -1)) \
            and time.time() - float(info.get("beat") or 0) < 300:
        return False
    _jsave(lp, {"pid": os.getpid(), "beat": time.time()})
    return True


def loop_alive(ctx):
    info = _jload(ctx.p("loop.lock"))
    return isinstance(info, dict) and G._pid_alive(info.get("pid", -1)) and time.time() - float(info.get("beat") or 0) < 300


def start_loop(ctx=None, code=None):
    """the Team mode loop inside the studio (app/server.py starts it): nothing at all when this PC is not linked. (code: no
    longer used - the 2 PCs compare the code on disk, studio.team._code_here)"""
    ctx = ctx or here()
    if not linked(ctx):
        return False
    cur = _LOOPS.get(ctx.home)
    if cur and cur["t"].is_alive():
        return True
    if not _loop_lock(ctx):
        return False
    stop = threading.Event()
    t = threading.Thread(target=_loop, args=(ctx, stop), daemon=True, name="team-loop")
    _LOOPS[ctx.home] = {"t": t, "stop": stop}
    t.start()
    return True


def stop_loop(ctx=None):
    ctx = ctx or here()
    cur = _LOOPS.pop(ctx.home, None)
    if cur:
        cur["stop"].set()
    info = _jload(ctx.p("loop.lock"))
    if isinstance(info, dict) and info.get("pid") == os.getpid():
        _rm(ctx.p("loop.lock"))


def _loop(ctx, stop):
    try:
        from studio import teamsend as TS
        TS.leftovers(ctx)                                      # a receive / send the last stop cut off: its temp folders go
    except Exception as e:                                     # noqa: BLE001
        _log(ctx, f"leftovers: {e}")
    checked = time.monotonic()
    while not stop.is_set() and linked(ctx):
        if time.monotonic() - checked >= LICENCE_CHECK_S:      # a console `serve` runs for days: an ended / revoked licence stops it
            checked = time.monotonic()
            try:
                ctx.licence_now()
            except Exception as e:                             # noqa: BLE001 - LicenseError
                _log(ctx, f"the Team mode loop stopped: this PC's licence check failed ({_lic_why(e)})")
                break
        try:
            sync(ctx, copies="thread")
            if linked(ctx):
                _jsave(ctx.p("loop.lock"), {"pid": os.getpid(), "beat": time.time()})
        except Exception as e:                                 # noqa: BLE001
            _log(ctx, f"loop: {e}")
        stop.wait(LOOP_S + random.uniform(0, 10))
    info = _jload(ctx.p("loop.lock"))
    if isinstance(info, dict) and info.get("pid") == os.getpid():
        _rm(ctx.p("loop.lock"))


# ------------------------------------------------------------------ the state the page / CLI / app.status read (no network)
def _pc(ctx, node, d, beat, seen, sync_ok, me):
    mark = (seen.get("beats") or {}).get(node)
    ago = since(mark[1:]) if mark else None
    if node == me:
        online, status = True, "online"
    elif not sync_ok:
        online, status = None, "unknown"
    elif ago is not None and ago <= ONLINE_S and beat and not beat.get("bad"):
        online, status = True, "online"
    else:
        online, status = False, "offline"
    b = beat or {}
    return {"node": node, "label": d.get("label") or "PC", "me": node == me, "online": online, "status": status,
            "ago_s": None if ago is None else int(ago), "studio": bool(b.get("studio")), "gpu": b.get("gpu"),
            "free_gb": b.get("free_gb"), "now": b.get("now"), "jobs": b.get("jobs") or [], "login": b.get("login"),
            "proxies": b.get("proxies") or 0, "tv_ok": b.get("tv", TEAM_V) == TEAM_V if b else True, "os": d.get("os"),
            "code": b.get("code"), "lic_old": node != me and d.get("_k") not in (None, 0), "upd_stopped": b.get("upd") == "stopped",
            "gone": node != me and online is False and ago is not None and ago >= FORCE_BACK_S}


def state(ctx=None):
    """GET /api/team: {linked:false, beta:true} or every PC with what it does - read from the last sync's files, no network"""
    ctx = ctx or here()
    if not linked(ctx):
        return {"linked": False, "beta": True}
    meta, st, seen, loc = ctx.meta(), _jload(ctx.p("state.json"), {}) or {}, _jload(ctx.p("seen.json"), {}) or {}, _local(ctx)
    me = meta.get("node") or ""
    sy = st.get("sync") or {}
    sync_age = time.time() - float(sy.get("at") or 0) if sy.get("at") else None
    sync_ok = bool(sy.get("ok")) and sync_age is not None and sync_age < max(4 * LOOP_S, 600)
    nodes = {n: d for n, d in (st.get("nodes") or {}).items() if d.get("state") == "active"}
    if me and me not in nodes:
        nodes[me] = {"label": meta.get("label"), "state": "active"}
    beats = st.get("beats") or {}
    mine = beat_doc(ctx, 0)
    pcs = []
    for n, d in sorted(nodes.items(), key=lambda x: (x[0] != me, x[1].get("label") or "")):
        pcs.append(_pc(ctx, n, d, mine if n == me else beats.get(n), seen, sync_ok, me))
    lease = st.get("lease")
    yt = None
    if lease:
        hn = lease.get("node")
        yt = {"holder_label": label_of(ctx, hn, "a PC of your team"), "slug": lease.get("slug"), "title": lease.get("title"),
              "me": hn == me}
    sent, got = [], []
    for j in _team_jobs(ctx):
        b = j["team"]
        row = {"slug": j["slug"], "title": j.get("title") or j["slug"], "state": b.get("state"), "status": j.get("status")}
        if b.get("role") == "home" and j.get("status") == "sent":
            row.update(to_label=b.get("to_label"), line=b.get("line") or "", pct=b.get("pct"), video_there=b.get("video_there"),
                       drop_there=b.get("drop_there"), drop_error=b.get("drop_error"), why=b.get("why") or "")
            sent.append(row)
        elif b.get("role") == "worker" and j.get("status") != "returned":
            row.update(claimed=bool(b.get("claimed")), home_label=b.get("home_label"))
            got.append(row)
    # PCs of the team this PC cannot verify (hints for the card - never trusted): another licence file of the same member, a
    # PC on another licence, another version of Team mode
    hints = []
    my_lic = st.get("lic")
    for n, r in (st.get("raw") or {}).items():
        if n == me or r.get("state") == "left" or n in nodes:
            continue
        hints.append({"label": r.get("label") or "PC", "why": "version" if r.get("sealed") else
                      "licence_differs" if my_lic and r.get("lic") == my_lic else "other_licence"})
    for p in pcs:
        if p.get("lic_old"):
            hints.append({"label": p["label"], "why": "licence_old"})
        if not p["me"] and p.get("upd_stopped") and p.get("status") == "online":   # its last beat: stopped by the 48-hour rule
            hints.append({"label": p["label"], "why": "upd_stopped"})
    mine = (st.get("nodes") or {}).get(me) or {}
    drop = loc["drop"]
    return {"linked": True, "beta": True, "team": meta.get("team"), "me": me, "label": meta.get("label"),
            "repo": meta.get("repo"), "pcs": pcs, "yt": yt,
            "drop": {"path": drop, "ok": bool(drop) and os.path.isdir(drop)},
            "sync": {"ok": sync_ok, "ago_s": None if sync_age is None else int(sync_age), "why": sy.get("why") or "",
                     "outcome": sy.get("outcome")},
            "alone_until": loc["alone_until"] if loc["alone_until"] > time.time() else 0, "public": loc["public"],
            "sent": sent, "got": got, "got_waiting": len([x for x in got if x["status"] == "waiting" and not x["claimed"]]),
            "hints": hints, "removed": mine.get("state") == "left", "code_ok": True, "n_active": len(nodes)}


# ------------------------------------------------------------------ guards + the app.status hooks
def _home_words(b, label):
    st = b.get("state")
    return {"sending": "sending it now", "sent": f"waiting for {label} to pick it up", "got": f"on {label}, not started yet",
            "running": f"{label} is making it", "done_there": f"ready on {label}" + (f" ({b.get('video_there')})" if
                                                                                        b.get("video_there") else ""),
            "error": f"stopped on {label}: {b.get('why') or '?'}"}.get(st, st or "?")


def made_there(j):
    """a video the other PC made for this one, "done" here since this PC left the team (teamsend.clean_blocks): no file here"""
    b = j.get("team") if isinstance(j, dict) else None
    return isinstance(b, dict) and b.get("role") == "home" and j.get("status") == "done" and b.get("state") == "done_there"


def made_words(b, label):
    """where the video file of such a video is (the other PC's studio folder; the drop folder's copy when there is one)"""
    w = f"it is on {label}, in its studio folder: {b.get('video_there') or '?'}"
    if b.get("drop_path"):
        w += f" - and a copy is in your drop folder: {b['drop_path']}"
    elif b.get("drop_error"):
        w += f" ({label} could not copy it into your drop folder: {b['drop_error']})"
    return w


def sent_msg(slug, b, doing=""):
    label = b.get("to_label") or "your other PC"
    return (f"[team] {slug} was sent to {label} (Team mode BETA) - it is made there, never here"
            + (f" (refused: {doing})" if doing else "") + f". Its state: {_home_words(b, label)}. Take it back (only before "
            f"{label} starts it): python -m studio.team takeback {slug}")


def guard_job(slug, j, doing):
    b = j.get("team") if isinstance(j, dict) else None
    if not isinstance(b, dict):
        return
    if b.get("role") == "home" and j.get("status") == "sent":
        raise SystemExit(sent_msg(slug, b, doing))
    if b.get("role") == "worker":
        hl = b.get("home_label") or "your other PC"
        if j.get("status") == "returned":
            raise SystemExit(f"[team] {slug} is back on {hl} ({hl} took it back, or it was given back) - it is not made here")
        if not b.get("claimed"):
            raise SystemExit(f"[team] {slug} came from {hl} (Team mode): start it first - python -m app.status start {slug} "
                             "(the start claims it with the team)")


def guard(slug, doing, project_dir=None):
    ctx = here()
    if not linked(ctx):
        return
    pd = project_dir or os.path.join(ctx.proj, slug)
    j = _jload(os.path.join(pd, "job.json"))
    if isinstance(j, dict):
        guard_job(slug, j, doing)


def before_start(slug, root, j):
    """app.status start: a sent video refuses; a received one is claimed with the team (the first push wins) - no internet = no
    claim (an offline PC makes none)"""
    b = j.get("team")
    if not isinstance(b, dict):
        return
    if b.get("role") == "home":
        guard_job(slug, j, "start it")
        return
    if b.get("role") != "worker":
        return
    hl = b.get("home_label") or "your other PC"
    if j.get("status") == "returned":
        guard_job(slug, j, "start it")
    if b.get("claimed"):                                       # started before (a resume after a stop / an error): the home PC's
        ctx = here()                                           # card shows "making it" again, not "stopped"
        if linked(ctx):
            try:
                from studio import teamsend as TS
                TS.result_running(ctx, slug, j)
            except Exception as e:                             # noqa: BLE001 - never stops the start of a claimed video
                _log(ctx, f"start {slug}: its running state was not sent ({e})")
        return
    ctx = here()
    if not linked(ctx):
        raise SystemExit(f"[team] {slug} came from {hl}, but this PC is no longer linked to that team - join it again (HOME -> Team "
                         "mode -> Join a team) or give the video up on this PC")
    if update_stopped(ctx):                                    # (app.status start's own update check comes first: exit 5)
        raise SystemExit(f"[team] {slug} came from {hl}: this PC is stopped by the 48-hour update rule (it could not update) - "
                         f"nothing is claimed for your team until it updates. Update first (the pc-setup skill, \"Automatic "
                         f"updates\"), then start it again: python -m app.status start {slug} - or give it back to {hl}: on the "
                         f"page, its card's Give it back")
    from studio import teamsend as TS
    try:
        TS.claim_start(ctx, slug, j)
    except SystemExit:
        raise
    except Exception as e:                                     # noqa: BLE001 - never a start without its claim
        _log(ctx, f"start {slug}: {e}")
        raise SystemExit(f"[team] start needs a quick check with your team, and it failed ({type(e).__name__}) - connect to the "
                         f"internet and start again: python -m app.status start {slug}")


def after_done(slug, j, video):
    b = j.get("team")
    if not isinstance(b, dict) or b.get("role") != "worker":
        return
    ctx = here()
    if not linked(ctx):
        return
    from studio import teamsend as TS
    TS.result_done(ctx, slug, j, video)


def after_error(slug, j, msg):
    b = j.get("team")
    if not isinstance(b, dict) or b.get("role") != "worker":
        return
    ctx = here()
    if not linked(ctx):
        return
    from studio import teamsend as TS
    TS.result_error(ctx, slug, j, msg)


def local_wait(slug, ctx=None):
    """this PC's live wait for the team's YouTube turn for this video: {holder_label, since} or None"""
    ctx = ctx or here()
    w = _jload(ctx.p("waits", f"{slug}.json"))
    if isinstance(w, dict) and G._pid_alive(w.get("pid", -1)):
        return w
    return None


def __getattr__(name):                                         # the YouTube turn's API, from studio.teamturn (imported on use)
    if name in ("yt_turn", "yt_check", "yt_regain", "FenceLost"):
        from studio import teamturn as TT
        return getattr(TT, name)
    raise AttributeError(name)


# ------------------------------------------------------------------ the TEAM blocks of app.status list / show / check
def _sent_state_words(b, label):
    st = b.get("state")
    return {"sending": "sending it now", "sent": f"waiting for {label} to pick it up", "got": f"on {label}, not started",
            "running": f"making it", "done_there": f"ready on {label}", "error": f"stopped on {label}: {b.get('why') or '?'}"}.get(
        st, st or "?")


def list_lines(rows, ctx=None):
    """app.status list: the TEAM group (videos sent to the other PC) + the TEAM lines"""
    ctx = ctx or here()
    out = []
    if rows:
        out.append("TEAM MODE (BETA) - sent to your other PC: made there, never here (skip them):")
        for j in rows:
            b = j.get("team") or {}
            label = b.get("to_label") or "your other PC"
            ln = b.get("line") or ""
            out.append(f'{j["slug"]:40s} sent -> {label}: {_sent_state_words(b, label)}' + (f" {ln}" if ln else ""))
    if linked(ctx):
        st = _jload(ctx.p("state.json"), {}) or {}
        age = time.time() - float((st.get("sync") or {}).get("at") or st.get("at") or 0)
        if age > 600:
            out.append(f"TEAM: this PC's team view is {int(age // 60)} min old (its studio is not running) - python -m studio.team "
                       "sync brings the videos sent to it")
        s = state(ctx)
        for pc in s.get("pcs") or []:
            if not pc["me"] and pc["status"] == "online" and pc.get("upd_stopped"):
                out.append(f"TEAM: {pc['label']} is stopped by the 48-hour update rule (it could not update) - it takes in no videos "
                           "until it updates: on that PC, ask Claude to update it (the pc-setup skill, \"Automatic updates\")")
            elif not pc["me"] and pc["status"] == "online" and not pc.get("now") and not any(
                    x.get("state") in ("got", "running") for x in pc.get("jobs") or []):
                out.append(f"TEAM: {pc['label']} is online and free - offer once to send it a waiting video that has not started "
                           "(the batch-queue skill)")
    return out


def show_block(slug, j, ctx=None):
    """app.status show: the TEAM MODE block of a received video / the SENT TO block of a sent one ("" otherwise)"""
    b = j.get("team")
    if not isinstance(b, dict):
        return ""
    if b.get("role") == "home" and j.get("status") == "sent":
        label = b.get("to_label") or "your other PC"
        return (f"SENT TO {label.upper()} (Team mode BETA): this video is made on {label} - every step refuses here. State: "
                f"{_home_words(b, label)}" + (f" - {b['line']}" if b.get("line") else "")
                + (f". Take it back (only before {label} starts it): python -m studio.team takeback {slug}"
                   if b.get("state") in ("sending", "sent", "got") else ""))
    if made_there(j):                                           # (this PC left the team since: "done", its file is not here)
        label = b.get("to_label") or "your other PC"
        return (f"MADE ON {label.upper()} (Team mode BETA, before this PC left the team): this PC has no copy of its video file - "
                f"{made_words(b, label)}")
    if b.get("role") != "worker" or j.get("status") == "returned":
        return ""
    hl = b.get("home_label") or "your other PC"
    pd = os.path.join((ctx or here()).proj, slug)
    has_plan = os.path.isfile(os.path.join(pd, "plan.json"))
    gfx = b.get("graphics") or ("merged" if os.path.isfile(os.path.join(pd, "plan_parts", "gmerged.json")) else "none")
    lines = [f"TEAM MODE (BETA) - this video came from {hl} (the pc-setup skill, \"Team mode\"): make it here as usual; only this "
             "differs:"]
    if not b.get("claimed"):
        lines.append(f"  - start it first: python -m app.status start {slug} - the start claims it with your team ({hl} cannot take "
                     "it back after that; no internet = connect, then start again)")
    else:
        lines.append(f"  - started here (claimed: {hl} can no longer take it back)")
    if has_plan:
        lines.append("  - plan.json came with it: do NOT plan again - go on with the footage step (\"The process that works\" step "
                     "3); the graphics pass is " + ("merged" if gfx == "merged" else
                                                     f"NOT done (stopped on {hl}): run it during the fetch as usual"))
    else:
        lines.append("  - no plan came: plan it here as usual")
    lines.append(f"  - its footage downloads on THIS PC, with this PC's own YouTube login / proxies (none came from {hl}); your 2 "
                 "PCs take turns downloading footage by themselves")
    lines.append(f"  - done: python -m app.status done {slug} <video> as usual - {hl} sees it by itself (the video is copied into "
                 "the drop folder when one is set)")
    return "\n".join(lines)


def check_lines(slug, j, ctx=None):
    """app.status check: (lines, verdicts) for the TEAM part"""
    ctx = ctx or here()
    out, V = [], {}
    b = j.get("team") if isinstance(j, dict) else None
    if isinstance(b, dict) and b.get("role") == "home" and j.get("status") == "sent":
        label = b.get("to_label") or "your other PC"
        out.append(f"TEAM: sent to {label} (Team mode) - {_home_words(b, label)}" + (f" - {b['line']}" if b.get("line") else ""))
        V["team"] = (f"sent to {label} (Team mode) - it is made there, not here: {_home_words(b, label)}; on that PC: python -m "
                     f"app.status check {slug}")
    elif made_there(j):                                        # (unlinked since: "done" here, but its file is on the other PC)
        label = b.get("to_label") or "your other PC"
        out.append(f"TEAM: made on {label} (Team mode, before this PC left the team) - this PC has no copy of its video file: "
                   f"{made_words(b, label)}")
        V["team"] = f"done on {label} (Team mode) - its video file is not on this PC: {made_words(b, label)}"
    elif isinstance(b, dict) and b.get("role") == "worker":
        hl = b.get("home_label") or "your other PC"
        out.append(f"TEAM: this video came from {hl} (Team mode) - " + ("started here (claimed)" if b.get("claimed") else
                                                                      f"not started yet: python -m app.status start {slug}"))
    w = local_wait(slug, ctx) if linked(ctx) else None
    if w:
        who = w.get("holder") or "your other PC"
        if w.get("reason") in ("other", "own", "fair"):
            out.append(f"FOOTAGE: waits for the team's YouTube turn: {who} is downloading footage (your 2 PCs take turns)")
            V["team_turn"] = f"not stuck - waits for the team's YouTube turn ({who} is downloading footage); it goes on by itself"
        else:                                                  # it cannot reach the team: it never goes on by itself until fixed
            fix = {G.AUTH: "GitHub refuses this PC's login - ask Claude: connect me to GitHub",
                   G.GONE: "the team's GitHub repo is gone, or this PC lost its access to it - unlink this PC, or join the team "
                           "again with a code from the other PC",
                   "busy": "this PC cannot read its team files right now (python -m studio.team status; its team log says why)"}.get(
                w.get("oc"), "no contact with GitHub right now (no internet?) - it goes on by itself once this PC reaches GitHub")
            out.append(f"FOOTAGE: waits for the team's YouTube turn, but this PC cannot reach your team: {fix}")
            V["team_wait"] = (f"waiting for the team, not for footage - this PC cannot reach your team ({fix}); the footage step "
                              "waits until then. Only if the other PC is NOT downloading footage: the Team card's Run alone "
                              "(python -m studio.team alone, after the member's yes)")
    return out, V


# ------------------------------------------------------------------ the console
def _print_state(s):
    if not s.get("linked"):
        print("TEAM MODE: this PC is not linked (HOME -> Team mode (BETA) -> Link another PC / Join a team, on the page)")
        return
    sy = s.get("sync") or {}
    print(f"TEAM MODE (BETA): team {s.get('team')} - this PC is {s.get('label')}"
          + ("" if sy.get("ok") else f" - CANNOT REACH THE TEAM NOW ({sy.get('outcome') or '?'}: {sy.get('why') or ''})"))
    for pc in s.get("pcs") or []:
        st = ("this PC" if pc["me"] else pc["status"] + (f" (last sign of life {pc['ago_s'] // 60} min ago)" if pc["status"] ==
                                                         "offline" and pc.get("ago_s") is not None else ""))
        now = pc.get("now") or {}
        print(f"  {pc['label']}: {st}; NVIDIA GPU: {'yes' if pc.get('gpu') else 'no'}; free disk: {pc.get('free_gb')} GB; "
              + (f"now: {now.get('title')} {now.get('line') or ''}" if now else "nothing running"))
        for x in pc.get("jobs") or []:
            if not pc["me"]:
                print(f"     made for this PC: {x.get('slug')} ({x.get('state')}) {x.get('line') or ''}")
    yt = s.get("yt")
    print("  YouTube turn: " + (f"{yt['holder_label']} downloads footage now ({yt.get('title') or yt.get('slug') or ''})" if yt else
                                "free (your 2 PCs take turns downloading footage)"))
    if s.get("alone_until"):
        print(f"  RUNNING ALONE until {time.strftime('%Y-%m-%d %H:%M', time.localtime(s['alone_until']))} - footage does not wait "
              "for the other PC (python -m studio.team alone --off)")
    if s.get("public"):
        print("  THE TEAM REPO IS NOT PRIVATE ANY MORE - nothing is sent until it is private again (GitHub: the repo's Settings)")
    for h in s.get("hints") or []:
        print("  " + {"licence_differs": f"{h['label']}: another licence file of yours - install the SAME licence on both PCs "
                                         "(python yta_license.py check on each), then it shows here again",
                      "licence_old": f"{h['label']}: still on your older licence file - install your new licence there too "
                                     "(nothing is sent to it until then)",
                      "other_licence": f"{h['label']}: a PC on ANOTHER licence wrote into your team - ignored (Team mode links "
                                       "your own 2 PCs)",
                      "version": f"{h['label']}: another version of Team mode - update both PCs",
                      "upd_stopped": f"{h['label']}: stopped by the 48-hour update rule (it could not update) - nothing is sent "
                                     "to it until it updates (on that PC: ask Claude to update it)"}.get(h.get("why"), h.get("why")))
    if s.get("removed"):
        print("  THIS PC WAS REMOVED from the team on the other PC (it showed no sign of life for a day) - unlink it here "
              "(python -m studio.team unlink), then join again with a code from the other PC")
    d = s.get("drop") or {}
    print("  drop folder: " + (d.get("path") or "none (a finished video stays on the PC that made it)"))
    for x in s.get("sent") or []:
        where = (f" - on {x.get('to_label') or 'the other PC'}: {x['video_there']}" if x.get("video_there") else "") + (
            f", in the drop folder: {x['drop_there']}" if x.get("drop_there") else "") + (
            f" (its copy into the drop folder failed: {x['drop_error']})" if x.get("drop_error") else "")
        print(f"  sent: {x['slug']} ({x.get('state')}){where}")
    for x in s.get("got") or []:
        print(f"  received: {x['slug']} ({x.get('status')}, {x.get('state')})")


def main(argv):
    ctx = here()
    cmd = argv[0] if argv else "status"
    args = [a for a in argv[1:] if not a.startswith("--")]
    flags = {a for a in argv[1:] if a.startswith("--")}
    if cmd in ("link", "join", "code"):
        raise SystemExit("[team] linking and joining happen on the studio page only (HOME -> Team mode (BETA)): the join code goes "
                         "page to page - never ask for it, never type or print it")
    if not linked(ctx):
        raise SystemExit("[team] this PC is not linked to a team (HOME -> Team mode (BETA) -> Link another PC / Join a team)")
    if cmd == "status":
        _print_state(state(ctx) if loop_alive(ctx) else (sync(ctx, copies="inline") or state(ctx)))
        return
    if cmd == "sync":
        if loop_alive(ctx):
            print("[team] the studio's Team mode loop runs on this PC - it syncs every minute by itself")
            _print_state(state(ctx))
            return
        _print_state(sync(ctx, copies="inline") or state(ctx))
        return
    if cmd == "serve":
        if not start_loop(ctx):
            raise SystemExit("[team] the Team mode loop already runs on this PC (the studio page)")
        print("[team] Team mode loop running (Ctrl+C stops it)", flush=True)
        try:
            while linked(ctx):
                cur = _LOOPS.get(ctx.home)
                if not cur or not cur["t"].is_alive():
                    stop_loop(ctx)
                    raise SystemExit("[team] the Team mode loop stopped - its log says why (a licence that ended or was revoked "
                                     "stops it: python yta_license.py check)")
                time.sleep(5)
        except KeyboardInterrupt:
            pass
        stop_loop(ctx)
        return
    if cmd == "alone":
        if "--off" not in flags and "--yes" not in flags:
            print(f"[team] DRY RUN - nothing changed. Run alone would stop waiting for your other PC's YouTube turn for "
                  f"{ALONE_H} hours: footage downloads here go on even while your other PC downloads (YouTube then sees both). "
                  "Only when the member confirms the other PC is NOT downloading footage (GitHub down, the other PC off): ask "
                  "them, and only after their yes: python -m studio.team alone --yes (the Team card's Run alone does the same; "
                  "python -m studio.team alone --off ends it)")
            return
        r = alone(off="--off" in flags, ctx=ctx)
        print("[team] running alone is off" if "--off" in flags else
              f"[team] running alone until {time.strftime('%Y-%m-%d %H:%M', time.localtime(r['alone_until']))}: footage does not "
              "wait for the other PC (python -m studio.team alone --off ends it)")
        return
    if cmd == "remove":
        which = args[0] if args else ""
        nodes = active_nodes(ctx)
        hit = next(((n, d) for n, d in nodes.items() if n == which or str(d.get("label") or "").casefold() == which.casefold()),
                   (None, None))
        if not hit[0] or hit[0] == ctx.node():
            raise SystemExit("[team] usage: python -m studio.team remove <the label of the OTHER PC, e.g. \"PC 2\"> - "
                             + ", ".join(d.get("label") or "?" for n, d in nodes.items() if n != ctx.node()))
        if "--yes" not in flags:
            print(f"[team] DRY RUN - nothing changed. remove would mark {hit[1].get('label')} as gone for good (only a PC with no "
                  f"sign of life for {int(FORCE_BACK_S // 3600)} hours: a PC that was replaced or sold) - its place frees up for "
                  "the PC that replaced it. Only after the member's yes: python -m studio.team remove "
                  f"\"{hit[1].get('label')}\" --yes")
            return
        r = remove_node(hit[0], ctx=ctx)
        if r.get("ok"):
            print(f"[team] {r['label']} was removed from your team - a new PC can join (HOME -> Team mode -> Join a team)")
            return
        raise SystemExit("[team] not removed: " + {"alive": "it still shows signs of life (or this PC has not watched it long "
                                                            "enough) - only a PC gone for a day", "net": "no contact with your "
                                                   "team right now - try again"}.get(r.get("error"), r.get("error") or "?"))
    if cmd == "unlink":
        if "--yes" not in flags:
            busy = _unlink_busy(ctx)
            print(f"[team] unlink would: give back the received videos that were not started, mark this PC as left in the team "
                  f"repo (it stays in your GitHub account) and remove this PC's team files." + (
                      f" REFUSED now: this PC is busy for your team ({busy}) - finish it or take it back first." if busy else
                      " Only after the member's yes: python -m studio.team unlink --yes"))
            return
        r = unlink(ctx)
        if r.get("error") == "busy":
            raise SystemExit(f"[team] this PC is busy for your team ({r.get('title')}) - finish it or take it back first")
        print("[team] unlinked" + (" (the team repo could not be reached: only this PC's side was done)" if r.get("note") else ""))
        return
    from studio import teamsend as TS
    if cmd == "send" and args:
        TS.cli_send(ctx, args[0], yes="--yes" in flags)
        return
    if cmd == "takeback" and args:
        r = TS.takeback(ctx, args[0], force="--force" in flags)
        if r.get("ok"):
            print(f"[team] {args[0]} is back on this PC (waiting again)")
            return
        raise SystemExit(f"[team] not taken back: " + {"started": "the other PC started it a moment ago - it stays there",
                                                        "net": "no contact with your team right now - try again",
                                                        "not_sent": "it is not a video sent to the other PC",
                                                        "alive": "the other PC still shows signs of life (or has not left the team): "
                                                                 "--force only for a PC that is gone"}.get(r.get("error"),
                                                                                                         r.get("error") or "?"))
    if cmd == "giveback" and args:
        r = TS.giveback(ctx, args[0])
        if r.get("ok"):
            print(f"[team] {args[0]} goes back to the other PC")
            return
        raise SystemExit("[team] not given back: " + {"started": "it was started here - make it, or stop it and give it back "
                                                                 "when nothing runs", "net": "no contact with your team right now",
                                                      "not_got": "it is not a video this PC received"}.get(r.get("error"),
                                                                                                          r.get("error") or "?"))
    raise SystemExit(__doc__)


if __name__ == "__main__":
    from studio.progress import live_output
    live_output()                                    # 2026-11-16 (bug mwjt1kab): a title / name with an emoji prints as "?" on a cp1252 console, never a crash
    main(sys.argv[1:])
