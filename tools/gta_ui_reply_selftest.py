"""GTA UI device, item 6 of handoffs/2026-11-22-gta-components.md (on the owner's PC): gta_ui_reply - the reply-to-a-comment opener
(studio/gtaui/reply.py): the 16:9 template and the Shorts device `reply`, HAND PLANS ONLY -
  1. registered: the template on studio.motion with the spec's params (all optional: a missing handle / text draws nothing), held
     ("auto", at most MAX_HOLD s), hand_only (an automatic plan drops it, said; a hand plan keeps it), the Shorts device with the same
     keys (+ accent) and SHORTS naming it; the header line first in the module's, the template's and the device's docstring; its CSS
     once in the shared sheet; nothing of the source folder copied (their blob shas), nothing embedded;
  2. bad / missing values never crash: a bad optional value falls back and says so, a missing handle / text / footage draws nothing
     and says why; a long comment is cut (said), a CJK line and emoji fit; every call's timeline parses (node) with no NaN,
     studio.fastx._tl_calls finds every tween (none made at runtime) and every ease is a named one; nothing emitted holds http, three,
     Math.random, Date, document.fonts or getBoundingClientRect; no RECREATION chip (a comment is not game UI);
  3. a real small page in 16:9 (hf_build, ffmpeg test clips, a words.json): the dock ON the first word after the comment is read out,
     the card's tap ON its answer word and its dock right after, held through the next plain shots and stopped by a card, nothing on
     a shot with no footage nor with no handle, the dimmed hold off by its own cut, the game tag moved off the corner it docks in
     (against the plan's own corner), an accented and an Arabic line drawn (the Arabic one right to left, on its word), the page's
     timeline parsing, Fast export baking the dimmed hold's window (its backdrop filter);
  4. a real small page in 9:16 (the Shorts engine's Builder, the build's own device loop, its page writer): the dock / the tap on
     their words, "until" / the default length, inside the Shorts safe zone, docked in the hook zone, the captions hidden while the
     comment is big, its sheet + font on the page once, an Arabic Short;
  5. its turn in motion_gtaui.demo()'s reel (test clips standing in for the official pack): never an invented comment, its words,
     both kinds, the steps on their words, the timeline;
  6. the 2026-11-23 review's lows: a French mark that stands alone ("vraiment ?") glued to its word - never a line that starts with
     it; on a real 16:9 page with captions on (a hand plan), no caption group - nor Game Hype's one-word captions - while the comment
     is big (hidden through ctx.caps_off, never blurred under the scrim); the Short's CSS comment says it is adapted.
The scratch projects projects/_gta_ui_reply_test* are removed at the end. No network, no render.
   python tools/gta_ui_reply_selftest.py"""
import contextlib, hashlib, inspect, io, json, os, re, shutil, subprocess, sys, tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
os.chdir(ROOT)
N = {"ok": 0, "bad": 0}


def ok(cond, what):
    N["ok" if cond else "bad"] += 1
    print(("  ok   " if cond else "  FAIL ") + what)


from studio import motion as M, motion_gtaui as GU, gtaui as U, gtakit as K, fastx as FX     # noqa: E402
from studio.gtaui import reply as R                                                           # noqa: E402

HON = U.HONEST
SRC = "shorts/41-comment-reply/index.html"
SPEC = [("handle", ""), ("text", ""), ("kind", "sticker"), ("label", "Reply to"), ("reply", "Reply"), ("answered", "Video reply"),
        ("answer", "")]
BANNED = ("http", "three", "Math.random", "Date", "document.fonts", "getBoundingClientRect")
RUNTIME = ("gsap.to(", "gsap.from", "gsap.timeline(", "gsap.set(", "tl.add(", "tl.call(", "setTimeout", "setInterval", "requestAnimationFrame",
           "KitMotion", "Look.", "new Function", "eval(")
EASE = re.compile(r"none|linear|(?:power[0-4]|sine|expo|circ|quad|cubic|quart|quint|strong)\.(?:in|out|inOut)|back\.(?:in|out|inOut)(?:\([\d.]+\))?")
THEIRS = {"a40266bb411b75a3c3cb53058fa17cf94e0dd29c": "DECISIONS.md", "609cef95165deb5913d10adf9259dfa9eca723f5": "README.md",   # their
          "94844462e33a183df0d9b7d28361fae3914bbb6a": "hyperframes.json", "2e767a0cd4846879dae569d6695c97ecacb9b2f6": "index.html",   # tree
          "6a68865f35d565e2471f76da9cb931149a2a1f66": "meta.json", "4723c977f03ef026e917df82da3044f1c8c61691": "package.json"}   # at 81181fd:
#                                                                  shorts/41-comment-reply/ (no media/ folder)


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


def at(js, sel, t, kind="fromTo"):
    """the timeline has the call tl.<kind>("<sel>", ...) at exactly t s"""
    return re.search(r'tl\.' + kind + r'\("' + re.escape(sel) + r'",[^;]*?,' + re.escape(f"{t:.3f}") + r'\);', js) is not None


# ====================================================================================== 1. registered
print("1. registered:")
fn = getattr(M, "gta_ui_reply", None)
ok(callable(fn) and fn is R.gta_ui_reply and fn in GU.TEMPLATES and R in GU.MODULES,
   "gta_ui_reply is a plain function on studio.motion, loaded by motion_gtaui from studio/gtaui/reply.py")
ok("studio.gtaui.reply" not in GU.FAILED and not any("reply" in w for w in GU.WARN),
   f"  the package import loaded it with nothing left out (failed {GU.FAILED or 'none'}, left out {GU.WARN or 'nothing'})")
if callable(fn):
    ps = list(inspect.signature(fn).parameters.values())
    got = [(p.name, p.default) for p in ps[3:]]
    ok([p.name for p in ps[:3]] == ["ctx", "t0", "dur"] and got == SPEC + [("pos", "left"), ("hold", "auto"), ("bg", None)],
       f"  its params = the spec ({', '.join(n for n, _ in got)}) - all optional (a missing handle / text draws nothing)")
ok(K.takes_hold(fn) and getattr(fn, "hold_max", None) == R.MAX_HOLD == 8.0,
   f"  drawn for a Hold (gtakit.takes_hold): \"auto\" by default, at most {R.MAX_HOLD:g} s on screen (fn.hold_max)")
dv = R.short_reply
ok(getattr(fn, "hand_only", False) is True and getattr(dv, "hand_only", False) is True,
   "HAND PLANS ONLY: gta_ui_reply.hand_only and short_reply.hand_only (a real comment the member gives, never a planner's words)")
