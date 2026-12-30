"""GTA UI device, item 1 of handoffs/2026-11-22-gta-components.md (on the owner's PC): gta_ui_objective - the mission objective line +
mission HUD (studio/gtaui/objective.py): the 16:9 template and the Shorts device `objective` -
  1. registered: the template on studio.motion with the spec's params (all optional: a missing text draws nothing), held ("auto", at
     most MAX_HOLD s), the Shorts device with the same keys (+ accent) and SHORTS naming it; the header line first in the module's,
     the template's and the device's docstring, naming both source paths; its CSS once in the shared sheet; no file of their media/;
  2. bad / missing values never crash: a bad optional value falls back and says so, a missing required one draws nothing and says
     why; every call's timeline parses (node) with no NaN, studio.fastx._tl_calls finds every tween (none made at runtime) and every
     ease is a named one; nothing emitted holds http, three, Math.random, Date, document.fonts or getBoundingClientRect;
  3. a real small page in 16:9 (hf_build, ffmpeg test clips, a words.json): every step ON its word (the keyword sweep, the targets'
     roll, ARRIVED, the title's handoff), held through the next plain shots and stopped by a card, nothing on a shot with no footage,
     the honesty chip on, the game tag moved off the corner the panel uses (also against the plan's own corner), an accented and an
     Arabic line drawn (the Arabic keyword on its word too), the page's timeline parsing;
  4. a real small page in 9:16 (the Shorts engine's Builder, the build's own device loop, its page writer): steps on their words,
     "until" / the default length, inside the Shorts safe zone, its sheet + fonts on the page once, an Arabic Short;
  5. its turn in motion_gtaui.demo()'s reel (test clips standing in for the official pack): its words, both kinds, the timeline;
  6. a crafted distance (2026-11-23 review, must-fix 3): "1 a</script>" and its list form [1, "a</script>"] are left out and said
     (the unit: letters, spaces, "." and "°" only), on a real 16:9 page and a real Short the page's script - cut the way the HTML
     tokenizer cuts it - passes node --check and runs to window.__timelines["main"]; a unit that got past the check is written by
     U.js, so it could never end the script either.
The scratch projects projects/_gta_ui_objective_test* are removed at the end. No network, no render.
   python tools/gta_ui_objective_selftest.py"""
import contextlib, hashlib, inspect, io, json, os, re, shutil, subprocess, sys, tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
os.chdir(ROOT)
N = {"ok": 0, "bad": 0}


def ok(cond, what):
    N["ok" if cond else "bad"] += 1
    print(("  ok   " if cond else "  FAIL ") + what)


from studio import motion as M, motion_gtaui as GU, gtaui as U, gtakit as K, fastx as FX     # noqa: E402
from studio.gtaui import objective as O                                                       # noqa: E402

HON = U.HONEST
SRC = "shorts/45-objective-line/index.html + components/48-mission-hud/"
SPEC =[("text", ""), ("kind", "line"), ("title", ""), ("label", ""), ("distance", None), ("arrived", "Arrived"), ("arrive", ""),
        ("targets", None), ("targets_label", "Targets"), ("cells", None), ("cells_label", ""), ("chip", ""), ("pos", "left")]
BANNED = ("http", "three", "Math.random", "Date", "document.fonts", "getBoundingClientRect")
RUNTIME = ("gsap.to(", "gsap.from", "gsap.timeline(", "gsap.set(", "tl.add(", "tl.call(", "setTimeout", "setInterval", "requestAnimationFrame",
           "KitMotion", "Look.", "new Function", "eval(")
EASE = re.compile(r"none|linear|(?:power[0-4]|sine|expo|circ|quad|cubic|quart|quint|strong)\.(?:in|out|inOut)|back\.(?:in|out|inOut)(?:\([\d.]+\))?")
THEIR_MEDIA = {"c939a7a39507229177eb9b5b62a540a21a399a05": "components/48-mission-hud/*/media/gen-glyphs.js",   # (their tree at 81181fd:
               "4ca2404200a41f5cf2e262d647359b485fe14358": "components/48-mission-hud/*/media/glyphs.js"}       #  the sources' media/ files)


def js_ok(js):
    """the timeline parses as JavaScript (node, like app.reaper preview); None = no node on this PC"""
    try:
        r = subprocess.run(["node", "-e", "new Function(require('fs').readFileSync(0,'utf8'))"], input=js, capture_output=True, text=True,
                           encoding="utf-8", timeout=60)
    except (OSError, subprocess.TimeoutExpired):
        return None
    return r.returncode == 0


def tl_report(js):
    """(calls the page's own tl makes, _tl_calls' reading of them, all read with their times, runtime tween makers, bad eases)"""
    lit = len(re.findall(r"\btl\.(?:set|to|fromTo|from)\(", js))
    calls = FX._tl_calls(js)
    eases = re.findall(r'ease:"([^"]*)"', js)
    bad = [e for e in eases if not EASE.fullmatch(e)] + (["(an ease that is no string)"] if js.count("ease:") != len(eases) else [])
    return lit, len(calls), all(c[4] for c in calls), [x for x in RUNTIME if x in js], bad


def blob(data):
    return hashlib.sha1(b"blob %d\0" % len(data) + data).hexdigest()


def ff(*a):
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", *a], check=True, timeout=300)


def clip(path, dur, size="1920x1080", hue=0):
    ff("-f", "lavfi", "-t", f"{dur}", "-i", f"testsrc2=s={size}:r=30", "-vf", f"hue=h={hue}", "-c:v", "libx264", "-preset", "ultrafast",
       "-pix_fmt", "yuv420p", path)
    return path


# ====================================================================================== 1. registered
print("1. registered:")
fn = getattr(M, "gta_ui_objective", None)
ok(callable(fn) and fn is O.gta_ui_objective and fn in GU.TEMPLATES and O in GU.MODULES,
   "gta_ui_objective is a plain function on studio.motion, loaded by motion_gtaui from studio/gtaui/objective.py")
ok("studio.gtaui.objective" not in GU.FAILED and not any("objective" in w for w in GU.WARN),
   f"  the package import loaded it with nothing left out (failed {GU.FAILED or 'none'}, left out {GU.WARN or 'nothing'})")
if callable(fn):
    ps = list(inspect.signature(fn).parameters.values())
    got = [(p.name, p.default) for p in ps[3:]]
    ok([p.name for p in ps[:3]] == ["ctx", "t0", "dur"] and got == SPEC + [("hold", "auto"), ("bg", None)],
       f"  its params = the spec ({', '.join(n for n, _ in got)}) - all optional (a missing text draws nothing)")
ok(K.takes_hold(fn) and getattr(fn, "hold_max", None) == O.MAX_HOLD == 12.0,
   f"  drawn for a Hold (gtakit.takes_hold): \"auto\" by default, at most {O.MAX_HOLD:g} s on screen (fn.hold_max)")
