"""Animation Builder - the library index + previews (studio/animkinds.py, studio/animindex.py; DESIGN.md 9.3 WP2) - no network, no
render: every file goes to a temp folder (library/animbuilder -> TMP/ab, projects/ -> TMP/projects, user_styles/ -> TMP/user_styles,
public.json -> a fixture), the videos are a few seconds of ffmpeg testsrc2. Every name in the fixtures is MADE UP.

  .venv\\Scripts\\python.exe tools\\animindex_selftest.py        -> "ALL OK (N checks)" or the failed checks

  1 animkinds on known functions (kinds, layouts, owners, bundles, native / borrowed, KEEP_NAME, EXCLUDE, pics, params)
  2 the shipped public.json (when present): parses, every key resolves on studio.motion with (ctx, t0, dur), windows inside the reel
  3 a synthetic finished project (2 parts, a testsrc2 "finished" video, words / plan / parts.json, a borrowed template) -> instances in
    finished-video time (the ceil rule), windows inside their shots, dedupe (2 uses -> 1 key), variants; an unfinished project ->
    "In the making", no examples; _p<k> / _x folders skipped; a borrowed template whose CSS is missing from the page is dropped
  4 probe on a temp member style -> calls + args, windows only when the preview length matches, its own hf untouched
  5 fingerprint: changes on a plan.json / finished video / theme.py / public.json touch, stays otherwise; a request marked done
    changes it even when both job.json writes share one mtime (one clock tick) and one size; a settled job.json is cached
  6 the index job end to end: index.json written atomically with progress, a second job exits on the lock, a dead pid's lock is taken
    over, so is a lock whose pid a NEWER process got (review ab-locks-pid-reuse), spawn() (detached, low priority, no crash loop)
  + a video made in a builder style: its wrappers count for the original keys, its base templates for classic:... (never a builder key)
  7 poster(): made once then cached, a broken source -> the neutral still, 3 concurrent calls run at most 2 ffmpeg
  8 clip cutting: e_<h>.mp4 <= 3 s + its poster, a video with a fresh render lock skipped
  9 window() / read_range(): <= 2 MiB slices, correct start / end / size, unknown eid / fresh render lock / changed mtime -> None
 10 mine add / hide / draft round trip; list (2026-11-15 review 3): once there are My animations it shows only those - a filter
    matching animations outside them says how many it left out and gives the same command with --all (it said "no animation
    matches - ... index builds the index", or hid them without a word)"""
import json, os, shutil, socket, subprocess, sys, tempfile, threading, time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
os.chdir(ROOT)
sys.dont_write_bytecode = True
os.environ["PYTHONDONTWRITEBYTECODE"] = "1"
REAL_US = os.path.join(ROOT, "user_styles")


def _snap(d):
    try:
        return sorted((x, round(os.path.getmtime(os.path.join(d, x)), 2)) for x in os.listdir(d))
    except OSError:
        return None


SNAP0 = _snap(REAL_US)
REAL_PUBLIC = os.environ.get("ABTEST_PUBLIC") or os.path.join(ROOT, "library", "animbuilder", "public.json")   # ABTEST_PUBLIC: a fresh publish
TMP = tempfile.mkdtemp(prefix="abtest_")
import atexit                                           # noqa: E402
atexit.register(shutil.rmtree, TMP, True)               # removed even when a check raises
os.environ["YTA_ANIMBUILDER_DIR"] = os.path.join(TMP, "ab")
os.environ["YTA_ANIMBUILDER_PROJ"] = os.path.join(TMP, "projects")
os.environ["YTA_NO_AUTOPILOT"] = "1"
PROJ = os.path.join(TMP, "projects")
os.makedirs(PROJ)

from studio import user_styles as U                    # noqa: E402  (isolation BEFORE studio.motion loads any style)
U.DIR = os.path.join(TMP, "user_styles")
os.makedirs(U.DIR)
from studio import animindex as AI, animkinds as K     # noqa: E402
AI.PUBLIC = os.path.join(TMP, "public.json")
try:
    from app import jobs as _jobs                       # noqa: E402
    _jobs.PROJ = PROJ
except Exception:
    pass


def _no_net(*a, **k):
    raise OSError("no network in the selftest")


socket.socket.connect = _no_net                         # noqa: the selftest never talks to the network
socket.create_connection = _no_net

N = {"ok": 0, "bad": 0}
FAILED = []


def ok(cond, what):
    N["ok" if cond else "bad"] += 1
    if not cond:
        FAILED.append(what)
    print(("  ok   " if cond else "  FAIL ") + what)


def ff(*a):
    subprocess.run(["ffmpeg", "-v", "error", "-y", *a], check=True, capture_output=True)


def video(path, secs=None, frames=None, size="320x180"):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    lim = ["-frames:v", str(frames)] if frames else ["-t", f"{secs}"]
    ff("-f", "lavfi", "-i", f"testsrc2=s={size}:r=30", *lim, "-c:v", "libx264", "-preset", "ultrafast", "-pix_fmt", "yuv420p", "-g", "30", path)


def wj(path, data):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as fh:
        json.dump(data, fh, indent=1)


def words(spec):
    return [{"w": w, "s": s, "e": round(s + 0.3, 2)} for w, s in spec]


def touch(p, dt=5):
    st = os.stat(p)
    os.utime(p, (st.st_atime + dt, st.st_mtime + dt))


from studio import motion as M                          # noqa: E402
from studio import styles as S                          # noqa: E402

# ================================================================== 1 animkinds
print("1 animkinds on known functions:")
ok(K.kind(M.ft_bignum) == "numbers" and K.layout(M.ft_bignum) == "full", f"ft_bignum = numbers / full ({K.kind(M.ft_bignum)}, {K.layout(M.ft_bignum)})")
ok(K.kind(M.gh_stamp) == "labels" and K.layout(M.gh_stamp) == "over", f"gh_stamp = labels / over ({K.kind(M.gh_stamp)}, {K.layout(M.gh_stamp)})")
ok(K.kind(M.ft_map) == "maps" and K.kind(M.gold_counter) == "numbers" and K.kind(M.ft_quote) == "quotes",
   "ft_map maps, gold_counter numbers, ft_quote quotes")
