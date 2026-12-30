"""A shot the footage search found nothing for is never drawn as a card of words, and the page's review always sends it to the
redo (2026-11-23, channel-test item 7: the owner's first Link video rendered 21 of its 273 shots as full-screen cards that SHOWED
the shot's footage description - "Wikipedia page for recreational trawler design", "Steeler Ocean steel trawler anchored in
harbor" -, 10 of them in one 100-s stretch, and none of them carried a 'miss' mark: the Autopilot's review redo never searched
them again. The owner, the same day: "these text cards, i have no clues why they are still an issue on V5 ... get it sorted out
definitely" - the shots WITH a template of their own still showed their must_show: 34 cards in his 21-minute video).

    .venv\\Scripts\\python.exe tools\\no_footage_selftest.py      -> "ALL OK (N checks)" or the failed checks (exit 1)

1. the owner's case: a no-footage shot whose must_show is a description of the footage - the shot before runs on over it
   ("[build] WARNING shot N: no footage - held shot M (never its search or a line as a card)"), the description is nowhere on the
   page, plan.json / sources.json are never written; nothing in hf_build can write such words any more (no_footage_words ... gone)
2. a run of no-footage shots longer than the shot before: shared - the shot before holds the first half, from the run's middle
   the shot after takes the stage (its picture from there to its own end), no card anywhere, the build log names every shot
3. what keeps a card: a shot's own card, a plan card with words; a page with no footage at all: no card of words - the style's
   backdrop loop plays there and hf/holds.json lists it; a no-footage shot between two plan cards: the card before runs on
4. review.split: a planned website screenshot whose page file is not there goes to the redo list (nofile.json -> merge's hard
   'no footage' row, route redo); one with its page is still left out of the review (a page of text by design)
5. the assembly line (studio.assembly Line - a fake 2-part project, the agents faked, every shot they look at fine): each part's
   review hands EVERY no-footage shot to its redo (a 'nothing found' one, a website page that never came), and the redo marks
   each 'miss' with new searches
6. the page's AI check (app/jobs.py auto_qc - the owner's video ran there: it redid only the clips the check flagged, capped at
   30%, never a shot with no footage): every shot with no footage joins the redo fetch, outside the cap, with the searches a
   reviewer would write (review redo --plan-only --hard); also with no AI result, and with the AI check turned off (redo_empty);
   a video where every shot has footage: the flagged clips only, as before
7. What's new: the Fix: entry at the Fix block's head run, its title, plain words
8. no-footage shots WITH a template of their own (the owner's 34: "FLOPPER STOPPERS", "Hull speed", "1.55 M"): held all the same -
   no card; an overlay comes over the held picture, a template with a backdrop gets the held picture only as its backdrop (its copy
   plays on from the frame the holder shows), one whose picture is its subject (a split doc, a photo card) is skipped: its title /
   caption and the must_show are nowhere on the page
9. the hold's edges (real build(), real norm_video, 4-s clips): after a template card / a plan card, a long run to a photo, the
   page's first and last shots, a long run between two clips, a photo before a long run - no card of a no-footage shot, a clip
   never plays longer than norm_video can stretch it (no 'still short'), the rest goes to the other picture or the backdrop loop
10. a holder's own template keeps its own cut: a value plate over 3 held shots ends at its own shot's end
11. a no-footage shot no hold covered (the hold skipped): nothing drawn, never a card - only a "card" of its own is
12. captions: a shot held by a picture keeps its captions; a no-footage shot over the backdrop has none
13. a no-footage shot after a template card, a clip after it: it takes the clip; a GTA 6 video's no-footage shot with a template
    goes to the gap tier first
14. the page build (app/jobs.py s_build): the shots with no footage get a clip of the job's own first - `studio.review fill` before
    studio.slice (never on a GTA 6 video, nothing to do when every shot has footage, a fill that fails is said and the build goes
    on) - and every hold's "[build] WARNING" line reaches job.log
No network, no model, no agent: a temp projects folder - this PC's projects, library and notes are never read or written."""
import os as _yo, sys as _ys; _ys.path.insert(0, _yo.path.dirname(_yo.path.dirname(_yo.path.abspath(__file__))))  # licence: also when run by path
from yta_license import require as _yta_require; _yta_require()
import contextlib, glob, html, io, json, os, re, shutil, socket, subprocess, sys, tempfile, wave

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
try:
    sys.stdout.reconfigure(encoding="utf-8", errors="backslashreplace")
except Exception:                                              # noqa: BLE001
    pass
os.environ["YTA_NO_GATE"] = "1"
os.environ["YTA_FETCH_NO_SHEETS"] = "1"
os.environ["YTA_SCRIPT_LAB"] = tempfile.mkdtemp(prefix="yta_nofootage_lab_")
TMP = tempfile.mkdtemp(prefix="yta_no_footage_selftest_")
os.environ.update(YTA_GEMKEYS_ENV=os.path.join(TMP, "_none.env"), YTA_GEMKEYS_DIR=os.path.join(TMP, "_gemkeys"))


def _no_net(*a, **k):
    raise RuntimeError("a network call in the no-footage selftest")


socket.socket.connect = _no_net
from studio import hf_build as HB, review as RV, gate as G, assembly as AS   # noqa: E402
from studio import motion as M                                 # noqa: E402

G.warm = lambda: None                                          # (no picture-check model: every kept clip carries fetch's own score)
G.score = lambda path, texts: 0.5
N, BAD = [0], []


def ok(cond, what, more=""):
    N[0] += 1
    if cond:
        print(f"  ok  {what}")
    else:
        BAD.append(what)
        print(f"FAIL  {what}" + (f"\n      {more}" if more else ""))


def quiet(fn, *a, **k):
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        r = fn(*a, **k)
    return r, out.getvalue()


NONE = {"platform": "none", "file": None, "kind": "card", "from": 0, "to": 0, "searched": 1763300000}   # (fetch: NOTHING FOUND)
CLIP = os.path.join(TMP, "clip.mp4")
CLIP4 = os.path.join(TMP, "clip4.mp4")
PHOTO = os.path.join(TMP, "photo.jpg")
for p_, d_ in ((CLIP, 8), (CLIP4, 4)):
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", f"testsrc2=s=640x360:r=25:d={d_}", "-c:v", "libx264", "-preset",
                    "ultrafast", "-pix_fmt", "yuv420p", p_], check=True)
from PIL import Image                                          # noqa: E402
Image.new("RGB", (1600, 900), (120, 130, 140)).save(PHOTO)
DESC = "Wikipedia page for recreational trawler design"         # (the owner's video: a description of the footage to find)


# the test templates (the shapes of the owner's style's: kinetic_tag, value_plate, split_doc, photo_card - studio/motion_signal3.py
# is not shipped, so the suite brings its own): an overlay, one with a backdrop, two whose picture is their subject
def nft_tag(ctx, t0, dur, text, bg=None):
    """an overlay: its words over whatever is under it"""
    ctx.clip(f'<div class="nftag">{html.escape(text)}</div>', t0, dur, 12)


def nft_plate(ctx, t0, dur, bg, value, sub=""):
    """a value plate: a copy of the footage under it (its bg), its value on top"""
    ctx.bg(bg, t0, dur)
    ctx.clip(f'<div class="nfplate"><b>{html.escape(str(value))}</b><i>{html.escape(sub)}</i></div>', t0, dur, 12)


