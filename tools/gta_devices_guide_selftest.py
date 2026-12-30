"""Sunset Syllabus game systems (2026-11-08, research/gta_anim_study_1108/REPORT.md #1 / #2 / #6 / #9 on the owner's PC): gta_guide_wanted
(the wanted HUD), gta_guide_meter (a system meter), gta_guide_phone (a phone app mock-up), gta_guide_flow (a process flow / OR pills /
a checklist) in library/style_pack/gta_guide/theme.py -
  1. registered for plans, with the spec's params exactly (all optional but the meter's title and the flow's nodes);
  2. the style's planner text lists each one once and survives str.format();
  3. bad / missing values never crash: a bad optional value falls back, a missing required one draws nothing and says why; the timeline
     of every call parses (node) and holds no NaN;
  4. a real small page (hf_build, ffmpeg test clips, a words.json): every step lands ON its word, a device stays on through the next
     plain shots (its own shot's blurred copy ends at its cut - no WARNING), a card stops it, the honesty chip is on, the game tag moves
     to the top-left where a device uses the top-right. The scratch project projects/_gta_dev_guide_test is removed at the end.
   python tools/gta_devices_guide_selftest.py"""
import contextlib, inspect, io, json, os, re, shutil, subprocess, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
os.chdir(ROOT)
N = {"ok": 0, "bad": 0}


def ok(cond, what):
    N["ok" if cond else "bad"] += 1
    print(("  ok   " if cond else "  FAIL ") + what)


from studio import motion as M                                      # noqa: E402
from studio import styles as S, plan_gemini as PG                   # noqa: E402
from studio import gtakit as K                                      # noqa: E402

G = sys.modules[M.gta_guide_caption.__module__]
HON = "RECREATION · NOT REAL GAMEPLAY"
SPEC = {   # REPORT.md section 1, the Spec lines
    "gta_guide_wanted": [("stars", 0), ("of", 6), ("from_stars", None), ("clues", ()), ("crossed", ()), ("state", ""), ("compare", None),
                         ("card", False), ("side", "right"), ("label", HON), ("hold", "auto"), ("bg", None)],
    "gta_guide_meter": [("title", inspect.Parameter.empty), ("kind", "scale"), ("segments", 5), ("ends", ("", "")), ("value", 0), ("steps", ()),
                        ("rows", ()), ("pos", "top"), ("label", HON), ("hold", "auto"), ("bg", None)],
    "gta_guide_phone": [("app", "chat"), ("title", ""), ("events", ()), ("side", "right"), ("tilt", -3), ("meter", None), ("label", HON),
                        ("hold", "auto"), ("bg", None)],
    "gta_guide_flow": [("nodes", inspect.Parameter.empty), ("kind", "flow"), ("states", ()), ("sub", ()), ("pos", "band"), ("hold", "auto"),
                       ("bg", None)],
}
NEW = list(SPEC)

print("1. registered, with the spec's params:")
for name, want in SPEC.items():
    fn = getattr(M, name, None)
    ok(callable(fn) and fn in G.TEMPLATES, f"{name} is a template of the pack and of studio.motion")
    if callable(fn):
        ps = list(inspect.signature(fn).parameters.values())
        got = [(p.name, p.default) for p in ps[3:]]
        ok([p.name for p in ps[:3]] == ["ctx", "t0", "dur"] and got == want, f"  its params = the spec ({', '.join(n for n, _ in got)})")

print("2. the planner text:")
st = S.get("gta_guide")
pl = st["planner"]
for name in NEW:
    ok(pl.count(f'"type":"{name}"') == 1 and PG._style_tpl(st, name), f"{name} listed once and usable by the planner")
try:
    txt = pl.format()
    ok(all(f'{{"type":"{n}"' in txt for n in NEW), "the planner text survives str.format() (doubled braces)")
except (KeyError, IndexError, ValueError) as e:
    ok(False, f"the planner text breaks str.format(): {e}")
ok(all(x in st["templates"] for x in ("Wanted HUD (recreation)", "System meter", "Phone app mock-up", "Process flow + condition pills")),
   "the catalog lists the 4 new devices")
