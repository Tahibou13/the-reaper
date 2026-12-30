"""Animation Builder - the page's API selftest (WP5 of research/animation_builder/DESIGN.md 9.3: app/animbuilder_api.py + its blueprint
in app/server.py). The REAL studio app (app.server) through Flask's test client, Origin: http://localhost on POST / DELETE. No network
(socket connect patched to raise), no render, no real background job (the index job's Popen and the reel job's spawn are recorded,
never run), no member data: every file goes to a temp folder (YTA_ANIMBUILDER_DIR, YTA_ANIMBUILDER_PROJ, YTA_ANIMBUILDER_PUBLIC,
YTA_AUTOPILOT_DIR, user_styles.DIR, jobs.PROJ); every style / video / animation name in the fixtures is MADE UP (zz_apitest_* / "ZZ
..."), only real shipped catalog / pack templates are read. The real user_styles/ listing is compared before / after (the worktree's
user_styles is a junction to the owner's real styles).

  .venv\\Scripts\\python.exe tools\\animbuilder_api_selftest.py        -> "ALL OK (N checks)" as the last line   (AB_STOP=1: stop at the first)

  (1) GET with only public.json -> the full Catalog + building: true + the index job started (its Popen recorded: detached, low
      priority, the test's folders); a second GET does not start a second job; the crash guard and a live job's lock start none; /status;
      POST /index (force); with an index.json fixture -> the merged shapes A / V / S / P / B, limits {min 1, max 24}, nothing listed that
      is no animation, a fresh index starts no job; the GET path imports no studio.motion / styles / plan_* (sys.modules, a clean process)
  (2) POST /mine (add / hide / unhide / remove, bad keys), POST /draft (round trip, filtered keys, null clears, bad bodies)
  (3) POST /live -> url; its index.html 200 with vendor/hfrt.js + vendor/gsap.min.js and no CDN link; fonts/<f>, media/<f> (stock),
      vendor/*.js, play.html and /player.js 200; ../, other names, other folders 404; the live codes
  (4) /thumb: e_ / p_ / v_ names made on demand, then cached (no second ffmpeg), max-age a year; a broken source -> the neutral still
      (short cache); an unknown or bad name 404
  (5) /vwin: 206 with <= 2 MiB slices and a correct Content-Range (no Range, S-E, S-, -N, past the end 416), the file closed before the
      answer (os.replace on it works while the answer is still open), unknown eid / a fresh render lock / a changed file 404 (and the
      card falls back to its reel window); /clip 200 + Range, bad names 404
  (6) POST /save codes (HTTP status per code) + OK -> /api/styles lists it (YOUR STYLE); GET /style; rename; DELETE in_use / builder
      (moved to removed/) / non-builder (404, folder kept); POST /style/<id>/reel -> queued
  (7) GET re-queues a "rendering" style whose job pid is dead (and starts nothing while a live reel job holds its lock)
  (8) the studio's guards (another web site / host: 403), the blueprint is registered; a 300-animation index answers fast; the
      first open (no index.json, the shipped public.json) builds styles_view() once a GET, not once a card (review)
"""
import contextlib, glob, hashlib, io, json, os, re, shutil, socket, subprocess, sys, tempfile, time, types

sys.dont_write_bytecode = True                         # never a .pyc next to a real member style (user_styles is a junction)
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
os.chdir(ROOT)
PY = sys.executable
TMP = tempfile.mkdtemp(prefix="abapitest_")
import atexit                                          # noqa: E402
atexit.register(shutil.rmtree, TMP, True)              # removed even when a check raises
AB_DIR, PROJ, PUB = os.path.join(TMP, "ab"), os.path.join(TMP, "projects"), os.path.join(TMP, "public.json")
for k, v in {"YTA_ANIMBUILDER_DIR": AB_DIR, "YTA_ANIMBUILDER_PROJ": PROJ, "YTA_ANIMBUILDER_PUBLIC": PUB,
             "YTA_AUTOPILOT_DIR": os.path.join(TMP, "autopilot"), "YTA_NO_AUTOPILOT": "1", "PYTHONDONTWRITEBYTECODE": "1",
             "PYTHONIOENCODING": "utf-8"}.items():
    os.environ[k] = v
os.environ.pop("YTA_AB_NOSCOPE", None)
for d in ("ab", "projects", "autopilot", "user_styles"):
    os.makedirs(os.path.join(TMP, d))
REAL_US = os.path.join(ROOT, "user_styles")


def snap():
    """the real user_styles listing (paths only: the owner's studio may touch a file's time while this runs)"""
    out = set()
    for d, ds, fs in os.walk(REAL_US):
        for x in ds + fs:
            out.add(os.path.relpath(os.path.join(d, x), REAL_US))
    return out


BEFORE = snap() if os.path.isdir(REAL_US) else set()


def _no_net(*a, **k):
    raise OSError("animbuilder api selftest: no network")


socket.socket.connect = _no_net
socket.socket.connect_ex = _no_net
socket.create_connection = _no_net

N = {"ok": 0, "bad": 0}
FAILS = []
STOP = os.environ.get("AB_STOP") == "1"


def ok(cond, what):
    N["ok" if cond else "bad"] += 1
    if not cond:
        FAILS.append(what)
    print(("  ok   " if cond else "  FAIL ") + what)
    if not cond and STOP:
        raise SystemExit(f"FAILED: {what}")


def w(p, data):
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "w", encoding="utf-8") as fh:
        fh.write(data if isinstance(data, str) else json.dumps(data, indent=1))


def jread(p):
    with open(p, encoding="utf-8") as fh:
        return json.load(fh)


def ff(*a):
    subprocess.run(["ffmpeg", "-v", "error", "-y", *a], check=True, capture_output=True)


def sha(s):
    return hashlib.sha1(s.encode()).hexdigest()[:12]


def quiet(fn, *a, **k):
    with contextlib.redirect_stdout(io.StringIO()):
        return fn(*a, **k)


# ================================================================================================ the studio + fixtures (made up)
from studio import user_styles as U                    # noqa: E402  (isolation BEFORE studio.motion registers any style)
U.DIR = os.path.join(TMP, "user_styles")
from app import jobs                                   # noqa: E402
jobs.PROJ = PROJ
t_imp = time.time()
with contextlib.redirect_stdout(io.StringIO()):
    from app import server                             # noqa: E402  (the real studio app: its guards, its /api/styles)
    from studio import motion as M                     # noqa: E402  (for the fixture records only - the GET path never needs it)
from studio import animbuilder as AB, animindex as AI, animkinds as K, animbuilder_rt as RT   # noqa: E402
from app import animbuilder_api as API                 # noqa: E402
print(f"temp folder {TMP} (studio imported in {time.time() - t_imp:.1f} s)")
ok(os.path.normcase(AI.DIR) == os.path.normcase(AB_DIR) and os.path.normcase(AB.DIR) == os.path.normcase(AB_DIR)
   and os.path.normcase(AI.PUBLIC) == os.path.normcase(PUB) and os.path.normcase(AI.PROJ) == os.path.normcase(PROJ),
   "the modules follow YTA_ANIMBUILDER_DIR / _PUBLIC / _PROJ (temp folders)")
c = server.app.test_client()
H = {"Origin": "http://localhost"}

POPENS = []                                            # the index job's Popen calls (never run)
_REAL_POPEN = subprocess.Popen


class FakeJob:
    returncode = None
    pid = 0

    def poll(self):
        return None


def popen(cmd, *a, **k):
    """animindex's Popen during a request: the index job is recorded, never started; anything else (a poster's ffmpeg) runs"""
    if "studio.animindex" in list(cmd) and "index" in list(cmd):
        POPENS.append((list(cmd), k))
        return FakeJob()
    return _REAL_POPEN(cmd, *a, **k)


SHIM = types.SimpleNamespace(Popen=popen, DEVNULL=subprocess.DEVNULL, STDOUT=subprocess.STDOUT, PIPE=subprocess.PIPE,
                             run=subprocess.run, TimeoutExpired=subprocess.TimeoutExpired)


@contextlib.contextmanager
def no_jobs():
    """animindex starts no real process meanwhile (its spawn() runs, its Popen is recorded)"""
    real = AI.subprocess
    AI.subprocess = SHIM
    try:
        yield
    finally:
        AI.subprocess = real


def _done(r):
    """the answer read and closed: Werkzeug's test client keeps a sent file open until close() (the real server closes it after
    sending) - an open one would also stop the temp folder's removal on Windows"""
    r.get_data()
    r.close()
    return r


def get(url, **k):
    with no_jobs():
        return _done(c.get(url, **k))


def post(url, body=None, **k):
    k.setdefault("headers", H)
    with no_jobs():
        return _done(c.post(url, json=body, **k))


REELS = []
_real_spawn_reel = AB._spawn_reel
AB._spawn_reel = lambda: REELS.append(time.time()) or True      # the detached reel job is never started for real here


def overview():
    r = get("/api/animbuilder")
    return r, (r.get_json() or {})


def by_key(j):
    return {a["key"]: a for a in j.get("animations") or []}


