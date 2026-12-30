"""A style's own editing grammar (studio/stylekeys.py) + the Video Reaper preview THROUGH the renderer (2026-11-14). Two members'
reaps of a GTA 6 channel could not match it, and part of the gap was the renderer itself: every footage clip got its push / punch-ins
(1.04 -> 1.14 / 1.28 -> 1.40) the channel never uses, every cut a fade where the channel cuts hard (a shot's own "cut" fell through
to the fade), titles came in on the cut instead of on their word (tplsync's name list) and a style had no say over its UI sounds -
while app.reaper preview laid the demo's raw clips back to back, so compare_NN.jpg never showed any of it. Now a theme.py's STYLE
"plan" can set footage_motion, cut_mix + dissolve_len, lands and sfx_map (the video-reaper skill), every render path follows them,
and the preview is a real build (hf_build). Every check from 2 on fails on the code before this commit.

  .venv\\Scripts\\python.exe tools\\style_keys_selftest.py                -> "ALL OK (N checks)" or every failed check (exit 1)
  .venv\\Scripts\\python.exe tools\\style_keys_selftest.py --write-golden -> writes the golden copies that are MISSING into
                                                                            tools/style_keys_golden/ (never one that exists)
  STK_KEEP=1  keep the scratch projects (projects/_stk_*) and the temp folder

1. ABSENT KEYS = BYTE FOR BYTE. The golden copies were written with --write-golden from 2d5b3b3 (the code before the keys), before
   any edit: three real builds on ffmpeg test clips - a Deep Dive page (cuts only: templates on their words, a still, a card, a
   smash, a whip, a dip, a film burn, the engine's sounds), the plain renderer (its fade / push / zoom-through / whip cycle, light
   leaks, shape wipes, glitches, overlays, money rain, captions) and a reaped-style page with transitions (cuts_only false, templates,
   its own "fade" / "whip"). For each: the page, the export's camera (premiere._lf_motion), Premiere's V1 in-points + camera + V2
   windows (pic_longform), the sound brief's timeline (sounddesign.items), the render doctor's shot windows and the Fast export
   estimate. A wrong value of a key = a WARNING and the same page, byte for byte.
2. footage_motion: "none" (no scale tween on any clip, Premiere / CapCut get no camera), "push" (one 1.04 -> 1.14 over the shot, no
   punch-in), "push:1.8" (a creep from 1.0 at 1.8 % a second), "punch" (held framings, a jump at each ~3.4 s) - stills keep their own
   moves, and the export's camera = the page's own tweens frame by frame.
3. cut_mix + dissolve_len: a measured mix gives exactly that share of dissolves of that length (the clip starts early enough), the
   rest hard cuts, never the renderer's push / zoom-through / whip cycle; "on": "graphics" puts the dissolves on the cuts into / out
   of a template shot; "cuts" / "dissolves"; a cuts-only plan dissolves too; a shot's own whip stays; a shot's own "cut" is a hard cut
   in a plan with transitions (it fell through to the fade); render parts follow the WHOLE video's decision; Premiere / CapCut (V1
   in-points, V2 windows, the camera), the render doctor and the sound brief follow the same cuts.
4. lands: a chapter / title (on the cut by its name) lands on its word with "word" (per template, a part of its name, or every
   template), after a fixed delay with a number; "cut" keeps a number on the cut; a shot's at_word / on_cut still win; no footage =
   on the cut; the page and the sound brief follow it.
5. sfx_map: the engine's own sounds (a click on the chapter, nothing on a "none" template, an impact for "hit", the transitions'
   own keys); the sound brief marks every moment ("the style's sound: click"), its automatic draft places that sound and leaves a
   "none" moment silent, the gap filler does not ask for it; an unknown family = a WARNING and the usual sound.
6. app.reaper preview = a real render: a reaped style's demo (raw clips laid back to back by a foot() helper, stage titles in gaps,
   a callout on a clip) becomes a plan and goes through hf_build (projects/_reapprev_<id>) with the style's keys - its reel shows the
   renderer's real camera + cuts, the templates where the demo put them (on their word), research/preview.json says so; compare
   keeps working on the new reel; a demo the build cannot follow falls back to the demo page with a WARNING.
7. the docs: the video-reaper skill's build step names the five keys and their values, step 5 says the preview is a real render; the
   scaffold's STYLE points at the keys.
8. (2026-11-15 review) the preview keeps the demo's own footage timing: each shot clip shows at its cut what demo() laid there (the
   renderer's 0.3 s media start + 0.42 s lead and the demo's own data-media-start made up for), never slowed down (a short demo clip
   is held, not stretched); research/preview.json (R.PREVIEW_V) records where each template is drawn in the reel and the ones it left out;
   the preview says a template cut short at the next template's shot; compare prints a NOTE and done refuses, device by device, a
   template the reel does not show at its "ours" (also the later devices of a shared template). Every check of 8 fails on af9aab9.
   (2026-11-15 review 2) a template ON its shot's cut that plays the shot's own clip (a bg demo() left out, filled by hf_build with
   the pool clip) shows the demo's moment as well - it held the pool clip's first frame 0.3-0.72 s and then ran that late; that
   check fails on 3393dd8 (its fixture adds a 5th template to the timing demo; nothing else of 8 changes).
9. (2026-11-16, bug mwjmxkk5) an official GTA 6 pack shot (sources.json "gta6": "<video>:<s>") gets ONE slow push 1.00 -> 1.06 over
   its whole shot whatever the style's footage_motion ("none": no move on its clip; "push:<r>" stops at 1.06), its still the same
   push (never a picked still move), a pack HUD moment ("hud": true) the 1.2 % drift; every other clip as before; each official
   shot's media element ends with data-cam="pack"; the export's camera = the page frame by frame, and a page without the marker
   (rendered before the fix) keeps the camera it played. Fails on 354a446.
"""
import os as _yo, sys as _ys; _ys.path.insert(0, _yo.path.dirname(_yo.path.dirname(_yo.path.abspath(__file__))))  # licence: also when run by path
from yta_license import require as _yta_require; _yta_require()
import contextlib, io, json, math, os, random, re, shutil, struct, subprocess, sys, tempfile, types, wave

sys.dont_write_bytecode = True                                 # (loading the motion styles must not write into user_styles/)
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
os.chdir(ROOT)                                                 # hf_build reads projects/<slug> from the repo root
os.environ.pop("YTA_TPL_ON_CUT", None)                         # (the old-timing switch: never on in this test)
os.environ.pop("YTA_NO_AUTO_SFX", None)                        # the engine's own sounds ARE part of the page here
with contextlib.redirect_stdout(io.StringIO()):
    from studio import hf_build as HB, premiere as PR, tplsync as TS, sounddesign as SDM, renderdoctor as RD   # noqa: E402
    from studio import fastexport as FE, slice as SL, motion as M, user_styles as U                           # noqa: E402
    from app import reaper as R                                                                                 # noqa: E402
try:
    from studio import stylekeys as SK
except ImportError:                                            # the code before the keys
    SK = None
if getattr(HB, "WC", None):                                    # 2026-11-16 (bug mwjmxkk5): where a website card's zoom ends is
    HB.WC.card_zoom = lambda path, focus=None, zoom=None: {"z": 1.75, "origin": "80% 26%", "notes": []}   # studio/webcard.py's
#   (tools/web_card_selftest.py tests it); here a fixed answer - the zoom the goldens were written with - so they stay the "absent
#   keys = byte for byte" baseline, never a pixel rule run on this test's random rectangles (a Pillow update could move it)

GOLD = os.path.join(ROOT, "tools", "style_keys_golden")
WRITE = "--write-golden" in sys.argv
KEEP = os.environ.get("STK_KEEP") == "1"
TMP = tempfile.mkdtemp(prefix="style_keys_")
N, BAD = [0], []
MADE = []                                                      # scratch projects to remove at the end


def ok(cond, what):
    N[0] += 1
    if not cond:
        BAD.append(what)
    print(("  ok   " if cond else "  FAIL ") + what, flush=True)
    return bool(cond)


def near(a, b, tol=1e-3):
    return a is not None and b is not None and abs(float(a) - float(b)) <= tol


# ------------------------------------------------------------------ test media (ffmpeg / PIL, once)
CLIP = os.path.join(TMP, "clip.mp4")
PIC = os.path.join(TMP, "pic.png")
subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "lavfi", "-i", "testsrc2=size=640x360:rate=30", "-t", "9", "-c:v", "libx264",
                "-preset", "ultrafast", "-pix_fmt", "yuv420p", CLIP], check=True)
from PIL import Image, ImageDraw                                # noqa: E402
_im = Image.new("RGB", (2400, 1350), (70, 90, 120))
_dr = ImageDraw.Draw(_im)
_rnd = random.Random(7)
for _ in range(60):
    x_, y_ = _rnd.randrange(2400), _rnd.randrange(1350)
    _dr.rectangle([x_, y_, x_ + _rnd.randrange(30, 400), y_ + _rnd.randrange(30, 300)], fill=(_rnd.randrange(256), _rnd.randrange(256), _rnd.randrange(256)))
_im.save(PIC)
FILL = ["so", "we", "go", "on", "it", "is", "as", "to"]         # filler words: never a template's word (2 letters, no number)


def words_for(dur, anchors=()):
    """a filler word every 0.45 s + the anchors [(word, s)] (a template's word / number)"""
    out, t, i = [], 0.2, 0
    while t < dur - 0.3:
        out.append({"w": FILL[i % len(FILL)], "s": round(t, 3), "e": round(t + 0.3, 3)})
        t += 0.45
        i += 1
    for w, s in anchors:                                       # (a filler too close to an anchor goes; an anchor never does)
        out = [x for x in out if x.get("anchor") or abs(x["s"] - s) >= 0.3 - 1e-9]
        out.append({"w": w, "s": float(s), "e": round(float(s) + 0.3, 3), "anchor": True})
    return [{k: v for k, v in x.items() if k != "anchor"} for x in sorted(out, key=lambda x: x["s"])]


