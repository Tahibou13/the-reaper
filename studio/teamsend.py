# The Reaper (Auto B-Roll Studio) - (c) 2026 Papa Tahibou TALL, Griovo. Proprietary software; see LICENSE.
"""Team mode (BETA): "Send to my other PC" - a whole waiting video moves to the other PC BEFORE its footage step - and the results back.

What goes (an ALLOWLIST, studio/team.py's ticket names every file with its size + sha256):
  job.json (rebuilt: id, slug, title, created, audio, audio_seconds and the request's own options - runner "claude", nothing of
  Autopilot / other desks), the voice-over (voice.<ext>), words.json (its "audio" emptied: the receiver writes its own path),
  script.txt / script.md / DESCRIPTION.txt (each only when the secret gate lets it through - else it stays here and the ask box
  says so), plan.json, a MERGED graphics pass (plan_parts/gmeta + gmerged + g<k> parts - a graphics pass that is not merged goes
  as "dropped": the other PC runs it), and the member's own style (user_styles/<id>) when the other PC does not have it.
What never goes: .env, cookies, proxy lanes, voices, licence / device files, logs, locks, progress, footage (teamgit.gate refuses
them on its own, before any push; every file that reads as text is scanned for keys and this PC's paths). A style's theme.py is
Python the other PC runs: acceptable only because every ticket is sealed with the team's sealing key = the team secret AND the
member's own licence code (team.join refuses a PC that cannot prove it) - a join code that reached someone else seals nothing.

Refs: the payload is an orphan commit on team-send/<home>-<job>-e<epoch> (pushed from a throwaway bare repo - the team folder's
git lock is never held across a big push); the ticket is jobs/<home>/<job>.json on main; the claim team-claim/<home>-<job>-e<epoch>
is CREATED by the first of: the worker's start (role worker), the home's take-back (role home), the worker's give-back (role
giveback) - a later move is a CAS commit (a stalled job given back, a take-back of a PC that is gone, a started copy deleted on
the worker). A new send = a NEW epoch: above everything on the server AND above every epoch this PC used for the video before
(job.json's team "floor" - a re-send after a week's cleanup never reuses one). One send of a video at a time (a lock file per
video): two tabs, or the page and the console, never send it twice; a send whose video changed meanwhile undoes itself.
Results: results/<worker>/<home>-<job>.json (got / running / done / error / given_back / refused) - home reads only the ticket's
own worker and epoch, and its card only moves forward (a late "got" never turns "making it" back).
"""
import os as _yo, sys as _ys; _ys.path.insert(0, _yo.path.dirname(_yo.path.dirname(_yo.path.abspath(__file__))))  # licence: also when run by path
from yta_license import require as _yta_require; _yta_require()
import errno, glob, hashlib, json, os, re, secrets, shutil, threading, time
from contextlib import contextmanager

from studio import team as T
from studio import teamgit as G

AUDIO_RE = re.compile(r"^voice\.[a-z0-9]{2,5}$")
SLUG_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]{0,90}$")
STYLE_ID_RE = re.compile(r"^[a-z0-9_]{1,40}$")
JOB_ID_RE = re.compile(r"^[A-Za-z0-9_-]{1,64}$")             # = team.KEY_RE: a request id the page may put into markup
PATH_RE = re.compile(r"^(voice\.(mp3|wav|m4a|flac|ogg|aac|opus|webm)|words\.json|plan\.json|script\.(txt|md)|DESCRIPTION\.txt|"
                     r"plan_parts/(g\d{1,3}(\.first)?|gmeta|gmerged|plan\.before_graphics)\.json|job\.json)$")
NAME_RE = re.compile(r"^f\d{3,4}$")
VIDEO_NAME_RE = re.compile(r"^[A-Za-z0-9._ -]{1,120}\.mp4$")
OPT_KEYS = ("accent", "captions", "auto_approve", "style", "style_name", "format", "channel", "voice", "rules", "sfx", "ai_broll",
            "effort", "niche_refs", "commentary", "notes")      # the keys server.upload() writes (+ the commentary / notes choices)
OPTIONAL_TEXT = ("script.txt", "script.md", "DESCRIPTION.txt")   # a file of these the gate refuses stays here (said in the ask)
RESEARCH_OK = {"research/devices.json", "research/BREAKDOWN.md", "research/channel_style.json"}
RESERVED = re.compile(r"^(con|prn|aux|nul|com[1-9]|lpt[1-9])(\..*)?$", re.I)
TEXT_MAX = 1 << 20
SCAN_MAX = 4 << 20                                           # a payload file up to this is read for the gate's content scan
EDGE_RE = re.compile(r"^[a-z]{2,3}-[A-Z]{2,4}-\w+Neural$")    # = studio.voices.EDGE_RE (a free edge-tts voice: made on any PC)
_SENDING = {}                                                # slug -> its send thread (this process)
_RECV = {}                                                   # team folder -> the receive thread running now
_STALL_AT = {}
_CLEAN_AT = {}


# ------------------------------------------------------------------ names
def ticket_path(home, key):
    return f"jobs/{home}/{key}.json"


def result_path(worker, home, key):
    return f"results/{worker}/{home}-{key}.json"


def claim_ref(home, key, epoch):
    return f"team-claim/{home}-{key}-e{int(epoch)}"


def payload_ref(home, key, epoch):
    return f"team-send/{home}-{key}-e{int(epoch)}"


def _jl(p):
    return T._jload(p)


def _pdir(ctx, slug):
    return os.path.join(ctx.proj, slug)


def _load_job(ctx, slug):
    p = os.path.join(_pdir(ctx, slug), "job.json")
    j = _jl(p)
    if isinstance(j, dict):
        j["slug"] = j.get("slug") or slug
        j["_p"] = p
        return j
    return None


def _save(j, ctx=None):
    if "_p" not in j and ctx is not None and j.get("slug"):
        j["_p"] = os.path.join(_pdir(ctx, j["slug"]), "job.json")
    T.save_job(j)


def _clean(j):
    return {k: v for k, v in j.items() if k != "_p"}


def _procs(slug):
    """app.status's list of the pipeline processes of this video, without this team command itself (J1: a CLI send names the slug
    in its own command line, and so does its .venv launcher) -> list, or None (this PC cannot list them)"""
    try:
        from app import status as S
        rows = S._procs(slug)
    except Exception:                                          # noqa: BLE001
        return None
    if rows is None:
        return None
    me = {os.getpid(), os.getppid()}
    return [r for r in rows if not str(r[0]).startswith("studio.team") and not (set(r[2]) & me)]


def _holder(ctx, slug):
    """joblock.holder with this PC's absolute path (a live project lock or None)"""
    from studio import joblock
    info = _jl(os.path.join(_pdir(ctx, slug), ".fetch.lock"))
    if not isinstance(info, dict) or time.time() - float(info.get("started") or 0) > joblock.STALE_H * 3600 \
            or not G._pid_alive(info.get("pid", -1)):
        return None
    return info


@contextmanager
def _project_hold(ctx, slug, what):
    """joblock.hold on this PC's absolute project path (the same .fetch.lock file the fetch / plan writers check)"""
    from studio import joblock
    info = _holder(ctx, slug)
    if info and info.get("pid") != os.getpid():
        raise SystemExit(joblock._busy_msg(slug, info, "send it to the other PC"))
    p = os.path.join(_pdir(ctx, slug), ".fetch.lock")
    mine = not info
    if mine:
        T._jsave(p, {"pid": os.getpid(), "what": what, "started": time.time()})
    try:
        yield
    finally:
        if mine:
            T._rm(p)


def _nonempty(path):
    try:
        if os.path.isdir(path):
            return any(not x.startswith(".") for x in os.listdir(path))
        return os.path.getsize(path) > 2
    except OSError:
        return False


def footage_started(ctx, slug, j):
    """any sign that this video's footage step began on this PC (its films / clips live here then): no send, no stall give-back"""
    pd = _pdir(ctx, slug)
    for f in ("fetch_run.json", "fetch.log", "redo.log"):
        if os.path.exists(os.path.join(pd, f)):
            return True
    if os.path.isfile(os.path.join(pd, "sources.json")):
        reg = _jl(os.path.join(pd, "sources.json"))
        if reg or (reg is None and _nonempty(os.path.join(pd, "sources.json"))):
            return True
    for d in ("media", "pool", "pool_photos", "review"):
        if _nonempty(os.path.join(pd, d)):
            return True
    pg = _jl(os.path.join(pd, "progress.json")) or {}
    if ((pg.get("steps") or {}).get("footage") or {}).get("pct", 0) > 0:
        return True
    if ((j.get("stages") or {}).get("fetch") or {}).get("status") not in (None, "pending"):
        return True
    if os.path.exists(os.path.join(ctx.root, "library", "sourcing", f"{slug}.json")):
        return True
    h = _holder(ctx, slug)
    return h is not None and h.get("pid") != os.getpid()       # (this process's own hold: the send itself)


def _read(path):
    with open(path, "rb") as fh:
        return fh.read()


# ------------------------------------------------------------------ the style that goes along
def _safe_rel(rel):
    """a style file's relative name both PCs accept (posix only, no traversal / hidden part / Windows device name)"""
    if not rel or len(rel) > 200 or "\\" in rel or ":" in rel or rel.startswith("/"):
        return False
    for part in rel.split("/"):
        if not part or part in (".", "..") or part.startswith(".") or part.endswith((".", " ")) or RESERVED.match(part):
            return False
    return True


def style_rel_ok(rel):
    """the D5 rule: what the add-on exporter would ship (its own selection), the top-level slots/ files and three research
    files - never preview.mp4 (a style is ready without it, and it is often the biggest file)"""
    if not _safe_rel(rel) or rel.lower() == "preview.mp4":
        return False
    if rel in RESEARCH_OK:
        return True
    parts = rel.split("/")
    if len(parts) == 2 and parts[0] == "slots":
        return True
    try:
        from studio import addons as A
        return A._private(rel) is None and os.path.splitext(rel)[1].lower() in A.ALLOWED_EXT
    except Exception:                                          # noqa: BLE001 - no exporter: nothing goes
        return False


