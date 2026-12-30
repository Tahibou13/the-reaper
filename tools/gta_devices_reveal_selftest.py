"""Reveal Radar's two new devices (2026-11-08, from the study of 6 winning GTA 6 videos - research/gta_anim_study_1108 #4 and #8 on
the owner's PC): gta_reveal_cards (2-4 picture cards in a row, one landing per noun, every card tagged; a pair = then | now; on the
previous clip blurred) and gta_reveal_recreate (the WHAT / HOW / grade chips, bubbles on their words and a game-style toast over a
recreation clip - never over real footage). The checks: the params (exactly the spec's, every bad optional value falls back, a
missing / bad required one draws nothing and says why), the planner text (each listed once, str.format() survives), real small pages
built by hf_build in a scratch project (projects/_gta_dev_reveal_test, removed at the end): the words, the hold over the next shot,
the dock, the game tags, a render part, the old templates untouched.
   python tools/gta_devices_reveal_selftest.py"""
import ast, contextlib, inspect, io, json, os, re, shutil, subprocess, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
os.chdir(ROOT)
N = {"ok": 0, "bad": 0}


def ok(cond, what):
    N["ok" if cond else "bad"] += 1
    print(("  ok   " if cond else "  FAIL ") + what)


from studio import styles as S, plan_gemini as PG                  # noqa: E402
from studio import motion as M, gtakit as K, hf_build                # noqa: E402

T = sys.modules[M.gta_reveal_cards.__module__]
SLUG = "_gta_dev_reveal_test"
HD = os.path.join(ROOT, "projects", SLUG)


def sig(fn):
    return [(k, None if p.default is p.empty else p.default) for k, p in inspect.signature(fn).parameters.items()]


def quiet(fn, *a, **kw):
    """fn's return value and what it printed"""
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        r = fn(*a, **kw)
    return r, out.getvalue()


def jsok(page):
    """the page's timeline script compiles (node), as app.reaper preview checks it"""
    scripts = re.findall(r"<script>([\s\S]*?)</script>", page)
    r = subprocess.run(["node", "-e", "const s=JSON.parse(require('fs').readFileSync(0,'utf8'));for(const x of s){new Function(x)}"],
                       input=json.dumps(scripts), capture_output=True, text=True)
    return bool(scripts) and r.returncode == 0


def ff(*a):
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", *a], check=True)


print("the two templates, their params and the planner text:")
ok(sig(M.gta_reveal_cards) == [("ctx", None), ("t0", None), ("dur", None), ("cards", None), ("layout", "row"), ("stagger", True),
                               ("push", 1.5), ("dock", False), ("bed", "prev"), ("hold", 0)],
   "gta_reveal_cards(ctx, t0, dur, cards, layout='row', stagger=True, push=1.5, dock=False, bed='prev', hold=0) - cards required, "
   "hold off by default (an old plan's call is unchanged)")
ok(sig(M.gta_reveal_recreate) == [("ctx", None), ("t0", None), ("dur", None), ("what", None), ("how", "RECREATION · NOT REAL GAMEPLAY"),
                                  ("grade", "confirmed"), ("bubbles", ()), ("toast", None), ("src", None)],
   "gta_reveal_recreate(ctx, t0, dur, what, how=..., grade='confirmed', bubbles=(), toast=None, src=None) - what required")
ok(M.gta_reveal_cards.hold_after == 0.55 and M.gta_reveal_cards.hold_max == 9.0, "cards held: out 0.55 + 0.15 s after the cut, at most 9 s")
ok(T.gta_reveal_cards in T.TEMPLATES and T.gta_reveal_recreate in T.TEMPLATES and M.gta_reveal_cards is T.gta_reveal_cards,
   "both in the pack's TEMPLATES, registered for plans")
st = S.get("gta_reveal")
pl = (st or {}).get("planner", "")
ok(pl.count('"type":"gta_reveal_cards"') == 1 and pl.count('"type":"gta_reveal_recreate"') == 1, "the planner text lists each once")
ok("Picture-card row" in st["templates"] and "Described-moment recreation" in st["templates"], "the catalog card names both")
try:
    fmt = PG._braces(pl).format()
    ok('{"type":"gta_reveal_cards"' in fmt and '{"type":"gta_reveal_recreate"' in fmt, "the planner text survives str.format() "
                                                                                     "(the planner sees the JSON with single braces)")
except (KeyError, IndexError, ValueError) as e:
    ok(False, f"the planner text breaks str.format(): {e}")