# the stock footage (the live page / Save samples), made quickly once
st_dir = os.path.join(AB_DIR, "stock")
os.makedirs(st_dir)
for n_, col in (("clip_a", "0x1d3557"), ("clip_b", "0x3a2a1c")):
    ff("-f", "lavfi", "-i", f"color=c={col}:s=1920x1080:d=8:r=30", "-c:v", "libx264", "-preset", "ultrafast", "-pix_fmt", "yuv420p", "-g", "30",
       os.path.join(st_dir, n_ + ".mp4"))
    ff("-ss", "1", "-i", os.path.join(st_dir, n_ + ".mp4"), "-frames:v", "1", os.path.join(st_dir, n_.replace("clip", "still") + ".jpg"))
ok(all(os.path.getsize(p) > 1000 for p in RT.stock().values()), "sample footage ready (temp stock/)")

# made-up finished videos: A big (> 2 MiB, the chunk route), B small, C not a video at all (a broken poster source)
VA, VB, VC, VM = "zz_apitest_video_a", "zz_apitest_video_b", "zz_apitest_video_c", "zz_apitest_making"
FA = os.path.join(PROJ, VA, "out", VA + "_sd.mp4")
FB = os.path.join(PROJ, VB, "out", VB + "_sd.mp4")
FC = os.path.join(PROJ, VC, "out", VC + "_sd.mp4")
for f in (FA, FB, FC):
    os.makedirs(os.path.dirname(f), exist_ok=True)
ff("-f", "lavfi", "-i", "testsrc2=s=640x360:r=25:d=6", "-vf", "noise=alls=18:allf=t", "-c:v", "libx264", "-preset", "ultrafast", "-crf", "24",
   "-pix_fmt", "yuv420p", "-g", "25", "-movflags", "+faststart", FA)
ff("-f", "lavfi", "-i", "testsrc2=s=320x180:r=25:d=4", "-c:v", "libx264", "-preset", "ultrafast", "-crf", "30", "-pix_fmt", "yuv420p",
   "-movflags", "+faststart", FB)
w(FC, "zz not a video")
SIZE_A = os.path.getsize(FA)
ok(SIZE_A > 2 * 2 ** 20 + 4096, f"the big made-up video is {SIZE_A / 2 ** 20:.1f} MiB (> one 2 MiB slice)")


def stat3(p):
    st = os.stat(p)
    return st.st_size, round(st.st_mtime, 3)


# ---------------------------------------------------------------- public.json (real shipped templates + one made-up style)
def prec(style, fn, win=None, args=None):
    """a public.json record of a real template (the fields publish() writes)"""
    f = getattr(M, fn)
    th = "" if style == "classic" else style
    return {"fn": fn, "style": style, "mod": K.mod_of(f), "bundle": K.bundle(th, f), "inline": K.inline(th, f), "win": win,
            "poster_t": (win[0] + 1.0) if win else None, "args": args, "layout": K.layout(f), "kind": K.kind(f), "tags": K.tags(f),
            "name": K.name(f), "desc": K.desc(f), "params": K.params(f), "pics": K.pics(f), "keep_name": fn in K.KEEP_NAME,
            "wraps": K.wraps(f)}


KEY_FT, KEY_FK, KEY_GC, KEY_IC, KEY_LT = ("flighttest:ft_bignum", "flighttest:ft_kicker", "gta_countdown:gta_countdown_count",
                                          "insolite:item_card", "classic:lower_third")
KEY_OLD = "zz_apitest_pub:zz_apitest_old"
PUBLIC = {"v": 1, "probe_v": 1, "made": "2026-11-08", "app": "zz",
          "styles": {"flighttest": {"name": "Flight Test", "src": "catalog", "reel": "app/static/styles/flighttest.mp4", "reel_s": 78.5,
                                    "poster": "app/static/styles/flighttest.jpg", "verified": True, "look": True,
                                    "palette": {"accent": "#E6D82E", "accent2": None, "light": "#FFFFFF", "dark": "#0B0F14"}},
                     "gta_countdown": {"name": "Sunset Countdown", "src": "pack", "reel": "library/style_pack/gta_countdown/preview.mp4",
                                       "reel_s": 24.9, "poster": "library/style_pack/gta_countdown/poster.jpg", "verified": True,
                                       "palette": {"accent": "#FF7A45", "accent2": "#3DF2C4", "light": None, "dark": "#081036"}},
                     "insolite": {"name": "Top List", "src": "catalog", "reel": None, "poster": "app/static/styles/insolite.jpg",
                                  "verified": False, "palette": {"accent": "#FFD23F"}},
                     "classic": {"name": "Classic", "src": "classic", "reel": None, "poster": None, "verified": False, "palette": {}},
                     "zz_apitest_pub": {"name": "ZZ Apitest Pub", "src": "catalog", "reel": None, "poster": None, "palette": {}}},
          "animations": {KEY_FT: prec("flighttest", "ft_bignum", [28.5, 32.5], {"value": "20K", "text": "FT/MIN DESCENT"}),
                         KEY_FK: prec("flighttest", "ft_kicker", [5.0, 8.0], {"text": "MAY 17 · ZZ FIELD"}),
                         KEY_GC: prec("gta_countdown", "gta_countdown_count", [2.0, 5.0], {"n": 12, "word": "changes"}),
                         KEY_IC: prec("insolite", "item_card", None, {"caption": "ZZ thing", "rank": 3}),
                         KEY_LT: prec("classic", "lower_third", None, {"kicker": "ZZ REPORT", "text": "ZZ town"}),
                         KEY_OLD: {"fn": "zz_apitest_old", "style": "zz_apitest_pub", "mod": "studio.motion_zz_apitest", "bundle": ["zz_apitest_pub"],
                                   "inline": "zz_apitest_pub", "win": None, "poster_t": None, "args": None, "layout": "over", "kind": "labels",
                                   "tags": ["label"], "name": "ZZ old label", "desc": "A made-up label", "params": [{"n": "text", "req": True}],
                                   "pics": False, "keep_name": False, "wraps": None}}}
w(PUB, PUBLIC)
A_KEYS = {"key", "fn", "name", "desc", "style", "style_name", "src", "from", "kind", "layout", "tags", "params", "pics", "keep_name", "wraps",
          "variants", "uses", "videos", "poster", "poster_ph", "clip", "vwin", "win", "examples", "ok", "why"}
THUMB_RX = re.compile(r"^/api/animbuilder/thumb/(?:[pev]_[0-9a-f]{12}|neutral)\.jpg$")

# ================================================================================================ (1) the GET: public only
print("(1) GET /api/animbuilder with only public.json")
ok("animbuilder" in server.app.blueprints and any(r.rule == "/api/animbuilder" for r in server.app.url_map.iter_rules()),
   "app/server.py registers the animbuilder blueprint")
POPENS.clear()
t = time.time()
r, j = overview()
dt = time.time() - t
ok(r.status_code == 200 and j.get("ok") is True and r.headers.get("Cache-Control") == "no-store", f"200, ok, no-store ({dt:.2f} s)")
an = by_key(j)
ok(set(an) == set(PUBLIC["animations"]), f"the full Catalog from public.json at once ({len(an)} of {len(PUBLIC['animations'])})")
ok(all(A_KEYS <= set(a) for a in an.values()) and all(isinstance(a["videos"], list) and isinstance(a["examples"], list) for a in an.values()),
   "every animation has the A shape (videos / examples as lists)")
ok(j.get("building") is True and (j.get("progress") or {}).get("running") is True, f"building: true + a running progress {j.get('progress')}")
ok(len(POPENS) == 1, f"the index job was started once (its Popen recorded): {len(POPENS)}")
cmd, kw = POPENS[0] if POPENS else ([], {})
core = cmd[3:] if cmd[:1] == ["nice"] else cmd
ok(core[1:6] == ["-u", "-m", "studio.animindex", "index", "--bg"] and "--styles" in core and os.path.normcase(core[core.index("--styles") + 1])
   == os.path.normcase(U.DIR), f"... python -m studio.animindex index --bg --styles <the test's user_styles>: {core[1:]}")
env = kw.get("env") or {}
ok(os.path.normcase(env.get("YTA_ANIMBUILDER_DIR", "")) == os.path.normcase(AB_DIR) and os.path.normcase(env.get("YTA_ANIMBUILDER_PUBLIC", ""))
   == os.path.normcase(PUB) and "_YTA_LICENSE_OK" not in env, "... with the test's folders, never an inherited licence OK")
ok((kw.get("creationflags") == 0x08000000 | 0x00004000) if os.name == "nt" else (cmd[:3] == ["nice", "-n", "10"] and kw.get("start_new_session")),
   "... detached at low priority (Windows CREATE_NO_WINDOW | BELOW_NORMAL, macOS nice 10 + its own session)")