ok(all(k in K.KINDS for k in (K.kind(f) for f in (M.lower_third, M.chapter, M.polaroid, M.versus, M.bar_chart))), "every kind is one of KINDS")
ok(K.pickable(M.item_card) and K.pickable(M.teaser_strip) and K.KEEP_NAME == {"item_card", "teaser_strip"}, "KEEP_NAME pickable")
ok(not any(K.pickable(getattr(M, n)) for n in ("smash", "whip", "intro", "watermark", "money_rain", "gh_word", "data_stage", "source_tag")),
   "EXCLUDE never pickable")
ok(not K.pickable(M.hd_flash) and not K.pickable(M.karaoke) and not K.pickable(M.hd_label), "transitions / captions / the builder style's (hookdoc) not")
ok(not K.pickable(M.page) and not K.pickable(M.centre_js) and not K.pickable(len), "helpers are not animations")
ok(K.owner(M.gh_stamp) == "gamehype" and K.owner(M.ft_bignum) == "flighttest" and K.owner(M.lower_third) == "classic"
   and K.owner(M.gta_countdown_ring) == "gta_countdown", "owner = the theme of the defining module (identity)")
ok(K.mod_of(M.gh_stamp) == "studio.motion_gamehype" and K.mod_of(M.gta_countdown_ring) == "user:gta_countdown"
   and K.mod_of(M.lower_third) == "studio.motion", "mod_of: built-in modules / user:<sid>")
ok(K.bundle("gta_guide", M.gh_stamp) == ["gamehype", "gta_guide"] and K.bundle("flightred", M.ft_bignum) == ["flighttest", "flightred"]
   and K.bundle("deepdive", M.gold_counter) == ["documentary", "deepdive"], "bundle = [the borrowed module theme, the style theme] (hf_build's order)")
ok(K.bundle("classic", M.lower_third) == [] and K.bundle("flighttest", M.lower_third) == ["flighttest"] and K.bundle("flighttest", M.ft_bignum) == ["flighttest"],
   "base templates: [] for classic, [style] elsewhere; a native one: [style]")
ok(K.inline("gta_guide", M.gh_stamp) == "gamehype" and K.inline("flighttest", M.lower_third) == "flighttest", "inline = the module theme, else the style's")
av = {e["id"]: e for e in S.available()}


def ent(sid):
    e = dict(av[sid])
    e["_templates"] = [f.__name__ for f in getattr(U._load(sid), "TEMPLATES", [])] if os.path.isfile(U.path(sid, "theme.py")) else []
    return e


ok(K.native(M.ft_bignum, av["navalpower"]), "Naval Power's ft_bignum is ITS own (red: its CSS restyles the classes)")
ok(K.native(M.gh_stamp, ent("gta_countdown")) and not K.native(M.gh_stamp, ent("gta_guide")),
   "gh_stamp: gta_countdown's own look (restyled), a borrow in gta_guide (= gamehype:gh_stamp)")
ok(K.native(M.lower_third, av["flighttest"]) and not K.native(M.ft_bignum, av["documentary"]), "base templates are native everywhere; ft_bignum is no documentary one")
ok(K.pics(M.bubbles) and not K.pics(M.ft_map) and not K.pics(M.lower_third), "pics: required pictures (bubbles) yes, a map's center no")
ok(K.params(M.ft_bignum)[:2] == [{"n": "value", "req": True}, {"n": "text", "req": True}] and K.params(M.ft_bignum)[2] == {"n": "suffix", "req": False, "d": ""},
   "params: required first, defaults JSON-able")
from studio import plan_gemini as PG                    # noqa: E402
ok(K._PICS | {"center"} == PG._PICS, "animkinds._PICS follows plan_gemini._PICS (minus a map's center)")
ok(K.name(M.ft_bignum) == "Big number" and K.name(M.gta_countdown_versus) == "Versus" and K.name(M.gh_stamp) == "Proof stamp",
   f"names: {K.name(M.ft_bignum)} / {K.name(M.gta_countdown_versus)} / {K.name(M.gh_stamp)}")
ok(len(K.desc(M.gh_stamp)) <= 141 and K.desc(M.quote_blur).startswith("Footage blurs"), "desc: DESC > the docstring's first sentence, <= 140")
picks = [n for n, f in vars(M).items() if callable(f) and K.pickable(f)]
ok(200 <= len(picks) <= 400, f"{len(picks)} pickable functions on studio.motion")
ok(all(not K.PRIVATE.search(getattr(M, n).__module__) for n in picks), "no private module's function is pickable")

# ================================================================== 2 the shipped public.json
print("2 the shipped public.json:")
if os.path.isfile(REAL_PUBLIC):
    try:
        pub = json.load(open(REAL_PUBLIC, encoding="utf-8"))
        ok(isinstance(pub.get("animations"), dict) and isinstance(pub.get("styles"), dict) and pub.get("v") == 1, "it parses (v 1, styles, animations)")
        gone = [k for k, a in pub["animations"].items() if not (callable(getattr(M, a.get("fn") or "", None))
                and list(K._sig(getattr(M, a["fn"])).parameters)[:3] == ["ctx", "t0", "dur"])]
        ok(not gone, f"every key resolves on studio.motion with (ctx, t0, dur) ({len(pub['animations'])} keys{'; gone: ' + ', '.join(gone[:6]) if gone else ''})")
        badw = []
        for k, a in pub["animations"].items():
            st = pub["styles"].get(a.get("style")) or {}
            if a.get("win"):
                a0, b0 = a["win"]
                if not (st.get("reel_s") and 0 <= a0 < b0 <= st["reel_s"] + 0.05 and a0 <= (a.get("poster_t") or a0) <= b0):
                    badw.append(k)
        ok(not badw, f"every window inside its reel ({', '.join(badw[:6])})" if badw else "every window inside its reel")
        ok(all(AI.KEY_RX.match(k) and k.split(":")[1] == a["fn"] for k, a in pub["animations"].items()), "keys are <style>:<fn>")
        ok(not any(K.PRIVATE.search(a.get("mod") or "") for a in pub["animations"].values()), "no private style in it")
    except Exception as e:
        ok(False, f"public.json: {type(e).__name__}: {e}")
else:
    print("  (no library/animbuilder/public.json yet - the owner's publish (WP7) makes it; the fixture below stands in)")

