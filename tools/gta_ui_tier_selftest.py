"""GTA UI device, item 4 of handoffs/2026-11-22-gta-components.md (on the owner's PC): gta_ui_tier - a tier list board
(studio/gtaui/tier.py): the 16:9 template and the Shorts device `tier` -
  1. registered: the template on studio.motion with the spec's params (all optional: no items draws nothing), held ("auto", at most
     MAX_HOLD s), hf_build fills its `times` (studio/tplsync.py: a shipped list template), the Shorts device with the same keys (+ cta,
     accent) and SHORTS naming it; the header line first in the module's, the template's and the device's docstring, naming its source
     path; its CSS once in the shared sheet, every class its own; its top light; nothing of theirs in it; the proposed planner line
     surviving str.format() with keys the template takes;
  2. bad / missing values never crash: a bad optional value falls back and says so, a missing required one (fewer than 2 items with a
     tier, no footage under it) draws nothing and says why, an item with no tier or a tier the board does not have is left out and
     said; every item form (rows, dicts, "S: Vice City" ...), the tiers from the items, long names, Arabic and accented boards; every
     call's timeline parses (node) with no NaN, studio.fastx._tl_calls finds every tween (none made at runtime) with named eases only;
     nothing emitted holds http, three, Math.random, Date, document.fonts or getBoundingClientRect;
  3. its words: the matcher (numbers either way, Roman numerals, an item's own words - GTA III vs GTA IV -, back to its name's start,
     Arabic, accents, its own "at" word) and the beats (LAND before the word, on a frame, the gap, an unsaid item spread);
  4. a real small page in 16:9 (hf_build, ffmpeg test clips, a words.json): every item ON its word (hf_build's `times`, and its own
     matcher where tplsync finds no word: Arabic), held through the next plain shots and stopped by a card, out on the first cut
     that leaves the full board on screen, items left out told to the build log, nothing on a shot with no footage, the honesty chip
     on, the game tag moved off the corner the board uses, an accented and an Arabic board drawn, the page's timeline parsing;
  5. a real small page in 9:16 (the Shorts engine's Builder, the build's own device loop, its page writer): items on their words, the
     footer row as the Short's CTA (on its own words), to the end of the Short by default, an "until" word never said, inside the
     Shorts safe zone, captions hidden while it shows, its sheet + fonts on the page once, an Arabic Short;
  6. its turn in motion_gtaui.demo()'s reel (test clips standing in for the official pack): its words, the board, the timeline;
  7. items said late (2026-11-23 review): _in_time leaves out a tile that would land later than SEEN s before the board starts to
     leave (said; fewer than 2 left = nothing drawn), gtakit Hold.room; a real page - a ranking still said when its hold ends keeps
     the board on HERO s after its last tile, inside the last shot it spans (said), every tile landing while it is on; a board with
     a card next leaves out the item said as it goes (said).
The scratch projects projects/_gta_ui_tier_test* are removed at the end. No network, no render.
   python tools/gta_ui_tier_selftest.py"""
import contextlib, hashlib, inspect, io, json, math, os, re, shutil, subprocess, sys, tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
os.chdir(ROOT)
N = {"ok": 0, "bad": 0}


def ok(cond, what):
    N["ok" if cond else "bad"] += 1
    print(("  ok   " if cond else "  FAIL ") + what)


from studio import motion as M, motion_gtaui as GU, gtaui as U, gtakit as K, fastx as FX, tplsync as TS     # noqa: E402
from studio.gtaui import tier as T                                                                       # noqa: E402

HON = U.HONEST
SRC = "shorts/23-tier-list/index.html"
SPEC = [("items", None), ("tiers", None), ("title", ""), ("label", ""), ("chip", ""), ("pos", "left"), ("times", None),
        ("hold", "auto"), ("bg", None)]
BANNED = ("http", "three", "Math.random", "Date", "document.fonts", "getBoundingClientRect")
RUNTIME = ("gsap.to(", "gsap.from", "gsap.timeline(", "gsap.set(", "tl.add(", "tl.call(", "setTimeout", "setInterval", "requestAnimationFrame",
           "KitMotion", "Look.", "new Function", "eval(", "getComputedStyle", "scrollWidth", "__hyperframes", "CONFIG")
EASE = re.compile(r"none|linear|(?:power[0-4]|sine|expo|circ|quad|cubic|quart|quint|strong)\.(?:in|out|inOut)|back\.(?:in|out|inOut)(?:\([\d.]+\))?")
THEIRS = {"8fc965ba06dd267c50639b492ef786fcb4df4974": "shorts/23-tier-list/index.html",        # (their tree at 81181fd: the source's
          "f7e59302639d680c0e4e7ede70e7f780bf95fa56": "shorts/23-tier-list/DECISIONS.md",      #  own files and the kit it never may
          "0a3f506f6a00f1fc92dc95bf463a891acd3ae14c": "shorts/23-tier-list/README.md",         #  take: motion.js, look.js / .css,
          "f5fbd0a6a2839e6c149c78d189d0bfc6333c78fc": "shared/kit/motion/motion.js",           #  grain.png, the motion README)
          "f7b50b93fbbbf58885cda9701ddf5b04ca87d614": "shared/kit/look/look.js",
          "dd9d293ac0d8359f1016ab96709a63f9577d90f6": "shared/kit/look/look.css",
          "78764987c1b3585152481b724f7d90c9a4986505": "shared/kit/look/grain.png",
          "d45fd04ed48c12887931786a713c7fa76c17ec50": "shared/kit/motion/README.md"}
# the planner line proposed for the integrator (studio/gtaui/tier.py has no PLANNER yet: the integrator adds it) - checked here
PROPOSED = ('  {{"type":"gta_ui_tier","items":[["<tier as said: S, A, B ...>","<the item as said, 1-4 words>"],...],"tiers":["S","A","B",'
            '"C"],"title":"<the board\'s title as said - else leave it out>"}} only where the script itself ranks things into tiers (a '
            'tier list it says out loud): the tiers and items exactly as said, in the order said - each drops into its row ON its word, '
            'the board stays on through the next plain shots (leave them without a template); its RECREATION chip comes by itself - '
            'once a video')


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


def fr(x):
    """a drop time as _beats makes it: on a 30 fps frame at or after x"""
    return round(math.ceil(x * 30 - 1e-6) / 30, 3)


# ====================================================================================== 1. registered
print("1. registered:")
fn = getattr(M, "gta_ui_tier", None)
ok(callable(fn) and fn is T.gta_ui_tier and fn in GU.TEMPLATES and T in GU.MODULES,
   "gta_ui_tier is a plain function on studio.motion, loaded by motion_gtaui from studio/gtaui/tier.py")
ok("studio.gtaui.tier" not in GU.FAILED and not any("tier" in w for w in GU.WARN),
   f"  the package import loaded it with nothing left out (failed {GU.FAILED or 'none'}, left out {GU.WARN or 'nothing'})")
params = {}
if callable(fn):
    params = inspect.signature(fn).parameters
    ps = list(params.values())
    got = [(p.name, p.default) for p in ps[3:]]
    ok([p.name for p in ps[:3]] == ["ctx", "t0", "dur"] and got == SPEC,
       f"  its params = the spec ({', '.join(n for n, _ in got)}) - all optional (no items draws nothing)")
ok(K.takes_hold(fn) and getattr(fn, "hold_max", None) == T.MAX_HOLD == 20.0,
   f"  drawn for a Hold (gtakit.takes_hold): \"auto\" by default, at most {T.MAX_HOLD:g} s on screen (fn.hold_max)")
ok(TS.takes_times(fn) and TS.fills_times(params, fn) and TS.times_key(params, {"items": [["S", "a"], ["A", "b"]]}) == "items",
   "  hf_build fills its `times` (a shipped list template: one start per item, each on its word - studio/tplsync.py)")