def nft_split(ctx, t0, dur, img, title, bullets):
    """a split doc: its picture IS its subject (a diagram / a document), its title beside it"""
    ctx.clip(f'<div class="nfsplit"><img src="{ctx.media(img)}"/><h1>{html.escape(title)}</h1></div>', t0, dur, 12)


def nft_photo(ctx, t0, dur, img, caption):
    """a photo card: its photo IS its subject, its caption under it"""
    ctx.clip(f'<div class="nfphoto"><img src="{ctx.media(img)}"/><p>{html.escape(caption)}</p></div>', t0, dur, 12)


M.nft_tag, M.nft_plate, M.nft_split, M.nft_photo = nft_tag, nft_plate, nft_split, nft_photo
TPL = dict(motion=True, burns=0, wipes=0, glitch=False, icons=False, money_rain=False)   # (a page with templates, no flashes)


def project(slug, sents, shots, foot, dur, web=(), photo=(), clip=None, **plan_keys):
    """projects/<slug> in the temp folder: words.json (sents = [(text, start)], a word every 0.3 s), a silent voice-over, plan.json
    and sources.json (foot = the shot ids with a clip of their own - clip: its file, the 8-s test clip by default; photo = the ids
    with a photo; web = planned website screenshots whose page file is missing; every other shot 'nothing found')"""
    pd = os.path.join("projects", slug)
    shutil.rmtree(pd, ignore_errors=True)
    os.makedirs(os.path.join(pd, "media"))
    words = []
    for txt, t0 in sents:
        words += [{"w": w, "s": round(t0 + k * 0.3, 2), "e": round(t0 + k * 0.3 + 0.26, 2)} for k, w in enumerate(txt.split())]
    wav = os.path.abspath(os.path.join(pd, "voice.wav"))
    with wave.open(wav, "wb") as wf:
        wf.setnchannels(1); wf.setsampwidth(2); wf.setframerate(16000); wf.writeframes(b"\0\0" * int(16000 * dur))
    json.dump({"words": words, "duration": dur, "audio": wav}, open(os.path.join(pd, "words.json"), "w", encoding="utf-8"))
    json.dump({"options": {}}, open(os.path.join(pd, "job.json"), "w", encoding="utf-8"))
    for s in shots:
        s.setdefault("overlays", [])
        s.setdefault("kind", "video")
    plan = dict({"subject": "trawlers", "da": {"accent": "#F5A524", "background": "#0B1220", "text": "#FFFFFF"}, "captions": False,
                 "ms_marked": True, "shots": shots}, **plan_keys)
    json.dump(plan, open(os.path.join(pd, "plan.json"), "w", encoding="utf-8"), indent=1)
    reg = {}
    for s in shots:
        if s["id"] in foot:
            shutil.copy(clip or CLIP, os.path.join(pd, "media", f"shot_{s['id']}.mp4"))
            reg[str(s["id"])] = {"platform": "youtube", "file": f"media/shot_{s['id']}.mp4", "kind": "video", "from": 0, "to": 8,
                                 "title": "a test clip", "channel": "test", "id": f"v{s['id']}", "query": "trawler at sea",
                                 "match": 0.02}
        elif s["id"] in photo:
            shutil.copy(PHOTO, os.path.join(pd, "media", f"shot_{s['id']}.jpg"))
            reg[str(s["id"])] = {"platform": "wikimedia", "file": f"media/shot_{s['id']}.jpg", "kind": "image", "from": 0, "to": 0}
        elif s["id"] in web:
            reg[str(s["id"])] = {"platform": "web", "file": f"media/shot_{s['id']}.png", "kind": "image", "from": 0, "to": 0,
                                 "query": s.get("url") or "https://example.invalid/page"}   # (its page file never came / is gone)
        elif s.get("kind") != "card":
            reg[str(s["id"])] = dict(NONE)
    json.dump(reg, open(os.path.join(pd, "sources.json"), "w", encoding="utf-8"))
    return words


def build(slug):
    """hf_build.build -> (the page, what it printed)"""
    pd = os.path.join("projects", slug)
    shutil.rmtree(os.path.join(pd, "hf"), ignore_errors=True)
    _, said = quiet(HB.build, slug)
    return open(os.path.join(pd, "hf", "index.html"), encoding="utf-8").read(), said


def holds(slug):
    try:
        return json.load(open(os.path.join("projects", slug, "hf", "holds.json"), encoding="utf-8"))
    except (OSError, ValueError):
        return None


def els_of(page, sid):
    """the page's own elements of shot sid (its picture / card: id="s<sid>") -> [{tag, cls, start, dur, src, ms, line}]"""
    out = []
    for ln in page.splitlines():
        m = re.match(rf'\s*<(video|img|div) id="s{sid}" class="([^"]*)"[^>]*', ln)
        if m:
            g = lambda a: (re.search(rf'{a}="([^"]*)"', m.group(0)) or [None, None])[1]
            out.append({"tag": m.group(1), "cls": m.group(2), "start": float(g("data-start") or 0), "dur": float(g("data-duration") or 0),
                        "src": g("src"), "ms": g("data-media-start"), "line": ln})
    return out


def card_text(page, sid):
    e = [x for x in els_of(page, sid) if "card" in x["cls"].split()]
    return " / ".join(re.findall(r'<div class="ln">(.*?)</div>', e[0]["line"])) if e else None


def cards(page):
    """the ids of every full-screen card element on the page"""
    return [int(x) for x in re.findall(r'<div id="s(\d+)" class="clip card"', page)]


def tpl_el(page, cls):
    """the template element whose first child has class cls -> (data-start, data-duration) or None"""
    m = re.search(r'<div id="\w+" class="clip tpl[^"]*" data-start="([\d.]+)" data-duration="([\d.]+)"[^>]*><div class="' + cls + '"', page)
    return (float(m.group(1)), float(m.group(2))) if m else None


def bytes_of(*p):
    return [open(x, "rb").read() for x in p]