dv = O.short_objective
ps = list(inspect.signature(dv).parameters.values())
ok([p.name for p in ps[:2]] == ["D", "t"] and ps[2].name == "dur" and ps[2].default is None
   and [(p.name, p.default) for p in ps[3:-2]] == SPEC and (ps[-2].name, ps[-2].default) == ("accent", None)
   and ps[-1].kind == ps[-1].VAR_KEYWORD,
   "the Shorts device short_objective(D, t, dur, <the template's keys>, accent, **_) - a shorts.json key it does not know is ignored")
ok(O.SHORTS == {"objective": O.short_objective}, "  SHORTS = {\"objective\": short_objective} (its studio.shortstyles.DEVICES entry)")
ok(U.ported(O) == SRC == O.SOURCES and U.ported(fn) == SRC and U.ported(dv) == SRC,
   f"the header line first in the module's, the template's and the device's docstring ({U.ported(fn)})")
ok(O.THEME is GU.THEME and GU.THEME["css"].count(".gtu-objective-card{") == 1 and "__A__" in O.CSS
   and GU.THEME["css"].count(".gtu-hon{") == 1                          # (the kit's chip rule stays the sheet's only ".gtu-hon{")
   and all(c.startswith(".gtu-objective") or c.startswith(".gtu-hon") or c.startswith("[dir")
           for c in re.findall(r"(?:^|\})\s*([^{}@]+?)\s*\{", O.CSS)),
   "its CSS joins the shared sheet once, every class prefixed gtu-objective-, the accent as __A__ (no look of its own)")
src = open(O.__file__, encoding="utf-8").read()
top = [ln for ln in src.splitlines() if re.match(r"(import|from) ", ln)]
ok(top == ["import math, os, re, shutil, unicodedata", "from studio import gtaui as U"],
   "  its top stays light (the standard library + the kit): studio.motion / gtakit only inside its functions")
mine = [O.__file__, os.path.abspath(__file__)]
ok(not any(blob(open(p, "rb").read()) in THEIR_MEDIA for p in mine) and "data:" not in src and "base64" not in src,
   "no file of their media/ and nothing embedded (no data: URI, no base64): the drum, the glyphs and the cells are ours")
if getattr(O, "PLANNER", None):                                          # (the integrator adds the planner line - then it is checked)
    from studio import styles as S, plan_gemini as PG
    for sid in GU.BORROW_FOR.get("gta_ui_objective", S.GTA_STYLES):
        st = S.get(sid)
        pl = (st or {}).get("planner") or ""
        try:
            fine = PG._braces(pl).format().count('{"type":"gta_ui_objective"') == 1
        except (KeyError, IndexError, ValueError):
            fine = False
        ok(st is not None and pl.count('"type":"gta_ui_objective"') == 1 and fine and PG._style_tpl(st, "gta_ui_objective"),
           f"  {sid}: its planner offers the line once and the text survives str.format()")
else:
    print("  (no PLANNER line in the module yet: the integrator adds it - the planner checks run then)")

# ====================================================================================== 2. bad / missing values never crash
print("2. bad / missing values never crash:")
TMP = tempfile.mkdtemp(prefix="gtuo_selftest_")
BG = clip(os.path.join(TMP, "bg.mp4"), 1.0)
CALLS = [
    ("all defaults", {}),
    ("a plain line, no [keyword]", {"text": "Go to the marina"}),
    ("the full panel", {"text": "Go to the [Vice City Marina]", "label": "Leonida", "distance": "1.4 mi", "arrive": "there",
                        "targets": "3/10", "targets_label": "Stashes", "cells": "4/5", "cells_label": "Battery"}),
    ("junk everywhere", {"text": 42, "kind": "weird", "label": {"a": 1}, "distance": "far", "arrived": None, "arrive": ["x"],
                         "targets": "lots", "targets_label": None, "cells": "12/12", "cells_label": 7, "chip": ["x"], "pos": "middle",
                         "hold": "zzz"}),
    ("kind title with its text", {"kind": "title", "title": "Vice City", "label": "Leonida", "text": "Take the [highway] downtown"}),
    ("kind title, no title", {"kind": "title", "text": "Take the [highway]"}),
    ("kind title, no title and no text", {"kind": "title"}),
    ("no footage under it", {"text": "Go to the [marina]", "bg": None}),
    ("a line too long for three lines", {"text": "Go to the " + " ".join(["[very long harbour road]"] * 14)}),
    ("Arabic, top-right", {"text": "اذهب إلى [المرسى] الآن", "label": "ليونيدا", "pos": "right", "chip": "إعادة تمثيل · ليست لعبة حقيقية"}),
    ("accented, a comma decimal", {"text": "Ve al [puerto deportivo]", "label": "Misión", "distance": "0,8 km", "arrived": "Llegaste"}),
    ("two keywords", {"text": "Take the [boat] to the [island]", "distance": [800, "m"], "arrived": ""}),
    ("odd numbers", {"text": "Find the [stash]", "distance": 2.0, "targets": [7, 3], "cells": 0}),
    ("a bad distance", {"text": "Find the [stash]", "distance": "1,000 m", "targets": "0/0"}),
    ("a stray bracket", {"text": "Go to the [marina"}),
    ("kind title on a short shot", {"kind": "title", "title": "Vice City", "text": "Go [downtown]", "_dur": 1.2}),
    ("kind title, Arabic", {"kind": "title", "title": "مدينة فايس", "text": "اذهب إلى [المرسى]"}),
]
ctx = M.Ctx(os.path.join(TMP, "hf"), theme="gta_guide")
t = 0.0
crashed, outs = [], {}
for what, kw in CALLS:
    kw = dict(kw)
    d = kw.pop("_dur", 4.05)
    kw.setdefault("bg", BG)
    n_el, n_js = len(ctx.els), len(ctx.js)
    out = io.StringIO()
    try:
        with contextlib.redirect_stdout(out):
            M.gta_ui_objective(ctx, t, d, **kw)
    except Exception as e:                                               # noqa: BLE001
        crashed.append(f"{what}: {type(e).__name__}: {e}")
    outs[what] = (out.getvalue(), "".join(ctx.els[n_el:]), "".join(ctx.js[n_js:]))
    t += 4.5
ok(not crashed, f"{len(CALLS)} calls with good, odd and junk values: none raised" + (f" ({crashed[:3]})" if crashed else ""))
drawn = [w for w in outs if outs[w][1]]
empty = {"all defaults": "no text", "kind title, no title and no text": "no title and no text", "no footage under it": "no footage"}
ok(sorted(set(outs) - set(drawn)) == sorted(empty) and all(m in outs[w][0] and "nothing drawn" in outs[w][0] for w, m in empty.items()),
   f"  a missing required value (the text; kind title's title and text) or no footage under it: nothing drawn, and it says why "
   f"({', '.join(sorted(set(outs) - set(drawn)))})")
log = lambda w: outs[w][0]                                                # noqa: E731
el = lambda w: outs[w][1]                                                 # noqa: E731
ok(all(x in log("junk everywhere") for x in ("kind 'weird' unknown", "distance 'far'", "targets 'lots'", "cells '12/12'", "pos 'middle'"))
   and ">42</div>" in el("junk everywhere") and HON in el("junk everywhere"),
   "  junk: the kind, distance, targets, cells and pos fall back and say so; the number 42 is its text; the default chip")