def style_files(sdir):
    """{relative name: absolute path} of a style folder's files that travel"""
    out = {}
    for r, dirs, fs in os.walk(sdir):
        dirs[:] = [d for d in dirs if not d.startswith(".")]
        for f in fs:
            rel = os.path.relpath(os.path.join(r, f), sdir).replace("\\", "/")
            if style_rel_ok(rel):
                out[rel] = os.path.join(r, f)
    return out


def _style_request_bytes(path):
    r = _jl(path)
    if not isinstance(r, dict):
        return None
    return G.dumps({k: v for k, v in r.items() if k not in ("ref", "files", "undo")})


def _style_plan(ctx, j, tb):
    """-> (style info | None, why codes): a member's own style goes along when the other PC lacks it"""
    sid = str((j.get("options") or {}).get("style") or "")
    if not sid:
        return None, []
    have = {k: v for k, v in ((tb or {}).get("styles") or {}).items()} if tb else {}
    udir = os.path.join(ctx.root, "user_styles", sid)
    dirs = T.style_dirs(ctx)
    if os.path.isdir(udir):
        mine = T.style_sha(udir)
        if sid in have:
            return None, ([] if not have[sid] or have[sid] == mine else ["style_differs"])
        files = style_files(udir)
        size = sum(_size(p) for p in files.values())
        why = []
        req = _jl(os.path.join(udir, "request.json")) or {}
        deps = {str(p.get("style")) for p in ((req.get("anim_builder") or {}).get("picks") or []) if isinstance(p, dict)
                and p.get("style")}
        lack = sorted(d for d in deps if d != sid and d in dirs and d not in have)
        if lack:
            why.append("style_deps")
        if size > T.STYLE_MAX:
            why.append("style_big")
        for rel, p in files.items():                       # every style file that reads as text: keys + this PC's paths
            if _size(p) <= SCAN_MAX or not rel.lower().endswith(G.MEDIA_EXT):
                try:
                    body = _style_request_bytes(p) if rel == "request.json" else _read(p)
                    G.gate({rel: body or b""}, "payload", ctx)
                except G.Refused:
                    why.append("style_paths")
                    break
                except OSError:
                    continue
        return {"id": sid, "name": req.get("name") or sid, "size": size, "files": files, "deps": lack}, why
    if sid in dirs and sid not in have and not os.path.isdir(os.path.join(ctx.root, "library", "style_pack", sid)):
        return None, ["style_missing"]                     # an add-on style the other PC has not installed
    if sid in dirs and sid in have and have[sid] and have[sid] != T.style_sha(dirs[sid]):
        return None, ["style_differs"]
    return None, []


def _size(p):
    try:
        return os.path.getsize(p)
    except OSError:
        return 0


# ------------------------------------------------------------------ the manifest
def _graphics(pd):
    """"merged" (every part of the graphics split is in plan.json) | "dropped" (a split not merged) | "none\""""
    gm = _jl(os.path.join(pd, "plan_parts", "gmeta.json"))
    if not isinstance(gm, dict):
        return "none"
    gd = _jl(os.path.join(pd, "plan_parts", "gmerged.json")) or {}
    parts = {p.get("k") for p in gm.get("parts") or [] if isinstance(p, dict)}
    if parts and gd.get("made") == gm.get("made") and parts <= set(gd.get("parts") or []):
        return "merged"
    return "dropped"


def _job_bytes(j):
    o = j.get("options") or {}
    opts = {k: o[k] for k in OPT_KEYS if k in o}
    opts["runner"] = "claude"
    return G.dumps({"id": j.get("id") or j["slug"], "slug": j["slug"], "title": j.get("title") or j["slug"],
                    "created": j.get("created"), "audio": j.get("audio"), "audio_seconds": j.get("audio_seconds"),
                    "options": opts})


def manifest(ctx, slug, j, style):
    """[(payload path, absolute source or None, bytes or None)] + (plan, graphics, left_out) - the allowlist of what goes;
    left_out = the optional texts (script, description) the secret gate keeps on this PC (an email of the member, a key)"""
    pd = _pdir(ctx, slug)
    items, left = [("job.json", None, _job_bytes(j))], []
    a = j.get("audio")
    if a and AUDIO_RE.match(str(a)) and os.path.isfile(os.path.join(pd, a)):
        items.append((a, os.path.join(pd, a), None))
    wp = os.path.join(pd, "words.json")
    if os.path.isfile(wp):
        w = _jl(wp)
        if isinstance(w, dict):
            w["audio"] = ""
            items.append(("words.json", None, (json.dumps(w, ensure_ascii=False) + "\n").encode("utf-8")))
    for f in OPTIONAL_TEXT:
        fp = os.path.join(pd, f)
        if os.path.isfile(fp) and _size(fp) <= TEXT_MAX:
            try:
                G.gate({f: _read(fp)}, "payload", ctx)
                items.append((f, fp, None))
            except (G.Refused, OSError):
                left.append(f)
    plan = isinstance((_jl(os.path.join(pd, "plan.json")) or {}).get("shots"), list)
    if plan:
        items.append(("plan.json", os.path.join(pd, "plan.json"), None))
    gfx = _graphics(pd) if plan else "none"
    if gfx == "merged":
        for f in sorted(os.listdir(os.path.join(pd, "plan_parts"))):
            rel = "plan_parts/" + f
            if PATH_RE.match(rel):
                items.append((rel, os.path.join(pd, "plan_parts", f), None))
    if style:
        for rel, p in sorted(style["files"].items()):
            path = f"user_styles/{style['id']}/{rel}"
            if rel == "request.json":
                items.append((path, None, _style_request_bytes(p)))
            else:
                items.append((path, p, None))
    return items, plan, gfx, left


def _item_size(it):
    return len(it[2]) if it[2] is not None else _size(it[1])


# ------------------------------------------------------------------ send_check (fast, local)
def _target(ctx):
    other, od = T.other_node(ctx)
    if not other:
        return None, None
    st = T.state(ctx)
    pc = next((p for p in st.get("pcs") or [] if p["node"] == other), None)
    beat = ((T._jload(ctx.p("state.json"), {}) or {}).get("beats") or {}).get(other)
    return pc, beat


def send_check(slug, live=False, ctx=None):
    """can this video go to the other PC now? -> {ok, why: [codes], size, files, plan, graphics, style, target, audio, running,
    left_out, big_file, secret_file, limits} - the page's button, the ask box and send() itself read it (live: the busy check
    too - the processes of this video)"""
    ctx = ctx or T.here()
    out = {"ok": False, "why": [], "size": 0, "files": 0, "plan": False, "graphics": "none", "style": None, "target": None,
           "title": slug, "gta": False, "audio": False, "running": False, "left_out": [], "big_file": None,
           "secret_file": None, "limits": {"send": T.SEND_MAX, "file": G.FILE_MAX_SEND, "style": T.STYLE_MAX}}
    why = out["why"]
    if not T.linked(ctx):
        why.append("not_linked")
        return out
    pc, beat = _target(ctx)
    if not pc:
        if T.other_node(ctx, any_key=True)[0]:
            why.append("licence_old")                          # the other PC has not got this PC's renewed licence file yet
        elif any(h.get("why") == "licence_differs" for h in T.state(ctx).get("hints") or []):
            why.append("licence_differs")
        else:
            why.append("no_pc")
    else:
        out["target"] = {k: pc.get(k) for k in ("node", "label", "online", "status", "ago_s", "login", "proxies", "free_gb")}
    j = _load_job(ctx, slug)
    if not j:
        why.append("kind")
        return out
    out["title"] = j.get("title") or slug
    o = j.get("options") or {}
    b = j.get("team") if isinstance(j.get("team"), dict) else None
    st = j.get("status") or "waiting"
    out["running"] = st == "running"
    if j.get("kind"):
        why.append("kind")
    if o.get("runner") not in (None, "", "claude") or o.get("autopilot"):
        why.append("page")
    if st == "done" or j.get("video"):
        why.append("done")
    if st == "sent":
        why.append("sent")
    if st == "returned":
        why.append("returned")
    if b and b.get("role") == "worker":
        why.append("worker")
    if st not in ("waiting", "running", "error", "sent", "done", "returned"):
        why.append("kind")
    if footage_started(ctx, slug, j):
        why.append("too_late")
    pd = _pdir(ctx, slug)
    if glob.glob(os.path.join(pd, "plan_parts", "map_*.json")) or os.path.exists(os.path.join(pd, "plan_parts", "mapmeta.json")) \
            or os.path.exists(os.path.join(pd, "mapmeta.json")):
        why.append("counter")
    a = j.get("audio")
    have_audio = bool(a) and os.path.isfile(os.path.join(pd, str(a)))
    if not a:
        v = str(o.get("voice") or "")
        if not EDGE_RE.match(v):
            why.append("voice")
    elif not AUDIO_RE.match(str(a)):
        why.append("audio_name")
    elif not have_audio:
        why.append("audio_missing")
    out["audio"] = bool(have_audio and AUDIO_RE.match(str(a)))
    pp = os.path.join(pd, "plan.json")
    if os.path.exists(pp) and not isinstance((_jl(pp) or {}).get("shots"), list):
        why.append("plan_bad")
    style, swhy = _style_plan(ctx, j, beat)
    items, plan, gfx, left = manifest(ctx, slug, j, style)
    out.update(plan=plan, graphics=gfx, files=len(items), size=sum(_item_size(it) for it in items), left_out=left,
               style=({"id": style["id"], "name": style["name"], "size": style["size"]} if style else None),
               gta=str(o.get("style") or "").startswith("gta_"))
    big = [it[0] for it in items if _item_size(it) > G.FILE_MAX_SEND]
    if big:
        why.append("file_big")                                 # one file over 95 MB (GitHub refuses 100 MB): e.g. a long WAV voice
        out["big_file"] = big[0]
    if out["size"] > T.SEND_MAX:
        why.append("big")
    for path, src, data in items:                              # the texts that go pass the gate NOW: a refusal after the member's
        if path.startswith("user_styles/") or path in OPTIONAL_TEXT:     # yes would only fail in the background (the style:
            continue                                                     # _style_plan; the optional texts: manifest)
        if data is None and not path.lower().endswith(G.TEXT_EXT):
            continue
        try:
            G.gate({path: data if data is not None else _read(src)}, "payload", ctx)
        except G.Refused:
            why.append("text_secret")
            out["secret_file"] = path
            break
        except OSError:
            continue
    if live and "too_late" not in why:
        p = _procs(slug)
        if p is None or p:
            why.append("busy")
    for w in swhy:
        if w not in why:
            why.append(w)
    if beat and (beat.get("tv") != T.TEAM_V or (beat.get("code") and T._code_here(ctx) and beat.get("code") != T._code_here(ctx))):
        why.append("version")
    if T.update_stopped(ctx):                                  # the 48-hour update rule stops THIS PC: no new work leaves it either
        why.append("upd_here")
    if beat and beat.get("upd") == "stopped":                  # ... or the other PC (its beat says so): it would take nothing in
        why.append("upd_other")
    if T.repo_public(ctx):
        why.append("public")
    out["ok"] = not why
    return out