ft, fk, gc, lt = an.get(KEY_FT, {}), an.get(KEY_FK, {}), an.get(KEY_GC, {}), an.get(KEY_LT, {})
ok(ft.get("win") == {"url": "/static/styles/flighttest.mp4", "a": 28.5, "b": 32.5} and gc.get("win") == {"url": "/user_styles/gta_countdown/preview.mp4",
   "a": 2.0, "b": 5.0}, f"reel windows as URLs ready to play: {ft.get('win')} / {gc.get('win')}")
ok(THUMB_RX.match(ft.get("poster") or "") and ft["poster"].startswith("/api/animbuilder/thumb/p_") and ft.get("poster_ph") == "/static/styles/flighttest.jpg"
   and gc.get("poster_ph") == "/user_styles/gta_countdown/poster.jpg", f"poster (p_ window still) + poster_ph (the style's still): {ft.get('poster')}")
ok(lt.get("win") is None and lt.get("poster") is None and lt.get("poster_ph") == "/api/animbuilder/thumb/neutral.jpg" and lt.get("clip") is None
   and lt.get("vwin") is None, "an animation with no window: no hover, the neutral still at once")
ok(all(a["from"] == [] and a["uses"] == 0 and a["ok"] is True for a in an.values()) and ft.get("kind") == "numbers" and ft.get("layout") == "full"
   and fk.get("layout") == "over", "public-only: nothing in My animations yet; kinds / layouts from public.json")
order = [a["key"] for a in j["animations"] if a["style"] == "flighttest"]
ok(order == [KEY_FK, KEY_FT], f"within a style the list follows its reel (window start), not A-Z: {order}")
ok(j.get("videos") == [] and j.get("built") == [] and j.get("mine") == {"added": {}, "hidden": {}} and j.get("draft") is None
   and j.get("limits") == {"min": 1, "max": 24}, "no videos / built styles / mine / draft yet; limits {min 1, max 24}")
S0 = {s["id"]: s for s in j.get("styles") or []}
ok(set(S0) == set(PUBLIC["styles"]) and all({"id", "name", "src", "user", "n", "palette", "look"} <= set(s) for s in S0.values())
   and S0["flighttest"]["palette"]["accent"] == "#E6D82E" and S0["flighttest"]["look"] is True, "styles: the S shape from public.json")
P0 = {p["id"]: p for p in j.get("presets") or []}
ok({"original", "gta6", "neon", "gold", "red", "teal"} <= set(P0) and P0["gta6"]["accent"] == "#FF4D6D" and P0.get("like:flighttest", {}).get("accent")
   == "#E6D82E", "presets: the fixed ones + like:<style> from the palettes")
POPENS.clear()
r2, j2 = overview()
ok(r2.status_code == 200 and j2.get("building") is True and not POPENS, "a second GET a moment later starts no second job (still building)")
rs = get("/api/animbuilder/status")
js_ = rs.get_json() or {}
ok(rs.status_code == 200 and js_.get("building") is True and (js_.get("progress") or {}).get("running") is True and js_.get("built") == []
   and not POPENS, f"GET /status: {{building, progress, built}} (starts nothing): {js_}")
ri = post("/api/animbuilder/index", {})
ok(ri.status_code == 200 and ri.get_json() == {"ok": True, "running": True} and not POPENS, "POST /index while one is starting: running, no second job")
ri = post("/api/animbuilder/index", {"force": True})
ok(ri.status_code == 200 and ri.get_json().get("running") is True and len(POPENS) == 1 and "--force" in POPENS[0][0], "POST /index {force}: a forced job")
API._SP["t"] = 0.0
POPENS.clear()
w(os.path.join(AB_DIR, ".index.last"), {"fingerprint": AI.fingerprint(), "t": time.time(), "rc": 1})
r3, j3 = overview()
ok(j3.get("building") is False and not POPENS and len(j3.get("animations") or []) == len(PUBLIC["animations"]),
   "no crash loop: a failed run of the same fingerprint a minute ago -> no new job, the Catalog still shows")
os.remove(os.path.join(AB_DIR, ".index.last"))
sleeper = subprocess.Popen([PY, "-c", "import time; time.sleep(120)"])
w(os.path.join(AB_DIR, ".index.lock"), {"pid": sleeper.pid, "started": time.time()})
r4, j4 = overview()
ok(j4.get("building") is True and not POPENS and (j4.get("progress") or {}).get("running") is True, "a live index job (its lock) -> building, no second job")
sleeper.kill()
sleeper.wait()
os.remove(os.path.join(AB_DIR, ".index.lock"))
API._SP["t"] = time.time() - API.SPAWN_GRACE - 1        # a job this studio started a while ago that never wrote an index (died at its start)
r5, j5 = overview()
ok(j5.get("building") is False and not POPENS and len(j5.get("animations") or []) == len(PUBLIC["animations"]),
   "a job that died at its start: not started again for 10 min (no spawn loop), the Catalog still shows")
API._SP["t"] = time.time() - API.RETRY_S - 1
r5, j5 = overview()
ok(j5.get("building") is True and len(POPENS) == 1, "... 10 min later it is tried again")
API._SP["t"] = 0.0
POPENS.clear()

# ---------------------------------------------------------------- (1b) the merged shapes from an index.json
print("(1b) GET with an index.json fixture: the merged shapes")
EA = {"e1": "e_" + sha("zz e1"), "e2": "e_" + sha("zz e2"), "e3": "e_" + sha("zz e3"), "e4": "e_" + sha("zz e4")}
sa, sb, sc = stat3(FA), stat3(FB), stat3(FC)
os.makedirs(os.path.join(AB_DIR, "clips"))
shutil.copy(FB, os.path.join(AB_DIR, "clips", EA["e1"] + ".mp4"))


def ex(eid, slug, f, st_, shot, a, b, clip=None, older=False, score=5):
    return {"id": eid, "slug": slug, "title": "ZZ " + slug.split("_")[-1].upper() + " video", "shot": shot, "a": a, "b": b, "poster_t": round(a + 0.5, 2),
            "file": f.replace("\\", "/"), "size": st_[0], "mtime": st_[1], "clip": clip, "params": {"value": 6000}, "score": score,
            "older_look": older}


IDX = {"v": 1, "probe_v": 1, "built": time.time(), "fingerprint": "zz", "parts": {},
       "progress": {"running": False, "phase": "done", "done": 3, "total": 3, "what": ""}, "animations": {}, "videos": {}, "styles": {}}
for k_, a_ in PUBLIC["animations"].items():
    A_ = AI._from_public(k_, a_, PUBLIC)
    if A_.get("win"):
        A_["win"]["poster"] = AI._pname(A_["win"])
    IDX["animations"][k_] = A_
IDX["animations"][KEY_OLD].update(ok=False, why="source_gone")                       # a catalog style gone, not in My animations
IDX["animations"][KEY_FT].update({"from": ["video"], "uses": 3, "videos": {VA: 2, VB: 1}, "variants": {"pos": ["bl", "tl"]},
                                  "examples": [ex(EA["e1"], VA, FA, sa, 3, 1.0, 3.5, clip=f"clips/{EA['e1']}.mp4", score=7),
                                               ex(EA["e3"], VB, FB, sb, 2, 0.5, 2.5, score=5),
                                               ex(EA["e2"], VA, FA, sa, 5, 4.0, 4.8, older=True, score=2)]})
KEY_ML, KEY_GONE, KEY_NP, KEY_TWO = ("zz_apitest_m:zz_apitest_m_label", "zz_apitest_gone:zz_apitest_gone_tag", "zz_apitest_v:zz_apitest_helper",
                                     "zz_apitest_two:item_card")
P_ML = "p_" + sha("zz member window")
IDX["animations"][KEY_ML] = {"key": KEY_ML, "fn": "zz_apitest_m_label", "style": "zz_apitest_m", "style_name": "ZZ Apitest Member",
                             "mod": "user:zz_apitest_m", "bundle": ["zz_apitest_m"], "inline": "zz_apitest_m", "src": "mystyle", "from": ["style"],
                             "name": "ZZ red label", "desc": "A made-up label on the footage", "kind": "labels", "layout": "over", "tags": ["label"],
                             "params": [{"n": "text", "req": True}], "pics": False, "keep_name": False, "wraps": None, "uses": 0, "videos": {},
                             "variants": {}, "examples": [], "sample": {"text": "ZZ"}, "args": None, "ok": True, "why": None,
                             "win": {"file": "user_styles/zz_apitest_m/preview.mp4", "a": 1.0, "b": 3.5, "poster_t": 2.0, "how": "devices",
                                     "poster": P_ML}}
IDX["animations"][KEY_GONE] = {"key": KEY_GONE, "fn": "zz_apitest_gone_tag", "style": "zz_apitest_gone", "style_name": "ZZ Gone", "mod": None,
                               "bundle": [], "inline": None, "src": "mystyle", "from": ["video"], "name": "ZZ gone tag", "desc": "", "kind": "other",
                               "layout": "over", "tags": [], "params": [], "pics": False, "keep_name": False, "wraps": None, "uses": 1,
                               "videos": {VC: 1}, "variants": {}, "examples": [ex(EA["e4"], VC, FC, sc, 1, 0.5, 2.5)], "win": None,
                               "sample": None, "args": None, "ok": False, "why": "source_gone"}