from studio import styles as S, plan_gemini as PG                        # noqa: E402
notes = []
r_auto = PG.check_template({"type": "gta_ui_reply", "handle": "@a", "text": "is it real?"}, S.get("gta_guide"), 3.0,
                           lambda k, m: notes.append(m))
ok(r_auto == (None, None) and any("hand-plan template" in m for m in notes),
   "  plan_gemini drops it from an automatic plan, and says so (a hand-plan template - never in an automatic plan)")
ps = list(inspect.signature(dv).parameters.values())
ok([p.name for p in ps[:2]] == ["D", "t"] and ps[2].name == "dur" and ps[2].default is None
   and [(p.name, p.default) for p in ps[3:-2]] == SPEC and (ps[-2].name, ps[-2].default) == ("accent", None)
   and ps[-1].kind == ps[-1].VAR_KEYWORD,
   "the Shorts device short_reply(D, t, dur, <the template's keys>, accent, **_) - a shorts.json key it does not know is ignored")
ok(R.SHORTS == {"reply": R.short_reply}, "  SHORTS = {\"reply\": short_reply} (its studio.shortstyles.DEVICES entry)")
ok(U.ported(R) == SRC == R.SOURCES and U.ported(fn) == SRC and U.ported(dv) == SRC,
   f"the header line first in the module's, the template's and the device's docstring ({U.ported(fn)})")
ok(R.THEME is GU.THEME and GU.THEME["css"].count(".gtu-reply-bub{") == 1 and "__A__" in R.CSS
   and all(c.startswith(".gtu-reply") for c in re.findall(r"(?:^|\})\s*([^{}@]+?)\s*\{", R.CSS)),
   "its CSS joins the shared sheet once, every rule on gtu-reply classes, the accent as __A__ (no look of its own)")
src = open(R.__file__, encoding="utf-8").read()
top = [ln for ln in src.splitlines() if re.match(r"(import|from) ", ln)]
ok(top == ["import math, os, re, shutil, unicodedata", "from studio import gtaui as U"],
   "  its top stays light (the standard library + the kit): gtakit / shortdevices only inside its functions")
mine = [R.__file__, os.path.abspath(__file__)]
ok(not any(blob(open(p, "rb").read()) in THEIRS for p in mine) and "data:" not in src and "base64" not in src
   and not any(os.path.exists(os.path.join(ROOT, "studio", "gtaui", f)) for f in ("index.html", "DECISIONS.md", "meta.json")),
   "nothing of their folder copied (none of its blobs; it has no media/) and nothing embedded (no data: URI, no base64)")
if getattr(R, "PLANNER", None):                                          # (the integrator adds the planner line - then it is checked)
    for sid in GU.BORROW_FOR.get("gta_ui_reply", S.GTA_STYLES):
        st = S.get(sid)
        pl = (st or {}).get("planner") or ""
        try:
            fine = PG._braces(pl).format().count('{"type":"gta_ui_reply"') == 1
        except (KeyError, IndexError, ValueError):
            fine = False
        ok(st is not None and pl.count('"type":"gta_ui_reply"') == 1 and fine and PG._style_tpl(st, "gta_ui_reply"),
           f"  {sid}: its planner offers the line once and the text survives str.format()")
else:
    print("  (no PLANNER line in the module: a hand-plan device - the integrator decides on one; the planner checks run then)")
T_ = open(os.path.join(ROOT, "THIRD_PARTY_NOTICES.md"), encoding="utf-8").read() if os.path.isfile(os.path.join(ROOT, "THIRD_PARTY_NOTICES.md")) else ""
row = re.search(r"^  - `?gta_ui_reply`? *<-(.*)$", T_, re.M)
if row:
    ok(SRC.split("/index.html")[0] in row.group(1), f"THIRD_PARTY_NOTICES.md names it and its source ({row.group(1).strip()[:80]})")
else:
    print("  (THIRD_PARTY_NOTICES.md has no row for it yet: the integrator adds it)")

# ====================================================================================== 2. bad / missing values never crash
print("2. bad / missing values never crash:")
TMP = tempfile.mkdtemp(prefix="gtrp_selftest_")
BG = clip(os.path.join(TMP, "bg.mp4"), 1.0)
CALLS = [
    ("all defaults", {}),
    ("no handle", {"text": "is the water real?"}),
    ("no text", {"handle": "@keysfan"}),
    ("no footage under it", {"handle": "@keysfan", "text": "is the water real?", "bg": None}),
    ("a footage file that is not there", {"handle": "@keysfan", "text": "is the water real?", "bg": os.path.join(TMP, "gone.mp4")}),
    ("a sticker", {"handle": "keysfan", "text": "is the water real?"}),
    ("a card", {"handle": "@keysfan", "text": "is the water real?", "kind": "card"}),
    ("junk everywhere", {"handle": 42, "text": 7.5, "kind": "weird", "label": {"a": 1}, "reply": ["x"], "answered": None, "answer": 3,
                         "pos": "middle-ish", "hold": "zzz"}),
    ("a display name", {"handle": "Old Channel Name", "text": "first comment"}),
    ("a long comment", {"handle": "@talker", "text": " ".join(["this comment just keeps going and going"] * 14)}),
    ("Arabic", {"handle": "@ali", "text": "هل الماء حقيقي في اللعبة؟", "label": "رد على"}),
    ("accented", {"handle": "@josé", "text": "¿El agua es real? Está increíble", "label": "Respuesta a", "kind": "card",
                  "reply": "Responder", "answered": "Respuesta en video"}),
    ("CJK", {"handle": "@ゆき", "text": "この水は本物ですか？とても綺麗です。毎日見ています。本当にすごい。"}),
    ("emoji", {"handle": "@fan", "text": "is the water real?? 😱🔥🔥"}),
    ("a card with no pill", {"handle": "@fan", "text": "no pill here", "kind": "card", "reply": "", "answered": ""}),
    ("a short shot", {"handle": "@fan", "text": "too short to dock", "_dur": 1.3}),
    ("docked right", {"handle": "@fan", "text": "docked top right", "pos": "right"}),
    ("docked centre", {"handle": "@fan", "text": "docked top centre", "pos": "center", "kind": "card"}),
    ("markup in it", {"handle": "@a<b>", "text": "<script>x</script> & \"quoted\""}),
]
ctx = M.Ctx(os.path.join(TMP, "hf"), theme="gta_guide")
t = 0.0
crashed, outs = [], {}
for what, kw in CALLS:
    kw = dict(kw)
    d = kw.pop("_dur", 4.05)
    kw.setdefault("bg", BG)
    n_el, n_js = len(ctx.els), len(ctx.js)
    ctx._gtu_reply = None
    out = io.StringIO()
    try:
        with contextlib.redirect_stdout(out):
            M.gta_ui_reply(ctx, t, d, **kw)
    except Exception as e:                                               # noqa: BLE001
        crashed.append(f"{what}: {type(e).__name__}: {e}")
    outs[what] = (out.getvalue(), "".join(ctx.els[n_el:]), "".join(ctx.js[n_js:]), dict(getattr(ctx, "_gtu_reply", None) or {}), t)
    t += 4.5