ok(re.search(r"at most one every ~\d minutes", txt) is not None and txt.count("RECREATION chip") >= 3, "  with a max-per-video rule and the honesty chip")


def js_ok(js):
    """the timeline parses as JavaScript (node, like app.reaper preview); None = no node on this PC"""
    try:
        r = subprocess.run(["node", "-e", "new Function(require('fs').readFileSync(0,'utf8'))"], input=js, capture_output=True, text=True,
                           timeout=60)
    except (OSError, subprocess.TimeoutExpired):
        return None
    return r.returncode == 0


print("3. bad / missing values never crash:")
TMP = os.path.join(ROOT, "projects", "_gta_dev_guide_test")
shutil.rmtree(TMP, ignore_errors=True)
CALLS = [
    ("wanted, all defaults", "gta_guide_wanted", {}),
    ("wanted, words as written", "gta_guide_wanted", {"stars": 4, "clues": "camera, witness | car", "state": "search"}),
    ("wanted, junk everywhere", "gta_guide_wanted", {"stars": "lots", "of": 99, "from_stars": "x", "clues": [["badname", "x"], 7, None, {"name": "plate"}],
                                                     "crossed": ["face", ["camera"]], "state": "weird", "compare": "nonsense", "card": "yes",
                                                     "side": 7, "label": "", "hold": "zzz"}),
    ("wanted, 6th star + compare + lost, left", "gta_guide_wanted", {"stars": 6, "from_stars": 5, "of": 6, "clues": [["camera", "cams"], ["face", "face"]],
                                                                      "crossed": [["face", "change"]], "state": "lost", "side": "left",
                                                                      "compare": {"label": "GTA 5", "stars": "9"}}),
    ("wanted, max on a card, 8 clues", "gta_guide_wanted", {"state": "max", "card": True, "of": 0, "clues": list(G.WANT_CLUES), "compare": ["GTA 5", 5]}),
    ("meter, scale with max", "gta_guide_meter", {"title": "Street rep", "ends": "Clean | Notorious", "value": "40%", "steps": [[0.6, "a"], ["max", "b", "LOCKED"]]}),
    ("meter, junk steps / segments / pos", "gta_guide_meter", {"title": "Heat", "kind": "bogus", "segments": "ten", "value": "abc",
                                                              "steps": [["x", "y"], [1.5, "z"], ["max"], "0.3", None], "pos": "sideways", "ends": 5}),
    ("meter, level bottom", "gta_guide_meter", {"title": "Closeness", "kind": "level", "segments": 99, "value": 0.25, "steps": [[0.75, "a", "+1"], [0, "b"]],
                                                "pos": "bottom"}),
    ("meter, bars centre", "gta_guide_meter", {"title": "Stats", "kind": "bars", "rows": [["Strength", 0.2, 1, "a"], ["Stamina", "x", 0.4], "Focus", []],
                                               "pos": "centre"}),
    ("meter, bars without rows", "gta_guide_meter", {"title": "Stats", "kind": "bars"}),
    ("meter, gauge chip", "gta_guide_meter", {"title": "Fuel", "kind": "gauge", "value": 0.9, "steps": [[0.2, "a", "Running low"], ["max", "b"]], "pos": "chip"}),
    ("meter, gauge top + scale chip", "gta_guide_meter", {"title": "Fuel", "kind": "dial", "pos": "top", "steps": [[0.5, "a"]]}),
    ("phone, all defaults", "gta_guide_phone", {}),
    ("phone, events as one string", "gta_guide_phone", {"app": "bogus", "events": "in:hello | out:hi | seen | ring:2 | route | toggle:off:Deposits | toast:x | bogus",
                                                        "tilt": "abc", "meter": {"kind": "level"}}),
    ("phone, junk events + meter", "gta_guide_phone", {"events": [["w"], [None, None], {"word": "a", "event": "in:yo"}, ["b", "in:"], 5],
                                                       "meter": "x", "side": "left", "label": None}),
]
for app in G.PHONE_APPS:
    CALLS.append((f"phone, {app} with every event", "gta_guide_phone",
                  {"app": app, "title": "Test app", "events": [["a", "in:first line"], ["b", "out:second line"], ["c", "seen"], ["d", "ring:0.7"],
                                                              ["e", "route"], ["f", "toggle:on:Streamer mode"], ["g", "toggle:off"], ["h", "toast:a toast"]],
                   "meter": {"title": "Trust", "kind": "scale" if app == "bank" else "bars" if app == "map" else "gauge" if app == "radio" else "level",
                             "rows": [["Trust", 0.2, 0.8, "b"]], "steps": [[0.8, "b"], ["max", "c"]]}}))