# ------------------------------------------------------------------ send (home)
def _epoch(ctx, me, key, repo, floor=0):
    """the next epoch of this video: above its ticket, its claims and payloads on the server AND above every epoch this PC used
    for it before (floor, job.json: a re-send after the old ticket and claims were cleaned up never reuses an epoch - the other PC
    would read its old copy as this one)"""
    tk = G.unseal(ctx.open_keys(), "ticket", repo.read(ticket_path(me, key)) or b"") or {}
    ep = max(int(tk.get("epoch") or 0), int(floor or 0))
    pre = f"team-claim/{me}-{key}-e"
    for name in repo.refs("team-claim/"):
        if name.startswith(pre) and name[len(pre):].isdigit():
            ep = max(ep, int(name[len(pre):]))
    oc, _, refs = repo.ls_remote(f"team-send/{me}-{key}-e*")
    pre = f"team-send/{me}-{key}-e"
    for name in refs:
        if name.startswith(pre) and name[len(pre):].isdigit():
            ep = max(ep, int(name[len(pre):]))
    return ep + 1


def _restore(j, state, why=""):
    """a home copy is a waiting video on this PC again (its block stays as a note)"""
    b = j["team"]
    prev = b.get("prev") or {}
    j["status"] = prev.get("status") or "waiting"
    if prev.get("stage"):
        j["stage"] = prev["stage"]
    b.update(state=state, why=why[:300], at=time.time())
    b.pop("line", None)
    b.pop("pct", None)


def _send_lock_name(slug):
    return "send-" + hashlib.sha256(slug.encode("utf-8")).hexdigest()[:12] + ".lock"


def send(slug, ctx=None, wait=False):
    """POST /api/team/send and `send --yes`: ONE send of a video at a time (a lock file per video in the team folder: two tabs,
    or the page and the console, never send it twice), check + mark "sent" under the project lock, then the push in a
    background thread (team-send-<slug>) -> {"state": "sending"} | {"error": "refused", "why": [codes]}"""
    ctx = ctx or T.here()
    T._privacy(ctx, now=True)                                  # D4: still private? (a repo made public: nothing goes)
    try:
        with G.lock(ctx.home, wait=5, name=_send_lock_name(slug)):
            with _project_hold(ctx, slug, "team send (studio.team)"):
                chk = send_check(slug, live=True, ctx=ctx)
                if chk["why"]:
                    return {"error": "refused", "why": chk["why"]}
                j = _load_job(ctx, slug)
                to, od = T.other_node(ctx)
                old = j.get("team") if isinstance(j.get("team"), dict) else {}
                floor = max(int(old.get("epoch") or 0), int(old.get("floor") or 0)) if old.get("role") == "home" else 0
                prev = {"status": j.get("status") or "waiting", "stage": j.get("stage") or "upload"}
                token = secrets.token_hex(8)
                j["status"] = "sent"
                j["team"] = {"role": "home", "job": T.jkey(j), "epoch": None, "floor": floor, "token": token, "to": to,
                             "to_label": (od or {}).get("label") or "your other PC", "state": "sending", "prev": prev,
                             "sent_at": time.time(), "size": chk["size"], "pid": os.getpid(), "at": time.time(),
                             "plan": chk["plan"], "graphics": chk["graphics"], "left_out": chk.get("left_out") or []}
                _save(j)
    except G.Busy:
        return {"error": "refused", "why": ["busy"]}                # another send of this video runs right now
    t = threading.Thread(target=_send_run, args=(ctx, slug, token), daemon=True, name=f"team-send-{slug}")
    _SENDING[slug] = t
    t.start()
    if wait:
        t.join()
    return {"state": "sending"}


class _SendFail(Exception):
    def __init__(self, code, why=""):
        super().__init__(why or code)
        self.code = code


def _mine(j, token):
    """this video is still THIS send's (status sent, state sending, its token) - never another send's or a settled one"""
    b = (j or {}).get("team") if isinstance((j or {}).get("team"), dict) else {}
    return bool(j) and j.get("status") == "sent" and b.get("token") == token and b.get("state") == "sending"


def _undo(ctx, me, key, epoch, sha, tkt):
    """a send whose video changed while it was being sent (the loop settled it, ...): its ticket says "back" (a home claim first
    - when the other PC already started it, it stays there) and its payload goes"""
    try:
        with G.lock(ctx.home, wait=T.NET_TIMEOUT * 2):
            oc, why, _ = G.Repo(ctx).ref_create(claim_ref(me, key, epoch), _claim_doc(ctx, me, key, epoch, "home"))
            if oc == G.OK:
                _set_ticket(ctx, tkt, state="back", closed=time.time())
            else:
                T._log(ctx, f"undo of send {key} e{epoch}: the other PC has it already ({oc})")
            G.Repo(ctx).ref_delete(payload_ref(me, key, epoch), sha)
    except Exception as e:                                     # noqa: BLE001
        T._log(ctx, f"undo of send {key} e{epoch}: {e}")


def _send_run(ctx, slug, token):
    j = _load_job(ctx, slug)
    if not _mine(j, token):
        return
    b = j["team"]
    me, key, to = ctx.node(), b["job"], b["to"]
    work, epoch, landed = None, None, None
    try:
        repo = G.Repo(ctx)
        with G.lock(ctx.home):
            oc, why = repo.fetch()
            if oc != G.OK:
                raise _SendFail("net", f"the team repo could not be read ({oc}: {why})")
            epoch = _epoch(ctx, me, key, repo, int(b.get("floor") or 0))
        j = _load_job(ctx, slug)
        if not _mine(j, token):
            raise _SendFail("interrupted", "the video changed while it was being sent")
        j["team"]["epoch"] = epoch
        _save(j)
        chk_style, _ = _style_plan(ctx, j, ((T._jload(ctx.p("state.json"), {}) or {}).get("beats") or {}).get(to))
        items, plan, gfx, left = manifest(ctx, slug, j, chk_style)
        mem, scan = {}, {}                                    # the text files in memory (rewritten ones + plan / script / style text)
        for path, src, data in items:
            if data is None and path.lower().endswith(G.TEXT_EXT):
                data = _read(src)
            if data is not None:
                mem[path] = scan[path] = data
            elif _size(src) <= SCAN_MAX or not path.lower().endswith(G.MEDIA_EXT):
                scan[path] = _read(src)                        # (a slots/ .html / .css / .svg: its content is scanned too)
            else:
                scan[path] = b""                               # a big voice-over / picture: its name (and its size, below)
        # the gate on the REAL names - every file that reads as text by its content too - before anything is pushed
        G.gate(scan, "payload", ctx)
        del scan
        for path, src, data in items:
            if path not in mem and _size(src) > G.FILE_MAX_SEND:
                raise G.Refused(path, "it is bigger than 95 MB")
        work = ctx.p(f"send-{me}-{key}-e{epoch}-{secrets.token_hex(4)}.git")
        pr = G.Repo(ctx, gitdir=work)
        pr.init()
        entries, files, total = {}, [], 0
        for i, (path, src, _) in enumerate(items):
            name = f"f{i:03d}"
            if path in mem:
                data = mem[path]
                sha, size = hashlib.sha256(data).hexdigest(), len(data)
                entries[name] = pr.blob(data)
            else:
                h, size = hashlib.sha256(), 0
                with open(src, "rb") as fh:
                    for chunk in iter(lambda: fh.read(1 << 20), b""):
                        h.update(chunk)
                        size += len(chunk)
                sha = h.hexdigest()
                r = pr.git(["hash-object", "-w", "--", src], timeout=300)
                if r.rc != 0:
                    raise RuntimeError(f"git hash-object failed: {r.err[:120]}")
                entries[name] = r.text()
            files.append({"path": path, "name": name, "size": size, "sha256": sha})
            total += size
        c = pr.commit(pr.flat_tree(entries), None, "team: payload")
        oc, why = pr.push([f"{c}:refs/heads/{payload_ref(me, key, epoch)}"], [(f"refs/heads/{payload_ref(me, key, epoch)}", "")],
                          timeout=int(60 + total / (1 << 20)))
        if oc != G.OK:
            raise _SendFail("net", f"the push did not go through ({oc}: {why})")
        landed = c
        tkt = G.seal(ctx.seal_key(), "ticket", {"v": T.TEAM_V, "job": key, "slug": slug, "title": j.get("title") or slug,
                                                "home": me, "to": to, "epoch": epoch, "state": "sent",
                                                "payload": payload_ref(me, key, epoch), "files": files, "size": total,
                                                "plan": plan, "graphics": gfx,
                                                "style": {"id": chk_style["id"]} if chk_style else None, "sent": T._now_iso()})
        oc = T.write_main(ctx, {ticket_path(me, key): G.dumps(tkt)}, f"team: send {key}", queue=False)
        if oc != G.OK:
            raise _SendFail("secret" if oc == "refused" else "net", f"the ticket could not be written ({oc})")
        j = _load_job(ctx, slug)
        if not _mine(j, token):                                # settled meanwhile (the loop, a stuck send): never both PCs
            _undo(ctx, me, key, epoch, landed, tkt)
            landed = None
            T._log(ctx, f"send {slug}: the video changed while it was being sent - this send was undone")
            return
        j["team"].update(state="sent", epoch=epoch, size=total, at=time.time(), sent=tkt["sent"], left_out=left)
        _save(j)
        landed = None
        T._log(ctx, f"sent {slug} ({key} e{epoch}, {total} bytes, {len(files)} files)")
    except Exception as e:                                     # noqa: BLE001 - a failed send is a waiting video here again
        code = e.code if isinstance(e, _SendFail) else "secret" if isinstance(e, G.Refused) else "error"
        if landed and epoch:                                   # a payload no ticket points to: it goes now
            try:
                with G.lock(ctx.home):
                    G.Repo(ctx).ref_delete(payload_ref(me, key, epoch), landed)
            except Exception:                                  # noqa: BLE001 - the home cleanup removes it later
                pass
        j2 = _load_job(ctx, slug)
        if _mine(j2, token):                                   # only THIS send's block is restored
            _restore(j2, "failed", code)
            j2["team"]["floor"] = max(int(j2["team"].get("floor") or 0), int(epoch or 0))
            _save(j2)
        T._log(ctx, f"send {slug} failed ({code}): {e}")
    finally:
        if work:
            G.rmtree(work)
        _SENDING.pop(slug, None)