dv = T.short_tier
ps = list(inspect.signature(dv).parameters.values())
ok([p.name for p in ps[:3]] == ["D", "t", "dur"] and ps[2].default is None
   and [(p.name, p.default) for p in ps[3:-1]] == [("items", None), ("tiers", None), ("title", ""), ("label", ""), ("cta", ""),
                                                   ("chip", ""), ("accent", None)] and ps[-1].kind == ps[-1].VAR_KEYWORD,
   "the Shorts device short_tier(D, t, dur, items, tiers, title, label, cta, chip, accent, **_) - a key it does not know is ignored")
ok(T.SHORTS == {"tier": T.short_tier}, "  SHORTS = {\"tier\": short_tier} (its studio.shortstyles.DEVICES entry)")
ok(U.ported(T) == SRC == T.SOURCES and U.ported(fn) == SRC and U.ported(dv) == SRC,
   f"the header line first in the module's, the template's and the device's docstring ({U.ported(fn)})")
sel = re.findall(r"(?:^|\})\s*([^{}@]+?)\s*\{", T.CSS)
ok(T.THEME is GU.THEME and GU.THEME["css"].count(".gtu-tier-board{") == 1 and "__A__" in T.CSS
   and GU.THEME["css"].count(".gtu-hon{") == 1 and sel and all(c.startswith(".gtu-tier") for c in sel),
   f"its CSS joins the shared sheet once, every rule its own (gtu-tier-, {len(sel)}), the accent as __A__ (no look of its own)")
ok(".gtu-tier-let.top span{color:__A__}" in T.CSS and not re.search(r"#F84FA4|#FE8E4E|#FEB747", T.CSS + open(T.__file__, encoding="utf-8").read(), re.I),
   "  the top tier's letter in the host accent - never the sunset gradient (#F84FA4 > #FE8E4E > #FEB747)")
src = open(T.__file__, encoding="utf-8").read()
top = [ln for ln in src.splitlines() if re.match(r"(import|from) ", ln)]
ok(top == ["import math, os, re, shutil, unicodedata", "from studio import gtaui as U"],
   "  its top stays light (the standard library + the kit): studio.motion / gtakit / tplsync only inside its functions")
mine = [T.__file__, os.path.abspath(__file__)]
ok(not any(blob(open(p, "rb").read().replace(b"\r\n", b"\n")) in THEIRS for p in mine) and "data:" not in src and "base64" not in src
   and not re.search(r"pricedown|everestchris6|everestchris\.com|\blogo\b", src.split('"""', 2)[2] if src.count('"""') >= 2 else src, re.I),
   "no file of theirs, nothing embedded (no data: URI, no base64), no Pricedown, no logo, no handle or QR of the author")
try:
    line = PROPOSED.format()
    keys = set(re.findall(r'"(\w+)":', line))
    fine = line.count('{"type":"gta_ui_tier"') == 1 and "{{" not in line and keys - {"type"} <= set(params)
except (KeyError, IndexError, ValueError):
    fine, keys = False, set()
ok(fine, f"the proposed planner line survives str.format() and names only keys the template takes ({sorted(keys - {'type'})})")
if getattr(T, "PLANNER", None):                                          # (the integrator adds the planner line - then it is checked)
    from studio import styles as S, plan_gemini as PG
    for sid in GU.BORROW_FOR.get("gta_ui_tier", S.GTA_STYLES):
        st = S.get(sid)
        pl = (st or {}).get("planner") or ""
        try:
            fine = PG._braces(pl).format().count('{"type":"gta_ui_tier"') == 1
        except (KeyError, IndexError, ValueError):
            fine = False
        ok(st is not None and pl.count('"type":"gta_ui_tier"') == 1 and fine and PG._style_tpl(st, "gta_ui_tier"),
           f"  {sid}: its planner offers the line once and the text survives str.format()")
else:
    print("  (no PLANNER line in the module yet: the integrator adds it - the planner checks run then)")

# ====================================================================================== 2. bad / missing values never crash
print("2. bad / missing values never crash:")
TMP = tempfile.mkdtemp(prefix="gtut_selftest_")
BG = clip(os.path.join(TMP, "bg.mp4"), 1.0)
GOOD = [["S", "Vice City"], ["A", "GTA IV"], ["B", "GTA III"], ["C", "GTA 2"]]
CALLS = [
    ("all defaults", {}),
    ("one item", {"items": [["S", "Vice City"]]}),
    ("the full board", {"items": [{"tier": "S", "text": "Vice City", "sub": "2002"}, {"tier": "A", "text": "GTA IV", "sub": 2008},
                                  ["B", "GTA III", "2001"], ["C", "GTA 2", "1999"], ["A", "Liberty City Stories"]],
                        "tiers": ["S", "A", "B", "C"], "title": "Every main GTA, ranked", "label": "My tier list"}),
    ("junk values", {"items": [["S", "Vice City"], 42, None, {"tier": "A"}, ["A", "GTA IV"], ["Q", "Nope"]], "tiers": ["S", "A", "B", "C"],
                     "title": ["x"], "label": {"a": 1}, "chip": 7, "pos": "middle", "times": "x", "hold": "zzz"}),
    ("junk items only", {"items": 42}),
    ("bad tiers", {"items": GOOD, "tiers": 5}),
    ("tiers as one string", {"items": [["S", "Vice City"], ["A", "GTA IV"]], "tiers": "S, A, B"}),
    ("tiers SABC", {"items": [["S", "Vice City"], ["A", "GTA IV"]], "tiers": "SABC"}),
    ("too many tiers", {"items": [["S", "Vice City"], ["G", "GTA IV"], ["A", "GTA 2"]], "tiers": list("SABCDEFG")}),
    ("items as text", {"items": ["S: Vice City", "A | GTA IV", "B - GTA III", "Liberty City (C)", "GTA 2 (C tier)", "No tier here"]}),
    ("items as dicts", {"items": [{"text": "Vice City", "tier": "s", "sub": 2002}, {"name": "GTA IV", "tier": "Tier A", "year": "2008"},
                                  {"item": "GTA III", "rank": "b tier"}]}),
    ("[text, tier] rows", {"items": [["Vice City", "S"], ["GTA IV", "A"]]}),
    ("tiers from the items", {"items": [["S", "Vice City"], ["C", "GTA 2"]]}),
    ("custom tiers, none given", {"items": [["GOAT", "Vice City"], ["MID", "GTA IV"], ["TRASH", "GTA 2"]]}),
    ("numbered tiers", {"items": [["2", "GTA IV"], ["1", "Vice City"]]}),
    ("many items", {"items": [["S", f"Item {k}"] for k in range(20)], "tiers": ["S", "A", "B", "C"], "title": "Every one, ranked"}),
    ("long names", {"items": [["S", "The Longest Highway Into The Middle Of The City"], ["A", "Supercalifragilisticexpialidocious"],
                              ["B", "Port Gellhorn", "a very long second line that cannot fit"]]}),
    ("no footage under it", {"items": GOOD, "bg": None}),
    ("a footage file that is not there", {"items": GOOD, "bg": os.path.join(TMP, "nope.mp4")}),
    ("Arabic, pos right", {"items": [["S", "المرسى"], ["A", "الشاطئ"], ["A", "المدينة"]], "title": "قائمة المستويات", "pos": "right",
                           "chip": "إعادة تمثيل · ليست لعبة حقيقية"}),
    ("accented", {"items": [["S", "Ciudad Vice"], ["A", "Isla Leonida"], ["B", "Señal Pública"]], "title": "Clasificación", "label": "Mi lista",
                  "chip": "Recreación · no es el juego real"}),
    ("times given", {"items": GOOD, "_rel": [0.5, 1.5, 2.2, 2.9]}),           # (on the video's clock: t0 + these)
    ("times too short", {"items": GOOD, "times": [0.5]}),
    ("times with a NaN", {"items": GOOD, "times": [0.5, float("nan"), 1, 2]}),
    ("a too-short shot", {"items": GOOD + [["S", "Leonida Keys"], ["A", "Port Gellhorn"]], "_dur": 0.8}),
]
ctx = M.Ctx(os.path.join(TMP, "hf"), theme="gta_guide")
t = 0.0
crashed, outs = [], {}
for what, kw in CALLS:
    kw = dict(kw)
    d = kw.pop("_dur", 4.05)
    if "_rel" in kw:
        kw["times"] = [round(t + x, 3) for x in kw.pop("_rel")]
    kw.setdefault("bg", BG)
    n_el, n_js = len(ctx.els), len(ctx.js)
    out = io.StringIO()
    ctx._gtu_tier = None
    try:
        with contextlib.redirect_stdout(out):
            M.gta_ui_tier(ctx, t, d, **kw)
    except Exception as e:                                               # noqa: BLE001
        crashed.append(f"{what}: {type(e).__name__}: {e}")
    outs[what] = (out.getvalue(), "".join(ctx.els[n_el:]), "".join(ctx.js[n_js:]), dict(ctx._gtu_tier or {}), t)
    t += 4.5