# a public.json FIXTURE for the rest (made-up windows on a made-up reel)
REEL = os.path.join(TMP, "reels", "zzreel.mp4")
video(REEL, secs=6)
wj(AI.PUBLIC, {"v": 1, "probe_v": 1, "made": "2026-11-08", "app": "test",
               "styles": {"flighttest": {"name": "Flight Test", "src": "catalog", "reel": AI._rel(REEL), "reel_s": 6.0, "poster": None,
                                         "verified": True, "palette": {"accent": "#E6D82E", "accent2": None, "light": None, "dark": None}},
                          "classic": {"name": "Classic", "src": "classic", "reel": None}},
               "animations": {"flighttest:ft_bignum": {"fn": "ft_bignum", "style": "flighttest", "mod": "studio.motion_flighttest",
                                                       "bundle": ["flighttest"], "inline": "flighttest", "win": [1.0, 4.0], "poster_t": 2.9,
                                                       "args": {"value": 25, "text": "% CHANCE"}, "layout": "full", "kind": "numbers",
                                                       "tags": ["number"], "name": "Big number", "desc": "x", "params": [], "pics": False,
                                                       "keep_name": False},
                              "classic:lower_third": {"fn": "lower_third", "style": "classic", "mod": "studio.motion", "bundle": [], "inline": "classic",
                                                      "win": None, "poster_t": None, "args": {"kicker": "A", "text": "B"}, "layout": "over",
                                                      "kind": "labels", "name": "Lower third"}}})
A0 = AI.entry("flighttest:ft_bignum")
ok(A0 and A0["win"]["file"] == AI._rel(REEL) and A0["sample"] == {"value": 25, "text": "% CHANCE"} and A0["from"] == [],
   "before the first index the Catalog comes straight from public.json (A shape, sample from its args)")
p0, ph0 = AI.poster_urls(A0)
ok(p0 and p0.startswith("/api/animbuilder/thumb/p_") and ph0 == "/api/animbuilder/thumb/neutral.jpg", f"poster_urls: a p_ reel poster + the neutral still ({p0})")

# ================================================================== 3 the synthetic projects
print("3 my videos (a synthetic finished project in 2 parts + one in the making):")
SLUG = "abzz-video-0001"
pd = os.path.join(PROJ, SLUG)
shots = [{"id": 1, "start": 0.0, "kind": "video", "template": {"type": "ft_bignum", "value": 25, "text": "% CHANCE"}},
         {"id": 2, "start": 5.0, "kind": "video", "template": {"type": "lower_third", "kicker": "FIELD NOTE", "text": "Somewhere"}},
         {"id": 3, "start": 10.0, "kind": "video", "template": {"type": "gh_stamp", "kind": "confirmed"}},
         {"id": 4, "start": 14.0, "kind": "video", "template": {"type": "gh_stamp", "kind": "rumour"}},
         {"id": 5, "start": 18.0, "kind": "video"}]
base = {"motion": True, "theme": "flighttest", "style": "flighttest", "cuts_only": True}
wj(os.path.join(pd, "plan.json"), dict(base, shots=shots))
wj(os.path.join(pd, "words.json"), {"duration": 22.1, "words": words([("about", 1.5), ("25", 2.0), ("percent", 2.4)])})
wj(os.path.join(pd, "job.json"), {"id": "zz1", "slug": SLUG, "title": "ZZ test video one", "status": "done", "options": {"style": "flighttest"}})
wj(os.path.join(pd, "parts.json"), {"parts": 2})
wj(os.path.join(PROJ, SLUG + "_p1", "plan.json"), dict(base, shots=[dict(s) for s in shots[:2]]))
wj(os.path.join(PROJ, SLUG + "_p1", "words.json"), {"duration": 9.6, "words": words([("about", 1.5), ("25", 2.0), ("percent", 2.4)])})
wj(os.path.join(PROJ, SLUG + "_p1", "sources.json"), {"1": {"file": "media/a.mp4", "kind": "video"}, "2": {"file": "media/b.mp4", "kind": "video"}})
wj(os.path.join(PROJ, SLUG + "_p2", "plan.json"), dict(base, shots=[dict(s, start=s["start"] - 10.0) for s in shots[2:]]))
wj(os.path.join(PROJ, SLUG + "_p2", "words.json"), {"duration": 12.1, "words": words([("then", 1.0)])})
wj(os.path.join(PROJ, SLUG + "_p2", "sources.json"), {str(i): {"file": "media/c.mp4", "kind": "video"} for i in (3, 4, 5)})
FIN = os.path.join(pd, "out", SLUG + "_sd.mp4")
video(FIN, frames=300 + 375)                            # ceil((9.6 + .4) x 30) + ceil((12.1 + .4) x 30)
SLUG2 = "abzz-video-0002"
wj(os.path.join(PROJ, SLUG2, "plan.json"), dict(base, shots=[{"id": 1, "start": 0.0, "kind": "video",
                                                                "template": {"type": "ft_bignum", "value": 7, "text": "DAYS"}}]))
wj(os.path.join(PROJ, SLUG2, "job.json"), {"id": "zz2", "slug": SLUG2, "title": "ZZ test video two", "status": "running", "created": time.time()})
wj(os.path.join(PROJ, "_abzz_scratch", "plan.json"), dict(base, shots=shots))       # scratch: skipped
ok(AI._project_slugs() == [SLUG, SLUG2], f"eligible projects: no _x / _p<k> folders ({AI._project_slugs()})")
vp = AI.video_part(SLUG)
ok(vp and vp["status"] == "done" and vp["timing"] == "ceil" and vp["frames"] == 675 and vp["parts"] == 2, f"finished, ceil rule ({vp and vp['timing']}, {vp and vp['frames']} frames)")
rows = {r["shot"]: r for r in vp["rows"]}
ok(len(rows) == 4 and 5 not in rows, "4 template instances (the plain shot is none)")
ok(rows[1]["moved"] and abs(rows[1]["a"] - 1.75) < 0.01 and abs(rows[1]["b"] - 4.75) < 0.01,
   f"ft_bignum moved onto '25' (tplsync: 0.25 s before the word): {rows[1]['a']}-{rows[1]['b']}")
ok(abs(rows[2]["a"] - (5 + 1 / 30)) < 0.01 and abs(rows[2]["b"] - (5 + 1 / 30 + 3.0)) < 0.01 and not rows[2]["moved"],
   f"lower_third on the cut, one frame in, 3 s long: {rows[2]['a']}-{rows[2]['b']}")
ok(abs(rows[3]["a"] - (10 + 1 / 30)) < 0.01 and abs(rows[4]["a"] - (14 + 1 / 30)) < 0.01, f"part 2 offset = 300 frames / 30 = 10.0 s ({rows[3]['a']})")
ends = {1: 5.0, 2: 10.0, 3: 14.0, 4: 18.0}
ok(all(ends[k] - 5.0 <= r["a"] - 0.0 and r["b"] <= ends[k] - 0.1 + 1e-6 and r["a"] >= [0, 0, 5, 10, 14][k] for k, r in rows.items()),
   "every window inside its shot (never before it, 0.1 s before the next cut with cuts_only)")
