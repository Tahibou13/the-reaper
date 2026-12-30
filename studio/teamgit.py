# The Reaper (Auto B-Roll Studio) - (c) 2026 Papa Tahibou TALL, Griovo. Proprietary software; see LICENSE.
"""Team mode (BETA): the team repo's git plumbing - a bare clone, compare-and-swap pushes, the secret gate, sealed JSON.

The team repo is a PRIVATE GitHub repo in the member's own account (yta-team-<8 hex>). This PC keeps a BARE clone in its team
folder (home()/repo.git, no working tree): every read is `git cat-file`, every write a temp index + commit-tree + push. The
repo's URL is given on every fetch / push (never saved as a remote): repo.git/config holds no login, no URL.

  main                 rare-change files, one writer per file (team.json, nodes/<node>.json, jobs/<home>/<job>.json,
                       results/<worker>/<home>-<job>.json): a write is re-applied on a newer tip and pushed again, never merged
  team-beat/<node>     beat.json, force-pushed by its single writer (studio/team.py's loop)
  team-claim/<...>     claim.json - CREATED only (the first push wins); give-back / take-back move it with a CAS commit
  team-yt/turn         lease.json - the team's ONE YouTube turn (studio/teamturn.py): create, fast-forward heartbeats, conditional
                       delete, a steal = a fast-forward commit on a dead tip
  team-send/<...>      an orphan commit holding a sent video's small files (studio/teamsend.py), deleted after the unpack

Every ref update is a compare-and-swap: `git push --porcelain --force-with-lease=<ref>:<expected sha>` (an empty expect = the ref
must not exist yet). The outcome of a push is one of OK, LOST (the server holds another value: rejected / stale info / fetch
first - the ONLY outcome that means "someone else has it"), AUTH (this PC's GitHub login is refused), GONE (the repo is gone or
this PC has no access) and NET (anything else: try again later). Fetches go to refs/remotes/origin/* with --prune (a released
lease disappears here too); state is read from there only.

The secret gate (gate()) runs before every push: no .env / cookies / proxy lanes / licence / device / voice file, nothing over
1 MB on main or 95 MB in a payload, and no text that holds a saved key (gemkeys / cloudkeys / netproxy scrub would change it), a
key-like string by the bug report's own rules (studio.bugreport _SECRET, the member's own .env values by value), the team secret,
a join code, a licence code, the member's email or a path of this PC - every payload file that reads as text (UTF-8) is scanned,
whatever its name. Commits carry no personal identity (yta-team <team@yta.invalid>). _git / _gh are module attributes so the
selftest wraps or fakes them.

Sealed JSON: every file but team.json is MAC'd with the team's sealing key = HMAC(team secret, the member's licence code) - only a
PC that has BOTH the join code and the member's own licence can write one (a code that reached someone else is not enough).
"""
import os as _yo, sys as _ys; _ys.path.insert(0, _yo.path.dirname(_yo.path.dirname(_yo.path.abspath(__file__))))  # licence: also when run by path
from yta_license import require as _yta_require; _yta_require()
import hashlib, hmac, json, os, re, shutil, subprocess, sys, threading, time, zlib
from contextlib import contextmanager

MAIN = "refs/remotes/origin/main"
OK, LOST, AUTH, GONE, NET = "ok", "lost", "auth", "gone", "net"
FILE_MAX_MAIN = 1 << 20                      # a file on main
FILE_MAX_SEND = 95 << 20                     # a payload file (GitHub refuses 100 MB)
IDENT = ["-c", "user.name=yta-team", "-c", "user.email=team@yta.invalid", "-c", "commit.gpgsign=false", "-c", "core.autocrlf=false",
         "-c", "core.quotepath=false", "-c", "gc.auto=0"]
NO_WINDOW = {"creationflags": 0x08000000} if os.name == "nt" else {}
FETCH_SPECS = ["+refs/heads/main:refs/remotes/origin/main", "+refs/heads/team-beat/*:refs/remotes/origin/team-beat/*",
               "+refs/heads/team-yt/*:refs/remotes/origin/team-yt/*", "+refs/heads/team-claim/*:refs/remotes/origin/team-claim/*"]
TOKEN_RE = re.compile(r"gh[opsu]_[A-Za-z0-9]{30,}|github_pat_\w{20,}|x-access-token[^\s@]*")
SECRET_PATH = re.compile(r"(^|/)\.env|cookies.*\.txt$|(^|/)\.lanes/|yta-license\.|\.yta-device|machine\.json|secret\.json|"
                         r"user_voices/|licenses/issued/", re.I)
