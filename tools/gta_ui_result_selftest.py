"""GTA UI device gta_ui_result (handoffs/2026-11-22-gta-components.md item 2 on the owner's PC): MISSION PASSED / FAILED + WASTED /
BUSTED as ONE template (studio/gtaui/result.py) and its Shorts device "result" (result.SHORTS) -
  1. registered with the spec's params: the template on studio.motion (studio/motion_gtaui.py loads the file with no other edit), the
     Shorts device's params, the header line first in the module's / template's / device's docstring, no hold (it lands on its cut),
     an overlay for the game tag;
  2. its planner line once in every GTA planner, inside BORROWED DEVICES, surviving str.format(), and in no other style;
  3. bad / missing values never crash: odd and junk values fall back and say so; no footage / a too-short shot draw nothing and say
     why; every call's timeline parses (node) with no NaN, studio.fastx._tl_calls reads every tween (no runtime tweens, named eases
     only); nothing emitted holds http / three / Math.random / Date / document.fonts / getBoundingClientRect; the accented and the
     Arabic line fit their box (dir=rtl, moved word by word);
  4. a real small page (hf_build, ffmpeg test clips, a words.json) in 16:9: every step ON its word (the slams on their at_word / the
     banner's own word, the payout landing on its number, the stars after the slam), WASTED in the video's first 7 s refused, the
     honesty chip on each, everything off ON its cut (no hold), the copies on the frame the shot shows, the slowed copy of the shot
     made before the page (1080p30, from the frame the shot shows at the hit), the game tag left top-right;
  5. a real small Short (studio.shorts.Builder: the engine cuts the shots, studio.clipper.page writes the page) in 9:16: the device
     the way the build calls it (registered for this test only - the integrator registers it), the early WASTED refused, the payout
     on its word, the replay device's slow pass ("blend" here: the default "mci" takes minutes), captions hidden, the sheet + fonts
     once, nothing past its shot's cut; its demo reel turn leaves itself out without Rockstar's official pack (never other footage);
  6. nothing of theirs: none of the item's media/ blobs added, none of their file names / sample words / the GTA VI logo's sunset.
Every tweened string writes its lengths without a trailing ".0" (GSAP reads "2630.0px" as unit ".0px" and falls back to a
layout-dependent conversion: the colour mask stayed put mid-sweep on the renderer until _px fixed it).
The scratch projects projects/_gta_ui_result_test(_s) are removed at the end. No network.
   python tools/gta_ui_result_selftest.py"""
import contextlib, hashlib, inspect, io, json, os, re, shutil, subprocess, sys, tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
os.chdir(ROOT)
N = {"ok": 0, "bad": 0}


def ok(cond, what):
    N["ok" if cond else "bad"] += 1
    print(("  ok   " if cond else "  FAIL ") + what)


from studio import motion as M, motion_gtaui as GU, styles as S, plan_gemini as PG   # noqa: E402
from studio import gtaui as U, gtakit as K, fastx                                     # noqa: E402
from studio.gtaui import result as R                                                  # noqa: E402

HON = "RECREATION · NOT REAL GAMEPLAY"
PATHS = ("components/49-status-banner/long-form/index.html + components/49-status-banner/shorts/index.html + "
         "shorts/10-mission-passed/index.html + shorts/09-wasted-stamp/index.html")
E = inspect.Parameter.empty
SPEC = [("kind", "passed"), ("title", None), ("kicker", None), ("reason", ""), ("payout", ""), ("stars", 0), ("slow", 2.0),
        ("at_word", None), ("chip", None), ("bg", None)]
SPEC_S = [("t", E), ("dur", None), ("kind", "passed"), ("title", None), ("kicker", None), ("reason", ""), ("payout", ""), ("stars", 0),
          ("slow", 2.0), ("smooth", "mci"), ("accent", None), ("chip", None), ("payout_at", None), ("_", E)]
EASES = {"none", "power1.in", "power1.out", "power1.inOut", "power2.in", "power2.out", "power2.inOut", "power3.in", "power3.out",
         "power3.inOut", "expo.out", "sine.inOut", "back.out(1.5)", "back.out(1.9)", "back.out(2)"}
THEIR_MEDIA = {"cf26676dda8cc6f9af2e1761ded900e0fe1079fa", "6aed1bae3b53d8abffba0fe978016c03d6e18057",   # 49-status-banner media/ at
               "8bc2e4887488b66e69fe3b4b82f2ff9273fe5a8f", "a09fc61354257ef3b838f447b13ccfbcb2889439"}   # 81181fd (gen-glyphs, glyphs, gen-ramp)


def js_ok(js):
    """the timeline parses as JavaScript (node, like app.reaper preview); None = no node on this PC"""
    try:
        r = subprocess.run(["node", "-e", "new Function(require('fs').readFileSync(0,'utf8'))"], input=js, capture_output=True, text=True,
                           encoding="utf-8", timeout=60)
    except (OSError, subprocess.TimeoutExpired):
        return None
    return r.returncode == 0