def project(slug, plan, shots, words, dur):
    """projects/<slug>: plan.json, sources.json (a clip / a picture per shot, none for "_src": None = nothing found), words.json and a
    silent voice-over"""
    hd = os.path.join(ROOT, "projects", slug)
    shutil.rmtree(hd, ignore_errors=True)
    os.makedirs(os.path.join(hd, "media"))
    MADE.append(hd)
    wav = os.path.join(hd, "voice.wav")
    with wave.open(wav, "w") as w_:
        w_.setnchannels(1); w_.setsampwidth(2); w_.setframerate(16000)
        w_.writeframes(struct.pack("<h", 0) * int(16000 * (dur + 0.5)))
    reg, out = {}, []
    for s in shots:
        s = json.loads(json.dumps(s))
        src = s.pop("_src", "clip")
        plat = s.pop("_plat", "web")                         # (a picture: "web" = an inset card, anything else = a full-frame still)
        more = s.pop("_reg", None) or {}                     # (2026-11-16: extra keys of its sources.json entry - "gta6": an official moment)
        if src == "clip":
            f = f"media/shot_{s['id']}.mp4"
            shutil.copy(CLIP, os.path.join(hd, f))
            reg[str(s["id"])] = {"platform": "youtube", "id": f"x{s['id']}", "title": "t", "channel": "Test channel", "file": f,
                                 "from": 0, "to": 9, "kind": "video", **more}
        elif src == "pic":
            f = f"media/pic_{s['id']}.png"
            shutil.copy(PIC, os.path.join(hd, f))
            reg[str(s["id"])] = {"platform": plat, "title": "t", "file": f, "kind": "image", "channel": "Test channel", **more}
        s.setdefault("kind", "image" if src == "pic" else "video")
        s.setdefault("queries", ["x"])
        s.setdefault("must_show", "x")
        s.setdefault("overlays", [])
        out.append(s)
    json.dump({**plan, "shots": out}, open(os.path.join(hd, "plan.json"), "w", encoding="utf-8"), indent=1)
    json.dump(reg, open(os.path.join(hd, "sources.json"), "w", encoding="utf-8"), indent=1)
    json.dump({"words": words, "duration": dur, "audio": wav}, open(os.path.join(hd, "words.json"), "w", encoding="utf-8"))
    return hd


def build(slug, env=None):
    """hf_build.build -> (page, its log)"""
    hd = os.path.join(ROOT, "projects", slug)
    shutil.rmtree(os.path.join(hd, "hf"), ignore_errors=True)
    old = {k: os.environ.get(k) for k in (env or {})}
    os.environ.update(env or {})
    buf = io.StringIO()
    try:
        os.chdir(ROOT)
        with contextlib.redirect_stdout(buf):
            HB.build(slug)
    finally:
        for k, v in old.items():
            if v is None:
                os.environ.pop(k, None)
            else:
                os.environ[k] = v
    return open(os.path.join(hd, "hf", "index.html"), encoding="utf-8").read(), buf.getvalue()


def plan_of(slug):
    return json.load(open(os.path.join(ROOT, "projects", slug, "plan.json"), encoding="utf-8"))


DA = {"accent": "#E8B04B", "background": "#0B1220", "text": "#FFFFFF"}


# ------------------------------------------------------------------ the three fixtures (the golden builds)
def fx_dd(keys=None, slug="_stk_dd", shots_fn=None):
    """Deep Dive, cuts only: a number on its word, a 7.5 s clip (a punch-in), a still, a chapter (on the cut by its name), a smash, a
    card, a pill on its word, a film burn, a whip, a dip every 3rd cut"""
    plan = {"subject": "Grasberg mine", "da": DA, "motion": True, "theme": "deepdive", "style": "deepdive", "cuts_only": True,
            "burns": 0, "wipes": 0, "glitch": False, "icons": False, "money_rain": False, "captions": False, "dip_every": 3,
            "burn_style": "leak", **(keys or {})}
    shots = [{"id": 1, "start": 0.0, "template": {"type": "glass_stat", "value": 2500000000, "prefix": "$", "label": "a year"}},
             {"id": 2, "start": 6.5},
             {"id": 3, "start": 14.0, "_src": "pic"},
             {"id": 4, "start": 18.0, "template": {"type": "chapter_line", "title": "The collapse"}},
             {"id": 5, "start": 22.0, "transition": "smash"},
             {"id": 6, "start": 25.0, "_src": None, "must_show": "Grasberg pit", "card": {"text": "The collapse"}},   # (its own card:
             #   a plain no-footage shot is held since 2026-11-23, channel-test item 7 - the golden card stays)
             {"id": 7, "start": 28.0, "template": {"type": "pill_label", "text": "Indonesia"}},
             {"id": 8, "start": 32.0, "burn": True},
             {"id": 9, "start": 35.0, "transition": "whip"},
             {"id": 10, "start": 38.0}]
    if shots_fn:
        shots = shots_fn(shots)
    words = words_for(41.2, [("2.5", 3.0), ("billion", 3.3), ("collapse", 19.6), ("Indonesia", 29.5)])
    project(slug, plan, shots, words, 41.2)
    return slug


def fx_plain(keys=None, slug="_stk_plain"):
    """the plain renderer (no motion theme): its transition cycle, light leaks every 3rd cut, a shape wipe, glitches, overlays,
    money rain, captions"""
    plan = {"subject": "x", "da": DA, "captions": True, "motion": False, "burns": 3, "wipes": 7, "glitch": True, "icons": False,
            "money_rain": True, **(keys or {})}
    shots = [{"id": 1, "start": 0.0, "overlays": [{"type": "lower_third", "kicker": "Report", "text": "Grasberg", "at": 0.8}]},
             {"id": 2, "start": 3.5},
             {"id": 3, "start": 7.0, "_src": "pic"},
             {"id": 4, "start": 10.5, "overlays": [{"type": "stat", "value": 2.5, "unit": "$B", "label": "revenue", "at": 0.6}]},
             {"id": 5, "start": 14.0, "_src": None, "card": {"text": "x"}},   # (its own card - the golden one; item 7)
             {"id": 6, "start": 17.5, "transition": "push"},
             {"id": 7, "start": 21.0},
             {"id": 8, "start": 24.5, "overlays": [{"type": "list", "kicker": "Metals", "items": [{"text": "Copper"}, {"text": "Gold"}],
                                                    "at": 0.5}]},
             {"id": 9, "start": 28.0},
             {"id": 10, "start": 34.0},
             {"id": 11, "start": 36.5}]
    project(slug, plan, shots, words_for(39.2), 39.2)
    return slug


def fx_reaped(keys=None, slug="_stk_reaped", shots_fn=None):
    """a reaped style's way: templates over footage, cuts_only false, its own "fade" on most shots (the reaps' planner text) + a whip"""
    plan = {"subject": "GTA", "da": DA, "motion": True, "theme": "documentary", "style": "documentary", "cuts_only": False,
            "burns": 0, "wipes": 0, "glitch": False, "icons": False, "money_rain": False, "captions": False, **(keys or {})}
    shots = [{"id": 1, "start": 0.0, "template": {"type": "serif_title", "title": "Origins", "sub": "Chapter 1"}, "transition": "fade"},
             {"id": 2, "start": 4.0, "transition": "fade"},
             {"id": 3, "start": 6.5, "template": {"type": "name_lower", "name": "Rob Nelson", "role": "Co-studio head"}, "transition": "fade"},
             {"id": 4, "start": 11.0, "_src": "pic", "transition": "fade"},
             {"id": 5, "start": 14.0, "transition": "whip"},
             {"id": 6, "start": 17.0, "template": {"type": "gold_counter", "value": 900, "prefix": "$", "suffix": "M"}, "transition": "fade"},
             {"id": 7, "start": 21.5},
             {"id": 8, "start": 25.0, "_src": None, "card": {"text": "x"}},   # (its own card - the golden one; item 7)
             {"id": 9, "start": 28.0}]
    if shots_fn:
        shots = shots_fn(shots)
    words = words_for(33.2, [("Nelson", 8.2), ("900", 18.6)])
    project(slug, plan, shots, words, 33.2)
    return slug


def _r(x, n=6):
    return round(float(x), n) if isinstance(x, (int, float)) and not isinstance(x, bool) else x


def export_view(slug):
    """what the exports, the sound pass, the render doctor and the Fast export estimate read from the built project (JSON text)"""
    hd = os.path.join(ROOT, "projects", slug)
    plan = json.load(open(os.path.join(hd, "plan.json"), encoding="utf-8"))
    wd = json.load(open(os.path.join(hd, "words.json"), encoding="utf-8"))
    total = float(wd["duration"]) + 0.4
    job = types.SimpleNamespace(slug=slug, P=lambda *a: os.path.join(hd, *a))
    with contextlib.redirect_stdout(io.StringIO()):
        lm = PR._lf_motion(job)
    ctx = types.SimpleNamespace(job=job, words=wd["words"], dur=total, fps=30.0, w=1920, h=1080, notes=[], plain=[], chrome=[],
                                persist=[], S=SDM, slice=lambda st, en, lab: {"src": "final.mp4", "t0": float(st), "t1": float(en),
                                                                               "a": float(st), "name": lab, "rendered": True})
    with contextlib.redirect_stdout(io.StringIO()):
        v1, v2 = PR.pic_longform(ctx)

    def clip(c):
        cam = c.get("cam")
        out = {k: _r(v) for k, v in c.items() if k not in ("cam", "src", "cam_steps")}
        out["src"] = os.path.basename(str(c.get("src") or ""))
        if cam:
            out["cam"] = [[_r(x, 5) for x in cam(t)] for t in (c["t0"], (c["t0"] + c["t1"]) / 2, c["t1"] - 0.01)]
            out["steps"] = [_r(x) for x in c.get("cam_steps") or []]
        return out
    with contextlib.redirect_stdout(io.StringIO()):
        E, info, engine = SDM.items(slug)
        rd = RD._shots(slug)
    view = {
        "lf_motion": {str(k): [v[0] if not isinstance(v[0], dict) else v[0], _r(v[1]), _r(v[2])] for k, v in sorted(lm.items(), key=lambda x: str(x[0]))},
        "v1": [clip(c) for c in v1], "v2": [[_r(a), _r(b), lab] for a, b, lab in v2], "notes": ctx.notes,
        "items": [[_r(t, 4), k, w] for t, k, w in E], "info": info, "engine": engine,
        "doctor": [{k: (os.path.basename(v) if k == "clip" and v else _r(v)) for k, v in w.items()} for w in rd],
        "fast_share": _r(FE._share(plan, wd)),
    }
    return json.dumps(view, indent=1, sort_keys=True, ensure_ascii=False)