ok(not crashed, f"{len(CALLS)} calls with good, odd and junk values: none raised" + (f" ({crashed[:3]})" if crashed else ""))
log = lambda w: outs[w][0]                                                # noqa: E731
el = lambda w: outs[w][1]                                                 # noqa: E731
st = lambda w: outs[w][3]                                                 # noqa: E731
drawn = [w for w in outs if outs[w][1]]
empty = {"all defaults": "fewer than 2 items", "one item": "fewer than 2 items", "junk items only": "names no tier",
         "no footage under it": "no footage", "a footage file that is not there": "no footage"}
ok(sorted(set(outs) - set(drawn)) == sorted(empty) and all(m in log(w) and "nothing drawn" in log(w) for w, m in empty.items()),
   f"  fewer than 2 items with a tier, or no footage under it: nothing drawn, and it says why ({', '.join(sorted(set(outs) - set(drawn)))})")
J = "junk values"
ok(all(x in log(J) for x in ("item '42' names no tier", "item 3 has no text", "item 4 has no text", "its tier 'Q' is not one of the board's",
                              "pos 'middle' unknown", "times 'x' is not a list of seconds"))
   and el(J).count('class="gtu-tier-tile ') == 2 and 'class="gtu-tier-title' not in el(J) and 'class="gtu-tier-kick' not in el(J)
   and HON in el(J),
   "  junk: the items without a text / a tier / the board's tier are left out and said, the pos and times fall back and say so, "
   "no title / label from a list or a dict, the default chip for a chip with no letter")
e3 = el("the full board")
ok(e3.count('class="gtu-tier-tile ') == 5 and e3.count('class="gtu-tier-row ') == 4 and 'class="gtu-tier-let top"' in e3
   and ">EVERY MAIN GTA, RANKED<" in e3 and ">MY TIER LIST<" in e3 and ">2002<" in e3 and ">2008<" in e3 and ">LIBERTY CITY STORIES<" in e3
   and e3.count('class="gtu-tier-ghost ') == 8 and e3.count(' free"') == 3 and HON in e3 and st("the full board").get("cols") == 2,
   "  the full board: 4 rows (the top letter in the accent), 5 tiles with their second lines, 2 columns (the fullest tier), "
   "8 slots (3 left free), the title, the label, the chip")
ok("tiers 5 is not a list of tiers" in log("bad tiers") and st("bad tiers").get("tiers") == ["S", "A", "B", "C"],
   "  tiers that are no list: said, the tiers its items name")
ok(st("tiers as one string").get("tiers") == ["S", "A", "B"] and st("tiers SABC").get("tiers") == ["S", "A", "B", "C"],
   "  tiers written as one string (\"S, A, B\" / \"SABC\")")
ok("8 tiers: the first 6 kept" in log("too many tiers") and st("too many tiers").get("tiers") == list("SABCDE")
   and "its tier 'G' is not one of the board's" in log("too many tiers"), "  at most 6 tiers (the rest and their items left out, said)")
s_t = st("items as text")
ok(s_t.get("items") == ["Vice City", "GTA IV", "GTA III", "Liberty City", "GTA 2"] and s_t.get("tiers") == ["S", "A", "B", "C"]
   and "item 'No tier here' names no tier" in log("items as text"),
   "  items as text: \"S: Vice City\", \"A | GTA IV\", \"B - GTA III\", \"Liberty City (C)\", \"GTA 2 (C tier)\"; one without a tier left out")
ok(st("items as dicts").get("items") == ["Vice City", "GTA IV", "GTA III"] and st("items as dicts").get("tiers") == ["S", "A", "B"]
   and ">2002<" in el("items as dicts") and ">2008<" in el("items as dicts"),
   "  items as dicts (text / name / item, tier / rank, \"s\" / \"Tier A\" / \"b tier\", sub / year)")
ok(st("[text, tier] rows").get("items") == ["Vice City", "GTA IV"] and st("[text, tier] rows").get("tiers") == ["S", "A"],
   "  a [text, tier] row read the right way round")
ok(st("tiers from the items").get("tiers") == ["S", "A", "B", "C"] and el("tiers from the items").count('class="gtu-tier-row ') == 4,
   "  no tiers given: the ones its items name, the gaps between filled (S, C -> S A B C - empty rows, no invented item)")
ok(st("custom tiers, none given").get("tiers") == ["GOAT", "MID", "TRASH"] and "in the order its items name them" in log("custom tiers, none given"),
   "  custom tiers with no tiers list: in the order its items name them, and it says give them top first")
ok(st("numbered tiers").get("tiers") == ["1", "2"], "  numbered tiers in their order (1 first)")
sm = st("many items")
ok("20 items: the first 16 kept" in log("many items") and sm.get("cols") == 4 and 0.6 <= sm.get("k", 0) < 1
   and el("many items").count('class="gtu-tier-tile ') == 16 and sm["box"][3] <= T.GEO["h"]["bottom"] + 60,
   f"  16 items at most (said); one tier of 16 wraps onto 4 lines of 4, the rows shrink to fit (x{sm.get('k')}, bottom {sm.get('box', [0] * 4)[3]})")
el_ = el("long names")
names = re.findall(r'class="gtu-tier-nm" style="font-size:(\d+)px[^"]*">([^<]*)<', el_)
ok(len(names) >= 4 and any("…" in n for _p, n in names) and all(int(p) >= 24 for p, _n in names)
   and "no room for the second line" not in log("long names") and ("A VERY LONG SECOND LINE" in el_ or "…" in el_),
   f"  long names: two lines where they balance, else cut with an ellipsis - never below the floor ({[n for _p, n in names][:4]})")
ea = el("Arabic, pos right")
ok('class="gtu-tier-board" dir="rtl"' in ea and "المرسى" in ea and 'style="right:0;width:128px"' in ea and "left:944px" in ea
   and "إعادة تمثيل" in ea and HON not in ea and st("Arabic, pos right").get("rtl") is True and "270deg" in ea,
   "  Arabic: the board right to left (its letters on the right), on the right side (pos right), the chip in the video's language")
ok("CIUDAD VICE" in el("accented") and "SEÑAL PÚBLICA" in el("accented") and "CLASIFICACIÓN" in el("accented") and "MI LISTA" in el("accented")
   and "RECREACIÓN · NO ES EL JUEGO REAL" in el("accented"), "  accented: the words as written (capitals keep their accents)")
tg = st("times given")
t0g = outs["times given"][4]
want = [fr(t0g + x + TS.LEAD - T.LAND) for x in (0.5, 1.5, 2.2, 2.9)]
ok(tg.get("src") == "times" and tg.get("drops") == want,
   f"  hf_build's times: each drop LAND before its word (times + tplsync's LEAD), on a frame ({tg.get('drops')} = {want})")
ok(st("times too short").get("src") == "words" and "times has 1 value(s) for 4 items" in log("times too short")
   and st("times with a NaN").get("src") == "words" and "is not a list of seconds" in log("times with a NaN"),
   "  times that do not fit the items (too few, a NaN): said, its own matcher instead")