def tweens_ok(js, what):
    """every tl call of `js` read by studio.fastx._tl_calls (a literal call, numeric times), named eases only, nothing made at runtime"""
    n = len(re.findall(r"\btl\.(?:set|to|fromTo|from)\(", js))
    calls = fastx._tl_calls(js)
    eases = re.findall(r"ease:([^,}]+)", js)
    named = all(e.startswith('"') and e.strip('"') in EASES for e in eases)
    runtime = re.findall(r"function|=>|onUpdate|tl\.call|gsap\.|Math\.|new |\.add\(", js)
    ok(n > 0 and len(calls) == n and all(c[4] for c in calls),
       f"{what}: studio.fastx._tl_calls reads every tween ({len(calls)} of {n}, {sum(1 for c in calls if not c[4])} unreadable)")
    ok(named and not runtime, f"  named eases only ({len(set(eases))} kinds), no tween made at runtime" + (f" - {runtime[:3]}" if runtime else ""))
    ok(not re.search(r"[:,(\[]\s*-?(nan|inf|infinity)\b", js, re.I), "  no NaN / Infinity on the timeline")
    ok(not re.search(r"\d\.0+(px|em|%)", js), "  no length written \"370.0px\" in a tweened string (GSAP would read its unit as \".0px\" and "
                                              "convert it by the layout - the colour mask stayed put on the renderer)")
    r = js_ok(js)
    ok(r is not False, "  the timeline parses (node)" + (" - no node on this PC" if r is None else ""))


def clean(text, what):
    bad = [w for w in ("http", "three", "Math.random", "Date", "document.fonts", "getBoundingClientRect")
           if (w.lower() in text.lower() if w in ("http", "three") else w in text)]
    ok(not bad, f"{what}: nothing emitted holds http / three / Math.random / Date / document.fonts / getBoundingClientRect"
       + (f" (found {bad})" if bad else ""))


def ff(*a):
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", *a], check=True, timeout=600)


def probe(p):
    o = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height,r_frame_rate",
                        "-show_entries", "format=duration", "-of", "json", p], capture_output=True, text=True).stdout
    try:
        d = json.loads(o)
        s = d["streams"][0]
        return int(s["width"]), int(s["height"]), s["r_frame_rate"], float(d["format"]["duration"])
    except (ValueError, KeyError, IndexError):
        return None


def gray(p, t):
    """one frame of p at t, 64x36 grey bytes"""
    return subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{t:.3f}", "-i", p, "-frames:v", "1", "-vf", "scale=64:36,format=gray", "-f",
                           "rawvideo", "-"], capture_output=True).stdout


def diff(a, b):
    return sum(abs(x - y) for x, y in zip(a, b)) / max(1, min(len(a), len(b))) if a and b else 1e9


# ====================================================================================== 1. registered
print("1. registered, with the spec's params:")
fn = getattr(M, "gta_ui_result", None)
ok(fn is R.gta_ui_result and fn in GU.TEMPLATES and R in GU.MODULES and "studio.gtaui.result" not in GU.FAILED,
   "gta_ui_result is a template of studio.motion, loaded by studio/motion_gtaui.py from studio/gtaui/result.py (no other edit)")
ok(GU.FAILED == {} and not [w for w in GU.WARN if "result" in w], f"  nothing of it left out (failed {GU.FAILED or 'none'}, warn {GU.WARN or 'none'})")
ps = list(inspect.signature(R.gta_ui_result).parameters.values())
got = [(p.name, p.default) for p in ps[3:]]
ok([p.name for p in ps[:3]] == ["ctx", "t0", "dur"] and got == SPEC, f"  its params = the spec ({', '.join(n for n, _ in got)})")
ps = list(inspect.signature(R.short_result).parameters.values())
got = [(p.name, p.default) for p in ps[1:]]
ok(ps[0].name == "D" and got == SPEC_S and ps[-1].kind == inspect.Parameter.VAR_KEYWORD,
   f"the Shorts device short_result(D, t, dur, ...) - its params ({', '.join(n for n, _ in got[:-1])}, **_)")
ok(R.SHORTS == {"result": R.short_result}, "  SHORTS names it \"result\" (for studio.shortstyles.DEVICES)")
for obj, nm in ((R, "the module"), (R.gta_ui_result, "the template"), (R.short_result, "the Shorts device")):
    ok(U.ported(obj) == PATHS, f"the header line opens {nm}'s docstring, naming its 4 source paths")
ok("hold" not in inspect.signature(R.gta_ui_result).parameters and not getattr(R.gta_ui_result, "hold_span", False),
   "no hold: it lands on its cut (no hold param: hf_build gives it the rest of its shot + 0.05 s, never a Hold)")
ok(K.frame_of("gta_ui_result")["kind"] == K.OVER, "  an overlay for the game tag (no gta_ui_* name matches CARD_RX)")

# ====================================================================================== 2. the planner line
print("2. the planner line:")
lines = [ln for n, ln in GU.PLANNER if n == "gta_ui_result"]
ok(len(lines) == 1 and lines[0].strip().startswith('{{"type":"gta_ui_result"') and "BORROW_FOR" not in vars(R),
   "one planner line, offered to all 8 GTA styles")
for sid in S.GTA_STYLES:
    st = S.get(sid)
    pl = (st or {}).get("planner") or ""
    blk = pl[pl.find("BORROWED DEVICES"):]
    try:
        txt, fine = PG._braces(pl).format(), True
    except (KeyError, IndexError, ValueError):
        txt, fine = "", False
    ok(st is not None and pl.count('"type":"gta_ui_result"') == 1 and 0 <= blk.find("gta_ui_result") < blk.find("- HELD OVERLAYS")
       and fine and '{"type":"gta_ui_result"' in txt and PG._style_tpl(st, "gta_ui_result"),
       f"  {sid}: once, in BORROWED DEVICES, usable, surviving str.format()")