def gold(name, text=None):
    """--write-golden: write tools/style_keys_golden/<name> when it is missing (never over one); else -> the golden text"""
    p = os.path.join(GOLD, name)
    if WRITE:
        if os.path.exists(p):
            print(f"  --  {name} exists - kept as it is (golden copies are never rewritten)")
        else:
            os.makedirs(GOLD, exist_ok=True)
            open(p, "w", encoding="utf-8", newline="\n").write(text)
            print(f"  ++  {name} written")
        return text
    try:
        return open(p, encoding="utf-8").read()
    except OSError:
        return None


def first_diff(a, b):
    if a is None or b is None:
        return "no golden copy" if a is None else "no build"
    i = next((k for k in range(min(len(a), len(b))) if a[k] != b[k]), min(len(a), len(b)))
    return f"first difference at char {i}: golden {a[max(0, i - 80):i + 80]!r} / now {b[max(0, i - 80):i + 80]!r}"


def section(fn):
    """one numbered part: a crash is one FAIL line and the next part still runs (the code before the keys crashes in places)"""
    try:
        fn()
    except Exception as e:                                     # noqa: BLE001
        import traceback
        where = [x.strip() for x in traceback.format_exc().strip().splitlines() if x.strip().startswith("File ")][-1:]
        ok(False, f"{fn.__name__} stopped: {type(e).__name__}: {str(e)[:200]} ({where[0][:160] if where else ''})")


def scale_tweens(page, sid):
    return [(float(a), float(b), float(d), float(t)) for a, b, d, t in re.findall(
        r'tl\.fromTo\("#s%d",\{scale:([\d.]+)\},\{scale:([\d.]+),duration:([\d.]+),ease:"none"\},([\d.]+)\);' % sid, page)]


def fades(page, dur=None):
    rx = r'tl\.fromTo\("#s(\d+)",\{opacity:0\},\{opacity:1,duration:([\d.]+),ease:"power1\.inOut"\},([\d.]+)\);'
    return [(int(i), float(d), float(t)) for i, d, t in re.findall(rx, page) if dur is None or near(d, dur)]


def hard(page):
    return [int(i) for i, a, j, b in re.findall(r'tl\.set\("#s(\d+)",\{opacity:0\},([\d.]+)\);tl\.set\("#s(\d+)",\{opacity:1\},([\d.]+)\);', page)
            if i == j]


def clip_start(page, sid):
    m = re.search(r'<(?:video|img|div) id="s%d" class="clip (?:media|card)[^"]*" data-start="([\d.]+)"' % sid, page)
    return float(m.group(1)) if m else None


def sounds(page):
    return [(re.sub(r"-.*", "", f), float(t)) for t, f in
            re.findall(r'<audio id="fx\d+" class="clip" data-start="([\d.]+)"[^>]*src="audio/([^"]+)"', page)]


CTXP = types.SimpleNamespace(fps=30, w=1920, h=1080)


def cam_vs_page(slug, sid, ext=".mp4"):
    """the export's camera (premiere._lf_motion + _lf_cam) against the page's own tweens, frame by frame -> (worst scale error,
    jumps); (None, None) = the export gives that clip no camera (ext: the page's copy of the shot - ".png" for a still)"""
    job_ = types.SimpleNamespace(slug=slug, P=lambda *a: os.path.join(ROOT, "projects", slug, *a))
    with contextlib.redirect_stdout(io.StringIO()):
        lm_ = PR._lf_motion(job_)
    if sid not in lm_:
        return None, None
    mvd, cs, dur = lm_[sid]
    info = PR.probe(os.path.join(ROOT, "projects", slug, "hf", "media", f"s{sid}{ext}"))
    at, jumps = PR._lf_cam(mvd, cs, dur, info, CTXP)
    pg = PR.Page(os.path.join(ROOT, "projects", slug, "hf", "index.html"), 1920, 1080)
    el = pg.by_id[f"s{sid}"]
    f = max(1920 / info["v"]["w"], 1080 / info["v"]["h"])
    worst = 0.0
    for i in range(int(dur * 30)):
        t = cs + (i + 0.5) / 30
        worst = max(worst, abs(at(t)[0] / f - float(pg.value(el, "scale", t))))
    return worst, jumps


def pic_view(slug, total):
    """Premiere / CapCut's long-form model: (V1 in-point per shot id, V2 windows)"""
    hd = os.path.join(ROOT, "projects", slug)
    job = types.SimpleNamespace(slug=slug, P=lambda *a: os.path.join(hd, *a))
    wd = json.load(open(os.path.join(hd, "words.json"), encoding="utf-8"))
    ctx = types.SimpleNamespace(job=job, words=wd["words"], dur=total, fps=30.0, w=1920, h=1080, notes=[], plain=[], chrome=[], persist=[],
                                S=SDM, slice=lambda st, en, lab: {"src": "final.mp4", "t0": st, "t1": en, "a": st, "name": lab, "rendered": True})
    with contextlib.redirect_stdout(io.StringIO()):
        v1, v2 = PR.pic_longform(ctx)
    a_of = {int(re.search(r"shot (\d+)", c["name"]).group(1)): c["a"] for c in v1 if re.search(r"shot (\d+)", c.get("name") or "")}
    return a_of, v2


NO_OWN = lambda shots: [dict({k: v for k, v in s.items() if k != "transition"}, **({"transition": "whip"} if s["id"] == 5 else {}))
                        for s in shots]
BUILT = {}


def golden_builds():
    print("1. no style key = the page, the exports, the sound brief, the render doctor and the estimate as before (golden copies)")
    for name, fx in (("dd", fx_dd), ("plain", fx_plain), ("reaped", fx_reaped)):
        slug = fx()
        page, log = build(slug)
        view = export_view(slug)
        BUILT[name] = (page, view)
        gp, gv = gold(f"{name}.page.html", page), gold(f"{name}.export.json", view)
        if not WRITE:
            ok(gp == page, f"{name}: the page = its golden copy, byte for byte" + ("" if gp == page else f" - {first_diff(gp, page)}"))
            ok(gv == view, f"{name}: the exports' camera / V1 / V2, the sound brief, the render doctor, the estimate = the golden copy"
               + ("" if gv == view else f" - {first_diff(gv, view)}"))


def wrong_values():
    ok(SK is not None, "studio/stylekeys.py: the style's own grammar")
    res = []
    for key, bad in (("footage_motion", "zoomy"), ("cut_mix", {"cut": -1}), ("lands", {"chapter": "later"}),
                     ("sfx_map", {"chapter": "boing-boing"}), ("dissolve_len", "long"), ("captions_on_cards", "sometimes")):
        slug = fx_dd({key: bad, **({"cut_mix": "cuts"} if key == "dissolve_len" else {})}, slug="_stk_dd_bad")
        page, log = build(slug)
        same = page == BUILT["dd"][0] if key != "dissolve_len" else re.search(r'tl\.set\("#s2",\{opacity:0\}', page) is not None
        res.append((key, bool(same), "WARNING" in log))
    ok(all(s and w for _, s, w in res), f"a wrong value = a WARNING and the usual page, byte for byte ({res})")


def footage_motion():
    print("2. footage_motion: the camera on every footage clip")
    base = scale_tweens(BUILT["dd"][0], 2)
    ok(len(base) == 2 and base[1][0] == 1.28, f"(premise) the default: shot 2's 7.9 s clip gets the push + a punch-in - {base}")
    vids = [1, 2, 4, 5, 7, 8, 9, 10]
    slug = fx_dd({"footage_motion": "none"}, slug="_stk_fm_none",
                 shots_fn=lambda sh: [dict(s, _plat="photo") if s["id"] == 3 else s for s in sh])   # (shot 3: a full-frame still)
    page, log = build(slug)
    job = types.SimpleNamespace(slug=slug, P=lambda *a: os.path.join(ROOT, "projects", slug, *a))
    with contextlib.redirect_stdout(io.StringIO()):
        lm = PR._lf_motion(job)
    ok(not any(scale_tweens(page, s) for s in vids) and re.search(r'tl\.(fromTo|set)\("#s3",\{scale', page) is not None,
       '"none": no camera tween on any footage clip (the clip as filmed; a smash keeps its own slam); the still keeps its own move')
    ok(not any(s in lm for s in vids) and 3 in lm, '"none": Premiere / CapCut get no camera on the clips; the still keeps its move')
    d2 = 14.0 - 6.5 + HB.T                                     # shot 2's clip: its 7.5 s + the 0.42 s before its cut
    for fm, want, short_want, n_jumps in (("push", [(1.04, 1.14)], [(1.04, 1.14)], 0),
                                          ("push:1.8", [(1.0, round(1 + 0.018 * d2, 4))], [(1.0, round(1 + 0.018 * 4.42, 4))], 0),
                                          ("punch", [(1.04, 1.04), (1.28, 1.28)], [(1.04, 1.04)], 1)):
        slug = fx_dd({"footage_motion": fm}, slug="_stk_fm")
        page, log = build(slug)
        tw = [(a, round(b, 4)) for a, b, _, _ in scale_tweens(page, 2)]
        sh = [(a, round(b, 4)) for a, b, _, _ in scale_tweens(page, 7)]
        worst, jumps = cam_vs_page(slug, 2)
        good = (all(near(a, x, 2e-3) and near(b, y, 2e-3) for (a, b), (x, y) in zip(tw, want)) and len(tw) == len(want)
                and all(near(a, x, 2e-3) and near(b, y, 2e-3) for (a, b), (x, y) in zip(sh, short_want)) and len(sh) == len(short_want)
                and "{scale:1.4," not in page)
        ok(good and worst is not None and worst < 1e-6 and len(jumps) == n_jumps,
           f'"{fm}": shot 2 = {want} ({tw}), a short clip {short_want} ({sh}), never the default punch-in 1.28 -> 1.40; the Premiere / '
           f'CapCut camera = the page frame by frame (off {worst}, {n_jumps} jump: {jumps})')