TEXT_EXT = (".json", ".md", ".txt", ".py")
MEDIA_EXT = (".mp3", ".wav", ".m4a", ".flac", ".ogg", ".aac", ".opus", ".webm", ".mp4", ".mov", ".mkv", ".png", ".jpg", ".jpeg",
             ".webp", ".gif", ".ttf", ".otf", ".woff", ".woff2")      # a payload file of these may skip the content scan when big
_LOST_REMOTE = re.compile(r"already exists|incorrect old value|cannot lock ref|but expected|failed to update ref|stale info", re.I)
_AUTH = re.compile(r"authentication failed|could not read username|terminal prompts disabled|invalid username or password|"
                   r"permission to \S+ denied|http 401|returned error: 403|error: 403|\b403\b|access denied|bad credentials", re.I)
_GONE = re.compile(r"repository not found|does not appear to be a git repository|\b404\b|not found|couldn't find remote ref|"
                   r"no such file or directory", re.I)
_LOSTW = re.compile(r"stale info|fetch first|non-fast-forward|already exists|\[rejected\]", re.I)


class R:
    """a finished git / gh call: rc, out (bytes for git, str for gh), err (str, tokens hidden)"""
    __slots__ = ("rc", "out", "err")

    def __init__(self, rc, out, err):
        self.rc, self.out, self.err = rc, out, err

    def text(self):
        o = self.out
        return (o.decode("utf-8", "replace") if isinstance(o, bytes) else str(o or "")).strip()


class Busy(RuntimeError):
    """the team folder's git lock stayed held (another studio process works on the team repo right now)"""


class Refused(Exception):
    """the secret gate refused a file - its path only, never its content"""

    def __init__(self, path, why="it looks like a secret or a path of this PC"):
        super().__init__(f"[team] refused to send {path}: {why}")
        self.path, self.why = path, why


def rmtree(path):
    """shutil.rmtree that also removes git's read-only object files (Windows refuses them) - never raises"""
    import stat

    def again(fn, p, *_):
        try:
            os.chmod(p, stat.S_IWRITE | stat.S_IREAD)
            fn(p)
        except OSError:
            pass
    if not os.path.lexists(path):
        return
    try:
        if os.path.isdir(path) and not os.path.islink(path):
            shutil.rmtree(path, onerror=again)
        else:
            os.chmod(path, stat.S_IWRITE | stat.S_IREAD)
            os.remove(path)
    except OSError:
        pass


def hide(text, secrets=()):
    """text with GitHub tokens and the given secrets (the team secret, licence codes, ...) taken out"""
    t = TOKEN_RE.sub("[token hidden]", str(text or ""))
    for s in sorted({x for x in secrets if x and len(x) >= 6}, key=len, reverse=True):
        t = t.replace(s, "[hidden]")
    return t


def _env(extra=None):
    e = {k: v for k, v in os.environ.items()
         if not (k.startswith("GIT_TRACE") or k in ("GIT_CURL_VERBOSE", "GIT_DIR", "GIT_WORK_TREE", "GIT_INDEX_FILE",
                                                     "GIT_OBJECT_DIRECTORY", "GIT_ALTERNATE_OBJECT_DIRECTORIES", "GIT_ASKPASS",
                                                     "SSH_ASKPASS", "GIT_NAMESPACE", "GIT_CEILING_DIRECTORIES"))}
    e.update(GIT_TERMINAL_PROMPT="0", GCM_INTERACTIVE="never", GIT_ASKPASS="", LC_ALL="C", LANG="C", GIT_PAGER="cat")
    e.update(extra or {})
    return e


def _git(args, *, ctx=None, input=None, timeout=20, gitdir=None, cred=False, env=None):
    """one git command -> R (never raises). cred: a https://github.com remote - git uses the member's gh login for it (and no
    other credential helper); a local remote (the selftest's) gets none"""
    exe = shutil.which("git") or "git"
    pre = list(IDENT)
    if cred:
        pre += ["-c", "credential.helper="]
        gh = shutil.which("gh")
        if gh:
            pre += ["-c", "credential.helper=!'" + gh.replace("\\", "/") + "' auth git-credential"]
    if gitdir:
        pre.append("--git-dir=" + gitdir)
    try:
        p = subprocess.run([exe] + pre + list(args), input=input, capture_output=True, timeout=timeout, env=_env(env), **NO_WINDOW)
        return R(p.returncode, p.stdout, hide(p.stderr.decode("utf-8", "replace"), _ctx_secrets(ctx)))
    except subprocess.TimeoutExpired:
        return R(124, b"", f"git {args[0] if args else ''} timed out after {timeout} s")
    except OSError as e:
        return R(127, b"", f"git did not start ({e})")


