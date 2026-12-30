"""Photos before cards (Smart finder stage 5.1 - 5.4, studio/fetch.py _do_shot / local_stock) + image-first per request (5.2) and a
still's order (5.3) - fully offline: the footage fetch runs for real with fake searches / downloads / picture checks / photo sites,
in a temp project folder (the member's projects are never touched).

    .venv\\Scripts\\python.exe tools\\photo_fallback_selftest.py      -> "ALL OK (N checks)" or every failed check

1. a video shot whose searches find no clip gets the line's own Commons photo - before library stock and the card; its named
   searches go first, a generic search's photo must name the line's thing
2. a photo that shows the line better than the weak closest clip wins; a weaker one leaves the closest clip (Papa Tahibou TALL's order: a
   PHOTO of that exact thing first); a picture another shot shows already is never taken again
3. the off switch (plan "photo_fallback": false / YTA_NO_PHOTO_FALLBACK=1): today's order
4. a commentary video: unchanged (its web pick); a GTA 6 video: the line stays 'nothing found' for the official-moment tier (with or
   without the pack) - even when a photo WOULD be found
5. a soft redo keeps its old clip unless the photo shows the line better
6. 5.4: a line that names something never gets a library/stock clip whose words do not name it; a line that names nothing still does
7. 5.3: the image branch's web image only on an all-licence request
8. 5.2: options.image_first -> the planner's image-first for caprae (or no style), never for another style; HOME's catalog marks only
   those; the planner's prompt holds IMAGE-FIRST
The Smart finder x F2 notes (2026-11-17, the main PC's verifier on stage 5 + F2):
9. note 1: a French plan made before its English caption - the photo step's floor scores the searches (gate.wanted with the video's
   language), never the French must_show (its chance match let a photo of something else through)
10. note 2: 5.4's names in English - 'En Floride' takes a 'florida' stock clip (a plan before the caption and one with it); a German
   line's 'Brasilien' -> Brazil, a place the words said hold, a name the caption writes as said; the gazetteer (de / es / fr / nl /
   pt / ar / it, local files only); an English video's names untouched. Its code review (2026-11-17): no everyday word is a place
   ('Para entender', 'Seul un requin', 'Manche Arbeiter', Arabic مالي / الأرض / بقطر / ومين / البنين, the sunset prayer), a right
   name stays (Granada, Salvador, Vitória, Myanmar, the 'Island' of Long Island), the caption rule with the name said over the shot
   (the whole list), one table a language; in the fetch, the Spanish 'Para entender ...' line takes a stock clip as before x F2
11. note 4: the photo step's web image try is a WEB search - the web image block after it never searches the same words again nor
   takes the picture refused under the floor (a video shot, an image shot); a dead Commons search never skips the web try
"""
import os as _yo, sys as _ys; _ys.path.insert(0, _yo.path.dirname(_yo.path.dirname(_yo.path.abspath(__file__))))  # licence: also when run by path
from yta_license import require as _yta_require; _yta_require()
__import__("os").environ.setdefault("YTA_NO_COMMUNITYLIB", "1")   # (the community library is ON since 2026-11-26: this test never asks the real index)
import contextlib, io, json, os, random, re, shutil, subprocess, sys, tempfile, time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
os.chdir(ROOT)
try:
    sys.stdout.reconfigure(errors="backslashreplace")
except Exception:                                           # noqa: BLE001
    pass
TMP = tempfile.mkdtemp(prefix="photo_fallback_selftest_")
for k in ("YTA_PROXY", "YTA_PROXIES", "YTA_LANES_DIRECT", "YTA_MAX_LANES", "YTA_LANES_COOKIES", "YTA_FETCH_LANES", "http_proxy",
          "HTTP_PROXY", "https_proxy", "HTTPS_PROXY", "YTA_NO_GATE", "YTA_NO_PHOTO_FALLBACK", "YTA_FETCH_INBOX", "YTA_SMARTLIB_UNLOCK"):
    os.environ.pop(k, None)
os.environ.update(NO_PROXY="", no_proxy="", YTA_SOURCING_QUEUE="0", YTA_NO_POOL="1", YTA_FETCH_NO_SHEETS="1", YTA_NO_GATE_CACHE="1",
                  YTA_NO_SMARTLIB="1", YTA_AUTOPILOT_DIR=os.path.join(TMP, "autopilot"))
os.makedirs(os.path.join(TMP, "tmp"))
tempfile.tempdir = os.path.join(TMP, "tmp")
N = {"ok": 0, "bad": 0}


def ok(cond, what):
    N["ok" if cond else "bad"] += 1
    print(f"  {'ok' if cond else 'FAILED'}  {what}", flush=True)


def jw(p, obj):
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "w", encoding="utf-8") as fh:
        json.dump(obj, fh, indent=1)


def jr(p):
    with open(p, encoding="utf-8") as fh:
        return json.load(fh)


from studio import fetch as F, gate as G, netproxy, progress   # noqa: E402

PJ = os.path.join(TMP, "projects")
os.makedirs(PJ)
netproxy.ENV_FILE = os.path.join(TMP, ".env")
netproxy.LANE_DIR = os.path.join(TMP, ".lanes")
os.makedirs(netproxy.LANE_DIR, exist_ok=True)
open(netproxy.ENV_FILE, "w").write("")
progress.ROOT = TMP
F.COOKIES_TXT = os.path.join(TMP, "cookies.txt")
open(F.COOKIES_TXT, "w").write("# Netscape HTTP Cookie File\n")