CALLS += [
    ("flow, 3 nodes + lock + sub, centre", "gta_guide_flow", {"nodes": [["Steal it", "car", "a"], ["Lose the tracker", "pin", "b"], ["New plates", "plate", "c"]],
                                                              "states": [[2, "lock", "d", "To unlock"]], "sub": [["Jewels", "person"], ["Cars", "garage"]],
                                                              "pos": "centre"}),
    ("flow, nodes as a string", "gta_guide_flow", {"nodes": "Loot | Fence | Money"}),
    ("flow, junk states / kind / pos", "gta_guide_flow", {"nodes": [["A", "notanicon", "w"], "B", {"label": "C"}, ["D"], ["E"], ["F"]], "kind": "weird",
                                                         "states": [[0, "lock"], [9, "lost"], ["B", "safe"], [1, "bogus"], "x"], "sub": "x | y",
                                                         "pos": "sideways"}),
    ("flow, or pills", "gta_guide_flow", {"nodes": [["Witness", "eye", "a", "sees it"], ["Victim", "phone", "b", "reports it"], ["Camera", "camera", "c"]],
                                          "kind": "or", "states": [[3, "check", "d"], [1, "gold", "e", "Best"]]}),
    ("flow, steps", "gta_guide_flow", {"nodes": [["Day one", "check", "a"], ["Day two", "check", "b"], ["Day three", "check", "c"], ["Skip a day", "", "d"],
                                                 ["Day five", "", "e"]], "kind": "steps", "states": [[4, "cross", "f"], [5, "lost", "g"]], "pos": "centre"}),
    ("flow, band with lost / safe / gold", "gta_guide_flow", {"nodes": [["Cash on you", "cash", "a"], ["ATM", "bank", "b"], ["Bank", "bank", "c"]],
                                                              "states": [[1, "lost", "d"], [3, "safe", "e"], [2, "gold", "f"]]}),
]
ctx = M.Ctx(os.path.join(TMP, "hf"), theme="gta_guide")
t = 0.0
crashed, empty, outs = [], [], {}
for what, name, kw in CALLS:
    n_el, n_js = len(ctx.els), len(ctx.js)
    out = io.StringIO()
    try:
        with contextlib.redirect_stdout(out):
            getattr(M, name)(ctx, t, 4.05, **kw)
    except Exception as e:                                           # noqa: BLE001
        crashed.append(f"{what}: {type(e).__name__}: {e}")
    if len(ctx.els) == n_el:
        empty.append(what)
    outs[what] = (out.getvalue(), "".join(ctx.els[n_el:]), "".join(ctx.js[n_js:]))
    t += 4.0
ok(not crashed, f"{len(CALLS)} calls with good, odd and junk values: none raised" + (f" ({crashed[:3]})" if crashed else ""))
ok(not empty, "  every one of them still drew its device (a bad value falls back)" + (f" - empty: {empty}" if empty else ""))
log = lambda w: outs.get(w, ("", "", ""))[0]
ok("left out" in log("wanted, junk everywhere") and "unknown" in log("wanted, junk everywhere"), "  the wanted HUD says what it left out (a bad clue, a bad state)")
ok("a scale" in log("meter, junk steps / segments / pos") and "left out" in log("meter, junk steps / segments / pos")
   and "unknown" in log("meter, junk steps / segments / pos"), "  the meter says which kind / step / pos it replaced")