def _gh(args, timeout=30):
    """one GitHub CLI call -> R with out as text (never raises; no prompt, no update notice)"""
    exe = shutil.which("gh")
    if not exe:
        return R(127, "", "the GitHub CLI (gh) is not installed")
    e = dict(os.environ, GH_PROMPT_DISABLED="1", GH_NO_UPDATE_NOTIFIER="1", NO_COLOR="1", GH_SPINNER_DISABLED="1")
    try:
        p = subprocess.run([exe] + list(args), capture_output=True, timeout=timeout, env=e, **NO_WINDOW)
        return R(p.returncode, p.stdout.decode("utf-8", "replace"), hide(p.stderr.decode("utf-8", "replace")))
    except subprocess.TimeoutExpired:
        return R(124, "", f"gh timed out after {timeout} s")
    except OSError as x:
        return R(127, "", f"gh did not start ({x})")


def _ctx_secrets(ctx):
    try:
        return ctx.secrets() if ctx is not None else ()
    except Exception:                                    # noqa: BLE001
        return ()


def classify(r):
    """a fetch / ls-remote -> (outcome, why)"""
    if r.rc == 0:
        return OK, ""
    err = (r.err or "").strip()
    why = err.splitlines()[-1][:200] if err else f"git exit {r.rc}"
    if _AUTH.search(err):
        return AUTH, why
    if _GONE.search(err):
        return GONE, why
    return NET, why


def classify_push(r):
    """a push --porcelain -> (outcome, why): LOST only when the server holds another value (the compare-and-swap lost)"""
    if r.rc == 0:
        return OK, ""
    out = r.out.decode("utf-8", "replace") if isinstance(r.out, bytes) else str(r.out or "")
    bad = [ln for ln in out.splitlines() if ln.startswith("!")]
    rr = [ln for ln in bad if "[remote rejected]" in ln]
    if rr:                                  # the server refused the ref update: a compare-and-swap another push won on the server
        if any(_LOST_REMOTE.search(ln) for ln in rr):    # (both saw the old value) is LOST; a hook / server error stays NET
            return LOST, "the team repo holds a newer value"
        return NET, rr[0].split("\t")[-1][:200]
    if any(_LOSTW.search(ln) for ln in bad):
        return LOST, "the team repo holds a newer value"
    return classify(r)


# ------------------------------------------------------------------ sealed JSON (MAC'd with the team secret)
def canon(obj):
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")


def mac_of(secret, kind, obj):
    body = {k: v for k, v in obj.items() if k != "mac"}
    return hmac.new(secret, b"yta-team|" + kind.encode() + b"|" + canon(body), hashlib.sha256).hexdigest()[:32]


def seal(secret, kind, obj):
    o = {k: v for k, v in obj.items() if k != "mac"}
    o["mac"] = mac_of(secret, kind, o)
    return o


def unseal(secret, kind, raw):
    """bytes / str / dict -> the object when its MAC is the team's (else None). secret: one key or a list of keys (the sealing
    key and the ones before a licence renewal: studio.team Ctx.open_keys)"""
    return unseal_k(secret, kind, raw)[0]


def unseal_k(keys, kind, raw):
    """-> (the object, the index of the key that opened it) or (None, None)"""
    try:
        o = raw if isinstance(raw, dict) else json.loads(raw.decode("utf-8") if isinstance(raw, bytes) else raw)
    except (ValueError, UnicodeDecodeError, AttributeError, TypeError):
        return None, None
    if not isinstance(o, dict) or not isinstance(o.get("mac"), str):
        return None, None
    for i, k in enumerate(keys if isinstance(keys, (list, tuple)) else [keys]):
        if k and hmac.compare_digest(mac_of(k, kind, o), o["mac"]):
            return o, i
    return None, None


def loads(raw):
    try:
        o = json.loads(raw.decode("utf-8") if isinstance(raw, bytes) else raw)
        return o if isinstance(o, dict) else None
    except (ValueError, UnicodeDecodeError, AttributeError):
        return None


def dumps(obj):
    return (json.dumps(obj, sort_keys=True, indent=1, ensure_ascii=False) + "\n").encode("utf-8")


def hid(secret, tag, value, n):
    return hmac.new(secret, (tag + "|" + str(value)).encode("utf-8"), hashlib.sha256).hexdigest()[:n]