sh = st("a too-short shot")
dd = sh.get("drops") or []
ok(len(dd) == 6 and all(b - a >= 0.119 for a, b in zip(dd, dd[1:])) and dd[0] >= outs["a too-short shot"][4] + T.FIRST - 1e-6,
   f"  a 0.8 s shot with 6 items: the drops squeezed (0.12 s apart at the least), never before its first moment ({dd})")
alljs = "\n".join(ctx.js)
ok(not re.search(r"[:,(]\s*-?(nan|inf)\b|NaN|Infinity|undefined", alljs, re.I), "no NaN / Infinity / undefined in any timeline value")
r = js_ok(alljs)
ok(r is not False, "the timeline of every call parses as JavaScript" + (" (node not found: skipped)" if r is None else ""))
lit, read, timed, rt, bad = tl_report(alljs)
ok(lit == read and timed and lit > 300, f"studio.fastx._tl_calls finds every tween with its time ({read} of {lit} literal tl calls)")
ok(not rt and not bad, f"  none made at runtime (no {', '.join(RUNTIME[:5])} ...), every ease a named one"
                       + (f" - found {rt} / {bad[:3]}" if rt or bad else ""))
groups = {}
for m_ in re.finditer(r'tl\.fromTo\("([^"]+)",\{([a-zA-Z]+):[^;]*?\);', alljs):
    groups.setdefault((m_.group(1), m_.group(2)), []).append(m_.group(0))
rep = sorted({s_ for (s_, _p), calls in groups.items() if len(calls) > 1 and not all("immediateRender:false" in c for c in calls[1:])})
again = [s_ for (s_, _p), calls in groups.items() if len(calls) > 1]
ok(not rep and any("let span" in s_ for s_ in again),
   f"  a tween that comes again on the same element (a letter's kicks: {len(again)}) is a to() or immediateRender:false - an earlier "
   f"frame never shows a later one's start" + (f" - not so: {rep[:3]}" if rep else ""))
emitted = "\n".join(ctx.els) + alljs + T.CSS + U.CSS
found = [b for b in BANNED if b in emitted]
ok(not found, f"nothing emitted holds {', '.join(BANNED)}" + (f" - found {found}" if found else ""))
ok(not re.search(r"<img|<video|url\(", "\n".join(ctx.els)), "  text tiles only: no picture, no copy of the footage (the shot's own clip carries on under it)")

print("  the Shorts device:")


class _D:                                                                 # a bare Shorts builder (studio.shorts.Builder's attributes)
    def __init__(self, hf, words=(), cfg=None, shots=(), total=30.0):
        self.hf, self.words, self.cfg, self.shots, self.total = hf, list(words), cfg or {}, list(shots), total
        self.els, self.js, self.n, self.box, self.caps = [], [], 0, None, []

    def uid(self, p="d"):
        self.n += 1
        return f"{p}{self.n}"

    def hide_caps(self, a, b):
        self.caps.append((a, b))


D0 = _D(os.path.join(TMP, "hf_short"))
SCALLS = [("defaults", {}), ("full", {"items": GOOD, "title": "Every main GTA, ranked", "label": "My tier list", "cta": "Where does yours go?"}),
          ("junk", {"items": GOOD, "accent": "notacolor", "tiers": 3.5, "dur": "x", "cta": ["x"]}), ("bad t", {"t": "x", "items": GOOD}),
          ("short", {"items": GOOD, "accent": "#00C2FF", "dur": 6, "cta": "Comment yours"})]
s_out, s_crash = {}, []
for what, kw in SCALLS:
    kw = dict(kw)
    tt = kw.pop("t", 1.0)
    n_el, n_js = len(D0.els), len(D0.js)
    out = io.StringIO()
    D0._gtu_tier = None
    try:
        with contextlib.redirect_stdout(out):
            T.short_tier(D0, tt, **kw)
    except Exception as e:                                               # noqa: BLE001
        s_crash.append(f"{what}: {type(e).__name__}: {e}")
    s_out[what] = (out.getvalue(), "".join(D0.els[n_el:]), "".join(D0.js[n_js:]), dict(D0._gtu_tier or {}))
ok(not s_crash, f"  {len(SCALLS)} device calls with good, odd and junk values: none raised" + (f" ({s_crash})" if s_crash else ""))
ok(not s_out["defaults"][1] and "nothing drawn" in s_out["defaults"][0] and not s_out["bad t"][1] and "no time" in s_out["bad t"][0],
   "  no items / no time: nothing drawn, said why")
ok("accent 'notacolor' is not a colour" in s_out["junk"][0] and "tiers 3.5 is not a list of tiers" in s_out["junk"][0] and s_out["junk"][1]
   and ".gtu-tier-let.top span{color:#FF2E93}" in s_out["full"][1] and 'class="gtu-tier-foot"' not in s_out["junk"][1],
   "  a bad accent / tiers / cta: the fallback, said (the page's sheet: shorts.json's accent, else ACCENT; a list is no CTA)")
ok('data-duration="29.000"' in s_out["full"][1] and 'data-duration="6.000"' in s_out["short"][1] and s_out["short"][3].get("cta") is not None,
   "  no dur / until = to the end of the Short (29 s from t 1.0 of 30 s); a dur its own, its footer row inside it")
ok(D0.caps[:1] == [(1.0, 30.0)], f"  captions hide while it shows (the board is the words: {D0.caps[:1]})")
sj = "\n".join(D0.js)
lit, read, timed, rt, bad = tl_report(sj)
r = js_ok(sj)
ok(r is not False and lit == read and timed and not rt and not bad and not re.search(r"NaN|Infinity|undefined", sj),
   f"  its timeline parses, every tween read with its time ({read} of {lit}), named eases, none made at runtime")
ok(not [b for b in BANNED if b in "\n".join(D0.els) + sj], f"  nothing it emits holds {', '.join(BANNED)}")
ok("\n".join(D0.els).count("<style>") == 1 and "@font-face{font-family:'GTUH';src:url('fonts/BarlowCondensed-Black.ttf');font-weight:900}"
   in "\n".join(D0.els), "  its sheet + fonts once a page (Barlow Condensed 900 for the letters)")
D1 = _D(os.path.join(TMP, "hf_short1"), cfg={"devices": [{"type": "tier", "t": 1.0, "until": "neverword", "items": GOOD}]}, total=12.0)
out = io.StringIO()
try:
    with contextlib.redirect_stdout(out):
        T.short_tier(D1, 1.0, dur=1.5, items=GOOD)
    fine = 'data-duration="11.000"' in "".join(D1.els) and "could not be read" in out.getvalue()
except BaseException as e:                                                # noqa: BLE001 - (a SystemExit here is the bug)
    fine = False
    print("     ", type(e).__name__, e)
ok(fine, "  an \"until\" word never said (studio.shorts.when stops with SystemExit): never a stopped build - to the end of the Short, said")
shutil.rmtree(TMP, ignore_errors=True)

# ====================================================================================== 3. its words
print("3. its words:")
ok(T._key("IV", item=True) == "4" and T._key("V", item=True) == "5" and T._key("iv", item=True) == "iv" and T._key("I", item=True) == "i"
   and T._key("four") == "4" and T._key("4th") == "4" and T._key("Fourth") == "4" and T._key("07") == "7" and T._key("iii") == "3"
   and T._key("X") == "x" and T._key("Île") == "ile" and T._key("المرسى") == "المرسى",
   "the matcher's words: numbers either way (4 = four = 4th = fourth), Roman numerals (an item's in capitals only, never I / X), "
   "accents off, any alphabet")
stop = T._stop()
W1 = [("Here's", 0.1), ("GTA", 0.5), ("four", 0.75), ("goes", 1.0), ("high,", 1.2), ("GTA", 1.6), ("three", 1.85), ("lower,", 2.1),
      ("Vice", 2.5), ("City", 2.75), ("top,", 3.0), ("and", 3.3), ("Île", 3.6), ("Leonida", 3.85), ("المرسى", 4.3)]