ok("chat" in log("phone, events as one string") and "left out" in log("phone, events as one string"), "  the phone says which app / event it replaced")
ok("no such node" in log("flow, junk states / kind / pos") and "unknown" in log("flow, junk states / kind / pos"), "  the flow says which state / kind it left out")
ok(all(HON in outs[w][1] for w in outs if "flow" not in w), "the honesty chip is on every drawn game UI (wanted, meter, phone), even with label \"\"")
ok(not any("gyd-hon" in outs[w][1] for w in outs if w.startswith("flow")), "  and never on the flow (a diagram, not a game screen)")
_, el, js = outs["wanted, junk everywhere"]
ok(el.count('class="gyw-st ') == 6 and 'class="gyw-cl ' in el and "gyw-sm" in el, "  junk wanted: 6 star slots (of 99 -> 6), its one good clue, drawn on a card")
_, el, _ = outs["wanted, max on a card, 8 clues"]
ok(el.count('class="gyw-st ') == 1 and el.count('class="gyw-cl ') == 8, "  of 0 -> 1 slot; all 8 glyphs of the clue set")
_, el, js = outs["meter, junk steps / segments / pos"]
ok(el.count('class="gym-sg ') == 5 and js.count('tl.to("#') >= 1, "  junk meter: 5 segments, its good steps kept")
ok('class="gym-p mp gym-scale"' in outs["meter, bars without rows"][1], "  bars without rows: drawn as a scale")
ok('class="gyp-b in e0"' in outs["phone, events as one string"][1] and "gyp-chat" in outs["phone, events as one string"][1],
   "  a phone with an unknown app = a chat, events written as one string still pop")
ok('rotation:-3.0' in outs["phone, events as one string"][2], "  a bad tilt = -3 deg")
n0 = len(ctx.els)
out = io.StringIO()
with contextlib.redirect_stdout(out):
    M.gta_guide_meter(ctx, t, 3.0, "")
    M.gta_guide_meter(ctx, t, 3.0, None, kind="bars")
    M.gta_guide_flow(ctx, t, 3.0, [])
    M.gta_guide_flow(ctx, t, 3.0, [["only one"]])
    M.gta_guide_flow(ctx, t, 3.0, "")
ok(len(ctx.els) == n0 and out.getvalue().count("nothing drawn") == 5,
   "a missing required value (the meter's title, the flow's 2+ nodes): nothing drawn, and it says why")
alljs = "\n".join(ctx.js)
ok(not re.search(r"[:,(]\s*-?(nan|inf)\b", alljs, re.I), "no NaN / Infinity in any timeline value")
r = js_ok(alljs)
ok(r is not False, "the timeline of every call parses as JavaScript" + (" (node not found: skipped)" if r is None else ""))
page = M.page(ctx, t + 4)
ok(all(c in page for c in (".gyd-hon{", ".gyw-st{", ".gym-p{", ".gyp-ph{", ".gyf-n{")), "the pack CSS of the 4 devices is on the page")

print("4. a real page (hf_build):")
from studio import hf_build                                          # noqa: E402
SLUG = "_gta_dev_guide_test"
hd = TMP


def ff(*a):
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", *a], check=True)


def tags(pg):
    return [(float(a), float(d), "left" in sty) for a, d, sty in
            re.findall(r'data-start="([\d.]+)" data-duration="([\d.]+)"[^>]*><div class="rcp-gt[^"]*" style="([^"]*)"', pg)]


