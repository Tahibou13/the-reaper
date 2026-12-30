"""The Reaper's own thumbnails self-test (studio/thumbmaker.py, `python -m studio.thumbnail make / use`, the page's API) - NO network call,
NO picture model by default (YTA_NO_GATE=1: the words / pixels / device paths; TM_GATE=1 also runs SigLIP when it is installed), and
nothing written outside its own scratch projects (removed at the end).

  .venv\\Scripts\\python.exe tools\\thumbmaker_selftest.py     -> "ALL OK (N checks)" or the first failed check
  TM_KEEP=1 ... keep the scratch projects (LOOK at their out/thumbnail/reaper/sheet.jpg);  TM_ALL=1 ... report every failed check

1. the words: number phrases ("GTA 6 in 2 Weeks" -> 2 WEEKS, never the 6 of GTA 6 / iPhone 17 / a bare year), the script's THUMBNAIL
   line -> the big number + two wordings, --words / --big / --no-big.
2. a plan project (14 synthetic pictures): 10 looks, 1920x1080 under 2 MB, the wordings take turns, a shot whose words name a gun /
   a text page / a black picture / a web screenshot never goes on, a duplicate picture counts once, the edit's gh_zoom spot becomes the
   detail circle (mapped to the right pixel through every crop), sheet / feed / pool / spec / assets; --only re-makes just one (another
   look, other words, another hero, a hand detail, no detail) in seconds; use -> Your thumbnails; the measured pool is reused until the
   plan changes; refusals (a render part, a vertical video, an unknown look / picture / number); a web photo of an odd size crops
   cleanly (float rounding never hands PIL a box below 0 - one such photo stopped all 10 of a member's thumbnails, 2026-11-09).
3. a video with no plan media: the finished video's frames.
4. the page's API (bare Flask app): make, use, the Thumbnail area's info; refusals.
5. the page texts in all 7 languages, the wiring (thumbs.js, thumbnail.py's console), CLAUDE.md, the What's new entry."""
import os as _yo, sys as _ys; _ys.path.insert(0, _yo.path.dirname(_yo.path.dirname(_yo.path.abspath(__file__))))  # licence: also when run by path
from yta_license import require as _yta_require; _yta_require()
import io, json, os, random, shutil, socket, subprocess, sys, time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
if os.environ.get("TM_GATE") != "1":
    os.environ["YTA_NO_GATE"] = "1"                                    # no picture model: the same result on every PC, no download


def _no_net(*a, **k):
    raise RuntimeError("a network call in the thumbmaker selftest")


socket.socket.connect = _no_net                                        # nothing here may reach the internet
socket.socket.connect_ex = _no_net
socket.create_connection = _no_net
socket.getaddrinfo = _no_net

from PIL import Image, ImageDraw                                       # noqa: E402
from studio import thumbnail as TH, thumbmaker as TM                   # noqa: E402

N, FAILED = [0], []
KEEP_GOING = os.environ.get("TM_ALL") == "1"
PROJ = TM.PROJ
PID = os.getpid()
SLUG, FSLUG, VSLUG = f"_tmtest_{PID}", f"_tmtest_{PID}_frames", f"_tmtest_{PID}_tall"
PART = f"{SLUG}_p1"
MADE_PROJ = not os.path.isdir(PROJ)


def ok(cond, what):
    N[0] += 1
    if not cond:
        if KEEP_GOING:
            FAILED.append(what); print(f"  FAIL {what}"); return False
        cleanup()
        raise SystemExit(f"FAILED: {what}")
    print(f"  ok  {what}")
    return True


def raises(fn, what, needle=""):
    try:
        fn()
    except TM.MakeError as e:
        return ok(needle.lower() in str(e).lower(), f"{what} (\"{str(e)[:90]}\")")
    return ok(False, f"{what} - it did not refuse")


def cleanup():
    if os.environ.get("TM_KEEP") == "1":
        print(f"  kept: {os.path.join(PROJ, SLUG)}  {os.path.join(PROJ, FSLUG)}")
        return
    for s in (SLUG, FSLUG, VSLUG, PART):
        shutil.rmtree(os.path.join(PROJ, s), ignore_errors=True)
    if MADE_PROJ and os.path.isdir(PROJ) and not os.listdir(PROJ):
        os.rmdir(PROJ)