ok(not crashed, f"{len(CALLS)} calls with good, odd and junk values: none raised" + (f" ({crashed[:3]})" if crashed else ""))
log = lambda w: outs[w][0]                                                # noqa: E731
el = lambda w: outs[w][1]                                                 # noqa: E731
js_of = lambda w: outs[w][2]                                              # noqa: E731
st_of = lambda w: outs[w][3]                                              # noqa: E731
empty = {"all defaults": "no handle and no text", "no handle": "no handle", "no text": "no text", "no footage under it": "no footage",
         "a footage file that is not there": "no footage"}
drawn = [w for w in outs if outs[w][1]]
ok(sorted(set(outs) - set(drawn)) == sorted(empty) and all(m in log(w) and "nothing drawn" in log(w) for w, m in empty.items()),
   f"  a missing handle / text, or no footage under it: nothing drawn, and it says why ({', '.join(sorted(set(outs) - set(drawn)))})")
ok("never invented" in log("no handle") and "REAL comment" in log("no handle"), "  ... and that it takes only the real comment the member gives")
ok(">@keysfan</bdi>" in el("a sticker") and 'gtu-reply-av a"' in el("a sticker") and ">K</div>" in el("a sticker")
   and ">Reply to <b><bdi>" in el("a sticker") and 'class="gtu-reply-tail"' in el("a sticker"),
   "a sticker: \"keysfan\" gets its @, the avatar is its first letter, \"Reply to @handle\", the bubble's tail")
ok('class="gtu-reply-card"' in el("a card") and 'class="gtu-reply-cw"' in el("a card") and ">Reply</span>" in el("a card")
   and ">Video reply</span>" in el("a card") and "gtu-reply-av a" not in el("a card"),
   "a card: the dark card, the Reply pill with its \"Video reply\" label, a muted avatar (the accent is the pill's)")
j = log("junk everywhere")
ok(all(x in j for x in ("kind 'weird' unknown", "pos 'middle-ish' unknown")) and ">@42</bdi>" in el("junk everywhere")
   and ">7.5</span>" in el("junk everywhere") and "Reply to" not in el("junk everywhere"),
   "  junk: the kind and pos fall back and say so; numbers are its text; a label that is no text = no lead-in")
ok(">Old Channel Name</bdi>" in el("a display name"), "  an older comment's channel name with spaces stays as written (no @)")
LONG = "a long comment"
ok("cut" in log(LONG) and "the part the video answers" in log(LONG) and "…</span>" in el(LONG)
   and el(LONG).count('class="gtu-reply-ln ') == R.GEO["h"]["s_lines"],
   f"  a comment too long for {R.GEO['h']['s_lines']} lines: cut (an ellipsis), and it says give the part the video answers")
ea = el("Arabic")
ok('class="gtu-reply-txt" dir="rtl"' in ea and 'class="gtu-reply-lab" dir="rtl"' in ea and "transform:scaleX(-1)" in ea
   and "rotation:1.5," in js_of("Arabic"), "  Arabic: right to left (its text and label dir=rtl), the tail and the tilt mirrored")
ok("Está increíble" in el("accented") and ">Responder</span>" in el("accented") and ">Respuesta en video</span>" in el("accented"),
   "  accented: the comment as written, the pill's words in the video's language")
for w in ("CJK", "emoji"):
    lay = st_of(w).get("layout") or {}
    ok(lay and all(R._w(x, lay["px"], 800, -0.035) <= R.GEO["h"]["s_maxw"] + 1 for x in lay["lines"]) and not lay["cut"],
       f"  {w}: wide letters counted wide - every line fits its box ({len(lay.get('lines', []))} line(s) at {lay.get('px')} px)")
ok("gtu-reply-pill" not in el("a card with no pill") and "gtu-reply-fill" not in js_of("a card with no pill")
   and st_of("a card with no pill").get("dock") is not None, "  a card with no pill words: no pill, no tap - it still docks")
ok("too short for the dock" in log("a short shot") and st_of("a short shot").get("dock") is None
   and "gtu-reply-stk\",{x:0" not in js_of("a short shot"), "  a 1.3 s shot: too short for the dock - it stays big over its shot (said)")
bxr, bxc, bxl = (st_of("docked right").get("docked") or (0,) * 4), (st_of("docked centre").get("docked") or (0,) * 4), \
    (st_of("a sticker").get("docked") or (0,) * 4)
ok(abs(bxl[0] - 96) < 0.2 and abs(bxl[1] - 64) < 0.2 and abs(bxr[2] - 1824) < 0.2 and abs(bxr[1] - 64) < 0.2
   and abs((bxc[0] + bxc[2]) / 2 - 960) < 0.2 and abs(bxc[1] - 64) < 0.2,
   f"  docked top-left (from x 96, y 64), top-right (to x 1824) or top-centre (pos), its tilt inside the box ({bxl}, {bxr}, {bxc})")
ok("&lt;script&gt;" in el("markup in it") and "<script>" not in el("markup in it") and "@a&lt;b&gt;" in el("markup in it"),
   "  markup in the handle / text is shown as text, never run")
ok(HON not in "".join(ctx.els), "no RECREATION chip: a comment is not game UI (the chyron's rule)")
alljs = "\n".join(ctx.js)
ok(not re.search(r"[:,(]\s*-?(nan|inf)\b|NaN|Infinity|undefined", alljs, re.I), "no NaN / Infinity / undefined in any timeline value")
r = js_ok(alljs)
ok(r is not False, "the timeline of every call parses as JavaScript" + (" (node not found: skipped)" if r is None else ""))
lit, read, timed, rt, bad = tl_report(alljs)
ok(lit == read and timed and lit > 60, f"studio.fastx._tl_calls finds every tween with its time ({read} of {lit} literal tl calls)")
ok(not rt and not bad, f"  none made at runtime (no {', '.join(RUNTIME[:5])} ...), every ease a named one"
                       + (f" - found {rt} / {bad[:3]}" if rt or bad else ""))