ok("gta_ui_result" not in ((S.get("deepdive") or {}).get("planner") or ""), "  a non-GTA style does not get it")
ok(all(w in lines[0] for w in ("first 7 s", "person being hit", "every ~2 min", "two in a row", "police", "RECREATION")) if lines else False,
   "  its limits: never in the first 7 s, never on a person being hit, at most one every ~2 min, never two in a row")

# ====================================================================================== 3. bad / missing values
print("3. bad / missing values never crash:")
TMP = tempfile.mkdtemp(prefix="gta_ui_result_")
clip, still = os.path.join(TMP, "clip.mp4"), os.path.join(TMP, "still.jpg")
ff("-f", "lavfi", "-t", "6", "-i", "testsrc2=s=1920x1080:r=30", "-c:v", "libx264", "-preset", "ultrafast", "-pix_fmt", "yuv420p", clip)
ff("-ss", "1", "-i", clip, "-frames:v", "1", still)
CALLS = [
    ("passed, all defaults", {}), ("failed, all defaults", {"kind": "failed"}), ("wasted, all defaults", {"kind": "wasted"}),
    ("busted, all defaults", {"kind": "busted"}),
    ("kind junk", {"kind": 42}), ("kind as said", {"kind": "Mission Failed"}), ("kind alias", {"kind": "arrested"}),
    ("title as a list", {"title": ["MISSION", "COMPLETE"]}), ("title as a dict", {"title": {"x": 1}}),
    ("failed, one title", {"kind": "failed", "title": "Mission failed"}), ("failed, no kicker", {"kind": "failed", "kicker": ""}),
    ("payout a number", {"payout": 1500000}), ("payout junk", {"payout": [1, 2]}), ("payout with a word", {"payout": "$2.5 million"}),
    ("payout on wasted", {"kind": "wasted", "payout": "$5"}), ("reason on passed", {"reason": "because"}),
    ("stars junk", {"kind": "busted", "stars": "lots"}), ("stars too many", {"kind": "busted", "stars": 99}),
    ("stars on passed", {"stars": 3}), ("stars as said", {"kind": "busted", "stars": "5"}),
    ("slow junk", {"kind": "wasted", "slow": "x"}), ("slow NaN", {"kind": "wasted", "slow": float("nan")}),
    ("slow huge", {"kind": "busted", "slow": 50}), ("slow 1 = none", {"kind": "wasted", "slow": 1}),
    ("chip None", {"chip": None}), ("chip junk", {"chip": {"a": 1}}), ("chip in Spanish", {"chip": "Recreación · no es juego real"}),
    ("at_word junk", {"at_word": 7}), ("a still as footage", {"kind": "failed", "bg": still}),
    ("accented passed", {"title": "Misión cumplida", "payout": "25.000 €"}),
    ("Arabic passed", {"title": "المهمة اكتملت"}), ("Arabic failed", {"kind": "failed", "title": "المهمة فشلت", "reason": "وصلت الشرطة أولا"}),
    ("Hebrew busted", {"kind": "busted", "title": "נעצרת", "stars": 2}),
    ("a long German reason", {"kind": "failed", "reason": "Die Polizei hat dich am Hafen erwischt, bevor du entkommen konntest"}),
    ("a long title", {"title": "Mission passed and every one of the heists is done tonight"}),
    ("a long kicker", {"kind": "failed", "kicker": "The whole crew is going down for this one now", "reason": "Too slow"}),
    ("one word too long", {"kind": "failed", "reason": "Donaudampfschifffahrtselektrizitätenhauptbetriebswerkbauunterbeamtengesellschaft"}),
]
ctx = M.Ctx(os.path.join(TMP, "hf"), theme="gta_guide")
t, crashed, empty, outs = 0.0, [], [], {}
for what, kw in CALLS:
    n_el, n_js = len(ctx.els), len(ctx.js)
    out = io.StringIO()
    kw = dict({"bg": clip}, **kw)
    try:
        with contextlib.redirect_stdout(out):
            M.gta_ui_result(ctx, t, 3.05, **kw)
    except Exception as e:                                           # noqa: BLE001
        crashed.append(f"{what}: {type(e).__name__}: {e}")
    if len(ctx.els) == n_el:
        empty.append(what)
    outs[what] = (out.getvalue(), "".join(ctx.els[n_el:]), "".join(ctx.js[n_js:]))
    t += 3.0
ok(not crashed, f"{len(CALLS)} calls with good, odd and junk values: none raised" + (f" ({crashed[:3]})" if crashed else ""))
ok(not empty, "  every one still drew its banner (a bad value falls back)" + (f" - empty: {empty}" if empty else ""))
log = lambda w: outs.get(w, ("", "", ""))[0]                          # noqa: E731
el = lambda w: outs.get(w, ("", "", ""))[1]                           # noqa: E731
ok("kind '42' unknown" in log("kind junk") and "gtu-result-passed" in el("kind junk"), "  a kind it does not know: passed, said")
ok("gtu-result-failed" in el("kind as said") and "gtu-result-busted" in el("kind alias"), "  kinds as said (Mission Failed, arrested) understood")
ok("not a number of stars" in log("stars junk") and "at most 6" in log("stars too many") and el("stars too many").count('class="gtu-result-star ') == 6
   and "for busted only" in log("stars on passed") and el("stars as said").count('class="gtu-result-star ') == 5,
   "  stars: junk = none, at most 6, only on busted, \"5\" = 5 - each said")
ok("for passed only" in log("payout on wasted") and "for failed only" in log("reason on passed") and "not a number" in log("slow junk"),
   "  a payout / reason on the wrong kind left out, a bad slow-down = 2 - said")