def mp4(path, w, h, secs, src="mandelbrot"):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    lav = f"mandelbrot=s={w}x{h}:rate=25" if src == "mandelbrot" else f"color=c=0x203040:s={w}x{h}:rate=25"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", lav, "-t", str(secs), "-pix_fmt", "yuv420p", "-c:v", "libx264",
                    "-preset", "ultrafast", path], check=True, timeout=180)


def scene(seed, w=1920, h=1080, dark=False, text=False, dot=None):
    """a synthetic picture: a colour sky, hills, a few shapes (seeded); dark = almost black; text = a page of text lines; dot = a red
    disc at (x, y) - the detail a gh_zoom points at"""
    r = random.Random(seed)
    im = Image.new("RGB", (w, h))
    d = ImageDraw.Draw(im)
    top, bot = [r.randint(40, 255) for _ in range(3)], [r.randint(0, 200) for _ in range(3)]
    for y in range(h):
        k = y / h
        d.line((0, y, w, y), fill=tuple(int(a + (b - a) * k) for a, b in zip(top, bot)))
    for _ in range(9):
        x, y, s = r.randint(0, w), r.randint(h // 3, h), r.randint(60, 380)
        col = tuple(r.randint(0, 255) for _ in range(3))
        (d.ellipse if r.random() < 0.5 else d.rectangle)((x - s, y - s // 2, x + s, y + s // 2), fill=col, outline=(0, 0, 0), width=4)
    if text:
        im = Image.new("RGB", (w, h), (245, 245, 245))
        d = ImageDraw.Draw(im)
        for y in range(80, h - 60, 52):
            d.rectangle((120, y, w - 120 - r.randint(0, 600), y + 22), fill=(20, 20, 20))
    if dark:
        im = im.point(lambda v: v // 14)
    if dot:
        d = ImageDraw.Draw(im)
        x, y = dot
        d.ellipse((x - 40, y - 40, x + 40, y + 40), fill=(230, 20, 20), outline=(255, 255, 255), width=6)
    return im


try:
    # ------------------------------------------------------------------ 1. the words
    print("1. the words")
    for txt, want in [("GTA 6 in 2 Weeks: Everything You Need to Know", "2 WEEKS"), ("14 DAYS", "14 DAYS"), ("Top 10 Cars of 2026", "TOP 10"),
                      ("The 39 Images Rockstar Just Released", "39 IMAGES"), ("iPhone 17 Review", None), ("In 1971, a man vanished", None),
                      ("The $300 Million Heist", "$300 MILLION"), ("50% Off Everything", "50% OFF"), ("Windows 11 tricks", None),
                      ("GTA 6 Map Leaks", None), ("7 Secrets of the Deep", "7 SECRETS")]:
        ok(TM.number_phrase(txt) == want, f"number phrase of \"{txt}\" = {want}")

    base = os.path.join(PROJ, SLUG)
    os.makedirs(os.path.join(base, "media"), exist_ok=True)
    os.makedirs(os.path.join(base, "out"), exist_ok=True)
    json.dump({"id": SLUG, "slug": SLUG, "title": "The Lake Nobody Can Find", "options": {}}, open(os.path.join(base, "job.json"), "w"))
    open(os.path.join(base, "script.md"), "w", encoding="utf-8").write(
        "# The Lake Nobody Can Find\nTITLES: x\nTHUMBNAIL: \"7 SECRETS\" | The hidden door, nobody saw it | a lake at dawn under fog | "
        "circle: the red buoy\n\n## SCRIPT\nWords.\n")
    big, ws, _n = TM.derive_words(SLUG)
    ok(big == "7 SECRETS" and ws == ["THE HIDDEN DOOR", "NOBODY SAW IT"], f"THUMBNAIL line -> big \"{big}\" + wordings {ws}")
    big2, ws2, _n = TM.derive_words(SLUG, big="39 images", words="la dernière révélation|avant la sortie")
    ok(big2 == "39 IMAGES" and ws2 == ["LA DERNIÈRE RÉVÉLATION", "AVANT LA SORTIE"], "--big / --words win (accents kept, in capitals)")
    big3, ws3, _n = TM.derive_words(SLUG, no_big=True)
    ok(big3 is None and ws3 == ["7 SECRETS", "THE HIDDEN DOOR"], "--no-big: no separate number - the THUMBNAIL words take turns, big")

    # ------------------------------------------------------------------ 2. a plan project
    print("2. a plan project (14 synthetic pictures)")
    shots, srcs = [], {}
    musts = {1: "a lake at dawn under fog", 2: "a wooden boat on a lake", 3: "a man holding a gun by the shore", 4: "the old newspaper page",
             5: "the cave at night", 6: "the red buoy on the water", 7: "pine trees over the lake", 8: "pine trees over the lake",
             9: "a cabin in the woods", 10: "a fisherman on the pier", 11: "the lake from above", 12: "a storm over the hills",
             13: "a map of the valley", 14: "a website about the lake"}
    for i in range(1, 15):
        im = scene(i, text=(i == 4), dark=(i == 5), dot=(1500, 300) if i == 6 else None)
        if i == 8:
            im = scene(7)                                             # the same picture as shot 7
        if i == 9:
            im = scene(9, 1224, 810)                                  # a web photo of an odd size: its tile picture is 816x540
        im.save(os.path.join(base, "media", f"shot_{i}.jpg"), quality=90)
        s = {"id": i, "start": (i - 1) * 4.0, "kind": "screenshot" if i == 14 else "image", "queries": [musts[i]], "must_show": musts[i],
             "overlays": []}
        if i == 6:
            s["template"] = {"type": "gh_zoom", "x": 1500, "y": 300, "zoom": 2.4, "r": 110, "label": "THE BUOY"}
        shots.append(s)
    json.dump({"subject": "a hidden lake", "shots": shots}, open(os.path.join(base, "plan.json"), "w"))
    json.dump({"duration": 56, "words": [{"w": "lake", "s": 1.0, "e": 1.3}]}, open(os.path.join(base, "words.json"), "w"))
    mp4(os.path.join(base, "out", f"{SLUG}.mp4"), 640, 360, 2)

    # a crop never hands PIL a box below 0: picture sizes whose filling side comes out a hair short in float maths (816 * (420 / 816) < 420)
    bad = []
    for size, tw, th, look in [((816, 540), 420, 236, "grid tile"), ((675, 540), 402, 226, "film strip"), ((800, 533), 402, 226, "film strip"),
                               ((960, 406), 430, 430, "? circle"), ((283, 540), 314, 211, "mosaic"), ((303, 540), 320, 180, "pool sheet"),
                               ((1205, 678), 1920, 1080, "main picture")]:
        try:
            pic, tr = TM.cover(Image.new("RGB", size), tw, th, (0.5, 0.45))
            if pic.size != (tw, th) or min(tr[1], tr[2]) < 0:
                bad.append(f"{size[0]}x{size[1]} -> {tw}x{th} ({look}): {pic.size}, offsets {tr[1]:.3g}, {tr[2]:.3g}")
        except ValueError as e:
            bad.append(f"{size[0]}x{size[1]} -> {tw}x{th} ({look}): {e}")
    ok(not bad, "7 odd photo sizes crop cleanly (grid tile, film strip, ? circle, mosaic, pool sheet, main picture): float rounding never "
       "hands PIL a box below 0" + "".join(f"; {b}" for b in bad))

    said = []
    t0 = time.time()
    r = TM.make(SLUG, say=said.append)
    secs = time.time() - t0
    d = TM.folder(SLUG)
    files = sorted(f for f in os.listdir(d) if f[:2].isdigit())
    ok(len(files) == 10 and [f[3:-4] for f in files] == TM.LAYOUTS, f"10 thumbnails, one per look ({secs:.0f} s): {', '.join(files[:3])} ...")
    sizes = [Image.open(os.path.join(d, f)).size for f in files]
    ok(all(s == (1920, 1080) for s in sizes) and all(os.path.getsize(os.path.join(d, f)) < 2_000_000 for f in files),
       "every one 1920x1080, under YouTube's 2 MB")
    sp = r["specs"]
    ok(all(x["big"] == "7 SECRETS" for x in sp) and [x["line"] for x in sp[:4]] == ["THE HIDDEN DOOR", "NOBODY SAW IT"] * 2,
       "the number goes big on every one, the two wordings take turns")
    used = {x["hero"] for x in sp} | {t for x in sp for t in x["tiles"]}
    ok("s3" not in used, "the shot whose words name a gun never goes on a thumbnail")
    ok(not ({"s4", "s5"} & {x["hero"] for x in sp}), "the text page and the black picture are never a hero")
    pl = TM._j(os.path.join(d, "pool.json"))
    ok(pl and "s14" not in {it["id"] for it in pl["items"]}, "the web screenshot is left out of the pool")
    ok(not ({"s7", "s8"} <= used), "the same picture twice counts once (s7 / s8)")
    zr = next(x for x in sp if x["layout"] == "zoom_reveal")
    det = (TM._j(os.path.join(d, "spec.json"))["ranked"].get("s6") or {}).get("detail") or {}
    ok(zr["hero"] == "s6" and det.get("how") == "gh_zoom" and abs(det["x"] - 1500 / 1920) < 0.002 and abs(det["y"] - 300 / 1080) < 0.002,
       f"the edit's gh_zoom spot is the detail circle's spot (zoom look hero {zr['hero']}, x {det.get('x', 0):.3f}, y {det.get('y', 0):.3f})")
    ok(any("no picture model" in x for x in r["notes"]) and r["checked"] is False, "no picture model: a NOTE says LOOK yourself")
    for name in ("sheet.jpg", "feed.jpg", "pool.jpg", "spec.json"):
        ok(os.path.isfile(os.path.join(d, name)), f"{name} made")
    ok(0 < len(os.listdir(os.path.join(d, "assets"))) <= 4, "assets/: the best real pictures at full size (for Arena)")
    ok(all(x.get("reads") for x in sp), "the words read at YouTube's feed sizes on every one")

    # the detail lands on the right pixel through a crop (a 4K picture, any focus)
    big_im = Image.new("RGB", (3840, 2160), (30, 60, 90))
    ImageDraw.Draw(big_im).ellipse((3000 - 30, 600 - 30, 3000 + 30, 600 + 30), fill=(255, 0, 0))
    it = {"detail": {"x": 3000 / 3840, "y": 600 / 2160, "r": 30 / 2160}}
    for at in ((0.5, 0.5), (0.3, 0.4), (0.64, 0.5)):
        pic, tr = TM.cover(big_im, 1300, 700, TM._focus(it), at)
        x, y, _r = TM._detail_on(it, tr, big_im.size)
        px = pic.getpixel((int(min(1299, max(0, x))), int(min(699, max(0, y)))))
        ok(px[0] > 200 and px[1] < 60, f"the detail maps onto its own pixel after a crop (focus at {at})")

    # --only: one thumbnail again, in seconds
    t1 = {f: os.path.getmtime(os.path.join(d, f)) for f in files}
    time.sleep(1.1)
    said.clear()
    t0 = time.time()
    r2 = TM.make(SLUG, only=["2"], layout="neon", words="A WORD|B WORD", say=said.append)
    ok(time.time() - t0 < 30 and not any("measuring" in s for s in said), f"--only 2: {time.time() - t0:.1f} s, the measured pool reused")
    files2 = sorted(f for f in os.listdir(d) if f[:2].isdigit())
    ok("02_neon.jpg" in files2 and "02_polaroids.jpg" not in files2, "--layout: thumbnail 2 is now the neon look (the old file is gone)")
    ok(os.path.getmtime(os.path.join(d, "01_split_grid.jpg")) == t1["01_split_grid.jpg"], "the other thumbnails are left as they were")
    ok(r2["specs"][1]["line"] == "B WORD" and r2["words"] == ["A WORD", "B WORD"], "--words: thumbnail 2 takes the 2nd wording")
    # the member's crash (2026-11-09): the odd-sized web photo (shot 9) on all 6 tiles of the main picture + grid
    r4 = TM.make(SLUG, only=["1"], tiles=["s9"], say=said.append)
    s1 = r4["specs"][0]
    ok(r4["made"] == [1] and s1["tiles"] == ["s9"] and s1.get("file") == "01_split_grid.jpg" and os.path.isfile(os.path.join(d, s1["file"])),
       "--tiles s9: thumbnail 1 drawn with the odd-sized web photo on all 6 tiles (816x540 cropped to 420x236)")
    r3 = TM.make(SLUG, only=["3"], hero="s9", say=said.append)
    ok(r3["specs"][2]["hero"] == "s9", "--hero s9: thumbnail 3's main picture")
    TM.cli([SLUG, "--only", "10", "--detail", "960,540,80"])
    s10 = TM._j(os.path.join(d, "spec.json"))["specs"][9]
    ok(isinstance(s10.get("detail"), dict) and abs(s10["detail"]["x"] - 0.5) < 0.01, "--detail x,y,r: a hand-placed circle on thumbnail 10")
    TM.make(SLUG, only=["10"], detail=False, say=said.append)
    ok(TM._j(os.path.join(d, "spec.json"))["specs"][9].get("detail") is False and os.path.isfile(os.path.join(d, "10_zoom_reveal.jpg")),
       "--no-detail: the zoom look shows the ? callout instead")
    raises(lambda: TM.make(SLUG, only=["11"]), "--only 11 refused", "no thumbnail 11")
    raises(lambda: TM.make(SLUG, only=["1"], hero="s999"), "an unknown picture refused", "no picture s999")
    raises(lambda: TM.make(SLUG, layout="nope"), "an unknown look refused", "no look called nope")

    # use -> Your thumbnails
    p = TM.use(SLUG, 2)
    ok(os.path.basename(p) == "reaper_2.jpg" and any(t["name"] == "reaper_2.jpg" for t in TH.made(SLUG)),
       "use 2 -> out/thumbnail/reaper_2.jpg, listed under Your thumbnails")
    raises(lambda: TM.use(SLUG, 99), "use 99 refused", "no thumbnail 99")
    items = TM.page_items(SLUG)
    ok(items and len(items["items"]) == 10 and items["items"][0]["url"].startswith(f"/media/{SLUG}/out/thumbnail/reaper/") and items["feed"],
       "the page's list: 10 pictures, the feed check")

    # the pool is measured again only when the plan changes
    said.clear()
    TM.make(SLUG, say=said.append)
    ok(not any("measuring" in s for s in said), "a 2nd full make reuses the measured pool")
    time.sleep(1.1)
    pj = os.path.join(base, "plan.json")
    open(pj, "a").write(" ")
    said.clear()
    TM.make(SLUG, say=said.append)
    ok(any("measuring" in s for s in said), "the plan changed: the pictures are measured again")

    # refusals
    os.makedirs(os.path.join(PROJ, PART), exist_ok=True)
    raises(lambda: TM.make(PART), "a render part refused", "render part")
    vb = os.path.join(PROJ, VSLUG)
    os.makedirs(vb, exist_ok=True)
    json.dump({"id": VSLUG, "options": {"aspect": "9:16"}}, open(os.path.join(vb, "job.json"), "w"))
    raises(lambda: TM.make(VSLUG), "a vertical (9:16) video refused", "vertical")
    raises(lambda: TM.make("../x"), "a path instead of a project refused", "no project")

    # ------------------------------------------------------------------ 3. no plan: the finished video's frames
    print("3. a video with no plan media")
    fb = os.path.join(PROJ, FSLUG)
    os.makedirs(fb, exist_ok=True)
    json.dump({"id": FSLUG, "title": "Into the Fractal", "options": {}}, open(os.path.join(fb, "job.json"), "w"))
    mp4(os.path.join(fb, "out", f"{FSLUG}.mp4"), 1280, 720, 14)
    rf = TM.make(FSLUG, say=lambda *a: None)
    ff = sorted(f for f in os.listdir(TM.folder(FSLUG)) if f[:2].isdigit())
    ok(rf["kind"] == "frames" and len(ff) == 10 and all(x["hero"].startswith("f") for x in rf["specs"]),
       f"no plan: 10 thumbnails from the finished video's frames (heroes {', '.join(sorted({x['hero'] for x in rf['specs']}))})")

    # ------------------------------------------------------------------ 4. the page's API
    print("4. the page's API (bare Flask app)")
    from flask import Flask                                            # noqa: E402
    from app import thumbnail_api as TA                                # noqa: E402
    fa = Flask("tm_selftest")
    fa.register_blueprint(TA.bp)
    cl = fa.test_client()
    REL = f"{SLUG}/out/{SLUG}.mp4"
    j = cl.get("/api/thumbnail", query_string={"video": REL}).get_json()
    ok(j and j.get("reaper") and len(j["reaper"]["items"]) == 10, "GET /api/thumbnail: the Thumbnail area lists the Reaper's thumbnails")
    rr = cl.post("/api/thumbnail/reaper", json={"video": REL})
    jj = rr.get_json()
    ok(rr.status_code == 200 and len(jj["reaper"]["items"]) == 10 and jj["checked"] is False, "POST /api/thumbnail/reaper makes them (checked: false = LOOK)")
    ru = cl.post("/api/thumbnail/reaper/use", json={"video": REL, "n": 4})
    ok(ru.status_code == 200 and any(f["name"] == "reaper_4.jpg" for f in ru.get_json()["files"]), "POST /api/thumbnail/reaper/use: #4 joins Your thumbnails")
    ok(cl.post("/api/thumbnail/reaper/use", json={"video": REL, "n": 77}).status_code == 400, "use of a thumbnail that does not exist: 400")
    ok(cl.post("/api/thumbnail/reaper", json={"video": "../../etc/x.mp4"}).status_code == 400, "a path outside projects/: 400")

    # ------------------------------------------------------------------ 5. texts, wiring, docs
    print("5. the page texts, the wiring, the docs")
    langs = {}
    for lg in ("en", "de", "es", "pt-BR", "fr", "nl", "ar"):
        langs[lg] = json.load(open(os.path.join(ROOT, "app", "static", "i18n", f"{lg}.json"), encoding="utf-8"))
    need = [f"thumbs.look.{k}" for k in TM.LAYOUTS] + [f"thumbs.{k}" for k in ("reaper_title", "reaper_sub", "reaper_make", "reaper_again",
            "reaper_making", "reaper_ready", "reaper_ready_nocheck", "reaper_n", "reaper_small", "reaper_use", "reaper_used", "reaper_feed",
            "reaper_change", "ai_title")]
    ok(all(k in langs[lg] for lg in langs for k in need), f"all 7 languages have the {len(need)} page texts (every look named)")
    ok(all("{n}" in langs[lg]["thumbs.reaper_used"] and "{look}" in langs[lg]["thumbs.reaper_n"] for lg in langs), "their {params} are kept")
    ok(all("The Reaper" in langs[lg]["thumbs.reaper_title"] and "Arena" in langs[lg]["thumbs.ai_title"] for lg in langs),
       "The Reaper and Arena stay English in every language")
    js = open(os.path.join(ROOT, "app", "static", "thumbs.js"), encoding="utf-8").read()
    ok("/api/thumbnail/reaper" in js and "/api/thumbnail/reaper/use" in js and "thumbs.look.${it.layout}" in js, "thumbs.js: the button, Use this one, the look names")
    tsrc = open(os.path.join(ROOT, "studio", "thumbnail.py"), encoding="utf-8").read()
    ok('cmd in ("make", "use")' in tsrc and "thumbmaker" in tsrc, "python -m studio.thumbnail make / use")
    from tools._docs import docs_text               # CLAUDE.md + the .claude/skills (this part: the thumbnails skill)
    md = docs_text()
    ok("studio.thumbnail make" in md and "thumbnail use" in md, "the docs tell Claude about make / use")
    wn = json.load(open(os.path.join(ROOT, "library", "whatsnew.json"), encoding="utf-8"))
    wn = wn if isinstance(wn, list) else wn.get("entries", [])
    e_ = next((e for e in wn if "reaper-thumbnails" in str(e.get("id"))), {})
    ok(e_ and e_["title"].startswith("New:") and e_.get("try") and not any(x in json.dumps(e_) for x in (".py", "studio.", "/api/", "--")),
       "the What's new entry is there, in plain words (no commands)")
finally:
    cleanup()

if FAILED:
    print(f"FAILED {len(FAILED)} of {N[0]}: " + "; ".join(FAILED))
    sys.exit(1)
print(f"ALL OK ({N[0]} checks)")