ok("the objective panel only" in log("kind title, no title") and "gtu-objective-tt" not in el("kind title, no title")
   and "gtu-objective-card" in el("kind title, no title"), "  kind title without its title: the objective panel only (said)")
LONG = "a line too long for three lines"
ok("too long for three lines" in log(LONG) and el(LONG).count('class="gtu-objective-ln ') == 3 and "…</span>" in el(LONG),
   "  a line too long for three lines: cut to three (an ellipsis), and it says shorten it")
ok("too short for the handoff" in log("kind title on a short shot") and "gtu-objective-card" not in el("kind title on a short shot")
   and "gtu-objective-tt" in el("kind title on a short shot"), "  kind title on a 1.2 s shot: the title card only (said)")
e3 = el("the full panel")
ok(e3.count('class="gtu-objective-kw k0"') == 1 and ">Vice City Marina</span>" in e3 and "1.4 MI" in e3 and ">ARRIVED<" in e3
   and ">Leonida<" in e3 and ">Stashes<" in e3 and ">/10<" in e3 and e3.count('class="gtu-objective-cell ') == 5
   and e3.count(" on\"") == 4 and 'class="gtu-objective-ds"' in e3 and HON in e3,
   "  the full panel: the keyword span, the distance + ARRIVED, the label, targets 3 / 10 (a digit strip), 4 of 5 cells, the chip")
e2 = el("two keywords")
ok('class="gtu-objective-kw k0"' in e2 and 'class="gtu-objective-kw k1"' in e2 and "800 M" in e2 and 'class="a"' not in e2,
   "  two [keywords] = two sweeps; [800, \"m\"] = 800 M; arrived \"\" keeps the readout's number (no ARRIVED)")
eo = el("odd numbers")
ok('class="n" style="right:0;font-size:26px">2</b>' in eo, "  a distance written as 2.0 shows 2 (no invented decimal)")
ok(">/3<" in eo and eo.count('class="gtu-objective-cell ') == 5 and " on\"" not in eo,
   "  targets [7, 3] = 3 / 3 (never more than its total); cells 0 = 5 dark cells")
ok("distance '1,000 m'" in log("a bad distance") and "targets '0/0'" in log("a bad distance") and "gtu-objective-dist" not in el("a bad distance"),
   "  a distance it cannot read (\"1,000 m\") and a count of 0 / 0: left out, and said")
ok(">Go to the <span" not in el("a stray bracket") and "Go to the marina" in re.sub(r"<[^>]+>", "", el("a stray bracket"))
   and "[" not in re.sub(r"<[^>]+>", "", el("a stray bracket")), "  a stray bracket: dropped, the line plain")
ea = el("Arabic, top-right")
ok('dir="rtl"' in ea and "المرسى" in ea and 'gtu-objective-kw k0 r"' in ea and "right:96px" in ea and "إعادة تمثيل" in ea and HON not in ea,
   "  Arabic: right to left (dir=rtl, the sweep the other way), its corner top-right, the chip in the video's language")
ok("Misión" in el("accented, a comma decimal") and "0.8 KM" in el("accented, a comma decimal") and "LLEGASTE" in el("accented, a comma decimal"),
   "  accented: the label as written, \"0,8 km\" read (written the page's way), the arrival word in the video's language")
ok('dir="rtl"' in el("kind title, Arabic") and 'gtu-objective-tt r"' in el("kind title, Arabic"),
   "  an Arabic title: right to left, its sweep the other way")
alljs = "\n".join(ctx.js)
ok(not re.search(r"[:,(]\s*-?(nan|inf)\b|NaN|Infinity|undefined", alljs, re.I), "no NaN / Infinity / undefined in any timeline value")
r = js_ok(alljs)
ok(r is not False, "the timeline of every call parses as JavaScript" + (" (node not found: skipped)" if r is None else ""))
lit, read, timed, rt, bad = tl_report(alljs)
ok(lit == read and timed and lit > 100, f"studio.fastx._tl_calls finds every tween with its time ({read} of {lit} literal tl calls)")
ok(not rt and not bad, f"  none made at runtime (no {', '.join(RUNTIME[:5])} ...), every ease a named one"
                       + (f" - found {rt} / {bad[:3]}" if rt or bad else ""))
drivers = alljs.count("(function(){var e=document.querySelector(")
ok(drivers >= 4 and alljs.count("onUpdate") == drivers and alljs.count("tl.fromTo(o,") == drivers,
   f"  the distance counts with our own driver: one literal tween each ({drivers}), its text a pure function of the time")
emitted = "\n".join(ctx.els) + alljs + O.CSS + U.CSS
found = [b for b in BANNED if b in emitted]
ok(not found, f"nothing emitted holds {', '.join(BANNED)}" + (f" - found {found}" if found else ""))

print("  the Shorts device:")


class _D:                                                                 # a bare Shorts builder (studio.shorts.Builder's attributes)
    def __init__(self, hf, words=(), cfg=None, shots=(), total=30.0):
        self.hf, self.words, self.cfg, self.shots, self.total = hf, list(words), cfg or {}, list(shots), total
        self.els, self.js, self.n, self.box = [], [], 0, None

    def uid(self, p="d"):
        self.n += 1
        return f"{p}{self.n}"


D0 = _D(os.path.join(TMP, "hf_short"))
SCALLS = [("defaults", {}), ("full", {"text": "Go to the [marina]", "distance": "1.4 mi", "targets": "3", "cells": [2, 4]}),
          ("junk", {"text": "Go", "kind": 5, "accent": "notacolor", "pos": None, "dur": "x"}), ("bad t", {"t": "x", "text": "Go"}),
          ("title", {"kind": "title", "title": "Vice City", "text": "Take the [highway]", "accent": "#00C2FF", "dur": 6})]
s_out, s_crash = {}, []
for what, kw in SCALLS:
    kw = dict(kw)
    tt = kw.pop("t", 1.0)
    n_el, n_js = len(D0.els), len(D0.js)
    out = io.StringIO()
    try:
        with contextlib.redirect_stdout(out):
            O.short_objective(D0, tt, **kw)
    except Exception as e:                                               # noqa: BLE001
        s_crash.append(f"{what}: {type(e).__name__}: {e}")
    s_out[what] = (out.getvalue(), "".join(D0.els[n_el:]), "".join(D0.js[n_js:]))
ok(not s_crash, f"  {len(SCALLS)} device calls with good, odd and junk values: none raised" + (f" ({s_crash})" if s_crash else ""))
ok(not s_out["defaults"][1] and "nothing drawn" in s_out["defaults"][0] and not s_out["bad t"][1] and "no time" in s_out["bad t"][0],
   "  no text / no time: nothing drawn, said why")