vp2 = AI.video_part(SLUG2)
ok(vp2 and vp2["status"] == "making" and vp2["rows"] and vp2["rows"][0]["a"] is None, "a video still being made: In the making, no times")
# a borrowed template whose style's CSS is missing from the part page = it never showed (built before borrow_theme)
page_no = '<div data-start="0.033"></div>'
rule = AI._first_rule(M.THEMES["gamehype"]["css"])
okd, why = AI._rendered(M, K, {"type": "gh_stamp"}, {"id": 3}, {}, page_no, "flighttest", set())
okd2, _ = AI._rendered(M, K, {"type": "gh_stamp"}, {"id": 3}, {}, page_no + rule, "flighttest", set())
okd3, why3 = AI._rendered(M, K, {"type": "gh_stamp"}, {"id": 3}, {}, "", "flighttest", {3})
okd4, why4 = AI._rendered(M, K, {"type": "bubbles", "label_a": "x"}, {"id": 9}, {}, "", "flighttest", set())
ok(not okd and okd2 and not okd3 and not okd4, f"dropped: borrowed CSS missing ({why}), a doctor shot ({why3}), a missing required param ({why4})")

# ================================================================== 4 the probe on a temp member style
print("4 a member style's probe:")
SID = "abzz_probe_style"
sd = os.path.join(U.DIR, SID)
os.makedirs(os.path.join(sd, "hf"))
open(os.path.join(sd, "hf", "marker.txt"), "w").write("keep me")
wj(os.path.join(sd, "request.json"), {"id": SID, "name": "ZZ Probe Style", "niche": "test", "notes": "", "files": [], "status": "ready",
                                      "stage": "done", "pct": 100, "detail": "", "created": time.time()})
THEME_PY = '''import os, shutil
THEME = {"accent": "#33AAFF", "hl_h": "100%", "faces": [], "css": ".abzzbox{position:absolute;left:100px;top:100px;color:#fff;background:#123456}"}


def _m():
    from studio import motion as M
    return M


def abzz_probe_style_box(ctx, t0, dur, text, pos="bl"):
    """a dark box with a short text in a corner of the footage"""
    ctx.clip(f'<div class="abzzbox">{text}</div>', t0, dur)


def abzz_probe_style_count(ctx, t0, dur, value, label=""):
    """a number counts up with a label under it"""
    ctx.clip(f'<div class="abzzbox">{value} {label}</div>', t0, dur)


TEMPLATES = [abzz_probe_style_box, abzz_probe_style_count]
STYLE = {"name": "ZZ Probe Style", "niche": "test", "tagline": "", "description": "", "templates": ["Box", "Count"], "formats": ["long"],
         "plan": {}, "shot_len": "3-5", "planner": "STYLE: ZZ\\n- abzz_probe_style_box and abzz_probe_style_count\\n"}


def demo(hf):
    M = _m()
    shutil.rmtree(hf, ignore_errors=True)
    os.makedirs(hf)
    ctx = M.Ctx(hf, theme="abzz_probe_style")
    abzz_probe_style_box(ctx, 0.0, 3.0, "HELLO THERE", pos="tl")
    abzz_probe_style_count(ctx, 3.0, 2.5, 1250, label="units")
    open(os.path.join(hf, "index.html"), "w").write(M.page(ctx, 5.5))
'''
open(os.path.join(sd, "theme.py"), "w", encoding="utf-8").write(THEME_PY)
video(os.path.join(sd, "preview.mp4"), secs=5.5)
pr = AI.probe(SID)
names = [c["fn"] for c in pr.get("calls") or []]
ok(names == ["abzz_probe_style_box", "abzz_probe_style_count"] and pr.get("match") is True and abs((pr.get("total") or 0) - 5.5) < 1e-6,
   f"calls + total, matching the 5.5 s preview ({names}, {pr.get('total')}, {pr.get('error') or ''})")
c0 = (pr.get("calls") or [{}])[0]
ok(c0.get("args") == {"text": "HELLO THERE", "pos": "tl"} and c0.get("t0") == 0.0 and c0.get("dur") == 3.0, f"args captured JSON-able ({c0.get('args')})")
ok(open(os.path.join(sd, "hf", "marker.txt")).read() == "keep me" and os.listdir(os.path.join(sd, "hf")) == ["marker.txt"],
   "the style's own hf/ untouched (the demo got a temp dir)")
video(os.path.join(sd, "preview.mp4"), secs=8)
pr2 = AI.probe(SID)
ok(pr2.get("calls") and pr2.get("match") is False, "a preview of another length: no match (no windows)")
video(os.path.join(sd, "preview.mp4"), secs=5.5)

# ================================================================== 5 fingerprint
print("5 fingerprint:")
fp0 = AI.fingerprint()
ok(AI.fingerprint() == fp0, "stable while nothing changes")
seen = {fp0}
for what, p in (("plan.json", os.path.join(pd, "plan.json")), ("the finished video", FIN), ("theme.py", os.path.join(sd, "theme.py")),
                ("public.json", AI.PUBLIC)):
    touch(p)
    f = AI.fingerprint()
    ok(f not in seen, f"changes on a {what} touch")
    seen.add(f)
f1 = AI.fingerprint()
jf = os.path.join(PROJ, SLUG2, "job.json")
j2 = json.load(open(jf, encoding="utf-8"))
wj(jf, dict(j2, stage="render", pct=40))
ok(AI.fingerprint() == f1, "a progress update in job.json changes nothing")
st0 = os.stat(jf)
wj(jf, dict(j2, status="done"))
os.utime(jf, ns=(st0.st_atime_ns, st0.st_mtime_ns))     # both writes in ONE clock tick (forced: Windows stamps mtime per ~1-16 ms tick)
ok(AI.fingerprint() != f1, "the request marked done changes it (In the making -> finished) - also when both writes share one mtime")
wj(jf, dict(j2, status="xxxx"))                         # "open", the same length as "done"
_young = time.time_ns() + 3600 * 10 ** 9                # stamped an hour ahead: still "young" (< RACY_NS) at the read below
os.utime(jf, ns=(_young, _young))                       # however long this process stalls first (a stall >= 2 s cached it: a load-only FAIL)
f2 = AI.fingerprint()
st0 = os.stat(jf)
wj(jf, dict(j2, status="done"))
os.utime(jf, ns=(st0.st_atime_ns, st0.st_mtime_ns))
ok(os.path.getsize(jf) == st0.st_size and AI.fingerprint() != f2,
   "marked done with the same size AND the same mtime: a job.json that young is read again (never cached on its stat alone)")