def cli_send(ctx, slug, yes=False):
    chk = send_check(slug, live=True, ctx=ctx)
    tgt = chk.get("target") or {}
    label = tgt.get("label") or "your other PC"
    if chk["why"]:
        raise SystemExit(f"[team] {slug} cannot go to {label} now: {', '.join(chk['why'])} - " + "; ".join(
            CLI_WHY.get(w, w) for w in chk["why"]))
    mb = chk["size"] / 2 ** 20
    if not yes:
        what = ("the voice-over, words.json" if chk.get("audio") else "the script (no voice-over yet: it is made there)") + (
            ", the plan" if chk["plan"] else ", the request (no plan yet: it is made there)")
        print(f"[team] DRY RUN - nothing was sent. {slug} (\"{chk['title']}\") would go to {label}: {mb:.1f} MB, {chk['files']} "
              f"files - {what}"
              + (" + the merged graphics pass" if chk["graphics"] == "merged" else
                 " (its graphics pass is not merged: it is run there)" if chk["graphics"] == "dropped" else "")
              + (f" + your style {chk['style']['name']} ({chk['style']['size'] / 2 ** 20:.1f} MB - {label} does not have it)"
                 if chk.get("style") else "") + ".")
        if chk.get("left_out"):
            print(f"  Stays on this PC: {', '.join(chk['left_out'])} (it holds an email address, a key or a folder path of this "
                  f"PC) - {label} makes the video without it.")
        print("  NEVER sent: your logins, cookies, proxies, keys, voices and licence (they stay on this PC).")
        print(f"  {label} downloads the footage with " + ("its own YouTube login" if tgt.get("login") else
                                                         "its own proxies" if tgt.get("proxies") else
                                                         "no cookies.txt and no proxies: its Chrome login if it has one (else more "
                                                         "'not a bot' checks and maybe 360p only)")
              + ("; it is OFFLINE right now: it picks the video up when its studio runs" if tgt.get("status") != "online" else "")
              + (". A GTA 6 video: it downloads the official footage pack itself (several GB) - My gameplay recordings stay here"
                 if chk.get("gta") else "") + ".")
        if chk.get("running"):
            print("  It is marked running on this PC: after the send every step of it refuses here (stop working on it here).")
        print(f"  Tell the member in 2 plain lines, ask \"Send it to {label}?\" - only after their yes: python -m studio.team send "
              f"{slug} --yes (take it back until {label} starts it: python -m studio.team takeback {slug})")
        return
    r = send(slug, ctx=ctx, wait=True)
    if r.get("error"):
        raise SystemExit(f"[team] not sent: {', '.join(r.get('why') or [])} - " + "; ".join(
            CLI_WHY.get(w, w) for w in r.get("why") or []))
    j = _load_job(ctx, slug) or {}
    b = j.get("team") or {}
    if b.get("state") == "sent":
        print(f"[team] sent to {label}: {mb:.1f} MB. Every step of {slug} refuses on this PC now; {label} makes it (its card says "
              f"how far). Take it back until {label} starts it: python -m studio.team takeback {slug}")
    else:
        raise SystemExit(f"[team] could not send it: {SEND_FAIL.get(b.get('why'), b.get('why') or '?')} - it is a waiting video "
                         "on this PC again")


SEND_FAIL = {"net": "no contact with GitHub (try again)", "secret": "one of its files held a key or a path of this PC (team.log "
             "names it)", "interrupted": "the send was cut off", "error": "an error stopped it (team.log says which)"}
CLI_WHY = {"not_linked": "this PC is not linked", "no_pc": "no other PC is linked yet", "kind": "not a catalog video",
           "page": "an Autopilot / page-run request (the studio runs it itself)", "done": "it is finished",
           "sent": "it was sent already", "returned": "it is back on the other PC", "worker": "it came FROM the other PC",
           "too_late": "its footage step started on this PC (its films / clips are here)", "counter": "a counter video (its mapping "
           "holds this PC's paths)", "voice": "a cloned / Fish / Voicebox voice: make the voice-over here first",
           "audio_missing": "its voice-over file is missing", "audio_name": "its voice-over file has an unusual name",
           "plan_bad": "its plan.json is damaged", "big": "too big (300 MB a send)",
           "file_big": "one of its files is over 95 MB (a long WAV voice-over: an MP3 of it goes)",
           "style_big": "its style is over 150 MB", "text_secret": "one of its files holds a key or a folder path of this PC",
           "busy": "a step runs for it right now (or this PC cannot list its processes)",
           "style_paths": "its style's files hold a key or this PC's folder paths", "style_differs": "the other PC has ANOTHER "
           "style with the same id", "style_missing": "the other PC does not have its add-on style - install it there first",
           "style_deps": "its Animation Builder style needs styles the other PC does not have", "version": "the two PCs run "
           "different versions of the tool - update both PCs", "public": "the team repo is not private any more",
           "licence_old": "the other PC still has your older licence file - install your new licence there too",
           "licence_differs": "your 2 PCs have different licence files - install the same licence on both",
           "upd_here": "this PC is stopped by the 48-hour update rule - update it first (the pc-setup skill, \"Automatic updates\")",
           "upd_other": "the other PC is stopped by the 48-hour update rule (it could not update) - it takes no video in until it "
                        "updates: update it there first"}


# ------------------------------------------------------------------ take back / give back / claims
def _claim_doc(ctx, home, key, epoch, role):
    return {"claim.json": G.dumps(G.seal(ctx.seal_key(), "claim", {"v": T.TEAM_V, "job": key, "home": home, "epoch": int(epoch),
                                                                    "node": ctx.node(), "role": role, "at": T._now_iso()}))}


def _read_claim(ctx, repo, name):
    raw = repo.ref_read(name, "claim.json")
    return G.unseal(ctx.open_keys(), "claim", raw) if raw else None


def _set_ticket(ctx, tkt, **kw):
    """home's own ticket, changed and sealed again (queued when the internet is gone)"""
    t = dict(tkt)
    t.update(kw)
    T.write_main(ctx, {ticket_path(t["home"], t["job"]): G.dumps(G.seal(ctx.seal_key(), "ticket", t))}, f"team: ticket {t['job']}")


def _drop_payload(ctx, repo, home, key, epoch):
    oc, _, refs = repo.ls_remote(payload_ref(home, key, epoch))
    sha = refs.get(payload_ref(home, key, epoch))
    if oc == G.OK and sha:
        repo.ref_delete(payload_ref(home, key, epoch), sha)


def _gone(ctx, node, repo):
    """the other PC is gone: its node file says left, or (after a fresh fetch) its beat has not moved for FORCE_BACK_S"""
    nodes = T._read_nodes(repo, ctx.open_keys())
    d = nodes.get(node)
    if not d or d.get("state") == "left":
        return True
    mark = ((T._jload(ctx.p("seen.json"), {}) or {}).get("beats") or {}).get(node)
    if not mark:
        return not repo.ref_tip(f"team-beat/{node}")
    age = T.since(mark[1:])
    return age is not None and age >= T.FORCE_BACK_S


def takeback(ctx, slug, force=False):
    """home takes a sent video back: the claim (role home) is created first - refused once the other PC started it
    (force: that PC is gone - its claim is moved to role home; a late result of its copy is then ignored)"""
    j = _load_job(ctx, slug)
    b = (j or {}).get("team")
    if not j or not isinstance(b, dict) or b.get("role") != "home" or j.get("status") != "sent":
        return {"error": "not_sent"}
    if b.get("state") == "sending" or not b.get("epoch"):
        return {"error": "sending"}
    me, key, ep = ctx.node(), b["job"], int(b["epoch"])
    repo = G.Repo(ctx)
    name = claim_ref(me, key, ep)
    try:
        with G.lock(ctx.home, wait=T.NET_TIMEOUT * 2):
            oc, why = repo.fetch(timeout=T.NET_TIMEOUT * 2)
            if oc != G.OK:
                return {"error": "net"}
            oc, why, sha = repo.ref_create(name, _claim_doc(ctx, me, key, ep, "home"), timeout=T.NET_TIMEOUT * 2)
            if oc == G.LOST:
                repo.fetch(timeout=T.NET_TIMEOUT * 2)
                cl = _read_claim(ctx, repo, name) or {}
                tip = repo.ref_tip(name)
                if cl.get("role") == "worker":
                    if not force:
                        return {"error": "started"}
                    T.sync_refs(ctx)
                    if not _gone(ctx, b.get("to"), repo):
                        return {"error": "alive"}
                    oc, why, _ = repo.ref_ff(name, tip, _claim_doc(ctx, me, key, ep, "home"), timeout=T.NET_TIMEOUT * 2)
                    if oc != G.OK:
                        return {"error": "net"}
                elif cl.get("role") not in ("home", "giveback"):
                    return {"error": "net"}
            elif oc != G.OK:
                return {"error": "net"}
            tkt = G.unseal(ctx.open_keys(), "ticket", repo.read(ticket_path(me, key)) or b"")
            if tkt and int(tkt.get("epoch") or 0) == ep:
                _set_ticket(ctx, tkt, state="back", closed=time.time())
            _drop_payload(ctx, repo, me, key, ep)
            j = _load_job(ctx, slug) or j
            _restore(j, "back")
            _save(j)
    except G.Busy:
        return {"error": "net"}
    T._log(ctx, f"took {slug} back ({key} e{ep})" + (" - forced: the other PC is gone" if force else ""))
    return {"ok": True}