ok("accent 'notacolor' is not a colour" in s_out["junk"][0] and "kind '5' unknown" in s_out["junk"][0] and s_out["junk"][1]
   and ".gtu-objective-cell.on{background:#FF2E93" in s_out["full"][1], "  a bad accent / kind: the fallback, said (the page's sheet: "
                                                                          "shorts.json's accent, else ACCENT)")
sj = "\n".join(D0.js)
lit, read, timed, rt, bad = tl_report(sj)
r = js_ok(sj)
ok(r is not False and lit == read and timed and not rt and not bad and not re.search(r"NaN|Infinity|undefined", sj),
   f"  its timeline parses, every tween read with its time ({read} of {lit}), named eases, none made at runtime")
ok(not [b for b in BANNED if b in "\n".join(D0.els) + sj], f"  nothing it emits holds {', '.join(BANNED)}")
ok("\n".join(D0.els).count("<style>") == 1 and 'data-duration="4.500"' in s_out["full"][1] and 'data-duration="6.000"' in s_out["title"][1],
   f"  its sheet once a page; no dur / until = {O.SHORT_DUR:g} s, a dur its own")
D1 = _D(os.path.join(TMP, "hf_short1"), cfg={"devices": [{"type": "objective", "t": 1.0, "until": "neverword", "text": "Go"}]})
out = io.StringIO()
try:
    with contextlib.redirect_stdout(out):
        O.short_objective(D1, 1.0, dur=1.5, text="Go")
    fine = 'data-duration="4.500"' in "".join(D1.els) and "could not be read" in out.getvalue()
except BaseException as e:                                                # noqa: BLE001 - (a SystemExit here is the bug)
    fine = False
    print("     ", type(e).__name__, e)
ok(fine, "  an \"until\" word never said (studio.shorts.when stops with SystemExit): never a stopped build - its own length, said")
shutil.rmtree(TMP, ignore_errors=True)

# ====================================================================================== 3. a real page in 16:9 (hf_build)
print("3. a real page in 16:9 (hf_build):")
from studio import hf_build                                               # noqa: E402
SLUG = "_gta_ui_objective_test"
hd = os.path.join(ROOT, "projects", SLUG)


def tags(pg):
    return [(round(float(a), 2), float(d), "left:" in sty) for a, d, sty in
            re.findall(r'data-start="([\d.]+)" data-duration="([\d.]+)"[^>]*><div class="rcp-gt[^"]*" style="([^"]*)"', pg)]