old = time.time() - 3600
os.utime(jf, (old, old))
AI.fingerprint()
_reads, _J0 = [], AI._J
AI._J = lambda p_: (_reads.append(os.path.normcase(p_)), _J0(p_))[1]
try:
    f3a, f3b = AI.fingerprint(), AI.fingerprint()
finally:
    AI._J = _J0
ok(f3a == f3b and os.path.normcase(jf) not in _reads, "a settled job.json (written > 2 s before) is read once, then cached: still a stat pass")
wj(jf, j2)
parts = AI._fp_parts()
ok(set(parts) >= {"public", f"style:{SID}", f"video:{SLUG}", f"video:{SLUG2}"} and not any("_p1" in k or "scratch" in k for k in parts),
   f"one sha per part ({sorted(parts)})")

# ================================================================== 6 the index job
print("6 the index job:")
seen_prog = []
_wi = AI._write_index


def _rec_write(d):
    seen_prog.append(dict(d.get("progress") or {}))
    _wi(d)


AI._write_index = _rec_write
t0 = time.time()
rc = AI.run_index(cut=False, log=lambda *a: None)
AI._write_index = _wi
idx = AI.index_data()
ok(rc == 0 and idx.get("fingerprint") == AI.fingerprint() and idx.get("v") == 1, f"rc 0, index.json with the current fingerprint ({time.time() - t0:.1f} s)")
ok(any(p.get("running") and p.get("phase") == "videos" for p in seen_prog) and idx["progress"].get("running") is False
   and idx["progress"].get("phase") == "done", f"progress written as it goes ({[p.get('phase') for p in seen_prog][:8]}), done at the end")
ok(not [x for x in os.listdir(AI.DIR) if ".tmp" in x], "written atomically (no temp file left)")
an = idx["animations"]
ok("flighttest:ft_bignum" in an and "flighttest:lower_third" in an and "gamehype:gh_stamp" in an and "flighttest:gh_stamp" not in an,
   "keys: native (flighttest:ft_bignum, flighttest:lower_third) + borrowed (gamehype:gh_stamp)")
gs = an.get("gamehype:gh_stamp") or {}
ok(gs.get("uses") == 2 and gs.get("videos") == {SLUG: 2} and gs.get("variants", {}).get("kind") == ["confirmed", "rumour"],
   f"dedupe: 2 uses -> 1 key, variants kind ({gs.get('uses')}, {gs.get('variants')})")
bn = an.get("flighttest:ft_bignum") or {}
ok(bn.get("uses") == 2 and set(bn.get("videos") or {}) == {SLUG, SLUG2} and len(bn.get("examples") or []) == 1
   and bn["examples"][0]["slug"] == SLUG and bn["from"] == ["video"], "ft_bignum: 2 uses in 2 videos, ONE example (the video in the making has none)")
ok(bn.get("win") and bn["win"]["how"] == "public" and bn.get("sample") == {"value": 25, "text": "% CHANCE"}, "the public window stays; sample = the own example's params")
ex = bn["examples"][0]
ok(ex["id"].startswith("e_") and len(ex["id"]) == 14 and ex["size"] == os.path.getsize(FIN) and ex["title"] == "ZZ test video one",
   "example: content-addressed id, file size / mtime, the video's title")
ok(idx["videos"][SLUG]["status"] == "done" and idx["videos"][SLUG2]["status"] == "making" and idx["videos"][SLUG]["keys"] == 3,
   "videos: done (3 keys) + In the making")
ps = an.get(f"{SID}:abzz_probe_style_box") or {}
ok(ps.get("from") == ["style"] and (ps.get("win") or {}).get("how") == "probe" and ps["win"]["a"] == 0.0 and ps.get("args", {}).get("text") == "HELLO THERE",
   f"my style: its animations with probe windows + args ({ps.get('win')})")
ok(idx["styles"].get(SID, {}).get("user") is True and idx["styles"][SID]["src"] == "mystyle" and idx["styles"][SID]["n"] == 2, "my style in styles (user, mystyle, 2)")
ok(len(an) > 150 and an.get("classic:lower_third", {}).get("src") == "classic", f"the public catalog this PC has ({len(an)} keys incl. classic)")
# a second job exits on the lock; a dead pid's lock is taken over
holder = subprocess.Popen([sys.executable, "-c", "import time; time.sleep(30)"])
try:
    json.dump({"pid": holder.pid, "started": time.time()}, open(os.path.join(AI.DIR, ".index.lock"), "w"))
    ok(AI.running() == holder.pid, "running() = the live lock holder")
    ok(AI.run_index(cut=False, log=lambda *a: None) == 2, "a second job (in-process) exits on the lock")
    env = dict(os.environ)
    r = subprocess.run([sys.executable, "-m", "studio.animindex", "index", "--bg", "--no-cut"], cwd=ROOT, env=env, capture_output=True, text=True, timeout=120)
    ok(r.returncode == 2 and "already running" in (r.stdout + r.stderr), f"a second job (a real process) exits on the lock (rc {r.returncode})")
    ok(AI.spawn() is False, "spawn() does nothing while a job runs")
    # review ab-locks-pid-reuse: the same live pid, but the lock was written an hour BEFORE that process started (the PC gave a dead
    # job's pid to a new program after a shutdown) -> no job runs: progress stops spinning, spawn() and the console start one again
    json.dump({"pid": holder.pid, "started": time.time() - 3600}, open(os.path.join(AI.DIR, ".index.lock"), "w"))
    born = AI.proc_started(holder.pid)
    ok(born is not None and abs(born - time.time()) < 120, f"proc_started(): the live process's start time ({born and round(time.time() - born, 1)} s ago)")
    ok(AI.running() is None and AI.lock_alive(holder.pid, time.time()) and not AI.lock_alive(holder.pid, time.time() - 3600)
       and AI.lock_alive(holder.pid, None), "a lock whose pid a NEWER process got = not running (no 'started': the pid alone, as before)")
    pg = AI.index_data().get("progress") or {}
    ok(AI.progress().get("running") is False, f"  progress() says not running (the tab stops polling): {pg.get('running')} -> False")
    lk = AI._take_lock()
    ok(lk and (json.load(open(lk)) or {}).get("pid") == os.getpid(), "  _take_lock() takes it over")
    AI._drop_lock(lk)