def _write_result(ctx, home, key, epoch, state, queue=True, quick=False, **kw):
    """this PC's result of a video sent to it (one inline try; queue: the outbox on a network failure; quick: app.status start /
    done / error - NET_TIMEOUT at most, never a long wait there) -> outcome ("refused": the gate refused it - never queued)"""
    me = ctx.node()
    doc = G.seal(ctx.seal_key(), "result", {"v": T.TEAM_V, "job": key, "home": home, "node": me, "epoch": int(epoch),
                                            "state": state, "at": T._now_iso(), **kw})
    return T.write_main(ctx, {result_path(me, home, key): G.dumps(doc)}, f"team: result {key} {state}", queue=queue,
                        **({"timeout_lock": T.NET_TIMEOUT, "timeout": T.NET_TIMEOUT} if quick else {}))


def _mark_returned(j, why=""):
    j["status"] = "returned"
    j["team"].update(state="returned", why=why[:300], at=time.time())


def giveback(ctx, slug, why="member"):
    """a received video that was not started goes back (the claim role giveback); the home PC makes it a waiting video again"""
    j = _load_job(ctx, slug)
    b = (j or {}).get("team")
    if not j or not isinstance(b, dict) or b.get("role") != "worker" or j.get("status") == "returned":
        return {"error": "not_got"}
    if b.get("claimed"):
        return {"error": "started"}
    home, key, ep = b["home"], b["job"], int(b["epoch"])
    repo = G.Repo(ctx)
    name = claim_ref(home, key, ep)
    try:
        with G.lock(ctx.home, wait=T.NET_TIMEOUT * 2):
            oc, w, sha = repo.ref_create(name, _claim_doc(ctx, home, key, ep, "giveback"), timeout=T.NET_TIMEOUT * 2)
            if oc == G.LOST:
                repo.fetch(timeout=T.NET_TIMEOUT * 2)
                cl = _read_claim(ctx, repo, name) or {}
                if cl.get("role") == "worker":
                    return {"error": "started"}
            elif oc != G.OK:
                return {"error": "net"}
            _write_result(ctx, home, key, ep, "given_back", why=why)
            j = _load_job(ctx, slug) or j
            _mark_returned(j, "given back")
            _save(j)
    except G.Busy:
        return {"error": "net"}
    T._log(ctx, f"gave {slug} back ({why})")
    return {"ok": True}


def giveback_all(ctx):
    for j in T._team_jobs(ctx):
        b = j["team"]
        if b.get("role") == "worker" and not b.get("claimed") and j.get("status") not in ("returned", "done"):
            giveback(ctx, j["slug"], why="unlinked")


def clean_blocks(ctx):
    """unlink: the team blocks of this PC's requests settled (home notes off, a video made there marked done / stopped,
    received copies returned). A video made there is "done" with no file on this PC: its block keeps where the file is (the
    other PC's studio folder, the drop folder's copy - local.json goes with the unlink) for the card and app.status (made_words)"""
    drop = T._local(ctx)["drop"]
    for j in T._team_jobs(ctx):
        b = j["team"]
        if b.get("role") == "home":
            if j.get("status") == "sent" and b.get("state") == "done_there":
                j["status"], j["stage"] = "done", "join"
                b["left_at"] = round(time.time())
                parts = str(b.get("drop_there") or "").split("/")      # ("YTA Team/<slug>/<file>", the other PC's result)
                if drop and len(parts) == 3 and parts[0] == "YTA Team" and all(
                        p and p not in (".", "..") and not re.search(r'[\\:<>"|?*\x00-\x1f]', p) for p in parts):
                    b["drop_path"] = os.path.join(drop, *parts)
            elif j.get("status") == "sent" and b.get("state") == "error":
                j["status"], j["error"] = "error", f"stopped on {b.get('to_label') or 'the other PC'}: {b.get('why') or '?'}"
            elif j.get("status") == "sent":
                _restore(j, "back")
            if b.get("state") in ("back", "given_back", "refused", "failed"):
                j.pop("team", None)
        elif b.get("role") == "worker" and j.get("status") not in ("done", "returned"):
            _mark_returned(j, "this PC left the team")
        _save(j)


def claim_start(ctx, slug, j):
    """app.status start of a received video: fetch, the ticket still "sent" at this epoch, then the claim (role worker) -
    sets j["team"] claimed / running (the caller saves j); refuses (SystemExit) otherwise"""
    b = j["team"]
    home, key, ep = b["home"], b["job"], int(b["epoch"])
    hl = b.get("home_label") or "your other PC"
    net = (f"[team] start needs a quick check with your team: connect to the internet and start again - python -m app.status start "
           f"{slug}")
    repo = G.Repo(ctx)
    name = claim_ref(home, key, ep)
    try:
        with G.lock(ctx.home, wait=T.NET_TIMEOUT):
            oc, why = repo.fetch(timeout=T.NET_TIMEOUT)
            if oc != G.OK:
                raise SystemExit(net + (" (GitHub refuses this PC's login: ask Claude to connect it to GitHub)" if oc == G.AUTH else ""))
            tkt = G.unseal(ctx.open_keys(), "ticket", repo.read(ticket_path(home, key)) or b"")
            if not tkt or int(tkt.get("epoch") or 0) != ep or tkt.get("state") != "sent" \
                    or (b.get("sent") and tkt.get("sent") and b["sent"] != tkt["sent"]):
                _mark_returned(j, f"{hl} took it back")
                _save(j, ctx)
                raise SystemExit(f"[team] {hl} took this video back - it is not made here")
            oc, why, sha = repo.ref_create(name, _claim_doc(ctx, home, key, ep, "worker"), timeout=T.NET_TIMEOUT)
            if oc == G.LOST:
                repo.fetch(timeout=T.NET_TIMEOUT)
                cl = _read_claim(ctx, repo, name) or {}
                if not (cl.get("role") == "worker" and cl.get("node") == ctx.node()):
                    _mark_returned(j, f"{hl} took it back" if cl.get("role") == "home" else "given back")
                    _save(j, ctx)
                    raise SystemExit(f"[team] {hl} took this video back - it is not made here" if cl.get("role") == "home" else
                                     "[team] this video was given back - it is not made here")
            elif oc != G.OK:
                raise SystemExit(net)
    except G.Busy:
        raise SystemExit(net)
    b.update(claimed=True, state="running", claimed_at=time.time())
    _write_result(ctx, home, key, ep, "running", quick=True)
    print(f"[team] claimed - {hl} can no longer take it back; its progress shows on {hl}'s Team card", flush=True)


def _claim_mine(ctx, repo, b):
    cl = _read_claim(ctx, repo, claim_ref(b["home"], b["job"], b["epoch"])) or {}
    return cl.get("role") == "worker" and cl.get("node") == ctx.node()


def _video_paths(ctx, video):
    """app.status done's video argument (slug/out/x.mp4, projects/slug/..., ./..., or an absolute path - app.status takes them
    all) -> (this PC's absolute path, the name the team sees: "projects/<path under the projects folder>", else its file name
    only - never a path of this PC)"""
    v = str(video or "").strip().strip('"').replace("\\", "/")
    if os.path.isabs(v) or re.match(r"^[A-Za-z]:/", v):
        ab = os.path.abspath(v)
    else:
        rel = v[len("projects/"):] if v.startswith("projects/") else v[2:] if v.startswith("./") else v
        ab = os.path.abspath(os.path.join(ctx.proj, *[x for x in rel.split("/") if x]))
    try:
        r = os.path.relpath(ab, ctx.proj).replace("\\", "/")
    except ValueError:                                         # (another drive)
        r = ""
    name = ("projects/" + r) if r and not r.startswith("..") and not os.path.isabs(r) else os.path.basename(ab)
    return ab, T.scrub_paths(ctx, name)


def result_done(ctx, slug, j, video):
    b = j["team"]
    if not b.get("claimed") or j.get("status") == "returned":
        return
    ab, name = _video_paths(ctx, video)
    drop = T._local(ctx)["drop"]
    try:
        with G.lock(ctx.home, wait=T.NET_TIMEOUT):
            if not _claim_mine(ctx, G.Repo(ctx), b):
                print("[team] this video's claim is no longer this PC's (the first PC took it over) - nothing is sent back")
                return
    except G.Busy:
        pass
    oc = _write_result(ctx, b["home"], b["job"], b["epoch"], "done", quick=True, video=name, size=_size(ab), drop=None)
    hl = b.get("home_label") or "your other PC"
    j2 = _load_job(ctx, slug) or j
    j2["team"].update(state="done", copy="pending" if drop else "", done_at=time.time(), video_local=ab, video_name=name)
    _save(j2)
    if oc == G.OK:
        print(f"[team] sent back: {hl}'s card shows it in about a minute" + (
            " - the video goes to your drop folder (when this PC's studio runs, or: python -m studio.team sync)" if drop else
            " - no drop folder: it stays on this PC"), flush=True)
    elif oc == "refused":
        print(f"[team] the result could NOT go back to {hl}: it held something Team mode never sends (this PC's team log names "
              f"it) - {hl}'s card does not show it. The video is on this PC: {name}", flush=True)
    else:
        print(f"[team] {hl} gets it when this PC's studio runs (or: python -m studio.team sync)", flush=True)