def pack_camera():
    print("9. official GTA 6 pack shots (2026-11-16, bug mwjmxkk5): ONE slow push 1.00 -> 1.06 on every render path whatever the style's "
          "footage_motion (stills too), a pack HUD moment the 1.2 % drift; the export follows the page's data-cam marker (the golden "
          "pages of part 1 hold no pack shot: byte for byte as before)")

    def pack_shots(sh):                                    # shot 2 an official clip, 3 an official still, 10 a pack HUD clip
        more = {2: {"_reg": {"gta6": "trailer2:13.67"}}, 3: {"_plat": "youtube-frame", "_reg": {"gta6": "trailer2:41.00"}},
                10: {"_reg": {"gta6": "extended:770.03", "hud": True}}}
        return [dict(s, **more.get(s["id"], {})) for s in sh]

    def window(page, sid):
        m = re.search(r'<(?:video|img) id="s%d" class="clip media[^"]*" data-start="([\d.]+)" data-duration="([\d.]+)"' % sid, page)
        return (float(m.group(1)), float(m.group(2))) if m else (None, None)

    def tag(page, sid):
        m = re.search(r'<(?:video|img) id="s%d" [^>]*>' % sid, page)
        return m.group(0) if m else ""

    def lfm(slug):
        job_ = types.SimpleNamespace(slug=slug, P=lambda *a: os.path.join(ROOT, "projects", slug, *a))
        with contextlib.redirect_stdout(io.StringIO()):
            return PR._lf_motion(job_)
    d2 = 14.0 - 6.5 + HB.T                                 # shot 2's clip: its 7.5 s + the 0.42 s before its cut
    for fm in (None, "none", "push:1.8", "punch"):
        slug = fx_dd({"footage_motion": fm} if fm else None, slug="_stk_pack", shots_fn=pack_shots)
        page, log = build(slug)
        want2 = [] if fm == "none" else [(1.0, round(min(1 + 0.018 * d2, 1.06), 4) if fm == "push:1.8" else 1.06)]
        tw2, tw3, tw10 = ([(a, round(b, 4)) for a, b, _, _ in scale_tweens(page, i)] for i in (2, 3, 10))
        cs9, d9 = window(page, 9)
        want9 = [(s0, s1) for _a, _d, s0, s1 in SK.video_segments(fm, cs9, d9)] if cs9 is not None and SK else None
        tw9 = [(a, b) for a, b, _, _ in scale_tweens(page, 9)]
        same9 = want9 is not None and len(tw9) == len(want9) and all(near(a, x, 2e-3) and near(b, y, 2e-3) for (a, b), (x, y) in zip(tw9, want9))
        marks = (all(re.search(r' data-cam="pack"\s*/?>$', tag(page, i)) for i in (2, 3, 10))
                 and not any("data-cam" in tag(page, i) for i in (5, 9)))
        ok(tw2 == want2 and tw3 == [(1.0, 1.06)] and tw10 == ([] if fm == "none" else [(1.0, 1.012)]) and same9 and marks,
           f"footage_motion {fm!r}: the official clip {want2} ({tw2}), the official still (1.0, 1.06) ({tw3}), the pack HUD clip "
           f"{'none' if fm == 'none' else '(1.0, 1.012)'} ({tw10}); every other clip as before ({same9}); each official shot's media "
           f'element ends with data-cam="pack" ({marks})')
        lm = lfm(slug)
        pk = None if fm == "none" else "pack" if fm is None else f"pack:{fm}"
        w2, j2 = cam_vs_page(slug, 2)
        w3, j3 = cam_vs_page(slug, 3, ".png")
        w10, j10 = cam_vs_page(slug, 10)
        good = (lm.get(2, (None,))[0] == pk and lm.get(3, (None,))[0] == "pack" and w3 is not None and w3 < 1e-6 and j3 == []
                and ((w2, j2, w10, j10) == (None, None, None, None) if fm == "none" else
                     (lm.get(10, (None,))[0] == "hud" and all(w is not None and w < 1e-6 for w in (w2, w10)) and j2 == j10 == [])))
        ok(good, f"...the Premiere / CapCut / Fast export camera = the page frame by frame (clip {pk}: off {w2}, still: off {w3}, HUD: "
                 f"off {w10}; jumps {j2} {j3} {j10})")
        if fm in (None, "punch"):                          # a page built before the fix: the export keeps the camera it played
            open(os.path.join(ROOT, "projects", slug, "hf", "index.html"), "w", encoding="utf-8").write(page.replace(' data-cam="pack"', ""))
            lo = lfm(slug)
            vid = "video" if fm is None else f"video:{fm}"
            ok(lo.get(2, (None,))[0] == vid and lo.get(10, (None,))[0] == vid and isinstance(lo.get(3, (None,))[0], dict)
               and lm.get(2, (None,))[0] == pk,
               f"...a page with no data-cam marker (rendered before the fix) keeps its old camera in the export: the clip {vid}, the HUD "
               f"clip too, the still its picked move ({lo.get(2, (None,))[0]}, {lo.get(10, (None,))[0]}, {type(lo.get(3, (None,))[0]).__name__})")


def cut_mix():
    print("3. cut_mix + dissolve_len: how every cut comes in")
    slug = fx_reaped({"cut_mix": {"cut": 0.7, "dissolve": 0.3}, "dissolve_len": 0.55}, slug="_stk_mix", shots_fn=NO_OWN)
    page, log = build(slug)
    starts = {s["id"]: s["start"] for s in plan_of(slug)["shots"]}
    fd, hc = fades(page), hard(page)
    picked = sorted(i for i, _, _ in fd)
    ok(len(fd) == 2 and all(near(d, 0.55) and near(t, starts[i] - 0.55) for i, d, t in fd) and picked == [3, 8],
       f"a mix of 30 % dissolves over the 7 cuts it decides = 2 dissolves of 0.55 s ending on their cuts, spread evenly (cuts 2 and 6: "
       f"shots {fd})")
    ok(sorted(hc + picked) == [2, 3, 4, 6, 7, 8, 9] and len(hc) == 5, f"...the other 5 are hard cuts ({sorted(hc)})")
    ok('tl.fromTo("#s5",{x:1152,opacity:0.2}' in page and "{x:1920}" not in page and len(fd) == 2
       and not re.search(r'tl\.fromTo\("#s\d+",\{opacity:0\},\{opacity:1,duration:[\d.]+,ease:"power2\.out"\}', page),
       "...shot 5 keeps its own whip; never the renderer's push / zoom-through cycle")
    ok(fd and all(near(clip_start(page, i), starts[i] - 0.55) for i in picked) and hc
       and all(near(clip_start(page, i), starts[i] - HB.T) for i in hc if clip_start(page, i) is not None),
       "...a 0.55 s dissolve's clip starts 0.55 s before its cut (longer than the renderer's 0.42), a hard cut's as before")
    worst, _ = cam_vs_page(slug, picked[0]) if picked == [3, 8] else (None, None)
    ok(worst is not None and worst < 1e-6, f"...the export's camera on the dissolving clip starts with it ({worst})")
    a_of, v2 = pic_view(slug, 33.6)
    h0 = hc[0] if hc else None
    ok(picked == [3, 8] and near(a_of.get(3), PR.M_START + 0.55) and near(a_of.get(h0), PR.M_START + HB.T),
       f"Premiere / CapCut V1: the dissolving clip's in-point = 0.3 + 0.55, a hard cut's 0.3 + 0.42 ({a_of.get(3)}, {a_of.get(h0)})")
    tw_ = [(a, b, lab) for a, b, lab in v2 if lab in ("transition", "card") or "_" in lab]
    ok(picked == [3, 8] and all(any(near(a, starts[i] - 0.55, 0.1) and b >= starts[i] - 0.01 for a, b, _ in tw_) for i in picked)
       and not any(starts[i] - 0.5 < a < starts[i] - 0.01 for i in hc for a, b, _ in tw_),
       f"...V2 carries the finished video over each dissolve (from 0.55 s before its cut: the clip's fade, the card) and nothing before a "
       f"hard cut ({[(round(a, 2), round(b, 2), lab) for a, b, lab in tw_]})")
    ok(hc and 6 in hc and all(not (starts[6] - 0.5 < a < starts[6] - 0.01) for a, b, lab in v2 if "gold_counter" in lab)
       and any("gold_counter" in lab for a, b, lab in v2), "...a template on a hard cut is on V2 from its cut (no transition before it)")
    with contextlib.redirect_stdout(io.StringIO()):
        E, info, engine = SDM.items(slug)
        rd = RD._shots(slug)
    cl = {int(re.search(r"shot (\d+)", w).group(1)): w for t, k, w in E if k == "cut"}
    ok("hard cut" in cl.get(h0, "") and "dissolve 0.55 s" in cl.get(3, ""),
       f"the sound brief says which cut is hard and which dissolves ({cl.get(h0)!r} / {cl.get(3)!r})")
    lead = {int(w["id"]): w.get("lead") for w in rd}
    ok(near(lead.get(3), 0.55) and near(lead.get(h0), HB.T), f"the render doctor reads the same clip leads ({lead})")
    share_cut = FE._share(plan_of(slug), json.load(open(os.path.join(ROOT, "projects", slug, "words.json"), encoding="utf-8")))
    share_def = FE._share(plan_of("_stk_reaped"), json.load(open(os.path.join(ROOT, "projects", "_stk_reaped", "words.json"), encoding="utf-8")))
    ok(share_cut < share_def - 1e-6, f"the Fast export's estimate counts no transition on a hard cut ({share_cut:.4f} < {share_def:.4f})")
    for mix, want_f, want_d in (("dissolves", 7, 0.3), ("cuts", 0, None)):
        slug = fx_reaped({"cut_mix": mix, **({"dissolve_len": 0.3} if want_d else {})}, slug="_stk_mix2", shots_fn=NO_OWN)
        page, log = build(slug)
        fd = fades(page)
        ok(len(fd) == want_f and (not want_d or all(near(d, 0.3) and near(clip_start(page, i), starts[i] - HB.T) for i, d, _ in fd))
           and len(hard(page)) == 7 - want_f,
           f'"{mix}": {want_f} dissolves' + (f" of {want_d} s (the clip starts as before: 0.42 s ahead)" if want_d else "")
           + f", {7 - want_f} hard cuts ({len(fd)} / {len(hard(page))})")
    slug = fx_reaped({"cut_mix": {"cut": 3, "dissolve": 1, "on": "graphics"}}, slug="_stk_mix3", shots_fn=NO_OWN)
    page, log = build(slug)
    fd = sorted(i for i, _, _ in fades(page))
    ok(fd == [3, 6], f'"on": "graphics": 25 % = 2 dissolves, both on cuts into / out of a template shot (cuts 2-4, 6, 7: {fd})')
    slug = fx_dd({"cut_mix": "dissolves", "dissolve_len": 0.5}, slug="_stk_mix4")
    page, log = build(slug)
    fd = sorted(i for i, _, _ in fades(page, 0.5))
    ok(fd == [2, 3, 4, 6, 7, 8, 10] and 'tl.set("#s5",{opacity:0}' in page and 'tl.set("#s9",{opacity:0}' in page,
       f'a cuts-only style + "dissolves": every cut without its own transition dissolves 0.5 s (shots {fd}); the smash / whip stay cuts')
    own_cut = lambda shots: [dict(s, **({"transition": "cut"} if s["id"] == 4 else {})) for s in shots]
    slug = fx_reaped(slug="_stk_owncut", shots_fn=own_cut)
    page, log = build(slug)
    ok(4 in hard(page) and not any(i == 4 for i, _, _ in fades(page)),
       'a shot\'s own "transition": "cut" in a plan with transitions = a hard cut (it fell through to the fade)')
    slug = fx_reaped({"cut_mix": {"cut": 0.5, "dissolve": 0.5}, "dissolve_len": 0.5}, slug="_stk_parts", shots_fn=NO_OWN)
    page_whole, _ = build(slug)
    whole = sorted(i for i, _, _ in fades(page_whole))
    MADE.extend([os.path.join(ROOT, "projects", f"{slug}_p1"), os.path.join(ROOT, "projects", f"{slug}_p2")])
    with contextlib.redirect_stdout(io.StringIO()):
        SL.slice_project(slug, 2)
    p1, _ = build(f"{slug}_p1")
    p2, _ = build(f"{slug}_p2")
    ids2 = [s["id"] for s in plan_of(f"{slug}_p2")["shots"]]
    parts = sorted(i for i, _, _ in fades(p1) + fades(p2))
    ok(whole == [2, 4, 7, 9] and parts == whole and not re.search(r'tl\.(fromTo|set)\("#s%d",\{opacity' % ids2[0], p2),
       f"render parts dissolve where the whole video does ({parts} / {whole}), never a mix of their own; a part's first shot is the plain join")