finally:
    holder.kill()
    holder.wait()
dead = subprocess.Popen([sys.executable, "-c", "pass"])
dead.wait()
json.dump({"pid": dead.pid, "started": time.time() - 100}, open(os.path.join(AI.DIR, ".index.lock"), "w"))
ok(AI.running() is None, "a dead pid's lock = not running")
ok(AI.run_index(cut=False, log=lambda *a: None) == 0 and not os.path.exists(os.path.join(AI.DIR, ".index.lock")), "a dead pid's lock is taken over (and released)")
# spawn(): detached, low priority, the licence checked by the job itself, no crash loop
calls = []


class _P:
    def __init__(self, cmd, **kw):
        calls.append((cmd, kw))


_popen = subprocess.Popen
subprocess.Popen = _P
try:
    ok(AI.spawn() is False, "spawn(): nothing to do while the index is fresh")
    touch(os.path.join(pd, "plan.json"))
    ok(AI.spawn() is True and calls, "spawn(): a stale index starts the job")
    cmd, kw = calls[-1]
    ok("studio.animindex" in cmd and "--bg" in cmd and "index" in cmd and kw.get("cwd") == ROOT and "_YTA_LICENSE_OK" not in kw.get("env", {})
       and kw["env"].get("YTA_ANIMBUILDER_DIR") == AI.DIR, "  python -m studio.animindex index --bg, cwd = the repo, its own licence check, the same DIR")
    ok((kw.get("creationflags", 0) & 0x4000 and kw.get("creationflags", 0) & 0x08000000) if os.name == "nt"
       else (kw.get("start_new_session") and cmd[:3] == ["nice", "-n", "10"]), "  detached at low priority (BELOW_NORMAL + no window / nice 10 + own session)")
    json.dump({"fingerprint": AI.fingerprint(), "t": time.time(), "rc": 1}, open(os.path.join(AI.DIR, ".index.last"), "w"))
    n0 = len(calls)
    ok(AI.spawn() is False and len(calls) == n0, "no crash loop: the same fingerprint is not started again within 10 min of a failed run")
    ok(AI.spawn(force=True) is True, "  force starts it anyway")
finally:
    subprocess.Popen = _popen
try:
    os.remove(os.path.join(AI.DIR, ".index.last"))
except OSError:
    pass
touch(os.path.join(pd, "plan.json"))
t0 = time.time()
ok(AI.spawn() is True, "a REAL detached job starts (python -m studio.animindex index --bg --styles <temp>)")
while time.time() - t0 < 180:                              # done = .index.last of THIS run with its rc (the job may take a moment to start)
    last = AI._J(os.path.join(AI.DIR, ".index.last")) or {}
    if float(last.get("t") or 0) >= t0 - 1 and last.get("rc") is not None and not AI.running():
        break
    time.sleep(0.5)
idx = AI.index_data()
ok(idx.get("fingerprint") == AI.fingerprint() and idx.get("progress", {}).get("phase") == "done" and os.path.isfile(os.path.join(AI.DIR, "index.log"))
   and (AI._J(os.path.join(AI.DIR, ".index.last")) or {}).get("rc") == 0, f"  it finished on its own in {time.time() - t0:.1f} s: index.json fresh, index.log, rc 0")
ok("flighttest:ft_bignum" in idx.get("animations", {}) and f"{SID}:abzz_probe_style_box" in idx.get("animations", {}),
   "  with the temp style and the fixture public.json (the same isolation as this test)")
ok(len([x for x in os.listdir(AI._f("clips")) if x.endswith(".mp4")]) >= 3 if os.path.isdir(AI._f("clips")) else False,
   "  and it cut the clips of the best examples (phase 4)")
shutil.rmtree(AI._f("posters"), ignore_errors=True)         # start 7 / 8 from nothing
shutil.rmtree(AI._f("clips"), ignore_errors=True)
rc = AI.run_index(cut=False, log=lambda *a: None)
idx = AI.index_data()

# ================================================================== 7 posters
print("7 posters on demand:")
nff = {"n": 0, "cur": 0, "max": 0}
_ff0 = AI._ff
lk = threading.Lock()


def _count_ff(cmd, timeout=30):
    with lk:
        nff["n"] += 1
        nff["cur"] += 1
        nff["max"] = max(nff["max"], nff["cur"])
    try:
        time.sleep(0.3)
        return _ff0(cmd, timeout)
    finally:
        with lk:
            nff["cur"] -= 1


AI._ff = _count_ff
eid = idx["animations"]["flighttest:ft_bignum"]["examples"][0]["id"]
p1 = AI.poster(eid)
n1 = nff["n"]
p2 = AI.poster(eid)
ok(p1 and p1.endswith(eid + ".jpg") and os.path.getsize(p1) > 0 and n1 == 1 and nff["n"] == 1 and p2 == p1, "made once (one ffmpeg), then cached")
ok(AI.poster("e_ffffffffffff") is None and AI.poster("../etc") is None and AI.poster("x_000000000000") is None, "a name the data does not hand out -> None (404)")
nm = AI.poster("neutral")
ok(nm and os.path.basename(nm) == "neutral.jpg" and os.path.getsize(nm) > 0, "the neutral still")
_names0 = AI._names
broken = os.path.join(TMP, "broken.mp4")
open(broken, "wb").write(b"not a video")
fake = {"p_aaaaaaaaaaa1": (broken, 1.0), "p_aaaaaaaaaaa2": (FIN, 1.0), "p_aaaaaaaaaaa3": (FIN, 2.0), "p_aaaaaaaaaaa4": (FIN, 3.0)}
AI._names = lambda: fake
try:
    ok(AI.poster("p_aaaaaaaaaaa1") == nm and not os.path.exists(AI._f("posters", "p_aaaaaaaaaaa1.jpg")), "a broken source -> the neutral still")
    nff.update(n=0, max=0)
    res = {}
    th = [threading.Thread(target=lambda n=n: res.__setitem__(n, AI.poster(n))) for n in ("p_aaaaaaaaaaa2", "p_aaaaaaaaaaa3", "p_aaaaaaaaaaa4")]
    [t.start() for t in th]
    [t.join() for t in th]
    ok(nff["n"] == 3 and nff["max"] <= 2 and all(res[n] and res[n].endswith(n + ".jpg") for n in res), f"3 at once: at most 2 ffmpeg run together (max {nff['max']})")