# ------------------------------------------------------------------ the secret gate
def _norm_path_text(s):
    """a text the way a path in it is compared: JSON's \\\\ unescaped, / mapped to \\, case folded"""
    return str(s).replace("\\\\", "\\").replace("/", "\\").casefold()


def _private_needles(ctx):
    """[(needle, how)]: what no team file may hold - how "raw" (exact) or "path" (normalized)"""
    out = []
    for s in ctx.secrets():
        out.append((s, "raw"))
    for p in {ctx.root, os.path.expanduser("~")}:
        if p and len(p) > 3:
            out.append((_norm_path_text(os.path.abspath(p)).rstrip("\\"), "path"))
    user = os.path.basename(os.path.expanduser("~").rstrip("\\/"))
    if user:
        for pre in ("\\users\\", "\\home\\"):
            out.append((_norm_path_text(pre + user + "\\"), "path"))
    em = ctx.email()
    if em:
        out.append((em.casefold(), "fold"))
    return out


def _scrubbed(text):
    """True when a key scrubber would change this text (it holds a saved Gemini / cloud key or a proxy password)"""
    for mod in ("gemkeys", "cloudkeys", "netproxy"):
        try:
            m = __import__("studio." + mod, fromlist=["scrub"])
            if m.scrub(text) != text:
                return True
        except Exception:                                # noqa: BLE001 - a scrubber that cannot load hides nothing
            continue
    return False


_SKIP_KINDS = ("an email address", "a path with a user name")   # (the gate's own needles: the member's email, this PC's paths)


def _key_like(text):
    """True when the text holds something key-like by the bug report's own rules (studio.bugreport: _SECRET - Pexels / Fish /
    Serper / AdsPower keys written into a style, sk- / hf_ / AQ. keys, cookie lines, a proxy login ... - and this PC's own saved
    .env values by value). An email or a user's folder is the needles' job (an email in a video's description is no secret)."""
    try:
        from studio import bugreport as BR
    except Exception:                                    # noqa: BLE001 - no rules to apply (the other checks still run)
        return False
    try:
        if any(v and v in text for v in {v for _, v in BR._env_secrets()}):
            return True
    except Exception:                                    # noqa: BLE001
        pass
    for kind, rx, mode in BR._SECRET:
        if kind in _SKIP_KINDS:
            continue
        for m in rx.finditer(text):
            try:
                val = BR._value(mode, text, m)
            except Exception:                            # noqa: BLE001
                val = m.group(0)
            if not BR.PLACEHOLDER.search(str(val or "")):
                return True
    return False


def gate(files, kind, ctx):
    """files {path: bytes}, kind "main" | "ref" | "payload": raises Refused(path) - the content is never logged. A payload file
    that is no text (it does not read as UTF-8: a voice-over, a picture) is checked by its name and size only."""
    needles = None
    for path, data in files.items():
        if data is None:
            continue
        p = str(path).replace("\\", "/")
        if SECRET_PATH.search(p):
            raise Refused(p)
        cap = FILE_MAX_SEND if kind == "payload" else FILE_MAX_MAIN
        if len(data) > cap:
            raise Refused(p, f"it is bigger than {cap >> 20} MB")
        if kind == "payload":
            try:
                text = bytes(data).decode("utf-8")
            except UnicodeDecodeError:
                continue
        else:
            text = bytes(data).decode("utf-8", "replace")
        if "YTA-TEAM-" in text or TOKEN_RE.search(text) or _scrubbed(text) or (kind == "payload" and _key_like(text)):
            raise Refused(p)                             # (the key rules on the member's files: the team's own sealed docs hold
            #                                              fields such as a lease "token" those rules would read as a key)
        if needles is None:
            needles = _private_needles(ctx)
        norm, fold = _norm_path_text(text), text.casefold()
        for n, how in needles:
            if (how == "raw" and n in text) or (how == "path" and n in norm) or (how == "fold" and n in fold):
                raise Refused(p)


# ------------------------------------------------------------------ the team folder's git lock (one git sequence at a time)
_PL = threading.Lock()
_PLOCKS = {}                                   # (team folder, lock name) -> [RLock, depth]: threads of one process share the file lock
_MINE = threading.local()                      # the team folders whose git.lock THIS thread holds (the read cache is valid then)
_CACHE = {}                                    # repo dir -> {"refs": {...}, "tree": [...]}: what one lock hold has read already
STALE_LOCK_S = 30 * 60                         # a lock file older than this (or whose pid is gone) is a dead holder's - a live holder
FRESH_EVERY_S = 60                             # touches its file this often (a long inline drop copy keeps its duty.lock)
YOUNG_LOCK_S = 10                              # an empty / half-written lock file younger than this is held (its pid is being written)
_FRESH = set()                                 # the lock files this process holds now (the refresher touches them)
_FRESH_L = threading.Lock()
_FRESH_T = [None]