IDX["animations"][KEY_NP] = dict(IDX["animations"][KEY_GONE], key=KEY_NP, fn="zz_apitest_helper", style="zz_apitest_v", name="ZZ helper",
                                 examples=[], why="not_pickable")                       # a shot helper that is no animation
IDX["animations"][KEY_TWO] = dict(IDX["animations"][KEY_IC], key=KEY_TWO, style="zz_apitest_two", style_name="ZZ Apitest Two")
for slug, f, st_, title in ((VA, FA, sa, "ZZ A video"), (VB, FB, sb, "ZZ B video"), (VC, FC, sc, "ZZ C video")):
    v = {"title": title, "status": "done", "date": st_[1], "file": f.replace("\\", "/"), "size": st_[0], "mtime": st_[1], "frames": 150, "parts": 1,
         "timing": "ceil", "n": 4, "poster_t": 0.6, "style": "flighttest", "keys": 2}
    v["poster"] = AI._vname(v)
    IDX["videos"][slug] = v
IDX["videos"][VM] = {"title": "ZZ in the making", "status": "making", "date": time.time() + 60, "file": None, "size": None, "mtime": None,
                     "n": 3, "keys": 1, "poster_t": None, "style": "gta_countdown", "poster": None}
IDX["styles"] = {sid: {"name": s["name"], "src": s["src"], "user": False, "how": "public", "palette": s.get("palette") or {}, "look": bool(s.get("look")),
                       "poster": s.get("poster"), "theme": sid, "n": 1} for sid, s in PUBLIC["styles"].items()}
IDX["styles"]["zz_apitest_m"] = {"name": "ZZ Apitest Member", "src": "mystyle", "user": True, "how": "devices", "look": False, "n": 1,
                                 "palette": {"accent": "#3366FF", "accent2": None, "light": None, "dark": "#0A0A14"}, "poster": None}
w(os.path.join(U.DIR, "zz_apitest_m", "request.json"), {"id": "zz_apitest_m", "name": "ZZ Apitest Member", "status": "ready", "created": time.time()})
FAKE_B = "ab_zz_apitest_fake"                          # a builder style's request.json (no theme.py: the row only reads request.json)
w(os.path.join(U.DIR, FAKE_B, "request.json"),
  {"id": FAKE_B, "name": "ZZ Apitest Fake", "status": "ready", "created": time.time() - 100,
   "anim_builder": {"v": 1, "version": 1, "made": time.time() - 100, "picks": [{"key": KEY_FT, "fn": "ft_bignum", "w": FAKE_B + "_ft_bignum",
                                                                                 "mod": "studio.motion_flighttest", "layout": "full", "label": "ZZ huge"}],
                    "colors": {"preset": "gta6", "accent": "#FF4D6D"}},
   "anim_reel": {"state": "done", "detail": "", "pid": None, "t": 0}, "anim_swatches": {"accent": "#FF4D6D", "accent2": "#3DF2C4",
                                                                                       "light": "#FFF3D6", "dark": "#081036"}})
IDX["fingerprint"] = AI.fingerprint()                  # a FRESH index: no job
w(os.path.join(AB_DIR, "index.json"), IDX)
POPENS.clear()
API._SP["t"] = 0.0
r, j = overview()
an = by_key(j)
ok(r.status_code == 200 and j.get("building") is False and not POPENS and (j.get("progress") or {}).get("phase") == "done",
   "a fresh index.json (its fingerprint = this PC's): no job, building false, its progress")
ok(KEY_OLD not in an and KEY_NP not in an and KEY_GONE in an and an[KEY_GONE]["ok"] is False and an[KEY_GONE]["why"] == "source_gone",
   "left out: a gone catalog animation nobody uses + a function that is no animation; a gone one from a video stays (its badge)")
ok(all(A_KEYS <= set(a) for a in an.values()), "every record has the A shape")
ft = an.get(KEY_FT, {})
ok(ft.get("from") == ["video"] and ft.get("uses") == 3 and ft.get("videos") == [{"slug": VA, "n": 2}, {"slug": VB, "n": 1}]
   and ft.get("variants") == {"pos": ["bl", "tl"]}, f"a video animation: from, uses, videos [{{slug, n}}], variants: {ft.get('videos')}")
exs = ft.get("examples") or []
EX_KEYS = {"id", "slug", "title", "shot", "a", "b", "poster", "clip", "vwin"}
ok(len(exs) == 3 and all(EX_KEYS <= set(e) for e in exs) and [e["id"] for e in exs] == [EA["e1"], EA["e3"], EA["e2"]]
   and all("file" not in e and "size" not in e for e in exs), "examples: the shape, the index's order, never a file path")
e1, e3, e2 = exs if len(exs) == 3 else ({}, {}, {})
ok(e1.get("poster") == f"/api/animbuilder/thumb/{EA['e1']}.jpg" and e1.get("clip") == f"/api/animbuilder/clip/{EA['e1']}.mp4"
   and e1.get("vwin") == {"url": f"/api/animbuilder/vwin/{EA['e1']}", "a": 1.0, "b": 3.5}, f"example 1: poster, clip, vwin {e1.get('vwin')}")
ok(e2.get("vwin") is None and e2.get("clip") is None and e2.get("older_look") is True and (e3.get("vwin") or {}).get("url", "").endswith(EA["e3"]),
   "a 0.8 s example is a poster only (no window); older_look carried")
ok(ft.get("clip") == e1.get("clip") and ft.get("vwin") == e1.get("vwin") and ft.get("poster") == e1.get("poster")
   and (ft.get("win") or {}).get("url") == "/static/styles/flighttest.mp4" and ft.get("older_look") is False,
   "the card: clip > vwin > win all there (hover order), its poster = its best example's")
ml = an.get(KEY_ML, {})
ok(ml.get("src") == "mystyle" and ml.get("from") == ["style"] and ml.get("win") == {"url": "/user_styles/zz_apitest_m/preview.mp4", "a": 1.0, "b": 3.5}
   and ml.get("poster") == f"/api/animbuilder/thumb/{P_ML}.jpg", "a member style's animation: its preview.mp4 window + p_ poster")
V = {v["slug"]: v for v in j.get("videos") or []}
ok(set(V) == {VA, VB, VC, VM} and all({"slug", "title", "date", "status", "n", "poster"} <= set(v) for v in V.values()),
   "videos: the V shape for every video")
ok(V[VA]["status"] == "done" and V[VA]["n"] == 2 and V[VA]["poster"] == f"/api/animbuilder/thumb/{IDX['videos'][VA]['poster']}.jpg"
   and V[VM]["status"] == "making" and V[VM]["poster"] is None and [v["slug"] for v in j["videos"]][0] == VM,
   "V: done / making (In the making), n = its animations, a v_ poster for a finished one, newest first")
S1 = {s["id"]: s for s in j.get("styles") or []}
ok(S1.get("zz_apitest_m", {}).get("user") is True and S1["zz_apitest_m"]["palette"]["accent"] == "#3366FF" and S1["zz_apitest_m"]["src"] == "mystyle",
   "S: the member's own style (user, palette)")
P1 = {p["id"]: p for p in j.get("presets") or []}
ok(P1.get("like:zz_apitest_m", {}).get("user") is True and P1["like:zz_apitest_m"]["accent"] == "#3366FF", "P: like:<my style> from the index palette")
B1 = {b["id"]: b for b in j.get("built") or []}
ok(set(B1) == {FAKE_B} and {"id", "name", "n", "status", "reel", "detail", "gone", "poster_url", "preview_url", "colors", "updated"} <= set(B1[FAKE_B])
   and B1[FAKE_B]["n"] == 1 and B1[FAKE_B]["reel"] == "done" and B1[FAKE_B]["colors"]["accent"] == "#FF4D6D", f"B: the builder row {B1.get(FAKE_B)}")
ok(not REELS, "a reel that is done starts no reel job")