def lands():
    print("4. lands: when a template comes on")
    sh = {"start": 10.0, "end": 16.0, "kind": "video", "template": {"type": "zz_chapter_title", "title": "The collapse"}}
    wd4 = [{"w": "so", "s": 10.2, "e": 10.4}, {"w": "the", "s": 11.0, "e": 11.2}, {"w": "collapse", "s": 11.6, "e": 12.0},
           {"w": "of", "s": 12.4, "e": 12.5}, {"w": "2.5", "s": 13.0, "e": 13.3}, {"w": "billion", "s": 13.3, "e": 13.6}]
    num = {"start": 10.0, "end": 16.0, "kind": "video", "template": {"type": "zz_stat", "value": 2500000000, "label": "a year"}}

    def place(s, lands=None, footage=True):
        try:
            return TS.place(s, wd4, footage=footage, lands=lands)[0]
        except TypeError:                                     # the code before the keys: no lands
            return None
    ok(TS.place(sh, wd4, footage=True)[0] == 10.0 and near(TS.place(num, wd4, footage=True)[0], 12.75),
       "(premise) a chapter / title: on the cut by its name; a number: on its number")
    ok(near(place(sh, {"chapter": "word"}), 11.35), f'{{"chapter": "word"}}: on its word, 0.25 s before "collapse" ({place(sh, {"chapter": "word"})})')
    ok(near(place(sh, "word"), 11.35), f'"word" for every template: the same ({place(sh, "word")})')
    ok(near(place(sh, {"zz_chapter_title": 0.4}), 10.4), f"a number: 0.4 s after the cut ({place(sh, {'zz_chapter_title': 0.4})})")
    ok(near(place(sh, {"chapter": 0.7, "zz_chapter_title": "word"}), 11.35), "the template's full name beats a part of it")
    ok(near(place(num, {"stat": "cut"}), 10.0), '"cut": a number stays on the cut (else on its number, 0.25 s before "2.5")')
    ok(near(place(dict(sh, template=dict(sh["template"], at_word="of")), {"chapter": "cut"}), 12.15)
       and place(sh, {"chapter": "word"}) is not None, "a shot's own at_word still wins")
    ok(near(place(dict(sh, template=dict(sh["template"], on_cut=True)), {"chapter": "word"}), 10.0)
       and place(sh, {"chapter": "word"}) is not None, "a shot's own on_cut still wins")
    ok(near(place(sh, {"chapter": "word"}, footage=False), 10.0), "a shot with no footage of its own: on the cut (the template IS its picture)")
    ok(near(place(sh, {"*": 0.6}), 10.6) and near(place(num, {"chapter": "word"}), 12.75),
       '"*" = every other template; a key it does not hold leaves it alone')
    slug = fx_dd({"lands": {"chapter": "word"}}, slug="_stk_lands")
    page, log = build(slug)
    m = re.findall(r'<div id="\w+" class="clip tpl[^"]*" data-start="([\d.]+)"[^>]*>\s*<div class="ddgrid">', page)
    ch0 = re.findall(r'<div id="\w+" class="clip tpl[^"]*" data-start="([\d.]+)"[^>]*>\s*<div class="ddgrid">', BUILT["dd"][0])
    ok(m and near(m[0], 19.35) and ch0 and near(ch0[0], 18.0), f"the page: the chapter lands on 'collapse' (19.35 s, was {ch0[:1]}): {m[:1]}")
    with contextlib.redirect_stdout(io.StringIO()):
        E, info, engine = SDM.items(slug)
    tl_ = [t for t, k, w in E if "chapter_line" in w]
    ok(tl_ and near(tl_[0], 19.35 + 0.15), f"the sound brief hears it there too ({tl_})")


def sfx_map():
    print("5. sfx_map: the UI sound on each template's entrance")
    s0 = sounds(BUILT["dd"][0])
    ok(any(f == "pop" and near(t, 18.2, 0.01) for f, t in s0) and any(f == "pop" and near(t, 2.95, 0.01) for f, t in s0),
       f"(premise) the default: a pop on every template's entrance - {[x for x in s0 if x[0] == 'pop']}")
    slug = fx_dd({"sfx_map": {"chapter": "click", "glass_stat": "none", "pill": "hit"}}, slug="_stk_sfx")
    page, log = build(slug)
    s1 = sounds(page)
    ok(any(f == "click" and near(t, 18.2, 0.01) for f, t in s1), f"the chapter's entrance: a click ({s1})")
    ok(not any(near(t, 2.95, 0.3) for f, t in s1) and any(near(t, 2.95, 0.3) for f, t in s0), "the glass stat (none): silent on purpose")
    ok(any(f == "impact" and near(t, 29.45, 0.01) for f, t in s1), '"hit" = an impact on the pill')
    slug = fx_reaped({"cut_mix": "cuts", "sfx_map": {"cut": "click"}}, slug="_stk_sfx2", shots_fn=NO_OWN)
    page, log = build(slug)
    s2 = sounds(page)
    st2 = {s["id"]: s["start"] for s in plan_of(slug)["shots"]}
    ok(sum(1 for f, t in s2 if f == "click" and any(near(t, st2[i] - 0.05, 0.02) for i in (2, 3, 4, 6, 7, 8, 9))) >= 5,
       f'"cut": "click" = a click on the hard cuts ({[x for x in s2 if x[0] == "click"]})')
    slug = fx_reaped({"cut_mix": "cuts"}, slug="_stk_sfx3", shots_fn=NO_OWN)
    page, log = build(slug)
    on_cut = lambda snds: [(f, t) for f, t in snds if f in ("whoosh", "swoosh", "impact")
                           and any(st2[i] - 0.5 <= t <= st2[i] + 0.1 for i in (2, 3, 4, 6, 7, 8, 9))]
    ok(not on_cut(sounds(page)) and on_cut(sounds(BUILT["reaped"][0])),
       f"hard cuts by the style: no whoosh / impact on them (the renderer's fades had them; shot 5 keeps its whip's) - {sounds(page)}")
    slug = fx_dd({"sfx_map": {"chapter": "click", "glass_stat": "none"}}, slug="_stk_sfx4")
    with contextlib.redirect_stdout(io.StringIO()):
        E, info, engine = SDM.items(slug)
    tpl = {re.search(r"template (\w+)", w).group(1): w for t, k, w in E if "template " in w}
    ok("the style's sound: click" in tpl.get("chapter_line", "") and "the style's sound: none" in tpl.get("glass_stat", "")
       and "the style's sound" not in tpl.get("pill_label", ""), f"the sound brief marks each moment ({tpl})")
    ok(any("sfx_map" in i for i in info), f"...and names the style's grammar once ({info})")
    sdir = os.path.join(ROOT, "projects", slug, "sound")
    try:
        with contextlib.redirect_stdout(io.StringIO()):
            SDM.auto(slug, apply_=False)
        cues = (json.load(open(os.path.join(sdir, "cues.json"), encoding="utf-8")) or {}).get("cues") or []
    except Exception as e:                                    # noqa: BLE001
        cues = [{"err": str(e)}]
    ok(any(c.get("file", "").startswith("click") and near(c.get("t"), 18.0 + 0.15, 0.05) for c in cues)
       and not any(near(c.get("t", -9), 2.75 + 0.15, 0.2) for c in cues),
       f"the automatic draft: a click on the chapter, nothing on the glass stat ({[(c.get('t'), c.get('file')) for c in cues][:14]})")
    try:                                                      # (the designers' cues with nothing on the glass stat's moment)
        d_ = json.load(open(os.path.join(sdir, "cues.json"), encoding="utf-8"))
        d_["cues"] = [c for c in d_.get("cues") or [] if not near(c.get("t", -9), 2.9, 0.45)]
        json.dump(d_, open(os.path.join(sdir, "cues.json"), "w", encoding="utf-8"))
    except (OSError, ValueError):
        pass
    with contextlib.redirect_stdout(io.StringIO()):
        miss = SDM.gaps(slug, sfx=True)
        ev = SDM.events(slug)
    ok(not any("glass_stat" in w for t, k, w in miss) and any("glass_stat" in w for t, k, w in ev),
       f"the gap filler leaves the 'none' moment silent (it does not ask for a sound there: {[w for t, k, w in miss][:4]})")