ok("gtu_slow_" not in el("slow 1 = none") and "gtu_slow_" in el("wasted, all defaults") and "gtu_slow_" in el("slow huge"),
   "  slow 1 = no slowed copy; the default (2) and a clamped 50 (3) make one")
ok(">MISSION</div>" in el("failed, one title") and ">FAILED<" in el("failed, one title") and "gtu-result-kick" not in el("failed, no kicker"),
   "  failed: \"Mission failed\" as one title = MISSION / FAILED; kicker \"\" = none")
ok('<span class="gtu-result-dsym" style="width:' in el("payout with a word") and ">million<" in el("payout with a word")
   and el("payout a number").count('class="gtu-result-dcol ') == 7, "  the payout as written: a word stays a word, 1500000 = 1,500,000 (7 rolling digits)")
ok(all(HON in el(w) for w in outs if w not in ("chip in Spanish",)) and "RECREACIÓN · NO ES JUEGO REAL" in el("chip in Spanish"),
   "the honesty chip on every banner (the English default, or the planner's words)")
ok('<img class="gtu-result-v gtu-result-base"' in el("a still as footage"), "  a still shot: its picture as an <img>, graded the same")
words_ = lambda w: " ".join(re.sub(r"<[^>]+>", " ", el(w)).split())   # noqa: E731
ok("bevor du entkommen…" in words_("a long German reason") and "konntest" not in words_("a long German reason")
   and " k " not in f" {words_('a long German reason')} " and "its reason is 67 letters (at most 60): cut after a whole word" in log("a long German reason"),
   "  a reason longer than its 60 letters: cut after its last whole word, with '…' - never mid-word ('...bevor du entkommen k') - "
   "and said")
ok("cut after a whole word" in log("a long title") and "…" in el("a long title") and "TONIGHT" not in el("a long title")
   and "its kicker is 45 letters (at most 30): cut after a whole word" in log("a long kicker"),
   "  the title (40 letters) and the kicker (30) the same way, said")
ok("…" in el("one word too long") and "cut after a whole word" in log("one word too long") and not crashed,
   "  one word longer than the whole cap: cut in it with '…' (said), never a crash")
ar = el("Arabic passed")
ok('dir="rtl"' in ar and ar.count('class="gtu-result-l l') == 2 and 'dir="rtl"' in el("Arabic failed") and 'dir="rtl"' in el("Hebrew busted"),
   "an Arabic / Hebrew line reads right to left and moves word by word (its letters join: never split)")
acc = el("accented passed")
m_ = re.search(r'class="gtu-result-line gtu-result-title" style="left:([\d.]+)px;top:[\d.]+px;width:([\d.]+)px;height:[\d.]+px;font-size:(\d+)px">'
               r'(<span class="gtu-result-l.*?)</div>', acc)
if m_:
    gl = [g for g in re.findall(r'<span class="gtu-result-l l\d+">([^<]+)</span>', m_.group(4))]
    wpx = sum(U.text_w(g, int(m_.group(3)), U.BANNER, 900) for g in gl) + 0.02 * int(m_.group(3)) * len(gl) + \
        m_.group(4).count("gtu-result-sp") * U.text_w(" ", int(m_.group(3)), U.BANNER, 900)
    ok("MISIÓN" in "".join(gl[:6]) and wpx <= 1440 + 24 and int(m_.group(3)) >= 60,
       f"an accented line keeps its accents and fits its box ({wpx:.0f} px of 1440 at {m_.group(3)} px)")
else:
    ok(False, "an accented line: its title line not found")
n0 = len(ctx.els)
miss = io.StringIO()
with contextlib.redirect_stdout(miss):
    M.gta_ui_result(ctx, t, 3.0)
    M.gta_ui_result(ctx, t, 3.0, kind="wasted", bg=os.path.join(TMP, "nope.mp4"))
    M.gta_ui_result(ctx, t, 1.0, kind="passed", bg=clip)
ok(len(ctx.els) == n0 and miss.getvalue().count("nothing drawn") == 3 and "never as a card" in miss.getvalue(),
   "no footage under it / a missing file / a 1 s shot: nothing drawn, and it says why (never a static text card)")
alljs = "\n".join(ctx.js)
tweens_ok(alljs, "every call")
clean("".join(ctx.els) + alljs + R.CSS, "every call + its CSS")
shutil.rmtree(TMP, ignore_errors=True)

# ====================================================================================== 4. a real page (16:9)
print("4. a real page (hf_build, 16:9):")
from studio import hf_build                                           # noqa: E402
SLUG = "_gta_ui_result_test"
hd = os.path.join(ROOT, "projects", SLUG)


def tags(pg):
    return [(float(a), float(d), "left" in sty) for a, d, sty in
            re.findall(r'data-start="([\d.]+)" data-duration="([\d.]+)"[^>]*><div class="rcp-gt[^"]*" style="([^"]*)"', pg)]