# ---------------------------------------------------------------- (1c) the GET path imports nothing heavy (a clean process)
print("(1c) the GET path in a clean process: no studio.motion / styles / plan_*")
CHILD = r'''
import json, os, subprocess, sys, types
sys.dont_write_bytecode = True
sys.path.insert(0, sys.argv[1])
os.chdir(sys.argv[1])
from studio import user_styles as U
U.DIR = sys.argv[2]
from studio import animindex as AI, animbuilder as AB
calls = []
real = subprocess.Popen
def P(cmd, *a, **k):
    if "studio.animindex" in list(cmd) and "index" in list(cmd):
        calls.append(cmd)
        return types.SimpleNamespace(pid=0, returncode=None)
    return real(cmd, *a, **k)
AI.subprocess = types.SimpleNamespace(Popen=P, DEVNULL=subprocess.DEVNULL, STDOUT=subprocess.STDOUT, PIPE=subprocess.PIPE, run=subprocess.run,
                                      TimeoutExpired=subprocess.TimeoutExpired)
AB._spawn_reel = lambda: True
from flask import Flask
from app import animbuilder_api as API
app = Flask("abapi_clean")
app.register_blueprint(API.bp)
c = app.test_client()
eid = sys.argv[3]
codes = {}
for u in ("/api/animbuilder", "/api/animbuilder/status", "/api/animbuilder/thumb/neutral.jpg", "/api/animbuilder/vwin/" + eid,
          "/api/animbuilder/clip/" + eid + ".mp4", "/api/animbuilder/style/ab_zz_nope"):
    codes[u] = c.get(u, headers={"Range": "bytes=0-99"}).status_code
codes["POST mine"] = c.post("/api/animbuilder/mine", json={"remove": ["zz_x:zz_y"]}).status_code
codes["POST index"] = c.post("/api/animbuilder/index", json={}).status_code
n = len(c.get("/api/animbuilder").get_json()["animations"])
heavy = sorted(m for m in sys.modules if m in ("studio.motion", "studio.styles", "studio.hf_build") or m.startswith(("studio.motion_", "studio.plan_")))
print("RESULT " + json.dumps({"codes": codes, "n": n, "heavy": heavy, "popen": len(calls)}))
'''
cp = subprocess.run([PY, "-c", CHILD, ROOT, U.DIR, EA["e1"]], capture_output=True, text=True, timeout=180, env=dict(os.environ))
res = next((json.loads(x[7:]) for x in (cp.stdout or "").splitlines() if x.startswith("RESULT ")), None)
ok(res is not None, "the clean process answered" + ("" if res else f": {(cp.stderr or cp.stdout)[-400:]}"))
res = res or {"codes": {}, "heavy": ["?"], "n": 0, "popen": -1}
ok(res["heavy"] == [], f"GET /api/animbuilder, /status, /thumb, /vwin, /clip, /style, POST /mine, /index: no studio.motion / styles / plan_* in "
                       f"sys.modules {res['heavy']}")
ok(res["n"] == len(an) and res["codes"].get("/api/animbuilder") == 200 and res["codes"].get("/api/animbuilder/vwin/" + EA["e1"]) == 206
   and res["codes"].get("/api/animbuilder/style/ab_zz_nope") == 404 and res["popen"] == 0, f"... and they answer there: {res['codes']}")

# ================================================================================================ (2) mine + draft
print("(2) POST /mine, POST /draft")
r = post("/api/animbuilder/mine", {"add": [KEY_GC]})
m = (r.get_json() or {}).get("mine") or {}
ok(r.status_code == 200 and r.get_json().get("ok") is True and KEY_GC in m.get("added", {}) and m.get("hidden") == {}, f"add: {m}")
r, j = overview()
ok(by_key(j)[KEY_GC]["from"] == ["added"] and KEY_GC in j["mine"]["added"], "... the GET lists it in My animations (from: added)")
r = post("/api/animbuilder/mine", {"hide": [KEY_FT]})
ok(r.status_code == 200 and KEY_FT in r.get_json()["mine"]["hidden"] and by_key(overview()[1])[KEY_FT]["hidden"] is True, "hide: the card is hidden")
r = post("/api/animbuilder/mine", {"unhide": [KEY_FT], "remove": [KEY_GC]})
m = r.get_json().get("mine") or {}
ok(r.status_code == 200 and m == {"added": {}, "hidden": {}}, "unhide + remove in one call")
r = post("/api/animbuilder/mine", {"add": KEY_FK})
ok(r.status_code == 200 and KEY_FK in r.get_json()["mine"]["added"], "one key as a plain string works too")
post("/api/animbuilder/mine", {"remove": [KEY_FK]})
for body, want in (({"add": ["not a key"]}, ["not a key"]), ({"add": ["zz_apitest_x:zz_unknown_fn"]}, ["zz_apitest_x:zz_unknown_fn"]),
                   ({"hide": [KEY_FT, "zz_apitest_x:zz_unknown_fn"]}, ["zz_apitest_x:zz_unknown_fn"]), ({}, []), ({"add": {"x": 1}}, ["add"])):
    r = post("/api/animbuilder/mine", body)
    ok(r.status_code == 400 and r.get_json() == {"ok": False, "code": "bad_key", "why": want}, f"bad_key {body} -> {r.get_json()}")
ok(AI.mine() == {"added": {}, "hidden": {}}, "refused calls changed nothing")
DR = {"keys": [KEY_FT, "not a key", KEY_GC], "labels": {KEY_FT: "ZZ huge"}, "keep": [KEY_GC], "name": "ZZ Draft", "niche": "",
      "colors": {"preset": "gta6", "accent": "#FF4D6D", "accent2": "#3DF2C4", "light": "#FFF3D6", "dark": "#081036"}, "fonts": "keep",
      "look": None, "pace": "auto", "density": "auto", "update": None}
r = post("/api/animbuilder/draft", DR)
d = overview()[1].get("draft") or {}
ok(r.status_code == 200 and r.get_json() == {"ok": True} and d.get("keys") == [KEY_FT, KEY_GC] and d.get("name") == "ZZ Draft"
   and d.get("labels") == {KEY_FT: "ZZ huge"} and isinstance(d.get("at"), float), f"draft round trip (bad keys filtered, stamped): {d.get('keys')}")
ok(AI.draft() == d, "... the console's draft (Claude: 'save what I ticked as ...') reads the same")
r = c.post("/api/animbuilder/draft", data="null", headers=dict(H, **{"Content-Type": "application/json"}))
ok(r.status_code == 200 and overview()[1].get("draft") is None, "a JSON null clears it")
for body in ([1, 2], "zz", {"keys": [], "x": "y" * 70000}):
    r = post("/api/animbuilder/draft", body)
    ok(r.status_code == 400 and r.get_json().get("code") == "bad_draft", f"bad_draft: {str(body)[:30]}")
r = c.post("/api/animbuilder/draft", data=json.dumps({"x": "y" * 300000}), headers=dict(H, **{"Content-Type": "application/json"}))
ok(r.status_code == 413 and r.get_json().get("code") == "too_big", "a body over 256 KB: 413 too_big")

# ================================================================================================ (3) the live preview
print("(3) POST /live + its files")
t = time.time()
r = post("/api/animbuilder/live", {"keys": [KEY_FT, KEY_FK, KEY_GC, KEY_IC], "colors": {"preset": "gta6"}, "keep": [KEY_IC]})
lv = r.get_json() or {}
LID = lv.get("id") or ""
ok(r.status_code == 200 and lv.get("ok") is True and re.fullmatch(r"[0-9a-f]{12}", LID) and lv.get("url") == f"/api/animbuilder/live/{LID}/index.html",
   f"live -> an id + its url in {time.time() - t:.1f} s: {json.dumps(lv)[:140]}")
ok(len(lv.get("slots") or []) == 4 and all({"key", "name", "t0", "dur"} <= set(s) for s in lv["slots"]) and lv.get("failed") == []
   and lv.get("total", 0) > 0, f"a slot per pick, none failed: {[s.get('key') for s in lv.get('slots') or []]}")
r = get(lv.get("url") or "/x")
page = r.get_data(as_text=True)
ok(r.status_code == 200 and r.mimetype == "text/html" and 'src="vendor/hfrt.js"' in page and 'src="vendor/gsap.min.js"' in page,
   "index.html 200 with vendor/hfrt.js + vendor/gsap.min.js")
ok("cdn.jsdelivr" not in page and not re.search(r"""(?:src|href)\s*=\s*["']?https?://|url\(\s*['"]?https?://|@import""", page),
   "... and no CDN / web link (no script, style or font from the web)")
fonts = sorted(set(re.findall(r"url\('fonts/([^']+)'\)", page)))
fr = [get(f"/api/animbuilder/live/{LID}/fonts/{f}") for f in fonts]
ok(fonts and all(x.status_code == 200 for x in fr) and fr[0].data == open(os.path.join(ROOT, "library", "fonts", fonts[0]), "rb").read(),
   f"fonts/<f> -> library/fonts, no copy ({len(fonts)} faces, 200 each)")
ok(not os.path.exists(os.path.join(AB_DIR, "live", LID, "fonts")), "... the live folder holds no font copy")
media = sorted(set(re.findall(r'src="(media/[^"]+)"', page)))
mr = [get(f"/api/animbuilder/live/{LID}/{m_}") for m_ in media]
ok(media and all(x.status_code == 200 for x in mr) and any(m_.endswith("clip_a.mp4") for m_ in media)
   and get(f"/api/animbuilder/live/{LID}/media/clip_a.mp4").data == open(os.path.join(st_dir, "clip_a.mp4"), "rb").read(),
   f"media/<f>: the stock clips straight from stock/ ({media})")
rg = get(f"/api/animbuilder/live/{LID}/vendor/gsap.min.js")
rh = get(f"/api/animbuilder/live/{LID}/vendor/hfrt.js")
rp = get("/api/animbuilder/player.js")
ok(rg.status_code == 200 and "javascript" in rg.mimetype and rg.data == open(API.GSAP, "rb").read() and rh.status_code == 200
   and rh.data == open(API.HFRT, "rb").read() and rp.status_code == 200 and "javascript" in rp.mimetype and len(rp.data) > 10000,
   "vendor/gsap.min.js, vendor/hfrt.js and /player.js: 200, JavaScript, the vendor files")