try:
    shutil.rmtree(hd, ignore_errors=True)
    os.makedirs(os.path.join(hd, "media"))
    ff("-f", "lavfi", "-t", "30", "-i", "anullsrc=r=48000:cl=mono", os.path.join(hd, "voice.wav"))
    for i in range(1, 13):
        clip(os.path.join(hd, "media", f"shot_{i}.mp4"), 3.2, hue=i * 29)
    W = [("Go", 0.3), ("to", 0.5), ("the", 0.6), ("Vice", 0.9), ("City", 1.1), ("Marina", 1.3), ("it's", 1.6), ("three", 2.0), ("stashes", 2.25),
         ("left", 2.5), ("one", 3.2), ("point", 3.4), ("four", 3.6), ("miles", 3.85), ("and", 4.1), ("you're", 4.3), ("there", 4.6),
         ("go", 5.4), ("now", 6.0), ("card", 7.5),
         ("Vice", 9.3), ("City", 9.6), ("take", 10.7), ("the", 10.9), ("highway", 11.5), ("downtown", 11.8), ("fast", 12.5),
         ("اذهب", 14.3), ("إلى", 14.6), ("المرسى", 15.0), ("الآن", 15.5),
         ("Ve", 17.3), ("al", 17.5), ("puerto", 17.9), ("deportivo", 18.3), ("ya", 19.0), ("nothing", 20.5), ("empty", 22.5),
         ("Port", 24.3), ("Gellhorn", 24.6), ("find", 25.6), ("the", 25.8), ("stash", 26.0), ("here", 26.3), ("done", 27.9)]
    json.dump({"duration": 29.4, "audio": os.path.join(hd, "voice.wav"), "words": [{"w": w, "s": s, "e": s + 0.22} for w, s in W]},
              open(os.path.join(hd, "words.json"), "w", encoding="utf-8"))
    OBJ = "gta_ui_objective"
    SH = [{"id": 1, "start": 0.0, "template": {"type": OBJ, "text": "Go to the [Vice City Marina]", "label": "Leonida", "distance": "1.4 mi",
                                              "arrive": "there", "targets": "3/10", "targets_label": "Stashes", "cells": "4/5",
                                              "cells_label": "Battery"}},
          {"id": 2, "start": 3.0}, {"id": 3, "start": 5.0},
          {"id": 4, "start": 7.0, "kind": "card", "template": {"type": OBJ, "text": "Go to the [marina]"}},
          {"id": 5, "start": 9.0, "template": {"type": OBJ, "kind": "title", "title": "Vice City", "label": "Leonida",
                                              "text": "Take the [highway] downtown", "at_word": "Vice"}},   # (the planners' at_word:
          #                                       the title's word - tplsync reads a "title" as a heading, after the objective's words)
          {"id": 6, "start": 12.0},
          {"id": 7, "start": 14.0, "template": {"type": OBJ, "text": "اذهب إلى [المرسى] الآن", "label": "ليونيدا", "pos": "right",
                                               "chip": "إعادة تمثيل · ليست لعبة حقيقية"}},
          {"id": 8, "start": 17.0, "template": {"type": OBJ, "text": "Ve al [puerto deportivo]", "label": "Misión", "distance": "0,8 km",
                                               "arrived": "Llegaste", "chip": "Recreación · no es el juego real"}},
          {"id": 9, "start": 20.0, "template": {"type": OBJ}},
          {"id": 10, "start": 22.0, "template": {"type": OBJ, "kind": "title"}},
          {"id": 11, "start": 24.0, "template": {"type": OBJ, "kind": "title", "title": "Port Gellhorn", "text": "Find the [stash] here"}},
          {"id": 12, "start": 27.5}]                                     # (11: no at_word - tplsync starts it late: its cut - 2.2 s)
    for s_ in SH:
        s_.setdefault("kind", "video")
        s_.update(queries=["x"], must_show="x", overlays=[])
    json.dump({"subject": "GTA 6 objective", "motion": True, "theme": "gta_guide", "style": "gta_guide", "cuts_only": True, "burns": 0,
               "wipes": 0, "glitch": False, "icons": False, "money_rain": False, "captions": False, "game_tags": {"corner": "tl"}, "shots": SH},
              open(os.path.join(hd, "plan.json"), "w", encoding="utf-8"))
    ROCK = {"platform": "youtube", "kind": "video", "from": 0, "to": 3, "channel": "Rockstar Games",
            "title": "Grand Theft Auto V: The Official Trailer", "query": "Grand Theft Auto V official trailer"}
    reg = {str(i): dict(ROCK, file=f"media/shot_{i}.mp4") for i in range(1, 13) if i != 4}
    reg["4"] = {"platform": "none", "file": None, "kind": "card"}
    json.dump(reg, open(os.path.join(hd, "sources.json"), "w", encoding="utf-8"))
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        hf_build.build(SLUG)
    lg = out.getvalue()
    pg = open(os.path.join(hd, "hf", "index.html"), encoding="utf-8").read()
    els = re.findall(r'<div id="(gtuo\d+)" class="clip tpl gtu-objective gtu-objective-h" data-start="([\d.]+)" data-duration="([\d.]+)"', pg)
    starts = {round(float(a), 2): (eid, float(d)) for eid, a, d in els}
    ok(sorted(starts) == [0.0, 9.0, 14.0, 17.0, 25.3], f"drawn on the 5 shots that give it text and footage ({sorted(starts)})")
    ok("shot 1: gta_ui_objective stays on through 2 cuts (over shots 2, 3)" in lg and starts.get(0.0, ("", 0))[1] == 5.55,
       "the panel stays on through the next 2 plain shots, stopped by the card (0 -> 5.55 s: 0.4 s after the last cut + its fade)")
    ok("shot 5: gta_ui_objective stays on through 1 cut (over shot 6)" in lg, "  the title's panel over the next plain shot too")
    ok("no footage under it" in lg and "no text (the objective" in lg and "no title and no text" in lg,
       "  nothing on the card shot (no footage under it), nor where the plan gives no text / no title - the build log says why")
    ok("WARNING" not in lg and not re.search(r'<video[^>]*src="media/mm\d+_shot_1\.mp4"[^>]*data-hold', pg),
       "  it never draws its own copy of the footage (no WARNING): the shot's own clip carries on under it")
    e1 = starts.get(0.0, ("x",))[0]

    def step(eid, sel, at, kind="fromTo"):
        """the page has the call tl.<kind>("#<eid><sel>", ...) at exactly `at` s"""
        return re.search(r'tl\.' + kind + r'\("#' + eid + re.escape(sel) + r'",[^;]*?,' + re.escape(f"{at:.3f}") + r'\);', pg) is not None
    ok(step(e1, " .gtu-objective-kw.k0", 0.82), "the keyword sweeps into the accent ON 'Vice' (0.82 s: 0.08 s before the word)")
    ok(step(e1, " .gtu-objective-dc.d0 .gtu-objective-ds", 1.94) and step(e1, " .gtu-objective-tally", 1.82),
       "  the targets roll in ON 'three' (1.94 s), the tally row with them (never a 0 waiting for its word)")
    ok(step(e1, " .gtu-objective-dist .a", 4.55) and step(e1, " .gtu-objective-dia polygon", 4.55) and step(e1, " .gtu-objective-sheen", 4.59),
       "  ARRIVED, the diamond's fill and the sheen ON 'there' (4.55 s), over the second shot it stays on")
    ok(re.search(r'tl\.fromTo\(o,\{v:1\.4\},\{v:0,duration:3\.050,ease:"none",onUpdate:function\(\)\{[^}]*\}\},1\.200\)', pg) is not None,
       "  the distance counts 1.4 -> 0 from 1.20 s to 0.3 s before the arrival (our own driver)")
    e5 = starts.get(9.0, ("x",))[0]
    ok(step(e5, " .gtu-objective-tt", 9.5) and step(e5, " .gtu-objective-tw", 10.6) and step(e5, " .gtu-objective-card", 10.65)
       and step(e5, " .gtu-objective-kw.k0", 11.42),
       "the title kind: its sweep after it rises (9.50 s), the handoff ON 'take' (10.60 s), the panel (10.65 s), 'highway' ON its word (11.42 s)")
    ok(step(e5, " .gtu-objective-lock", 11.02, "set") and not step(e5, " .gtu-objective-lock", 12.0, "set"),
       "  the lockup and its scrim are gone before its shot's cut (11.02 s)")
    e11 = starts.get(25.3, ("x",))[0]
    ok(step(e11, " .gtu-objective-tw", 26.5) and step(e11, " .gtu-objective-card", 26.55) and step(e11, " .gtu-objective-lock", 26.92, "set"),
       "  a title with no at_word, started late by the renderer (25.30 s, its objective already said): still the handoff, as soon as the "
       "title has been read (26.50 s), gone before its cut")
    e7 = starts.get(14.0, ("x",))[0]
    ok(re.search(r'tl\.fromTo\("#' + e7 + r' \.gtu-objective-kw\.k0",\{backgroundPosition:"0% 0%"\},\{backgroundPosition:"100% 0%"', pg) is not None
       and step(e7, " .gtu-objective-kw.k0", 14.92), "the Arabic keyword sweeps right to left ON its word too (14.92 s, the Unicode matcher)")
    e8 = starts.get(17.0, ("x",))[0]
    ok(step(e8, " .gtu-objective-kw.k0", 17.82) and "Misión" in pg and ("0.8 KM" in pg or "0,8 KM" in pg) and "LLEGASTE" in pg,
       "the accented line: its keyword ON 'puerto' (17.82 s), MISIÓN, 0.8 KM, the arrival word as given")
    ok(pg.count(HON) == 5 and "إعادة تمثيل · ليست لعبة حقيقية".upper() in pg and "RECREACIÓN · NO ES EL JUEGO REAL" in pg,
       f"the honesty chip on every one (the panel, two title cards and their panels: {pg.count(HON)}; the Arabic / Spanish words as given)")
    tg = {a: left for a, _d, left in tags(pg)}
    ok(tg.get(0.0) is False and tg.get(3.0) is False and tg.get(5.0) is False and tg.get(9.0) is False and tg.get(12.0) is False,
       f"the game tag goes top-RIGHT on the panel's shots and the shots it stays over - off the top-left it uses, against the plan's own "
       f"\"tl\" ({sorted(tg.items())})")
    ok(tg.get(14.0) is True and tg.get(17.0) is False and tg.get(20.0) is True and tg.get(24.0) is False and 7.0 not in tg,
       "  top-left under the top-right Arabic panel; the plan's own corner where nothing is drawn; none on the card")
    ok(pg.count('dir="rtl"') >= 2 and "المرسى" in pg and "ليونيدا" in pg, "an Arabic line and label drawn right to left")
    r = js_ok("\n".join(re.findall(r"<script>([\s\S]*?)</script>", pg)))
    ok(r is not False, "the page's timeline parses as JavaScript" + (" (node not found: skipped)" if r is None else ""))
    css = pg[pg.find("<style>"):pg.find("</style>")]
    acc = M.THEMES["gta_guide"]["accent"]
    ok(css.count(".gtu-objective-card{") == 1 and f".gtu-objective-cell.on{{background:{acc}" in css and "__A__" not in css
       and "@font-face{font-family:'GTUH'" in css, f"its CSS on the page once, in the host style's accent ({acc}), our fonts declared")
except Exception as e:                                                   # noqa: BLE001
    import traceback
    traceback.print_exc()
    ok(False, f"the 16:9 page builds: {type(e).__name__}: {e}")
finally:
    shutil.rmtree(hd, ignore_errors=True)