try:
    shutil.rmtree(hd, ignore_errors=True)
    os.makedirs(os.path.join(hd, "media"))
    ff("-f", "lavfi", "-t", "28.4", "-i", "anullsrc=r=48000:cl=mono", os.path.join(hd, "voice.wav"))
    for i in range(1, 9):
        ff("-f", "lavfi", "-t", "6", "-i", "testsrc2=s=1920x1080:r=30", "-vf", f"hue=h={i * 40}", "-c:v", "libx264", "-preset",
           "ultrafast", "-pix_fmt", "yuv420p", os.path.join(hd, "media", f"shot_{i}.mp4"))
    WD = [("boom", 1.2), ("you", 8.6), ("walk", 8.8), ("away", 9.0), ("with", 9.2), ("$25,000", 9.4), ("then", 13.4), ("mission", 13.9),
          ("failed", 14.3), ("you", 17.2), ("are", 17.4), ("wasted", 17.6), ("busted", 21.0), ("five", 21.4), ("stars", 21.7), ("done", 25.0)]
    json.dump({"duration": 28.0, "audio": os.path.join(hd, "voice.wav"), "words": [{"w": w, "s": s, "e": s + 0.25} for w, s in WD]},
              open(os.path.join(hd, "words.json"), "w", encoding="utf-8"))
    TPL = {1: {"type": "gta_ui_result", "kind": "wasted", "at_word": "boom"},
           3: {"type": "gta_ui_result", "kind": "passed", "payout": "$25,000"},
           5: {"type": "gta_ui_result", "kind": "failed", "reason": "The police were waiting", "at_word": "failed"},
           6: {"type": "gta_ui_result", "kind": "wasted", "at_word": "wasted"},
           7: {"type": "gta_ui_result", "kind": "busted", "stars": 5}}
    SH = [{"id": i, "start": a} for i, a in zip(range(1, 9), (0.0, 3.5, 7.5, 11.0, 13.0, 16.5, 20.0, 24.0))]
    for s_ in SH:
        s_.update(kind="video", queries=["x"], must_show="x", overlays=[])
        if s_["id"] in TPL:
            s_["template"] = TPL[s_["id"]]
    json.dump({"subject": "GTA 6 results", "motion": True, "theme": "gta_guide", "style": "gta_guide", "cuts_only": True, "burns": 0,
               "wipes": 0, "glitch": False, "icons": False, "money_rain": False, "captions": False, "shots": SH},
              open(os.path.join(hd, "plan.json"), "w", encoding="utf-8"))
    SIX = {"platform": "youtube", "kind": "video", "from": 0, "to": 6, "channel": "Rockstar Games",
           "title": "Grand Theft Auto VI Trailer 2", "query": "GTA 6 trailer 2"}
    FIVE = dict(SIX, title="Grand Theft Auto V: The Official Trailer", query="Grand Theft Auto V official trailer")
    json.dump({str(i): dict(FIVE if i == 6 else SIX, file=f"media/shot_{i}.mp4") for i in range(1, 9)},
              open(os.path.join(hd, "sources.json"), "w", encoding="utf-8"))
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        hf_build.build(SLUG)
    lg = out.getvalue()
    pg = open(os.path.join(hd, "hf", "index.html"), encoding="utf-8").read()
    js = "\n".join(re.findall(r"<script>([\s\S]*?)</script>", pg))
    clips = {k: (eid, float(a), float(d)) for eid, k, a, d in
             re.findall(r'id="(gtur\d+)" class="clip tpl gtu-result gtu-result-(\w+)" data-start="([\d.]+)" data-duration="([\d.]+)"', pg)}
    ok("WASTED at 1.20 s of the video - nothing drawn: never in the first 7 s" in lg and len(re.findall(r'class="clip tpl gtu-result ', pg)) == 4,
       "WASTED on 'boom' at 1.2 s: refused in the video's first 7 s (said); the other 4 results drawn")
    ok("WARNING" not in lg and "stays on through" not in lg, "  no WARNING, no hold (nothing stays on over the next shot)")
    ok(pg.count(HON) == 4, f"  the honesty chip on each of the 4 ({pg.count(HON)})")
    # passed (shot 3, 7.5-11.0): on the cut, its payout lands ON '$25,000' (9.40 s)
    ep, a_, d_ = clips.get("passed", ("?", 0, 0))
    rolls = [(float(r_), float(du)) for r_, du in re.findall(re.escape(f"#{ep} .gtu-result-dcol.c") +
                                                            r'\d \.gtu-result-dstrip",\{y:0\},\{y:-?[\d.]+,duration:([\d.]+),ease:"power2\.out"\},([\d.]+)\)', js)]
    rolls = [(r_, du) for du, r_ in rolls]
    ok((a_, d_) == (7.5, 3.55) and len(rolls) == 5 and all(abs(r_ + du - 9.4) < 0.002 for r_, du in rolls)
       and f'tl.set("#{ep} .gtu-result-payk",{{scale:1.07}},9.400);' in js,
       f"passed: on its cut (7.50 s), its 5 digit columns roll together and land ON '$25,000' (9.40 s) with the punch {rolls[:1]}")
    ok(f'tl.fromTo("#{ep} .gtu-result-base",{{filter:"grayscale(0) contrast(1) brightness(1)"}}' in js and f'#{ep} .gtu-result-col"' in js,
       "  the held shot greys on the hit, the sweep's mask paints the colour back on a colour copy")
    vt = re.search(r'<video id="' + ep + r'v\d+" class="clip gtu-result-v gtu-result-base" data-start="7.500" data-duration="3.500" '
                   r'data-track-index="6" data-media-start="([\d.]+)"[^>]*src="media/mm\d+_shot_3\.mp4"', pg)
    ok(vt is not None and abs(float(vt.group(1)) - 0.72) < 0.002,
       f"  its copy of the shot plays the frame the shot shows (0.72 s of the file at its cut: 0.3 + the 0.42 s lead) and ends ON the cut "
       f"({vt.group(1) if vt else '?'})")
    ok(f'tl.set("#{ep}",{{opacity:0}},11.000);' in js, "  everything off ON its cut (11.00 s): nothing over the next plain shot")
    # failed (shot 5, 13.0-16.5): moved onto its at_word 'failed' (14.3 s) - the template starts 0.25 s before it (tplsync)
    ef, a_, d_ = clips.get("failed", ("?", 0, 0))
    ok(abs(a_ - 14.05) < 0.002 and f'tl.set("#{ef} .gtu-result-hero",{{opacity:1}},14.300);' in js
       and f'tl.set("#{ef} .gtu-result-foot",{{filter:"url(#{ef}g)"}},14.300);' in js,
       f"failed: FAILED slams and the world drains ON 'failed' (14.30 s; the template from {a_:.2f} s)")
    ok(f'tl.fromTo("#{ef} .gtu-result-kick",{{opacity:0,filter:"blur(12px)",letterSpacing:"0.86em",textIndent:"0.86em"}},'
       f'{{opacity:1,filter:"blur(0px)",letterSpacing:"0.5em",textIndent:"0.5em",duration:0.6,ease:"expo.out"}},14.050);' in js
       and f'tl.fromTo("#{ef} .gtu-result-rw.w0",{{opacity:0,y:' in js
       and all(f'>{w}</span>' in pg for w in ("The", "police", "were", "waiting")),
       "  its kicker tracks in before the hit, the reason as said rises word by word under it")
    mv = re.search(r'<video id="' + ef + r'v1" [^>]*data-start="14.050"[^>]*data-media-start="([\d.]+)"', pg)
    ok(mv is not None and abs(float(mv.group(1)) - 1.77) < 0.002,
       f"  its copy of the shot carries on from the frame the shot shows at 14.05 s (file 1.77 s) ({mv.group(1) if mv else '?'})")
    ok(f'#{ef} .gtu-result-mono",{{attr:{{values:"' in js and "0 0 0 0 0  7 -7 -1.5 0 -2.6" in pg,
       "  the mono grade is an feColorMatrix tweened on the timeline, bright red kept by its key")
    # wasted (shot 6, 16.5-20.0): ON 'wasted' (17.6 s) - the slowed copy from the frame the shot shows there
    ew, a_, d_ = clips.get("wasted", ("?", 0, 0))
    ok(abs(a_ - 17.35) < 0.002 and f'tl.set("#{ew} .gtu-result-slam",{{opacity:0.55}},17.600);' in js
       and f'tl.set("#{ew} .gtu-result-bt,#{ew} .gtu-result-bb",{{scaleY:' in js,
       "wasted: the word slams and the letterbox cuts in ON 'wasted' (17.60 s)")
    sv = re.search(r'<video id="' + ew + r'v\d+" class="clip gtu-result-v gtu-result-base" data-start="17.600" data-duration="2.400" '
                   r'data-track-index="6" data-media-start="0.000"[^>]*src="media/(gtu_slow_\w+\.mp4)"', pg)
    sp = os.path.join(hd, "hf", "media", sv.group(1)) if sv else ""
    info = probe(sp) if sv and os.path.isfile(sp) else None
    ok(info is not None and info[:3] == (1920, 1080, "30/1") and 2.45 <= info[3] <= 2.6,
       f"  the slowed copy of the shot, made before the page: 1920x1080 at 30 fps, {info[3] if info else 0:.2f} s for its 2.4 s on screen")
    if info:
        s6 = os.path.join(hd, "hf", "media", "s6.mp4")              # (the page's own clip of shot 6: it plays from 0.3 s at 16.08 s)
        f0, at = gray(sp, 0.0), 0.3 + 17.6 - (16.5 - 0.42)
        near = {round(dt, 2): diff(f0, gray(s6, at + dt)) for dt in (-0.42, -0.2, -0.1, 0.0, 0.1, 0.2)}
        ok(near[0.0] < 1 and min(near, key=near.get) == 0.0,
           f"  it starts on the very frame the shot shows at the hit (the page's clip at {at:.2f} s: mean diff {near[0.0]:.2f}, the best "
           f"match - {near[-0.42]:.2f} without the clip's 0.42 s lead)")
    ok(f'#{ew} .gtu-result-fn",{{attr:{{tableValues:"' in js and f'#{ew} .gtu-result-sat",{{attr:{{values:"1"}}}}' in js,
       "  the tone curve (an feComponentTransfer) and the drain to mono tweened ON the hit")
    tg = {round(a, 2): left for a, d, left in tags(pg)}
    ok(tg.get(16.5) is False and len(tg) == 1, f"  its GTA 5 shot keeps its game tag top-right (the banner leaves that corner): {tg}")
    # busted (shot 7, 20.0-24.0): on the cut, its slam ON its own word 'busted' (21.0 s), the 5 stars after it
    eb_, a_, d_ = clips.get("busted", ("?", 0, 0))
    ok((a_, d_) == (20.0, 4.05) and f'tl.set("#{eb_} .gtu-result-slam",{{opacity:0.55}},21.000);' in js
       and f'tl.fromTo("#{eb_} .gtu-result-star.s0",{{opacity:0,scale:0.6}},{{opacity:1,scale:1,duration:0.45,ease:"back.out(2)"}},21.300);' in js
       and pg.count('class="gtu-result-star ') == 5,
       "busted: on its cut, the slam ON its own word 'busted' (21.00 s), the 5 stars the line says pop after it")
    ok(f'tl.set("#{eb_}",{{opacity:0}},24.000);' in js and f'tl.set("#{ew}",{{opacity:0}},20.000);' in js,
       "  each off ON its cut (20.00 s, 24.00 s): the letterbox shuts to a sliver there, never over the next shot")
    ok(all(float(a) + float(d) <= cut + 0.002 for eid_, cut in ((ep, 11.0), (ef, 16.5), (ew, 20.0), (eb_, 24.0))
           for a, d in re.findall(r'<video id="' + eid_ + r'v\d+"[^>]*data-start="([\d.]+)" data-duration="([\d.]+)"', pg)),
       "  every copy of the footage ends ON its cut (no clip on the next shot's tracks)")
    mine = "".join(c for c in re.findall(r"tl\.[a-zA-Z]+\([^;]*;", js) if "#gtur" in c)
    tweens_ok(mine, "the page's result tweens")
    clean("\n".join(ln for ln in pg.splitlines() if 'class="clip tpl gtu-result' in ln) + mine, "the page's results")
    ok(js_ok(js) is not False, "the page's whole timeline parses (node)")
    ok(pg.count(".gtu-result-band{") == 1 and pg.count("@font-face{font-family:'GTUX'") == 2,
       "  our sheet on the page once (borrowed in the host's accent), Archivo Expanded's two weights")