try:
    shutil.rmtree(hd, ignore_errors=True)
    os.makedirs(os.path.join(hd, "media"))
    ff("-f", "lavfi", "-t", "26", "-i", "anullsrc=r=48000:cl=mono", os.path.join(hd, "voice.wav"))
    for i in range(1, 11):
        ff("-f", "lavfi", "-t", "5", "-i", "testsrc2=s=1920x1080:r=30", "-vf", f"hue=h={i * 36}", "-c:v", "libx264", "-preset", "ultrafast",
           "-pix_fmt", "yuv420p", os.path.join(hd, "media", f"shot_{i}.mp4"))
    W = [("In", 0.2), ("GTA", 0.4), ("6", 0.55), ("the", 0.7), ("cameras", 0.9), ("and", 1.2), ("witnesses", 1.5), ("see", 1.8), ("your", 1.95),
         ("clothes", 2.1), ("then", 2.35), ("six", 2.6), ("stars", 2.85), ("run", 3.4), ("fast", 4.2), ("now", 5.6),
         ("heat", 7.3), ("it", 7.7), ("rises", 8.0), ("then", 8.6), ("locked", 9.0), ("go", 10.5),
         ("jason", 12.4), ("asks", 12.9), ("where", 13.4), ("you", 13.7), ("are", 13.9), ("on", 14.1), ("way", 14.2), ("ok", 15.0),
         ("card", 16.5), ("first", 18.1), ("steal", 18.5), ("then", 18.9), ("plates", 19.3), ("to", 19.9), ("unlock", 20.2), ("done", 21.5)]
    json.dump({"duration": 25.6, "audio": os.path.join(hd, "voice.wav"), "words": [{"w": w, "s": s, "e": s + 0.25} for w, s in W]},
              open(os.path.join(hd, "words.json"), "w", encoding="utf-8"))
    SH = [{"id": 1, "start": 0.0, "template": {"type": "gta_guide_wanted", "stars": 6, "from_stars": 5,
                                              "clues": [["camera", "cameras"], ["witness", "witnesses"], ["clothes", "clothes"]]}},
          {"id": 2, "start": 3.0}, {"id": 3, "start": 5.0},
          {"id": 4, "start": 7.0, "template": {"type": "gta_guide_meter", "title": "Heat", "steps": [[0.6, "rises"], ["max", "locked"]]}},
          {"id": 5, "start": 10.0},
          {"id": 6, "start": 12.0, "template": {"type": "gta_guide_phone", "app": "chat", "title": "Jason",
                                               "events": [["where", "in:where are you"], ["way", "out:on my way"]]}},
          {"id": 7, "start": 16.0, "kind": "card"},
          {"id": 8, "start": 18.0, "template": {"type": "gta_guide_flow", "nodes": [["Steal it", "car", "steal"], ["New plates", "plate", "plates"]],
                                               "states": [[2, "lock", "unlock"]]}},
          {"id": 9, "start": 21.0},
          {"id": 10, "start": 23.0, "template": {"type": "gta_guide_meter", "kind": "bars"}}]
    for s_ in SH:
        s_.setdefault("kind", "video")
        s_.update(queries=["x"], must_show="x", overlays=[])
    json.dump({"subject": "GTA 6 police", "motion": True, "theme": "gta_guide", "style": "gta_guide", "cuts_only": True, "burns": 0, "wipes": 0,
               "glitch": False, "icons": False, "money_rain": False, "captions": False, "shots": SH}, open(os.path.join(hd, "plan.json"), "w", encoding="utf-8"))
    ROCK = {"platform": "youtube", "kind": "video", "from": 0, "to": 5, "channel": "Rockstar Games", "title": "Grand Theft Auto V: The Official Trailer",
            "query": "Grand Theft Auto V official trailer"}
    json.dump({str(i): dict(ROCK, file=f"media/shot_{i}.mp4") for i in range(1, 11) if i != 7} | {"7": {"platform": "none", "file": None, "kind": "card"}},
              open(os.path.join(hd, "sources.json"), "w", encoding="utf-8"))
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        hf_build.build(SLUG)
    lg = out.getvalue()
    pg = open(os.path.join(hd, "hf", "index.html"), encoding="utf-8").read()
    ok("shot 1: gta_guide_wanted stays on through 2 cuts (over shots 2, 3)" in lg, "the wanted HUD stays on through the next 2 plain shots")
    ok("shot 4: gta_guide_meter stays on through 1 cut (over shot 5)" in lg, "the meter stays on over the next plain shot")
    ok("shot 6: gta_guide_phone stays on" not in lg and re.search(r'id="gyp\d+" class="clip tpl gyp" data-start="12.000" data-duration="4.050"', pg)
       is not None, "the phone: a card shot follows - no hold (the old dur, 4.05 s)")
    ok("shot 8: gta_guide_flow stays on through 1 cut (over shot 9)" in lg, "the flow stays on over the next plain shot")
    ok("kept its own shot's footage past its cut" not in lg,       # (2026-11-23: the device's own WARNING - the build also warns that
       "no device kept its own shot's footage past its cut (no WARNING)")   # card shot 7, empty, holds shot 6's picture: fb24989)
    ok("shot 10: gta_guide_meter skipped - no title" in lg, "a meter with no title in the plan: skipped, the build says why")
    bed = re.findall(r'<video id="gyb\d+" class="clip full" data-start="([\d.]+)" data-duration="([\d.]+)"[^>]*src="media/mm\d+_shot_1\.mp4"', pg)
    ok(bed == [("0.000", "3.000")], f"  the wanted HUD's blurred copy of its shot ends exactly at its cut ({bed})")
    ok(re.search(r'id="gyw\d+" class="clip tpl gyw" data-start="0.000" data-duration="5.550"', pg) is not None,
       "  it is on screen 0 -> 5.55 s (0.4 s after the last cut it spans + its 0.15 s fade)")
    ok(re.search(r'tl\.to\("#gyw\d+ \.gyw-dock",\{x:[-\d.]+,y:[-\d.]+,scale:[\d.]+,transformOrigin:"[\d.]+px [\d.]+px",duration:0\.32,ease:"power3\.inOut"\},3\.000\)',
                 pg) is not None, "  held over 2 cuts it docks into the corner at its cut (3.00 s)")
    for i, (w, s_) in enumerate((("cameras", 0.9), ("witnesses", 1.5), ("clothes", 2.1))):
        ok(f' .c{i} .gyw-cf",{{opacity:0,scale:0.4}},{{opacity:1,scale:1,duration:0.24,ease:"back.out(2.4)"}},{s_ - 0.06:.3f})' in pg,
           f"  clue {i + 1} pops ON its word '{w}' ({s_ - 0.06:.2f} s)")
    ok(' .st5 .gyw-sl",{opacity:0,scale:2.3}' in pg and re.search(r'\.st5 \.gyw-sl",\{opacity:0,scale:2\.3\},\{[^}]*\},2\.600\)', pg) is not None,
       "  the 6th star slams in ON 'six' (2.60 s), never on the '6' of GTA 6 (0.55 s)")
    ok(re.search(r'\.gym-k b",\{opacity:1,duration:0\.18\},7\.300\)', pg) is not None, "the meter's name lights up ON 'heat' (7.30 s)")
    ok(re.search(r'\.gym-kn",\{left:[\d.]+,duration:0\.33,ease:"power2\.inOut"\},7\.920\)', pg) is not None, "  its knob moves ON 'rises' (7.92 s)")
    ok(re.search(r'\.gym-crack",\{opacity:1\},8\.920\)', pg) is not None and "LOCKED" in pg, "  'max' ON 'locked' (8.92 s): the crack, then LOCKED")
    ok(re.search(r'\.e0",\{display:"flex"\},13\.350\)', pg) is not None and re.search(r'\.e1",\{display:"flex"\},14\.150\)', pg) is not None,
       "the phone's bubbles pop ON 'where' (13.35 s) and 'way' (14.15 s)")
    ok(re.search(r'\.n0",\{opacity:0,scale:0\.4\}[^;]*18\.420\)', pg) is not None and re.search(r'\.n1",\{opacity:0,scale:0\.4\}[^;]*19\.220\)', pg) is not None,
       "the flow's nodes pop ON 'steal' (18.42 s) and 'plates' (19.22 s)")
    ok(re.search(r'\.k0",\{opacity:0,scale:1\.8\}[^;]*20\.150\)', pg) is not None, "  its lock lands ON 'unlock' (20.15 s)")
    ok(pg.count(HON) == 3, f"the honesty chip on the HUD, the meter and the phone ({pg.count(HON)})")
    tg = {round(a, 2): left for a, d, left in tags(pg)}
    ok(tg.get(0.0) is True and tg.get(3.0) is True and tg.get(5.0) is True,
       f"the game tag goes top-left on the HUD's shot and the shots it spans (the HUD uses the top-right): {sorted(tg.items())}")
    ok(tg.get(12.0) is True and tg.get(18.0) is False and tg.get(21.0) is False and 16.0 not in tg,
       "  top-left under the phone; top-right under the flow band; none on the card shot")
    r = js_ok("\n".join(re.findall(r"<script>([\s\S]*?)</script>", pg)))
    ok(r is not False, "the page's timeline parses as JavaScript" + (" (node not found: skipped)" if r is None else ""))