ws1 = [(w, s, s + 0.2) for w, s in W1]
its1 = [{"text": "GTA IV", "word": ""}, {"text": "GTA III", "word": ""}, {"text": "Vice City", "word": ""}, {"text": "Ile Leonida", "word": ""},
        {"text": "المرسى", "word": ""}]
ok(T._word_times(ws1, its1, stop) == [0.5, 1.6, 2.5, 3.6, 4.3],
   f"  each item on its own word, back to its name's start (GTA IV on the 'GTA' of 'GTA four', GTA III on 'GTA three'), "
   f"accents off (Ile = Île), Arabic ({T._word_times(ws1, its1, stop)})")
its2 = [{"text": "Vice City", "word": ""}, {"text": "Leonida Keys", "word": "Keys"}, {"text": "Port Gellhorn", "word": ""}]
W2 = [("Vice", 0.4), ("City", 0.6), ("then", 0.9), ("Leonida", 1.2), ("Keys", 1.5), ("and", 2.0), ("nothing", 2.4)]
wt2 = T._word_times([(w, s, s + 0.2) for w, s in W2], its2, stop)
ok(wt2 == [0.4, 1.5, None], f"  an item's own \"at\" word ('Keys'), an item never said = None ({wt2})")
b2 = T._beats([0.4, 1.5, None, 3.0], 0.2, 5.0)
ok(b2[0] == fr(0.4 - T.LAND) and b2[1] == fr(1.5 - T.LAND) and b2[3] == fr(3.0 - T.LAND) and b2[1] < b2[2] < b2[3]
   and abs((b2[2] - b2[1]) - (b2[3] - b2[2])) < 0.05 and all(abs(x * 30 - round(x * 30)) < 0.05 for x in b2),
   f"  the beats: LAND before each word, on a frame, an unsaid item spread between its neighbours ({b2})")
b3 = T._beats([1.0, 1.05, 1.1], 0.2, 5.0)
ok(all(b - a >= T.GAP - 1e-6 for a, b in zip(b3, b3[1:])), f"  never closer than {T.GAP} s ({b3})")
b4 = T._beats([None, None, None], 0.2, 5.0)
ok(b4[0] >= 0.6 and all(0.36 - 0.02 <= b - a <= 0.62 + 0.04 for a, b in zip(b4, b4[1:])), f"  nothing said: an even pace after the board is in ({b4})")

# ====================================================================================== 4. a real page in 16:9 (hf_build)
print("4. a real page in 16:9 (hf_build):")
from studio import hf_build                                               # noqa: E402
SLUG = "_gta_ui_tier_test"
hd = os.path.join(ROOT, "projects", SLUG)


def tags(pg):
    return [(round(float(a), 2), float(d), "left:" in sty) for a, d, sty in
            re.findall(r'data-start="([\d.]+)" data-duration="([\d.]+)"[^>]*><div class="rcp-gt[^"]*" style="([^"]*)"', pg)]