except Exception as e:                                               # noqa: BLE001
    import traceback
    traceback.print_exc()
    ok(False, f"the page builds: {type(e).__name__}: {e}")
finally:
    shutil.rmtree(hd, ignore_errors=True)

# ====================================================================================== 5. a real Short (9:16)
print("5. a real Short (studio.shorts.Builder, 9:16):")
from studio import shorts as SHS, shortstyles as SS, clipper as CL     # noqa: E402
SLUG_S = "_gta_ui_result_test_s"
P = lambda *a: os.path.join(ROOT, "projects", SLUG_S, *a)               # noqa: E731
had = "result" in SS.DEVICES
try:
    shutil.rmtree(P(), ignore_errors=True)
    os.makedirs(P("pool"))
    for i, hue in enumerate((0, 120, 240)):
        ff("-f", "lavfi", "-t", "12", "-i", "testsrc2=s=1080x1920:r=30", "-vf", f"hue=h={hue}", "-c:v", "libx264", "-preset", "ultrafast",
           "-pix_fmt", "yuv420p", P("pool", f"c{i}.mp4"))
    devs = [{"type": "result", "t": 1.0, "kind": "wasted"},
            {"type": "result", "at": "done", "kind": "passed", "payout": "$25,000", "payout_at": "25,000"},
            {"type": "result", "at": "wasted", "kind": "wasted", "smooth": "blend"},
            {"type": "result", "at": "busted", "kind": "busted", "stars": 3, "smooth": "blend"}]
    words = [{"w": "done", "s": 8.2, "e": 8.5}, {"w": "25,000", "s": 10.0, "e": 10.4}, {"w": "wasted", "s": 13.6, "e": 13.9},
             {"w": "busted", "s": 18.4, "e": 18.7}]
    cfg = SHS.merged_cfg({"format": "fact", "shots": [], "devices": devs, "sfx": False})
    shots = [{"src": "pool/c0.mp4", "in": 0.0, "t": 0.0, "dur": 8.0, "fit": "cover"},
             {"src": "pool/c1.mp4", "in": 1.0, "t": 8.0, "dur": 5.0, "fit": "cover"},
             {"src": "pool/c2.mp4", "in": 2.0, "t": 13.0, "dur": 4.6, "fit": "cover"},
             {"src": "pool/c0.mp4", "in": 3.0, "t": 17.6, "dur": 4.4, "fit": "cover"}]
    B = SHS.Builder(SLUG_S, cfg, words, 22.0)
    os.makedirs(B.mdir, exist_ok=True)
    B.shots = shots
    with contextlib.redirect_stdout(io.StringIO()):
        rels = [B.place(s_, k, f"s{k:02d}") for k, s_ in enumerate(shots)]
    for k, s_ in enumerate(shots):
        B.video(f"w{k}", rels[k], s_["t"], s_["dur"], 3 if k % 2 == 0 else 5)
    SS.DEVICES["result"] = R.short_result                             # (the integrator registers it; here for this test only)
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        for d in devs:                                                # exactly the way studio.shorts.build calls a device
            d = dict(d, t=SHS.when(d.get("at", d.get("t")), words, 0.0), dur=1.5)
            SS.DEVICES[d["type"]](B, **{k: v for k, v in d.items() if k not in ("type", "at", "cross", "until")})
    lg = out.getvalue()
    CL.page(B.hf, {"faces": SS.FACES, "css": ""}, 1080, 1920, 22.0, B.els, B.js)
    pg = open(os.path.join(B.hf, "index.html"), encoding="utf-8").read()
    js = "\n".join(B.js)
    divs = {k: (eid, float(a), float(d)) for eid, k, a, d in
            re.findall(r'id="(gtur\d+)" class="clip gtu-result gtu-result-(\w+)" data-start="([\d.]+)" data-duration="([\d.]+)"', pg)}
    ok("WASTED at 1.00 s - nothing drawn: never in the first 7 s" in lg and len(divs) == 3,
       "WASTED at 1 s: refused in the first 7 s (said); the other 3 drawn")
    ep, a_, d_ = divs.get("passed", ("?", 0, 0))
    ok((a_, round(a_ + d_, 2)) == (8.2, 13.05) and f'tl.set("#{ep} .gtu-result-payk",{{scale:1.07}},10.000);' in js,
       "passed ON 'done' (8.20 s) until its shot's cut (13.00 s - not the build's 1.5 s default); its payout lands ON '25,000' (10.00 s)")
    ew, a_, d_ = divs.get("wasted", ("?", 0, 0))
    rp = re.search(r'<video id="' + ew + r'v\d+" class="clip gtu-result-v gtu-result-base" data-start="13.600" data-duration="4.000"[^>]*'
                   r'src="(media/rp_\w+\.mp4)"', pg)
    info = probe(os.path.join(B.hf, rp.group(1))) if rp else None
    ok(rp is not None and info is not None and info[:2] == (1080, 1920) and info[3] >= 3.95,
       f"wasted ON 'wasted' (13.60 s): the replay device's slow pass of the shot under it, 1080x1920, {info[3] if info else 0:.2f} s")
    ok(f'tl.set("#{ew}",{{opacity:0}},17.600);' in js and (a_, round(a_ + d_, 2)) == (13.6, 17.65),
       "  it lands on its shot's cut (17.60 s), off ON the cut")
    eb_, a_, d_ = divs.get("busted", ("?", 0, 0))
    ok(pg.count('class="gtu-result-star ') == 3 and f'tl.set("#{eb_} .gtu-result-slam",{{opacity:0.55}},18.400);' in js,
       "busted ON 'busted' (18.40 s), its 3 stars")
    ok([(round(a, 2), round(b, 2)) for a, b in B.caps_off] == [(8.2, 13.0), (13.6, 17.6), (18.4, 22.0)]
       and {8.2, 13.6, 18.4} <= set(getattr(B, "fx_marks", [])),
       "  captions hidden while each shows; its hits are planned picture jumps for the Short's qc")
    ok(pg.count("<style>/* gta_ui_result: ported from gta-components ") == 1 and pg.count("@font-face{font-family:'GTUX'") == 2
       and pg.count(".gtu-result-band{") == 1 and all(os.path.isfile(os.path.join(B.hf, "fonts", f)) for _n, f, _w in U.FACES),
       "  our sheet + fonts on the Short's page once (its header line first), the font files beside it")
    ok(pg.count(HON) == 3 and "#FF2E93" in pg, "  the honesty chip on each, the accent (the Short's own, else the GTA UI pink)")
    tweens_ok(js, "the Short's timeline")
    clean("".join(e for e in B.els if "gtu-result" in e) + js, "the Short's results")