except Exception as e:                                               # noqa: BLE001
    import traceback
    traceback.print_exc()
    ok(False, f"the page builds: {type(e).__name__}: {e}")
finally:
    shutil.rmtree(hd, ignore_errors=True)

print("5. the review fixes (2026-11-08): nothing runs into anything else")
import tempfile                                                      # noqa: E402
TMP5 = tempfile.mkdtemp(prefix="gta_dev_guide5_")
c5 = M.Ctx(os.path.join(TMP5, "hf"), theme="gta_guide")
tw = K.text_w


def call(name, **kw):
    n0, j0 = len(c5.els), len(c5.js)
    with contextlib.redirect_stdout(io.StringIO()):
        getattr(M, name)(c5, 1.0, 4.05, **kw)
    return "".join(c5.els[n0:]), "".join(c5.js[j0:])


el, _ = call("gta_guide_flow", kind="or", nodes=[["Wear a mask", "face", "mask"], ["Change clothes", "clothes", "clothes"]])
ok('class="gyf-dock gyf-k-or"' in el and not re.search(r'class="[^"]*\bgyf-dock\b[^"]*\bgyf-or\b', el) and el.count('class="gyf-or ') == 1,
   "flow 'or': the dock is gyf-k-or, never 'gyf-or' (the OR badge's class: the whole dock drew as a 50 px disc top-left)")