ok(all(PG._style_tpl(st, n) for n in ("gta_reveal_cards", "gta_reveal_recreate")), "the planner may use them (_style_tpl)")
ok(all(w in pl for w in ("What If Vector", '"theme":"whatif"', "studio.stickman render", '"platform":"template"', "never a leak",
                         "Max one every ~30 s", "max 2 per video")),
   "the planner text says how to make the recreation clip and the max-per-video rules")
ok(K.frame_of("gta_reveal_cards")["kind"] == K.CARD and K.frame_of("gta_reveal_recreate")["kind"] == K.CARD,
   "both are full-screen cards for the game tag layer (their own tags / chips label them)")

shutil.rmtree(HD, ignore_errors=True)
try:
    os.makedirs(os.path.join(HD, "media"))
    os.makedirs(os.path.join(HD, "pool"))
    from PIL import Image
    for name, size, col in (("pic_a.jpg", (1920, 1080), (40, 120, 200)), ("pic_b.jpg", (1440, 1080), (220, 140, 40)),
                            ("pic_tall.jpg", (1080, 1440), (90, 180, 90))):
        Image.new("RGB", size, col).save(os.path.join(HD, "pool" if name != "pic_a.jpg" else "media", name), quality=88)
    for i in (1, 3, 5, 6):
        ff("-f", "lavfi", "-t", "8", "-i", "testsrc2=s=1920x1080:r=30", "-vf", f"hue=h={i * 50}", "-c:v", "libx264", "-preset", "ultrafast",
           "-pix_fmt", "yuv420p", os.path.join(HD, "media", f"shot_{i}.mp4"))
    ff("-f", "lavfi", "-t", "7", "-i", "testsrc=s=1920x1080:r=30", "-c:v", "libx264", "-preset", "ultrafast", "-pix_fmt", "yuv420p",
       os.path.join(HD, "media", "rec_1.mp4"))
    ff("-f", "lavfi", "-t", "20", "-i", "anullsrc=r=48000:cl=mono", os.path.join(HD, "voice.wav"))
    PA, PB, PT = os.path.join(HD, "media", "pic_a.jpg"), os.path.join(HD, "pool", "pic_b.jpg"), os.path.join(HD, "pool", "pic_tall.jpg")
    V1, REC = os.path.join(HD, "media", "shot_1.mp4"), os.path.join(HD, "media", "rec_1.mp4")

    # ---------------------------------------------------------------------------------------- direct calls on a scratch page
    print("gta_reveal_cards - direct calls (a page with no plan: the demo / the planner's dry run):")
    hfd = os.path.join(HD, "hf_direct")

    def call(fn, *a, **kw):
        cx = M.Ctx(hfd, theme="gta_reveal")
        K.begin(cx)
        _, log = quiet(fn, cx, *a, **kw)
        return cx, log, "".join(cx.els), "".join(cx.js)

    good = [[PA, "GTA 5 · 2013", "five"], [PB, "GTA 6 · TRAILER 2", "six"], [PT, "FAN PROJECT · STATE OF LEONIDA · NOT ROCKSTAR", "fan"]]
    cx, log, el, js = call(M.gta_reveal_cards, 1.0, 4.05, good)
    ok(el.count('class="grv-card c') == 3 and "GTA 5" in el and "TRAILER 2" in el and cx._gk_frame is None and not log.strip(),
       "3 valid cards: 3 framed cards with their tags, nothing printed, no frame declared (the table's CARD)")
    tops = [int(y) for y in re.findall(r'class="grv-card c\d" style="left:\d+px;top:(-?\d+)px', el)]
    hs = [int(y) for y in re.findall(r'class="grv-card c\d" style="left:\d+px;top:-?\d+px;width:\d+px;height:(\d+)px', el)]
    ok(len(set(round(t + h / 2) for t, h in zip(tops, hs))) == 3, "  stagger (default): the cards' centres are offset (low, high, middle)")
    ok('class="grv-ctag two"' in el and "STATE OF LEONIDA" in el, "  a tag too long for its card: NAME on a line, the detail under it")
    ok(re.search(r'tl\.fromTo\("#grc\d+ \.c0",\{opacity:0,scale:\.96\},\{opacity:1,scale:1,duration:\.1,ease:"power2\.out"\},1\.020\)', js)
       is not None, "  card 1 fades + scales in on the cut (0.1 s)")
    ok(re.search(r'tl\.to\("#grc\d+ \.grv-cout",\{opacity:0,scale:\.98,x:-14,duration:\.1,ease:"power1\.in"\},4\.800\)', js) is not None
       and re.search(r'tl\.set\("#grc\d+",\{opacity:0\},5\.000\)', js) is not None,
       "  not held: the row leaves together 0.2 s before the cut (fade + 2 % shrink + drift), off at the cut")
    ok('class="grv-cbed still"' in el, "  no plan, no bed clip: the first picture blurred as the backdrop")
    for bad, what in (([], "an empty list"), ("junk", "a string"), (None, "None"), (5, "a number"),
                      ([[PA, "", "a"], [PB, "TAG", "b"]], "one card without a tag"), ([[PA, "TAG", "a"], ["media:999", "TAG 2", "b"]], "a missing picture"),
                      ([[PA, "TAG", "a"], [os.path.join(HD, "nope.jpg"), "TAG 2", "b"]], "a path that is not there")):
        cx, log, el, js = call(M.gta_reveal_cards, 1.0, 4.05, bad)
        ok(not cx.els and "nothing drawn" in log and (cx._gk_frame or {}).get("kind") == K.OVER,
           f"  cards = {what}: says why, draws nothing, declares the shot plain footage (its game tag stays)")
    cx, log, el, js = call(M.gta_reveal_cards, 1.0, 4.05, good + [[PA, "FIVE", "e"], [PB, "SIX", "f"]])
    ok(el.count('class="grv-card c') == 4 and "the first 4 kept" in log, "  5 cards: the first 4, and it says so")
    cx, log, el, js = call(M.gta_reveal_cards, 1.0, 4.05, good, layout="pair")
    ok(el.count('class="grv-card c') == 2 and 'class="grv-ctag then"' in el and el.count("grv-ctag then") == 1 and "first 2 kept" in log,
       "  layout pair: 2 cards (then | now), the then tag in ink")
    ptops = [(int(t), int(h)) for t, h in re.findall(r'class="grv-card c\d" style="left:\d+px;top:(-?\d+)px;width:\d+px;height:(\d+)px', el)]
    ok(len(set(ptops)) == 1, f"  a pair shares one height and line (no stagger): {ptops}")
    cx, log, el, js = call(M.gta_reveal_cards, 1.0, 4.05, good, layout="grid", stagger="no", push="fast", dock="yes", bed="media:999")
    tops = [int(y) for y in re.findall(r'class="grv-card c\d" style="left:\d+px;top:(-?\d+)px', el)]
    hs = [int(y) for y in re.findall(r'class="grv-card c\d" style="left:\d+px;top:-?\d+px;width:\d+px;height:(\d+)px', el)]
    ok(el.count('class="grv-card c') == 3 and "layout 'grid' unknown" in log and "bed 'media:999' not found" in log
       and max(t + h / 2 for t, h in zip(tops, hs)) - min(t + h / 2 for t, h in zip(tops, hs)) <= 1,
       "  bad layout -> row, bad bed -> the previous clip (none: the picture), stagger 'no' -> one line, all said")
    pm = re.search(r'\.grv-cpush",\{scale:1\},\{scale:([\d.]+),duration:4\.05,ease:"none"\}', js)
    ok(pm and 1.0 < float(pm.group(1)) <= 1.0608,
       f"  push 'fast' -> 1.5 % a second (at most 6.08 % in 4.05 s; less when a card would leave the frame: {pm and pm.group(1)})")
    ok(re.search(r'tl\.to\("#grc\d+ \.grv-cdock",\{scale:0\.5,', js) is not None, "  dock 'yes': the row shrinks into the bottom-left corner")
    cx, log, el, js = call(M.gta_reveal_cards, 1.0, 4.05, good, push=99)
    ok(re.search(r'\.grv-cpush",\{scale:1\},\{scale:1\.(\d+)', js) and float("1." + re.search(r'\.grv-cpush",\{scale:1\},\{scale:1\.(\d+)', js).group(1)) <= 1.243,
       "  push 99 -> at most 6 % a second, and never a card off the frame")
    cx, log, el, js = call(M.gta_reveal_cards, 1.0, 4.05, [[V1, "GTA 6 · TRAILER 1", "a"], [PA, "GTA 5 · 2013", "b"]], bed="none")
    ok('data-hold="keep"' in el and 'class="grv-cbed"><video' in el,
       "  a clip as a card plays (data-hold keep: it may float); bed none + a clip card = that clip blurred")
    h = K.Hold.demo(1.0, [5.0], limit=7.0, after=0.55)
    cx, log, el, js = call(M.gta_reveal_cards, 1.0, h.dur, good, dock=True, bed=V1, hold=h)
    ok(re.search(r'<video id="grcb\d+" class="clip" data-start="1\.000" data-duration="4\.000"', el) is not None
       and re.search(r'tl\.set\("#grc\d+ \.grv-cbed,#grc\d+ \.grv-cvig",\{opacity:0\},5\.000\)', js) is not None,
       "  held (a Hold): the blurred bed + its shade end exactly at the cut (h.foot + until_cut)")
    ok(re.search(r'tl\.to\("#grc\d+ \.grv-cdock",\{scale:0\.5,x:[\d.-]+,y:[\d.-]+,duration:0\.51,ease:"power2\.inOut"\},5\.020\)', js) is not None
       and re.search(r'tl\.to\("#grc\d+",\{opacity:0,duration:0\.15,ease:"power1\.in"\},5\.550\)', js) is not None,
       "  held + dock: it docks on the next cut (5.02-5.53 s), fades 0.15 s from 5.55 s (out 0.7 s after the cut)")
    m = re.search(r'\.grv-cdock",\{scale:0\.5,x:([\d.-]+),y:([\d.-]+)', js)
    ok(m and 0 < float(m.group(1)) < 200 and 0 < float(m.group(2)) < 1080, f"  the docked row lands bottom-left (x {m and m.group(1)}, y {m and m.group(2)})")

    print("gta_reveal_recreate - direct calls:")
    cx, log, el, js = call(M.gta_reveal_recreate, 2.0, 6.05, "As described by Rockstar", grade="reported",
                           bubbles=[["", "Hey!", 40, 50], ["", "Bonk", 0.5, 0.3, "burst"], ["", "Attention please", 300, 400, "radio"]],
                           toast={"head": "Weapon unlocked", "text": "Doggy bag. Aim: questionable."}, src=REC)
    ok("AS DESCRIBED BY ROCKSTAR" in el and "RECREATION · NOT REAL GAMEPLAY" in el and ">REPORTED<" in el and not log.strip(),
       "the WHAT chip, the HOW chip (always on) and the grade chip")
    ok('class="grv-bub r b0"' in el and 'class="grv-burst b1"' in el and 'class="grv-radio b2"' in el and "WEAPON UNLOCKED" in el,
       "  a speech bubble, a burst, a radio voice and the toast")
    ok(re.search(r'<div class="grv-bub r b0" style="left:768px;top:540px">', el) is not None
       and re.search(r'class="grv-radio b2" style="left:\d+px;top:400px"', el) is not None,
       "  x / y: % of the frame (40, 50 -> 768, 540 px), a share (0.5) or pixels (300, 400)")
    ok(re.search(r'tl\.fromTo\("#grr\d+ \.grv-toast",\{opacity:0,y:-18,scale:\.96\},\{opacity:1,y:0,scale:1,duration:\.22,ease:"power3\.out"\},5\.050\)',
                 js) is not None, "  no word given: the toast pops near the end (dur - 3 s) in 0.22 s")
    ok(re.search(r'<video id="grvv\d+" class="clip" data-start="2\.000" data-duration="6\.050"[^>]*src="media/mm\d+_rec_1\.mp4"', el) is not None
       and re.search(r'tl\.set\("#grr\d+",\{opacity:0\},8\.000\)', js) is not None,
       "  the recreation clip fills the frame for the whole shot; off at the cut")
    for kw, what, why in (({"what": ""}, "what empty", "no source, no recreation"), ({"what": None}, "what None", "no source, no recreation"),
                          ({"what": ["x"]}, "what a list", "no source, no recreation"), ({"grade": "rumour"}, "grade rumour", "never recreated"),
                          ({"grade": "Leaked"}, "grade leaked", "never recreated"), ({"src": None}, "no src", "no recreation clip"),
                          ({"src": os.path.join(HD, "missing.mp4")}, "a src that is not there", "no recreation clip")):
        args = {"what": "As described by Rockstar", "src": REC, **kw}
        cx, log, el, js = call(M.gta_reveal_recreate, 2.0, 6.05, args.pop("what"), **args)
        ok(not cx.els and why in log and (cx._gk_frame or {}).get("kind") == K.OVER, f"  {what}: says why, draws nothing")
    cx, log, el, js = call(M.gta_reveal_recreate, 2.0, 6.05, "As described", grade="maybe", how="", bubbles=5, toast=7, src=REC)
    ok(">REPORTED<" in el and "RECREATION · NOT REAL GAMEPLAY" in el and "unknown - REPORTED" in log and "is not a list" in log
       and "is not a dict" in log and "grv-toast" not in el,
       "  grade 'maybe' -> REPORTED (never the stronger claim), how '' -> the default chip, junk bubbles / toast left out")
    cx, log, el, js = call(M.gta_reveal_recreate, 2.0, 6.05, "As described", grade=None,
                           bubbles=[None, ["only text"], ["w", ""], {"text": "Hi", "x": "abc"}, "Plain"], toast="Plain toast", src=REC)
    ok(">CONFIRMED<" in el and el.count('class="grv-bub') == 3 and "PLAIN TOAST" not in el and "Plain toast" in el
       and "bubble 1: not a list" in log and "bubble 3: no text" in log,
       "  grade None -> CONFIRMED (the spec default); good bubbles kept, bad ones said; a plain text toast")
    cx, log, el, js = call(M.gta_reveal_recreate, 2.0, 6.05, "As described", toast={"head": "H"}, bubbles=[["", "x" * 30] for _ in range(12)], src=PA)
    ok("toast: no text" in log and "first 10 kept" in log and el.count('class="grv-bub') == 10 and '<img src="media/' in el,
       "  a toast with no text, 12 bubbles -> 10; a still picture as the clip works too")
    # 2026-11-08 review: the toast (top centre, drawn above the bubbles) hid bubbles that were still up
    for dur_, word in ((4.05, "nope"), (6.05, "")):
        BUB = [["", "Dog", 50, 42, "burst"], ["", "All units respond to the marina", 70, 30, "radio"], ["", "Is that a dog in a bag?", 92, 8],
               ["", "Run", 20, 80]]
        TST = {"at_word": word, "head": "Weapon unlocked", "text": "Doggy bag. Aim: questionable."}
        cx, log, el, js = call(M.gta_reveal_recreate, 2.0, dur_, "As described by Rockstar", bubbles=BUB, toast=TST, src=REC)
        tt = float(re.search(r'\.grv-toast",\{opacity:0,y:-18,scale:\.96\},\{[^}]*\},([\d.]+)\)', js).group(1))
        tend = min(tt + 3.0, 2.0 + dur_ - 0.1)
        tbox = T._toast_box(T._toast_in(TST)[0], int(re.search(r'<p style="font-size:(\d+)px">', el).group(1)), T._tw(TST["text"], "body8"))
        bubs = T._bubbles_in(BUB)[0]
        clash, shown = [], []
        for k in sorted(set(int(x) for x in re.findall(r'class="grv-(?:bub|burst|radio)[^"]* b(\d+)"', el))):
            a_ = float(re.search(rf'tl\.fromTo\("#grr\d+ \.b{k}",\{{[^}}]*\}},\{{[^}}]*\}},([\d.]+)\)', js).group(1))
            o_ = float(re.search(rf'tl\.to\("#grr\d+ \.b{k}",\{{opacity:0[^}}]*\}},([\d.]+)\)', js).group(1))
            shown.append(k)
            if T._overlap(T._bubble_box(bubs[k]), tbox) and a_ < tend - 0.06 and o_ + 0.12 > tt + 1e-6:
                clash.append((bubs[k]["text"][:14], round(a_, 2), round(o_ + 0.12, 2)))
        gone = [k for k in range(len(BUB)) if k not in shown]
        ok(not clash and 3 in shown and (not gone or "left out: on its word the toast covers its spot" in log),
           f"  a {dur_ - 0.05:.0f} s recreation with a toast ({'its word not said' if word else 'no word'}: up {tt:.2f}-{tend:.2f} s): no bubble "
           f"under it while it is up ({clash or 'none'}), the one far from it stays (shown {shown}, left out {gone})")

    # ---------------------------------------------------------------------------------------- a real page (hf_build)
    print("a real Reveal Radar page (hf_build): words, hold, dock, recreation, game tags:")
    ROCK5 = {"channel": "Rockstar Games", "title": "Grand Theft Auto V: The Official Trailer", "query": "Grand Theft Auto V official trailer"}
    SRC = {"1": {"platform": "youtube", "file": "media/shot_1.mp4", "kind": "video", "channel": "Rockstar Games",
                 "title": "Grand Theft Auto VI Trailer 1", "query": "gta6 pack: x", "gta6": "trailer1:3.00", "from": 0, "to": 8},
           "2": {"platform": "web-image", "file": "media/pic_a.jpg", "kind": "image", "title": "GTA V screenshot", "from": 0, "to": 0},
           "3": {"platform": "youtube", "file": "media/shot_3.mp4", "kind": "video", "from": 0, "to": 8, **ROCK5},
           "4": {"platform": "template", "file": "media/rec_1.mp4", "kind": "video", "query": "template", "title": "recreation", "from": 0, "to": 7},
           "5": {"platform": "youtube", "file": "media/shot_5.mp4", "kind": "video", "channel": "Rockstar Games",
                 "title": "Grand Theft Auto VI Trailer 2", "query": "gta6 pack: y", "gta6": "trailer2:9.00", "from": 0, "to": 8},
           "6": {"platform": "youtube", "file": "media/shot_6.mp4", "kind": "video", "from": 0, "to": 8, **ROCK5}}
    CARDS = {"type": "gta_reveal_cards", "cards": [["media:2", "GTA 5 · 2013", "five"], ["pool/pic_b.jpg", "GTA 6 · TRAILER 2", "six"]],
             "layout": "pair", "hold": 1, "dock": True}
    REC_T = {"type": "gta_reveal_recreate", "what": "As described by Rockstar", "grade": "reported",
             "bubbles": [["hey", "Hey!", 40, 50], ["bonk", "Bonk", 52, 40, "burst"]],
             "toast": {"at_word": "unlocked", "head": "Weapon unlocked", "text": "Doggy bag."}}

    def setup(shots, total=19.6, extra=None):
        for s_ in shots:
            s_.setdefault("queries", ["x"]); s_.setdefault("must_show", "x"); s_.setdefault("overlays", [])
        json.dump({"subject": "GTA 6", "motion": True, "theme": "gta_reveal", "style": "gta_reveal", "cuts_only": True, "burns": 0,
                   "wipes": 0, "glitch": False, "icons": False, "money_rain": False, "captions": False, "shots": shots, **(extra or {})},
                  open(os.path.join(HD, "plan.json"), "w", encoding="utf-8"))
        json.dump(SRC, open(os.path.join(HD, "sources.json"), "w", encoding="utf-8"))
        json.dump({"duration": total - 0.4, "audio": os.path.join(HD, "voice.wav"), "words": [{"w": w, "s": s, "e": s + 0.3} for w, s in (
            ("Then", 3.1), ("five", 3.5), ("now", 4.9), ("six", 5.2), ("the", 7.4), ("cops", 8.0), ("a", 10.2), ("hey", 10.5),
            ("bonk", 11.6), ("weapon", 12.7), ("unlocked", 13.0), ("done", 16.0))]},
                  open(os.path.join(HD, "words.json"), "w", encoding="utf-8"))

    def built(slug=SLUG):
        pr = os.path.join(ROOT, "projects", slug)
        shutil.rmtree(os.path.join(pr, "hf"), ignore_errors=True)
        _, log = quiet(hf_build.build, slug)
        return open(os.path.join(pr, "hf", "index.html"), encoding="utf-8").read(), log

    def tags(page):
        return [(float(a), float(d), " ".join(re.sub(r"<[^>]+>", " ", body).split())) for a, d, body in
                re.findall(r'data-start="([\d.]+)" data-duration="([\d.]+)"[^>]*><div class="rcp-gt[^"]*"[^>]*>(.*?)</div></div>', page)]

    PLAN = [{"id": 1, "start": 0.0, "kind": "video"}, {"id": 2, "start": 3.0, "kind": "image", "template": CARDS},
            {"id": 3, "start": 7.0, "kind": "video"}, {"id": 4, "start": 9.5, "kind": "video", "template": REC_T},
            {"id": 5, "start": 15.0, "kind": "video", "template": dict(REC_T, bubbles=[], toast=None)},
            {"id": 6, "start": 17.0, "kind": "video"}]
    setup(json.loads(json.dumps(PLAN)))
    page, log = built()
    ok(jsok(page), "the page's timeline script compiles")
    m = re.search(r'<div id="(grc\d+)" class="clip tpl[^"]*" data-start="([\d.]+)" data-duration="([\d.]+)"', page)
    ok(m and float(m.group(2)) == 3.0 and abs(float(m.group(3)) - 4.7) < 0.002, f'"hold": 1 -> the row is on 3.0 s for 4.70 s (to 0.7 s after '
                                                                                 f'the next cut) ({m and m.group(3)})')
    ok("gta_reveal_cards stays on through 1 cut (over shot 3), out at 7.55 s" in log and "WARNING" not in log, "  the build log says so, no warning")
    E = m.group(1) if m else "?"
    ok(re.search(r'tl\.fromTo\("#' + E + r' \.c1",\{opacity:0,scale:\.96\},\{opacity:1,scale:1,duration:\.1,ease:"power2\.out"\},5\.150\)', page) is not None,
       "  card 2 lands ON its word ('six' at 5.20 s: in from 5.15 s), card 1 on the cut")
    bed = re.search(r'<video id="grcb\d+" class="clip" data-start="3\.000" data-duration="4\.000" data-track-index="11" data-media-start="([\d.]+)"'
                    r'[^>]*src="media/mm\d+_shot_1\.mp4"', page)
    ok(bed and bed.group(1) == "3.300", f"  the bed = shot 1's clip carrying on from where it ended (0.3 + 3.0 s), to the cut ({bed and bed.group(1)})")
    ok(f'tl.set("#{E} .grv-cbed,#{E} .grv-cvig",{{opacity:0}},7.000)' in page
       and re.search(r'tl\.to\("#' + E + r' \.grv-cdock",\{scale:0\.5,[^}]*\},7\.020\)', page) is not None,
       "  on the next cut the bed goes and the row docks over shot 3's own footage")
    ok('class="grv-ctag then"' in page and "GTA 5" in page and "TRAILER 2" in page, "  then | now tags on the page")
    tg = {round(a, 2): (d, txt) for a, d, txt in tags(page)}
    ok(7.7 in tg and abs(tg[7.7][0] - 1.8) < 1e-6 and tg[7.7][1].startswith("GTA 5") and 3.0 not in tg and 7.0 not in tg,
       f"  game tags: none on the card shot, shot 3's (GTA 5) only once the row is gone (7.70 s) ({sorted(tg)})")
    r_ = re.search(r'<div id="(grr\d+)" class="clip tpl[^"]*" data-start="9\.500" data-duration="5\.550"', page)
    ok(r_ is not None and "AS DESCRIBED BY ROCKSTAR" in page and "RECREATION · NOT REAL GAMEPLAY" in page,
       "the recreation shot: the chips over the shot's own render (platform template)")
    R_ = r_.group(1) if r_ else "?"
    pops = re.findall(r'tl\.fromTo\("#' + R_ + r' \.(b\d)",\{scale:[.\d]+,opacity:0\},\{[^}]*\},([\d.]+)\)', page)
    ok(pops == [("b0", "10.400"), ("b1", "11.500")], f"  each bubble pops ON its word ('hey' 10.50 s, 'bonk' 11.60 s): {pops}")
    ok(re.search(r'tl\.fromTo\("#' + R_ + r' \.grv-toast",[^)]*\},13\.000\)', page) is not None, "  the toast on its word ('unlocked' 13.00 s)")
    ok(re.search(r'<video id="grvv\d+" class="clip" data-start="9\.500" data-duration="5\.550"[^>]*src="media/mm\d+_rec_1\.mp4"', page) is not None,
       "  the render plays under them, whole")
    ok("src is real footage (shot 5" in log and not re.search(r'class="clip tpl[^"]*" data-start="15\.000"', page),
       "a recreation on a fetched clip (shot 5, Rockstar's trailer): refused - real footage is never labelled a recreation")
    ok(9.5 not in tg and 15.0 not in tg and 17.0 in tg, "  no game tag on the recreation; plain footage after it is tagged as always")
    # a plan without "cards" / "what" (the required ones): hf_build skips the template, the shot stays its own footage
    P2 = json.loads(json.dumps(PLAN))
    P2[1]["template"] = {"type": "gta_reveal_cards", "layout": "pair"}
    P2[3]["template"] = {"type": "gta_reveal_recreate", "grade": "confirmed"}
    setup(P2)
    page2, log2 = built()
    ok("gta_reveal_cards skipped - no cards" in log2 and "gta_reveal_recreate skipped - no what" in log2
       and "grv-card" not in page2.split("</style>")[1] and "grv-rec" not in page2.split("</style>")[1] and jsok(page2),
       "no cards / no what in the plan: the build skips them (says why), the page still builds")
    # bad values from a plan: never a crash
    P3 = json.loads(json.dumps(PLAN))
    P3[1]["template"] = {"type": "gta_reveal_cards", "cards": "media:2", "layout": 5, "stagger": "maybe", "push": None, "dock": [],
                         "bed": {"x": 1}, "hold": "lots"}
    P3[3]["template"] = {"type": "gta_reveal_recreate", "what": 42, "grade": ["x"], "bubbles": {"text": "Yo", "x": None},
                         "toast": ["unlocked", "Head", "Text"], "how": None}
    setup(P3)
    page3, log3 = built()
    ok(jsok(page3) and "nothing drawn (the shot shows its own footage)" in log3 and "AS DESCRIBED" not in page3
       and re.search(r'<div id="grr\d+" class="clip tpl', page3) is not None and ">42<" in page3 and "TEXT" not in page3 and "Text" in page3,
       "bad values in a plan (cards a string, layout 5, hold 'lots', what 42, grade a list...): falls back or draws nothing, never a crash")
    # a render part that opens on the card row: "prev" = the main project's previous shot
    from studio import slice as SL
    setup(json.loads(json.dumps(PLAN)))
    for k in (1, 2):
        pp = os.path.join(ROOT, "projects", f"{SLUG}_p{k}")
        if os.path.isdir(pp):
            SL._remove_part(pp)
    quiet(SL.slice_project, SLUG, 2, cuts=[0.0, 3.0, 19.6])
    p2, plog = built(f"{SLUG}_p2")
    vids2 = re.findall(r'<video id="grcb\d+"[^>]*>', p2)
    bed2 = re.search(r'<video id="grcb\d+" class="clip" data-start="0\.000" data-duration="4\.000" data-track-index="11" data-media-start="([\d.]+)"'
                     r'[^>]*src="media/mm\d+_shot_1\.mp4"', p2)
    ok(bed2 and bed2.group(1) == "3.300", f"a render part that opens on the cards: the bed is the main project's shot 1, carried on "
                                          f"({bed2.group(1) if bed2 else vids2 or plog[-300:]})")
    for k in (1, 2):
        SL._remove_part(os.path.join(ROOT, "projects", f"{SLUG}_p{k}"))

    # ---------------------------------------------------------------------------------------- the old templates are untouched
    print("old plans:")
    try:
        rel = os.path.relpath(T.__file__, ROOT).replace("\\", "/")
        # the code BEFORE the devices (never HEAD: once they are committed, HEAD is them - the check compared the file with itself)
        if subprocess.run(["git", "cat-file", "-e", "9b167b3^{commit}"], cwd=ROOT, capture_output=True).returncode == 0:
            base = "9b167b3"
        else:
            base = subprocess.run(["git", "merge-base", "HEAD", "origin/main"], cwd=ROOT, capture_output=True, text=True).stdout.strip()[:12]
        if not base:
            raise RuntimeError("no base commit")
        head = subprocess.run(["git", "show", f"{base}:{rel}"], capture_output=True, text=True, encoding="utf-8", cwd=ROOT)
        if head.returncode:
            raise RuntimeError(head.stderr.strip()[:80])
        cur = open(T.__file__, encoding="utf-8").read()

        def funcs(src):
            tree = ast.parse(src)
            lines = src.splitlines()
            return {n.name: "\n".join(lines[n.lineno - 1:n.end_lineno]) for n in tree.body if isinstance(n, ast.FunctionDef)}
        old, new = funcs(head.stdout), funcs(cur)
        same = [n for n in old if n != "demo" and old[n] == new.get(n)]
        ok(len(same) == len(old) - 1 and len(new) > len(old), f"every function of the pack before the devices ({base}) is byte-identical "
           f"(all {len(old) - 1} but demo, which adds the two devices){'' if len(same) == len(old) - 1 else ' - changed: ' + str([n for n in old if n != 'demo' and n not in same])}")
        cs = re.search(r'CSS = r"""(.*?)"""', head.stdout, re.S).group(1)
        ok(cs.strip().replace("\r", "") in T.CSS.replace("\r", "") or all(l in T.CSS for l in cs.splitlines() if l.strip()),
           "  the old CSS is all still there (new rules only added)")
    except Exception as e:                                           # noqa: BLE001
        print(f"  (skipped: no git history here - {e})")
except Exception as e:                                               # noqa: BLE001
    import traceback
    traceback.print_exc()
    ok(False, f"the selftest itself: {type(e).__name__}: {e}")
finally:
    for k in (1, 2):                                                 # (a part's media is a junction: removed the part's own way first)
        pp = os.path.join(ROOT, "projects", f"{SLUG}_p{k}")
        if os.path.isdir(pp):
            try:
                from studio import slice as SL
                SL._remove_part(pp)
            except Exception:                                        # noqa: BLE001
                pass
    shutil.rmtree(HD, ignore_errors=True)

print(f"\n{N['ok']} ok, {N['bad']} failed")
sys.exit(1 if N["bad"] else 0)