def result_running(ctx, slug, j):
    """app.status start of a video started before (a resume after a stop or an error): "running" again for the home PC's card"""
    b = j.get("team") or {}
    if b.get("role") != "worker" or not b.get("claimed") or j.get("status") == "returned" or not b.get("epoch"):
        return
    _write_result(ctx, b["home"], b["job"], b["epoch"], "running", quick=True)


def result_error(ctx, slug, j, msg):
    b = j["team"]
    if not b.get("claimed") or j.get("status") == "returned":
        return
    try:
        with G.lock(ctx.home, wait=T.NET_TIMEOUT):
            if not _claim_mine(ctx, G.Repo(ctx), b):
                return                                         # the first PC took it over: its late result is never sent
    except G.Busy:
        pass
    _write_result(ctx, b["home"], b["job"], b["epoch"], "error", quick=True, why=T.scrub_paths(ctx, T._scrub(ctx, msg))[:300])


# ------------------------------------------------------------------ the loop's duties
def _recover_sending(ctx, j, tkt):
    """a "sending" whose sender is gone (the studio restarted, the PC slept): the ticket for its epoch on main = sent, else a
    waiting video here again (failed: interrupted)"""
    b = j["team"]
    t = _SENDING.get(j["slug"])
    if t is not None and t.is_alive():
        return False
    age = time.time() - float(b.get("at") or b.get("sent_at") or 0)
    if b.get("pid") not in (None, os.getpid()) and G._pid_alive(b["pid"]) and age < T.SEND_STUCK_S:
        return False
    if b.get("epoch") and tkt and int(tkt.get("epoch") or 0) == int(b["epoch"]) and tkt.get("state") == "sent":
        b.update(state="sent", at=time.time(), sent=tkt.get("sent"))
    else:
        _restore(j, "failed", "interrupted")
        b["floor"] = max(int(b.get("floor") or 0), int(b.get("epoch") or 0))
    return True


def _batch(repo, keys, kind, paths, ref=G.MAIN):
    """{path: sealed object | None} through ONE cat-file --batch (a loop iteration never runs a git process per file)"""
    paths = list(dict.fromkeys(paths))
    got = repo.read_many([(ref, p) for p in paths]) if paths else {}
    return {p: (G.unseal(keys, kind, got.get((ref, p))) if got.get((ref, p)) else None) for p in paths}


def _claims_of(ctx, repo, names):
    """{claim ref: its claim.json (sealed) | None} of the fetched claim refs, in one batch"""
    names = [n for n in dict.fromkeys(names)]
    keys = ctx.open_keys()
    got = repo.read_many([(f"refs/remotes/origin/{n}", "claim.json") for n in names]) if names else {}
    return {n: (G.unseal(keys, "claim", got.get((f"refs/remotes/origin/{n}", "claim.json")))
                if got.get((f"refs/remotes/origin/{n}", "claim.json")) else None) for n in names}


_FORWARD = {"got": ("sent",), "running": ("sent", "got", "error"), "error": ("sent", "got", "running", "error")}


def home_duties(ctx, nodes, beats):
    """this PC's sent videos: the other PC's results (only its own worker + epoch, and only FORWARD: a late "got" never turns
    "making it" back; "running" after an error = it runs again) and progress line into job.json; a send cut off is settled; a
    sent project deleted here is taken back"""
    me, keys = ctx.node(), ctx.open_keys()
    repo = G.Repo(ctx)
    with G.lock(ctx.home):
        sent = [j for j in T._team_jobs(ctx) if j["team"].get("role") == "home" and j.get("status") == "sent"]
        mine = repo.ls(f"jobs/{me}/")
        tickets = _batch(repo, keys, "ticket", mine)
        results = _batch(repo, keys, "result", [result_path(j["team"].get("to"), me, j["team"].get("job")) for j in sent])
        live = set()
        for j in sent:
            b = j["team"]
            key, to, ep = b.get("job"), b.get("to"), b.get("epoch")
            live.add(key)
            old = json.dumps(b, sort_keys=True)
            tkt = tickets.get(ticket_path(me, key))
            if b.get("state") == "sending":
                if _recover_sending(ctx, j, tkt):
                    _save(j)
                continue
            res = results.get(result_path(to, me, key))
            if res and res.get("node") == to and res.get("home") == me and res.get("job") == key and int(res.get("epoch") or 0) == ep:
                s, cur = res.get("state"), b.get("state")
                if s in _FORWARD and cur in _FORWARD[s]:
                    b["state"] = s
                    if s == "error":
                        b["why"] = str(res.get("why") or "")[:300]
                    else:
                        b.pop("why", None)
                elif s == "done":
                    b.update(state="done_there", video_there=res.get("video"), drop_there=res.get("drop"),
                             drop_error=res.get("drop_error"))
                elif s in ("given_back", "refused"):
                    _restore(j, s, str(res.get("why") or ""))
            if j.get("status") == "sent":
                bt = beats.get(to) or {}
                row = next((x for x in bt.get("jobs") or [] if x.get("job") == key and x.get("home") == me and x.get("epoch") == ep),
                           None)
                if row and b.get("state") in ("got", "running", "error"):
                    b["line"], b["pct"] = str(row.get("line") or "")[:200], row.get("pct")
            if (b.get("state") in ("done_there", "given_back", "refused") and tkt and int(tkt.get("epoch") or 0) == ep
                    and tkt.get("state") == "sent"):
                _set_ticket(ctx, tkt, state="closed", closed=time.time())
            if json.dumps(b, sort_keys=True) != old or j.get("status") != "sent":
                _save(j)
        # a sent project deleted on this PC (B5) - or a ticket whose send was settled here meanwhile: its ticket is taken back
        # while nothing claimed it
        for path, tkt in tickets.items():
            if not tkt or tkt.get("state") != "sent" or tkt.get("job") in live:
                continue
            name = claim_ref(me, tkt["job"], tkt["epoch"])
            if repo.ref_tip(name):
                continue
            oc, _, _ = repo.ref_create(name, _claim_doc(ctx, me, tkt["job"], tkt["epoch"], "home"))
            if oc == G.OK:
                _set_ticket(ctx, tkt, state="back", closed=time.time())
                _drop_payload(ctx, repo, me, tkt["job"], tkt["epoch"])
                T._log(ctx, f"{tkt.get('slug')}: its project is gone on this PC (or not sent any more) - taken back")
        if time.time() - _CLEAN_AT.get(ctx.home, 0) < min(600, T.CLEAN_AFTER_S):
            return
        _CLEAN_AT[ctx.home] = time.time()
        # settled tickets: their claim refs go a day later, a payload nobody took a week later (or at once after a take-back)
        claims = repo.refs("team-claim/")
        for path, tkt in tickets.items():
            if not tkt or tkt.get("state") == "sent" or time.time() - float(tkt.get("closed") or time.time()) < T.CLEAN_AFTER_S:
                continue
            for e in range(1, int(tkt.get("epoch") or 0) + 1):
                name = claim_ref(me, tkt["job"], e)
                if name in claims:
                    repo.ref_delete(name, claims[name])
        oc, _, refs = repo.ls_remote(f"team-send/{me}-*")
        if oc == G.OK:
            for name, sha in refs.items():
                m = re.match(rf"^team-send/{me}-(.+)-e(\d+)$", name)
                tkt = tickets.get(ticket_path(me, m.group(1))) if m else None
                if not tkt or tkt.get("state") != "sent" or int(tkt.get("epoch") or 0) != int(m.group(2)):
                    if not tkt or time.time() - float(tkt.get("closed") or 0) > T.PAYLOAD_KEEP_S or tkt.get("state") == "back":
                        repo.ref_delete(name, sha)
        # main stays small: a settled ticket goes a week after (the other PC then drops its result of it)
        old = {p: None for p, tkt in tickets.items() if tkt and tkt.get("state") != "sent"
               and time.time() - float(tkt.get("closed") or time.time()) > T.PAYLOAD_KEEP_S}
        if old:
            T.write_main(ctx, old, f"team: {len(old)} settled ticket(s) removed", queue=False)


def _worker_jobs(ctx):
    return {(j["team"].get("home"), j["team"].get("job")): j for j in T._team_jobs(ctx) if j["team"].get("role") == "worker"}


def _same(lb, tkt, ep):
    """a local copy IS this ticket's (its epoch, and - both known - the moment it was sent)"""
    return int(lb.get("epoch") or 0) == ep and (not lb.get("sent") or not tkt.get("sent") or lb.get("sent") == tkt.get("sent"))