THEME_PY = '''import os
ID = "__ID__"
HERE = os.path.dirname(os.path.abspath(__file__))


def _m():
    from studio import motion as M
    return M


def __ID___title(ctx, t0, dur, text, kicker=""):
    M = _m()
    eid = ctx.clip(f'<div class="zzs-stage"></div><div class="zzs-title">{M.esc(text)}</div>', t0, dur, 14)
    ctx.js.append(f'tl.fromTo("#{eid} .zzs-title",{{opacity:0}},{{opacity:1,duration:0.3}},{t0:.3f});')


def __ID___callout(ctx, t0, dur, label, x=50, y=50, extra=None):
    M = _m()
    eid = ctx.clip(f'<div class="zzs-ring" style="left:{x}%;top:{y}%"></div><div class="zzs-lab">{M.esc(label)}</div>', t0, dur, 15)
    ctx.js.append(f'tl.fromTo("#{eid}",{{opacity:0}},{{opacity:1,duration:0.25}},{t0:.3f});')


TEMPLATES = [__ID___title, __ID___callout]
CSS = ".zzs-stage{position:absolute;inset:0;background:#1a0f22}.zzs-title{position:absolute;top:480px;width:1920px;text-align:center;color:#fff}"
THEME = {"accent": "#FF8AE8", "faces": [], "css": CSS}
STYLE = {"name": "Zz Preview", "niche": "test", "tagline": "t", "description": "d", "templates": ["Title", "Callout"], "formats": ["long"],
         "plan": {"burns": 0, "cuts_only": False, "wipes": 0, "glitch": False, "icons": False, "money_rain": False, "captions": False,
                  "footage_motion": "none", "cut_mix": "cuts"},
         "shot_len": "3-4", "planner": "STYLE: zz"}


def demo(hf):
    import shutil
    M = _m()
    shutil.rmtree(hf, ignore_errors=True)
    os.makedirs(hf, exist_ok=True)
    ctx = M.Ctx(hf, theme=ID)
    S = lambda f: os.path.join(HERE, "demo_src", f)
    t = [0.0]

    def foot(src, d):
        a = t[0]
        ctx.els.append(f'<video id="{ctx.uid("ft")}" class="clip full" data-start="{a:.3f}" data-duration="{d:.3f}" data-track-index="2" '
                       f'data-media-start="0" data-volume="0" muted playsinline src="{ctx.media(src)}"></video>')
        t[0] += d
        return a

    def gap(d):
        a = t[0]
        t[0] += d
        return a
    a = gap(3.0); __ID___title(ctx, a, 3.0, "ORIGINS")
    a = foot(S("a.mp4"), 4.0); __ID___callout(ctx, a + 1.0, 2.5, "FACE COVERED", x=40, y=30__EXTRA__)
    a = foot(S("b.mp4"), 3.5)
    a = gap(3.0); __ID___title(ctx, a, 3.0, "THE END")
    open(os.path.join(hf, "index.html"), "w", encoding="utf-8").write(M.page(ctx, t[0]))
'''
RENDERS = []
_REAL_RUN = subprocess.run


def make_style(sid, extra=""):
    for d in ("demo_src", "ref"):
        os.makedirs(os.path.join(U.DIR, sid, d), exist_ok=True)
    for n in ("a.mp4", "b.mp4"):
        shutil.copy(CLIP, os.path.join(U.DIR, sid, "demo_src", n))
    shutil.copy(CLIP, os.path.join(U.DIR, sid, "ref", "ref.mp4"))
    open(os.path.join(U.DIR, sid, "theme.py"), "w", encoding="utf-8").write(THEME_PY.replace("__ID__", sid).replace("__EXTRA__", extra))
    json.dump({"id": sid, "name": "Zz Preview", "niche": "test", "notes": "", "files": ["ref/ref.mp4"], "status": "running", "created": 1,
               "options": {"effort": "full"}}, open(os.path.join(U.DIR, sid, "request.json"), "w", encoding="utf-8"))
    MADE.append(os.path.join(ROOT, "projects", f"_reapprev_{sid}"))


def _fake_run(cmd, *a, **k):
    if isinstance(cmd, (list, tuple)) and "hyperframes" in cmd:          # the render itself: a stand-in reel of the page's length
        cwd = k.get("cwd") or os.getcwd()
        html = open(os.path.join(cwd, "index.html"), encoding="utf-8").read()
        dur = float(re.search(r'data-composition-id="main" data-start="0" data-duration="([\d.]+)"', html).group(1))
        RENDERS.append((cwd, html))
        return _REAL_RUN(["ffmpeg", "-y", "-v", "error", "-f", "lavfi", "-i", "testsrc2=size=640x360:rate=30", "-t", f"{dur:.3f}",
                          "-pix_fmt", "yuv420p", cmd[cmd.index("-o") + 1]], check=True)
    return _REAL_RUN(cmd, *a, **k)


def run_preview(sid):
    buf = io.StringIO()
    subprocess.run = _fake_run
    try:
        with contextlib.redirect_stdout(buf):
            R.preview(U.read(sid))
        err = None
    except BaseException as e:                                           # noqa: BLE001
        err = f"{type(e).__name__}: {str(e)[:300]}"
    finally:
        subprocess.run = _REAL_RUN
    return buf.getvalue(), err


def preview_through_hf_build():
    print("6. app.reaper preview: the demo goes through the renderer (hf_build) with the style's keys")
    U.DIR = os.path.join(TMP, "user_styles")
    sid = "zzs_prev"
    make_style(sid)
    out, err = run_preview(sid)
    cwd, html = RENDERS[-1] if RENDERS else (None, "")
    pj = os.path.join(ROOT, "projects", f"_reapprev_{sid}")
    ok(err is None and cwd and os.path.normcase(os.path.abspath(cwd)) == os.path.normcase(os.path.join(pj, "hf")),
       f"the reel is rendered from a real build: projects/_reapprev_{sid}/hf ({cwd}; {err or 'no error'})")
    ok('id="vig"' in html and re.search(r'<video id="s\d+" class="clip media"', html) is not None and 'class="clip full" data-start' not in html,
       "...its page is hf_build's (shot clips, the vignette), not the demo's raw clips laid back to back")
    pp = plan_of(f"_reapprev_{sid}") if os.path.isfile(os.path.join(pj, "plan.json")) else {}
    tps = [(s.get("start"), (s.get("template") or {}).get("type"), (s.get("template") or {}).get("text") or (s.get("template") or {}).get("label"))
           for s in pp.get("shots") or []]
    ok([x for x in tps if x[1]] == [(0.0, f"{sid}_title", "ORIGINS"), (3.0, f"{sid}_callout", "FACE COVERED"), (10.5, f"{sid}_title", "THE END")]
       and [x[0] for x in tps] == [0.0, 3.0, 7.0, 10.5], f"...the demo became a plan: its clips + gaps = shots, each template on its shot ({tps})")
    ok(pp.get("footage_motion") == "none" and pp.get("cut_mix") == "cuts" and pp.get("captions") is False,
       "...with the style's own plan keys (footage_motion, cut_mix), no captions (a demo has no voice-over)")
    ok(html and not re.search(r'tl\.fromTo\("#s\d+",\{scale:', html) and not re.search(r'tl\.fromTo\("#s\d+",\{opacity:0\},\{opacity:1', html)
       and len(hard(html)) == 3, '...so its reel shows the style\'s camera ("none": no push) and its cuts (3 hard cuts, no fade)')
    cal = re.search(r'<div id="\w+" class="clip tpl[^"]*" data-start="([\d.]+)"[^>]*><div class="zzs-ring"', html)
    tit = re.findall(r'<div id="\w+" class="clip tpl[^"]*" data-start="([\d.]+)"[^>]*><div class="zzs-stage"', html)
    ok(cal and near(cal.group(1), 4.0) and [float(x) for x in tit] == [0.0, 10.5] and 'id="vig"' in html,
       f"...the templates where the demo put them, now by the renderer's rules: the callout on its word at 4.0 s ({cal and cal.group(1)}), "
       f"the titles on their cuts ({tit})")
    try:
        pj_ = json.load(open(U.path(sid, "research", "preview.json"), encoding="utf-8"))
    except (OSError, ValueError):
        pj_ = {}
    ok(pj_.get("through") == "hf_build" and any("footage_motion" in x for x in pj_.get("keys") or []),
       f"research/preview.json: through hf_build, with the style's keys ({pj_.get('through')}, {pj_.get('keys')})")
    ok(os.path.isfile(U.path(sid, "preview.mp4")) and os.path.isfile(U.path(sid, "research", "reel_sheet.jpg")) and "hf_build" in out,
       "...preview.mp4 + the reel sheet as before, and the preview says it is a real render")
    os.makedirs(U.path(sid, "research"), exist_ok=True)
    json.dump({"devices": [{"name": "title", "template": f"{sid}_title", "ref": "ref@1.0", "ours": 1.0, "dur": 0.3},
                           {"name": "callout", "template": f"{sid}_callout", "ref": "ref@5.0", "ours": 4.5, "dur": 0.25}]},
              open(U.path(sid, "research", "devices.json"), "w", encoding="utf-8"))
    buf = io.StringIO()
    try:
        with contextlib.redirect_stdout(buf):
            R.compare(U.read(sid))
        cerr = None
    except BaseException as e:                                           # noqa: BLE001
        cerr = f"{type(e).__name__}: {e}"
    ok(cerr is None and os.path.isfile(U.path(sid, "research", "compare_01.jpg")) and pj_.get("through") == "hf_build",
       f"compare works on the real-render reel ({cerr or 'compare_01.jpg'})")
    bad = "zzs_prevbad"
    make_style(bad, extra=", extra=object()")
    out, err = run_preview(bad)
    try:
        pj_ = json.load(open(U.path(bad, "research", "preview.json"), encoding="utf-8"))
    except (OSError, ValueError):
        pj_ = {}
    ok(err is None and RENDERS and os.path.normcase(RENDERS[-1][0]) == os.path.normcase(U.path(bad, "hf")) and "WARNING" in out
       and pj_.get("through") == "demo", f"a demo the build cannot follow: the demo's own page + a WARNING ({pj_.get('through')}, {err})")