with no_jobs():
    rr = c.get(lv.get("url") or "/x", buffered=False)
hp = os.path.join(AB_DIR, "live", LID, "index.html")
shutil.copy(hp, hp + ".zz.tmp")
try:
    os.replace(hp + ".zz.tmp", hp)
    replaced = True
except OSError:
    replaced = False
rr.close()
ok(replaced, "index.html is read and closed before the answer: the same recipe previewed again can rewrite it meanwhile (Windows)")
rpl = get(f"/api/animbuilder/live/{LID}/play.html")
ok(rpl.status_code == 200 and "/api/animbuilder/player.js" in rpl.get_data(as_text=True) and 'src="index.html"' in rpl.get_data(as_text=True),
   "play.html (Open bigger): the player on index.html")
BAD = [f"/api/animbuilder/live/{LID}/../index.html", f"/api/animbuilder/live/{LID}/media/../index.html", f"/api/animbuilder/live/{LID}/media/..%2Findex.html",
       f"/api/animbuilder/live/{LID}/%2e%2e/%2e%2e/public.json", f"/api/animbuilder/live/{LID}/fonts/../index.html", f"/api/animbuilder/live/{LID}/index.htm",
       f"/api/animbuilder/live/{LID}/vendor/zz.js", f"/api/animbuilder/live/{LID}/media/zz_nothing.mp4", f"/api/animbuilder/live/{LID}/fonts/zz_nothing.ttf",
       f"/api/animbuilder/live/{LID}/fonts/zz.exe", f"/api/animbuilder/live/{LID}/stock/clip_a.mp4", f"/api/animbuilder/live/{LID}/media/.hidden",
       "/api/animbuilder/live/ZZZZ/index.html", "/api/animbuilder/live/000000000000/index.html", f"/api/animbuilder/live/{LID}/media/C:x.mp4",
       f"/api/animbuilder/live/{LID}/media\\..\\index.html", f"/api/animbuilder/live/{LID}"]
codes = [get(u).status_code for u in BAD]
ok(all(x == 404 for x in codes), f"../, other names, other folders, a bad / unknown id: 404 ({codes})")
for body, code in (({"keys": []}, "none_ticked"), ({"keys": [f"zz_s{i}:zz_fn{i}" for i in range(25)], "colors": {}}, "too_many"),
                   ({"keys": [KEY_FT], "colors": {"preset": "custom", "accent": "nope"}}, "bad_color"), ({"keys": ["not a key"]}, "bad_key"),
                   ({"keys": ["flighttest:zz_no_such_fn"], "colors": {}}, "bad_key")):
    r = post("/api/animbuilder/live", body)
    ok(r.status_code == 400 and (r.get_json() or {}).get("code") == code and (r.get_json() or {}).get("ok") is False, f"live refusal {code}")
_live = AB.live
AB.live = lambda body: 1 / 0
with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
    r = post("/api/animbuilder/live", {"keys": [KEY_FT]})
AB.live = _live
ok(r.status_code == 500 and r.get_json() == {"ok": False, "error": "ZeroDivisionError"}, "an unexpected failure: 500 + no code (the page says the live preview could not start)")

# ================================================================================================ (4) posters on demand
print("(4) GET /thumb/<name>.jpg")
FF = []
_real_ff = AI._ff


def counted_ff(cmd, timeout=30):
    """animindex's ffmpeg runner, counted - at normal priority with room to spare: on a busy PC a low-priority ffmpeg can pass
    animindex's 30 s limit and the poster becomes the neutral still (by design - studio/animindex's own selftest checks that part)"""
    FF.append(list(cmd))
    try:
        return subprocess.run(list(cmd), stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, stdin=subprocess.DEVNULL, timeout=120).returncode == 0
    except (OSError, subprocess.TimeoutExpired):
        return False


AI._ff = counted_ff
r = get(f"/api/animbuilder/thumb/{EA['e1']}.jpg")
ok(r.status_code == 200 and r.mimetype == "image/jpeg" and r.data[:2] == b"\xff\xd8" and "max-age=31536000" in r.headers.get("Cache-Control", "")
   and os.path.isfile(os.path.join(AB_DIR, "posters", EA["e1"] + ".jpg")) and len(FF) == 1,
   f"an e_ poster: made on demand (one ffmpeg), a year's cache ({r.status_code} {r.mimetype} {r.headers.get('Cache-Control')} ffmpeg x{len(FF)})")
r2 = get(f"/api/animbuilder/thumb/{EA['e1']}.jpg")
ok(r2.status_code == 200 and r2.data == r.data and len(FF) == 1, "... the second time from the cache (no ffmpeg)")
pn = an[KEY_GC]["poster"]
r = get(pn)
ok(pn and r.status_code == 200 and r.data[:2] == b"\xff\xd8" and len(FF) == 2 and os.path.isfile(os.path.join(AB_DIR, "posters", pn.split("/")[-1])),
   f"a p_ poster: a still of the shipped reel window ({pn.split('/')[-1]}: {r.status_code} {r.data[:2]} ffmpeg x{len(FF)})")
vn = V[VA]["poster"]
r = get(vn)
ok(vn and r.status_code == 200 and r.data[:2] == b"\xff\xd8" and len(FF) == 3 and os.path.isfile(os.path.join(AB_DIR, "posters", vn.split("/")[-1])),
   "a v_ poster: the video group's still")
r = get(f"/api/animbuilder/thumb/{EA['e4']}.jpg")
neutral = open(os.path.join(AB_DIR, "posters", "neutral.jpg"), "rb").read() if os.path.isfile(os.path.join(AB_DIR, "posters", "neutral.jpg")) else b"?"
ok(r.status_code == 200 and r.data == neutral and "max-age=600" in r.headers.get("Cache-Control", "")
   and not os.path.exists(os.path.join(AB_DIR, "posters", EA["e4"] + ".jpg")), "a broken source -> the neutral still, cached 10 minutes only (never black)")
r = get("/api/animbuilder/thumb/neutral.jpg")
ok(r.status_code == 200 and r.data == neutral and "max-age=86400" in r.headers.get("Cache-Control", ""), "neutral.jpg itself")
n_ff = len(FF)
bad = ["/api/animbuilder/thumb/p_000000000000.jpg", "/api/animbuilder/thumb/e_000000000000.jpg", "/api/animbuilder/thumb/zz.jpg",
       "/api/animbuilder/thumb/p_00000000000g.jpg", f"/api/animbuilder/thumb/{EA['e1']}.png", "/api/animbuilder/thumb/../index.jpg",
       "/api/animbuilder/thumb/x_" + "0" * 12 + ".jpg"]
ok(all(get(u).status_code == 404 for u in bad) and len(FF) == n_ff, "unknown / bad names: 404 (nothing made)")
AI._ff = _real_ff

# ================================================================================================ (5) the chunk route + clips
print("(5) GET /vwin/<eid> (the chunk route), GET /clip/<eid>.mp4")
VU = f"/api/animbuilder/vwin/{EA['e1']}"
raw = open(FA, "rb").read()
r = get(VU)
ok(r.status_code == 206 and len(r.data) == 2 ** 21 and r.headers.get("Content-Range") == f"bytes 0-{2 ** 21 - 1}/{SIZE_A}" and r.data == raw[:2 ** 21]
   and r.headers.get("Accept-Ranges") == "bytes" and r.mimetype == "video/mp4" and r.headers.get("Cache-Control") == "no-store",
   f"no Range: 206, the first 2 MiB, {r.headers.get('Content-Range')}")
for hdr, s_, e_ in (("bytes=100-199", 100, 199), ("bytes=3000-", 3000, 3000 + 2 ** 21 - 1), (f"bytes={SIZE_A - 500}-", SIZE_A - 500, SIZE_A - 1),
                    ("bytes=-100", SIZE_A - 100, SIZE_A - 1), (f"bytes=10-{SIZE_A + 99}", 10, 10 + 2 ** 21 - 1), ("bytes=0-0", 0, 0),
                    ("bytes=500-100", 0, 2 ** 21 - 1), ("bytes=5-9,20-30", 5, 9)):
    r = get(VU, headers={"Range": hdr})
    ok(r.status_code == 206 and r.headers.get("Content-Range") == f"bytes {s_}-{e_}/{SIZE_A}" and r.data == raw[s_:e_ + 1],
       f"Range {hdr}: 206 {r.headers.get('Content-Range')} ({len(r.data)} bytes, <= 2 MiB)")
r = get(VU, headers={"Range": f"bytes={SIZE_A}-"})
ok(r.status_code == 416 and r.headers.get("Content-Range") == f"bytes */{SIZE_A}", "past the end: 416 + bytes */size")
r = get(f"/api/animbuilder/vwin/{EA['e3']}", headers={"Range": "bytes=0-"})
ok(r.status_code == 206 and r.data == open(FB, "rb").read() and r.headers.get("Content-Range") == f"bytes 0-{sb[0] - 1}/{sb[0]}", "a small video: one slice")
with no_jobs():
    rr = c.get(VU, headers={"Range": "bytes=0-"}, buffered=False)