# ====================================================================================== 4. a real page in 9:16 (the Shorts engine)
print("4. a real page in 9:16 (the Shorts engine):")
from studio import shorts as SHO, shortstyles as SS                       # noqa: E402
from studio.clipper import page as short_page                            # noqa: E402


def build_short(slug, shots, words, devs, cfg=None):
    """a Short's page the way studio.shorts.build makes it: its Builder, the shots as video windows, the devices through the build's
    own loop (t from at / t, dur 1.5 by default, at / until / cross / type off), its page writer -> (page, the builder, the logs)"""
    pd = os.path.join(ROOT, "projects", slug)
    shutil.rmtree(pd, ignore_errors=True)
    hf = os.path.join(pd, "hf_short")
    os.makedirs(os.path.join(hf, "media"))
    total = round(sum(d for d in shots), 3)
    cf = dict({"format": "commentary", "zoom": [1.0, 1.04], "devices": devs}, **(cfg or {}))
    B = SHO.Builder(slug, cf, words, total)
    t, k = 0.0, 0
    for k, d in enumerate(shots):
        clip(os.path.join(hf, "media", f"s{k}.mp4"), d + 0.2, size="1080x1920", hue=k * 50)
        B.shots.append({"t": round(t, 3), "dur": d})
        B.video(f"w{k}", f"media/s{k}.mp4", t, d, 3 if k % 2 == 0 else 5)
        t += d
    fns = dict(SS.DEVICES, **O.SHORTS)                                    # (registered the way the integrator registers it)
    logs = []
    for d0 in devs:
        d = dict(d0)
        d["t"] = SHO.when(d.get("at", d.get("t")), words, 0.0)
        d["dur"] = round(min(float(d.get("dur", 1.5)), total - d["t"]), 3)
        o_ = io.StringIO()
        with contextlib.redirect_stdout(o_):
            fns[d["type"]](B, **{k_: v for k_, v in d.items() if k_ not in ("type", "at", "cross", "until")})
        logs.append((o_.getvalue(), dict(getattr(B, "_gtu_objective", {}) or {})))
        B._gtu_objective = None
    short_page(hf, {"faces": list(SS.FACES), "css": ""}, 1080, 1920, total, B.els, B.js)
    return open(os.path.join(hf, "index.html"), encoding="utf-8").read(), B, logs, hf


S1 = "_gta_ui_objective_test_s"
S2 = "_gta_ui_objective_test_s2"
try:
    WS = [{"w": w, "s": s, "e": s + 0.22} for w, s in
          [("Go", 0.2), ("to", 0.42), ("the", 0.6), ("marina,", 0.95), ("it's", 1.2), ("one", 1.45), ("point", 1.7), ("four", 1.95),
           ("miles,", 2.2), ("three", 2.9), ("stashes", 3.15), ("and", 3.5), ("you're", 3.75), ("there", 4.1), ("Vice", 4.9), ("City.", 5.25),
           ("Take", 6.6), ("the", 6.85), ("highway", 7.2), ("into", 7.55), ("the", 7.7), ("city", 7.9), ("now", 9.2)]]
    DEVS = [{"type": "objective", "at": "Go", "text": "Go to the [marina]", "label": "Leonida", "distance": "1.4 mi", "arrive": "there",
             "targets": "3/10", "targets_label": "Stashes", "until": "Vice"},
            {"type": "objective", "at": "Vice", "kind": "title", "title": "Vice City", "label": "Leonida",
             "text": "Take the [highway] into the city"},
            {"type": "objective", "t": 9.0}]
    pg, B, logs, hf = build_short(S1, [2.6, 2.0, 3.4, 2.4], WS, DEVS, {"accent": "#FF2E93"})
    (_l1, s1), (_l2, s2), (l3, s3) = logs
    ok(s1.get("dur") == 4.7 and s2.get("dur") == O.SHORT_DUR and re.search(r'class="clip gtu-objective gtu-objective-v" data-start="0\.200" '
                                                                          r'data-duration="4\.700"', pg) is not None,
       f"\"until\": 'Vice' ends the first on its word (4.70 s); the second, with neither: {O.SHORT_DUR:g} s (never the build's 1.5 s)")
    ok(not s3 and "nothing drawn" in l3 and pg.count('class="clip gtu-objective ') == 2, "  a device with no text: nothing drawn, said why")
    ok(s1.get("keywords") == [0.87] and s1.get("targets") == 2.84 and s1.get("arrive") == 4.05 and s1.get("count") == [1.4, 3.75],
       f"its steps ON their words: 'marina' 0.87 s, 'three' 2.84 s, ARRIVED on 'there' 4.05 s, the count before it ({s1})")
    ok(s2.get("title_sweep") == 5.4 and s2.get("handoff") == 6.5 and s2.get("keywords") == [7.12] and s2.get("arrive") == 8.4,
       f"  the title kind: its sweep 5.40 s, the handoff ON 'Take' 6.50 s, 'highway' 7.12 s, the arrival 1 s before it goes ({s2})")
    bx, tb = s1.get("box") or (0, 0, 9999, 9999), s2.get("title_box") or (0, 0, 9999, 9999)
    ok(72 <= bx[0] and bx[2] <= 936 and 230 <= bx[1] and bx[3] <= 1480 and 72 <= tb[0] and tb[2] <= 936 and tb[3] <= 1480
       and tb[1] > (s2.get("box") or bx)[3] + 18,
       f"inside the Shorts safe zone x 72-936, y 230-1480 (panel {tuple(round(x) for x in bx)}, title {tuple(round(x) for x in tb)}); the "
       f"title lockup under the panel (never crossing it at the handoff)")
    ok(pg.count("<style>") == 2 and "@font-face{font-family:'GTUH';src:url('fonts/BarlowCondensed-SemiBold.ttf')" in pg
       and ".gtu-objective-cell.on{background:#FF2E93" in pg and "__A__" not in pg
       and all(os.path.isfile(os.path.join(hf, "fonts", f)) for f in ("BarlowCondensed-SemiBold.ttf", "BarlowCondensed-ExtraBold.ttf", "Inter.ttf")),
       "its sheet once on the Short's page, in the Short's accent, its fonts declared and copied next to the page")
    ok(pg.count(HON) == 3 and ".gtu-objective-v .gtu-objective-pc{transform:scale(1.4)" in pg
       and ".gtu-objective-v .gtu-objective-tch{transform:scale(1.4)" in pg, "  the honesty chip on (phone size)")
    sj = "\n".join(re.findall(r"<script>([\s\S]*?)</script>", pg))
    r = js_ok(sj)
    lit, read, timed, rt, bad = tl_report("\n".join(B.js))
    ok(r is not False and lit == read and timed and not bad, f"the Short's timeline parses; its tweens read with their times ({read})")
    WA = [{"w": w, "s": s, "e": s + 0.22} for w, s in [("اذهب", 0.3), ("إلى", 0.6), ("المرسى", 1.0), ("الآن", 1.5), ("بسرعة", 2.6)]]
    pa, BA, la, _hfa = build_short(S2, [4.0], WA, [{"type": "objective", "at": "اذهب", "text": "اذهب إلى [المرسى] الآن", "pos": "right",
                                                    "label": "ليونيدا", "dur": 3.5}])
    sa = la[0][1]
    ba = sa.get("box") or (0, 0, 9999, 9999)
    ok(sa.get("in") == 0.3 and sa.get("keywords") == [0.92] and 'dir="rtl"' in pa and "right:144px" in pa and ba[2] <= 936,
       f"an Arabic Short: on 'اذهب' (0.30 s), its keyword ON 'المرسى' (0.92 s), right to left, top-right inside the safe zone ({sa})")