emitted = "\n".join(e for w, (_l, e, _j, _s, _t) in outs.items() if w not in ("markup in it",)) + alljs + R.CSS
found = [b for b in BANNED if b in emitted]
ok(not found, f"nothing emitted holds {', '.join(BANNED)}" + (f" - found {found}" if found else ""))

print("  the Shorts device:")


class _D:                                                                 # a bare Shorts builder (studio.shorts.Builder's attributes)
    def __init__(self, hf, words=(), cfg=None, shots=(), total=30.0):
        self.hf, self.words, self.cfg, self.shots, self.total = hf, list(words), cfg or {}, list(shots), total
        self.els, self.js, self.n, self.box, self.caps_off = [], [], 0, None, []

    def uid(self, p="d"):
        self.n += 1
        return f"{p}{self.n}"

    def hide_caps(self, a, b):
        self.caps_off.append((a, b))


D0 = _D(os.path.join(TMP, "hf_short"))
SCALLS = [("defaults", {}), ("sticker", {"handle": "@fan", "text": "is the water real?"}),
          ("junk", {"handle": "@fan", "text": "go", "kind": 5, "accent": "notacolor", "dur": "x"}), ("bad t", {"t": "x", "handle": "@a", "text": "b"}),
          ("card", {"kind": "card", "handle": "@fan", "text": "is the ocean real?", "accent": "#00C2FF", "dur": 4})]
s_out, s_crash = {}, []
for what, kw in SCALLS:
    kw = dict(kw)
    tt = kw.pop("t", 1.0)
    n_el, n_js = len(D0.els), len(D0.js)
    out = io.StringIO()
    try:
        with contextlib.redirect_stdout(out):
            R.short_reply(D0, tt, **kw)
    except Exception as e:                                               # noqa: BLE001
        s_crash.append(f"{what}: {type(e).__name__}: {e}")
    s_out[what] = (out.getvalue(), "".join(D0.els[n_el:]), "".join(D0.js[n_js:]))
ok(not s_crash, f"  {len(SCALLS)} device calls with good, odd and junk values: none raised" + (f" ({s_crash})" if s_crash else ""))
ok(not s_out["defaults"][1] and "nothing drawn" in s_out["defaults"][0] and not s_out["bad t"][1] and "no time" in s_out["bad t"][0],
   "  no handle / text, no time: nothing drawn, said why")
ok("accent 'notacolor' is not a colour" in s_out["junk"][0] and "kind '5' unknown" in s_out["junk"][0] and s_out["junk"][1]
   and ".gtu-reply-av.a{background:#FF2E93" in s_out["sticker"][1],
   "  a bad accent / kind: the fallback, said (the page's sheet: shorts.json's accent, else ACCENT)")
sj = "\n".join(D0.js)
lit, read, timed, rt, bad = tl_report(sj)
r = js_ok(sj)
ok(r is not False and lit == read and timed and not rt and not bad and not re.search(r"NaN|Infinity|undefined", sj),
   f"  its timeline parses, every tween read with its time ({read} of {lit}), named eases, none made at runtime")
ok(not [b for b in BANNED if b in "\n".join(D0.els) + sj], f"  nothing it emits holds {', '.join(BANNED)}")
ok("\n".join(D0.els).count("<style>") == 1 and f'data-duration="{R.SHORT_DUR:.3f}"' in s_out["sticker"][1]
   and 'data-duration="4.000"' in s_out["card"][1], f"  its sheet once a page; no dur / until = {R.SHORT_DUR:g} s, a dur its own")
ok(D0.caps_off and all(a < b for a, b in D0.caps_off), f"  the captions hidden while the comment is big ({D0.caps_off[:3]})")
D1 = _D(os.path.join(TMP, "hf_short1"), cfg={"devices": [{"type": "reply", "t": 1.0, "until": "neverword", "handle": "@a", "text": "b"}]})
out = io.StringIO()
try:
    with contextlib.redirect_stdout(out):
        R.short_reply(D1, 1.0, dur=1.5, handle="@a", text="b")
    fine = f'data-duration="{R.SHORT_DUR:.3f}"' in "".join(D1.els) and "could not be read" in out.getvalue()
except BaseException as e:                                                # noqa: BLE001 - (a SystemExit here is the bug)
    fine = False
    print("     ", type(e).__name__, e)
ok(fine, "  an \"until\" word never said (studio.shorts.when stops with SystemExit): never a stopped build - its own length, said")
from studio import shorts as SHO                                          # noqa: E402
inside = []
for lay in ("window", "bars"):
    Db = _D(os.path.join(TMP, "hf_" + lay))
    Db.box = dict(SHO.LAYOUT_BOX[lay])
    with contextlib.redirect_stdout(io.StringIO()):
        R.short_reply(Db, 0.5, dur=5.0, handle="@fan", text="is the water in this game real or is it fake?")
    sb, bx = getattr(Db, "_gtu_reply", None) or {}, Db.box
    inside.append(bool(sb.get("docked")) and all(bx["x"] <= q[0] and q[2] <= bx["x"] + bx["w"] and bx["y"] <= q[1]
                                                 and q[3] <= bx["y"] + bx["h"] for q in (sb["big"], sb["docked"]))
                  and f'left:{bx["x"]}px;top:{bx["y"]}px;width:{bx["w"]}px;height:{bx["h"]}px' in "".join(Db.els))
ok(all(inside), "  a smaller picture (the window / bars layouts): the comment at its scale, big and docked inside the picture, the "
                "dimmed hold on the picture only")
shutil.rmtree(TMP, ignore_errors=True)

# ====================================================================================== 3. a real page in 16:9 (hf_build)
print("3. a real page in 16:9 (hf_build):")
from studio import hf_build                                               # noqa: E402
SLUG = "_gta_ui_reply_test"
hd = os.path.join(ROOT, "projects", SLUG)


def tags(pg):
    return [(round(float(a), 2), float(d), "left:" in sty) for a, d, sty in
            re.findall(r'data-start="([\d.]+)" data-duration="([\d.]+)"[^>]*><div class="rcp-gt[^"]*" style="([^"]*)"', pg)]