cpy = FA + ".zz.tmp"
shutil.copy(FA, cpy)
try:
    os.replace(cpy, FA)
    replaced = True
except OSError:
    replaced = False
rr.close()
ok(replaced, "the file is closed before the answer goes out: os.replace on it works while the answer is still open (the sound pass)")
ok(get(VU).status_code == 404, "... the file changed since the index (re-rendered) -> 404 (wait for the next index)")
os.utime(FA, (sa[1], sa[1]))
ok(get(VU).status_code == 206, "... the same size + mtime again -> 206")
lock = os.path.join(PROJ, VA, ".render.4242.lock")
w(lock, "zz")
ok(get(VU).status_code == 404, "a fresh render lock (the video is being rendered) -> 404")
an_l = by_key(overview()[1])
cv = an_l[KEY_FT]["vwin"] or {}
ok(cv.get("url", "").endswith(EA["e3"]) and an_l[KEY_FT]["examples"][0]["vwin"] is None,
   f"... and the card offers no window of that video meanwhile (the other video's instead: {cv.get('url')})")
os.remove(lock)
fl = os.path.join(PROJ, VA, "out", "fast", "export.lock")
w(fl, "zz")
ok(get(VU).status_code == 404, "a fresh Fast export lock -> 404")
os.remove(fl)
ok(get(VU).status_code == 206, "lock gone -> 206 again")
ok(all(get(u).status_code == 404 for u in ("/api/animbuilder/vwin/e_000000000000", "/api/animbuilder/vwin/zz", "/api/animbuilder/vwin/e_00000000000G",
                                           f"/api/animbuilder/vwin/{P_ML}")), "unknown / bad eids: 404")
CU = f"/api/animbuilder/clip/{EA['e1']}.mp4"
r = get(CU)
r2 = get(CU, headers={"Range": "bytes=0-99"})
ok(r.status_code == 200 and r.mimetype == "video/mp4" and r.data == open(FB, "rb").read() and "max-age=31536000" in r.headers.get("Cache-Control", "")
   and r2.status_code == 206 and len(r2.data) == 100, "a cut clip: 200 (a year's cache), Range -> 206")
ok(all(get(u).status_code == 404 for u in (f"/api/animbuilder/clip/{EA['e3']}.mp4", "/api/animbuilder/clip/zz.mp4", "/api/animbuilder/clip/../index.mp4",
                                           "/api/animbuilder/clip/e_000000000000.mp4", f"/api/animbuilder/clip/{EA['e1']}.mov")),
   "clip route: bad / unknown names 404")

# ================================================================================================ (6) save, style, rename, delete, reel
print("(6) POST /save, GET /style, rename, DELETE, reel")
GTA6 = {"preset": "gta6", "accent": "#FF4D6D", "accent2": "#3DF2C4", "light": "#FFF3D6", "dark": "#081036"}
for body, code, status in (({"name": "  ", "keys": [KEY_FT]}, "no_name", 400), ({"name": "ZZ Api None", "keys": []}, "none_ticked", 400),
                           ({"name": "ZZ Api Many", "keys": [f"zz_s{i}:zz_fn{i}" for i in range(25)]}, "too_many", 400),
                           ({"name": "ZZ Api Key", "keys": ["not a key"]}, "bad_key", 400),
                           ({"name": "ZZ Api Key", "keys": ["flighttest:zz_no_such_fn"]}, "bad_key", 400),
                           ({"name": "ZZ Api Color", "keys": [KEY_FT], "colors": {"preset": "custom", "accent": "red"}}, "bad_color", 400),
                           ({"name": "ZZ Api Twice", "keys": [KEY_IC, KEY_TWO]}, "twice", 400),
                           ({"name": "ZZ Api Gone", "keys": [KEY_FT, KEY_GONE]}, "source_gone", 409),
                           ({"name": "ZZ Api Upd", "keys": [KEY_FT], "update": "ab_zz_nope"}, "not_found", 404)):
    r = post("/api/animbuilder/save", body)
    jj = r.get_json() or {}
    ok(r.status_code == status and jj.get("ok") is False and jj.get("code") == code and isinstance(jj.get("why"), list), f"save {code} -> {status} {jj.get('why')}")
w(os.path.join(U.DIR, "ab_zz_plain", "request.json"), {"id": "ab_zz_plain", "name": "ZZ Plain", "status": "ready"})
r = post("/api/animbuilder/save", {"name": "ZZ Api Upd", "keys": [KEY_FT], "update": "ab_zz_plain"})
ok(r.status_code == 404 and r.get_json().get("code") == "not_builder", "save update of a non-builder style -> 404 not_builder")
sleeper = subprocess.Popen([PY, "-c", "import time; time.sleep(120)"])
w(os.path.join(AB_DIR, ".save.lock"), {"pid": sleeper.pid, "started": time.time()})
r = post("/api/animbuilder/save", {"name": "ZZ Api Busy", "keys": [KEY_FT]})
ok(r.status_code == 409 and r.get_json().get("code") == "busy", "another Save running (.save.lock of a live process) -> 409 busy")
sleeper.kill()
sleeper.wait()
os.remove(os.path.join(AB_DIR, ".save.lock"))
_save = AB.save
AB.save = lambda body: AB._no("broken", ["ZZ x"], problems=["zz: a made-up problem"])
r = post("/api/animbuilder/save", {"name": "ZZ x", "keys": [KEY_FT]})
AB.save = _save
ok(r.status_code == 400 and r.get_json() == {"ok": False, "code": "broken", "why": ["ZZ x"], "problems": ["zz: a made-up problem"]},
   "broken -> 400 with its data as it is")
REELS.clear()
AB._SPAWNED[0] = 0
t = time.time()
r = post("/api/animbuilder/save", {"name": "ZZ Api Mix", "niche": "ZZ made-up niche", "keys": [KEY_FT, KEY_GC], "colors": GTA6,
                                   "labels": {KEY_GC: "ZZ big count"}})
sv = r.get_json() or {}
SID = sv.get("id") or "ab_zz_api_mix"
ok(r.status_code == 200 and sv.get("ok") is True and SID == "ab_zz_api_mix" and sv.get("name") == "ZZ Api Mix" and sv.get("status") == "ready"
   and sv.get("reel") == "waiting" and sv.get("n") == 2, f"save OK in {time.time() - t:.1f} s: {json.dumps(sv)[:160]}")
ok(os.path.isfile(U.path(SID, "theme.py")) and U.read(SID).get("anim_builder", {}).get("picks") and REELS, "theme.py + the recipe written, the reel job started (spawn patched)")
with contextlib.redirect_stdout(io.StringIO()):
    stl = {s["id"]: s for s in (c.get("/api/styles").get_json() or {}).get("styles") or []}
ok(stl.get(SID, {}).get("user") is True and stl[SID].get("mine") is True and stl[SID].get("poster"), "GET /api/styles lists it: YOUR STYLE (user + mine) + its collage poster")
r = post("/api/animbuilder/save", {"name": "zz api MIX", "keys": [KEY_FT]})
ok(r.status_code == 409 and r.get_json().get("code") == "name_taken" and r.get_json().get("why") == ["ZZ Api Mix"], "the same name again -> 409 name_taken")
B2 = {b["id"]: b for b in overview()[1].get("built") or []}
ok(SID in B2 and B2[SID]["n"] == 2 and B2[SID]["reel"] == "waiting" and B2[SID]["colors"]["accent"] == "#FF4D6D" and list(B2)[0] == SID,
   "the GET's built row: the new style first, reel waiting, its colours")
r = get(f"/api/animbuilder/style/{SID}")
g = r.get_json() or {}
ok(r.status_code == 200 and g.get("ok") is True and g.get("id") == SID and g.get("name") == "ZZ Api Mix" and g.get("niche") == "ZZ made-up niche"
   and [p["key"] for p in g.get("recipe", {}).get("picks") or []] == [KEY_FT, KEY_GC] and g.get("reel") == "waiting" and g.get("poster_url")
   and "preview_url" in g, "GET /style/<id>: {ok, id, name, niche, recipe, reel, poster_url, preview_url} (Edit)")
ok(get("/api/animbuilder/style/zz_apitest_m").get_json() == {"ok": False, "code": "not_builder", "why": ["zz_apitest_m"]}
   and get("/api/animbuilder/style/zz_apitest_m").status_code == 404 and get("/api/animbuilder/style/ab_zz_nope").get_json().get("code") == "not_found"
   and get("/api/animbuilder/style/flighttest").status_code == 404, "GET /style of another kind of style / an unknown id: 404 not_builder / not_found")
r = post(f"/api/animbuilder/style/{SID}/rename", {"name": "ZZ Api Max"})
ok(r.status_code == 200 and r.get_json() == {"ok": True, "id": SID, "name": "ZZ Api Max"} and get(f"/api/animbuilder/style/{SID}").get_json().get("name")
   == "ZZ Api Max", "rename: {ok, id, name}, the id kept")