def worker_duties(ctx, nodes, beats):
    """the videos sent TO this PC (call it under the git lock): a take-back marks the copy returned, a newer send of a copy never
    started returns the old one, a started copy whose project was deleted here goes back -> the tickets to receive (worker_after
    receives them without the lock)"""
    me, keys = ctx.node(), ctx.open_keys()
    if not keys:
        return []
    repo = G.Repo(ctx)
    todo = []
    with G.lock(ctx.home):
        mine = _worker_jobs(ctx)
        claims = repo.refs("team-claim/")
        # (nodes = the ones sealed with this PC's licence - today's or one before a renewal: the member's own other PC)
        others = {o: d for o, d in nodes.items() if o != me and d.get("state") == "active" and d.get("_k") is not None}
        paths = [p for o in others for p in repo.ls(f"jobs/{o}/")]
        tickets = _batch(repo, keys, "ticket", paths)
        good = [t for t in tickets.values() if t and t.get("to") == me and t.get("home") in others and t.get("v") == T.TEAM_V]
        results = _batch(repo, keys, "result", [result_path(me, t["home"], str(t.get("job"))) for t in good])
        cnames = [claim_ref(t["home"], str(t.get("job")), int(t.get("epoch") or 0)) for t in good]
        cnames += [claim_ref(h, k, loc["team"].get("epoch") or 0) for (h, k), loc in mine.items() if loc["team"].get("claimed")]
        cls = _claims_of(ctx, repo, [n for n in cnames if n in claims])
        for tkt in good:
            other, key, ep = tkt["home"], str(tkt.get("job")), int(tkt.get("epoch") or 0)
            d = others[other]
            loc = mine.get((other, key))
            lb = loc["team"] if loc else {}
            same = loc is not None and _same(lb, tkt, ep)
            cname = claim_ref(other, key, ep)
            cl = cls.get(cname)
            if tkt.get("state") == "back" or (cl and cl.get("role") == "home"):
                if same and loc.get("status") != "returned":
                    _mark_returned(loc, f"{d.get('label') or 'the other PC'} took it back")
                    _save(loc)
                continue
            if tkt.get("state") != "sent":
                continue
            if loc is None and cl and cl.get("role") == "worker" and cl.get("node") == me \
                    and not os.path.exists(os.path.join(ctx.proj, str(tkt.get("slug") or "?"))):
                # started here, then its project was deleted on this PC: it goes back (the claim moves to role giveback - the
                # home PC can take it back / send it again; never locked by a copy that is gone)
                oc, why, _ = repo.ref_ff(cname, claims.get(cname), _claim_doc(ctx, other, key, ep, "giveback"))
                if oc == G.OK:
                    _write_result(ctx, other, key, ep, "given_back", why="deleted")
                    T._log(ctx, f"{tkt.get('slug')}: started here but its project was deleted - given back")
                continue
            if loc is not None and not same and not lb.get("claimed") and loc.get("status") != "returned" \
                    and int(lb.get("epoch") or 0) < ep:
                # an older copy of it that never started: the home PC took it back and sent it again - the old one is returned
                # (receive moves it aside) instead of every new send failing "a video with the same name is already there"
                _mark_returned(loc, "a newer send of it came")
                _save(loc)
            res = results.get(result_path(me, other, key))
            if (res and int(res.get("epoch") or 0) >= ep) or cl or cname in claims:
                continue
            if same:                                           # unpacked before, its "got" never written (G2): write it now
                if not lb.get("claimed"):
                    _write_result(ctx, other, key, ep, "got")
                continue
            todo.append((tkt, d.get("label") or "your other PC"))
        if others and "team.json" in repo.ls(""):              # (the tree was readable) its results of tickets the home PC removed:
            have = {(t.get("home"), str(t.get("job"))) for t in tickets.values() if t}     # main stays small
            gone = {}
            for p in repo.ls(f"results/{me}/"):
                m = re.match(r"^([0-9a-f]{12})-(.+)\.json$", os.path.basename(p))
                if not m or m.group(1) not in others or (m.group(1), m.group(2)) in have:
                    continue
                res = G.unseal(keys, "result", repo.read(p) or b"") or {}
                loc = mine.get((m.group(1), m.group(2)))
                if res.get("state") in ("done", "given_back", "refused", "error") or loc is None \
                        or loc.get("status") in ("returned", "done") or not (loc.get("team") or {}).get("claimed"):
                    gone[p] = None                             # (also a "got" / "running" whose ticket is gone: never a stale one)
            if gone:
                T.write_main(ctx, gone, f"team: {len(gone)} old result(s) removed", queue=False)
        for (home, key), loc in mine.items():                 # a claim moved to role home (a take-back of a PC seen as gone)
            b = loc["team"]
            if loc.get("status") == "returned" or not b.get("claimed"):
                continue
            cl = cls.get(claim_ref(home, key, b.get("epoch") or 0)) or {}
            if cl.get("role") == "home":
                _mark_returned(loc, f"{b.get('home_label') or 'the other PC'} took it over")
                _save(loc)
    return todo


_UPD_SAID = {}


def worker_after(ctx, todo, copies="thread"):
    """new tickets received (the loop: one at a time in a team-recv thread; a console sync: all of them, here), a stalled start
    goes back, finished videos go to the drop folder. A PC the 48-hour update rule stops takes nothing in: the tickets wait in
    the team's repo (received once it updates) and its beat tells the other PC why"""
    if todo and T.update_stopped(ctx):
        if not _UPD_SAID.get(ctx.home):
            _UPD_SAID[ctx.home] = True
            T._log(ctx, f"the 48-hour update rule stops this PC: {len(todo)} video(s) sent to it wait until it updates")
        todo = []
    elif todo:
        _UPD_SAID.pop(ctx.home, None)
    for tkt, label in (todo if copies == "inline" else todo[:1]):
        _start_receive(ctx, tkt, label, inline=copies == "inline")
    _stall_check(ctx)
    if copies == "inline":
        copy_pending(ctx)
    else:
        _start_copies(ctx)


def _start_receive(ctx, tkt, label, inline=False):
    cur = _RECV.get(ctx.home)
    if cur is not None and cur.is_alive():
        return
    if inline:
        receive(ctx, tkt, label)
        return
    t = threading.Thread(target=receive, args=(ctx, tkt, label), daemon=True, name=f"team-recv-{tkt.get('job')}")
    _RECV[ctx.home] = t
    t.start()


def _stall_check(ctx):
    """a started (claimed) video that sat STALL_GIVEBACK_S before its footage step with nothing running goes back (its claim
    moves to role giveback - kept until home's cleanup: a second claim of the same epoch can never be made)"""
    if time.time() - _STALL_AT.get(ctx.home, 0) < min(600, T.STALL_GIVEBACK_S / 4):
        return
    _STALL_AT[ctx.home] = time.time()
    for j in T._team_jobs(ctx):
        b = j["team"]
        if b.get("role") != "worker" or not b.get("claimed") or j.get("status") in ("done", "returned", "error"):
            continue
        if footage_started(ctx, j["slug"], j):
            continue
        pd = _pdir(ctx, j["slug"])
        newest = max([os.path.getmtime(p) for p in (os.path.join(pd, f) for f in ("job.json", "plan.json", "progress.json"))
                      if os.path.exists(p)] or [0])
        if time.time() - newest < T.STALL_GIVEBACK_S:
            continue
        p = _procs(j["slug"])
        if p is None or p:
            continue
        repo = G.Repo(ctx)
        name = claim_ref(b["home"], b["job"], b["epoch"])
        try:
            with G.lock(ctx.home, wait=30):
                tip = repo.ref_tip(name)
                cl = _read_claim(ctx, repo, name) or {}
                if not tip or cl.get("role") != "worker" or cl.get("node") != ctx.node():
                    continue
                oc, why, _ = repo.ref_ff(name, tip, _claim_doc(ctx, b["home"], b["job"], b["epoch"], "giveback"))
                if oc != G.OK:
                    continue
                _write_result(ctx, b["home"], b["job"], b["epoch"], "given_back", why="stalled")
                _mark_returned(j, "stalled: nothing ran for 3 hours before its footage step")
                _save(j)
                T._log(ctx, f"{j['slug']}: started but stalled before its footage step - given back")
        except G.Busy:
            continue


# ------------------------------------------------------------------ receive (the worker)
def _refuse(ctx, tkt, why):
    _write_result(ctx, tkt["home"], tkt["job"], tkt["epoch"], "refused", why=why)
    T._log(ctx, f"refused {tkt.get('slug')}: {why}")


def _style_exists(ctx, sid):
    return sid in T.style_dirs(ctx) or os.path.isdir(os.path.join(ctx.root, "user_styles", sid))


def _rename_in(src, dst):
    for i in range(5):
        try:
            os.replace(src, dst)
            return
        except PermissionError:
            if i == 4:
                raise
            time.sleep(0.2 * (i + 1))


def _plain(v, depth=0):
    """a plain JSON value of a sane size (a received request never puts a huge value or an object tree into this PC's job.json)"""
    if v is None or isinstance(v, bool):
        return True
    if isinstance(v, (int, float)):
        return abs(v) < 1e12
    if isinstance(v, str):
        return len(v) <= 8000
    if depth < 2 and isinstance(v, list):
        return len(v) <= 20 and all(_plain(x, depth + 1) for x in v)
    if depth < 2 and isinstance(v, dict):
        return len(v) <= 20 and all(isinstance(k, str) and len(k) <= 60 and _plain(x, depth + 1) for k, x in v.items())
    return False


def _clean_opts(o):
    """a received request's options: only the keys a request has, each a plain value; its style an id (never markup)"""
    out = {k: o[k] for k in OPT_KEYS if isinstance(o, dict) and k in o and _plain(o[k])}
    if "style" in out and not (isinstance(out["style"], str) and re.fullmatch(r"[A-Za-z0-9_-]{1,60}", out["style"])):
        out.pop("style")
    return out


def _drop_payload_ref(ctx, pref):
    try:
        with G.lock(ctx.home):
            oc, _, refs = G.Repo(ctx).ls_remote(pref)
            if oc == G.OK and refs.get(pref):
                G.Repo(ctx).ref_delete(pref, refs[pref])
    except Exception as e:                                     # noqa: BLE001 - the home PC's cleanup removes it later
        T._log(ctx, f"payload {pref}: not deleted now ({e})")