try:
    shutil.rmtree(hd, ignore_errors=True)
    os.makedirs(os.path.join(hd, "media"))
    ff("-f", "lavfi", "-t", "26", "-i", "anullsrc=r=48000:cl=mono", os.path.join(hd, "voice.wav"))
    STARTS = [0.0, 3.0, 5.0, 7.0, 9.0, 12.0, 13.0, 14.5, 17.5, 21.5, 23.5]
    for i in range(1, len(STARTS) + 1):
        clip(os.path.join(hd, "media", f"shot_{i}.mp4"), 4.2, hue=i * 29)
    W = [("A", 0.25), ("viewer", 0.45), ("asked:", 0.75), ("is", 1.0), ("the", 1.15), ("water", 1.3), ("real?", 1.6), ("Let's", 2.0),
         ("find", 2.2), ("out.", 2.4), ("the", 3.4), ("bay", 3.6), ("looks", 4.0), ("clear", 4.3), ("from", 5.4), ("above", 5.8),
         ("card", 7.5),
         ("Another", 9.3), ("one:", 9.55), ("is", 9.8), ("the", 9.95), ("ocean", 10.1), ("in", 10.4), ("the", 10.5), ("game", 10.6),
         ("real?", 10.85), ("Here's", 11.3), ("my", 11.5), ("answer.", 11.7), ("Watch", 12.4), ("this", 13.3), ("wave.", 13.6),
         ("سأل", 14.8), ("متابع:", 15.0), ("هل", 15.3), ("الماء", 15.5), ("حقيقي؟", 15.8), ("لنرى", 16.3), ("معا", 16.6),
         ("Me", 17.7), ("preguntaron:", 17.9), ("¿el", 18.2), ("agua", 18.35), ("del", 18.55), ("juego", 18.7), ("es", 18.9),
         ("real?", 19.05), ("Esta", 19.4), ("es", 19.55), ("mi", 19.7), ("respuesta.", 19.85), ("mira", 20.6),
         ("nothing", 22.0), ("done", 24.0)]
    json.dump({"duration": 25.4, "audio": os.path.join(hd, "voice.wav"), "words": [{"w": w, "s": s, "e": s + 0.22} for w, s in W]},
              open(os.path.join(hd, "words.json"), "w", encoding="utf-8"))
    RP = "gta_ui_reply"
    SH = [{"id": 1, "template": {"type": RP, "handle": "@keysfan", "text": "is the water real?", "on_cut": True}},
          {"id": 2}, {"id": 3},
          {"id": 4, "kind": "card", "template": {"type": RP, "handle": "@keysfan", "text": "is the water real?"}},
          {"id": 5, "template": {"type": RP, "kind": "card", "handle": "@oceanfan", "text": "Is the ocean in the game real?",
                                 "answer": "answer", "pos": "right", "on_cut": True}},
          {"id": 6}, {"id": 7},
          {"id": 8, "template": {"type": RP, "handle": "@ali", "text": "هل الماء حقيقي؟", "label": "رد على", "on_cut": True}},
          {"id": 9, "template": {"type": RP, "kind": "card", "handle": "@josé", "text": "¿El agua del juego es real?",
                                 "reply": "Responder", "answered": "Respuesta en video", "answer": "respuesta", "on_cut": True}},
          {"id": 10, "template": {"type": RP, "text": "a comment with no handle", "on_cut": True}},
          {"id": 11}]
    for s_, a_ in zip(SH, STARTS):
        s_["start"] = a_
        s_.setdefault("kind", "video")
        s_.update(queries=["x"], must_show="x", overlays=[])
    json.dump({"subject": "GTA 6 reply", "motion": True, "theme": "gta_guide", "style": "gta_guide", "cuts_only": True, "burns": 0,
               "wipes": 0, "glitch": False, "icons": False, "money_rain": False, "captions": False, "game_tags": {"corner": "tl"}, "shots": SH},
              open(os.path.join(hd, "plan.json"), "w", encoding="utf-8"))
    ROCK = {"platform": "youtube", "kind": "video", "from": 0, "to": 3, "channel": "Rockstar Games",
            "title": "Grand Theft Auto V: The Official Trailer", "query": "Grand Theft Auto V official trailer"}
    reg = {str(i): dict(ROCK, file=f"media/shot_{i}.mp4") for i in range(1, len(STARTS) + 1) if i != 4}
    reg["4"] = {"platform": "none", "file": None, "kind": "card"}
    json.dump(reg, open(os.path.join(hd, "sources.json"), "w", encoding="utf-8"))
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        hf_build.build(SLUG)
    lg = out.getvalue()
    pg = open(os.path.join(hd, "hf", "index.html"), encoding="utf-8").read()
    els = re.findall(r'<div id="(gtrp\d+)" class="clip tpl gtu-reply gtu-reply-h" data-start="([\d.]+)" data-duration="([\d.]+)"', pg)
    starts = {round(float(a), 2): (eid, float(d)) for eid, a, d in els}
    ok(sorted(starts) == [0.0, 9.0, 14.5, 17.5], f"drawn on the 4 shots that give it a handle, a text and footage ({sorted(starts)})")
    ok("shot 1: gta_ui_reply stays on through 2 cuts (over shots 2, 3)" in lg and starts.get(0.0, ("", 0))[1] == 5.55,
       "the docked sticker stays on through the next 2 plain shots, stopped by the card (0 -> 5.55 s: 0.4 s after the last cut + its fade)")
    ok("shot 5: gta_ui_reply stays on through 2 cuts (over shots 6, 7)" in lg and starts.get(9.0, ("", 0))[1] == 4.55,
       "  the docked card over the next 2 plain shots too (9.0 -> 13.55 s)")
    ok("no footage under it" in lg and "no handle" in lg and "nothing drawn" in lg,
       "  nothing on the card shot (no footage under it) nor where the plan gives no handle - the build log says why")
    ok("WARNING" not in lg, "  it never keeps a copy of its shot's footage past the cut (no WARNING)")
    sc = lambda e: f"#{e} .gtu-reply-scrim"                                # noqa: E731
    e1 = starts.get(0.0, ("x",))[0]
    ok(at(pg, f"#{e1} .gtu-reply-stk", 1.95), "the sticker docks ON 'Let's' (1.95 s), the first word after the narrator reads it out")
    ok(at(pg, sc(e1), 2.0) and at(pg, sc(e1), 3.0, "set") and at(pg, sc(e1), 0.0),
       "  the dimmed hold eases in on the cut, clears with the dock (2.00 s) and is off by its own cut (3.00 s)")
    ok(re.search(r'tl\.to\("#' + e1 + r' \.gtu-reply-stk",\{y:[-\d.]+,duration:0\.15,ease:"power2\.in"\},5\.400\);', pg) is not None
       and re.search(r'tl\.to\("#' + e1 + r'",\{opacity:0,duration:0\.15,ease:"power1\.in"\},5\.400\);', pg) is not None,
       "  held: it lifts and fades out 0.4 s after the last cut it spans (5.40 s)")
    e5 = starts.get(9.0, ("x",))[0]
    ok(at(pg, f"#{e5} .gtu-reply-fill", 11.65) and at(pg, f"#{e5} .gtu-reply-pill", 11.61) and at(pg, f"#{e5} .gtu-reply-pb", 11.75)
       and at(pg, f"#{e5} .gtu-reply-cw", 12.05),
       "the card: the pill's tap ON 'answer.' (11.65 s: the press 11.61, the new label 11.75), the dock right after it (12.05 s)")
    ok(at(pg, sc(e5), 11.28) and at(pg, sc(e5), 12.0, "set"),
       "  its dimmed hold clears before its own cut (11.28 s) - never over the shots it stays on")
    e8 = starts.get(14.5, ("x",))[0]
    ok(at(pg, f"#{e8} .gtu-reply-stk", 16.25) and 'dir="rtl"' in pg and "حقيقي" in pg and "رد على" in pg,
       "an Arabic comment: right to left, docked ON 'لنرى' (16.25 s), the first word after it is read out")
    e9 = starts.get(17.5, ("x",))[0]
    ok(at(pg, f"#{e9} .gtu-reply-fill", 19.8) and at(pg, f"#{e9} .gtu-reply-cw", 20.2) and "¿El agua del juego es real?" in pg
       and ">Respuesta en video</span>" in pg, "an accented card: as written, its tap ON 'respuesta.' (19.80 s), docked at 20.20 s")
    tg = {a: left for a, _d, left in tags(pg)}
    ok(tg.get(0.0) is False and tg.get(3.0) is False and tg.get(5.0) is False,
       f"the game tag goes top-RIGHT on the sticker's shot and the shots it stays over - off the top-left it docks in, against the "
       f"plan's own \"tl\" ({sorted(tg.items())})")
    ok(tg.get(9.0) is True and tg.get(12.0) is True and tg.get(13.0) is True and tg.get(14.5) is False and tg.get(17.5) is False
       and tg.get(21.5) is True and tg.get(23.5) is True and 7.0 not in tg,
       "  top-left under a card docked top-right (and over its held shots); the plan's own corner where nothing is drawn; none on the card")
    ok(HON not in pg, "no RECREATION chip on the page (a comment is not game UI)")
    r = js_ok("\n".join(re.findall(r"<script>([\s\S]*?)</script>", pg)))
    ok(r is not False, "the page's timeline parses as JavaScript" + (" (node not found: skipped)" if r is None else ""))
    css = pg[pg.find("<style>"):pg.find("</style>")]
    acc = M.THEMES["gta_guide"]["accent"]
    ok(css.count(".gtu-reply-bub{") == 1 and f".gtu-reply-av.a{{background:{acc}" in css and f".gtu-reply-fill{{background:{acc}" in css
       and "__A__" not in css and "@font-face{font-family:'GTUB'" in css,
       f"its CSS on the page once, in the host style's accent ({acc}), our fonts declared")
    fr = FX.footage_rules(pg)
    ok("gtu-reply-scrim" in fr["backdrop"] and "gtu-reply-card" not in fr["backdrop"],
       "Fast export bakes the dimmed hold's windows (its backdrop filter over the footage); the nearly solid card is left alone")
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
    fns = dict(SS.DEVICES, **R.SHORTS)                                    # (registered the way the integrator registers it)
    logs = []
    for d0 in devs:
        d = dict(d0)
        d["t"] = SHO.when(d.get("at", d.get("t")), words, 0.0)
        d["dur"] = round(min(float(d.get("dur", 1.5)), total - d["t"]), 3)
        o_ = io.StringIO()
        B._gtu_reply = None
        with contextlib.redirect_stdout(o_):
            fns[d["type"]](B, **{k_: v for k_, v in d.items() if k_ not in ("type", "at", "cross", "until")})
        logs.append((o_.getvalue(), dict(getattr(B, "_gtu_reply", None) or {})))
    short_page(hf, {"faces": list(SS.FACES), "css": ""}, 1080, 1920, total, B.els, B.js)
    return open(os.path.join(hf, "index.html"), encoding="utf-8").read(), B, logs, hf