except Exception as e:                                               # noqa: BLE001
    import traceback
    traceback.print_exc()
    ok(False, f"the Short builds: {type(e).__name__}: {e}")
finally:
    if not had:
        SS.DEVICES.pop("result", None)
    shutil.rmtree(P(), ignore_errors=True)

print("  the demo reel's turn (motion_gtaui.demo):")


class _NoPack:
    """a Reel on a PC without Rockstar's official pack (its _pack stops, as motion_gtaui.Reel's does)"""
    ctx = None

    def __init__(self):
        self.calls = []

    def _pack(self, video):
        raise SystemExit(f"[gtaui] the demo shows Rockstar's official GTA 6 footage only and {video}.mp4 is not on this PC")

    def call(self, *a, **k):
        self.calls.append(a)


nr, out = _NoPack(), io.StringIO()
with contextlib.redirect_stdout(out):
    R.demo(nr)
ok(callable(getattr(R, "demo", None)) and not nr.calls and "its demo turn is left out" in out.getvalue(),
   "demo(D) is its turn in the GTA UI reel; without the official pack it leaves itself out and says so (never other footage)")
dsrc = inspect.getsource(R.demo)
ok(all(v in dsrc for v in ('"trailer1"', '"launch"', '"trailer2"')) and "pool" not in dsrc and "sample" not in dsrc.lower(),
   "  its takes come from the official pack's videos only (trailer1 / launch / trailer2)")