TIMING_PY = '''import os
ID = "__ID__"
HERE = os.path.dirname(os.path.abspath(__file__))


def _m():
    from studio import motion as M
    return M


def __ID___title(ctx, t0, dur, text):
    M = _m()
    eid = ctx.clip(f'<div class="zzt-stage"></div><div class="zzt-title">{M.esc(text)}</div>', t0, dur, 14)
    ctx.js.append(f'tl.fromTo("#{eid} .zzt-title",{{opacity:0}},{{opacity:1,duration:0.3}},{t0:.3f});')


def __ID___tracker(ctx, t0, dur, label):
    ctx.clip(f'<div class="zzt-trk">{_m().esc(label)}</div>', t0, dur, 15)


def __ID___callout(ctx, t0, dur, label):
    ctx.clip(f'<div class="zzt-cal">{_m().esc(label)}</div>', t0, dur, 16)


def __ID___stat(ctx, t0, dur, label):
    ctx.clip(f'<div class="zzt-stat">{_m().esc(label)}</div>', t0, dur, 17)


def __ID___scene(ctx, t0, dur, label, bg=None):
    if bg:                                             # (demo() leaves bg out: hf_build gives it the shot's own pool clip)
        ctx.bg(bg, t0, dur, move="none")
    ctx.clip(f'<div class="zzt-scene">{_m().esc(label)}</div>', t0, dur, 18)


TEMPLATES = [__ID___title, __ID___tracker, __ID___callout, __ID___stat, __ID___scene]
THEME = {"accent": "#FF8AE8", "faces": [], "css": ".zzt-stage{position:absolute;inset:0;background:#1a0f22}"}
STYLE = {"name": "Zz Timing", "niche": "test", "tagline": "t", "description": "d", "templates": ["Title"], "formats": ["long"],
         "plan": {"burns": 0, "cuts_only": False, "wipes": 0, "glitch": False, "icons": False, "money_rain": False, "captions": False,
                  "footage_motion": "none", "cut_mix": "cuts"},
         "shot_len": "3-4", "planner": "STYLE: zz"}


def demo(hf):
    import shutil
    M = _m()
    shutil.rmtree(hf, ignore_errors=True)
    os.makedirs(hf, exist_ok=True)
    ctx = M.Ctx(hf, theme=ID)
    S = lambda f: os.path.join(HERE, "demo_src", f)

    def foot(src, a, d, ms=0):
        ctx.els.append(f'<video id="{ctx.uid("ft")}" class="clip full" data-start="{a:.3f}" data-duration="{d:.3f}" data-track-index="2" '
                       f'data-media-start="{ms}" data-volume="0" muted playsinline src="{ctx.media(src)}"></video>')
    __ID___title(ctx, 0.0, 2.0, "ORIGINS")
    foot(S("c.mp4"), 2.0, 2.4)                        # 6 colours of 0.4 s each: red, lime, blue, yellow, magenta, cyan
    __ID___scene(ctx, 2.0, 2.4, "SCENE")               # on the colour clip's cut, its bg left out: it plays that clip itself
    foot(S("d.mp4"), 4.4, 6.0)
    __ID___tracker(ctx, 4.4, 6.0, "STEP 2 OF 5")       # on through the whole clip
    __ID___callout(ctx, 6.4, 2.0, "FACE COVERED")      # 2 s later on the same clip: a shot of its own
    __ID___stat(ctx, 6.5, 1.5, "COP MEMORY")           # 0.1 s after the callout: the renderer cannot draw it
    foot(S("c.mp4"), 10.4, 1.2, ms=1.2)                # the colour clip again, from 1.2 s in (yellow, magenta, cyan)
    __ID___title(ctx, 11.6, 2.0, "THE END")
    open(os.path.join(hf, "index.html"), "w", encoding="utf-8").write(M.page(ctx, 13.6))
'''
SEGS = [(255, 0, 0), (0, 255, 0), (0, 0, 255), (255, 255, 0), (255, 0, 255), (0, 255, 255)]


def _colour_at(f, t):
    """which of SEGS the frame of video f at t s shows (its index), None when it cannot be read"""
    r = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{max(0.0, t):.3f}", "-i", f, "-frames:v", "1", "-vf", "scale=32:18",
                        "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True)
    px = r.stdout
    if len(px) < 3:
        return None
    n = len(px) // 3
    avg = [sum(px[i::3]) / n for i in range(3)]
    return min(range(len(SEGS)), key=lambda k: sum((a - b) ** 2 for a, b in zip(avg, SEGS[k])))