S1 = "_gta_ui_reply_test_s"
S2 = "_gta_ui_reply_test_s2"
try:
    WS = [{"w": w, "s": s, "e": s + 0.22} for w, s in
          [("A", 0.1), ("viewer", 0.3), ("asked", 0.5), ("is", 0.75), ("the", 0.9), ("water", 1.05), ("real?", 1.3), ("Let's", 1.8),
           ("find", 2.0), ("out", 2.2), ("Another", 5.0), ("one", 5.2), ("is", 5.4), ("the", 5.55), ("ocean", 5.7), ("real?", 6.0),
           ("Here's", 6.5), ("the", 6.7), ("answer", 6.9), ("now", 7.6), ("done", 9.0)]]
    DEVS = [{"type": "reply", "t": 0, "handle": "@keysfan", "text": "is the water real?", "until": "Another"},
            {"type": "reply", "at": "Another", "kind": "card", "handle": "@oceanfan", "text": "is the ocean real?", "answer": "answer"},
            {"type": "reply", "t": 9.5}]
    pg, B, logs, hf = build_short(S1, [2.6, 2.4, 3.0, 3.5], WS, DEVS, {"accent": "#FF6289"})
    (_l1, s1), (_l2, s2), (l3, s3) = logs
    ok(s1.get("dur") == 5.0 and s2.get("dur") == R.SHORT_DUR and re.search(r'class="clip gtu-reply gtu-reply-v" data-start="0\.000" '
                                                                           r'data-duration="5\.000"', pg) is not None,
       f"\"until\": 'Another' ends the first on its word (5.00 s); the second, with neither: {R.SHORT_DUR:g} s (never the build's 1.5 s)")
    ok(not s3 and "nothing drawn" in l3 and pg.count('class="clip gtu-reply ') == 2, "  a device with no handle / text: nothing drawn, said why")
    ok(s1.get("dock") == 1.75 and s1.get("clear") == 1.8 and s2.get("tap") == 6.85 and s2.get("dock") == 7.25,
       f"its steps ON their words: the sticker docks ON 'Let's' (1.75 s); the card's tap ON 'answer' (6.85 s), its dock right after "
       f"(7.25 s) ({s1.get('dock')}, {s2.get('tap')}, {s2.get('dock')})")
    b1, d1, b2, d2 = (s1.get("big") or (0, 0, 9e3, 9e3)), (s1.get("docked") or (0, 0, 9e3, 9e3)), (s2.get("big") or (0, 0, 9e3, 9e3)), \
        (s2.get("docked") or (0, 0, 9e3, 9e3))
    ok(all(72 <= b[0] and b[2] <= 936 and 230 <= b[1] and b[3] <= 1480 for b in (b1, d1, b2, d2)) and abs(d1[1] - 290) < 0.2
       and abs(d2[1] - 290) < 0.2, f"inside the Shorts safe zone x 72-936, y 230-1480, big and docked (in the hook zone, top 290): "
                                   f"{tuple(round(x) for x in b1)} -> {tuple(round(x) for x in d1)}")
    ok((0.0, 2.05) in B.caps_off and (5.0, 7.55) in B.caps_off, f"the captions hidden while the comment is big ({B.caps_off})")
    ok(pg.count("<style>") == 2 and "@font-face{font-family:'GTUB';src:url('fonts/Inter.ttf')" in pg
       and ".gtu-reply-av.a{background:#FF6289" in pg and "__A__" not in pg and os.path.isfile(os.path.join(hf, "fonts", "Inter.ttf")),
       "its sheet once on the Short's page (beside the page's own), in the Short's accent, its font declared and copied next to it")
    ok(HON not in pg and [round(x[1], 2) for x in B.sfx_list] == [0.05, 5.05, 6.85],
       "  no RECREATION chip; a quiet pop on each entrance and a click on the card's tap")
    sj = "\n".join(re.findall(r"<script>([\s\S]*?)</script>", pg))
    r = js_ok(sj)
    lit, read, timed, rt, bad = tl_report("\n".join(B.js))
    ok(r is not False and lit == read and timed and not bad, f"the Short's timeline parses; its tweens read with their times ({read})")
    WA = [{"w": w, "s": s, "e": s + 0.22} for w, s in [("سأل", 0.2), ("متابع", 0.45), ("هل", 0.8), ("الماء", 1.0), ("حقيقي؟", 1.3),
                                                       ("لنرى", 1.9), ("معا", 2.2), ("الآن", 3.5)]]
    pa, BA, la, _hfa = build_short(S2, [4.5], WA, [{"type": "reply", "t": 0.0, "handle": "@ali", "text": "هل الماء حقيقي؟",
                                                    "label": "رد على", "dur": 4.0}])
    sa = la[0][1]
    ba = sa.get("docked") or (0, 0, 9e3, 9e3)
    ok(sa.get("dock") == 1.85 and 'dir="rtl"' in pa and "transform:scaleX(-1)" in pa and 72 <= ba[0] and ba[2] <= 936,
       f"an Arabic Short: right to left (the tail mirrored), docked ON 'لنرى' (1.85 s) inside the safe zone ({sa.get('dock')})")