# ------------------------------------------------------------------ the stand-ins
REC = []                     # (what, details) of every search / download / photo call, in order
HITS = {}                    # a search's words -> how many hits it gets (default 0: nothing found)
PHOTOS = {}                  # a photo search -> {"title", "url"} Commons gives (else none)
WEB = {}                     # a web-image search -> {"title", "url"}
SCORE = {"clip": 0.5, "photo": {}, "prev": 0.0}   # the picture check: downloaded clips, photos by url, a redo's old clip


def fake_search(q, limit=8, cc=True, own_login=None):
    REC.append(("search", q))
    n = next((v for k, v in HITS.items() if k in q), 0)
    k = re.sub(r"\W+", "", q)[:6]
    return [{"id": f"v{k}{c}aaaaaaaaaa"[:11], "title": f"{q} footage {c}", "duration": 700} for c in "ABC"[:n]]


def fake_dl(vid, dest, start, dur, total=0, tell=None):
    REC.append(("dl", vid))
    open(dest, "wb").write(b"\0" * 6000)
    return {"title": vid, "uploader": "Someone", "license": "Creative Commons Attribution license (reuse allowed)"}


def jpeg(path, seed):
    from PIL import Image, ImageDraw
    rnd = random.Random(seed)
    im = Image.new("RGB", (1200, 800), (rnd.randrange(256), rnd.randrange(256), rnd.randrange(256)))
    d = ImageDraw.Draw(im)
    for _ in range(12):
        x, y = rnd.randrange(1100), rnd.randrange(700)
        d.rectangle([x, y, x + rnd.randrange(40, 300), y + rnd.randrange(30, 200)], fill=(rnd.randrange(256), rnd.randrange(256), 9))
    im.save(path, quality=90)


def photo_site(kind):
    def fake(q, dest, subject=None, line="", refuse=None, exclude=None, **kw):
        REC.append((kind, q, subject, refuse is not None))
        m = PHOTOS.get(q) if kind == "commons" else None
        if not m:
            return None
        if subject and isinstance(subject, (list, tuple)) and not any(str(n).lower() in m["title"].lower() for n in subject):
            REC.append((kind + "-refused-name", q))
            return None                                  # (wiki_image: a photo that names none of the line's names)
        if refuse and refuse(m["title"]):
            REC.append((kind + "-refused", q))
            return None
        jpeg(dest, hash(m["url"]) % 1000)
        SCORE["photo"].setdefault(dest, SCORE["photo"].get(m["url"], 0.6))
        return {"title": m["title"], "url": m["url"], "license": "CC BY-SA 4.0", "author": "A. Photographer"}
    return fake


def fake_web(q, dest, subject=None, exclude=None, min_w=1000, words=None, portrait=False, line="", log=None):
    REC.append(("web", q))
    m = WEB.get(q)
    if not m:
        return None
    jpeg(dest, 77)
    return {"title": m["title"], "url": m["url"], "license": "web image", "author": ""}


def fake_score(path, texts):
    p = str(path)
    if p.endswith((".jpg", ".png")):
        for k, v in SCORE["photo"].items():
            if k in p or os.path.normcase(k) == os.path.normcase(p):
                return v
        return 0.6
    if ".prev" in p:
        return SCORE["prev"]
    return SCORE["clip"]


F._yt_search, F.yt_download = fake_search, fake_dl
F._probe = lambda p: (1920, 1080, 60.0)
F.clean_offset = lambda path, need, have: 0.0
F.has_talking_head = lambda p: False
F.has_cut = lambda path, need: False
F.wiki_image, F.openverse_image, F.web_image = photo_site("commons"), photo_site("openverse"), fake_web
F.web_screenshot = lambda *a, **k: None
F.sheets = lambda slug: None
F._Ahead.start = lambda *a, **k: None
F._net_ok = lambda timeout=5.0: True
F.SEARCH_GAP_S = 0.0
F.subject_films = lambda slug, say=None: None
G.score, G.warm = fake_score, (lambda: None)
G.clip_emb, G.score_emb = (lambda path: None), (lambda emb, texts: 0.5)
for nm in ("overlay_reason", "slide_reason", "graphic_reason", "file_reason"):
    setattr(G, nm, lambda *a, **k: None)
G.slide_prob, G.prefetch, G.slide_ban = (lambda path, ws=None, lt="": None), (lambda path, extra=None: None), (lambda *a, **k: None)
STOCK = os.path.join(TMP, "stock")
os.makedirs(STOCK)
F.STOCK_DIR = STOCK
jw(os.path.join(STOCK, "stock.json"), [{"file": "office_meeting.mp4", "words": ["office", "meeting", "business", "people", "boat", "engine"]},
                                       {"file": "tesla_factory.mp4", "words": ["tesla", "factory", "cars", "engine", "boat"]}])
for f_ in ("office_meeting.mp4", "tesla_factory.mp4"):
    open(os.path.join(STOCK, f_), "wb").write(b"\0" * 5000)
_run0 = subprocess.run


def fake_run(args, *a, **k):                              # (local_stock's ffmpeg cut: the copy, no real ffmpeg)
    if args and str(args[0]).endswith("ffmpeg") and "-i" in args:
        REC.append(("stock-cut", os.path.basename(args[args.index("-i") + 1])))
        shutil.copyfile(args[args.index("-i") + 1], args[-1])
        return subprocess.CompletedProcess(args, 0, "", "")
    return _run0(args, *a, **k)