for body, sid_, code, status in (({"name": " "}, SID, "no_name", 400), ({"name": "zz apitest member"}, SID, "name_taken", 409),
                                 ({"name": "ZZ X"}, "zz_apitest_m", "not_builder", 404), ({}, SID, "no_name", 400)):
    r = post(f"/api/animbuilder/style/{sid_}/rename", body)
    ok(r.status_code == status and r.get_json().get("code") == code, f"rename {code} -> {status}")
REELS.clear()
AB._SPAWNED[0] = 0
r = post(f"/api/animbuilder/style/{SID}/reel")
ok(r.status_code == 200 and r.get_json() == {"ok": True, "id": SID, "reel": "waiting"} and len(REELS) == 1, "POST /style/<id>/reel: queued, the reel job started")
ok(post("/api/animbuilder/style/zz_apitest_m/reel").status_code == 404 and post("/api/animbuilder/style/ab_zz_nope/reel").get_json().get("code") == "not_found",
   "reel of a non-builder / unknown style: 404")

# ================================================================================================ (7) the restart-safe reel queue
print("(7) GET re-queues a 'rendering' preview reel whose job is gone")
dead = subprocess.Popen([PY, "-c", "pass"])
dead.wait()
quiet(AB._set_reel, SID, state="rendering", pid=dead.pid, t=time.time(), tries=1)
REELS.clear()
AB._SPAWNED[0] = 0
r, j = overview()
B3 = {b["id"]: b for b in j.get("built") or []}
ok(len(REELS) == 1 and B3.get(SID, {}).get("reel") == "waiting", f"a 'rendering' with a dead pid -> the reel job started again ({len(REELS)}), shown as waiting")
REELS.clear()
AB._SPAWNED[0] = 0
rs = get("/api/animbuilder/status")
ok(rs.status_code == 200 and len(REELS) == 1, "the poll (GET /status) heals it the same way")
sleeper = subprocess.Popen([PY, "-c", "import time; time.sleep(120)"])
w(os.path.join(AB_DIR, ".reel.lock"), {"pid": sleeper.pid, "started": time.time()})
REELS.clear()
AB._SPAWNED[0] = 0
overview()
get("/api/animbuilder/status")
ok(not REELS, "a live reel job (its lock) -> no second job")
sleeper.kill()
sleeper.wait()
os.remove(os.path.join(AB_DIR, ".reel.lock"))

# ---------------------------------------------------------------- (6b) delete
print("(6b) DELETE /style/<id>")
job = os.path.join(PROJ, "zz_apitest_job", "job.json")
w(job, {"id": "zz", "slug": "zz_apitest_job", "title": "ZZ Apitest Waiting Video", "status": "waiting", "options": {"style": SID}})
r = c.delete(f"/api/animbuilder/style/{SID}", headers=H)
ok(r.status_code == 409 and r.get_json() == {"ok": False, "code": "in_use", "why": ["ZZ Apitest Waiting Video"]} and os.path.isdir(U.path(SID)),
   "DELETE while a waiting video uses it -> 409 in_use + its title, kept")
jj = jread(job)
jj["status"] = "done"
w(job, jj)
r = c.delete(f"/api/animbuilder/style/{SID}", headers=H)
moved = glob.glob(os.path.join(AB_DIR, "removed", SID + "-*"))
ok(r.status_code == 200 and r.get_json() == {"ok": True, "moved": True, "id": SID} and not os.path.exists(os.path.join(U.DIR, SID)) and len(moved) == 1
   and os.path.isfile(os.path.join(moved[0], "request.json")), "DELETE a builder style -> {ok, moved: true}: moved to removed/ (restore-able), no path in the answer")
with contextlib.redirect_stdout(io.StringIO()):
    stl = {s["id"] for s in (c.get("/api/styles").get_json() or {}).get("styles") or []}
ok(SID not in stl and SID not in [b["id"] for b in overview()[1].get("built") or []], "... gone from /api/styles and the built row")
r = c.delete("/api/animbuilder/style/zz_apitest_m", headers=H)
ok(r.status_code == 404 and r.get_json().get("code") == "not_builder" and os.path.isfile(os.path.join(U.DIR, "zz_apitest_m", "request.json")),
   "DELETE a non-builder style -> 404 not_builder, its folder kept")
ok(c.delete(f"/api/animbuilder/style/{SID}", headers=H).status_code == 404 and c.delete("/api/animbuilder/style/flighttest", headers=H).status_code == 404,
   "DELETE again / a catalog style: 404")

# ================================================================================================ (8) guards + a big index
print("(8) the studio's guards, a 300-animation index")
m0 = AI.mine()
ok(c.post("/api/animbuilder/mine", json={"add": [KEY_FT]}, headers={"Origin": "http://evil.example"}).status_code == 403
   and c.post("/api/animbuilder/save", json={"name": "ZZ", "keys": [KEY_FT]}, headers={"Origin": "http://localhost:9999"}).status_code == 403
   and c.delete(f"/api/animbuilder/style/{FAKE_B}", headers={"Sec-Fetch-Site": "cross-site"}).status_code == 403
   and os.path.isdir(os.path.join(U.DIR, FAKE_B)) and AI.mine() == m0, "POST / DELETE from another web site / port: 403, nothing changed")
ok(c.get("/api/animbuilder", base_url="http://evil.example").status_code == 403, "another Host (DNS rebinding): 403")
big = dict(IDX, animations=dict(IDX["animations"]), videos=dict(IDX["videos"]))
for i in range(300):
    k_ = f"zz_big{i % 30}:zz_big_fn_{i}"
    exs_ = [ex("e_" + sha(f"big{i}-{x}"), VA if x % 2 else VB, FA if x % 2 else FB, sa if x % 2 else sb, x, 1.0, 3.2) for x in range(2)] if i % 3 == 0 else []
    big["animations"][k_] = dict(IDX["animations"][KEY_ML], key=k_, fn=f"zz_big_fn_{i}", style=f"zz_big{i % 30}", name=f"ZZ big {i}",
                                 examples=exs_, videos={VA: 1} if exs_ else {}, uses=1 if exs_ else 0,
                                 win={"file": "app/static/styles/flighttest.mp4", "a": i % 70, "b": i % 70 + 3.0, "poster_t": i % 70 + 1.0, "how": "public"})
w(os.path.join(AB_DIR, "index.json"), big)
overview()
times = []
for _ in range(3):
    t = time.time()
    r, j = overview()
    times.append(time.time() - t)
ok(r.status_code == 200 and len(j.get("animations") or []) >= 300 and min(times) < 1.0,
   f"a 300-animation index: a warm GET in {min(times) * 1000:.0f} ms ({len(r.data) // 1024} KB) - the tab's first paint stays under a second")
# review ab-api-firstopen-quadratic: a member's FIRST open (no index.json yet) with the SHIPPED public.json - styles_view() was rebuilt
# for every card (290 times, ~9,000 stats of public.json: 0.6-0.75 s a GET here, paid again at every index phase)
REAL_PUB = os.path.join(ROOT, "library", "animbuilder", "public.json")
if os.path.isfile(REAL_PUB):
    real_pub0, idx_f = AI.PUBLIC, os.path.join(AB_DIR, "index.json")
    os.replace(idx_f, idx_f + ".away")
    AI.PUBLIC = REAL_PUB
    calls, sv0 = [0], AI.styles_view

    def _sv():
        calls[0] += 1
        return sv0()
    AI.styles_view = _sv
    try:
        overview()
        times, ncall = [], []
        for _ in range(3):
            calls[0] = 0
            t = time.time()
            r, j = overview()
            times.append(time.time() - t)
            ncall.append(calls[0])
        npub = len(AI.public().get("animations") or {})
        ok(r.status_code == 200 and j.get("building") is True and len(j.get("animations") or []) >= min(npub, 200) and max(ncall) <= 3
           and min(times) < 0.5, f"first open, the shipped public.json only ({npub} animations): styles_view() {max(ncall)}x a GET (not once "
           f"per card), a GET in {min(times) * 1000:.0f} ms")
    finally:
        AI.styles_view = sv0
        AI.PUBLIC = real_pub0
        os.replace(idx_f + ".away", idx_f)
else:
    print("  note no shipped library/animbuilder/public.json here - the first-open timing check is skipped")

# ================================================================================================ the end
AB._spawn_reel = _real_spawn_reel
AFTER = snap() if os.path.isdir(REAL_US) else set()
ok(AFTER == BEFORE, "the real user_styles listing is unchanged" + ("" if AFTER == BEFORE else f" - new {sorted(AFTER - BEFORE)[:5]} gone {sorted(BEFORE - AFTER)[:5]}"))
shutil.rmtree(TMP, ignore_errors=True)
if FAILS:
    print("\nFAILED:\n  " + "\n  ".join(FAILS))
print(f"\n{'ALL OK' if not N['bad'] else 'FAILED'} ({N['ok']} checks" + (f", {N['bad']} failed)" if N["bad"] else ")"))
sys.exit(1 if N["bad"] else 0)