except Exception as e:                                                   # noqa: BLE001
    import traceback
    traceback.print_exc()
    ok(False, f"the 9:16 page builds: {type(e).__name__}: {e}")
finally:
    shutil.rmtree(os.path.join(ROOT, "projects", S1), ignore_errors=True)
    shutil.rmtree(os.path.join(ROOT, "projects", S2), ignore_errors=True)

# ====================================================================================== 5. its turn in motion_gtaui.demo()
print("5. its turn in motion_gtaui.demo()'s reel:")
TMP5 = tempfile.mkdtemp(prefix="gtrp_demo_")
try:
    class _Reel(GU.Reel):                                                 # test clips stand in for the official pack (not on every PC)
        def clip(self, name, video, at, dur, slow=1.0):
            return clip(os.path.join(self.hf, "src", f"{name}.mp4"), dur + 0.1, hue=int(at * 10) % 360)

    hf5 = os.path.join(TMP5, "demo", "hf")
    os.makedirs(os.path.join(hf5, "src"))
    c5 = M.Ctx(hf5, theme="gta_countdown")
    D5 = _Reel(c5, hf5)
    with contextlib.redirect_stdout(io.StringIO()):
        R.demo(D5)
    from studio import hf_build as HB                                    # (the page the way motion_gtaui.demo writes it)
    HB.borrow_theme(c5, M.gta_ui_reply)
    css5 = HB._motion_css(c5)
    pg5 = re.sub(r"<style>.*?</style>", lambda _m: "<style>" + css5 + "</style>", M.page(c5, D5.t), count=1, flags=re.S)
    wd = json.load(open(os.path.join(TMP5, "demo", "words.json"), encoding="utf-8"))
    said = {w["w"]: w["s"] for w in wd["words"]}
    ok([n for n, _t in D5.shown] == ["gta_ui_reply", "gta_ui_reply"] and all(x in said for x in ("Here", "answer.")),
       f"its turn draws both kinds, with the narrator's words in the reel's words.json ({len(wd['words'])} words, {D5.t:.1f} s)")
    shown = " ".join(re.findall(r'class="gtu-reply-ln l\d+">([^<]*)<', pg5))     # (its lines, joined back)
    ok(pg5.count(">@handle</bdi>") == 2 and "A real comment from your channel, word for word" in shown
       and "Your viewer&#x27;s comment, as written" in shown,
       "  never an invented comment: the handle and the comment say what goes there")
    m = re.search(r'tl\.fromTo\("#(gtrp\d+) \.gtu-reply-stk",\{x:0,y:0,scale:1,rotation:0\},[^;]*?,(\d+\.\d+)\);', pg5)
    m2 = re.search(r'tl\.fromTo\("#(gtrp\d+) \.gtu-reply-fill",[^;]*?,(\d+\.\d+)\);', pg5)
    ok(m is not None and abs(float(m.group(2)) - (said["Here"] - R.LEAD)) < 0.002 and m2 is not None
       and abs(float(m2.group(2)) - (said["answer."] - R.LEAD)) < 0.002,
       "  the sticker docks ON 'Here', the card's tap lands ON 'answer.' in the reel too")
    ok(css5.count(".gtu-reply-bub{") == 1, "  the shared sheet once")
    r = js_ok("\n".join(re.findall(r"<script>([\s\S]*?)</script>", pg5)))
    ok(r is not False, "  the reel's timeline parses" + (" (node not found: skipped)" if r is None else ""))