except Exception as e:                                                   # noqa: BLE001
    import traceback
    traceback.print_exc()
    ok(False, f"the 9:16 page builds: {type(e).__name__}: {e}")
finally:
    shutil.rmtree(os.path.join(ROOT, "projects", S1), ignore_errors=True)
    shutil.rmtree(os.path.join(ROOT, "projects", S2), ignore_errors=True)

# ====================================================================================== 5. its turn in motion_gtaui.demo()
print("5. its turn in motion_gtaui.demo()'s reel:")
TMP5 = tempfile.mkdtemp(prefix="gtuo_demo_")
try:
    class _Reel(GU.Reel):                                                 # test clips stand in for the official pack (not on every PC)
        def clip(self, name, video, at, dur, slow=1.0):
            return clip(os.path.join(self.hf, "src", f"{name}.mp4"), dur + 0.1, hue=int(at * 10) % 360)

    hf5 = os.path.join(TMP5, "demo", "hf")
    os.makedirs(os.path.join(hf5, "src"))
    c5 = M.Ctx(hf5, theme="gta_countdown")
    D5 = _Reel(c5, hf5)
    with contextlib.redirect_stdout(io.StringIO()):
        O.demo(D5)
    from studio import hf_build as HB                                    # (the page the way motion_gtaui.demo writes it)
    HB.borrow_theme(c5, M.gta_ui_objective)
    css5 = HB._motion_css(c5)
    pg5 = re.sub(r"<style>.*?</style>", lambda _m: "<style>" + css5 + "</style>", M.page(c5, D5.t), count=1, flags=re.S)
    wd = json.load(open(os.path.join(TMP5, "demo", "words.json"), encoding="utf-8"))
    said = [w["w"] for w in wd["words"]]
    ok([n for n, _t in D5.shown] == ["gta_ui_objective", "gta_ui_objective"] and all(x in said for x in ("marina,", "there", "Take", "highway")),
       f"its turn draws both kinds, with the narrator's words in the reel's words.json ({len(said)} words, {D5.t:.1f} s)")
    m = re.search(r'tl\.fromTo\("#(gtuo\d+) \.gtu-objective-kw\.k0",[^;]*?,(\d+\.\d+)\);', pg5)
    w_m = next(w["s"] for w in wd["words"] if w["w"] == "marina,")
    ok(m is not None and abs(float(m.group(2)) - (w_m - 0.08)) < 0.002, "  the keyword ON 'marina' in the reel too")
    ok(re.search(r'\.gtu-objective-dist \.a",\{opacity:0,y:8\}', pg5) is not None and ".gtu-objective-tw" in pg5 and pg5.count(HON) >= 3
       and css5.count(".gtu-objective-card{") == 1, "  ARRIVED, the title's handoff, the chips; the shared sheet once")
    r = js_ok("\n".join(re.findall(r"<script>([\s\S]*?)</script>", pg5)))
    ok(r is not False, "  the reel's timeline parses" + (" (node not found: skipped)" if r is None else ""))
except Exception as e:                                                   # noqa: BLE001
    import traceback
    traceback.print_exc()
    ok(False, f"its demo turn: {type(e).__name__}: {e}")
finally:
    shutil.rmtree(TMP5, ignore_errors=True)

# ====================================================================================== 6. a crafted distance (the review's must-fix 3)
print("6. a crafted distance never breaks the page's script (2026-11-23 review, must-fix 3):")
CRAFT = ("1 a</script>", [1, "a</script>"], "2 km</b>", "3 x<!--", [1.4, 'mi">'], "4 m/s")
ok(all(O._dist(v) is None for v in CRAFT) and O._dist("1.4 mi") == (1.4, 1, "mi") and O._dist([800, "m"]) == (800.0, 0, "m")
   and O._dist("0,8 km") == (0.8, 1, "km") and O._dist("12 Meilen") == (12.0, 0, "Meilen") and O._dist("5 كم") == (5.0, 0, "كم")
   and O._dist([2, "mi."]) == (2.0, 0, "mi."),
   "the unit is letters, spaces, '.' and '°' only - '<', '>', '/' and quotes refused, its list form through the very same check "
   "(a distance with one: left out, said); 1.4 mi, [800, \"m\"], 0,8 km, 12 Meilen, an Arabic unit still read")
MARKS = {"2 किमी": "किमी", "3 किलोमीटर": "किलोमीटर", "4 กิโลเมตร": "กิโลเมตร", "5 কিমি": "কিমি", "6 கிமீ": "கிமீ"}
ok(all(O._dist(s) == (float(s.split()[0]), 0, u) for s, u in MARKS.items()) and O._dist([1.5, "किमी"]) == (1.5, 1, "किमी")
   and all(O._dist(v) is None for v in ("2 कि<", "2 कि/मी", [2, 'कि"'], "2 ि", "2 ि мі")),
   "a unit with vowel signs (Hindi, Bengali, Tamil, Thai: किमी, किलोमीटर, กิโลเมตร, কিমি, கிமீ - the verify's low) is read, "
   "text and list form; a mark never lets '<', '/' or a quote through, and a unit never STARTS with a mark")
TMP6 = tempfile.mkdtemp(prefix="gtuo_craft_")
STUB = ("const src=require('fs').readFileSync(process.argv[1],'utf8');const mk=()=>{const t={};for(const k of ['set','to','from',"
        "'fromTo','add','call'])t[k]=()=>t;return t;};const window={};const document={querySelector:()=>({textContent:''}),"
        "querySelectorAll:()=>[]};const gsap={timeline:()=>mk()};new Function('window','document','gsap',src)(window,document,gsap);"
        "process.stdout.write(window.__timelines&&window.__timelines.main?'SET':'UNSET');")


def cut_scripts(pg):
    """the page's inline scripts the way a browser's HTML tokenizer cuts them: each <script ...> runs to the FIRST "</script" (any
    case) followed by a space, "/" or ">" - wherever that sits"""
    out = []
    for m_ in re.finditer(r"<script\b[^>]*>", pg, re.I):
        rest = pg[m_.end():]
        e_ = re.search(r"</script[\t\n\f\r />]", rest, re.I)
        out.append(rest[:e_.start()] if e_ else rest)
    return out