# ====================================================================================== 6. nothing of theirs
print("6. nothing of theirs:")
src = open(R.__file__, encoding="utf-8").read()


def blob(p):
    data = open(p, "rb").read()
    return hashlib.sha1(b"blob %d\0" % len(data) + data).hexdigest()


here = [os.path.join(d, f) for d, _s, fs in os.walk(os.path.join(ROOT, "studio", "gtaui")) for f in fs if "__pycache__" not in d]
ok(all(f.endswith(".py") for f in here) and not {blob(p) for p in here} & THEIR_MEDIA,
   "studio/gtaui holds only our .py files - none of their media/ blobs (glyph meshes, ramp script)")
code = re.sub(r'"""[\s\S]*?"""', "", src)                            # (its docstrings name what it replaced: "instead of look.js")
gone = [w for w in ("glyphs.js", "gen-ramp", "bake-slow", "slowflow", "paintout", "lights.py", "assets/shots", "party-bw", "bridge-ramp",
                    "w0-s119", "b1-s014", "avatar.jpg", "everestchris6", "everestchris.com", "Time of death", "cops got there first",
                    "Pricedown", "Franklin", "Lamar", "Lester", "Trevor", "Los Santos", "San Andreas", "Chiliad", "Blaine", "#F84FA4",
                    "#FE8E4E", "#FEB747") if w.lower() in src.lower()]
gone += [w for w in ("look.js", "Look.", "KitMotion", "motion.js", "three@", "THREE.", "WebGL", "requestAnimationFrame") if w in code]
ok(not gone, "the module names none of their files, kits or sample words, no GTA V name, not the GTA VI logo's sunset"
   + (f" (found {gone})" if gone else ""))

print(f"\n{N['ok']} ok, {N['bad']} failed")
sys.exit(1 if N["bad"] else 0)