subprocess.run = fake_run


def W(text, step=0.4):
    return [{"w": w, "s": round(i * step, 2), "e": round(i * step + step * 0.8, 2)} for i, w in enumerate(text.split())]


def project(slug, text, rows, subject, plan_extra=None, options=None, entries=None):
    d = os.path.join(PJ, slug)
    os.makedirs(os.path.join(d, "media"), exist_ok=True)
    words = W(text)
    jw(os.path.join(d, "words.json"), {"duration": words[-1]["e"] + 0.5, "words": words})
    st = lambda first: next(words[k]["s"] for k in range(len(words)) if [x["w"] for x in words[k:k + len(first.split())]] == first.split())
    shots = [{"id": r[0], "start": st(r[1]), "kind": r[4] if len(r) > 4 else "video", "must_show": r[2], "queries": list(r[3]),
              "text": r[1]} for r in rows]
    jw(os.path.join(d, "plan.json"), dict({"subject": subject, "shots": shots, "photo_every": 0, "pool": False}, **(plan_extra or {})))
    jw(os.path.join(d, "sources.json"), entries or {})
    jw(os.path.join(d, "job.json"), {"id": slug.replace("-", ""), "slug": slug, "status": "running",
                                     "options": dict({"style": "documentary", "runner": "claude"}, **(options or {}))})
    return d


def run(slug, redo=None):
    REC.clear()
    out, err = io.StringIO(), None
    with contextlib.redirect_stdout(out):
        try:
            F.fetch(slug, redo=redo)
        except BaseException as e:                       # noqa: BLE001
            err = e
    return jr(os.path.join(PJ, slug, "sources.json")), out.getvalue(), err