def _keep_fresh(lp, on):
    with _FRESH_L:
        if on:
            _FRESH.add(lp)
            if _FRESH_T[0] is None or not _FRESH_T[0].is_alive():
                _FRESH_T[0] = threading.Thread(target=_freshen, daemon=True, name="team-lock-fresh")
                _FRESH_T[0].start()
        else:
            _FRESH.discard(lp)


def _freshen():
    while True:
        time.sleep(FRESH_EVERY_S)
        with _FRESH_L:
            held = list(_FRESH)
        for f in held:
            try:
                os.utime(f)
            except OSError:
                pass


def _pid_alive(pid):
    try:
        from studio.joblock import _alive
        return bool(_alive(int(pid)))
    except Exception:                                    # noqa: BLE001
        return False


@contextmanager
def lock(home, wait=120.0, name="git.lock"):
    """with lock(team_folder): one git sequence on repo.git at a time - across processes (git.lock, O_EXCL) and threads.
    name: another lock of the team folder with the same rules (duty.lock: one loop iteration's duties at a time)"""
    with _PL:
        ent = _PLOCKS.setdefault((os.path.abspath(home), name), [threading.RLock(), 0])
    if not ent[0].acquire(timeout=max(0.1, wait)):
        raise Busy("another part of the studio is using the team repo")
    try:
        ent[1] += 1
        if ent[1] == 1:
            try:
                _flock(home, wait, name)
            except BaseException:
                ent[1] -= 1
                raise
            if name == "git.lock":
                _drop_cache(home)
                held = getattr(_MINE, "homes", None)
                if held is None:
                    held = _MINE.homes = set()
                held.add(os.path.abspath(home))
        try:
            yield
        finally:
            ent[1] -= 1
            if ent[1] == 0:
                if name == "git.lock":
                    (getattr(_MINE, "homes", None) or set()).discard(os.path.abspath(home))
                    _drop_cache(home)
                _funlock(home, name)
    finally:
        ent[0].release()


def _drop_cache(home):
    h = os.path.abspath(home)
    for k in [k for k in _CACHE if k.startswith(h)]:
        _CACHE.pop(k, None)


def _holding(gitdir):
    """this thread holds the git.lock of the team folder this repo dir is in (no other process can change it meanwhile)"""
    homes = getattr(_MINE, "homes", None) or ()
    g = os.path.abspath(gitdir)
    return any(g.startswith(h + os.sep) for h in homes)


def _flock(home, wait, name="git.lock"):
    from studio.fslock import excl_open, drop_stale
    os.makedirs(home, exist_ok=True)
    lp, t0 = os.path.join(home, name), time.time()
    while True:
        try:
            fd = excl_open(lp)
            os.write(fd, json.dumps({"pid": os.getpid(), "at": time.time()}).encode())
            os.close(fd)
            _keep_fresh(lp, True)
            return
        except FileExistsError:
            try:
                with open(lp, encoding="utf-8") as fh:
                    raw = fh.read()
                age = time.time() - os.path.getmtime(lp)
                try:
                    info = json.loads(raw) if raw.strip() else None
                except ValueError:
                    info = None
                if not isinstance(info, dict):           # created a moment ago, its pid not written yet: held (a file that
                    stale = age > YOUNG_LOCK_S           # stays empty is a holder killed between the create and the write)
                else:
                    stale = age > STALE_LOCK_S or not _pid_alive(info.get("pid", -1))
            except OSError:
                stale = False
            if stale and drop_stale(lp):
                continue
            if time.time() - t0 > wait:
                raise Busy("another part of the studio is using the team repo")
            time.sleep(0.05)


def _funlock(home, name="git.lock"):
    lp = os.path.join(home, name)
    _keep_fresh(lp, False)
    for _ in range(40):
        try:
            os.remove(lp)
            return
        except PermissionError:
            time.sleep(0.025)
        except OSError:
            return