def receive(ctx, tkt, home_label):
    """a ticket sent to this PC -> its project as an ordinary waiting request (the member's style first when this PC lacks it;
    the project staged in projects/.team-in-<job>/, job.json written last, then renamed in), result "got" (not when the copy was
    started meanwhile); refusals go back as "refused\""""
    key, ep, home, slug = str(tkt["job"]), int(tkt["epoch"]), tkt["home"], str(tkt.get("slug") or "")
    work = ctx.p(f"recv-{home}-{key}-e{ep}-{secrets.token_hex(4)}.git")
    stage = os.path.join(ctx.proj, f".team-in-{key}")
    pref = payload_ref(home, key, ep)
    try:
        if not SLUG_RE.match(slug) or ".." in slug or not JOB_ID_RE.match(key) or tkt.get("payload") != pref:
            return _refuse(ctx, tkt, "bad_path")
        try:
            free = shutil.disk_usage(ctx.proj if os.path.isdir(ctx.proj) else ctx.root).free / 1e9
        except OSError:
            free = 0
        if free < T.FREE_MIN_GB:
            return _refuse(ctx, tkt, "disk")
        files = tkt.get("files") or []
        sid = str((tkt.get("style") or {}).get("id") or "")
        if sid and not STYLE_ID_RE.match(sid):
            return _refuse(ctx, tkt, "bad_path")
        for f in files:
            p, n = str(f.get("path") or ""), str(f.get("name") or "")
            ok = PATH_RE.match(p) or (sid and p.startswith(f"user_styles/{sid}/") and style_rel_ok(p[len(f"user_styles/{sid}/"):]))
            if not ok or not NAME_RE.match(n) or not isinstance(f.get("size"), int) or not re.fullmatch(r"[0-9a-f]{64}",
                                                                                                            str(f.get("sha256"))):
                return _refuse(ctx, tkt, "bad_path")
        dest = os.path.join(ctx.proj, slug)
        old = _jl(os.path.join(dest, "job.json")) if os.path.isdir(dest) else None
        aside = None
        if os.path.isdir(dest):
            ob = (old or {}).get("team") if isinstance(old, dict) else None
            if isinstance(ob, dict) and ob.get("role") == "worker" and ob.get("job") == key and ob.get("home") == home:
                if _same(ob, tkt, ep):                         # unpacked before (its "got" or the payload delete never landed)
                    if not ob.get("claimed"):
                        _write_result(ctx, home, key, ep, "got")
                    _drop_payload_ref(ctx, pref)
                    return None
                if old.get("status") == "returned":
                    aside = os.path.join(ctx.proj, f".team-old-{slug}-e{int(ob.get('epoch') or 0)}")
                    n = 2
                    while os.path.exists(aside):
                        aside = os.path.join(ctx.proj, f".team-old-{slug}-e{int(ob.get('epoch') or 0)}-{n}")
                        n += 1
                else:
                    return _refuse(ctx, tkt, "slug_taken")
            else:
                return _refuse(ctx, tkt, "slug_taken")
        pr = G.Repo(ctx, gitdir=work)
        G.rmtree(work)
        pr.init()
        oc, why = pr.fetch(specs=[f"+refs/heads/{pref}:refs/remotes/origin/payload"], timeout=600)
        if oc != G.OK:
            if oc in (G.GONE,) or "couldn't find remote ref" in why:
                return _refuse(ctx, tkt, "no_payload")
            T._log(ctx, f"receive {slug}: no contact ({oc}: {why}) - tried again next time")
            return None
        got = {}
        for f in files:
            data = pr.read(f["name"], ref="refs/remotes/origin/payload")
            if data is None or len(data) != f["size"] or hashlib.sha256(data).hexdigest() != f["sha256"]:
                return _refuse(ctx, tkt, "bad_payload")
            got[f["path"]] = data
        sj = G.loads(got.get("job.json") or b"") or {}
        audio = sj.get("audio") if AUDIO_RE.match(str(sj.get("audio") or "")) else None
        if sid and not _style_exists(ctx, sid):               # the style FIRST: a project never arrives without the style it names
            sstage = os.path.join(ctx.root, "user_styles", f".team-in-{sid}")
            G.rmtree(sstage)
            for p, data in got.items():
                if p.startswith(f"user_styles/{sid}/"):
                    fp = os.path.join(sstage, *p[len(f"user_styles/{sid}/"):].split("/"))
                    os.makedirs(os.path.dirname(fp), exist_ok=True)
                    with open(fp, "wb") as fh:
                        fh.write(data)
            if os.path.isdir(sstage) and not _style_exists(ctx, sid):
                _rename_in(sstage, os.path.join(ctx.root, "user_styles", sid))
            G.rmtree(sstage)
        G.rmtree(stage)
        os.makedirs(stage)
        for p, data in got.items():
            if p == "job.json" or p.startswith("user_styles/"):
                continue
            if p == "words.json":
                w = G.loads(data) or {}
                w["audio"] = os.path.abspath(os.path.join(dest, audio)) if audio else ""
                data = (json.dumps(w, ensure_ascii=False) + "\n").encode("utf-8")
            fp = os.path.join(stage, *p.split("/"))
            os.makedirs(os.path.dirname(fp), exist_ok=True)
            with open(fp, "wb") as fh:
                fh.write(data)
        from app.status import ORDER, LABELS
        has_plan, has_words = "plan.json" in got, "words.json" in got
        upto = "plan" if has_plan else "transcribe" if has_words else "upload" if audio else None
        stages = {k: {"label": LABELS[k], "status": "pending", "pct": 0, "detail": ""} for k in ORDER}
        if upto:
            for k in ORDER[:ORDER.index(upto) + 1]:
                stages[k].update(status="done", pct=100)
        o = _clean_opts(sj.get("options") or {})
        o["runner"] = "claude"
        jid = str(sj.get("id") or "")
        created = sj.get("created")
        secs = sj.get("audio_seconds")
        job = {"id": jid if JOB_ID_RE.match(jid) else key, "slug": slug,
               "title": str(sj.get("title") or slug)[:300],
               "created": created if isinstance(created, (int, float)) and not isinstance(created, bool) else time.time(),
               "status": "waiting", "stage": upto or "upload", "options": o, "audio": audio,
               "audio_seconds": secs if isinstance(secs, (int, float)) and not isinstance(secs, bool) else None, "stages": stages,
               "team": {"role": "worker", "job": key, "epoch": ep, "home": home, "home_label": home_label, "got_at": time.time(),
                        "claimed": False, "state": "got", "graphics": tkt.get("graphics"), "sent": tkt.get("sent")}}
        T._jsave(os.path.join(stage, "job.json"), job)       # written LAST: a half-staged folder never looks like a request
        if aside:
            _rename_in(dest, aside)
        _rename_in(stage, dest)
        cur = _jl(os.path.join(dest, "job.json")) or {}
        if not ((cur.get("team") or {}).get("claimed")):      # (a start right after the rename already wrote "running")
            _write_result(ctx, home, key, ep, "got")
        _drop_payload_ref(ctx, pref)
        T._log(ctx, f"received {slug} from {home_label} ({key} e{ep})")
        return True
    except Exception as e:                                     # noqa: BLE001 - tried again on the next sync
        T._log(ctx, f"receive {slug}: {type(e).__name__}: {e}")
        return None
    finally:
        G.rmtree(work)
        G.rmtree(stage)


def leftovers(ctx, min_age=1800):
    """a receive / send cut off (the studio stopped): its staging folder and throwaway repo go - the next sync receives it again
    (only ones older than min_age: never those of a send or receive another process runs right now)"""
    for d in (glob.glob(os.path.join(ctx.proj, ".team-in-*")) + glob.glob(ctx.p("recv-*.git")) + glob.glob(ctx.p("send-*.git"))):
        try:
            if time.time() - os.path.getmtime(d) < min_age:
                continue
        except OSError:
            continue
        G.rmtree(d)


# ------------------------------------------------------------------ the drop folder (the finished MP4 + its texts, worker side)
_COPY = {}


def _start_copies(ctx):
    cur = _COPY.get(ctx.home)
    if cur is not None and cur.is_alive():
        return
    if not any(j["team"].get("copy") == "pending" for j in T._team_jobs(ctx)):
        return
    t = threading.Thread(target=copy_pending, args=(ctx,), daemon=True, name="team-copy")
    _COPY[ctx.home] = t
    t.start()


def _copy_file(src, dst):
    part = dst + ".part"
    for i in range(5):
        try:
            shutil.copyfile(src, part)
            os.replace(part, dst)
            return
        except PermissionError:                                 # a sync client (OneDrive / Drive) holds it a moment
            if i == 4:
                raise
            time.sleep(1.0 * (i + 1))


def _copy_err(e):
    """a failed drop copy -> a code the other PC's card words (full / denied / missing / error)"""
    n = getattr(e, "errno", None)
    return ("full" if n in (errno.ENOSPC, getattr(errno, "EDQUOT", -1)) else "denied" if n in (errno.EACCES, errno.EPERM) else
            "missing" if n == errno.ENOENT else "error")


def copy_pending(ctx):
    """each finished video sent from the other PC: its MP4 (+ CREDITS.md, CHAPTERS.txt, DESCRIPTION.txt) into
    <drop>/YTA Team/<slug>/ - one at a time - then its result names the copy (a failed copy: its result says why, so the other
    PC's card can say where the video is instead)"""
    drop = T._local(ctx)["drop"]
    for j in T._team_jobs(ctx):
        b = j["team"]
        if b.get("role") != "worker" or b.get("copy") != "pending" or j.get("status") != "done":
            continue
        if not drop or not os.path.isdir(drop):
            continue
        slug = j["slug"]
        src, vname = _video_paths(ctx, j.get("video"))
        src = b.get("video_local") or src
        vname = b.get("video_name") or vname
        name = os.path.basename(src) if VIDEO_NAME_RE.match(os.path.basename(src)) else f"{slug}.mp4"
        dst_dir = os.path.join(drop, "YTA Team", slug)
        try:
            os.makedirs(dst_dir, exist_ok=True)
            _copy_file(src, os.path.join(dst_dir, name))
            pd = _pdir(ctx, slug)
            for f in (os.path.join(pd, "CREDITS.md"), os.path.join(pd, "out", "CHAPTERS.txt"), os.path.join(pd, "DESCRIPTION.txt")):
                if os.path.isfile(f) and _size(f) <= 256 * 1024:
                    _copy_file(f, os.path.join(dst_dir, os.path.basename(f)))
            b["copy"] = "done"
            _save(j)
            _write_result(ctx, b["home"], b["job"], b["epoch"], "done", video=vname, size=_size(src),
                          drop=f"YTA Team/{slug}/{name}")
            T._log(ctx, f"{slug}: copied to the drop folder")
        except OSError as e:
            code = _copy_err(e)
            b["copy"] = f"failed: {code}"
            _save(j)
            _write_result(ctx, b["home"], b["job"], b["epoch"], "done", video=vname, size=_size(src), drop=None,
                          drop_error=code)
            T._log(ctx, f"{slug}: drop copy failed ({e})")