try:
    shutil.rmtree(hd, ignore_errors=True)
    os.makedirs(os.path.join(hd, "media"))
    ff("-f", "lavfi", "-t", "28", "-i", "anullsrc=r=48000:cl=mono", os.path.join(hd, "voice.wav"))
    for i in range(1, 13):
        clip(os.path.join(hd, "media", f"shot_{i}.mp4"), 4.2, hue=i * 29)
    W = [("Here's", 0.15), ("my", 0.35), ("tier", 0.5), ("list", 0.7), ("Vice", 1.0), ("City", 1.25), ("then", 1.5), ("GTA", 1.7),
         ("four", 1.95), ("then", 2.2), ("GTA", 2.35), ("three", 2.6), ("and", 2.8), ("GTA", 2.95), ("two", 3.2), ("done", 3.9),
         ("card", 9.5), ("المرسى", 11.6), ("الشاطئ", 12.4), ("المدينة", 13.2), ("nothing", 15.6),
         ("Ciudad", 17.5), ("Vice", 17.75), ("isla", 18.4), ("Leonida", 18.65), ("otro", 19.1), ("lugar", 19.3), ("sin", 19.6),
         ("nivel", 19.8), ("Puerto", 20.2), ("Gellhorn", 20.45), ("empty", 21.6), ("solo", 23.6), ("end", 25.6)]
    json.dump({"duration": 27.4, "audio": os.path.join(hd, "voice.wav"), "words": [{"w": w, "s": s, "e": s + 0.22} for w, s in W]},
              open(os.path.join(hd, "words.json"), "w", encoding="utf-8"))
    TT = "gta_ui_tier"
    SH = [{"id": 1, "start": 0.0, "template": {"type": TT, "items": GOOD, "label": "My tier list", "title": "Every main GTA, ranked"}},
          {"id": 2, "start": 3.0}, {"id": 3, "start": 5.0}, {"id": 4, "start": 7.0},
          {"id": 5, "start": 9.0, "kind": "card"},
          {"id": 6, "start": 11.0, "template": {"type": TT, "items": [["S", "المرسى"], ["A", "الشاطئ"], ["B", "المدينة"]],
                                               "title": "قائمة المستويات", "pos": "right", "chip": "إعادة تمثيل · ليست لعبة حقيقية"}},
          {"id": 7, "start": 13.0},
          {"id": 8, "start": 15.0, "kind": "card"},
          {"id": 9, "start": 17.0, "template": {"type": TT, "tiers": ["S", "A", "B"], "title": "Clasificación",
                                               "items": [{"tier": "S", "text": "Ciudad Vice", "sub": "2002"}, {"tier": "A", "text": "Isla Leonida"},
                                                         {"tier": "Z", "text": "Otro lugar"}, "Sin nivel", ["B", "Puerto Gellhorn"]]}},
          {"id": 10, "start": 21.0, "kind": "card", "template": {"type": TT, "items": GOOD}},
          {"id": 11, "start": 23.0, "template": {"type": TT, "items": [["S", "Solo"]]}},
          {"id": 12, "start": 25.0}]
    for s_ in SH:
        s_.setdefault("kind", "video")
        s_.update(queries=["x"], must_show="x", overlays=[])
    json.dump({"subject": "GTA 6 tier list", "motion": True, "theme": "gta_guide", "style": "gta_guide", "cuts_only": True, "burns": 0,
               "wipes": 0, "glitch": False, "icons": False, "money_rain": False, "captions": False, "game_tags": {"corner": "tl"}, "shots": SH},
              open(os.path.join(hd, "plan.json"), "w", encoding="utf-8"))
    ROCK = {"platform": "youtube", "kind": "video", "from": 0, "to": 3, "channel": "Rockstar Games",
            "title": "Grand Theft Auto V: The Official Trailer", "query": "Grand Theft Auto V official trailer"}
    reg = {str(i): dict(ROCK, file=f"media/shot_{i}.mp4") for i in range(1, 13) if i not in (5, 8, 10)}
    for i in (5, 8, 10):
        reg[str(i)] = {"platform": "none", "file": None, "kind": "card"}
    json.dump(reg, open(os.path.join(hd, "sources.json"), "w", encoding="utf-8"))
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        hf_build.build(SLUG)
    lg = out.getvalue()
    pg = open(os.path.join(hd, "hf", "index.html"), encoding="utf-8").read()
    els = re.findall(r'<div id="(gtut\d+)" class="clip tpl gtu-tier gtu-tier-h" data-start="([\d.]+)" data-duration="([\d.]+)"', pg)
    starts = {round(float(a), 2): (eid, float(d)) for eid, a, d in els}
    ok(sorted(starts) == [0.0, 11.0, 17.0], f"drawn on the 3 shots that give it 2+ items with a tier and footage ({sorted(starts)})")
    ok("shot 1: gta_ui_tier stays on through 3 cuts (over shots 2, 3, 4)" in lg and starts.get(0.0, ("", 0))[1] == 7.55,
       "the board stays on through the next 3 plain shots, stopped by the card (0 -> 7.55 s: 0.4 s after the last cut + its fade)")
    ok("shot 6: gta_ui_tier stays on through 1 cut (over shot 7)" in lg and "shot 9: gta_ui_tier stays on" not in lg,
       "  the Arabic board over the next plain shot too; the third board alone on its shot (a card follows it)")
    ok("no footage under it" in lg and "fewer than 2 items with a tier" in lg,
       "  nothing on the card shot (no footage under it), nor where the plan gives one item - the build log says why")
    wl = [x for x in lg.splitlines() if "WARNING" in x and "no footage and no words" not in x]   # (main's fb24989: a card shot with
    ok(not wl and "<video" not in "".join(re.findall(r'<div id="gtut\d+"[\s\S]*?</div></div>', pg)[:1]),   # no words holds the one
       "  it never draws its own copy of the footage (no WARNING): the shot's own clip carries on under it")  # before - its own line)
    e1 = starts.get(0.0, ("x",))[0]

    def at_(eid, sel, kind="fromTo"):
        """the times of the page's tl.<kind>("#<eid><sel>", ...) calls"""
        return [float(x) for x in re.findall(r'tl\.' + kind + r'\("#' + eid + re.escape(sel) + r'",[^;]*?,(\d+\.\d+)\);', pg)]
    W1s = {"vice": 1.0, "gta4": 1.7, "gta3": 2.35, "gta2": 2.95}
    want = [fr(W1s[k] - T.LAND) for k in ("vice", "gta4", "gta3", "gta2")]
    got = [(at_(e1, f" .gtu-tier-tile.t{k}") or [None])[0] for k in range(4)]
    ok(got == want and re.search(r"shot 1: gta_ui_tier - its 4 items each on its word", lg) is not None,
       f"every item drops ON its word through hf_build's times (Vice, the 'GTA' of 'GTA four' / 'three' / 'two': {got} = {want})")
    ok(at_(e1, " .gtu-tier-tile.t3", "to") == [round(fr(2.95 - T.LAND) + 0.36, 3), round(fr(2.95 - T.LAND) + 0.45, 3)]
       and at_(e1, " .gtu-tier-tile.t3 .gtu-tier-ring") == [round(fr(2.95 - T.LAND) + 0.36, 3)],
       "  the last one gets the payoff (the punch, the lock-in ring) after it lands")
    ok(at_(e1, " .gtu-tier-tile.t2 .gtu-tier-sel") == [fr(2.95 - T.LAND)] and at_(e1, " .gtu-tier-tile.t2 .gtu-tier-nm", "set") == [round(fr(2.95 - T.LAND) + 0.02, 3)],
       "  the selected bar jumps: the tile before goes quiet (its text white) on the next drop")
    out_t = round(5.0 + K.AFTER, 3)
    ok(re.search(r'tl\.to\("#' + e1 + r'",\{opacity:0,duration:0\.15,ease:"power1\.in"\},' + re.escape(f"{out_t:.3f}") + r'\);', pg) is not None,
       f"  out on the first cut that leaves the full board {T.HERO:g} s on screen (5.0 s + {K.AFTER} = {out_t:.2f} s), never lingering over "
       f"the shots it has no item for")
    e6 = starts.get(11.0, ("x",))[0]
    got6 = [(at_(e6, f" .gtu-tier-tile.t{k}") or [None])[0] for k in range(3)]
    want6 = [fr(x - T.LAND) for x in (11.6, 12.4, 13.2)]
    ok(got6 == want6 and 'class="gtu-tier-board" dir="rtl"' in pg and "left:944px" in pg,
       f"the Arabic board (tplsync finds no word for it: its own matcher): each item ON its word ({got6}), right to left, on the right")
    e9 = starts.get(17.0, ("x",))[0]
    got9 = [(at_(e9, f" .gtu-tier-tile.t{k}") or [None])[0] for k in range(3)]
    want9 = [fr(x - T.LAND) for x in (17.5, 18.4, 20.2)]
    ok(got9 == want9 and re.search(r"shot 9: gta_ui_tier - its 3 items each on its word \([^)]*\) - items 3, 4 of its 5 left out", lg) is not None
       and "its tier 'Z' is not one of the board's" in lg and "item 'Sin nivel' names no tier" in lg,
       f"  the accented board: hf_build's times mapped to the items it draws ({got9}); the two it leaves out said, and told to the build log")
    ok(pg.count(HON) == 2 and "إعادة تمثيل · ليست لعبة حقيقية".upper() in pg and "CLASIFICACIÓN" in pg and ">2002<" in pg,
       f"the honesty chip on every board ({pg.count(HON)} + the Arabic one in its words); the accented title and a second line drawn")
    tg = {a: left for a, _d, left in tags(pg)}
    ok(tg.get(0.0) is False and tg.get(3.0) is False and tg.get(5.0) is False and tg.get(7.0) is False,
       f"the game tag goes top-RIGHT on the board's shot and the shots it stays over - off the top-left it uses, against the plan's own "
       f"\"tl\" ({sorted(tg.items())})")
    ok(tg.get(11.0) is True and tg.get(13.0) is True and tg.get(17.0) is False and 9.0 not in tg and 21.0 not in tg,
       "  top-left under the right-hand board; top-right under the third (left) one; none on the cards")
    r = js_ok("\n".join(re.findall(r"<script>([\s\S]*?)</script>", pg)))
    ok(r is not False, "the page's timeline parses as JavaScript" + (" (node not found: skipped)" if r is None else ""))
    css = pg[pg.find("<style>"):pg.find("</style>")]
    acc = M.THEMES["gta_guide"]["accent"]
    ok(css.count(".gtu-tier-board{") == 1 and f".gtu-tier-let.top span{{color:{acc}}}" in css and "__A__" not in css
       and "@font-face{font-family:'GTUH'" in css, f"its CSS on the page once, the top tier in the host style's accent ({acc}), our fonts declared")
except Exception as e:                                                   # noqa: BLE001
    import traceback
    traceback.print_exc()
    ok(False, f"the 16:9 page builds: {type(e).__name__}: {e}")
finally:
    shutil.rmtree(hd, ignore_errors=True)

# ====================================================================================== 5. a real page in 9:16 (the Shorts engine)
print("5. a real page in 9:16 (the Shorts engine):")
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
    fns = dict(SS.DEVICES, **T.SHORTS)                                    # (registered the way the integrator registers it)
    logs = []
    for d0 in devs:
        d = dict(d0)
        d["t"] = SHO.when(d.get("at", d.get("t")), words, 0.0)
        d["dur"] = round(min(float(d.get("dur", 1.5)), total - d["t"]), 3)
        o_ = io.StringIO()
        with contextlib.redirect_stdout(o_):
            fns[d["type"]](B, **{k_: v for k_, v in d.items() if k_ not in ("type", "at", "cross", "until")})
        logs.append((o_.getvalue(), dict(getattr(B, "_gtu_tier", {}) or {})))
        B._gtu_tier = None
    short_page(hf, {"faces": list(SS.FACES), "css": ""}, 1080, 1920, total, B.els, B.js)
    return open(os.path.join(hf, "index.html"), encoding="utf-8").read(), B, logs, hf