finally:
    AI._names = _names0
    AI._ff = _ff0
pv = AI.poster(idx["videos"][SLUG]["poster"])
ok(pv and os.path.basename(pv).startswith("v_"), "the video group's poster (v_)")
pa, pph = AI.poster_urls(AI.entry("flighttest:ft_bignum"))
ok(pa == f"/api/animbuilder/thumb/{eid}.jpg", "poster_urls: the own example's poster first")

# ================================================================== 8 clip cutting
print("8 clip cutting:")
idx = json.load(open(AI._f("index.json"), encoding="utf-8"))
st = {}
n = AI._clips_phase(idx, st, lambda *a: None, lambda: None)
cl = [e for A in idx["animations"].values() for e in (A.get("examples") or [])[:1] if e.get("clip")]
ok(n >= 3 and len(cl) == n, f"{n} clips cut (the best example of each animation)")
cf = AI._f(cl[0]["clip"]) if cl else ""
d = AI._duration(cf) if cf else None
ok(cf and os.path.isfile(cf) and d and d <= 3.05 and os.path.isfile(AI._f("posters", cl[0]["id"] + ".jpg")), f"e_<h>.mp4 <= 3 s ({d} s) + its poster")
ok(os.path.normpath(AI.clip(cl[0]["id"]) or "") == os.path.normpath(cf) and AI.clip("e_ffffffffffff") is None and AI.clip("../x") is None, "clip(eid): the file, unknown -> None")
probe = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "stream=codec_type,width,height", "-of", "json", cf], capture_output=True, text=True).stdout
ok('"audio"' not in probe and '"width": 640' in probe, "640x360, muted")
for e in cl:
    os.remove(AI._f(e["clip"]))
    e["clip"] = None
lock = os.path.join(pd, f".render.{os.getpid()}.lock")
open(lock, "w").write("x")
n2 = AI._clips_phase(idx, st, lambda *a: None, lambda: None)
ok(n2 == 0 and not any(os.path.exists(AI._f("clips", e["id"] + ".mp4")) for e in cl), "a video with a fresh render lock is skipped")

# ================================================================== 9 window + read_range
print("9 the chunk route:")
ok(AI.window(eid) is None, "a fresh render lock -> None")
os.remove(lock)
w = AI.window(eid)
ok(w and os.path.normcase(w[0]) == os.path.normcase(os.path.abspath(FIN)) and w[1] == os.path.getsize(FIN), "window(eid) = (the finished render, its size)")
data, s0, e0, size = AI.read_range(FIN, 0, None, cap=1000)
ok(len(data) == 1000 and (s0, e0, size) == (0, 999, os.path.getsize(FIN)), "a capped slice: start 0, end 999, size")
data, s0, e0, size = AI.read_range(FIN, 500, 599)
ok(len(data) == 100 and (s0, e0) == (500, 599) and data == open(FIN, "rb").read()[500:600], "bytes=500-599 exactly")
big = os.path.join(TMP, "big.bin")
open(big, "wb").write(os.urandom(3 * 2 ** 20 + 17))
data, s0, e0, size = AI.read_range(big, 10)
ok(len(data) == 2 * 2 ** 20 and s0 == 10 and e0 == 10 + 2 * 2 ** 20 - 1 and size == 3 * 2 ** 20 + 17, "an open range: one 2 MiB slice")
data, s0, e0, size = AI.read_range(big, size + 5)
ok(data == b"" and e0 < s0, "a start past the end: nothing (the route answers 416)")
ok(AI.window("e_ffffffffffff") is None and AI.window("../../x") is None and AI.window(None) is None, "unknown eid -> None")
touch(FIN, 3)
ok(AI.window(eid) is None, "a re-rendered file (changed mtime) -> None until the next index")

# ================================================================== 10 mine + draft
print("10 My animations + the draft:")
m = AI.mine_update(add=["gta_countdown:gta_countdown_versus", "not a key"], hide=["flighttest:lower_third"])
ok(m["added"].keys() == {"gta_countdown:gta_countdown_versus"} and m["hidden"].keys() == {"flighttest:lower_third"}, "add + hide (bad keys ignored)")
ok("added" in (AI.entry("flighttest:lower_third") or {}).get("from", []) or AI.entry("flighttest:lower_third").get("hidden"), "entry() applies mine.json")
m = AI.mine_update(remove=["gta_countdown:gta_countdown_versus"], unhide=["flighttest:lower_third"])
ok(not m["added"] and not m["hidden"], "remove + unhide")
AI.mine_update(add=["flighttest:ft_bignum"])
ok("added" in AI.entry("flighttest:ft_bignum")["from"], "an added key: from += added")
dr = AI.set_draft({"keys": ["flighttest:ft_bignum", "bad key"], "labels": {"flighttest:ft_bignum": "Big count"}, "colors": {"preset": "gta6"},
                   "name": "ZZ Mix"})
ok(dr and dr["keys"] == ["flighttest:ft_bignum"] and AI.draft()["labels"] == {"flighttest:ft_bignum": "Big count"} and dr.get("at"), "draft round trip")
ok(AI.mine()["added"].keys() == {"flighttest:ft_bignum"}, "the draft keeps My animations")
AI.set_draft(None)
ok(AI.draft() is None, "draft cleared")
try:
    AI.set_draft("x")
    ok(False, "a bad draft is refused")
except ValueError:
    ok(True, "a bad draft is refused")
out = subprocess.run([sys.executable, "-m", "studio.animindex", "list", "--all"], cwd=ROOT, capture_output=True, text=True, timeout=120).stdout
ok("flighttest:ft_bignum  Big number" in out and len([x for x in out.splitlines() if ":" in x]) == len(AI.animations()),
   "console list --all: one line per key")


def ai_list(*a):                                        # (2026-11-15 review 3) the console's list, in this process
    import contextlib, io
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        AI.main(["list", *a])
    return buf.getvalue()


an = AI.animations()                                    # once the member has My animations, list shows only those (as --mine): a
mine_k = {k for k, A in an.items() if A.get("from") and not A.get("hidden")}   # style's keys outside them were "no animation matches -
by_style = {}                                           # ... index builds the index" (the index HAD them), or hidden without a word
for k, A in an.items():                                 # when one of them was in My animations (borrow's refusal sends Claude to
    by_style.setdefault(A.get("style"), []).append(k)   # `list` for a style pack's keys)