def timeline_set(pg, name):
    """(node --check passes, the script runs to window.__timelines["main"]) for the page's main script as the tokenizer cuts it; None
    = no node on this PC"""
    main = next((s_ for s_ in cut_scripts(pg) if "gsap.timeline(" in s_), "")
    p_ = os.path.join(TMP6, name + ".js")
    open(p_, "w", encoding="utf-8").write(main)
    try:
        chk = subprocess.run(["node", "--check", p_], capture_output=True, text=True, encoding="utf-8", timeout=60)
        run = subprocess.run(["node", "-e", STUB, p_], capture_output=True, text=True, encoding="utf-8", timeout=60)
    except (OSError, subprocess.TimeoutExpired):
        return None
    return (chk.returncode == 0 and 'window.__timelines["main"] = tl;' in main, run.returncode == 0 and run.stdout.strip() == "SET")


SLUG6 = "_gta_ui_objective_test_craft"
hd6 = os.path.join(ROOT, "projects", SLUG6)
try:
    shutil.rmtree(hd6, ignore_errors=True)
    os.makedirs(os.path.join(hd6, "media"))
    ff("-f", "lavfi", "-t", "10", "-i", "anullsrc=r=48000:cl=mono", os.path.join(hd6, "voice.wav"))
    for i in range(1, 4):
        clip(os.path.join(hd6, "media", f"shot_{i}.mp4"), 3.2, hue=i * 70)
    W6 = [(w, 0.3 + 3.0 * k + 0.3 * j) for k in range(3) for j, w in enumerate(("Go", "to", "the", "marina", "now"))]
    json.dump({"duration": 9.4, "audio": os.path.join(hd6, "voice.wav"), "words": [{"w": w, "s": round(s, 3), "e": round(s + 0.22, 3)}
                                                                                   for w, s in W6]},
              open(os.path.join(hd6, "words.json"), "w", encoding="utf-8"))
    SH6 = [{"id": 1, "start": 0.0, "template": {"type": "gta_ui_objective", "text": "Go to the [marina]", "distance": "1 a</script>"}},
           {"id": 2, "start": 3.0, "template": {"type": "gta_ui_objective", "text": "Go to the [marina]", "distance": [1, "a</script>"]}},
           {"id": 3, "start": 6.0, "template": {"type": "gta_ui_objective", "text": "Go to the [marina]", "distance": "1.4 mi"}}]
    for s_ in SH6:
        s_.update(kind="video", queries=["x"], must_show="x", overlays=[])
    json.dump({"subject": "GTA 6 objective", "motion": True, "theme": "gta_guide", "style": "gta_guide", "cuts_only": True, "burns": 0,
               "wipes": 0, "glitch": False, "icons": False, "money_rain": False, "captions": False, "shots": SH6},
              open(os.path.join(hd6, "plan.json"), "w", encoding="utf-8"))
    ROCK6 = {"platform": "youtube", "kind": "video", "from": 0, "to": 3, "channel": "Rockstar Games",
             "title": "Grand Theft Auto V: The Official Trailer", "query": "Grand Theft Auto V official trailer"}
    json.dump({str(i): dict(ROCK6, file=f"media/shot_{i}.mp4") for i in range(1, 4)}, open(os.path.join(hd6, "sources.json"), "w",
                                                                                        encoding="utf-8"))
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        hf_build.build(SLUG6)
    lg6 = out.getvalue()
    pg6 = open(os.path.join(hd6, "hf", "index.html"), encoding="utf-8").read()
    body6 = pg6.split("</style>", 1)[-1]
    ok(lg6.count("is not a distance as said") == 2 and body6.count('class="gtu-objective-card"') == 3 and "1.4 MI" in body6
       and "A</SCRIPT" not in pg6.upper(),
       "a 16:9 page (hf_build) with \"distance\": \"1 a</script>\" and [1, \"a</script>\"]: both left out and said, the three panels "
       "drawn (the good one's 1.4 MI too), no raw '</script>' of theirs anywhere on the page")
    r6 = timeline_set(pg6, "page16x9")
    ok(r6 is None or r6 == (True, True), "  the page's script, cut the way the HTML tokenizer cuts it, passes node --check and runs to "
                                         "window.__timelines[\"main\"] (the timeline is set)" + (" - no node on this PC" if r6 is None else f" {r6}"))
    pgS, BS, logsS, _hfS = build_short("_gta_ui_objective_test_craft_s", [3.0, 3.0], [{"w": w, "s": s, "e": s + 0.22} for w, s in W6[:10]],
                                       [{"type": "objective", "at": "Go", "text": "Go to the [marina]", "distance": "1 a</script>", "dur": 2.6},
                                        {"type": "objective", "t": 3.1, "text": "Go to the [marina]", "distance": [1, "a</script>"],
                                         "dur": 2.6}])
    rS = timeline_set(pgS, "short9x16")
    ok(sum("is not a distance as said" in l_ for l_, _s in logsS) == 2 and pgS.count('class="gtu-objective-card"') == 2
       and (rS is None or rS == (True, True)),
       "the 9:16 device with both: left out and said, both panels drawn, its page's script passes node --check and sets the timeline"
       + (" - no node on this PC" if rS is None else ""))
    sp6 = O._spec("t", text="Go to the [marina]", distance="1.4 mi")    # (and a unit that got past the check: written by U.js)
    sp6["dist"] = (1.4, 1, "a</script><!--")
    g6 = O.GEO["h"]
    L6 = O._layout(sp6, g6, g6["x"], g6["W"] - g6["x"], g6["y"], g6["maxw"], ".")
    j6 = []
    O._draw(j6, "#e1", sp6, g6, L6, 0.0, 6.0, 5.95, [], [])
    t6 = U.script("".join(j6))
    try:
        ev6 = subprocess.run(["node", "-e", "const s=require('fs').readFileSync(0,'utf8');let txt=null;const document={querySelector:()=>("
                                            "{set textContent(v){txt=v}})};const tl={set(){},to(){},from(){},fromTo(o,a,b){if(b&&b.onUpdate)"
                                            "{o.v=0;b.onUpdate();}}};eval(s);process.stdout.write(JSON.stringify(txt));"],
                             input=t6, capture_output=True, text=True, encoding="utf-8", timeout=60)
        txt6 = json.loads(ev6.stdout) if ev6.returncode == 0 else "(failed)"
    except (OSError, subprocess.TimeoutExpired, ValueError):
        txt6 = None
    ok(not re.search(r"</|<!--", t6) and (txt6 is None or txt6 == "0.0 A</SCRIPT><!--"),
       f"  even a unit that got past the check could never end the script: U.js writes it as '<\\/' / '<\\u0021--', the readout still "
       f"shows it as written ({txt6!r})")
except Exception as e:                                                   # noqa: BLE001
    import traceback
    traceback.print_exc()
    ok(False, f"the crafted distance pages: {type(e).__name__}: {e}")
finally:
    shutil.rmtree(hd6, ignore_errors=True)
    shutil.rmtree(os.path.join(ROOT, "projects", "_gta_ui_objective_test_craft_s"), ignore_errors=True)
    shutil.rmtree(TMP6, ignore_errors=True)

print(f"\n{N['ok']} ok, {N['bad']} failed")
sys.exit(1 if N["bad"] else 0)