S1 = "_gta_ui_tier_test_s"
S2 = "_gta_ui_tier_test_s2"
try:
    WS = [{"w": w, "s": s, "e": s + 0.2} for w, s in
          [("Here's", 0.2), ("my", 0.4), ("tier", 0.55), ("list.", 0.75), ("C", 1.1), ("tier,", 1.3), ("GTA", 1.55), ("two.", 1.8), ("B", 2.2),
           ("tier,", 2.4), ("GTA", 2.65), ("three.", 2.9), ("A", 3.3), ("tier,", 3.5), ("Vice", 3.75), ("City.", 4.0), ("And", 4.5), ("S", 4.7),
           ("tier,", 4.9), ("GTA", 5.15), ("four.", 5.4), ("Where", 6.3), ("does", 6.5), ("yours", 6.7), ("go?", 6.9)]]
    DEVS = [{"type": "tier", "at": "Here's", "label": "My tier list", "title": "Every main GTA, ranked",
             "items": [["C", "GTA 2"], ["B", "GTA III"], ["A", "Vice City"], ["S", "GTA IV"]], "cta": "Where does yours go?"}]
    pg, B, logs, hf = build_short(S1, [2.5, 2.5, 2.5, 2.5], WS, DEVS, {"accent": "#FF2E93"})
    (l1, s1), = logs
    ok(s1.get("dur") == 9.8 and re.search(r'class="clip gtu-tier gtu-tier-v" data-start="0\.200" data-duration="9\.800"', pg) is not None,
       "with neither \"dur\" nor \"until\": the whole board of the Short, from 'Here's' to its end (9.80 s - never the build's 1.5 s)")
    want = [fr(x - T.LAND) for x in (1.55, 2.65, 3.75, 5.15)]
    ok(s1.get("drops") == want and s1.get("words") == [1.55, 2.65, 3.75, 5.15],
       f"each item drops ON its word: 'GTA' of 'GTA two' / 'three', 'Vice', 'GTA' of 'GTA four' ({s1.get('drops')})")
    ok(s1.get("cta") == 6.2 and s1.get("payoff") == round(want[-1] + 0.36, 3) and pg.count('class="gtu-tier-foot"') == 1
       and "WHERE DOES YOURS GO?" in pg,
       f"  the footer row (the Short's one story-tied CTA) ON its own words ('Where' 6.30 s: {s1.get('cta')}), after the payoff")
    br = re.findall(r'tl\.to\("#gtut\d+ \.gtu-tier-ghost\.free b",\{opacity:0\.55', pg)
    ok(len(br) == 3 and pg.count('gtu-tier-ghost g') == 8 and pg.count(' free"') == 4,
       f"  the slots nobody filled breathe toward it ({len(br)} cycles; 8 slots, 4 free)")
    bx = s1.get("box") or (0, 0, 9999, 9999)
    ok(72 <= bx[0] and bx[2] <= 936 and 230 <= bx[1] and bx[3] <= 1480,
       f"inside the Shorts safe zone x 72-936, y 230-1480 (with its footer and chip: {tuple(round(x) for x in bx)})")
    ok([(round(a, 3), round(b, 3)) for a, b in B.caps_off] == [(0.2, 10.0)], f"  captions hide while it shows ({B.caps_off})")
    ok(pg.count("<style>") == 2 and "@font-face{font-family:'GTUH';src:url('fonts/BarlowCondensed-ExtraBold.ttf')" in pg
       and ".gtu-tier-let.top span{color:#FF2E93}" in pg and "__A__" not in pg
       and all(os.path.isfile(os.path.join(hf, "fonts", f)) for f in ("BarlowCondensed-ExtraBold.ttf", "BarlowCondensed-Black.ttf", "Inter.ttf")),
       "its sheet once on the Short's page, the top tier in the Short's accent, its fonts declared and copied next to the page")
    ok(pg.count(HON) == 1 and ".gtu-tier-v .gtu-tier-hon{height:48px" in pg, "  the honesty chip on (phone size)")
    sj = "\n".join(re.findall(r"<script>([\s\S]*?)</script>", pg))
    r = js_ok(sj)
    lit, read, timed, rt, bad = tl_report("\n".join(B.js))
    ok(r is not False and lit == read and timed and not bad, f"the Short's timeline parses; its tweens read with their times ({read})")
    WA = [{"w": w, "s": s, "e": s + 0.2} for w, s in [("قائمتي", 0.3), ("المرسى", 0.8), ("ثم", 1.3), ("الشاطئ", 1.9), ("أخيرا", 2.6)]]
    pa, BA, la, _hfa = build_short(S2, [4.0], WA, [{"type": "tier", "at": "قائمتي", "items": [["S", "المرسى"], ["A", "الشاطئ"]], "dur": 3.5,
                                                    "title": "قائمة المستويات"}])
    sa = la[0][1]
    ba = sa.get("box") or (0, 0, 9999, 9999)
    ok(sa.get("in") == 0.3 and sa.get("drops") == [fr(0.8 - T.LAND), fr(1.9 - T.LAND)] and 'dir="rtl"' in pa and sa.get("rtl") is True
       and ba[2] <= 936 and sa.get("dur") == 3.5,
       f"an Arabic Short: on 'قائمتي' (0.30 s), each item ON its word ({sa.get('drops')}), right to left, inside the safe zone")
except Exception as e:                                                   # noqa: BLE001
    import traceback
    traceback.print_exc()
    ok(False, f"the 9:16 page builds: {type(e).__name__}: {e}")
finally:
    shutil.rmtree(os.path.join(ROOT, "projects", S1), ignore_errors=True)
    shutil.rmtree(os.path.join(ROOT, "projects", S2), ignore_errors=True)

# ====================================================================================== 6. its turn in motion_gtaui.demo()
print("6. its turn in motion_gtaui.demo()'s reel:")
TMP6 = tempfile.mkdtemp(prefix="gtut_demo_")
try:
    class _Reel(GU.Reel):                                                 # test clips stand in for the official pack (not on every PC)
        def clip(self, name, video, at, dur, slow=1.0):
            return clip(os.path.join(self.hf, "src", f"{name}.mp4"), dur + 0.1, hue=int(at * 10) % 360)

    hf6 = os.path.join(TMP6, "demo", "hf")
    os.makedirs(os.path.join(hf6, "src"))
    c6 = M.Ctx(hf6, theme="gta_countdown")
    D6 = _Reel(c6, hf6)
    with contextlib.redirect_stdout(io.StringIO()):
        T.demo(D6)
    from studio import hf_build as HB                                    # (the page the way motion_gtaui.demo writes it)
    HB.borrow_theme(c6, M.gta_ui_tier)
    css6 = HB._motion_css(c6)
    pg6 = re.sub(r"<style>.*?</style>", lambda _m: "<style>" + css6 + "</style>", M.page(c6, D6.t), count=1, flags=re.S)
    wd = json.load(open(os.path.join(TMP6, "demo", "words.json"), encoding="utf-8"))
    said = [w["w"] for w in wd["words"]]
    ok([n for n, _t in D6.shown] == ["gta_ui_tier"] and all(x in said for x in ("Vice", "beach", "jet", "marina.")),
       f"its turn draws the board, with the narrator's words in the reel's words.json ({len(said)} words, {D6.t:.1f} s)")
    st6 = getattr(c6, "_gtu_tier", {}) or {}
    w_v = next(w["s"] for w in wd["words"] if w["w"] == "Vice")
    w_m = next(w["s"] for w in wd["words"] if w["w"] == "marina.")
    ok((st6.get("drops") or [None])[0] == fr(w_v - T.LAND) and (st6.get("drops") or [None])[-1] == fr(w_m - T.LAND)
       and st6.get("payoff") is not None and (st6["lands"][-1] + T.HERO) <= D6.t,
       f"  each item ON its word in the reel too (Vice {st6.get('drops', [None])[0]}, the marina {st6.get('drops', [None])[-1]}), the full "
       f"board on screen after it")
    ok(pg6.count(HON) == 1 and css6.count(".gtu-tier-board{") == 1 and ">GTA 6 TRAILER MOMENTS, RANKED<" in pg6,
       "  the chip, its title; the shared sheet once")
    r = js_ok("\n".join(re.findall(r"<script>([\s\S]*?)</script>", pg6)))
    ok(r is not False, "  the reel's timeline parses" + (" (node not found: skipped)" if r is None else ""))
except Exception as e:                                                   # noqa: BLE001
    import traceback
    traceback.print_exc()
    ok(False, f"its demo turn: {type(e).__name__}: {e}")
finally:
    shutil.rmtree(TMP6, ignore_errors=True)