os.chdir(TMP)
try:
    # ------------------------------------------------------------------------------------------------------------------------
    print("1. the owner's case: a no-footage shot whose must_show describes the footage to find")
    SL = "_nf_owner"
    SENTS = [("Steel trawlers were built to cross oceans.", 0.3), ("Designers drew them for comfort, not speed.", 5.2),
             ("Owners still pick them for long passages.", 9.4)]
    SHOTS = [{"id": 1, "start": 0.0, "queries": ["steel trawler at sea"], "must_show": "a steel trawler at sea"},
             {"id": 2, "start": 5.0, "queries": ["recreational trawler design wikipedia"], "must_show": DESC},
             {"id": 3, "start": 9.2, "queries": ["trawler long passage"], "must_show": "a trawler on a long passage"}]
    words = project(SL, SENTS, json.loads(json.dumps(SHOTS)), {1, 3}, 13.0)
    pd = os.path.join("projects", SL)
    before = bytes_of(os.path.join(pd, "plan.json"), os.path.join(pd, "sources.json"))
    gone = [n for n in ("no_footage_words", "line_words", "card_words", "ms_search", "planned_captions") if hasattr(HB, n)]
    ok(not gone, f"nothing in hf_build can write a footage description or a line as a card any more ({gone or 'all gone'})")
    page, said = build(SL)
    ok(DESC not in html.unescape(page) and card_text(page, 2) is None and not els_of(page, 2),
       f"the description is nowhere on the page, shot 2 draws no card or picture of its own ({[x['line'][:90] for x in els_of(page, 2)]})")
    e1 = els_of(page, 1)
    ok(len(e1) == 1 and e1[0]["tag"] == "video" and abs(e1[0]["start"] + e1[0]["dur"] - 9.2) < 0.01,
       f"shot 1's clip runs on over shot 2, to its end at 9.20 s ({[(x['start'], x['dur']) for x in e1]})")
    ok("[build] WARNING shot 2: no footage - held shot 1 (never its search or a line as a card)" in said,
       "the build log names it: 'WARNING shot 2: no footage - held shot 1 (never its search or a line as a card)'", said[-700:])
    ok(bytes_of(os.path.join(pd, "plan.json"), os.path.join(pd, "sources.json")) == before,
       "plan.json and sources.json are never written by the build (the next build decides again)")
    hj = holds(SL)
    ok(hj == {"held": {"2": 1}, "backdrop": [], "t": {"2": [5.0, 9.2]}},
       f"hf/holds.json says it: shot 2 holds shot 1's picture, 5.0-9.2 s, no backdrop ({hj})")

    # ------------------------------------------------------------------------------------------------------------------------
    print("2. a long run of no-footage shots: the shot before and the shot after share it")
    SL2 = "_nf_long"
    SENTS2 = [("The yard launched the hull in spring.", 0.3), ("Then nothing came for twenty seconds of the film.", 4.3),
              ("Engines went in during the summer.", 9.3), ("The deck was laid by hand.", 14.3), ("Trials followed in the fall.", 19.3),
              ("She left for her first crossing.", 24.3)]
    SHOTS2 = [{"id": 1, "start": 0.0, "queries": ["hull launch"], "must_show": "the hull launch"}]
    SHOTS2 += [{"id": i, "start": 4.0 + (i - 2) * 5.0, "queries": [f"yard work {i}"], "must_show": f"Shipyard photo gallery page {i}"}
               for i in range(2, 6)]
    SHOTS2 += [{"id": 6, "start": 24.0, "queries": ["first crossing"], "must_show": "her first crossing"}]
    project(SL2, SENTS2, json.loads(json.dumps(SHOTS2)), {1, 6}, 28.5)
    page, said = build(SL2)
    up = html.unescape(page)
    ok(not any(f"Shipyard photo gallery page {i}" in up for i in range(2, 6)) and not any(card_text(page, i) for i in range(2, 7)),
       "no description and no card anywhere on the page")
    e1, e4 = els_of(page, 1), els_of(page, 4)
    ok(len(e1) == 1 and abs(e1[0]["start"] + e1[0]["dur"] - 14.0) < 0.01,
       f"the run (4-24 s) is longer than shot 1 (4 s): shot 1's clip holds its first half - to shot 3's end at 14.00 s "
       f"({[(x['start'], x['dur']) for x in e1]})")
    ok(len(e4) == 1 and e4[0]["tag"] == "video" and e4[0]["start"] + e4[0]["dur"] > 27.5 and e4[0]["start"] <= 14.0
       and not els_of(page, 6) and not els_of(page, 5),
       f"from the run's middle (shot 4 at 14 s) shot 6's picture takes the stage, to shot 6's end - one element; shots 5 and 6 draw "
       f"none of their own ({[(x['start'], x['dur'], x['src']) for x in e4]})")
    ok(all(f"[build] WARNING shot {i}: no footage - held shot {m} (never its search or a line as a card)" in said
           for i, m in ((2, 1), (3, 1), (4, 6), (5, 6)))
       and "[build] shot 6: its picture starts on shot 4's cut (shot 4 has no footage - it holds this picture)" in said,
       "the build log names every held shot and whose picture it shows", said[-900:])

    # ------------------------------------------------------------------------------------------------------------------------
    print("3. what keeps a card - and what a page with no footage at all shows")
    SL3 = "_nf_cards"
    SENTS3 = [("A trawler burns little fuel.", 0.3), ("Range matters more than speed.", 4.3), ("Most owners cruise slowly.", 8.3),
              ("That is the whole idea.", 12.3)]
    SHOTS3 = [{"id": 1, "start": 0.0, "queries": ["trawler at sea"], "must_show": "a trawler at sea"},
              {"id": 2, "start": 4.0, "queries": ["trawler range"], "must_show": "Range chart page",
               "card": {"text": "3,000 nautical miles"}},                          # (its own card: drawn as designed)
              {"id": 3, "start": 8.0, "kind": "card", "card": {"text": "Slow is the point"}},   # (a plan card with words)
              {"id": 4, "start": 12.0, "queries": ["trawler cruising"], "must_show": "a trawler cruising"}]
    project(SL3, SENTS3, json.loads(json.dumps(SHOTS3)), {1, 4}, 15.5)
    page, said = build(SL3)
    ok(card_text(page, 2) == "3,000 nautical miles" and card_text(page, 3) == "Slow is the point",
       f"a shot's own card and a plan card with words stay ({card_text(page, 2)!r}, {card_text(page, 3)!r})")
    SL3b = "_nf_none_at_all"
    SHOTS3b = [{"id": 1, "start": 0.0, "queries": ["harbour at dawn"], "must_show": "The harbour at dawn"},
               {"id": 2, "start": 4.0, "queries": ["fishing boats harbour b-roll"], "must_show": "fishing boats harbour b-roll",
                "ms_search": True},
               {"id": 3, "start": 8.0, "queries": ["fish market"], "must_show": "fish market", "ms_search": True}]
    SENTS3b = [("Every morning the harbour wakes up early.", 0.3), ("The boats come back before sunrise.", 4.3),
               ("Traders wait on the quay.", 8.3)]
    project(SL3b, SENTS3b, json.loads(json.dumps(SHOTS3b)), set(), 11.5)
    page, said = build(SL3b)
    up = html.unescape(page)
    e1 = els_of(page, 1)
    ok(not cards(page) and not any(t in up for t in ("The harbour at dawn", "fishing boats", "fish market", "wakes up early",
                                                       "before sunrise", "wait on the quay")),
       f"no footage anywhere: no card of words - no must_show, no search and no line on the page (cards: {cards(page)})")
    ok(len(e1) == 1 and "bgvid" in e1[0]["cls"].split() and e1[0]["src"] == "media/s1bg.mp4" and abs(e1[0]["start"] + e1[0]["dur"] - 11.9) < 0.01
       and not els_of(page, 2) and not els_of(page, 3) and os.path.isfile(os.path.join("projects", SL3b, "hf", "media", "s1bg.mp4")),
       f"the style's backdrop loop plays there instead (one element, 0 - 11.9 s, a library/bg loop) ({[(x['cls'], x['start'], x['dur'], x['src']) for x in e1]})")
    hj = holds(SL3b)
    ok(hj and hj.get("held") == {"1": None, "2": None, "3": None} and hj.get("backdrop") == [[0.0, 11.9, [1, 2, 3]]]
       and "[build] WARNING shot 2: no footage - nothing to hold: the style's backdrop loop there (never its search or a line as a "
           "card)" in said,
       f"hf/holds.json lists them: no picture held, the backdrop 0 - 11.9 s over shots 1-3; the build log says so ({hj})", said[-600:])
    SL3c = "_nf_between_cards"
    SHOTS3c = [{"id": 1, "start": 0.0, "kind": "card", "card": {"text": "Slow is the point"}},
               {"id": 2, "start": 4.0, "queries": ["trawler range"], "must_show": "Range chart page"},
               {"id": 3, "start": 8.0, "kind": "card", "card": {"text": "That is the whole idea"}},
               {"id": 4, "start": 12.0, "queries": ["trawler cruising"], "must_show": "a trawler cruising"}]
    project(SL3c, SENTS3, json.loads(json.dumps(SHOTS3c)), {4}, 15.5)
    page, said = build(SL3c)
    c1 = [x for x in els_of(page, 1) if "card" in x["cls"].split()]
    ok(c1 and abs(c1[0]["start"] + c1[0]["dur"] - 8.0) < 0.01 and not els_of(page, 2) and card_text(page, 3) == "That is the whole idea"
       and "Range chart page" not in html.unescape(page) and "[build] WARNING shot 2: no footage - held shot 1" in said,
       f"a no-footage shot between two plan cards: the card before runs on over it, to 8.00 s - never its must_show "
       f"({[(x['start'], x['dur']) for x in c1]}, {card_text(page, 3)!r})", said[-500:])

    # ------------------------------------------------------------------------------------------------------------------------
    print("4. review.split: a website page that never came goes to the redo list")
    SL4 = "_nf_web"
    SHOTS4 = [{"id": 1, "start": 0.0, "queries": ["trawler at sea"], "must_show": "a trawler at sea"},
              {"id": 2, "start": 4.0, "kind": "screenshot", "url": "https://example.invalid/trawler", "queries": ["trawler design"],
               "must_show": DESC, "layout": "full"},             # (drawn full-frame: split left it out with the pages - item 7)
              {"id": 3, "start": 8.0, "kind": "screenshot", "url": "https://example.invalid/hull", "queries": ["hull design"],
               "must_show": "Hull design page"},
              {"id": 4, "start": 12.0, "queries": ["trawler cruising"], "must_show": "a trawler cruising"}]
    project(SL4, SENTS3, json.loads(json.dumps(SHOTS4)), {1, 4}, 15.5, web={2, 3})
    Image.new("RGB", (1280, 1800), (250, 250, 250)).save(os.path.join("projects", SL4, "media", "shot_3.png"))   # (shot 3's page is there)
    made, _ = quiet(RV.split, SL4, quiet=True)
    rv = RV._rv(os.path.join("projects", SL4))
    nof = json.load(open(os.path.join(rv, "nofile.json"), encoding="utf-8"))
    looked = sorted(int(k) for f in glob.glob(os.path.join(rv, "b*.json")) if re.fullmatch(r"b\d+\.json", os.path.basename(f))
                    for k in json.load(open(f, encoding="utf-8")))
    ok(nof == [2] and 2 not in looked,
       f"shot 2 (a website screenshot whose page file is not there) is in nofile.json - never a sheet; shot 3 (its page is there) is "
       f"not (nofile {nof}, reviewed {looked})")
    for f in glob.glob(os.path.join(rv, "b*.json")):
        if re.fullmatch(r"b\d+\.json", os.path.basename(f)):
            json.dump([{"id": int(i), "ok": True} for i in json.load(open(f, encoding="utf-8"))],
                      open(f[:-5] + ".result.json", "w", encoding="utf-8"))
    bad, _ = quiet(RV.merge, SL4, quiet=True)
    r2 = [r for r in bad if r["id"] == 2]
    ok(r2 and r2[0]["severity"] == "hard" and r2[0]["problem"] == "no footage" and r2[0]["route"] == "redo",
       f"merge: a hard 'no footage' row, route redo ({r2})")

    # ------------------------------------------------------------------------------------------------------------------------
    print("5. the Autopilot / page path: each part's review hands every no-footage shot to its redo")
    SL5 = "_nf_line"
    SENTS5 = [(f"Line number {i} of the trawler video says something new.", (i - 1) * 4.0 + 0.3) for i in range(1, 9)]
    SHOTS5 = [{"id": i, "start": (i - 1) * 4.0, "queries": [f"trawler shot {i}"], "must_show": f"trawler detail {i}"} for i in range(1, 9)]
    SHOTS5[2].update(kind="screenshot", url="https://example.invalid/trawler", must_show=DESC, layout="full")   # 3: its page never came
    SHOTS5[5]["must_show"] = "Steeler Ocean steel trawler anchored in harbor"                          # 6: nothing found
    SHOTS5[6]["must_show"] = "Shipyard photo gallery page"                                             # 7: nothing found
    project(SL5, SENTS5, json.loads(json.dumps(SHOTS5)), {1, 2, 4, 5, 8}, 32.5, web={3})
    line = AS.Line(SL5, parts=2)
    asked = []

    def agents_done(k, kind, files, results=None, headless=True):   # (the agents: every shot they look at is fine)
        asked.append((k, kind, len(files)))
        for f in files:
            bj = f[:-len(".prompt.md")] + ".json"
            json.dump([{"id": int(i), "ok": True} for i in json.load(open(bj, encoding="utf-8"))],
                      open(f[:-len(".prompt.md")] + ".result.json", "w", encoding="utf-8"))
        return True
    line.agents_done = agents_done
    parts = {k: set(line.ids(k)) for k in (1, 2)}
    for k in (1, 2):
        quiet(line.review, k)
    want = {3, 6, 7}
    got = {k: set(line.st[k].get("misses") or []) for k in (1, 2)}
    ok(all(got[k] == want & parts[k] for k in (1, 2)) and all(line.st[k]["state"] == ("reviewed" if want & parts[k] else "redone")
                                                               for k in (1, 2)),
       f"each part's review: its no-footage shots go to its redo - parts {parts}, misses {got}, states "
       f"{ {k: line.st[k]['state'] for k in (1, 2)} }")
    tg = {}
    for k in (1, 2):
        if line.st[k]["state"] == "reviewed":
            tg[k], _ = quiet(line.redo_targets, k)
    plan5 = {s["id"]: s for s in json.load(open(os.path.join("projects", SL5, "plan.json"), encoding="utf-8"))["shots"]}
    ok(sorted(i for t in tg.values() for i in t) == sorted(want) and all(plan5[i].get("miss") == "hard" for i in want)
       and all(plan5[i].get("queries") for i in want),
       f"the redo takes them: each marked 'miss' (hard) with its searches ({tg}, "
       f"{ {i: (plan5[i].get('miss'), plan5[i].get('queries')[:2]) for i in sorted(want)} })")
    RV.SUB = ""

    # ------------------------------------------------------------------------------------------------------------------------
    print("6. the page's AI check (app/jobs.py auto_qc - the owner's video): every shot with no footage goes to the redo")
    from app import jobs as J                                   # noqa: E402
    from studio import headless as H                            # noqa: E402
    SL6 = "_nf_page"
    SHOTS6 = [{"id": i, "start": (i - 1) * 4.0, "queries": [f"trawler shot {i}"], "must_show": f"trawler detail {i}"} for i in range(1, 7)]
    SHOTS6[2]["must_show"] = "Steeler Ocean steel trawler anchored in harbor"                                    # 3: nothing found
    SHOTS6[4].update(kind="screenshot", url="https://example.invalid/trawler", must_show=DESC, layout="full")    # 5: its page never came
    SENTS6 = [(f"Line {i} of the page video says what the shot shows.", (i - 1) * 4.0 + 0.3) for i in range(1, 7)]
    LOGS, RUNS, ROT, SF, feed = [], [], [], [], {}
    real6 = (J.PROJ, J.save, J.stage, J.log, J.run_proc, J.rotate_queries, J.s_fetch, H.available)

    def proc(j, args, cwd=None, poll=None, interval=3.0, filt=None, step=None):
        RUNS.append(list(args))
        if "redo" in args and "--plan-only" in args:           # (review redo, in this temp folder - never the real projects)
            k_ = args.index("redo")
            _, said_ = quiet(RV.redo, args[k_ + 1], [int(x) for x in args[k_ + 2].split(",")], False, "--hard" in args)
            LOGS.extend(l for l in said_.splitlines() if filt is None or filt(l))
            return 0
        for l in feed.get("agents" if "studio.review" in args else "gemini", []):
            if filt is None or filt(l):
                LOGS.append(l)
        return 0
    J.PROJ = os.path.abspath("projects")
    J.save, J.stage, J.log, J.run_proc = (lambda j: None), (lambda j, *a, **k: None), (lambda j, m: LOGS.append(m)), proc
    J.rotate_queries = lambda j, ids, hard=None: ROT.append((list(ids), hard))
    J.s_fetch = lambda j, redo=None, **k: SF.append(redo)
    try:
        project(SL6, SENTS6, json.loads(json.dumps(SHOTS6)), {1, 2, 4, 6}, 24.5, web={5})
        H.available = lambda ask=True: True
        feed = {"agents": ["[review] 4 shots reviewed", "QCHARD [2]", 'QCRESULT {"2": "presenter talking"}'], "gemini": []}
        J.auto_qc({"id": "x", "slug": SL6, "options": {}})
        plan6 = {s["id"]: s for s in json.load(open(os.path.join("projects", SL6, "plan.json"), encoding="utf-8"))["shots"]}
        ok(ROT == [([2], {2})] and SF == [[2, 3, 5]],
           f"the agents' flagged clip as before (shot 2, hard) - and both shots with no footage join the same redo fetch ({ROT}, {SF})")
        ok(all(plan6[i].get("miss") == "hard" and plan6[i].get("queries") for i in (3, 5))
           and any("2 shot(s) the footage search found nothing for go to the redo with new searches: 3,5" in l for l in LOGS),
           f"...with the searches a reviewer would write (review redo --plan-only --hard), each a hard miss, and the log says so "
           f"({ {i: (plan6[i].get('miss'), (plan6[i].get('queries') or [])[:2]) for i in (3, 5)} })")
        ROT.clear(); SF.clear(); LOGS.clear()
        project(SL6, SENTS6, json.loads(json.dumps(SHOTS6)), {1, 2, 4, 6}, 24.5, web={5})
        feed = {"agents": ["[agents] no agent answered - no result"], "gemini": []}       # (and Gemini gives none either)
        J.auto_qc({"id": "x", "slug": SL6, "options": {}})
        ok(not ROT and SF == [[3, 5]] and any("[qc] skipped (no result)" in l for l in LOGS),
           f"no AI result at all: the shots with no footage are still redone ({SF})")
        ROT.clear(); SF.clear()
        project(SL6, SENTS6, json.loads(json.dumps(SHOTS6)), {1, 2, 4, 6}, 24.5, web={5})
        jo = {"id": "x", "slug": SL6, "options": {"ai_check": False}}
        J.redo_empty(jo)
        ok(jo.get("qc_done") and SF == [[3, 5]] and not ROT, f"the AI check turned off: the shots with no footage are still redone ({SF})")
        ROT.clear(); SF.clear()
        project(SL6, SENTS6, json.loads(json.dumps(SHOTS6)), {1, 2, 3, 4, 5, 6}, 24.5)
        feed = {"agents": ["QCHARD [2]", 'QCRESULT {"2": "presenter talking"}'], "gemini": []}
        J.auto_qc({"id": "x", "slug": SL6, "options": {}})
        ok(SF == [[2]] and ROT == [([2], {2})], f"every shot has footage: the redo is the flagged clips only, as before ({ROT}, {SF})")
    finally:
        J.PROJ, J.save, J.stage, J.log, J.run_proc, J.rotate_queries, J.s_fetch, H.available = real6

    # ------------------------------------------------------------------------------------------------------------------------
    print("7. What's new")
    wn = json.load(open(os.path.join(ROOT, "library", "whatsnew.json"), encoding="utf-8"))
    fix = next((i for i, x in enumerate(wn) if str(x.get("title", "")).startswith(("Fix:", "Fixes:"))), None)
    i7 = next((i for i, x in enumerate(wn) if x.get("id") == "2026-11-23-no-footage-shots"), None)
    e7 = wn[i7] if i7 is not None else {}
    words7 = " ".join([e7.get("title", "")] + list(e7.get("items") or []) + [e7.get("try", "")])
    ok(i7 is not None and fix is not None and fix <= i7 and all(str(x.get("title", "")).startswith(("Fix:", "Fixes:")) for x in wn[fix:i7 + 1])
       and wn[0].get("id") == "2026-11-16-v5" and not re.search(r"hf_build|QCRESULT|auto_qc|sources\.json|plan\.json|_\w+\(|python|--", words7),
       f"What's new: a Fix: entry in the Fix block's head run (newer Fix entries may sit above it; V5 stays on top), plain words - "
       f"no commands ({e7.get('id')} at {i7}, the Fix block starts at {fix})")
    ok(e7.get("title") == "Fix: no more dark text cards where a clip should be" and len(e7.get("items") or []) == 3 and e7.get("try"),
       f"  its title says what members saw ({e7.get('title')!r})")

    # ------------------------------------------------------------------------------------------------------------------------
    print("8. no-footage shots WITH a template of their own: held all the same, the template over the held picture")
    SL8 = "_nf_templates"
    SENTS8 = [("Steel trawlers roll at anchor in a swell.", 0.3), ("Owners fit flopper stoppers to calm them.", 4.3),
              ("The draught is only one and a half metres.", 8.3), ("Hull speed is set by the waterline.", 12.3),
              ("Nikitoo was the first of them.", 16.3), ("She crossed the Atlantic twice.", 20.3)]
    SHOTS8 = [{"id": 1, "start": 0.0, "queries": ["trawler at anchor"], "must_show": "a trawler at anchor"},
              {"id": 2, "start": 4.0, "queries": ["flopper stopper"], "must_show": "Ocean trawler at anchor using flopper stopper poles",
               "template": {"type": "nft_tag", "text": "FLOPPER STOPPERS", "at_word": "stoppers"}},
              {"id": 3, "start": 8.0, "queries": ["yacht draught"], "must_show": "Waterline draught view of Steeler Ocean Explorer",
               "template": {"type": "nft_plate", "value": "1.55 M", "sub": "DRAUGHT, FULLY LOADED", "at_word": "draught"}},
              {"id": 4, "start": 12.0, "queries": ["hull speed diagram"], "must_show": "Diagram of hull speed calculation",
               "template": {"type": "nft_split", "title": "Hull speed", "bullets": ["Waterline length in feet", "Multiply by 1.34"],
                            "at_word": "waterline"}},
              {"id": 5, "start": 16.0, "queries": ["nikitoo sea trials"], "must_show": "Steeler Ocean Explorer Nikitoo sea trial footage",
               "template": {"type": "nft_photo", "caption": "NIKITOO", "at_word": "Nikitoo"}},
              {"id": 6, "start": 20.0, "queries": ["trawler crossing"], "must_show": "a trawler crossing the Atlantic"}]
    project(SL8, SENTS8, json.loads(json.dumps(SHOTS8)), {1, 6}, 23.6, **TPL)
    page, said = build(SL8)
    up = html.unescape(page)
    ok(not cards(page) and not any(x["must_show"] in up for x in SHOTS8[1:5]),
       f"no card on the page, and none of the 4 must_shows ({cards(page)})")
    ok("FLOPPER STOPPERS" in up and tpl_el(page, "nftag") is not None,
       "the overlay's words come over the held picture (its own, the planner's viewer copy - 'FLOPPER STOPPERS')")
    pl = tpl_el(page, "nfplate")
    bgv = re.search(r'<video id="bg\w*" class="clip full" data-start="([\d.]+)" data-duration="([\d.]+)"[^>]*data-media-start="([\d.]+)"'
                    r'[^>]*src="media/(mm\d+_[^"]+)"', page)
    ok(pl is not None and "1.55 M" in up and bgv is not None and bgv.group(4).endswith("_shot_1.mp4")
       and abs(float(bgv.group(3)) - (0.3 + float(bgv.group(1)))) < 0.01,
       f"the value plate is drawn on its held shot, its backdrop the held picture - a copy of shot 1's clip that plays on from the "
       f"frame shot 1's element shows then (media start = 0.3 + its start) ({pl}, {bgv.groups() if bgv else None})")
    e1 = els_of(page, 1)
    e4 = els_of(page, 4)
    ok("Hull speed" not in up and "Waterline length" not in up and "NIKITOO" not in up
       and "[build] shot 4: nft_split skipped - its img is its subject, and this shot has no footage of its own" in said
       and "[build] shot 5: nft_photo skipped - its img is its subject" in said,
       "a template whose picture is its subject (a split doc, a photo card) is skipped on a shot with no footage of its own - its "
       "title and caption are nowhere, never another shot's picture under them", said[-900:])
    ok(len(e1) == 1 and e1[0]["start"] + e1[0]["dur"] >= 12.0 - 0.01 and len(e4) == 1 and e4[0]["src"] == "media/s4.mp4"
       and not els_of(page, 2) and not els_of(page, 3) and not els_of(page, 5) and not els_of(page, 6),
       f"the pictures: shot 1's clip holds shots 2-3, shot 6's clip comes in on shot 4 ({[(x['start'], x['dur']) for x in e1]}, "
       f"{[(x['start'], x['dur'], x['src']) for x in e4]})")

    # ------------------------------------------------------------------------------------------------------------------------
    print("9. the hold's edges (4-s clips, real norm_video): no card, no frozen clip")
    WS = lambda shots_: [(f"Line {s_['id']} of the test says something new.", float(s_["start"]) + 0.3) for s_ in shots_]
    CASES = {
        "e1_after_tpl": ([{"id": 1, "start": 0.0, "must_show": "a trawler at sea"},
                          {"id": 2, "start": 4.0, "must_show": "Ship cutting through calm ocean waves",
                           "template": {"type": "nft_plate", "value": "7", "sub": "KNOTS", "at_word": "test"}},
                          {"id": 3, "start": 8.0, "must_show": DESC},
                          {"id": 4, "start": 12.0, "must_show": "a trawler cruising"}], {1, 4}, set(), 16.0),
        "e2_after_card": ([{"id": 1, "start": 0.0, "must_show": "a trawler at sea"},
                           {"id": 2, "start": 4.0, "kind": "card", "card": {"text": "Slow is the point"}},
                           {"id": 3, "start": 8.0, "must_show": "empty food pantry"},
                           {"id": 4, "start": 12.0, "must_show": "a trawler cruising"}], {1, 4}, set(), 16.0),
        "e3_to_photo": ([{"id": 1, "start": 0.0, "must_show": "a trawler at sea"}]
                        + [{"id": i, "start": 4.0 + (i - 2) * 5.0, "must_show": f"description {i}"} for i in (2, 3, 4)]
                        + [{"id": 5, "start": 19.0, "must_show": "a trawler in port"}], {1}, {5}, 23.0),
        "e4_first": ([{"id": i, "start": (i - 1) * 5.0, "must_show": f"description {i}"} for i in (1, 2, 3)]
                     + [{"id": 4, "start": 15.0, "must_show": "a trawler cruising"}], {4}, set(), 19.0),
        "e5_shared": ([{"id": 1, "start": 0.0, "must_show": "a trawler at sea"}]
                      + [{"id": i, "start": 4.0 + (i - 2) * 5.0, "must_show": f"description {i}"} for i in (2, 3, 4, 5)]
                      + [{"id": 6, "start": 24.0, "must_show": "a trawler cruising"}], {1, 6}, set(), 28.0),
        "e6_last": ([{"id": 1, "start": 0.0, "must_show": "a trawler at sea"}, {"id": 2, "start": 4.0, "must_show": "description 2"},
                     {"id": 3, "start": 9.0, "must_show": "description 3"}], {1}, set(), 14.0),
        "e7_photo_first": ([{"id": 1, "start": 0.0, "must_show": "a trawler in port"}]
                           + [{"id": i, "start": 4.0 + (i - 2) * 3.0, "must_show": f"description {i}"} for i in (2, 3, 4)]
                           + [{"id": 5, "start": 13.0, "must_show": "a trawler cruising"}], {5}, {1}, 17.0)}
    res9 = {}
    for slug_, (sh_, foot_, photo_, dur_) in CASES.items():
        project("_nf_" + slug_, WS(sh_), json.loads(json.dumps(sh_)), foot_, dur_, photo=photo_, clip=CLIP4, **TPL)
        res9[slug_] = build("_nf_" + slug_)
    nofoot = {s_: [x["id"] for x in sh_ if x["id"] not in foot_ | photo_ and x.get("kind") != "card"] for s_, (sh_, foot_, photo_, _) in CASES.items()}
    bad_cards = {s_: [i for i in cards(p_) if i in nofoot[s_]] for s_, (p_, _) in res9.items()}
    ok(not any(bad_cards.values()) and not any(m_ in html.unescape(p_) for s_, (p_, _) in res9.items()
                                               for m_ in (DESC, "empty food pantry", "Ship cutting through")),
       f"no card of a no-footage shot on any of the 7 pages, none of their must_shows ({bad_cards})")
    slowed = [(s_, float(a), float(b)) for s_, (_, said_) in res9.items()
              for a, b in re.findall(r"clip ([\d.]+)s < shot ([\d.]+)s -> slowed", said_)]
    ok(not any("still short" in said_ for _, said_ in res9.values()) and slowed and all(b <= 2.5 * a + 0.05 for _, a, b in slowed),
       f"no clip plays longer than norm_video can stretch it (no 'still short' - never a frozen last frame): every need at or "
       f"under 2.5 x its file ({[(s_, a, b) for s_, a, b in slowed if b > 2.5 * a + 0.05] or len(slowed)})")
    p1, _ = res9["e1_after_tpl"]
    ok(tpl_el(p1, "nfplate") is not None and [x["src"] for x in els_of(p1, 3)] == ["media/s3.mp4"] and not els_of(p1, 2),
       "e1 (clip, a template shot with no footage, a bare shot, clip): both held - shot 1's clip over shot 2 (its plate over it), "
       "shot 4's clip comes in on shot 3")
    p2, _ = res9["e2_after_card"]
    e3 = els_of(p2, 3)
    ok(card_text(p2, 2) == "Slow is the point" and len(e3) == 1 and e3[0]["src"] == "media/s3.mp4" and not els_of(p2, 4),
       f"e2 (clip, plan card, bare shot, clip): after the card, the shot after's clip comes in on the bare shot "
       f"({[(x['start'], x['dur']) for x in e3]})")
    p3, _ = res9["e3_to_photo"]
    ok([x["tag"] for x in els_of(p3, 3)] == ["img"] and abs(sum(els_of(p3, 1)[0][k] for k in ("start", "dur")) - 9.0) < 0.01,
       "e3 (4-s clip, 3 bare shots, photo): the clip holds as far as it can (to 9 s), the photo takes the rest from shot 3 on")
    p4, s4 = res9["e4_first"]
    hj4 = holds("_nf_e4_first")
    ok(els_of(p4, 1) and "bgvid" in els_of(p4, 1)[0]["cls"] and hj4 and hj4["backdrop"] and not cards(p4),
       f"e4 (3 bare shots at the page's start, a 4-s clip after them - it cannot stretch that far): the backdrop loop there, "
       f"listed in holds.json ({hj4})")
    p7, _ = res9["e7_photo_first"]
    e7a, e7b = els_of(p7, 1), [x for i in (2, 3, 4) for x in els_of(p7, i)]
    ok(len(e7a) == 1 and e7a[0]["tag"] == "img" and abs(e7a[0]["start"] + e7a[0]["dur"] - 10.0) < 0.01
       and len(e7b) == 1 and e7b[0]["tag"] == "video" and e7b[0]["src"] == "media/s4.mp4",
       f"a photo + a long bare run + a clip: shared at its middle - the photo to 10 s (shot 3's end), the clip from shot 4 "
       f"({[(x['tag'], x['start'], x['dur']) for x in e7a]}, {[(x['tag'], x['start'], x['dur'], x['src']) for x in e7b]})")

    # ------------------------------------------------------------------------------------------------------------------------
    print("10. a holder's own template keeps its own cut")
    SL10 = "_nf_own_cut"
    SH10 = [{"id": 1, "start": 0.0, "must_show": "a trawler at sea", "template": {"type": "nft_plate", "value": "7 KNOTS", "sub": "CRUISE"}},
            {"id": 2, "start": 6.0, "must_show": "description 2"}, {"id": 3, "start": 8.0, "must_show": "description 3"},
            {"id": 4, "start": 10.0, "must_show": "description 4"},
            {"id": 5, "start": 12.0, "kind": "card", "card": {"text": "Slow is the point"}}]
    project(SL10, WS(SH10), json.loads(json.dumps(SH10)), {1}, 15.0, **TPL)
    page, said = build(SL10)
    pl = tpl_el(page, "nfplate")
    e1 = els_of(page, 1)
    ok(pl is not None and abs(pl[0] + pl[1] - 6.05) < 0.01 and e1 and abs(e1[0]["start"] + e1[0]["dur"] - 12.0) < 0.01,
       f"shot 1's clip holds shots 2-4 (to 12 s) - its value plate ends at its own cut (6.00 s + 0.05), never over the 3 lines after "
       f"it ({pl}, {[(x['start'], x['dur']) for x in e1]})")

    # ------------------------------------------------------------------------------------------------------------------------
    print("11. a no-footage shot no hold covered: nothing drawn, never a card")
    SL11 = "_nf_forced"
    SH11 = [{"id": 1, "start": 0.0, "must_show": "a trawler at sea"}, {"id": 2, "start": 4.0, "must_show": DESC},
            {"id": 3, "start": 8.0, "must_show": "Range chart page", "card": {"text": "3,000 nautical miles"}}]
    project(SL11, WS(SH11), json.loads(json.dumps(SH11)), {1}, 12.0)
    real_nec = HB._no_empty_cards
    HB._no_empty_cards = lambda *a, **k: {}                      # (the hold skipped: what build() itself draws)
    try:
        page, said = build(SL11)
    finally:
        HB._no_empty_cards = real_nec
    ok(card_text(page, 2) is None and not els_of(page, 2) and DESC not in html.unescape(page)
       and "[build] WARNING shot 2: no footage and nothing to hold - nothing drawn (never its search or a line as a card)" in said
       and card_text(page, 3) == "3,000 nautical miles",
       f"shot 2 (no footage, no card of its own): no card, nothing drawn, the WARNING says so; shot 3 draws only its own card "
       f"({card_text(page, 2)!r}, {card_text(page, 3)!r})", said[-500:])
    SL11t = "_nf_forced_tpl"                                   # (its template a photo card - its photo is its subject: skipped, never
    SH11t = [{"id": 1, "start": 0.0, "must_show": "a trawler at sea"},          # the shot before's photo under its caption)
             {"id": 2, "start": 4.0, "must_show": DESC, "template": {"type": "nft_photo", "caption": "NIKITOO"}},
             {"id": 3, "start": 8.0, "must_show": "a trawler cruising"}]
    project(SL11t, WS(SH11t), json.loads(json.dumps(SH11t)), {3}, 12.0, photo={1}, **TPL)
    HB._no_empty_cards = lambda *a, **k: {}
    try:
        page, said = build(SL11t)
    finally:
        HB._no_empty_cards = real_nec
    ok("NIKITOO" not in html.unescape(page) and "nfphoto" not in page and not cards(page)
       and "[build] shot 2: nft_photo skipped - its img is its subject, and this shot has no footage of its own (it plays no picture "
           "at all): never another shot's picture under its caption" in said,
       "the same shot with a photo card (its photo is its subject): skipped - never the shot before's photo under its caption",
       said[-600:])

    # ------------------------------------------------------------------------------------------------------------------------
    print("12. captions over a held shot")
    SL12 = "_nf_captions"
    SH12 = [{"id": 1, "start": 0.0, "must_show": "a trawler at sea"}, {"id": 2, "start": 4.0, "must_show": DESC},
            {"id": 3, "start": 8.0, "must_show": "a trawler cruising"}]
    project(SL12, WS(SH12), json.loads(json.dumps(SH12)), {1, 3}, 12.0, captions=True)
    page, said = build(SL12)
    caps = [float(x) for x in re.findall(r'<div id="cp\d+" class="clip cap" data-start="([\d.]+)"', page)]
    ok(any(4.0 <= c < 8.0 for c in caps) and any(c < 4.0 for c in caps),
       f"shot 2 is held by shot 1's clip: its caption groups are on the page while the narrator speaks ({caps})")
    project("_nf_captions_bd", WS(SH12), json.loads(json.dumps(SH12)), set(), 12.0, captions=True)
    page, said = build("_nf_captions_bd")
    caps = re.findall(r'<div id="cp\d+" class="clip cap"', page)
    ok(not caps and els_of(page, 1) and "bgvid" in els_of(page, 1)[0]["cls"],
       f"over the backdrop loop (no footage at all): no captions, as over a card ({len(caps)} groups)")

    # ------------------------------------------------------------------------------------------------------------------------
    print("13. after a template card; a GTA 6 video's template shot goes to the gap tier first")
    SL13 = "_nf_after_tplcard"
    SH13 = [{"id": 1, "start": 0.0, "must_show": "a trawler at sea"},
            {"id": 2, "start": 4.0, "kind": "card", "template": {"type": "nft_tag", "text": "CHAPTER TWO"}},
            {"id": 3, "start": 8.0, "must_show": DESC},
            {"id": 4, "start": 12.0, "must_show": "a trawler cruising"}]
    project(SL13, WS(SH13), json.loads(json.dumps(SH13)), {1, 4}, 16.0, **TPL)
    page, said = build(SL13)
    e3 = els_of(page, 3)
    ok(len(e3) == 1 and e3[0]["src"] == "media/s3.mp4" and not els_of(page, 4) and DESC not in html.unescape(page)
       and "[build] WARNING shot 3: no footage - held shot 4 (never its search or a line as a card)" in said,
       f"a bare shot after a template card, a clip after it: the clip comes in on the bare shot - never its must_show "
       f"({[(x['start'], x['dur'], x['src']) for x in e3]})", said[-500:])
    SL13t = "_nf_tpl_backdrop"                                 # a hand plan's template backdrop (its template IS its picture):
    SH13t = [{"id": 1, "start": 0.0, "must_show": "a trawler at sea"},          # never a picture to hold - it runs on like a card
             {"id": 2, "start": 4.0, "kind": "image", "must_show": "x", "template": {"type": "nft_tag", "text": "RANGE 3,000 NM"}},
             {"id": 3, "start": 8.0, "must_show": DESC}]
    project(SL13t, WS(SH13t), json.loads(json.dumps(SH13t)), {1}, 12.0, **TPL)
    shutil.copy(PHOTO, os.path.join("projects", SL13t, "media", "backdrop.jpg"))
    rg = json.load(open(os.path.join("projects", SL13t, "sources.json"), encoding="utf-8"))
    rg["2"] = {"platform": "template", "kind": "image", "file": "media/backdrop.jpg", "from": 0, "to": 0, "title": "template backdrop"}
    json.dump(rg, open(os.path.join("projects", SL13t, "sources.json"), "w", encoding="utf-8"))
    page, said = build(SL13t)
    e2, tg = els_of(page, 2), tpl_el(page, "nftag")
    ok(e2 and e2[0]["tag"] == "img" and abs(e2[0]["start"] + e2[0]["dur"] - 12.4) < 0.01 and tg and abs(tg[0] + tg[1] - 12.45) < 0.01
       and "[build] WARNING shot 3: no footage - held shot 2 (never its search or a line as a card)" in said and not cards(page),
       f"a no-footage shot after a hand plan's template backdrop: the backdrop and its template run on over it, like a card "
       f"({[(x['start'], x['dur']) for x in e2]}, {tg})", said[-400:])
    asked13 = []
    real_gap = HB._gta_gap
    HB._gta_gap = lambda root, ids, say=print: (asked13.append(list(ids)), {})[1]   # (the gap tier stubbed: what it is asked for)
    try:
        SL13b = "_nf_gta_tpl"
        SH13b = [{"id": 1, "start": 0.0, "must_show": "GTA 6 Vice City beach"},
                 {"id": 2, "start": 4.0, "must_show": "GTA 6 wanted level HUD", "template": {"type": "nft_tag", "text": "SIX STARS"}},
                 {"id": 3, "start": 8.0, "must_show": "GTA 6 police chase"}]
        project(SL13b, WS(SH13b), json.loads(json.dumps(SH13b)), {1, 3}, 12.0, **TPL)
        page, said = build(SL13b)
    finally:
        HB._gta_gap = real_gap
    ok(asked13 == [[2]] and not cards(page), f"a GTA 6 video's no-footage shot WITH a template goes to the gap tier first ({asked13})")

    # ------------------------------------------------------------------------------------------------------------------------
    print("14. the page build: the job's own clips first (review fill), then the build - every hold in job.log")
    from app import jobs as J                                   # noqa: E402
    from studio import gta6 as G6                               # noqa: E402
    SL14 = "_nf_page_fill"
    SH14 = [{"id": i, "start": (i - 1) * 4.0, "queries": [f"trawler shot {i}"], "must_show": f"trawler detail {i}"} for i in range(1, 7)]
    real14 = (J.PROJ, J.save, J.stage, J.log, J.run_proc, J.clean_parts, G6.wants, G6.is_request)
    RUNS14, LOGS14, RC = [], [], {"fill": 0}
    HB_LINES = ["[hf_build] normalising 4 clips (closed GOP, 1080p30)...",
                "[build] WARNING shot 3: no footage - held shot 2 (never its search or a line as a card)",
                "[build] shot 4: its picture starts on shot 3's cut (shot 3 has no footage - it holds this picture)",
                "[build] shot 2: value_plate on 'seven' at 5.10 s"]

    def proc14(j, args, cwd=None, poll=None, interval=3.0, filt=None, step=None):
        RUNS14.append([a for a in args if not str(a).endswith("python.exe")])
        if "studio.hf_build" in args:                          # (the page's build: what its filter lets through goes to job.log)
            os.makedirs(os.path.join(J.PROJ, args[-1], "hf"), exist_ok=True)
            LOGS14.extend(l for l in HB_LINES if filt is None or filt(l))
        if "fill" in args:
            return RC["fill"]
        return 0
    J.PROJ = os.path.abspath("projects")
    J.save, J.stage, J.log, J.run_proc = (lambda j: None), (lambda j, *a, **k: None), (lambda j, m: LOGS14.append(m)), proc14
    J.clean_parts = lambda j: None
    G6.wants = lambda slug: slug.endswith("_gta")
    G6.is_request = lambda slug, title="": False
    try:
        def page_build(slug, foot):
            project(slug, SENTS6, json.loads(json.dumps(SH14)), foot, 24.5)
            RUNS14.clear(); LOGS14.clear()
            try:
                J.s_build({"id": "x", "slug": slug, "options": {}, "title": "trawlers"})
                return None
            except RuntimeError as e:
                return str(e)
        err = page_build(SL14, {1, 2, 4, 6})
        mods = [r[r.index("-m") + 1] if "-m" in r else r[0] for r in RUNS14]
        fill = next((r for r in RUNS14 if "fill" in r), None)
        ok(err is None and fill and fill[-2:] == [SL14, "3,5"] and mods.index("studio.review") < mods.index("studio.slice"),
           f"shots 3 and 5 have no footage: `studio.review fill {SL14} 3,5` runs before studio.slice ({mods}, {fill})")
        ok(any("[build] WARNING shot 3: no footage - held shot 2" in l for l in LOGS14)
           and not any("value_plate on" in l for l in LOGS14),
           f"the page build's filter lets every hold's WARNING line through to job.log ({[l[:60] for l in LOGS14]})")
        page_build(SL14 + "_gta", {1, 2, 4, 6})
        ok(not any("fill" in r for r in RUNS14) and any("studio.slice" in r for r in RUNS14),
           f"a GTA 6 video: no fill (the gap tier runs at the build) - {[r[r.index('-m') + 1] if '-m' in r else r[0] for r in RUNS14]}")
        page_build(SL14 + "_full", {1, 2, 3, 4, 5, 6})
        ok(not any("fill" in r for r in RUNS14), "every shot has footage: no fill call")
        RC["fill"] = 1
        err = page_build(SL14, {1, 2, 4, 6})
        ok(err is None and any("[fill] the shots with no footage were not given a clip (review fill exit 1) - the build goes on" in l
                               for l in LOGS14) and any("studio.slice" in r for r in RUNS14),
           f"review fill exiting 1: said in job.log, the build goes on ({err})")
    finally:
        J.PROJ, J.save, J.stage, J.log, J.run_proc, J.clean_parts, G6.wants, G6.is_request = real14
except Exception as e:                                         # noqa: BLE001
    import traceback
    traceback.print_exc()
    ok(False, f"the selftest itself: {type(e).__name__}: {e}")
finally:
    os.chdir(ROOT)
    shutil.rmtree(TMP, ignore_errors=True)
    shutil.rmtree(os.environ["YTA_SCRIPT_LAB"], ignore_errors=True)

if BAD:
    print(f"{len(BAD)} FAILED of {N[0]} checks:")
    for b in BAD:
        print("  - " + b)
    sys.exit(1)
print(f"ALL OK ({N[0]} checks)")