el, _ = call("gta_guide_phone", app="map", events=[["first", "in:Pickup at Vice Beach"], ["second", "in:Drop at the airport terminal"],
                                                    ["third", "in:Bonus stop at the marina"], ["route", "route"]])
ok('<div class="gyp-sheet" style="height:166px"><div class="gyp-flow map"><div class="gyp-fin">' in el and el.count('class="gyp-row ') == 3,
   "phone map, 3 rows: the sheet holds 2 whole rows and the rows sit in a box that keeps the newest in view")
for app, cls in (("tracker", "trk"), ("scanner", "scn"), ("radio", "rad")):
    el, _ = call("gta_guide_phone", app=app, events=[[f"w{i}", f"out:Row number {i}"] for i in range(6)] + [["r", "ring:0.8"]])
    ok(f'<div class="gyp-flow {cls}"><div class="gyp-fin">' in el, f"  {app}: its rows in the same box (the 4th+ row used to be cut off)")
el, _ = call("gta_guide_phone", app="chat", events=[["a", "in:hi"]])
ok('<div class="gyp-flow chat"><div class="gyp-b' in el, "  the chat keeps its own (it already kept the newest bubble in view)")
pg5 = M.page(c5, 30)
ok(re.search(r"\.gyp-fin\{[^}]*justify-content:flex-end;max-height:100%;overflow:hidden", pg5) is not None,
   "  (the box: as tall as its rows up to its slot, then the oldest scroll off the top)")
for pos, fs0 in (("centre", 22), ("chip", 18)):
    el, _ = call("gta_guide_meter", title="Stats", kind="bars", pos=pos, rows=[["STAMINA AND LUNG CAPACITY", 0.2, 0.8, "stamina"],
                                                                              ["DRIVING SKILL", 0.1, 1, "driving"], ["RELATIONSHIP", 0.3, 0.6, "r"]])
    rows = re.findall(r'<span class="gym-rl" style="top:[\d.]+px;font-size:(\d+)px">([^<]+)</span><div class="gym-tr" style="left:(\d+)px;width:(\d+)px', el)
    room = [int(left) - 56 - 10 - tw(lab, int(fs), "Sora-800.ttf", 0.06) for fs, lab, left, _w in rows]
    ok(len(rows) == 3 and min(room) >= 0 and min(int(w) for *_r, w in rows) >= 200,
       f"meter bars ({pos}): every stat name ends before its bar (the column / panel grew; spare {min(room):.0f} px, "
       f"track {min(int(w) for *_r, w in rows)} px, type {rows[0][0]} px)")