# ------------------------------------------------------------------ the bare clone
class Repo:
    """the team repo as this PC sees it: a bare clone (home()/repo.git or a throwaway one) + the repo's URL"""

    def __init__(self, ctx, gitdir=None, url=None):
        self.ctx = ctx
        self.dir = gitdir or os.path.join(ctx.home, "repo.git")
        self._url = url

    def _c(self):
        """this lock hold's read cache ({} when the thread does not hold the lock: nothing cached then)"""
        return _CACHE.setdefault(os.path.abspath(self.dir), {}) if _holding(self.dir) else {}

    def _forget(self):
        _CACHE.pop(os.path.abspath(self.dir), None)

    def _sha1(self):
        """the repo uses SHA-1 object names (the default): its small objects are written here, without a git process"""
        try:
            with open(os.path.join(self.dir, "config"), encoding="utf-8", errors="replace") as fh:
                return "objectformat" not in fh.read().lower()
        except OSError:
            return False

    def _obj(self, kind, body):
        """one loose object (zlib, objects/xx/...) -> its sha; written through a tmp name, kept when it exists already"""
        data = f"{kind} {len(body)}".encode() + b"\0" + body
        sha = hashlib.sha1(data).hexdigest()
        d = os.path.join(self.dir, "objects", sha[:2])
        f = os.path.join(d, sha[2:])
        if not os.path.exists(f):
            os.makedirs(d, exist_ok=True)
            tmp = f"{f}.tmp{os.getpid()}-{threading.get_ident()}"
            with open(tmp, "wb") as fh:
                fh.write(zlib.compress(data))
            try:
                os.replace(tmp, f)
            except OSError:
                if not os.path.exists(f):
                    raise
                try:
                    os.remove(tmp)
                except OSError:
                    pass
        return sha

    def _flat_commit(self, files, parent, msg):
        """files {name: bytes} as blobs + a flat tree + a commit (Python, SHA-1 repos) or through git -> the commit's sha"""
        if not self._sha1():
            return self.commit(self.flat_tree({k: self.blob(v) for k, v in files.items()}), parent, msg)
        ents = sorted(((n.encode("utf-8"), self._obj("blob", v)) for n, v in files.items()), key=lambda x: x[0])
        tree = self._obj("tree", b"".join(b"100644 " + n + b"\0" + bytes.fromhex(h) for n, h in ents))
        ts = int(time.time())
        who = f"yta-team <team@yta.invalid> {ts} +0000"
        body = f"tree {tree}\n" + (f"parent {parent}\n" if parent else "") + f"author {who}\ncommitter {who}\n\n{msg}\n"
        return self._obj("commit", body.encode("utf-8"))

    @property
    def url(self):
        return self._url or self.ctx.url()

    @property
    def cred(self):
        return self.url.startswith("https://github.com")

    def git(self, args, **kw):
        return _git(args, ctx=self.ctx, gitdir=self.dir, **kw)

    def exists(self):
        return os.path.isdir(self.dir)

    def init(self):
        """a fresh bare repo at self.dir (made under a temp name, then renamed in)"""
        tmp = self.dir + ".tmp"
        rmtree(tmp)
        os.makedirs(os.path.dirname(self.dir), exist_ok=True)
        r = _git(["init", "--bare", "-q", tmp], ctx=self.ctx)
        if r.rc != 0:
            raise RuntimeError(f"git init failed: {r.err[:200]}")
        _git(["symbolic-ref", "HEAD", "refs/heads/main"], ctx=self.ctx, gitdir=tmp)
        rmtree(self.dir)
        for i in range(10):
            try:
                os.replace(tmp, self.dir)
                return
            except PermissionError:
                time.sleep(0.1 * (i + 1))
        os.replace(tmp, self.dir)

    # -------------------------------------------------- reads (local: what the last fetch brought)
    def fetch(self, specs=None, timeout=30):
        r = self.git(["fetch", "--prune", "--no-tags", "--quiet", "--no-write-fetch-head", self.url] + list(specs or FETCH_SPECS),
                     timeout=timeout, cred=self.cred)
        self._forget()
        return classify(r)

    def read(self, path, ref=MAIN):
        return self.read_many([(ref, path)]).get((ref, path))

    def prefetch(self):
        """every JSON file of main and of the fetched team refs in ONE cat-file --batch (the lock hold's cache answers the rest)"""
        specs = [(MAIN, x) for x in self.ls("") if x.endswith(".json")]
        for n in self._all_refs():
            f = {"team-beat/": "beat.json", "team-yt/": "lease.json", "team-claim/": "claim.json"}.get(n.split("/", 1)[0] + "/")
            if f:
                specs.append((f"refs/remotes/origin/{n}", f))
        self.read_many(specs)

    def read_many(self, specs):
        """[(ref, path)] -> {(ref, path): bytes | None} through one cat-file --batch (cached while this thread holds the lock)"""
        specs = list(dict.fromkeys(specs))
        if not specs:
            return {}
        c = self._c()
        blobs = c.setdefault("blobs", {}) if _holding(self.dir) else {}
        out = {k: blobs[k] for k in specs if k in blobs}
        want = [k for k in specs if k not in out]
        if not want:
            return out
        r = self.git(["cat-file", "--batch"], input="".join(f"{a}:{b}\n" for a, b in want).encode("utf-8"), timeout=60)
        buf, i = r.out or b"", 0
        for key in want:
            nl = buf.find(b"\n", i)
            if nl < 0:
                out[key] = None
                continue
            head = buf[i:nl].decode("utf-8", "replace").split()
            i = nl + 1
            if len(head) == 3 and head[2].isdigit():
                n = int(head[2])
                out[key] = buf[i:i + n] if head[1] == "blob" else None
                i += n + 1
            else:
                out[key] = None
            if r.rc == 0:
                blobs[key] = out[key]
        return out

    def ls(self, prefix, ref=MAIN):
        c = self._c()
        if ref == MAIN and "tree" in c:
            names = c["tree"]
        else:
            r = self.git(["ls-tree", "-r", "--name-only", ref])
            names = [x for x in r.text().splitlines() if x] if r.rc == 0 else []
            if ref == MAIN and _holding(self.dir):
                c["tree"] = names
        return [x for x in names if x.startswith(prefix)]

    def _all_refs(self):
        c = self._c()
        if "refs" in c:
            return c["refs"]
        r = self.git(["for-each-ref", "--format=%(objectname) %(refname)", "refs/remotes/origin/"])
        out = {}
        for ln in r.text().splitlines():
            sha, _, ref = ln.partition(" ")
            if ref.startswith("refs/remotes/origin/"):
                out[ref[len("refs/remotes/origin/"):]] = sha
        if _holding(self.dir):
            c["refs"] = out
        return out

    def ref_tip(self, name):
        return self._all_refs().get(name)

    def refs(self, prefix):
        """{name (without refs/remotes/origin/): sha} of the fetched refs under prefix"""
        return {k: v for k, v in self._all_refs().items() if k.startswith(prefix)}

    def ref_read(self, name, file):
        return self.read(file, ref=f"refs/remotes/origin/{name}")

    def ls_remote(self, pattern, timeout=20):
        """{name (refs/heads/ stripped): sha} on the server -> (outcome, why, refs)"""
        r = self.git(["ls-remote", "--heads", self.url, f"refs/heads/{pattern}"], timeout=timeout, cred=self.cred)
        oc, why = classify(r)
        refs = {}
        for ln in r.text().splitlines():
            sha, _, ref = ln.partition("\t")
            if ref.startswith("refs/heads/"):
                refs[ref[len("refs/heads/"):]] = sha.strip()
        return oc, why, refs

    # -------------------------------------------------- objects
    def blob(self, data):
        r = self.git(["hash-object", "-w", "--stdin"], input=data, timeout=120)
        sha = r.text()
        if r.rc != 0 or not sha:
            raise RuntimeError(f"git hash-object failed: {r.err[:200]}")
        return sha

    def flat_tree(self, entries):
        """{name: blob sha} -> a tree sha (no folders)"""
        lines = "".join(f"100644 blob {sha}\t{name}\n" for name, sha in sorted(entries.items()))
        r = self.git(["mktree"], input=lines.encode("utf-8"))
        if r.rc != 0:
            raise RuntimeError(f"git mktree failed: {r.err[:200]}")
        return r.text()

    def tree_with(self, files, base=None):
        """base commit's tree + files {path: bytes | None (removed)} -> a tree sha (a temp index of this thread)"""
        idx = os.path.join(self.dir, f"yta-idx-{os.getpid()}-{threading.get_ident()}")
        env = {"GIT_INDEX_FILE": idx}
        try:
            r = self.git(["read-tree", base] if base else ["read-tree", "--empty"], env=env)
            if r.rc != 0:
                raise RuntimeError(f"git read-tree failed: {r.err[:200]}")
            info = []
            for path, data in files.items():
                if data is None:
                    info.append(f"0 {'0' * 40}\t{path}\n")
                else:
                    info.append(f"100644 {self.blob(data)}\t{path}\n")
            if info:
                r = self.git(["update-index", "--index-info"], input="".join(info).encode("utf-8"), env=env)
                if r.rc != 0:
                    raise RuntimeError(f"git update-index failed: {r.err[:200]}")
            r = self.git(["write-tree"], env=env)
            if r.rc != 0:
                raise RuntimeError(f"git write-tree failed: {r.err[:200]}")
            return r.text()
        finally:
            try:
                os.remove(idx)
            except OSError:
                pass

    def tree_of(self, commit):
        r = self.git(["rev-parse", f"{commit}^{{tree}}"])
        return r.text() if r.rc == 0 else None

    def commit(self, tree, parent=None, msg="team"):
        r = self.git(["commit-tree", tree] + (["-p", parent] if parent else []) + ["-m", msg])
        sha = r.text()
        if r.rc != 0 or not sha:
            raise RuntimeError(f"git commit-tree failed: {r.err[:200]}")
        return sha

    def push(self, refspecs, leases=(), timeout=30, force=False, atomic=False):
        """-> (outcome, why); leases [(ref, expected sha or "" = must not exist)]"""
        args = ["push", "--porcelain", "--no-verify"] + (["--force"] if force else []) + (["--atomic"] if atomic else [])
        args += [f"--force-with-lease={ref}:{exp or ''}" for ref, exp in leases]
        r = self.git(args + [self.url] + list(refspecs), timeout=timeout, cred=self.cred)
        return classify_push(r)

    def _track(self, name, sha):
        """this PC's copy of a ref it just pushed (a loose ref file: it wins over packed-refs; a delete through git)"""
        self._forget()
        if sha:
            try:
                f = os.path.join(self.dir, "refs", "remotes", "origin", *name.split("/"))
                os.makedirs(os.path.dirname(f), exist_ok=True)
                tmp = f"{f}.{os.getpid()}-{threading.get_ident()}.tmp"
                with open(tmp, "w", encoding="ascii") as fh:
                    fh.write(sha + "\n")
                os.replace(tmp, f)
                return
            except OSError:
                pass
            self.git(["update-ref", f"refs/remotes/origin/{name}", sha])
        else:
            self.git(["update-ref", "-d", f"refs/remotes/origin/{name}"])

    # -------------------------------------------------- writes (each one compare-and-swap)
    def write_main(self, files, msg, tries=6, timeout=30):
        """files {path: bytes | None} on main, re-applied on a newer tip until the push lands -> (outcome, why)"""
        gate(files, "main", self.ctx)
        oc, why = OK, ""
        for i in range(tries):
            if i:
                oc, why = self.fetch(specs=[FETCH_SPECS[0]], timeout=timeout)
                if oc != OK:
                    return oc, why
            parent = self.ref_tip("main")
            tree = self.tree_with(files, base=parent)
            if parent and tree == self.tree_of(parent):
                return OK, ""                               # nothing to change
            c = self.commit(tree, parent, msg)
            oc, why = self.push([f"{c}:refs/heads/main"], [("refs/heads/main", parent or "")], timeout=timeout)
            self._forget()
            if oc == OK:
                self._track("main", c)
                return OK, ""
            if oc != LOST:
                return oc, why
        return oc, why

    def ref_create(self, name, files, msg="team", timeout=30, gated=False):
        """a new ref holding files {name: bytes} (a root commit) - only when it does not exist yet -> (outcome, why, sha).
        gated: the caller ran gate() on the files' real paths already (a payload: its blobs are named f000, f001 ...)"""
        if not gated:
            gate(files, "ref", self.ctx)
        c = self._flat_commit(files, None, msg)
        oc, why = self.push([f"{c}:refs/heads/{name}"], [(f"refs/heads/{name}", "")], timeout=timeout)
        if oc == OK:
            self._track(name, c)
        return oc, why, c

    def ref_ff(self, name, parent, files, msg="team", timeout=30):
        """the ref moved from parent (expected) to a new commit holding files -> (outcome, why, sha)"""
        gate(files, "ref", self.ctx)
        c = self._flat_commit(files, parent, msg)
        oc, why = self.push([f"{c}:refs/heads/{name}"], [(f"refs/heads/{name}", parent)], timeout=timeout)
        if oc == OK:
            self._track(name, c)
        return oc, why, c

    def ref_force(self, name, files, msg="team", timeout=30):
        """a ref with ONE writer (a node's beat): force-pushed, a root commit each time -> (outcome, why, sha)"""
        gate(files, "ref", self.ctx)
        c = self._flat_commit(files, None, msg)
        oc, why = self.push([f"+{c}:refs/heads/{name}"], timeout=timeout)
        if oc == OK:
            self._track(name, c)
        return oc, why, c

    def ref_delete(self, name, expect, timeout=30):
        """the ref removed only while it still holds expect -> (outcome, why)"""
        oc, why = self.push([f":refs/heads/{name}"], [(f"refs/heads/{name}", expect)], timeout=timeout)
        if oc == OK:
            self._track(name, None)
        return oc, why