os.chdir(TMP)
try:
    # ================================================================ 1. a photo before library stock and the card
    print("1. a video shot whose searches find no clip: the line's own photo - before library stock and the card")
    T1 = ("The old boat engine coughs in the harbour. The Riva Aquarama glides past the pier. A shark circles the wreck.")
    R1 = [(1, "The old boat", "An old boat engine starting", ["old boat engine starting", "boat engine harbour"]),
          (2, "The Riva Aquarama", "Riva Aquarama gliding past a pier", ["classic wooden speedboat pier", "Riva Aquarama boat"]),
          (3, "A shark circles", "A shark circling a wreck", ["shark circling wreck"]),
          (4, "The Chris Craft", "Chris Craft Commander at a dock", ["Chris Craft Commander dock", "wooden motor yacht dock"])]
    T1 = T1 + " The Chris Craft Commander waits at the dock."
    project("ph-1", T1, R1, "Classic Boats")
    PHOTOS.update({"old boat engine starting": {"title": "File:Old boat engine.jpg", "url": "https://c.org/old_engine.jpg"},
                   "classic wooden speedboat pier": {"title": "File:Wooden speedboat at a pier.jpg", "url": "https://c.org/speedboat.jpg"},
                   "Riva Aquarama boat": {"title": "File:Riva Aquarama 1962.jpg", "url": "https://c.org/riva.jpg"},
                   "wooden motor yacht dock": {"title": "File:Wooden yacht at a dock.jpg", "url": "https://c.org/wooden.jpg"}})
    reg, log, err = run("ph-1")
    ok(err is None, f"the fetch ran to its end ({err!r})")
    e1 = reg.get("1") or {}
    ok(e1.get("platform") == "wikimedia" and e1.get("kind") == "image" and e1.get("url") == "https://c.org/old_engine.jpg"
       and not any(k == "stock-cut" for k, *_ in REC),
       f"shot 1 (no clip found): its Commons photo - library stock never cut ({e1.get('title')})")
    ok("photo instead of a card" in log, "the log says so: " + next((l for l in log.splitlines() if "photo instead" in l), "")[:100])
    q2 = [r[1] for r in REC if r[0] == "commons" and r[1] in ("classic wooden speedboat pier", "Riva Aquarama boat")]
    ok(q2[:1] == ["Riva Aquarama boat"], f"shot 2's named search goes first ({q2})")
    gen = next((r for r in REC if r[0] == "commons" and r[1] == "classic wooden speedboat pier"), None)
    ok((reg.get("2") or {}).get("url") == "https://c.org/riva.jpg" and (gen is None or gen[2]),
       f"...and a generic search's photo must name the line's thing (subject= names): shot 2 -> {(reg.get('2') or {}).get('title')}")
    ok((reg.get("3") or {}).get("kind") == "card", "shot 3 (no clip, no photo, no stock naming it): the card, as before")
    ok(("commons-refused-name", "wooden motor yacht dock") in REC and (reg.get("4") or {}).get("url") != "https://c.org/wooden.jpg",
       f"shot 4: the generic search's photo that names no 'Chris Craft' is never taken ({(reg.get('4') or {}).get('kind')})")

    # ================================================================ 2. the weak closest clip, a picture on screen already
    print("2. a photo that shows the line better than the weak closest clip wins; a weaker one leaves the closest clip")
    T2 = "The lighthouse keeper climbs the stairs. The lighthouse keeper looks out to sea. The old ferry docks again."
    R2 = [(1, "The lighthouse keeper climbs", "Lighthouse keeper climbing stairs", ["lighthouse keeper climbing stairs"]),
          (2, "The lighthouse keeper looks", "Lighthouse keeper looking at the sea", ["lighthouse keeper looking sea"]),
          (3, "The old ferry", "Old ferry docking", ["old ferry docking"])]
    project("ph-2", T2, R2, "Lighthouses")
    HITS.update({"lighthouse keeper": 3, "old ferry docking": 3})
    SCORE["clip"] = 0.004                                        # (every clip downloaded shows almost nothing: the closest clip)
    PHOTOS.update({"lighthouse keeper climbing stairs": {"title": "File:Keeper climbing.jpg", "url": "https://c.org/keeper1.jpg"},
                   "lighthouse keeper looking sea": {"title": "File:Keeper at sea.jpg", "url": "https://c.org/keeper2.jpg"},
                   "old ferry docking": {"title": "File:Keeper climbing.jpg", "url": "https://c.org/keeper1.jpg"}})
    SCORE["photo"].update({"https://c.org/keeper1.jpg": 0.4, "https://c.org/keeper2.jpg": 0.003})
    reg, log, err = run("ph-2")
    SCORE["clip"] = 0.5
    ok(err is None and (reg.get("1") or {}).get("url") == "https://c.org/keeper1.jpg",
       f"shot 1: the photo (0.4) beats the closest clip (0.004) - Papa Tahibou TALL's order ({(reg.get('1') or {}).get('title')})")
    ok((reg.get("2") or {}).get("platform") == "youtube" and (reg.get("2") or {}).get("weak_match"),
       f"shot 2: a photo at 0.003 shows the line no better than the closest clip (0.004): the closest clip, as today")
    ok((reg.get("3") or {}).get("url") != "https://c.org/keeper1.jpg",
       "shot 3: the same picture another shot shows already is never put on screen again")
    ok("[photo step] no photo showed the line better" in log and "[photo step] photo instead of the closest clip" in log,
       "the log names both outcomes (stage 6 counts them)")

    # ================================================================ 3. the off switch
    print("3. the off switch: plan photo_fallback false / YTA_NO_PHOTO_FALLBACK=1 - today's order")
    project("ph-off", T1, R1[:1], "Classic Boats", plan_extra={"photo_fallback": False})
    reg, log, err = run("ph-off")
    ok((reg.get("1") or {}).get("platform") == "library" and not any(r[0] == "commons" for r in REC),
       f"plan photo_fallback false: no photo step - library stock as before ({(reg.get('1') or {}).get('title')})")
    project("ph-off2", T1, R1[:1], "Classic Boats")
    os.environ["YTA_NO_PHOTO_FALLBACK"] = "1"
    try:
        reg, log, err = run("ph-off2")
    finally:
        os.environ.pop("YTA_NO_PHOTO_FALLBACK")
    ok((reg.get("1") or {}).get("platform") == "library", "YTA_NO_PHOTO_FALLBACK=1: the same")

    # ================================================================ 4. commentary + GTA 6
    print("4. a commentary video keeps its web pick; a GTA 6 video keeps 'nothing found' for the official moment")
    picks = []
    keep_wp = F._web_pick
    F._web_pick = lambda cx, sid, qs, say: picks.append(sid) or None
    try:
        project("ph-com", T1, R1[:1], "Classic Boats", plan_extra={"commentary": True, "any_license": True})
        reg, log, err = run("ph-com")
    finally:
        F._web_pick = keep_wp
    ok(picks and not any(r[0] == "commons" for r in REC), "commentary: no Commons photo step - its own web pick runs")
    from studio import gta6 as G6
    placed, keep_g6 = [], (G6.wants, G6.place)
    G6.wants = lambda slug: True
    G6.place = lambda slug, only=None, gaps=False, say=None, **k: placed.append(list(only or [])) or {}
    try:
        for tag, extra, opts in (("plan", {"gta6": True}, None), ("style", {}, {"style": "gta_countdown"})):
            project(f"ph-gta-{tag}", T1, R1[:1], "GTA 6", plan_extra=extra, options=opts)
            reg, log, err = run(f"ph-gta-{tag}")
            ok(not any(r[0] == "commons" for r in REC) and any("1" in [str(x) for x in p] for p in placed)
               and F._nothing(reg.get("1")),
               f"a GTA 6 video ({tag}): no photo step, the line reaches the official-moment tier 'nothing found' (gta6.place "
               f"only=[1]) - a Commons photo WOULD have been found ({placed[-1:]})")
            placed.clear()
        G6.wants = lambda slug: False
        project("ph-gta-nopack", T1, R1[:1], "GTA 6", plan_extra={"gta6": True})
        reg, log, err = run("ph-gta-nopack")
        ok(not any(r[0] == "commons" for r in REC), "...also without the pack on this PC (gta6.wants() False): never the photo step")
    finally:
        G6.wants, G6.place = keep_g6

    # ================================================================ 5. a soft redo
    print("5. a soft redo keeps its old clip unless the photo shows the line better")
    for tag, prev_sc in (("keep", 0.9), ("take", 0.1)):
        d5 = project(f"ph-redo-{tag}", T1, R1[:1], "Classic Boats",
                     entries={"1": {"platform": "youtube", "id": f"oldClip{tag[:3]}01", "title": "Old Engine Clip", "file": "media/shot_1.mp4",
                                    "from": 1.0, "to": 7.0, "kind": "video", "query": "q", "match": prev_sc}})
        open(os.path.join(d5, "media", "shot_1.mp4"), "wb").write(b"\1" * 5000)
        pl = jr(os.path.join(d5, "plan.json"))
        pl["shots"][0]["miss"] = "soft"
        jw(os.path.join(d5, "plan.json"), pl)
        SCORE["prev"] = prev_sc
        reg, log, err = run(f"ph-redo-{tag}", redo=[1])
        if tag == "keep":
            ok((reg.get("1") or {}).get("kept") and (reg.get("1") or {}).get("platform") == "youtube",
               "an old clip at 0.9 > the photo's 0.6: the soft redo keeps its old clip")
        else:
            ok((reg.get("1") or {}).get("platform") == "wikimedia", "an old clip at 0.1 < the photo's 0.6: the photo")
    SCORE["prev"] = 0.0

    # ================================================================ 6. 5.4 library stock on a named line
    print("6. 5.4: a line that names something takes only a stock clip whose words name it")
    sh = {"id": 1, "queries": ["boat engine factory"], "must_show": "Boat engine", "start": 0, "end": 4}
    a = F.local_stock(sh, os.path.join(TMP, "s1.mp4"), 4.0, {}, ["Riva Aquarama"])
    b = F.local_stock(sh, os.path.join(TMP, "s2.mp4"), 4.0, {}, ["Tesla"])
    c = F.local_stock(sh, os.path.join(TMP, "s3.mp4"), 4.0, {})
    ok(a is None and (b or {}).get("title") == "tesla_factory.mp4" and c is not None,
       f"named 'Riva Aquarama': no stock names it - none; named 'Tesla': only the clip whose words say tesla; a line that names "
       f"nothing: any clip as before ({a}, {(b or {}).get('title')}, {(c or {}).get('title')})")
    T6 = "The Riva Aquarama engine roars at the boat factory."
    project("ph-stock", T6, [(1, "The Riva Aquarama", "Riva Aquarama engine", ["boat engine factory"])], "Classic Boats")
    reg, log, err = run("ph-stock")
    ok((reg.get("1") or {}).get("platform") != "library" and "no library clip names" in log,
       f"in the fetch: the named line gets no 'could be a fit' stock clip ({(reg.get('1') or {}).get('kind')})")

    # ================================================================ 7. 5.3 the image branch's web image
    print("7. 5.3: an image shot's web image only on an all-licence request (after Commons / Openverse)")
    T7 = "The harbour map shows the old docks."
    R7 = [(1, "The harbour map", "Map of the old docks", ["old docks harbour map"], "image")]
    WEB["old docks harbour map"] = {"title": "Old docks harbour map", "url": "https://web.example/docks.jpg"}
    project("ph-web-cc", T7, R7, "Harbours")
    reg, log, err = run("ph-web-cc")
    ok(not any(r[0] == "web" for r in REC), "a Creative-Commons-only request: no web image")
    project("ph-web-any", T7, R7, "Harbours", plan_extra={"any_license": True})
    reg, log, err = run("ph-web-any")
    ok((reg.get("1") or {}).get("platform") == "web-image", f"an all-licence request: the web image ({(reg.get('1') or {}).get('title')})")

    # ================================================================ 8. 5.2 image-first per request (caprae first)
    print("8. 5.2: the HOME tick's options.image_first -> image-first for caprae (or no style), never another style")
    from studio import plan_gemini as PG, styles as S
    ok(PG.image_first(None, {}, {"image_first": True}) is True, "no style (the default theme: caprae) + the tick: image-first")
    ok(PG.image_first(None, {}, {}) is False, "no tick: off")
    doc = S.get("documentary")
    ok(PG.image_first(doc, {}, {"image_first": True}) is True and S.image_first_ok("documentary")
       and PG.image_first(doc, {}, {}) is False,
       "Papa Tahibou TALL 11-16 ('they can tick it on or off'): Documentary offers it - on only with the member's tick")
    ok(S.image_first_ok("caprae") and S.image_first_ok("x", {"theme": "caprae"}) and "caprae" in S.IMAGE_FIRST_STYLES,
       "caprae (the default theme) by name or theme")
    ok(not any(S.image_first_ok(x) for x in ("hookdoc", "movie", "comiclore", "gamehype", "gta_glass_briefing", "gta6_hype"))
       and not S.image_first_ok("x", {"theme": "movie"}) and not S.image_first_ok("x", {"plan": {"theme": "gta_glass"}}),
       "never on Viet Documentary, the commentary styles or GTA 6 (by id or theme)")
    mv = S.get("movie")
    ok(mv is None or PG.image_first(mv, {}, {"image_first": True}) is False, "a tick sent anyway on a commentary style is ignored")
    pv = S.public_view()["styles"]
    ok(not any(x.get("image_first") for x in pv if not S.image_first_ok(x["id"])), "HOME's catalog marks only those styles")
    ok(any(x.get("image_first") for x in pv if x["id"] == "documentary"), "HOME's catalog marks Documentary (every style but the few)")
    ok("IMAGE-FIRST" in PG._base_prompt("Lighthouses", None, False, True) and "IMAGE-FIRST" not in PG._base_prompt("Lighthouses"),
       "the planner's prompt holds IMAGE-FIRST only when it is on")
    srv = open(os.path.join(ROOT, "app", "server.py"), encoding="utf-8").read().split("def upload():", 1)[-1].split("\n@app.", 1)[0]
    rqo = open(os.path.join(ROOT, "app", "reqopts.py"), encoding="utf-8").read().split("def catalog(", 1)[-1]
    ok("RQ.catalog(request.form.get)" in srv and 'get("image_first") == "on" and S.image_first_ok(style)' in rqo,
       "/api/upload saves the tick for those styles only (app/reqopts.py - the chat's app.status new the same)")

    # ================================================================ 9. x F2 note 1: the photo's floor in the video's language
    print("9. x F2 note 1: a French plan made before its English caption - the photo step's floor reads its searches, never its "
          "French must_show")
    TFR = ("La saison commence en juin sur toute la région. Un vieux phare se dresse au bord de la falaise depuis des siècles. "
           "Les familles du village ne viennent plus le voir, et la mer monte chaque année un peu plus.")
    RFR = [(1, "Un vieux phare", "Un vieux phare au bord de la falaise", ["old lighthouse cliff", "lighthouse on a sea cliff"])]
    PHOTOS["old lighthouse cliff"] = {"title": "File:Harbour crane at dusk.jpg", "url": "https://c.org/crane_dusk.jpg"}
    seen9 = []

    def fr_score(path, texts):                                  # (a picture check that reads each wording: the French must_show
        seen9.append(list(texts))                               # scores a chance match, the photo shows none of the English ones)
        if str(path).endswith(".jpg"):
            return max(0.9 if "phare" in str(t).lower() else 0.001 for t in texts)
        return fake_score(path, texts)
    keep_sc9 = G.score
    G.score = fr_score
    try:
        project("ph-fr1", TFR, RFR, "Lighthouses")
        reg, log, err = run("ph-fr1")
    finally:
        G.score = keep_sc9
    e9 = reg.get("1") or {}
    ok(err is None and e9.get("url") != "https://c.org/crane_dusk.jpg"
       and "does not show the line (a photo instead of a card needs" in log
       and not any("Un vieux phare au bord de la falaise" in w for ts in seen9 for w in ts),
       f"the photo the English words do not see (match 0.001) is refused under the floor - the French must_show (a chance 0.9) "
       f"is never one of its wordings: gate.wanted with the video's language, as F2's other checks ({e9.get('kind')}, "
       f"{[w for ts in seen9 for w in ts][:3]})")

    # ================================================================ 10. x F2 note 2: 5.4's names in English
    print("10. x F2 note 2: a French line's names in English for the literal stock rule ('Floride' takes a 'florida' stock clip)")
    stock_idx = jr(os.path.join(STOCK, "stock.json"))
    jw(os.path.join(STOCK, "stock.json"), stock_idx + [{"file": "florida_storm.mp4", "words": ["florida", "hurricane", "storm",
                                                                                                  "coast", "damage"]}])
    open(os.path.join(STOCK, "florida_storm.mp4"), "wb").write(b"\0" * 5000)
    TFL = ("La saison commence en juin sur toute la région. En Floride, les ouragans frappent la côte chaque automne et "
           "détruisent des milliers de maisons. Les familles perdent tout ce qu'elles avaient.")
    RFL = [(1, "En Floride,", "Un ouragan frappe la côte de Floride", ["Florida hurricane damage aerial", "hurricane storm coast"])]
    project("ph-frst", TFL, RFL, "Hurricanes")
    reg, log, err = run("ph-frst")
    e10 = reg.get("1") or {}
    ok(err is None and e10.get("platform") == "library" and e10.get("title") == "florida_storm.mp4"
       and "no library clip names Floride" not in log,
       f"a plan made before its English caption: 'En Floride' names Florida in English - the 'florida' stock clip fills the line "
       f"(it refused it: 'no library clip names Floride') ({e10.get('platform')}, {e10.get('title')})")
    project("ph-frst2", TFL, RFL, "Hurricanes")
    pl10 = jr(os.path.join(PJ, "ph-frst2", "plan.json"))
    pl10["shots"][0]["must_show_en"] = "A hurricane hitting the Florida coast"
    jw(os.path.join(PJ, "ph-frst2", "plan.json"), pl10)
    reg, log, err = run("ph-frst2")
    ok((reg.get("1") or {}).get("title") == "florida_storm.mp4",
       f"...a plan with the English caption: the same ({(reg.get('1') or {}).get('title')})")
    TGM = ("Die Saison beginnt im Juni in der ganzen Region. Heute baut man in Brasilien und in der Nordsee neue Anlagen, "
           "und die Arbeiter sind sehr stolz auf das, was sie geschaffen haben.")
    project("ph-de", TGM, [(1, "Heute baut man", "Neue Anlagen in Brasilien", ["Brazil wind farm"])], "Energie")
    cxd = F._Ctx()
    cxd.root, cxd.plan, cxd.com, cxd.lang = os.path.join(PJ, "ph-de"), jr(os.path.join(PJ, "ph-de", "plan.json")), False, "de"
    cxd.vwords = jr(os.path.join(PJ, "ph-de", "words.json"))["words"]
    sh_de = dict(cxd.plan["shots"][0], end=99.0)
    from studio import subjectpool as SP
    got_de = F._en_names(cxd, sh_de, ["Heute", "Brasilien"])
    cxe = F._Ctx()
    cxe.__dict__.update(vars(cxd), lang="en")
    nm_en = ["Floride", "Texas"]
    ok(got_de[:2] == ["Heute", "Brazil"] and "North Sea" in got_de and F._en_names(cxe, sh_de, nm_en) is nm_en
       and F._en_names(cxd, dict(sh_de, must_show_en="Windmills in Holland at dawn"), ["Holland"])[0] == "Holland"
       and F._en_names(cxd, sh_de, ["Holland"])[0] == "Netherlands",
       f"a German line: 'Brasilien' -> Brazil, a name the table does not know stays as said, a place the words said hold is added "
       f"('in der Nordsee'); a name the English caption writes as said stays ('Holland' - without the caption: Netherlands); an "
       f"English video: its list, untouched ({got_de})")
    ok([SP.english_name(x) for x in ("Floride", "Allemagne", "Brasilien", "Alemania", "Duitsland", "Alemanha", "ألمانيا", "Londres",
                                     "Nueva York", "l'Allemagne", "Tesla")]
       == ["Florida", "Germany", "Brazil", "Germany", "Germany", "Germany", "Germany", "London", "New York", "Germany", ""]
       and SP.english_places("ضرب الإعصار فلوريدا ثم وصل إلى البرازيل") == [("فلوريدا", "Florida"), ("البرازيل", "Brazil")],
       "the gazetteer (the map files' countries / states in de, es, fr, nl, pt, ar, it + big places, local only): Floride -> "
       "Florida, Allemagne / Alemania / Duitsland / Alemanha / ألمانيا -> Germany, Brasilien -> Brazil, Londres -> London; an "
       "Arabic line by its words (no capitals there)")

    # (the code review of x F2, 2026-11-17: everyday words read as places, right names replaced, the caption rule bypassed)
    def en10(lang, text, names=None, cap=None):                 # (a hand-built context: one shot over the whole text, its runs)
        cx_ = F._Ctx()
        ws_ = W(text)
        cx_.root, cx_.plan, cx_.com, cx_.lang, cx_.vwords = TMP, {"shots": []}, False, lang, ws_
        cx_.vruns = SP.name_runs(ws_)
        sh_ = dict({"id": 1, "start": 0.0, "end": ws_[-1]["e"] + 1.0}, **({"must_show_en": cap} if cap else {}))
        return F._en_names(cx_, sh_, [r["name"] for r in cx_.vruns] if names is None else names)
    f1 = {lg + " " + t[:24]: en10(lg, t) for lg, t in (
        ("es", "Para entender esta crisis, hay que mirar los números del banco central."),
        ("pt", "Para os investidores, a queda foi uma surpresa total."),
        ("fr", "Seul un requin sur dix survit à sa première année."),
        ("de", "Manche Arbeiter verdienen heute weniger als vor zehn Jahren."),
        ("ar", "حصلت الشركة على دعم مالي كبير من الحكومة"),
        ("ar", "سقط الرجل على الأرض بعد الانفجار"),
        ("ar", "اصطدم كويكب بقطر عشرة كيلومترات بالأرض"),
        ("ar", "ومين يعرف الجواب في مدرسة البنين"),
        ("ar", "بعد صلاة المغرب خرج الناس"))}
    wrong = {"Pará", "Seoul", "English Channel", "Mali", "Earth", "Qatar", "Maine", "Benin", "Morocco"}
    oujda = en10("ar", "تقع مدينة وجدة في شرق المغرب")
    ok(not any(set(v) & wrong for v in f1.values()) and oujda == ["Morocco"],
       f"no everyday word is a place: 'Para entender' / 'Para os' (Pará), 'Seul un requin' (Seoul), 'Manche Arbeiter' (the "
       f"Channel) - a sentence's first word -, Arabic 'دعم مالي' financial (Mali), 'الأرض' the ground (Earth), 'بقطر' a diameter "
       f"(Qatar), 'ومين' who (Maine), 'البنين' boys (Benin), 'صلاة المغرب' the sunset prayer; 'وجدة' (Oujda) is no Jeddah, "
       f"'شرق المغرب' Morocco ({f1}, {oujda})")
    f2 = [en10("es", "La Alhambra de Granada recibe millones de visitantes."),
          en10("pt", "Em Salvador, o carnaval atrai milhões de pessoas."),
          en10("pt", "A cidade de Vitória fica no Espírito Santo."),
          en10("es", "El gobierno de Myanmar cerró la frontera ayer."),
          en10("de", "Die Fähre fährt von Long Island nach Manhattan.")]
    ok(f2[0] == ["Alhambra", "Granada"] and f2[1] == ["Salvador"] and "Victoria" not in f2[2] and "Vitória" in f2[2]
       and f2[3] == ["Myanmar"] and "Iceland" not in f2[4] and "Island" in f2[4],
       f"a right name stays: Granada (no Grenada), Salvador (no El Salvador), Vitória (no Victoria), Myanmar (no Burma), the run "
       f"'Island' of 'Long Island' (no Iceland) ({f2})")
    f4 = [en10("nl", "In Holland staan nog veel molens.", cap="Windmills in Holland at dawn"),
          en10("nl", "In Holland staan nog veel molens."),
          en10("es", "La Alhambra de Granada recibe millones de visitantes.", cap="The Alhambra palace in Granada at sunset"),
          en10("es", "El pintor Salvador Dalí vivió en Figueres.", cap="Salvador Dali painting in his studio")]
    ok(f4 == [["Holland"], ["Netherlands"], ["Alhambra", "Granada"], ["Salvador Dalí", "Figueres"]],
       f"the caption rule holds with the name said over the shot: 'Windmills in Holland' keeps Holland alone (no Netherlands "
       f"next to it), without the caption Netherlands alone; the Alhambra caption gives no Grenada, 'Salvador Dalí' no El "
       f"Salvador (the caption read with its accents off) ({f4})")
    ok(SP.english_name("Island", "de") == "Iceland" and SP.english_name("Island", "es") == ""
       and SP.english_name("Seul", "pt") == "Seoul" and SP.english_name("Seul", "fr") == ""
       and SP.english_name("Manche", "fr") == "English Channel" and SP.english_name("Manche", "de") == ""
       and SP.english_name("Rom", "de") == "Rome" and SP.english_name("Birmanie", "fr") == "Myanmar"
       and SP.english_name("França", "pt") == "France" and SP.english_name("Líbano", "es") == "Lebanon"
       and SP.english_name("بمصر", "ar") == "Egypt" and SP.english_name("فمالي", "ar") == "",
       "one table a language: 'Island' is Iceland in German only, 'Seul' Seoul in Portuguese only (French 'seul': alone), "
       "'Manche' the Channel in French only, 'Rom' Rome in German; Birmanie -> Myanmar (never CIAWF's Burma); França, Líbano "
       "still translated (towns of the same name: not the whole town file); Arabic 'بمصر' (in Egypt) read without its prefix")
    TES = ("La crisis empezó en el verano. Para entender esta crisis, hay que mirar los números del banco central y las cuentas "
           "de las familias.")
    project("ph-es", TES, [(1, "Para entender", "Los números del banco central", ["business people meeting office",
                                                                                  "office meeting finance"])], "Finanzas")
    reg, log, err = run("ph-es")
    ok(err is None and (reg.get("1") or {}).get("platform") == "library" and "no library clip names" not in log,
       f"in the fetch: the Spanish finance line names nothing ('Para entender' is no Pará) - a stock clip sharing its words fills "
       f"it as before x F2 (it refused every one: 'no library clip names Pará') ({(reg.get('1') or {}).get('title')})")

    # ================================================================ 11. x F2 note 4: the web try is a WEB search
    print("11. x F2 note 4: the photo step's web image try counts as a web search - the web image block after it never searches it "
          "again (nor takes the picture refused under the floor)")
    TW = "The Riva Aquarama glides past the pier. Its engine roars at dawn."
    WEB["Riva Aquarama gliding pier"] = {"title": "Riva Aquarama boat", "url": "https://web.example/riva_low.jpg"}
    project("ph-web2", TW, [(1, "The Riva Aquarama", "Riva Aquarama gliding past a pier", ["Riva Aquarama gliding pier"])],
            "Riva Aquarama", plan_extra={"any_license": True})
    SCORE["photo"][os.path.join("ph-web2", "media", "shot_1.jpg")] = 0.001
    reg, log, err = run("ph-web2")
    e11 = reg.get("1") or {}
    n11 = sum(1 for r in REC if r[:2] == ("web", "Riva Aquarama gliding pier"))
    ok(err is None and n11 == 1 and e11.get("url") != "https://web.example/riva_low.jpg",
       f"the photo step searched the web for 'Riva Aquarama gliding pier' and refused its picture under the floor (0.001): the "
       f"web image block after it never searches it again, nor puts that picture on the line ({n11} web searches, "
       f"{e11.get('platform')} {e11.get('url')})")
    project("ph-web3", "The Riva Aquarama harbour map shows the old docks.",
            [(1, "The Riva Aquarama", "Map of the Riva Aquarama harbour", ["Riva Aquarama harbour map"], "image")], "Riva Aquarama",
            plan_extra={"any_license": True})
    reg, log, err = run("ph-web3")
    n11b = sum(1 for r in REC if r[:2] == ("web", "Riva Aquarama harbour map"))
    ok(err is None and n11b == 1, f"an image shot whose web search found nothing: one web search for it, never two ({n11b})")
    keep_skip = F._Found.skip
    F._Found.skip = lambda self, kind, sid: (True, "") if kind == "commons" else keep_skip(self, kind, sid)
    try:
        project("ph-web4", TW, [(1, "The Riva Aquarama", "Riva Aquarama gliding past a pier", ["Riva Aquarama gliding pier"])],
                "Riva Aquarama", plan_extra={"any_license": True})
        SCORE["photo"][os.path.join("ph-web4", "media", "shot_1.jpg")] = 0.6
        reg, log, err = run("ph-web4")
    finally:
        F._Found.skip = keep_skip
    ok(err is None and (reg.get("1") or {}).get("platform") == "web-image" and "[photo step] photo instead of" in log
       and not any(r[0] == "commons" and r[1] == "Riva Aquarama gliding pier" for r in REC),
       f"a subject's Commons searches that keep finding nothing (skipped) never skip the photo step's web image try: each source "
       f"counts its own ({(reg.get('1') or {}).get('platform')})")
except Exception as e:                                          # noqa: BLE001
    import traceback
    traceback.print_exc()
    ok(False, f"the selftest itself crashed: {type(e).__name__}: {e}")
finally:
    subprocess.run = _run0
    os.chdir(ROOT)
    shutil.rmtree(TMP, ignore_errors=True)

print(f"\n{'ALL OK' if not N['bad'] else str(N['bad']) + ' FAILED'} ({N['ok'] + N['bad']} checks)")
sys.exit(1 if N["bad"] else 0)