def preview_timing():
    print("8. app.reaper preview keeps the demo's own footage timing (never 0.72 s later, never slowed down) and says which template "
          "the renderer cannot draw where the demo put it - compare and done say it device by device")
    U.DIR = os.path.join(TMP, "user_styles")
    old_root, old_repo = R.ROOT, HB.REPO
    R.ROOT = os.path.join(TMP, "root")                   # (the preview's build in a temp projects/ folder)
    HB.REPO = R.ROOT                                     # (hf_build looks a template's project-relative clip up from its REPO: the
    os.makedirs(os.path.join(R.ROOT, "projects"), exist_ok=True)   # scene's bg = the shot's pool clip, here in the temp root)
    try:
        sid = "zzs_timing"
        for d in ("demo_src", "ref", "research"):
            os.makedirs(os.path.join(U.DIR, sid, d), exist_ok=True)
        ins = []
        for c in SEGS:
            ins += ["-f", "lavfi", "-i", f"color=c=0x{c[0]:02x}{c[1]:02x}{c[2]:02x}:s=640x360:r=30:d=0.4"]
        subprocess.run(["ffmpeg", "-y", "-v", "error", *ins, "-filter_complex", "".join(f"[{k}:v]" for k in range(len(SEGS)))
                        + f"concat=n={len(SEGS)}:v=1:a=0[o]", "-map", "[o]", "-c:v", "libx264", "-preset", "ultrafast", "-pix_fmt", "yuv420p",
                        os.path.join(U.DIR, sid, "demo_src", "c.mp4")], check=True)
        shutil.copy(CLIP, os.path.join(U.DIR, sid, "demo_src", "d.mp4"))
        shutil.copy(CLIP, os.path.join(U.DIR, sid, "ref", "ref.mp4"))
        open(os.path.join(U.DIR, sid, "theme.py"), "w", encoding="utf-8").write(TIMING_PY.replace("__ID__", sid))
        json.dump({"id": sid, "name": "Zz Timing", "niche": "test", "notes": "", "files": ["ref/ref.mp4"], "status": "running", "created": 1,
                   "options": {"effort": "full"}}, open(os.path.join(U.DIR, sid, "request.json"), "w", encoding="utf-8"))
        out, err = run_preview(sid)
        hf = os.path.join(R.ROOT, "projects", f"_reapprev_{sid}", "hf")
        page = open(os.path.join(hf, "index.html"), encoding="utf-8").read() if os.path.isfile(os.path.join(hf, "index.html")) else ""
        ok(err is None and page and "slowed" not in out, f"the reel is a real build and no demo clip is slowed down ({err}; "
                                                         f"{[x for x in out.splitlines() if 'slowed' in x][:3]})")
        vids = {m.group(1): (float(m.group(2)), float(m.group(3)), m.group(4)) for m in re.finditer(
            r'<video id="(s\d+)" class="clip media" data-start="([\d.]+)"[^>]*?data-media-start="([\d.]+)"[^>]*?src="(media/[^"]+)"', page)}
        pj = os.path.join(R.ROOT, "projects", f"_reapprev_{sid}", "plan.json")
        pp = json.load(open(pj, encoding="utf-8")) if os.path.isfile(pj) else {}
        st = {f"s{s['id']}": s["start"] for s in pp.get("shots") or []}
        ok(sorted(st.values()) == [0.0, 2.0, 4.4, 6.4, 10.4, 11.6], f"the demo became 6 shots ({sorted(st.values())})")

        def seen(tid, xs):
            ds, ms, src = vids.get(tid, (0, 0, ""))
            return [_colour_at(os.path.join(hf, *src.split("/")), ms + (st.get(tid, 0) + x) - ds) if src else None for x in xs]
        xs = [0.2, 0.6, 1.0, 1.4, 1.8, 2.2]
        got = seen("s2", xs)
        ok(got == [0, 1, 2, 3, 4, 5], f"the colour clip in the reel shows what demo() laid at the same moment - red, lime, blue, yellow, "
                                      f"magenta, cyan every 0.4 s from its cut ({got})")
        got = seen("s5", [0.2, 0.6, 1.0])
        ok(got == [3, 4, 5], f"...and from where demo() started it (its data-media-start 1.2 s: yellow, magenta, cyan - {got})")
        # (2026-11-15 review 2) a template ON the cut that plays the shot's own clip (its bg left out in demo(): hf_build fills it
        # with the pool clip, which starts 0.72 s before the demo's moment) shows the demo's moment too - never its first frame held
        sc = re.search(r'<video id="(bg\d+)" class="clip full" data-start="([\d.]+)"[^>]*?data-media-start="([\d.]+)"[^>]*?'
                       r'src="(media/mm\d+_c2_[^"]+)"', page)
        got = ([_colour_at(os.path.join(hf, *sc.group(4).split("/")), float(sc.group(3)) + (2.0 + x) - float(sc.group(2)))
                for x in (0.2, 0.6, 1.0, 1.4)] if sc else None)
        ok(sc and near(float(sc.group(2)), 2.0, 0.01) and got == [0, 1, 2, 3],
           f"a template on the cut that plays the shot's own clip (bg left out in demo()) shows what demo() laid there - red, lime, "
           f"blue, yellow - never 0.72 s of its first frame held, then late ({sc.group(0)[:90] if sc else 'no copy'}: {got})")
        try:
            pj_ = json.load(open(U.path(sid, "research", "preview.json"), encoding="utf-8"))
        except (OSError, ValueError):
            pj_ = {}
        tr = next((x for x in pj_.get("templates") or [] if x.get("type") == f"{sid}_tracker"), {})
        gone = [x.get("type") for x in pj_.get("left_out") or []]
        ok(pj_.get("v") == R.PREVIEW_V and near(tr.get("reel"), 4.4, 0.01) and near(tr.get("end"), 6.45, 0.06) and near(tr.get("demo_end"), 10.4, 0.01),
           f"research/preview.json: each template's place in the reel - the tracker drawn 4.40-6.45 s, the demo keeps it on to 10.40 s ({tr})")
        ok(gone == [f"{sid}_stat"], f"...and the template it left out (the stat 0.1 s after the callout on the same clip: {gone})")
        ok(re.search(rf"{sid}_tracker[^\n]*4\.40-6\.45[^\n]*10\.40", out) is not None,
           "the preview says the tracker is cut short at the next template's shot (it said nothing)")
        json.dump({"devices": [
            {"name": "title", "template": f"{sid}_title", "ref": "ref@1.0", "seen": ["ref@1.0", "ref@6.0"], "ours": 1.0, "dur": 0.3},
            {"name": "end title", "template": f"{sid}_title", "ref": "ref@8.0", "seen": ["ref@8.0", "ref@3.0"], "ours": 11.0, "dur": 0.3},
            {"name": "tracker", "template": f"{sid}_tracker", "ref": "ref@2.0", "seen": ["ref@2.0", "ref@7.0"], "ours": 8.0, "dur": 0.2},
            {"name": "callout", "template": f"{sid}_callout", "ref": "ref@4.0", "seen": ["ref@4.0", "ref@8.5"], "ours": 7.0, "dur": 0.25},
            {"name": "stat", "template": f"{sid}_stat", "ref": "ref@5.0", "seen": ["ref@5.0", "ref@1.5"], "ours": 7.0, "dur": 0.2}]},
            open(U.path(sid, "research", "devices.json"), "w", encoding="utf-8"))
        buf = io.StringIO()
        try:
            with contextlib.redirect_stdout(buf):
                R.compare(U.read(sid))
            cerr = None
        except BaseException as e:                                       # noqa: BLE001
            cerr = f"{type(e).__name__}: {e}"
        notes = {m.group(1): m.group(0) for m in re.finditer(r"NOTE ([\w ]+?): [^\n]*", buf.getvalue())}
        ok(cerr is None and set(notes) == {"end title", "tracker", "stat"},
           f"compare: a NOTE for each device whose template the reel does not show at its \"ours\" - the 2nd title (before it starts), "
           f"the cut-short tracker, the left-out stat - and none for the others ({cerr or list(notes)})")
        q = R.precision(U.read(sid))
        bad = {n: [x for x in q if f"'{n}'" in x and "reel" in x] for n in ("title", "end title", "tracker", "callout", "stat")}
        ok(bad["end title"] and bad["tracker"] and bad["stat"] and not bad["title"] and not bad["callout"],
           f"done refuses the same three (each with what to do), never the two the reel shows ({ {k: len(v) for k, v in bad.items()} })")
    finally:
        R.ROOT, HB.REPO = old_root, old_repo


def captions_on_cards():
    print("10. captions_on_cards (2026-11-25, bug mwu5odu3): the subtitles over a graphic shot - above it - when the style says so")
    ok(SK.captions_on_cards({}) is False and SK.captions_on_cards({"captions_on_cards": True}) is True
       and SK.captions_on_cards({"captions_on_cards": "on"}) is True and SK.captions_on_cards({"captions_on_cards": False}) is False
       and SK.captions_on_cards({"captions_on_cards": 0}, log=None) is False
       and SK.describe({"captions_on_cards": True}) == ["captions_on_cards True"],
       "the key: absent / false = the renderer's own (none over a shot with no footage of its own), true / on = they stay; described")
    graphic = lambda sh: [dict(s, _src=None, kind="card") if s["id"] == 4 else s for s in sh]   # noqa: E731 - (shot 4: its
    #                                                                     chapter_line IS its picture: a card shot nothing holds)
    p0, _ = build(fx_dd({"captions": True}, slug="_stk_caps0", shots_fn=graphic))
    p1, l1 = build(fx_dd({"captions": True, "captions_on_cards": True}, slug="_stk_caps1", shots_fn=graphic))
    pj, _ = build(fx_dd({"captions": True, "captions_on_cards": "sometimes"}, slug="_stk_capsj", shots_fn=graphic))
    cap_rx = r'<div id="cp\d+" class="clip cap" data-start="([\d.]+)"[^>]*?( style="z-index:100")?>'
    caps = lambda page, a, b: [(float(m[0]), bool(m[1])) for m in re.findall(cap_rx, page) if a <= float(m[0]) < b]   # noqa: E731
    g4_0, g4_1, g6_1, f_0, f_1 = caps(p0, 18.0, 22.0), caps(p1, 18.0, 22.0), caps(p1, 25.0, 28.0), caps(p0, 0, 18.0), caps(p1, 0, 18.0)
    ok(not g4_0 and g4_1 and all(z for _, z in g4_1) and "captions_on_cards" in l1,
       f"shot 4 (its chapter_line IS its picture, no footage): no subtitle by default ({len(g4_0)}); with \"captions_on_cards\": True "
       f"they stay, above the graphics (z-index 100), said in the build log ({len(g4_1)})")
    ok(not g6_1 and not caps(p0, 25.0, 28.0), "...shot 6 (its plan's own text card - its own words) keeps none either way")
    ok(f_0 == f_1 and not any(z for _, z in f_1) and caps(p1, 28.0, 99) == caps(p0, 28.0, 99),
       "...every subtitle outside the graphic shot: the same, never lifted (the watermark, word captions and transitions as before)")
    ok(pj == p0, "...a wrong value: the page byte for byte the key's absence (subtitles on)")


def docs():
    print("7. the docs: the video-reaper skill names every key and says the preview is a real render")
    sk = open(os.path.join(ROOT, ".claude", "skills", "video-reaper", "SKILL.md"), encoding="utf-8").read()
    ok(all(f'"{k}"' in sk for k in ("footage_motion", "cut_mix", "dissolve_len", "lands", "sfx_map", "captions_on_cards"))
       and '"push:1.8"' in sk
       and '"on": "graphics"' in sk and "studio/stylekeys.py" in sk, "the skill's build step: the five keys, their values, studio/stylekeys.py")
    ok("`preview` = a real render" in sk and "_reapprev_" in sk and "ours" in sk[sk.find("`preview` = a real render"):],
       "...and step 5: the preview is a real render (hf_build), a moved template moves its \"ours\"")
    sc = R.SCAFFOLD if hasattr(R, "SCAFFOLD") else ""
    ok("footage_motion" in sc and "sfx_map" in sc, "the scaffold's STYLE points at the keys")


try:
    golden_builds()
    if WRITE:
        print(f"golden copies in {GOLD}")
    else:
        for part in (wrong_values, footage_motion, pack_camera, cut_mix, lands, sfx_map, preview_through_hf_build, preview_timing,
                     captions_on_cards, docs):
            section(part)
finally:
    if not KEEP:
        import time
        for d in list(reversed(MADE)) + [TMP]:
            for _ in range(5):                                 # (Windows: a file a scanner still holds - try again)
                shutil.rmtree(d, ignore_errors=True)
                if not os.path.exists(d):
                    break
                time.sleep(0.5)
    else:
        print(f"kept: {TMP} + {', '.join(MADE)}")

if not WRITE:
    print(f"\n{'ALL OK' if not BAD else 'FAILED: ' + str(len(BAD)) + ' of'} ({N[0]} checks)")
    if BAD:
        print("failed:\n  - " + "\n  - ".join(BAD))
sys.exit(1 if BAD else 0)