el, _ = call("gta_guide_meter", title="Stats", kind="bars", pos="centre", rows=[["Strength", 0.2, 1, "a"], ["Stamina", 0.1, 0.5, "b"]])
ok('font-size:22px">STRENGTH</span><div class="gym-tr" style="left:238px;width:330px' in el,
   "  short names: the old column, track and type (182 px, 330 px, 22 px)")
for card, n_ in ((False, 8), (True, 8), (True, 7)):
    el, _ = call("gta_guide_wanted", clues=[[c, c] for c in G.WANT_CLUES[:n_]], card=card)
    cl = re.findall(r'<div class="gyw-cl c\d+" style="left:(\d+)px;top:\d+px;width:(\d+)px;height:\d+px">.*?<b class="gyw-cn" style="font-size:(\d+)px">([A-Z]+)<s>',
                    el, re.S)
    if len(cl) != n_:
        ok(False, f"wanted, {n_} clues{' on a card' if card else ''}: {len(cl)} clue discs found"); continue
    fs = int(cl[0][2])
    mid = [int(l_) + int(w_) / 2 for l_, w_, *_r in cl]
    vis = [tw(nm, fs, "Sora-600.ttf", 0.2) - 0.2 * fs for *_r, nm in cl]
    gap = min(mid[i + 1] - mid[i] - vis[i] / 2 - vis[i + 1] / 2 for i in range(n_ - 1))
    ok(gap >= 8 and (fs >= 14 if (card and n_ == 7) else True),
       f"wanted, {n_} clues{' on a card' if card else ''}: the names never touch (closest gap {gap:.0f} px at {fs} px type)")
el, _ = call("gta_guide_flow", kind="or", nodes=[["Wear a mask in public", "face", "a"], ["Change your clothes fast", "clothes", "b"],
                                                 ["Hide your car in a garage", "car", "c"], ["Switch off your phone now", "phone", "d"]])
pills = re.findall(r'<div class="gyf-pill n\d" style="left:([\d.-]+)px;top:[\d.]+px;width:([\d.]+)px;height:\d+px">.*?<b style="font-size:(\d+)px">([^<]+)</b>',
                   el, re.S)
spare = [float(w_) - 124 - tw(lab, int(fs), "Sora-800.ttf", 0.02) for _l, w_, fs, lab in pills]
ok(len(pills) == 4 and min(spare) >= -1 and float(pills[-1][0]) + float(pills[-1][1]) <= 1825,
   f"flow 'or' with 4 long labels: each label fits its pill (spare {min(spare):.0f} px at {pills[0][2] if pills else '?'} px), the row ends "
   f"inside the frame")
for pos, nodes in (("centre", [["Change the license plate", "plate", "a"], ["Park it in your garage", "garage", "b"],
                               ["Wait for the heat to cool", "clock", "c"], ["Sell it to the chop shop", "cash", "d"]]),
                   ("band", [["Change the license plate", "plate", "a"], ["Park it in your garage", "garage", "b"],
                             ["Wait for the heat to cool", "clock", "c"], ["Sell it to the chop shop", "cash", "d"]])):
    el, _ = call("gta_guide_flow", pos=pos, nodes=nodes)
    lbs = re.findall(r'<b class="gyf-lb l\d" style="left:(\d+)px;top:\d+px;font-size:(\d+)px">([^<]+)</b>', el)
    pad = 21.5 if pos == "centre" else 0                              # (the centre labels sit in a pill: 20 px padding + its border)
    half = [tw(lab, int(fs), "Sora-800.ttf", 0.06) / 2 + pad for _x, fs, lab in lbs]
    gap = min(int(lbs[i + 1][0]) - int(lbs[i][0]) - half[i] - half[i + 1] for i in range(len(lbs) - 1)) if len(lbs) == 4 else -1
    ok(len(lbs) == 4 and gap >= 6, f"flow ({pos}) with 4 long labels: neighbours never overlap (closest gap {gap:.0f} px)")
shutil.rmtree(TMP5, ignore_errors=True)

print(f"\n{N['ok']} ok, {N['bad']} failed")
sys.exit(1 if N["bad"] else 0)