st0 = next((s for s, ks in sorted(by_style.items(), key=lambda kv: str(kv[0])) if s and len(ks) >= 3 and not set(ks) & mine_k), None)
keys0 = sorted(by_style.get(st0) or [])
n0 = len(keys0)
o0 = ai_list("--style", str(st0))
ok(st0 and mine_k and "none of My animations matches" in o0 and f"{n0} other animations match: python -m studio.animbuilder list --all "
   f"--style {st0})" in o0 and "index builds the index" not in o0,
   f"list --style <a style none of My animations comes from>: says the default left out its {n0} and gives the --all form - never "
   f"'no animation matches - ... index builds the index' ({o0.strip()[-170:]})")
k1, k2 = (keys0 + ["x:y", "x:z"])[:2]
nm2 = " ".join(str((an.get(k2) or {}).get(f) or "zz") for f in ("name", "style_name")).lower()   # (words the search reads: always 2+)
AI.mine_update(add=[k1])
o1 = ai_list("--style", str(st0))
o1f = ai_list("--style", str(st0), "--search", nm2)
AI.mine_update(remove=[k1])
ok(o1.startswith(k1) and f"{n0 - 1} more animations match outside My animations" in o1 and f"python -m studio.animbuilder list --all --style "
   f"{st0} lists every one" in o1, f"...one of them in My animations: that one, then how many more match and the --all form ({o1.strip()[-170:]})")
import re                                               # noqa: E402
q2 = nm2 if re.fullmatch(r"[\w:./,-]+", nm2) else f'"{nm2}"'
ok(f"python -m studio.animbuilder list --all --style {st0} --search {q2}" in o1f,
   f"...the --all form keeps every filter of the command, words in quotes ({o1f.strip()[-140:]})")
o2 = ai_list("--style", "zz_no_such_style")
ok("(no animation matches - python -m studio.animbuilder index builds the index)" in o2 and "--all" not in o2,
   f"...nothing matches anywhere: the index hint as before ({o2.strip()[-100:]})")
GET = """import sys, json
from studio import user_styles as U
U.DIR = sys.argv[1]
from studio import animindex as AI
AI.PUBLIC = sys.argv[2]
a = AI.animations(); e = AI.entry("flighttest:ft_bignum"); AI.public(); AI.index_data(); AI.styles_view(); AI.videos_view()
AI.fingerprint(); AI.progress(); AI.running(); AI.poster_urls(e); AI.window("e_ffffffffffff"); AI.clip("e_ffffffffffff"); AI.mine(); AI.draft()
heavy = [m for m in ("studio.motion", "studio.styles", "studio.plan_gemini", "studio.plan_agents", "studio.hf_build") if m in sys.modules]
print(json.dumps({"n": len(a), "heavy": heavy}))
"""
r = subprocess.run([sys.executable, "-c", GET, U.DIR, AI.PUBLIC], cwd=ROOT, capture_output=True, text=True, timeout=120,
                   env=dict(os.environ, YTA_ANIMBUILDER_DIR=AI.DIR, YTA_ANIMBUILDER_PROJ=PROJ))
try:
    res = json.loads(r.stdout.strip().splitlines()[-1])
except (ValueError, IndexError):
    res = {"n": 0, "heavy": ["?"], "err": r.stderr[-300:]}
ok(res["n"] > 100 and res["heavy"] == [], f"the page's GET path imports no studio.motion / styles / plan_* ({res})")

# ================================================================== builder styles are never sources
print("a video made in an Animation Builder style:")
BID = "ab_zz_mix"
wj(os.path.join(U.DIR, BID, "request.json"), {"id": BID, "name": "ZZ Mix", "status": "ready", "created": time.time(),
                                              "anim_builder": {"v": 1, "picks": [
                                                  {"key": "flighttest:ft_bignum", "fn": "ft_bignum", "style": "flighttest", "w": "ab_zz_mix_bignum"},
                                                  {"key": "insolite:item_card", "fn": "item_card", "style": "insolite", "w": "item_card", "keep_name": True}],
                                                  "retired": [{"key": "gamehype:gh_stamp", "fn": "gh_stamp", "style": "gamehype", "w": "ab_zz_mix_stamp"}]}})
SLUG3 = "abzz-video-0003"
wj(os.path.join(PROJ, SLUG3, "plan.json"), dict(base, theme=BID, style=BID, shots=[
    {"id": 1, "start": 0.0, "kind": "video", "template": {"type": "ab_zz_mix_bignum", "value": 3, "text": "X"}},
    {"id": 2, "start": 4.0, "kind": "image", "template": {"type": "item_card", "caption": "Y"}},
    {"id": 3, "start": 8.0, "kind": "video", "template": {"type": "ab_zz_mix_stamp", "kind": "leak"}},
    {"id": 4, "start": 12.0, "kind": "video", "template": {"type": "lower_third", "text": "ZZ town"}},
    {"id": 5, "start": 16.0, "kind": "video", "template": {"type": "chapter", "text": "ZZ part"}}]))
wj(os.path.join(PROJ, SLUG3, "job.json"), {"id": "zz3", "slug": SLUG3, "title": "ZZ test video three", "status": "waiting"})
ok(f"style:{BID}" not in AI._fp_parts(), "the builder style is no part of the fingerprint (never a source)")
AI.run_index(cut=False, log=lambda *a: None)
an = AI.index_data()["animations"]
ok(SLUG3 in an["flighttest:ft_bignum"]["videos"] and SLUG3 in an.get("insolite:item_card", {}).get("videos", {})
   and SLUG3 in an.get("gamehype:gh_stamp", {}).get("videos", {}), "its wrappers (a retired one too) and its item_card count for the ORIGINAL keys")
ok(not [k for k in an if k.startswith(BID + ":")] and BID not in AI.index_data()["styles"], "no key / style of the builder style itself")
ok(SLUG3 in an.get("classic:lower_third", {}).get("videos", {}) and SLUG3 in an.get("classic:chapter", {}).get("videos", {}),
   "a base template in its video (lower_third, chapter) counts for its owner (classic:...) - never '<ab id>:lower_third' (review)")

# ================================================================== the end
shutil.rmtree(TMP, ignore_errors=True)
ok(_snap(REAL_US) == SNAP0, "the real user_styles/ listing is unchanged")
if N["bad"]:
    print(f"FAILED {N['bad']} of {N['ok'] + N['bad']} checks:")
    for f in FAILED:
        print("  - " + f)
    sys.exit(1)
print(f"ALL OK ({N['ok']} checks)")