except Exception as e:                                                   # noqa: BLE001
    import traceback
    traceback.print_exc()
    ok(False, f"its demo turn: {type(e).__name__}: {e}")
finally:
    shutil.rmtree(TMP5, ignore_errors=True)

# ====================================================================================== 6. the 2026-11-23 review's lows
print("6. the 2026-11-23 review (French punctuation, captions under the big comment):")
FR = "Ça marche vraiment ? J'ai essayé deux fois à la marina et rien ne s'est passé… « Vraiment » !"
tk = R._tokens(FR, 40, 2000, 800, 0.0)
ok("vraiment\u00a0?" in tk and "«\u00a0Vraiment\u00a0»\u00a0!" in tk and not any(re.match(r"[?!:;»%]", x) for x in tk),
   "the comment's words: a French mark that stands alone ('vraiment ?', '« Vraiment » !') is glued to its word with a no-break "
   "space - never a word of its own")
spv = R._spec("reply", "@fan", FR.split(" «")[0])
gv = R.GEO["v"]
Lv = R._layout(spv, gv, (72 + 936) / 2, gv["s_cy"], 936 - 72 - 4)
ok(Lv["lines"] and not any(re.match(r"[?!:;»]", ln) for ln in Lv["lines"]) and "vraiment\u00a0?" in " ".join(Lv["lines"]),
   f"  the 9:16 sticker the review saw ('Ça marche vraiment / ? J'ai essayé'): no line starts with its mark ({Lv['lines']})")
SL6 = "_gta_ui_reply_test_caps"
hd6 = os.path.join(ROOT, "projects", SL6)
W6 = [("A", 0.25), ("viewer", 0.45), ("asked:", 0.75), ("is", 1.0), ("the", 1.15), ("water", 1.3), ("real?", 1.6), ("Let's", 2.0),
      ("find", 2.2), ("out.", 2.4), ("the", 3.4), ("bay", 3.6), ("looks", 4.0), ("clear", 4.3), ("from", 5.4), ("above", 5.8)]
try:
    res6 = {}
    for style, wcap in (("gta_guide", False), ("gamehype", True)):
        shutil.rmtree(hd6, ignore_errors=True)
        os.makedirs(os.path.join(hd6, "media"))
        ff("-f", "lavfi", "-t", "8", "-i", "anullsrc=r=48000:cl=mono", os.path.join(hd6, "voice.wav"))
        for i in (1, 2):
            clip(os.path.join(hd6, "media", f"shot_{i}.mp4"), 4.4, hue=i * 60)
        json.dump({"duration": 7.6, "audio": os.path.join(hd6, "voice.wav"), "words": [{"w": w, "s": s, "e": s + 0.22} for w, s in W6]},
                  open(os.path.join(hd6, "words.json"), "w", encoding="utf-8"))
        SH6 = [{"id": 1, "start": 0.0, "template": {"type": "gta_ui_reply", "handle": "@keysfan", "text": "is the water real?", "on_cut": True,
                                                    "hold": 0}},
               {"id": 2, "start": 4.0}]
        for s_ in SH6:
            s_.update(kind="video", queries=["x"], must_show="x", overlays=[])
        json.dump({"subject": "GTA 6 reply", "motion": True, "theme": style, "style": style, "cuts_only": True, "burns": 0, "wipes": 0,
                   "glitch": False, "icons": False, "money_rain": False, "captions": True, "word_captions": wcap, "shots": SH6},
                  open(os.path.join(hd6, "plan.json"), "w", encoding="utf-8"))
        ROCK6 = {"platform": "youtube", "kind": "video", "from": 0, "to": 3, "channel": "Rockstar Games",
                 "title": "Grand Theft Auto V: The Official Trailer", "query": "Grand Theft Auto V official trailer"}
        json.dump({str(i): dict(ROCK6, file=f"media/shot_{i}.mp4") for i in (1, 2)}, open(os.path.join(hd6, "sources.json"), "w",
                                                                                            encoding="utf-8"))
        with contextlib.redirect_stdout(io.StringIO()):
            hf_build.build(SL6)
        pg6 = open(os.path.join(hd6, "hf", "index.html"), encoding="utf-8").read()
        dk = re.search(r'tl\.fromTo\("#gtrp\d+ \.gtu-reply-stk",\{x:0,y:0,scale:1,rotation:0\},[^;]*?,(\d+\.\d+)\);', pg6)
        big = float(dk.group(1)) + 0.3 if dk else None
        caps = [float(a) for a in re.findall(r'class="clip cap" data-start="([\d.]+)"', pg6)]
        words_ = [float(a) for a in re.findall(r'data-start="([\d.]+)"[^>]*><div class="ghword"', pg6)]
        res6[style] = (big, caps, words_, js_ok("\n".join(re.findall(r"<script>([\s\S]*?)</script>", pg6))))
    big, caps, _w, r1 = res6["gta_guide"]
    ok(big is not None and caps and not [a for a in caps if a < big] and all(a >= big for a in caps) and r1 is not False,
       f"16:9 with captions on (a hand plan): no caption group while the comment is big (to its dock + 0.3 s, {big} s) - hidden, never "
       f"blurred under the scrim (hf_build reads the template's ctx.caps_off, as a Short's hide_caps); the captions after it stay "
       f"({caps})")
    big, caps, wds, r2 = res6["gamehype"]
    ok(big is not None and wds and not [a for a in wds if a < big] and not [a for a in caps if a < big] and r2 is not False,
       f"  Game Hype's one-word captions too: none while it is big ({big} s), the next ones after it ({wds})")
except Exception as e:                                                   # noqa: BLE001
    import traceback
    traceback.print_exc()
    ok(False, f"the captions pages: {type(e).__name__}: {e}")
finally:
    shutil.rmtree(hd6, ignore_errors=True)
with contextlib.redirect_stdout(io.StringIO()):                          # (a builder with no page folder: no font copied, said)
    css_s = R._short_css(type("D", (), {"hf": None})(), "#FF2E93")
ok("CSS adapted from gta-components' CSS" in css_s and "our own CSS" not in css_s,
   "the Short's CSS comment says it is adapted from gta-components' CSS (never 'our own CSS')")

print(f"\n{N['ok']} ok, {N['bad']} failed")
sys.exit(1 if N["bad"] else 0)