# ====================================================================================== 7. items said late (2026-11-23 review)
print("7. items said late (2026-11-23 review: tiles that landed while the board left):")
sp7 = {"items": [{"i": k, "tier": t_, "text": x, "sub": "", "word": ""} for k, (t_, x) in enumerate(GOOD)], "of": 4}
with contextlib.redirect_stdout(io.StringIO()) as o7:
    g7 = T._in_time(sp7, [1.0, 2.0, 9.2, 9.45], 0.2, 8.55, 9.4, "gta_ui_tier")
    g7b = T._in_time(sp7, [1.0, 8.95, 9.2, 9.45], 0.2, 8.55, 9.4, "gta_ui_tier")
ok(g7 is not None and [it["text"] for it in g7[0]["items"]] == ["Vice City", "GTA IV"] and g7[2] == [fr(1.0 - T.LAND), fr(2.0 - T.LAND)]
   and "'GTA III', 'GTA 2': left out - it would land after the board starts to leave (9.40 s)" in o7.getvalue() and g7b is None
   and "fewer than 2 items land while the board is on: nothing drawn" in o7.getvalue(),
   f"_in_time: a tile that would land later than {T.SEEN:g} s before the board starts to leave is left out and said (never one nobody "
   f"can read); fewer than 2 left = nothing drawn, said")
h7 = K.Hold(0.0, 3.0, [3.0, 6.0, 9.0], 9.55, ids=[2, 3, 4], room=13.0)
ok(abs(h7.room - 13.0) < 1e-9 and abs(K.Hold(0.0, 3.0, [3.0], 3.55).room - 3.55) < 1e-9 and abs(K.Hold(0.0, 3.0).room - 3.05) < 1e-9
   and abs(K.Hold.demo(0.0, [3.0, 5.0]).room - 5.55) < 1e-9 and abs(K.Hold.demo(0.0, [3.0, 5.0], limit=7.0).room - 7.0) < 1e-9,
   "gtakit Hold.room: the end of the last shot a hold spans (span() sets it; else its end) - how long a board whose words run on "
   "may stay")
SL7 = "_gta_ui_tier_test_late"
hd7 = os.path.join(ROOT, "projects", SL7)
try:
    shutil.rmtree(hd7, ignore_errors=True)
    os.makedirs(os.path.join(hd7, "media"))
    ff("-f", "lavfi", "-t", "20", "-i", "anullsrc=r=48000:cl=mono", os.path.join(hd7, "voice.wav"))
    for i, d in ((1, 3.0), (2, 3.0), (3, 3.0), (4, 4.0), (6, 4.0)):
        clip(os.path.join(hd7, "media", f"shot_{i}.mp4"), d + 0.6, hue=i * 41)
    W7 = [("Vice", 0.8), ("City", 1.05), ("GTA", 1.8), ("four", 2.05), ("and", 8.9), ("the", 9.05), ("Marina", 9.2), ("Gym", 9.45),
          ("so", 11.0), ("Tower", 14.6), ("Yacht", 15.5), ("Zebra", 17.8), ("card", 18.5)]
    json.dump({"duration": 19.6, "audio": os.path.join(hd7, "voice.wav"), "words": [{"w": w, "s": s, "e": s + 0.2} for w, s in W7]},
              open(os.path.join(hd7, "words.json"), "w", encoding="utf-8"))
    SH7 = [{"id": 1, "start": 0.0, "template": {"type": "gta_ui_tier", "items": [["S", "Vice City"], ["A", "GTA IV"], ["B", "Marina"],
                                                                               ["C", "Gym"]]}},
           {"id": 2, "start": 3.0}, {"id": 3, "start": 6.0}, {"id": 4, "start": 9.0},
           {"id": 5, "start": 13.0, "kind": "card", "card": {"type": "statement", "text": "NEXT"}},   # (a card with words: no run-on)
           {"id": 6, "start": 14.0, "template": {"type": "gta_ui_tier", "items": [["S", "Tower"], ["A", "Yacht"], ["B", "Zebra"]]}},
           {"id": 7, "start": 18.0, "kind": "card", "card": {"type": "statement", "text": "THE END"}}]
    for s_ in SH7:
        s_.setdefault("kind", "video")
        s_.update(queries=["x"], must_show="x", overlays=[])
    json.dump({"subject": "GTA 6 tier list", "motion": True, "theme": "gta_guide", "style": "gta_guide", "cuts_only": True, "burns": 0,
               "wipes": 0, "glitch": False, "icons": False, "money_rain": False, "captions": False, "shots": SH7},
              open(os.path.join(hd7, "plan.json"), "w", encoding="utf-8"))
    ROCK7 = {"platform": "youtube", "kind": "video", "from": 0, "to": 3, "channel": "Rockstar Games",
             "title": "Grand Theft Auto V: The Official Trailer", "query": "Grand Theft Auto V official trailer"}
    reg7 = {str(i): dict(ROCK7, file=f"media/shot_{i}.mp4") for i in (1, 2, 3, 4, 6)}
    reg7.update({"5": {"platform": "none", "file": None, "kind": "card"}, "7": {"platform": "none", "file": None, "kind": "card"}})
    json.dump(reg7, open(os.path.join(hd7, "sources.json"), "w", encoding="utf-8"))
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        hf_build.build(SL7)
    lg7 = out.getvalue()
    pg7 = open(os.path.join(hd7, "hf", "index.html"), encoding="utf-8").read()
    b7 = {round(float(a), 2): (eid, float(d)) for eid, a, d in
          re.findall(r'<div id="(gtut\d+)" class="clip tpl gtu-tier gtu-tier-h" data-start="([\d.]+)" data-duration="([\d.]+)"', pg7)}
    e1, d1 = b7.get(0.0, ("x", 0.0))
    lands1 = [x + T.LAND for x in [float(v) for v in re.findall(r'tl\.fromTo\("#' + e1 + r' \.gtu-tier-tile\.t\d+",\{opacity:0\},[^;]*?,(\d+\.\d+)\);', pg7)]]
    end1 = round(max(lands1 or [0.0]) + T.HERO + K.FADE, 3)              # (HERO s after its last tile lands + its fade)
    ok("shot 1: gta_ui_tier stays on through 3 cuts" in lg7 and abs(d1 - end1) < 1e-6 and len(lands1) == 4 and end1 < 13.0
       and f"the board stays to {end1:.2f} s, inside the last shot it spans (to 13.00 s)" in lg7
       and re.search(r'tl\.to\("#' + e1 + r'",\{opacity:0,duration:0\.15,ease:"power1\.in"\},' + re.escape(f"{end1 - K.FADE:.3f}")
                     + r'\);', pg7) is not None,
       f"a ranking still said when its hold ends (cuts 3 / 6 / 9, out at 9.40 s; 'Marina' 9.20 s, 'Gym' 9.45 s): the board stays "
       f"{T.HERO:g} s after its last tile lands ({end1:.2f} s), inside the last shot it spans (to 13.00 s, a card next), said")
    ok(len(lands1) == 4 and all(x <= end1 - K.FADE - T.SEEN + 1e-6 for x in lands1) and 9.45 <= max(lands1) < 9.45 + T.GAP,
       f"  every tile lands while the board is on, the last ON 'Gym' (its gap after 'Marina': {[round(x, 2) for x in lands1]})")
    e6, d6 = b7.get(14.0, ("x", 0.0))
    ok(abs(d6 - 4.05) < 1e-6 and len(re.findall(r'class="gtu-tier-tile t\d', pg7.split(f'id="{e6}"', 1)[-1].split('id="gtut', 1)[0])) == 2
       and "'Zebra': left out - it would land after the board starts to leave (18.00 s)" in lg7,
       "not held (a card next): 'Zebra' said 0.2 s before the cut is left out and said - the board draws the 2 it can show")
    ok(js_ok("\n".join(re.findall(r"<script>([\s\S]*?)</script>", pg7))) is not False, "  the page's timeline parses")
except Exception as e:                                                   # noqa: BLE001
    import traceback
    traceback.print_exc()
    ok(False, f"the late-items page: {type(e).__name__}: {e}")
finally:
    shutil.rmtree(hd7, ignore_errors=True)

print(f"\n{N['ok']} ok, {N['bad']} failed")
sys.exit(1 if N["bad"] else 0)
