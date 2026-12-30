"""Selftest: the review's verdict goes into the redo, and fill lends only what shows the line (member report 2026-11-10).

    .venv\\Scripts\\python.exe tools\\review_redo_verdict_selftest.py      -> "ALL OK (N checks)" or the first failed check

A member's two 60-s samples (Stargate Abilene, Ediacaran biota): after the review the redo brought back the same KIND of clip it had just
refused (a Fox Business ticker for a drone company's logo, the identical paleo-art drawing from another site, a 3D render for a soft
miss whose old still scored far higher, a 3D-printed frond for "a Dickinsonia fossil"), 18 of its 64 tries were moments / videos the
first fetch had refused already, and fill lent clips by one word of their titles (a fossil over "the oceans changed chemically",
"Free Stock Video Footage" bubbles over "the first animals"). Parts:
1 the verdict's pieces (miss kinds, a picture's title without its site, rejected.jsonl as a memory - fetch's refused-window rows
  of footage round 3, gap 20, are no whole-video verdict, and fetch reads exactly them back)
2 the redo, a fake fetch: the avoided videos before any try, every new clip checked (a burnt-in logo with no exemption, the same
  picture from another site, a refused channel, a soft miss that scores lower - never the reviewer's fix as a wording), the old
  clip back, the shots searched once more (never a 3rd time), the marks / the 2nd-look ids; the assembly line's call (no 2nd
  search, nothing judged beside a running fetch); a commentary video: no channel ban, no score test (2j, 2026-11-17: its
  re-upload's new clip - "reupload": true - gets an overlay verdict's overlay check, an official clip never)
3 fill: the best clip for THE TARGET's words first, never one under FILL_MIN, no stock word makes a title on-topic, the subject's
  own photo first (its rules: 2 uses, 4 shots apart, one on screen counts; a line whose searches name one of the subject's members
  takes a photo naming it, or none), the picture check off = the old order
  (2e: a channel ban covers the shot whose clip carried the mark - every shot only once MARK_SHOTS shots refused it so; 2f, footage
  round 3 gap 10: a broadcaster's / its show's title on another channel is a re-upload - refused, searched once more, no channel
  ban; on any line (a line naming that broadcaster keeping it is Papa Tahibou TALL's call), its own upload kept. Part 2 also: the redo's
  last line names `review hardmiss` for the hard misses it kept - the assembly line's redo_after never does, gap 24; 2g, gap 22: a
  subject film's take refused for its mark retires the film in pool/subject_films.json, one take's captions never - and part 1's
  rejected.jsonl reads a film's rows for its mark only; 2h, gap 21: a presenter verdict's new clip is refused for a face in even
  1 of 5 frames, a subject film's take refused for something of that take avoids that take - never the film nor its channel; 2e
  too: a take-only verdict bans no channel, _mark_chans / fetch._chan_bans derive none; part 1: "presenter" / "species" kinds)
4 the reproduced clips (research/qa/footage_1110/fixtures: the samples as these checks were written on them, pinned by md5 - skipped
  when absent, a FAIL when changed; third-party footage, never shipped): the real gate on the real redo picks, in temp copies.
The last line says ALL OK only when nothing was skipped ("OK (N checks) - K SKIPPED: ...").
Temp folders; parts 1-3 offline with a fake picture check; part 4 loads the picture-check model.
"""
import contextlib, glob, io, json, os, shutil, subprocess, sys, tempfile, time, types

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
os.chdir(ROOT)
from studio import review as R, gate as G, subjectpool as SP  # noqa: E402
# 2026-11-15 (bug mwfjey50): review._fetch starts the fetch with Popen and ends one that never closes (detach_selftest part 4) -
# the fake fetches here still stand in for it through subprocess.run
R._fetch_wait = lambda slug, argv, env: subprocess.run(argv, env=env).returncode

N = [0]


def ok(cond, what):
    N[0] += 1
    if not cond:
        raise SystemExit(f"FAILED: {what}")
    print(f"  ok  {what}", flush=True)


def quiet(fn, *a, **k):
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        r = fn(*a, **k)
    return r, out.getvalue()


def jl(p):
    return json.load(open(p, encoding="utf-8"))


def jw(p, obj):
    os.makedirs(os.path.dirname(p), exist_ok=True)
    json.dump(obj, open(p, "w", encoding="utf-8"), indent=1)


def tag(p):
    """the fake clips carry their verdicts in their first bytes ("LOGO ...", "RENDER4" ...)"""
    try:
        return open(p, "rb").read(48).decode("latin-1").split("\0")[0]
    except OSError:
        return ""


# ---------------------------------------------------------------------------------------------------- the fake picture check
SC = {}          # tag -> {text: score, "*": default}


def fake_score(path, texts):
    t = tag(path)
    tab = SC.get(t, {})
    vals = [tab.get(x, tab.get("*", 0.5)) for x in texts or []]
    return max(vals) if vals else None


def fake_overlay(path, line_text=""):
    return "another channel's logo / watermark burnt in (corner at 20,10 90x20 of 640 px, strokes 0.20)" if "LOGO" in tag(path) else None


def fake_more(path, line_text=""):
    """gate.overlay_more (footage round 3, batch 9): the stricter redo passes - a 'FAINT' clip carries a mark only they see (a mark
    from the 2nd frame on), fake_overlay passes it"""
    return ("another channel's logo / watermark burnt in (corner at 552,321 76x25 of 640 px, strokes 0.24; 4 of 5 frames)"
            if "FAINT" in tag(path) and not G.DOC_WORDS.search(line_text or "") else None)


# (getattr's default: the gate before batch 9 has no overlay_more - part 2i FAILS there, the rest runs)
SAVED = {k: getattr(G, k, None) for k in ("score", "overlay_reason", "slide_reason", "warm", "overlay_more")}


def fakes_on():
    G.score, G.overlay_reason, G.slide_reason, G.warm = fake_score, fake_overlay, (lambda path, line_text="": None), (lambda: None)
    G.overlay_more = fake_more


def fakes_off():
    for k, v in SAVED.items():
        setattr(G, k, v)


def part1():
    print("1. the verdict's pieces")
    probs = {   # the reproduction's own problem texts (review/misses_before_redo.json of both samples)
        "the real Stargate Abilene construction site, but a drone company's logo (Big Country Aerial Imagery) is burnt in at the bottom "
        "right of every frame": ["overlay"],
        "a chart graphic ('Oracle Cloud Infrastructure Quarterly Revenue', source Bloomberg) with a logo - a slide / diagram from a "
        "Bloomberg show, not OpenAI or Oracle machines": ["overlay", "slide"],
        "paleo-art drawing on white with burnt-in caption 'Cephalonega stepanovi 555 Ma', artist signature and email": ["overlay"],
        "Media Whale Stock watermark; a white cliff in Crimea, not researchers or a Dickinsonia fossil": ["overlay"],
        "ends on another channel's picture-in-picture photo card (slideshow edit) - a second scene inside the shot": ["overlay", "slide"],
        "Fox Business news chyron and stock ticker burnt in across the bottom": ["overlay"],
        "a modern street in Amarillo, Texas (another city, driving shot) - nothing of old Abilene": [],
        "one Gigabyte / Ampere server chassis at a trade show (a hand at the edge) - not racks of Nvidia chips": [],
        "no footage": [],
        # footage round 3, gap 23: a burnt-in MARK / emblem is an overlay - never a scene's bite / tide marks or a person named Mark
        "a see-through mark sits in the top right corner from the second frame on": ["overlay"],
        "the drone company's coloured emblem in the bottom left": ["overlay"],
        "a station mark in the corner": ["overlay"],
        "a semi-transparent mark across the picture": ["overlay"],
        "bite marks on a seal, not a great white breaching": [],
        "Mark Zuckerberg on stage, not the data center": [],
        "misses the mark - a tiger shark, not a great white": [],
        "a landmark tower in Dallas, not Abilene": [],
        # (gap 21: "another shark" names another animal - a species miss; its marks are still no overlay)
        "white marks on the fin of another shark": ["species"],
        # footage round 3, gap 21: a presenter and another species are kinds of their own (a subject film's take is banned for
        # them, not the film) - never an anchor chain or a host city
        "a TV presenter talking to the camera on a boat": ["presenter"],
        "another species: a hammerhead school": ["species"],
        "burnt-in subtitles over open water": ["overlay"],
        "a reporter's interview at the gate of the site": ["presenter"],
        "an anchor chain on the deck": [],
        "a host city street at night": [],
        # (a species only in NEGATIVE words, a presenter never by a bare "on camera": a soft "right species but ..." verdict on
        # a film take counted a species refusal, two of them retired the film - the code review of batches 7+8)
        "right species but a generic view, not the breach the line says": [],
        "correct species, but too far away": [],
        "species unclear in the murky water": [],
        "a diver on camera next to the shark": [],
        "another species of shark": ["species"],
        "a different species (tiger shark)": ["species"],
        "the wrong subspecies": ["species"],
        "a host talking on camera at the dock": ["presenter"]}
    got = {p: R._miss_kinds(p) for p in probs}
    ok(got == probs, "miss kinds from the reviewers' own words: burnt-in marks / tickers / credits = overlay, a chart / slide = slide, "
                     "a presenter / an interview = presenter, another species / animal = species (gap 21), "
                     f"a wrong place / a generic view / no footage = none {[(p, got[p]) for p in probs if got[p] != probs[p]]}")
    seen, real_run = {}, R.subprocess.run                       # gap 25: the redo's fetch draws no whole-video contact sheets
    R.subprocess.run = lambda cmd, *a, **k: (seen.update(cmd=cmd, env=k.get("env")), subprocess.CompletedProcess(cmd, 0))[1]
    try:
        rc = R._fetch("rvx", [3, 1])
    finally:
        R.subprocess.run = real_run
    ok(rc == 0 and seen["cmd"][-2:] == ["rvx", "3,1"] and (seen.get("env") or {}).get("YTA_FETCH_NO_SHEETS") == "1"
       and seen["env"].get("PATH") == os.environ.get("PATH"),
       "the redo's fetch draws no whole-video sheets (YTA_FETCH_NO_SHEETS); the rest of the environment is kept")
    ok(R._norm_title("File:Cephalonega_stepanovi_life_restoration_From_Ediacaran_biota.jpg")
       == R._norm_title("Cephalonega stepanovi life restoration From Ediacaran biota") != R._norm_title("File:Charnia Spun.jpg"),
       "a Commons title and Openverse's title of the same picture are one picture")
    d = tempfile.mkdtemp(prefix="rv_verdict_rej_")
    try:
        rows = [("VIDLOGO0001@120", "another channel's logo / watermark burnt in (corner at 1,2 3x4 of 640 px, strokes 0.2)"),
                ("VIDCAPS0001@12", "burnt-in captions / text bar (4 of 5 frames)"),
                ("VIDSTILL001@5", "still image, not moving footage"),
                ("VIDSLIDE001@30", "slide / text card, not footage (2 of 3 frames) (tried last for the next shots)"),
                ("VIDSLIDE002@30", "slide / text card, not footage (2 of 3 frames) (slide-like at 2 moments: left for this run)"),
                ("VIDREMEM001@40", "a cut / black flash was found in this exact window before (remembered, not downloaded again)"),
                ("VIDCUT00001@9", "source cut / black flash inside"),
                ("Some Video Title", "entertainment: 'trailer' in title"),
                # footage round 3, gap 22: a subject film's rows - fetch's "<id>@<s> (subject film '...')" never parsed, and the redo
                # check's plain "<id>@<s>" of a film banned the WHOLE film for one take's captions: its mark only, now
                ("FILMMARK001@40 (subject film 'Oracle: Abilene (TX)')",
                 "another channel's logo / watermark burnt in (corner at 20,10 90x20 of 640 px, strokes 0.20)"),
                ("FILMCAPS001@12 (subject film 'x')", "burnt-in captions / text bar (3 of 5 frames)"),
                ("FILMHEAD001@3 (subject film 'x')", "talking head"),
                ("FILMCAP2001@20", "burnt-in captions / text bar (3 of 5 frames) (review redo: refused before its 2nd look)"),
                ("FILMLOGO201@33", "burnt-in text / logo (top right: the same letters in every frame, 0.40 vs 0.10 around them) "
                                   "(review redo: refused before its 2nd look)")]
        jw(os.path.join(d, "pool", "subject_films.json"), {"subject": "x", "films": [{"id": "FILMCAP2001", "name": "sf_FILMCAP2001"},
                                                                                     {"id": "FILMLOGO201", "name": "sf_FILMLOGO201"}]})
        # footage round 3, gap 20: fetch's rows of a refused WINDOW (a search's talking head - logged now - and a cut, with their
        # "window"): one moment, never a whole-video verdict for the redo - fetch's own memory reads them back (_seen_load)
        try:
            from studio import fetch as F
            wrows = [("VIDHEAD0001@7", "talking head (seen before cutting it)", F._seen_row(F._seen_rec(7.0, 7.5, "face"))),
                     ("VIDCUTW0001@9", "source cut / black flash inside",
                      F._seen_row(F._seen_rec(9.0, 7.5, "cut", [12.0], long=2.0, have=10.5, mont="3")))]
        except Exception as e:                                  # noqa: BLE001 - (a fetch.py without the windows: the check fails)
            F, wrows = None, []
            print(f"  (no window rows: {e.__class__.__name__}: {str(e)[:100]})")
        with open(os.path.join(d, "rejected.jsonl"), "w", encoding="utf-8") as fh:
            for s_, r_ in rows:
                fh.write(json.dumps({"t": "20:00:00", "shot": "3", "source": s_, "reason": r_}) + "\n")
            for s_, r_, x_ in wrows:
                fh.write(json.dumps({"t": "20:00:00", "shot": "3", "source": s_, "reason": r_, **x_}) + "\n")
            fh.write("not json\n")
        bad = R._rejected_videos(d)
        back = F._seen_load(d) if F and wrows else {}
        ok(wrows and all(x_ for _, _, x_ in wrows) and not any(k in bad for k in ("VIDHEAD0001", "VIDCUTW0001"))
           and {k: [(r["start"], r["dur"], r["verdict"], r.get("long"), r.get("mont"), r.get("old")) for r in v] for k, v in back.items()}
           == {"VIDHEAD0001": [(7.0, 7.5, "face", None, None, True)], "VIDCUTW0001": [(9.0, 7.5, "cut", 2.0, "3", True)]},
           "fetch's refused-window rows (a search's talking head, a cut, each with its 'window') are no whole-video verdict for "
           "the redo (_rejected_videos), and fetch's own memory reads exactly them back (fetch._seen_load) - no other row")
        ok({k: v for k, v in bad.items() if not k.startswith("FILM")}
           == {"VIDLOGO0001": {"overlay"}, "VIDCAPS0001": {"overlay"}, "VIDSTILL001": {"still"}, "VIDSLIDE002": {"slide"}},
           f"rejected.jsonl as the redo's memory: logos / captions, stills, sure slide decks - never a deck seen once, a cut, a "
           f"remembered skip or a title rule ({sorted(bad)})")
        ok({k: v for k, v in bad.items() if k.startswith("FILM")} == {"FILMMARK001": {"overlay"}, "FILMLOGO201": {"overlay"}},
           f"...a subject film's rows count for its mark only: fetch's '(subject film ...)' row of a logo and the redo's plain row of "
           f"a film pool/subject_films.json lists (burnt-in text / logo) - never one take's captions / talking head, fetch's or the "
           f"redo's ({sorted(k for k in bad if k.startswith('FILM'))})")
    finally:
        shutil.rmtree(d, ignore_errors=True)


# ---------------------------------------------------------------------------------------------------- part 2: the redo
SLUG = "rv1"


def yt(i, vid, title, channel, ext=".mp4", **kw):
    return dict({"platform": "youtube", "id": vid, "title": title, "channel": channel, "url": f"https://www.youtube.com/watch?v={vid}",
                 "file": f"media/shot_{i}{ext}", "from": 10.0, "to": 16.0, "kind": "video", "query": "q", "match": 0.5}, **kw)


def pic(i, platform, title, url, **kw):
    return dict({"platform": platform, "title": title, "url": url, "file": f"media/shot_{i}.jpg", "from": 0, "to": 0, "kind": "image",
                 "query": "q"}, **kw)


FIX3 = "Ediacaran sea floor with its strange creatures"
FIX8 = "the Texas and Pacific tracks / depot in Abilene, or an old photo of 1880s Abilene and its railroad"


def project2(slug):
    """10 shots of a Stargate-like video, their clips (tags in the bytes), the review's misses, the earlier fetch's memory"""
    P = os.path.join("projects", slug)
    shutil.rmtree(P, ignore_errors=True)
    os.makedirs(os.path.join(P, "media")); os.makedirs(os.path.join(P, "review"))
    q = lambda *x: list(x)
    shots = [
        {"id": 1, "queries": q("Stargate Abilene construction drone", "Stargate Abilene buildings on screens"), "must_show": "Stargate buildings"},
        {"id": 2, "queries": q("USS Iowa at sea", "USS Iowa guns firing"), "must_show": "the Iowa"},
        {"id": 3, "kind": "image", "queries": q("Ediacaran biota sea floor"), "must_show": "Ediacaran sea floor"},
        {"id": 4, "kind": "image", "queries": q("Nvidia GB200 racks"), "must_show": "racks of Nvidia chips"},
        {"id": 5, "queries": q("Dickinsonia Ediacaran biota reconstruction"), "must_show": "Dickinsonia, the ribbed oval Ediacaran fossil"},
        {"id": 6, "queries": q("Stargate project White House announcement"), "must_show": "the announcement"},
        {"id": 7, "queries": q("Abilene Texas historic downtown"), "must_show": "historic downtown Abilene"},
        {"id": 8, "kind": "image", "queries": q("Texas and Pacific Railway Abilene"), "must_show": "Texas and Pacific tracks"},
        {"id": 9, "queries": q("Stargate control room screens"), "must_show": "the control room screens"},
        {"id": 10, "queries": q("West Texas ranch land drone"), "must_show": "ranch land"}]
    for k, s in enumerate(shots):
        s.setdefault("kind", "video"); s["start"] = k * 5.0
    reg = {"1": yt(1, "OLDBCAI0001", "Stargate project Abilene, texas", "Big Country Aerial Imagery"),
           "2": yt(2, "OLDSHIP0002", "a battleship", "Ships"),
           "3": pic(3, "wikimedia", "File:Cephalonega_stepanovi_life_restoration_From_Ediacaran_biota.jpg",
                    "https://commons.wikimedia.org/wiki/File:Cephalonega_stepanovi_life_restoration_From_Ediacaran_biota.jpg"),
           "4": pic(4, "wikimedia", "File:Gigabyte AmpereOne Arm Server.webm", "https://commons.wikimedia.org/wiki/File:Gigabyte.webm"),
           "5": {"platform": "none", "file": None, "kind": "card", "from": 0, "to": 0},
           "6": yt(6, "OLDTDG00006", "Donald Trump Stargate", "The Daily Guardian"),
           "7": yt(7, "OLDAMAR0007", "Exploring Amarillo, Texas", "Along The Way"),
           "8": pic(8, "wikimedia", "File:Baird Texas and Pacific Depot.jpg", "https://commons.wikimedia.org/wiki/File:Baird.jpg"),
           "9": yt(9, "OLDWARE0009", "a warehouse", "Someone"),
           "10": yt(10, "OLDRANCH010", "West Texas ranch", "Off Grid")}
    body = {"1": "OLD1", "2": "OLD2", "3": "DRAWING", "4": "OLDSTILL4", "6": "OLD6", "7": "OLD7", "8": "OLDBAIRD8", "9": "OLD9", "10": "OLD10"}
    for k, b in body.items():
        open(os.path.join(P, reg[k]["file"]), "wb").write(b.encode() + b"\0" * 64)
    jw(os.path.join(P, "plan.json"), {"subject": "Stargate Abilene", "topic": True, "shots": shots})
    jw(os.path.join(P, "sources.json"), reg)
    words = [{"w": f"w{k}", "s": k * 0.5, "e": k * 0.5 + 0.4} for k in range(100)]
    jw(os.path.join(P, "words.json"), {"duration": 50.0, "words": words})
    seen = lambda i: R._seen_now(P, reg[str(i)])
    rows = [
        (1, "hard", "the real Stargate Abilene site, but a drone company's logo (Big Country Aerial Imagery) is burnt in at the bottom right",
         "the Stargate Abilene buildings under construction without another channel's watermark", ["Stargate Abilene construction aerial"]),
        (2, "hard", "a similar battleship, not the Iowa", "the Iowa", ["USS Iowa firing"]),
        (3, "hard", "paleo-art drawing on white with burnt-in caption, artist signature and email", FIX3, ["Ediacaran biota sea floor reconstruction"]),
        (4, "soft", "one Gigabyte server chassis at a trade show - not racks of Nvidia chips", "racks of Nvidia chips", ["Nvidia GB200 rack data center"]),
        (6, "hard", "a re-uploader's channel logo 'TDG' is burnt in, top right", "the announcement at the White House", ["Stargate White House"]),
        (7, "hard", "a modern street in Amarillo, Texas (another city, driving shot)", "old downtown Abilene", ["Abilene Texas historic downtown"]),
        (8, "hard", "the Texas and Pacific depot of Baird, Texas (another town)", FIX8, ["Abilene Texas and Pacific depot"]),
        (9, "hard", "a generic warehouse, not the control room", "the control room screens", ["Stargate control room screens"])]
    misses = [{"id": i, "ok": False, "severity": sv, "problem": pr, "fix": fx, "queries": qs, "batch": "b1", "seen": seen(i), "route": "redo"}
              for i, sv, pr, fx, qs in rows]
    misses.append({"id": 5, "ok": False, "severity": "hard", "problem": "no footage", "fix": "Dickinsonia, the ribbed oval Ediacaran fossil",
                   "queries": [], "batch": "", "route": "redo"})
    jw(os.path.join(P, "review", "misses.json"), misses)
    with open(os.path.join(P, "rejected.jsonl"), "w", encoding="utf-8") as fh:     # the first fetch's verdicts
        for s_, r_ in (("VIDLOGO0001@120", "another channel's logo / watermark burnt in (corner at 1,2 3x4 of 640 px, strokes 0.2)"),
                       ("VIDSTILL001@5", "still image, not moving footage"),
                       ("VIDSLIDE001@30", "slide / text card, not footage (2 of 3 frames) (tried last for the next shots)"),
                       ("VIDSLIDE002@30", "slide / text card, not footage (2 of 3 frames) (slide-like at 2 moments: left for this run)")):
            fh.write(json.dumps({"t": "20:00:00", "shot": "3", "source": s_, "reason": r_}) + "\n")
    jw(os.path.join(P, "searches.json"), {"searches": [{"q": "Stargate Abilene construction drone", "cc": False, "t": 1, "hits": [
        {"id": "BCAIHIT0001", "title": "Stargate site from above", "channel": "Big Country Aerial Imagery"},
        {"id": "OTHER000001", "title": "Stargate site", "channel": "KTXS News"}]}]})
    return P


# what the fake fetch brings: (pass, shot) -> (entry, bytes); a shot not listed keeps its old clip ("nothing better")
def scenes():
    return {
        (1, 1): (yt(1, "NEWFOXB0001", "'IT'S HUGE': Fox gets sneak peek into 'Stargate'", "Fox Business"), "LOGO NEW1"),
        (2, 1): (yt(1, "NEWCLEAN001", "Stargate Data Center being built in Abilene", "Stephen Voss"), "CLEAN1B"),
        (1, 2): (yt(2, "NEWIOWA0002", "USS Iowa firing", "Navy"), "LOGO NEW2"),       # (not a text miss: the fetch's own checks decided)
        (1, 3): (pic(3, "openverse", "Cephalonega stepanovi life restoration From Ediacaran biota",
                     "https://commons.wikimedia.org/w/index.php?curid=159026007"), "DRAWING"),
        (1, 4): (yt(4, "NEWRENDER04", "NVIDIA GPU servers - all you need to know", "Scan Business"), "RENDER4"),
        (1, 5): (yt(5, "NEWFROND005", "Bringing Ediacaran fossils back to life... with 3D printing!", "Adelaide University"), "FROND5"),
        (1, 6): (yt(6, "NEWFOX29006", "What is Stargate? President Trump announces", "FOX 29 Philadelphia"), "CLEAN6"),
        (1, 7): (yt(7, "NEWBCAI0007", "Abilene from above", "Big Country Aerial Imagery"), "CLEAN7"),
        (2, 7): (yt(7, "NEWDOWNT007", "A Walking Tour of Abilene's Historic Downtown", "WanderingWalksofWonder"), "CLEAN7B"),
        (1, 8): (pic(8, "wikimedia", "File:Locomotive 653 Arriving at Depot, Texas and Pacific Railway Company.jpg",
                     "https://commons.wikimedia.org/wiki/File:Locomotive_653.jpg"), "LOCO8")}


def fake_fetch(P, calls, table):
    def run_(args, *a, **k):
        if "studio.fetch" not in args:
            return subprocess.CompletedProcess(args, 0, stdout="30")
        calls.append(args)
        n = len(calls)
        ids = [int(x) for x in args[-1].split(",")]
        reg = jl(os.path.join(P, "sources.json"))
        for i in ids:
            got = table.get((n, i))
            if got:
                e, body = got
                open(os.path.join(P, e["file"]), "wb").write(body.encode() + b"\0" * 64)
                reg[str(i)] = dict(e, redo_at=time.time())
            elif reg.get(str(i), {}).get("file"):
                reg[str(i)] = dict(reg[str(i)], kept=time.strftime("%Y-%m-%d %H:%M:%S") + f".{n}", redo_at=time.time())
            else:
                reg[str(i)] = dict(reg.get(str(i)) or {}, redo_at=time.time())
        jw(os.path.join(P, "sources.json"), reg)
        return subprocess.CompletedProcess(args, 0)
    return run_


def part2(tmp):
    print("2. the redo: the verdict before any try, every new clip checked, the old clip back, one more search")
    SC.clear()
    SC.update({"RENDER4": {"*": 0.41}, "OLDSTILL4": {"*": 0.95},
               "FROND5": {"*": 0.0055},
               "LOCO8": {FIX8: 0.0015, "the Texas and Pacific tracks": 0.11, "*": 0.003}})
    P = project2(SLUG)
    calls, real = [], R.subprocess.run
    R.subprocess.run = fake_fetch(P, calls, scenes())
    try:
        t, out = quiet(R.redo, SLUG)
    finally:
        R.subprocess.run = real
    plan = jl(os.path.join(P, "plan.json")); by = {s["id"]: s for s in plan["shots"]}
    reg = jl(os.path.join(P, "sources.json"))
    ms = {m["id"]: m for m in jl(os.path.join(P, "review", "misses.json"))}
    rb = lambda rel: open(os.path.join(P, rel), "rb").read().split(b"\0")[0].decode()

    # -- before any try
    a1, a2, a9 = set(by[1].get("avoid", [])), set(by[2].get("avoid", [])), set(by[9].get("avoid", []))
    ok({"OLDBCAI0001", "VIDLOGO0001", "VIDSTILL001", "VIDSLIDE002", "BCAIHIT0001"} <= a1 and not {"VIDSLIDE001", "OTHER000001"} & a1,
       "a redo shot avoids the videos the first fetch refused for a burnt-in logo / a still / a sure slide deck, and the refused "
       "channel's other uploads (searches.json) - never a deck seen once, nor another channel")
    ok({"VIDLOGO0001", "VIDSTILL001"} <= a2 and "BCAIHIT0001" not in a2,
       "...the refused videos on every redo shot; the channel's other uploads only on the shot whose clip carried its mark (one "
       "credit line kept Life Through Time's Dickinsonia film off every redo shot of the Ediacaran sample)")
    ok("VIDSTILL001" in a9 and "VIDLOGO0001" not in a9 and "VIDSLIDE002" not in a9,
       "a line about screens keeps the logo / slide videos (fetch's own gate.DOC_WORDS rule) - a still never")
    ok("VIDLOGO0001" in a1, "...but not when the review refused THIS shot for a burnt-in mark (shot 1's searches say 'screens' too)")
    ok("avoided before any try - 3 video(s) an earlier fetch refused" in out and "Big Country Aerial Imagery" in out,
       "the console says what was avoided before any try")
    mw1 = by[1].get("miss_why") or {}
    ok(mw1.get("kinds") == ["overlay"] and mw1.get("channel") == "Big Country Aerial Imagery" and "drone company's logo" in mw1.get("problem", "")
       and mw1.get("fix", "").startswith("the Stargate Abilene buildings"), "the verdict rides on the shot (miss_why: kinds, problem, fix, channel)")
    ok({"Big Country Aerial Imagery", "The Daily Guardian"} <= set(plan.get("avoid_channels") or []),
       "the channels of clips refused for a burnt-in mark: plan.json avoid_channels")

    # -- every new clip checked
    ok(len(calls) == 2 and calls[0][-1] == "1,2,3,5,6,7,8,9,4" and calls[1][-1] == "1",
       f"the fetch of the misses, then ONE more search for the refused clips that another video may fix ({[c[-1] for c in calls]})")
    ok(reg["1"]["id"] == "NEWCLEAN001" and rb(reg["1"]["file"]) == "CLEAN1B" and "NEWFOXB0001" in by[1]["avoid"]
       and "Fox Business" in plan["avoid_channels"],
       "shot 1: the Fox Business clip (a burnt-in logo - the fetch skips that check on a line about screens) is refused, "
       "its video and channel avoided; the 2nd search brings a clean clip")
    ok(reg["2"]["id"] == "NEWIOWA0002", "shot 2 (refused for another subject, not for text): the forced overlay check is not its question")
    ok(reg["3"].get("kept") and reg["3"]["platform"] == "wikimedia" and "same picture" in reg["3"]["refused"]["why"]
       and rb("media/shot_3.jpg") == "DRAWING" and len(by[3].get("avoid_photos") or []) == 2,
       "shot 3: the refused drawing again via Openverse (another url) is the same picture - refused, the old entry back, both "
       "pictures in avoid_photos, no 2nd search (a photo search would bring it back)")
    ok(reg["4"].get("kept") and reg["4"]["file"] == "media/shot_4.jpg" and rb("media/shot_4.jpg") == "OLDSTILL4"
       and not os.path.exists(os.path.join(P, "media", "shot_4.mp4")) and "lower than the old clip" in reg["4"]["refused"]["why"],
       "shot 4 (a soft miss): the new clip scores 0.41 against its old still's 0.95 - refused, the old still back as its own file, "
       "the refused clip's file gone")
    ok(reg["5"]["id"] == "NEWFROND005" and "refused" not in reg["5"],
       "shot 5: the reviewer's fix is never a picture-check wording (its 'without another channel's watermark' scored Oracle's own "
       "aerial of the Stargate campus 0.0063 in a real redo) - the fetch's picture check passed it, its 2nd look decides")
    ok(reg["6"]["id"] == "NEWFOX29006", "shot 6: a clean clip of the right event passes the forced check")
    ok(reg["7"]["id"] == "NEWBCAI0007" and "NEWBCAI0007" not in by[7].get("avoid", []) and "refused" not in reg["7"],
       "shot 7 (refused for another city, not for a mark): a clean upload of the channel whose logo shot 1 carried is kept - "
       "one shot's mark bans a channel for that shot only (fetch's own overlay check judges the others)")
    ok(reg["8"]["title"].startswith("File:Locomotive 653") and "refused" not in reg["8"],
       "shot 8: the right photo is kept (its fix's long wording scored it 0.0015 - no check of it)")
    marks = {i: ms[i].get("redone") for i in ms}
    ok(marks == {1: "new", 2: "new", 3: "kept", 4: "kept", 5: "new", 6: "new", 7: "new", 8: "new", 9: "kept"},
       f"misses.json marks: refused = kept (still a miss), the 2nd search's clips new ({marks})")
    ok("2nd and last look at the new clips: python -m studio.review split rv1 1,2,5,6,7,8" in out,
       "the 2nd look names the clips that count, after the 2nd search")
    # footage round 3, gap 24: a kept hard miss shipped - no console line named `review hardmiss` after the redo
    lns = [x for x in out.splitlines() if x.strip()]
    look = next((k for k, x in enumerate(lns) if "2nd and last look at the new clips" in x), None)
    ok(lns and "python -m studio.review hardmiss rv1" in lns[-1] and "(3,9)" in lns[-1] and look is not None and look < len(lns) - 1
       and R.hard_misses(SLUG) == [3, 9],
       f"the redo's last line names `review hardmiss rv1` for the hard misses it kept (3,9), after the 2nd look's line ({lns[-1][:90]!r})")
    rej = [json.loads(x) for x in open(os.path.join(P, "rejected.jsonl"), encoding="utf-8")]
    rr = [r for r in rej if "review redo" in r["reason"]]
    ok({r["source"].split("@")[0] for r in rr if "@" in r["source"]} == {"NEWFOXB0001", "NEWRENDER04"}
       and any("Cephalonega" in r["source"] for r in rr), "every refusal is in rejected.jsonl (the next redo's memory)")
    ok(not os.path.exists(os.path.join(P, "review", "redo_keep")), "the clips kept aside are gone after the redo")
    ok("refused - another channel's logo / watermark" in out and "(searched once more, this video avoided)" in out,
       "the console says each refusal and why")

    # -- the assembly line's call: no 2nd search; beside a running fetch nothing is judged
    print("2b. the assembly line's redo (redo_after without a 2nd search; beside a running fetch)")
    P = project2("rv2")
    quiet(R.redo, "rv2", None, fetch=False)
    tg = [1, 2, 3, 5, 6, 7, 8, 9, 4]
    b = R.redo_before("rv2", tg)
    ok(os.path.isfile(os.path.join(P, "review", "redo_keep", "1.mp4")) and os.path.isfile(os.path.join(P, "review", "redo_keep", "3.jpg")),
       "redo_before keeps each shot's clip aside (review/redo_keep)")
    calls2 = []
    fake_fetch(P, calls2, scenes())(["x", "-m", "studio.fetch", "rv2", ",".join(map(str, tg))])
    real = R.subprocess.run
    R.subprocess.run = fake_fetch(P, calls2, scenes())
    try:
        _, out = quiet(R.redo_after, "rv2", tg, b, 0)
    finally:
        R.subprocess.run = real
    reg = jl(os.path.join(P, "sources.json"))
    ok(len(calls2) == 1 and reg["1"]["id"] == "OLDBCAI0001" and reg["1"].get("kept"),
       "the assembly line's redo_after refuses too (the old clip back) but never starts a fetch of its own")
    ok("hardmiss" not in out and R.hard_misses("rv2"),
       "...and names no `review hardmiss` (the assembly line runs it per part itself) although hard misses are left")
    P = project2("rv3")
    quiet(R.redo, "rv3", None, fetch=False)
    b = R.redo_before("rv3", tg)
    fake_fetch(P, [], scenes())(["x", "-m", "studio.fetch", "rv3", ",".join(map(str, tg))])
    jw(os.path.join(P, ".fetch.lock"), {"pid": os.getppid(), "what": "footage fetch (studio.fetch)", "started": time.time()})
    try:
        _, out = quiet(R.redo_after, "rv3", tg, b, 0)
    finally:
        os.remove(os.path.join(P, ".fetch.lock"))
    reg = jl(os.path.join(P, "sources.json"))
    ok(reg["1"]["id"] == "NEWFOXB0001" and "not checked against the review here" in out
       and not os.path.exists(os.path.join(P, "review", "redo_keep")),
       "beside a running fetch of the project nothing is put back (its next save would undo it) - said; the copies are cleaned up")


def part2c():
    print("2c. the same picture: by its bytes too; a bare camera title is no picture's name")
    P = os.path.join("projects", "rv4")
    shutil.rmtree(P, ignore_errors=True)
    os.makedirs(os.path.join(P, "media")); os.makedirs(os.path.join(P, "review"))
    shots = [{"id": i, "kind": "image", "start": (i - 1) * 5.0, "queries": ["Dickinsonia fossil"], "must_show": "a Dickinsonia fossil"}
             for i in (1, 2)]
    reg = {"1": pic(1, "wikimedia", "File:IMG_1234.jpg", "https://commons.wikimedia.org/wiki/File:IMG_1234.jpg"),
           "2": pic(2, "wikimedia", "File:Dickinsonia costata fossil.jpg", "https://commons.wikimedia.org/wiki/File:DC.jpg")}
    for k, b in (("1", "PICA"), ("2", "PICB")):
        open(os.path.join(P, reg[k]["file"]), "wb").write(b.encode() + b"\0" * 64)
    jw(os.path.join(P, "plan.json"), {"subject": "Ediacaran biota", "shots": shots})
    jw(os.path.join(P, "sources.json"), reg)
    jw(os.path.join(P, "words.json"), {"duration": 10.0, "words": []})
    jw(os.path.join(P, "review", "misses.json"), [
        {"id": i, "ok": False, "severity": "hard", "problem": "a drawing with a burnt-in caption", "fix": "a Dickinsonia fossil",
         "queries": ["Dickinsonia fossil photo"], "batch": "b1", "seen": R._seen_now(P, reg[str(i)]), "route": "redo"} for i in (1, 2)])
    table = {(1, 1): (pic(1, "openverse", "IMG 1234", "https://example.org/other.jpg"), "PICC"),        # another camera's IMG_1234
             (1, 2): (pic(2, "web-image", "dickinsonia_fossil_ruler", "https://example.org/dc2.jpg"), "PICB")}   # the same bytes
    calls, real = [], R.subprocess.run
    R.subprocess.run = fake_fetch(P, calls, table)
    try:
        quiet(R.redo, "rv4")
    finally:
        R.subprocess.run = real
    reg = jl(os.path.join(P, "sources.json"))
    ok(reg["1"]["url"] == "https://example.org/other.jpg" and "refused" not in reg["1"],
       "another picture with the same bare camera title (IMG 1234) is not the refused one")
    ok(reg["2"]["platform"] == "wikimedia" and reg["2"].get("kept") and "same picture" in reg["2"]["refused"]["why"],
       "the refused picture's own bytes under another name and site are refused (md5)")


def part2f():
    print("2f. a broadcaster's / its show's title on another channel: a re-upload, refused before its 2nd look (footage round 3, gap 10)")
    P = os.path.join("projects", "rv7")
    shutil.rmtree(P, ignore_errors=True)
    os.makedirs(os.path.join(P, "media")); os.makedirs(os.path.join(P, "review"))
    shots = [{"id": 1, "kind": "video", "start": 0.0, "queries": ["great white shark breaching"], "must_show": "a great white breaching"},
             {"id": 2, "kind": "video", "start": 5.0, "queries": ["Blue Planet II great white"],
              "must_show": "BBC's Blue Planet II filmed a great white breaching"},
             {"id": 3, "kind": "video", "start": 10.0, "queries": ["great white shark close up"], "must_show": "a great white close up"}]
    reg = {"1": yt(1, "OLDSHARK001", "a tiger shark", "Ocean Clips"), "2": yt(2, "OLDSHARK002", "a reef shark", "Ocean Clips"),
           "3": yt(3, "OLDSHARK003", "a whale shark", "Ocean Clips")}
    for k in reg:
        open(os.path.join(P, reg[k]["file"]), "wb").write(f"OLDS{k}".encode() + b"\0" * 64)
    jw(os.path.join(P, "plan.json"), {"subject": "Great White Shark", "any_license": True, "shots": shots})
    jw(os.path.join(P, "sources.json"), reg)
    jw(os.path.join(P, "words.json"), {"duration": 15.0, "words": []})
    jw(os.path.join(P, "review", "misses.json"), [
        {"id": i, "ok": False, "severity": "hard", "problem": "another species of shark", "fix": "a great white",
         "queries": [shots[i - 1]["queries"][0] + " 4k"], "batch": "b1", "seen": R._seen_now(P, reg[str(i)]), "route": "redo"}
        for i in (1, 2, 3)])
    table = {(1, 1): (yt(1, "REUPBBC0001", "Great White Breach | BBC Earth", "Shark Clips HD"), "NEWS1"),
             (1, 2): (yt(2, "REUPBBC0002", "Great White Breach | Blue Planet II | BBC Earth", "Shark Clips HD"), "NEWS2"),
             (1, 3): (yt(3, "OWNBBC00003", "Great white close up | BBC Earth", "BBC Earth"), "NEWS3")}
    calls, real = [], R.subprocess.run
    R.subprocess.run = fake_fetch(P, calls, table)
    try:
        _, out = quiet(R.redo, "rv7")
    finally:
        R.subprocess.run = real
    reg = jl(os.path.join(P, "sources.json")); plan = jl(os.path.join(P, "plan.json")); by = {s["id"]: s for s in plan["shots"]}
    ok(reg["1"]["id"] == "OLDSHARK001" and reg["1"].get("kept") and "a re-upload" in (reg["1"].get("refused") or {}).get("why", "")
       and "REUPBBC0001" in by[1].get("avoid", []) and not plan.get("avoid_channels") and len(calls) == 2 and calls[1][-1] == "1,2",
       "a 'Great White Breach | BBC Earth' upload of another channel is refused (a re-upload): the old clip back, the video avoided, "
       "one more search - no channel ban (that is for marks)")
    ok(reg["2"]["id"] == "OLDSHARK002" and "a re-upload" in (reg["2"].get("refused") or {}).get("why", "")
       and "REUPBBC0002" in by[2].get("avoid", []),
       "...on any line: a line naming the broadcaster's show ('BBC's Blue Planet II filmed ...') does not keep it (Papa Tahibou TALL's call)")
    ok(reg["3"]["id"] == "OWNBBC00003" and "refused" not in reg["3"], "...the broadcaster's own upload passes")
    fc = R._fetch_checks(os.path.join(P, "media", "shot_3.mp4"), table[(1, 1)][0], "great white shark a great white breaching")
    ok(fc and fc.startswith("a re-upload"), f"the soft-miss guard's own checks (_fetch_checks) refuse it too ({fc})")


def part2g():
    print("2g. a subject film's take the redo's own check refuses for its MARK: the film retired for the whole video (footage round "
          "3, gap 22) - one take's captions never")
    P = os.path.join("projects", "rv8")
    shutil.rmtree(P, ignore_errors=True)
    os.makedirs(os.path.join(P, "media")); os.makedirs(os.path.join(P, "review"))
    shots = [{"id": 1, "kind": "video", "start": 0.0, "queries": ["Stargate Abilene construction drone"], "must_show": "Stargate buildings"},
             {"id": 2, "kind": "video", "start": 5.0, "queries": ["Stargate Abilene campus"], "must_show": "the Stargate campus"}]
    reg = {"1": yt(1, "OLDCLIP0001", "Stargate site", "Someone"), "2": yt(2, "OLDCLIP0002", "Stargate campus", "Someone")}
    for k in reg:
        open(os.path.join(P, reg[k]["file"]), "wb").write(f"OLDF{k}".encode() + b"\0" * 64)
    jw(os.path.join(P, "plan.json"), {"subject": "Stargate Abilene", "any_license": True, "shots": shots})
    jw(os.path.join(P, "sources.json"), reg)
    jw(os.path.join(P, "words.json"), {"duration": 10.0, "words": []})
    films = [{"id": "FILMLOGO001", "name": "sf_FILMLOGO001", "title": "Abilene from above", "channel": "Drone Co"},
             {"id": "FILMCAPT001", "name": "sf_FILMCAPT001", "title": "Abilene tour", "channel": "KTXS News"}]
    jw(os.path.join(P, "pool", "subject_films.json"), {"v": 1, "subject": "Stargate Abilene", "films": films})
    jw(os.path.join(P, "review", "misses.json"), [
        {"id": i, "ok": False, "severity": "hard", "problem": pr, "fix": "the Stargate buildings", "queries": [shots[i - 1]["queries"][0]],
         "batch": "b1", "seen": R._seen_now(P, reg[str(i)]), "route": "redo"}
        for i, pr in ((1, "a station mark in the corner"), (2, "burnt-in captions over the picture"))])
    take = lambda i, f: yt(i, f["id"], f["title"], f["channel"], film=f["name"], take=[1.0, 12.0], query="subject films")
    table = {(1, 1): (take(1, films[0]), "LOGO FILM1"), (1, 2): (take(2, films[1]), "CAPS FILM2")}
    calls, real = [], R.subprocess.run
    R.subprocess.run = fake_fetch(P, calls, table)
    G.overlay_reason = lambda path, line_text="": (fake_overlay(path) or (
        "burnt-in captions / text bar (3 of 5 frames)" if "CAPS" in tag(path) else None))
    try:
        quiet(R.redo, "rv8")
    finally:
        R.subprocess.run, G.overlay_reason = real, fake_overlay
    st = {f["id"]: f for f in jl(os.path.join(P, "pool", "subject_films.json"))["films"]}
    reg = jl(os.path.join(P, "sources.json"))
    ok(reg["1"].get("kept") and st["FILMLOGO001"].get("bad_by") == "redo"
       and str(st["FILMLOGO001"].get("bad") or "").startswith("another channel's logo"),
       "a film take refused for another channel's logo: its old clip back AND the film retired in pool/subject_films.json (bad_by "
       f"'redo') - fetch's next run leaves it out ({st['FILMLOGO001'].get('bad')})")
    ok(reg["2"].get("kept") and not st["FILMCAPT001"].get("bad"),
       "...a film take refused for its captions: its old clip back, the film NOT retired (one take's captions)")
    bad = R._rejected_videos(P)
    ok(bad.get("FILMLOGO001") == {"overlay"} and "FILMCAPT001" not in bad,
       f"...and the redo's own plain rows read back the same way (the film's mark: every redo shot avoids it; its captions: no) "
       f"({sorted(bad)})")


def part2h():
    print("2h. a presenter verdict: the new clip refused for a face in even 1 of 5 frames; a subject film's take refused for "
          "something of that take: that take avoided, never the film nor its channel (footage round 3, gap 21)")
    from studio import fetch as F
    P = os.path.join("projects", "rv9")
    shutil.rmtree(P, ignore_errors=True)
    os.makedirs(os.path.join(P, "media")); os.makedirs(os.path.join(P, "review"))
    shots = [{"id": i, "kind": "video", "start": (i - 1) * 5.0, "queries": [f"Stargate Abilene campus {i}"],
              "must_show": "the Stargate campus"} for i in (1, 2, 3, 4)]
    reg = {str(i): yt(i, f"OLDCLIP000{i}", "Stargate site", "Someone") for i in (1, 2, 3, 4)}
    for k in reg:
        open(os.path.join(P, reg[k]["file"]), "wb").write(f"OLDP{k}".encode() + b"\0" * 64)
    jw(os.path.join(P, "plan.json"), {"subject": "Stargate Abilene", "any_license": True, "shots": shots})
    jw(os.path.join(P, "sources.json"), reg)
    jw(os.path.join(P, "words.json"), {"duration": 20.0, "words": []})
    films = [{"id": "FILMCAPS003", "name": "sf_FILMCAPS003", "title": "Abilene tour", "channel": "KTXS News"},
             {"id": "FILMHOST004", "name": "sf_FILMHOST004", "title": "Abilene site visit", "channel": "OpenAI"}]
    jw(os.path.join(P, "pool", "subject_films.json"), {"v": 1, "subject": "Stargate Abilene", "films": films})
    for f in films:                                                     # (the films are on this PC: their other takes cut here)
        open(os.path.join(P, "pool", f["name"] + ".mp4"), "wb").write(b"FILM" + b"\0" * 64)
    jw(os.path.join(P, "review", "misses.json"), [
        {"id": i, "ok": False, "severity": "hard", "problem": pr, "fix": "the Stargate campus", "queries": [shots[i - 1]["queries"][0]],
         "batch": "b1", "seen": R._seen_now(P, reg[str(i)]), "route": "redo"}
        for i, pr in ((1, "a TV presenter talking to the camera in front of the site"), (2, "a slide with a revenue chart"),
                      (3, "burnt-in captions over the picture"), (4, "a reporter's interview at the gate"))])
    take = lambda i, f: yt(i, f["id"], f["title"], f["channel"], film=f["name"], take=[1.0, 12.0], query="subject films")
    table = {(1, 1): (yt(1, "NEWFACE0001", "Stargate Abilene tour", "Some Vlog"), "FACE1 NEW1"),
             (1, 2): (yt(2, "NEWFACE0002", "Stargate Abilene campus", "Drone Co"), "FACE1 NEW2"),
             (1, 3): (take(3, films[0]), "CAPS FILM3"), (1, 4): (take(4, films[1]), "FACE1 FILM4")}
    looked = []

    def head_at(path, times, need=None):                               # (the face finder: a face in ONE of the 5 frames)
        looked.append((os.path.basename(path), need))
        return "FACE1" in tag(path) and (need or F.HEAD_MIN) <= 1
    calls, real = [], R.subprocess.run
    saved = (F._head_at, F._probe, G.overlay_reason)
    R.subprocess.run = fake_fetch(P, calls, table)
    F._head_at, F._probe = head_at, (lambda path: (1280, 720, 6.0))
    G.overlay_reason = lambda path, line_text="": (fake_overlay(path) or (
        "burnt-in captions / text bar (3 of 5 frames)" if "CAPS" in tag(path) else None))
    try:
        _, out = quiet(R.redo, "rv9")
    finally:
        R.subprocess.run = real
        F._head_at, F._probe, G.overlay_reason = saved
    reg = jl(os.path.join(P, "sources.json")); plan = jl(os.path.join(P, "plan.json")); by = {s["id"]: s for s in plan["shots"]}
    ok(reg["1"].get("kept") and "talking head (1 of 5 frames" in (reg["1"].get("refused") or {}).get("why", "")
       and "NEWFACE0001" in by[1].get("avoid", []) and ("shot_2.mp4", 1) not in looked and reg["2"]["id"] == "NEWFACE0002",
       f"a shot refused for a presenter: its new clip with a big face in 1 of 5 frames is refused (the fetch's 2-of-5 rule passed it), "
       f"its old clip back, the video avoided; a slide verdict's new clip is never face-checked ({looked})")
    st = {f["id"]: f for f in jl(os.path.join(P, "pool", "subject_films.json"))["films"]}
    ok(reg["3"].get("kept") and by[3].get("avoid_takes") == [{"id": "FILMCAPS003", "take": [1.0, 12.0]}]
       and "FILMCAPS003" not in by[3].get("avoid", []) and "KTXS News" not in (plan.get("avoid_channels") or [])
       and not st["FILMCAPS003"].get("bad"),
       f"a subject film's take refused for its burnt-in captions: its old clip back, THAT TAKE avoided (avoid_takes "
       f"{by[3].get('avoid_takes')}) - never the film's id nor its channel (was: KTXS News banned; the film's other takes are cut "
       f"on this PC)")
    ok(reg["4"].get("kept") and by[4].get("avoid_takes") == [{"id": "FILMHOST004", "take": [1.0, 12.0]}]
       and "FILMHOST004" not in by[4].get("avoid", []) and "this take of the subject film avoided" in out,
       "...and a film take with a face on a presenter verdict: that take avoided, the console says so")


def part2i():
    print("2i. the redo path's stricter overlay passes (footage round 3, batch 9: gate.overlay_more - one frame's wide subtitle, a "
          "mark in 4 of 5 frames, 3-frame medians): a soft miss keeps its old clip, an overlay verdict searches once more - never a "
          "channel ban, a retired film or a whole-video verdict for later redos")
    P = os.path.join("projects", "rv10")
    shutil.rmtree(P, ignore_errors=True)
    os.makedirs(os.path.join(P, "media")); os.makedirs(os.path.join(P, "review"))
    shots = [{"id": i, "kind": "video", "start": (i - 1) * 5.0, "queries": [f"great white shark breach {i}"],
              "must_show": "a great white breaching"} for i in (1, 2, 3, 4, 5, 6)]
    reg = {str(i): yt(i, f"OLDSHARK00{i}", "a shark", "Ocean Clips") for i in (1, 2, 3, 4, 5, 6)}
    for k in reg:
        open(os.path.join(P, reg[k]["file"]), "wb").write(f"OLDM{k}".encode() + b"\0" * 64)
    jw(os.path.join(P, "plan.json"), {"subject": "Great White Shark", "any_license": True, "shots": shots})
    jw(os.path.join(P, "sources.json"), reg)
    jw(os.path.join(P, "words.json"), {"duration": 30.0, "words": []})
    films = [{"id": "FILMFAINT05", "name": "sf_FILMFAINT05", "title": "Great whites of Gansbaai", "channel": "Shark Docs"}]
    jw(os.path.join(P, "pool", "subject_films.json"), {"v": 1, "subject": "Great White Shark", "films": films})
    open(os.path.join(P, "pool", films[0]["name"] + ".mp4"), "wb").write(b"FILM" + b"\0" * 64)
    mark = "a see-through mark sits in the bottom right corner from the second frame on"
    jw(os.path.join(P, "review", "misses.json"), [
        {"id": i, "ok": False, "severity": sv, "problem": pr, "fix": "a great white breaching", "queries": [shots[i - 1]["queries"][0]],
         "batch": "b1", "seen": R._seen_now(P, reg[str(i)]), "route": "redo"}
        for i, sv, pr in ((1, "soft", "a distant splash, the shark hard to see"), (2, "soft", "a distant splash, the shark hard to see"),
                          (3, "hard", mark), (4, "hard", "a reef shark, not a great white"), (5, "hard", mark),
                          (6, "soft", "a distant splash, the shark hard to see"))])
    take = lambda i, f: yt(i, f["id"], f["title"], f["channel"], film=f["name"], take=[1.0, 12.0], query="subject films")
    table = {(1, 1): (yt(1, "NEWFAINT001", "Great white breach", "Drone Co"), "FAINT NEW1"),
             (1, 2): (yt(2, "NEWCLEAN002", "Great white breach slow motion", "Drone Co"), "CLEAN NEW2"),
             (1, 3): (yt(3, "NEWFAINT003", "Great white breaching Seal Island", "Sky Clips"), "FAINT NEW3"),
             (1, 4): (yt(4, "NEWFAINT004", "Great white breach South Africa", "Sky Clips"), "FAINT NEW4"),
             (1, 5): (take(5, films[0]), "FAINT FILM5"),
             (1, 6): (yt(6, "NEWFAINT006", "Great white breach", "Drone Co"), "FAINT NEW6")}
    SC.clear()
    SC.update({"OLDM1": {"*": 0.3}, "FAINT NEW1": {"*": 0.6}, "OLDM2": {"*": 0.3}, "CLEAN NEW2": {"*": 0.6},
               "OLDM6": {"*": 0.3}, "FAINT NEW6": {"*": 0.6}})
    calls, real = [], R.subprocess.run
    R.subprocess.run = fake_fetch(P, calls, table)
    # (shot 6: a line ABOUT text keeps it, as the gate's own checks - the guard passes overlay_more the line words)
    said0, gate0 = R._said, (G.file_reason, G.slide_prob, G.prefetch)
    R._said = lambda words, a, b: "the subtitles on screen said" if a >= 25.0 else said0(words, a, b)
    # (the soft guard's other gate checks on these byte-tagged files: passed - no ffmpeg, no picture-check model here)
    G.file_reason, G.slide_prob, G.prefetch = (lambda path: None), (lambda path, ws=None, lt="": None), (lambda path, extra=None: None)
    try:
        _, out = quiet(R.redo, "rv10")
    finally:
        R.subprocess.run, R._said = real, said0
        G.file_reason, G.slide_prob, G.prefetch = gate0
    reg = jl(os.path.join(P, "sources.json")); plan = jl(os.path.join(P, "plan.json")); by = {s["id"]: s for s in plan["shots"]}
    st = {f["id"]: f for f in jl(os.path.join(P, "pool", "subject_films.json"))["films"]}
    rf = lambda i: (reg[str(i)].get("refused") or {})
    ok(reg["1"].get("kept") and "4 of 5 frames" in rf(1).get("why", "") and "a soft miss keeps its old clip" in rf(1).get("why", "")
       and rf(1).get("how") == "keep" and "NEWFAINT001" in by[1].get("avoid", []),
       f"a soft miss's new clip (scores higher) with a mark only overlay_more sees: refused, how 'keep', the old clip back ({rf(1)})")
    ok(reg["2"]["id"] == "NEWCLEAN002" and "refused" not in reg["2"], "...a clean new clip that scores higher replaces the soft miss")
    ok(reg["6"]["id"] == "NEWFAINT006" and "refused" not in reg["6"],
       "...a line about text / subtitles keeps it (gate.DOC_WORDS from the words said over the shot, as _fetch_checks)")
    ok(reg["3"].get("kept") and "4 of 5 frames" in rf(3).get("why", "") and rf(3).get("how") == "search"
       and "NEWFAINT003" in by[3].get("avoid", []) and len(calls) == 2 and "3" in calls[1][-1].split(",") and "1" not in calls[1][-1].split(","),
       f"an overlay verdict's new clip: refused, searched once more, the video avoided - the soft miss is not searched again "
       f"({[c[-1] for c in calls]})")
    ok(reg["4"]["id"] == "NEWFAINT004" and "refused" not in reg["4"],
       "...a verdict that names no overlay (another species): overlay_more is not its question")
    new_ch = {"Drone Co", "Sky Clips", "Shark Docs"}
    ok(not new_ch & set(plan.get("avoid_channels") or []) and not any(new_ch & set(s.get("avoid_channels") or []) for s in plan["shots"]),
       f"no channel ban from a stricter pass's verdict (a false alarm costs the old clip / one search, never a channel) - only the "
       f"review's own verdict on the old clips' channel ({plan.get('avoid_channels')})")
    ok(reg["5"].get("kept") and by[5].get("avoid_takes") == [{"id": "FILMFAINT05", "take": [1.0, 12.0]}]
       and not st["FILMFAINT05"].get("bad") and "FILMFAINT05" not in by[5].get("avoid", []),
       f"a subject film's take: that take avoided, the film never retired for a stricter pass's mark ({st['FILMFAINT05'].get('bad')})")
    rej = [json.loads(x) for x in open(os.path.join(P, "rejected.jsonl"), encoding="utf-8")]
    rr = {r["source"].split("@")[0]: r for r in rej if "review redo" in r["reason"]}
    bad = R._rejected_videos(P)
    ok({"NEWFAINT001", "NEWFAINT003", "FILMFAINT05"} <= set(rr) and all(rr[v].get("check") == "overlay_more" for v in rr)
       and not {"NEWFAINT001", "NEWFAINT003", "FILMFAINT05"} & set(bad),
       f"its rows are in rejected.jsonl (check 'overlay_more') but never read back as a whole-video verdict for later redos "
       f"({sorted(bad)})")


def part2e():
    print("2e. a channel ban: the shot whose clip carried the mark; every shot only once MARK_SHOTS shots refused it so")
    P = os.path.join("projects", "rv6")
    shutil.rmtree(P, ignore_errors=True)
    os.makedirs(P)
    # the Ediacaran sample after the fix-up's verification (2026-11-11): shot 14's verdict was a burnt-in "credit: Franz Anthony"
    # in one Life Through Time illustration - all 8 of that channel's uploads, its Dickinsonia film too, went into the avoid list
    # of shots 4, 11 and 12 (an ice floe, a diorama, the Dover cliffs), and shot 11 lost its first run's right Dickinsonia fossil
    mw = lambda p, ch, k: {"kinds": k, "problem": p, "channel": ch}
    plan = {"subject": "Ediacaran biota", "shots": [
        {"id": 4, "kind": "video", "queries": ["Snowball Earth frozen globe"], "miss_why": mw("a few ice floes, not a globe", "PBS Eons", [])},
        {"id": 11, "kind": "video", "queries": ["Dickinsonia fossil"], "miss_why": mw("a museum diorama", "Field Museum", [])},
        {"id": 12, "kind": "video", "queries": ["White Sea cliffs"], "miss_why": mw("the White Cliffs of Dover", "Drone 45", [])},
        {"id": 14, "kind": "video", "queries": ["Ediacaran biota first animals"],
         "miss_why": mw("another creator's illustration with burnt-in 'credit: Franz Anthony' text", "Life Through Time", ["overlay"])}]}
    jw(os.path.join(P, "searches.json"), {"searches": [{"q": "Dickinsonia fossil", "hits": [
        {"id": "ZWQWO0aZVPA", "title": "Dickinsonia: How did it move?", "channel": "Life Through Time"},
        {"id": "szlQKOuAqLA", "title": "The Blueflower Formation Ediacaran fossils", "channel": "Life Through Time"},
        {"id": "FOXB0000001", "title": "Stargate sneak peek", "channel": "Fox Business"},
        {"id": "FOXB0000002", "title": "Stargate tour", "channel": "Fox Business"}]}]})
    p1 = json.loads(json.dumps(plan))
    _, n_ch = R._seed_avoid(P, p1, [4, 11, 12, 14])
    by = {s["id"]: s for s in p1["shots"]}
    ok({"ZWQWO0aZVPA", "szlQKOuAqLA"} <= set(by[14].get("avoid", [])) and not any(
        {"ZWQWO0aZVPA", "szlQKOuAqLA"} & set(by[i].get("avoid", [])) for i in (4, 11, 12)),
       "one shot's credit line bans its channel for that shot only: shot 11 keeps Life Through Time's 'Dickinsonia: How did it "
       "move?' (was avoided on shots 4, 11, 12 too)")
    p2 = json.loads(json.dumps(plan))
    for i in (11, 14):
        next(s for s in p2["shots"] if s["id"] == i)["avoid_channels"] = ["Fox Business"]
    R._seed_avoid(P, p2, [4, 11, 12, 14])
    ok(all({"FOXB0000001", "FOXB0000002"} <= set(s.get("avoid", [])) for s in p2["shots"]),
       f"a channel refused for a mark on {R.MARK_SHOTS} shots (a news ticker on every upload) is banned for every redo shot")
    own, wide = R._mark_chans(p2)
    ok(own.get(14) == {"lifethroughtime", "foxbusiness"} and wide == {"foxbusiness"},
       "the bans: each shot's own channels (its verdict + its avoid_channels), the ones on 2+ shots for all")
    # footage round 3, gap 21 (critic A): a verdict on ONE TAKE of a subject film on this PC (its subtitles) bans that take - never
    # its channel: _verdict stored the channel of every YouTube entry and _mark_chans derived the ban from it again, so through
    # _seed_avoid / fetch._chan_bans the whole film (and the channel's other films) went after all
    from studio import fetch as F
    films = [{"id": f"KTXSFILM00{k}", "name": f"sf_KTXSFILM00{k}", "title": f"Abilene film {k}", "channel": "KTXS News"} for k in (1, 2)]
    jw(os.path.join(P, "pool", "subject_films.json"), {"v": 1, "subject": "Stargate Abilene", "films": films})
    for f in films:
        open(os.path.join(P, "pool", f["name"] + ".mp4"), "wb").write(b"FILM" + b"\0" * 64)
    p3 = {"subject": "Stargate Abilene", "shots": [{"id": i, "kind": "video", "queries": ["Stargate Abilene campus"]} for i in (3, 9)]}
    for s, f in zip(p3["shots"], films):
        e = {"platform": "youtube", "id": f["id"], "title": f["title"], "channel": f["channel"], "kind": "video", "film": f["name"],
             "take": [2.0, 14.0], "from": 3.0, "to": 9.0, "file": f"media/shot_{s['id']}.mp4"}
        R._verdict(p3, s, {"problem": "burnt-in subtitles over the campus", "fix": "the campus"}, e, P)
        R.avoid_old(s, e, P)
    own3, wide3 = R._mark_chans(p3)
    cx3 = types.SimpleNamespace(plan=p3, com=False)
    ok(all((s.get("miss_why") or {}).get("take") == [2.0, 14.0] and s.get("avoid_takes") and not s.get("avoid_channels")
           and not s.get("avoid") for s in p3["shots"]) and not p3.get("avoid_channels") and not own3 and not wide3
       and not F._chan_bans(cx3, p3["shots"][0]),
       f"a film take's subtitles on 2 shots: each verdict marks its take (miss_why 'take', avoid_takes) - no channel ban on the shot, "
       f"in plan.json, from _mark_chans ({own3}, {wide3}) nor fetch._chan_bans (was: KTXS News banned for every shot)")


def part2d():
    print("2d. a commentary video: its official channel's own logo is no reason to ban it, no picture-score test")
    P = os.path.join("projects", "rv5")
    shutil.rmtree(P, ignore_errors=True)
    os.makedirs(os.path.join(P, "media")); os.makedirs(os.path.join(P, "review"))
    shots = [{"id": 1, "kind": "video", "start": 0.0, "queries": ["Doctor Doom official trailer"], "must_show": "Doctor Doom"},
             {"id": 2, "kind": "video", "start": 5.0, "queries": ["Fantastic Four First Steps official trailer"], "must_show": "the team"}]
    reg = {"1": yt(1, "OLDDOOM0001", "Fantastic Four: First Steps | Official Trailer", "Marvel Entertainment"),
           "2": yt(2, "OLDTEAM0002", "Fantastic Four: First Steps | Teaser", "Marvel Entertainment")}
    for k, b in (("1", "OLDA"), ("2", "OLDB")):
        open(os.path.join(P, reg[k]["file"]), "wb").write(b.encode() + b"\0" * 64)
    jw(os.path.join(P, "plan.json"), {"subject": "Fantastic Four", "commentary": True, "any_license": True, "shots": shots})
    jw(os.path.join(P, "sources.json"), reg)
    jw(os.path.join(P, "words.json"), {"duration": 10.0, "words": []})
    jw(os.path.join(P, "searches.json"), {"searches": [{"q": "Fantastic Four First Steps official trailer", "cc": False, "t": 1, "hits": [
        {"id": "MARVELHIT01", "title": "Fantastic Four: First Steps | Final Trailer", "channel": "Marvel Entertainment"}]}]})
    jw(os.path.join(P, "review", "misses.json"), [
        {"id": 1, "ok": False, "severity": "soft", "problem": "another scene of the film, Doom not in it", "fix": "Doctor Doom",
         "queries": ["Doctor Doom scene official"], "batch": "b1", "seen": R._seen_now(P, reg["1"]), "route": "redo"},
        {"id": 2, "ok": False, "severity": "hard", "problem": "the studio's logo is burnt in at the corner, a title card", "fix": "the team",
         "queries": ["Fantastic Four team scene official"], "batch": "b1", "seen": R._seen_now(P, reg["2"]), "route": "redo"}])
    SC.clear(); SC.update({"OLDA": {"*": 0.9}, "NEWLOW1": {"*": 0.2}})
    table = {(1, 1): (yt(1, "NEWDOOM0001", "Doctor Doom scene | Official Clip", "Marvel Entertainment"), "NEWLOW1"),
             (1, 2): (yt(2, "NEWTEAM0002", "The Fantastic Four | Official Clip", "Marvel Entertainment"), "LOGO NEWTEAM")}
    calls, real = [], R.subprocess.run
    R.subprocess.run = fake_fetch(P, calls, table)
    try:
        _, out = quiet(R.redo, "rv5")
    finally:
        R.subprocess.run = real
    reg = jl(os.path.join(P, "sources.json")); plan = jl(os.path.join(P, "plan.json"))
    ok(reg["1"]["id"] == "NEWDOOM0001" and "refused" not in reg["1"],
       "a soft miss's new official clip is kept although the picture check scores it lower (it knows no character)")
    ok(reg["2"]["id"] == "NEWTEAM0002" and not plan.get("avoid_channels") and "MARVELHIT01" not in plan["shots"][1].get("avoid", [])
       and len(calls) == 1, "the official channel is never banned for its own logo, no forced overlay check, no 2nd search")


def part2j():
    print("2j. a commentary video's re-upload (2026-11-17, any upload of the work): an overlay verdict's new re-upload is checked "
          "for another creator's mark - an official clip never")
    P = os.path.join("projects", "rv9")
    shutil.rmtree(P, ignore_errors=True)
    os.makedirs(os.path.join(P, "media")); os.makedirs(os.path.join(P, "review"))
    shots = [{"id": 1, "kind": "video", "start": 0.0, "queries": ["Naruto vs Pain fight scene"], "must_show": "Naruto and Pain"},
             {"id": 2, "kind": "video", "start": 5.0, "queries": ["Pain Naruto Shippuden scene"], "must_show": "Pain"}]
    reg = {"1": yt(1, "OLDNARUTO01", "Naruto vs Pain Full Fight", "Konoha Scenes", reupload=True),
           "2": yt(2, "OLDNARUTO02", "Naruto vs Pain HD", "Shinobi Uploads", reupload=True)}
    for k, b in (("1", "OLDA"), ("2", "OLDB")):
        open(os.path.join(P, reg[k]["file"]), "wb").write(b.encode() + b"\0" * 64)
    jw(os.path.join(P, "plan.json"), {"subject": "Naruto", "commentary": True, "any_license": True, "shots": shots})
    jw(os.path.join(P, "sources.json"), reg)
    jw(os.path.join(P, "words.json"), {"duration": 10.0, "words": []})
    jw(os.path.join(P, "review", "misses.json"), [
        {"id": 1, "ok": False, "severity": "hard", "problem": "another channel's watermark is burnt in at the corner", "fix": "Naruto",
         "queries": ["Naruto vs Pain full fight"], "batch": "b1", "seen": R._seen_now(P, reg["1"]), "route": "redo"},
        {"id": 2, "ok": False, "severity": "hard", "problem": "a station mark in the corner", "fix": "Pain",
         "queries": ["Pain Naruto Shippuden clip"], "batch": "b1", "seen": R._seen_now(P, reg["2"]), "route": "redo"}])
    SC.clear()
    table = {(1, 1): (yt(1, "NEWREUP0001", "Naruto vs Pain Full Fight 1080p", "Anime Uploads", reupload=True), "LOGO NEWREUP"),
             (1, 2): (yt(2, "NEWCRUNCH02", "Pain's Assault | Naruto Shippuden", "Crunchyroll"), "LOGO NEWCRUNCH")}
    calls, real = [], R.subprocess.run
    R.subprocess.run = fake_fetch(P, calls, table)
    try:
        _, out = quiet(R.redo, "rv9")
    finally:
        R.subprocess.run = real
    reg = jl(os.path.join(P, "sources.json"))
    rej = open(os.path.join(P, "rejected.jsonl"), encoding="utf-8").read() if os.path.exists(os.path.join(P, "rejected.jsonl")) else ""
    ok(reg["1"]["id"] == "OLDNARUTO01" and "NEWREUP0001" in rej and "logo / watermark" in rej and len(calls) == 2,
       f"the new re-upload carrying another creator's mark is refused (the old clip back, one more search) - it was kept: "
       f"commentary videos had no forced overlay check ({reg['1'].get('id')}, {len(calls)} fetches)")
    ok(reg["2"]["id"] == "NEWCRUNCH02" and "NEWCRUNCH02" not in rej,
       "...the official channel's new clip keeps its own logo (no forced overlay check, as before)")


# ---------------------------------------------------------------------------------------------------- part 3: fill
@contextlib.contextmanager
def no_ffprobe(length="30"):
    run, ff = R.subprocess.run, R._ff
    R.subprocess.run = lambda *a, **k: types.SimpleNamespace(stdout=length, returncode=0)
    R._ff = lambda: ""
    try:
        yield
    finally:
        R.subprocess.run, R._ff = run, ff


def project3(slug, lenders, targets, subject="Ediacaran biota", pool=None):
    """lenders: [(id, start, title, tag)], targets: [(id, start, queries, must_show)] -> projects/<slug>"""
    P = os.path.join("projects", slug)
    shutil.rmtree(P, ignore_errors=True)
    os.makedirs(os.path.join(P, "media"))
    shots, reg = [], {}
    for i, st, title, tg in lenders:
        shots.append({"id": i, "kind": "video", "start": st, "queries": ["x"], "must_show": "x"})
        reg[str(i)] = yt(i, f"LEND{i:07d}", title, "Somebody")
        open(os.path.join(P, reg[str(i)]["file"]), "wb").write(tg.encode() + b"\0" * 4096)   # (>= _MIN_PIC_BYTES: judged)
    for i, st, qs, ms in targets:
        shots.append({"id": i, "kind": "video", "start": st, "queries": qs, "must_show": ms})
        reg[str(i)] = yt(i, f"TARG{i:07d}", "a rejected clip", "Somebody")
        open(os.path.join(P, reg[str(i)]["file"]), "wb").write(b"REJECTED" + b"\0" * 4096)
    shots.sort(key=lambda s: s["start"])
    jw(os.path.join(P, "plan.json"), {"subject": subject, "shots": shots})
    jw(os.path.join(P, "sources.json"), reg)
    jw(os.path.join(P, "words.json"), {"duration": shots[-1]["start"] + 5.0, "words": []})
    if pool:
        from PIL import Image
        os.makedirs(os.path.join(P, "pool_photos"))
        for k, p in enumerate(pool["photos"]):
            Image.new("RGB", (80, 60), (40 * k, 90, 120)).save(os.path.join(P, "pool_photos", p["file"]))
        jw(os.path.join(P, "pool_photos", "pool.json"), {"subject": subject, "photos": pool["photos"]})
        for sid, e in (pool.get("reg") or {}).items():
            reg[sid] = e
            open(os.path.join(P, e["file"]), "wb").write(b"COMMONS" + b"\0" * 4096)
        jw(os.path.join(P, "sources.json"), reg)
    return P


def part3():
    print("3. fill: only a clip that shows THE TARGET's line, the best first; the subject's own photo first")
    SC.clear()
    t1 = ["ocean chemistry change", "Snowball Earth ice melting ocean"]
    SC.update({"SEAFLOOR": {"*": 0.0}, "CHEMISTRY": {"*": 0.62}, "BUBBLES": {"*": 0.9}, "REJECTED": {"*": 0.0}})
    P = project3("fl1", [(2, 5.0, "Ediacaran ocean chemistry animation", "CHEMISTRY"), (3, 30.0, "Ediacaran sea floor reconstruction", "SEAFLOOR")],
                 [(1, 0.0, t1, "the oceans changing chemically")])
    with no_ffprobe():
        _, out = quiet(R.fill, "fl1", [1])
    r = jl(os.path.join(P, "sources.json"))
    ok(r["1"].get("reused_from") == 2,
       "the clip that shows the target's own line (0.62) is lent - not the farthest on-topic title (a sea-floor render at 0.0 for "
       "'the oceans changed chemically': the member's video)")
    P = project3("fl2", [(2, 5.0, "Ediacaran sea floor reconstruction", "SEAFLOOR")], [(1, 0.0, t1, "the oceans changing chemically")])
    with no_ffprobe():
        _, out = quiet(R.fill, "fl2", [1])
    r = jl(os.path.join(P, "sources.json"))
    ok(r["1"]["id"] == "TARG0000001" and "reused_from" not in r["1"] and "none shows the line" in out,
       "no on-topic clip shows the line (all under FILL_MIN): the shot keeps its clip (the card agent next) - said")
    P = project3("fl3", [(2, 5.0, "B-roll: footage of bubbles rising", "BUBBLES")],
                 [(1, 0.0, ["Dickinsonia fossil b-roll", "microbial mat drone footage"], "a Dickinsonia fossil")], subject="Charnia")
    with no_ffprobe():
        _, out = quiet(R.fill, "fl3", [1])
    r = jl(os.path.join(P, "sources.json"))
    ok("reused_from" not in r["1"] and "a pool of 0 on-topic clips" in out,
       "a stock word of the target's searches ('b-roll', 'footage', 'drone') never makes a lender's title on-topic")
    SC["CAMPUS"] = {"Abilene seen from above": 0.478, "eight colossal structures rise": 0.988, "*": 0.0}
    P = project3("fl3b", [(3, 30.0, "Stargate project Abilene tx", "CAMPUS")],
                 [(1, 0.0, ["Abilene Texas drone"], "Abilene seen from above"), (2, 5.0, ["Stargate Abilene construction"], "eight colossal structures rise")],
                 subject="Stargate Abilene")
    with no_ffprobe():
        quiet(R.fill, "fl3b", [1, 2])
    r = jl(os.path.join(P, "sources.json"))
    ok(r["2"].get("reused_from") == 3 and "reused_from" not in r["1"],
       "the best pairs first: the Stargate-campus aerial goes to the line it shows (0.988), not to the earlier 'This is Abilene' "
       "(0.478) - one window on screen twice at most")
    G.score = lambda path, texts: None                               # the picture check off: the old order, unchanged
    try:
        P = project3("fl4", [(2, 5.0, "Ediacaran ocean chemistry animation", "CHEMISTRY"), (3, 30.0, "Ediacaran sea floor reconstruction", "SEAFLOOR")],
                     [(1, 0.0, t1, "the oceans changing chemically")])
        with no_ffprobe():
            quiet(R.fill, "fl4", [1])
        ok(jl(os.path.join(P, "sources.json"))["1"].get("reused_from") == 3, "the picture check off (no model): fill lends as before")
    finally:
        G.score = fake_score
    # the subject's own photos first
    photos = [{"file": "p01.jpg", "title": "File:DickinsoniaCostata.jpg", "url": "https://commons.wikimedia.org/wiki/File:DickinsoniaCostata.jpg",
               "license": "CC BY-SA 4.0", "author": "x"},
              {"file": "p02.jpg", "title": "File:Ediacaran ecosystem diorama NMNH.jpg", "url": "https://commons.wikimedia.org/wiki/File:NMNH.jpg"}]
    lend = [(k, k * 5.0, "unrelated harbour", "SEAFLOOR") for k in (1, 3, 5, 6, 7, 8)]
    P = project3("fl5", lend, [(2, 10.0, ["Dickinsonia fossil"], "Dickinsonia fossil"), (4, 20.0, ["Dickinsonia ribs"], "Dickinsonia ribs"),
                               (9, 45.0, ["Dickinsonia mats"], "Dickinsonia on mats")],
                 pool={"photos": photos, "reg": {"7": pic(7, "wikimedia", "File:Ediacaran_ecosystem_diorama_NMNH.jpg", "u7")}})
    real_score = SP.Pool.score
    SP.Pool.score = lambda self, texts: {"p01.jpg": 0.99, "p02.jpg": 0.9}
    try:
        with no_ffprobe():
            _, out = quiet(R.fill, "fl5", [2, 4, 9])
    finally:
        SP.Pool.score = real_score
    r = jl(os.path.join(P, "sources.json")); pl = {s["id"]: s for s in jl(os.path.join(P, "plan.json"))["shots"]}
    ok(r["2"].get("pool") == "p01.jpg" and r["2"]["file"] == "media/shot_2.jpg" and pl[2]["kind"] == "image" and r["2"]["kind"] == "image"
       and os.path.isfile(os.path.join(P, "media", "shot_2.jpg")) and r["2"]["query"] == "subject photos",
       "a line the subject's own photo shows (0.99): that photo, as the shot's own media/shot_2.jpg (Ediacaran shot 9's Dickinsonia)")
    ok(r["4"]["id"] == "TARG0000004" and "pool" not in r["4"],
       "2 shots later neither photo: p01 is on shot 2, p02 is on shot 7 already (a Commons pick of the same file) - 4+ shots apart")
    ok(r["9"].get("pool") == "p01.jpg", "7 shots later p01 again (its 2nd and last use)")
    ok("the subject's own photo for shot(s) 2,9" in out, "the console says which shots got the subject's photo")
    # a line whose searches name one of the subject's members takes a photo that names it - the picture check cannot tell them apart
    photos = [{"file": "p01.jpg", "title": "File:DickinsoniaCostata.jpg", "url": "u1"},
              {"file": "p02.jpg", "title": "File:Charnia Spun.jpg", "url": "u2"},
              {"file": "p03.jpg", "title": "File:Ediacaran ecosystem diorama NMNH.jpg", "url": "u3", "desc": "with abundant Charnia fronds"}]
    lend = [(k, k * 5.0, "unrelated harbour", "SEAFLOOR") for k in (1, 3, 4, 5, 6, 8, 9, 10, 11)]
    P = project3("fl6", lend, [(2, 10.0, ["Charnia Ediacaran frond", "Ediacaran biota fossil"], "Charnia, the feather-shaped fossil"),
                               (7, 35.0, ["Spriggina fossil", "Spriggina Ediacaran"], "Spriggina"),
                               (12, 60.0, ["strange sea floor creatures", "ancient sea floor reconstruction"], "Strange creatures")],
                 pool={"photos": photos})
    SP.Pool.score = lambda self, texts: {"p01.jpg": 0.98, "p02.jpg": 0.95, "p03.jpg": 0.9}
    try:
        with no_ffprobe():
            _, out = quiet(R.fill, "fl6", [2, 7, 12])
    finally:
        SP.Pool.score = real_score
    r = jl(os.path.join(P, "sources.json"))
    ok(r["2"].get("pool") == "p02.jpg",
       "a Charnia line takes the Charnia photo (0.95), never the Dickinsonia one that scores higher (0.98: the member's sample)")
    ok(r["7"]["id"] == "TARG0000007" and "pool" not in r["7"],
       "a line naming a member the pool has no photo of (Spriggina) takes none - not a sibling's photo")
    ok(r["12"].get("pool") == "p01.jpg", "a line whose searches name nothing: the best photo for its words")


# ---------------------------------------------------------------------------------------------------- part 4: the reproduced clips
# (research/qa/footage_1110/fixtures/projects: the two samples as these checks were written on them - the live projects/zz-fl-*
# were remade by a later run - every file pinned by md5 in fixtures/manifest.json: absent = SKIPPED, changed = a FAIL)
QA = os.path.join(ROOT, "research", "qa", "footage_1110")
REPO_P = os.path.join(QA, "fixtures", "projects")
DL = os.path.join(QA, "gate_probe", "dl")
SKIP = []


def pins_ok(paths):
    """True: every file is the pinned one (fixtures/manifest.json md5); False: one is absent; a changed one = a FAIL"""
    import hashlib
    try:
        pins = jl(os.path.join(QA, "fixtures", "manifest.json"))["files"]
    except (OSError, ValueError, KeyError):
        return False
    changed = []
    for p in paths:
        if not os.path.isfile(p):
            return False
        rel = os.path.relpath(p, QA).replace(os.sep, "/")
        h = hashlib.md5()
        with open(p, "rb") as fh:
            for b in iter(lambda: fh.read(1 << 20), b""):
                h.update(b)
        if pins.get(rel) != h.hexdigest():
            changed.append(rel)
    ok(not changed, f"the {len(paths)} fixture files are the pinned ones the checks were written on (md5)"
       + (f" - CHANGED: {changed[:6]}" if changed else ""))
    return True


def tree(d):
    """every file under d"""
    return [os.path.join(r, f) for r, _ds, fs in os.walk(d) for f in fs]


def copy_project(src_slug, dst_slug, sources=None, keep=None):
    """a temp copy of a reproduction project (plan / words / the given sources / media / pool_photos / review misses), its round-1
    clips put aside as the redo's copies (keep: {shot id: file}) - the real project is never written"""
    src, P = os.path.join(REPO_P, src_slug), os.path.join("projects", dst_slug)
    shutil.rmtree(P, ignore_errors=True)
    os.makedirs(os.path.join(P, "review"))
    for f in ("plan.json", "words.json", "rejected.jsonl", "searches.json"):
        if os.path.exists(os.path.join(src, f)):
            shutil.copy2(os.path.join(src, f), os.path.join(P, f))
    shutil.copy2(sources or os.path.join(src, "sources.json"), os.path.join(P, "sources.json"))
    for f in ("misses.json", "misses_before_redo.json"):
        if os.path.exists(os.path.join(src, "review", f)):
            shutil.copy2(os.path.join(src, "review", f), os.path.join(P, "review", f))
    shutil.copytree(os.path.join(src, "media"), os.path.join(P, "media"))
    if os.path.isdir(os.path.join(src, "pool_photos")):
        shutil.copytree(os.path.join(src, "pool_photos"), os.path.join(P, "pool_photos"))
    kd = os.path.join(P, "review", "redo_keep")
    for i, f in (keep or {}).items():
        os.makedirs(kd, exist_ok=True)
        shutil.copy2(f, os.path.join(kd, f"{i}{os.path.splitext(f)[1].lower()}"))
    return P


def part4():
    need = [os.path.join(REPO_P, "zz-fl-stargate", "media", "shot_5.mp4"), os.path.join(REPO_P, "zz-fl-ediacaran", "media", "shot_9.mp4"),
            os.path.join(QA, "zz-fl-stargate_round1_sources.json"), os.path.join(QA, "zz-fl-ediacaran_sources_fetch1.json"),
            os.path.join(DL, "sg5r1_clip.mp4")]
    if not all(os.path.exists(p) for p in need) or os.environ.get("YTA_NO_GATE"):
        print("4. the reproduced clips: SKIPPED (research/qa/footage_1110 and its fixtures are not on this PC, or the picture check off)")
        SKIP.append("4 (the reproduced clips)")
        return
    print("4. the pinned fixtures (md5)")
    if not pins_ok(need + tree(os.path.join(REPO_P, "zz-fl-stargate")) + tree(os.path.join(REPO_P, "zz-fl-ediacaran"))
                   + [os.path.join(DL, f"{n}_clip.mp4") for n in ("sg2r1", "sg4r1", "sg5r1", "sg6r1", "ed4r1", "ed11r1", "ed12r1", "ed13r1")]):
        print("4. the reproduced clips: SKIPPED (a fixture is missing)")
        SKIP.append("4 (a fixture is missing)")
        return
    print("4. the reproduced clips: the real checks on the redo's real picks (temp copies - the projects are never written)")
    fakes_off()
    res = {}
    for slug, src1, keep, right, decide, hard_refuse in (
            ("zz-fl-stargate", "zz-fl-stargate_round1_sources.json",
             {2: os.path.join(DL, "sg2r1_clip.mp4"), 4: os.path.join(DL, "sg4r1_clip.mp4"), 5: os.path.join(DL, "sg5r1_clip.mp4"),
              6: os.path.join(DL, "sg6r1_clip.mp4"), 8: os.path.join(REPO_P, "zz-fl-stargate", "media", "shot_8.jpg")},
             {3, 4, 6}, {10}, {5, 8}),
            ("zz-fl-ediacaran", "zz-fl-ediacaran_sources_fetch1.json",
             {2: os.path.join(REPO_P, "zz-fl-ediacaran", "media", "shot_2.jpg"), 4: os.path.join(DL, "ed4r1_clip.mp4"),
              11: os.path.join(DL, "ed11r1_clip.mp4"), 12: os.path.join(DL, "ed12r1_clip.mp4"), 13: os.path.join(DL, "ed13r1_clip.mp4")},
             {4, 5, 11, 13}, {9}, {2})):
        dst = slug.replace("zz-fl", "zz-chk")
        P = copy_project(slug, dst, keep={i: f for i, f in keep.items() if os.path.exists(f)})
        before = jl(os.path.join(QA, src1))
        rows = jl(os.path.join(P, "review", "misses_before_redo.json"))
        plan = jl(os.path.join(P, "plan.json")); by = {s["id"]: s for s in plan["shots"]}
        for r in rows:                     # (the verdict as the redo wrote it - the round-1 picture's md5 is gone with its file:
            #                                 the copy's media/ holds the round-2 picks, never hash those as the refused ones)
            R._verdict(plan, by[int(r["id"])], R._row(r) | {"severity": r["severity"]}, before.get(str(r["id"])),
                       os.path.join(P, "_round1_files_gone"))
            by[int(r["id"])]["miss"] = r["severity"]
        jw(os.path.join(P, "plan.json"), plan)
        targets = [int(r["id"]) for r in rows]
        t0 = time.time()
        refused, out = quiet(R._redo_check, dst, targets, {str(i): before.get(str(i)) or {} for i in targets})
        res[slug] = refused
        print(f"     {slug}: refused {sorted(refused)} in {time.time() - t0:.0f} s")
        for i, (why, how, _yt) in sorted(refused.items()):
            print(f"       shot {i}: {why[:150]} [{how}]")
        ok(hard_refuse <= set(refused) and not (right | decide) & set(refused),
           f"{slug}: the redo's repeats refused ({sorted(hard_refuse)} at least), its right picks kept ({sorted(right)}) and the "
           f"picks with no refused problem to repeat left to the 2nd look ({sorted(decide)}: no footage before)")
        reg = jl(os.path.join(P, "sources.json"))
        if slug.endswith("stargate"):
            ok(reg["5"]["id"] == "CLS3GLrI6xE" and reg["5"].get("kept") and reg["8"]["file"] == "media/shot_8.jpg",
               "Stargate 5: the Fox Business ticker refused (forced overlay check) - the round-1 clip back; 8: the 3D render "
               "refused (0.41 < 0.95) - its old still back")
        else:
            ok(reg["2"].get("kept") and reg["9"]["id"] == "MV9vax_VzmM",
               "Ediacaran 2: the same drawing via Openverse refused - the old entry back; 9 (a 3D-printed frond): its 2nd look decides, "
               "then hardmiss gives it the pool's Dickinsonia photo (below)")
    print("     fill on temp copies of the samples as they ended (the hard misses after the 2nd look):")
    for slug in ("zz-fl-ediacaran", "zz-fl-stargate"):
        dst = slug.replace("zz-fl", "zz-fill")
        P = copy_project(slug, dst)
        ids = R.hard_misses(dst)
        before = jl(os.path.join(P, "sources.json"))
        _, out = quiet(R.fill, dst, ids)
        reg = jl(os.path.join(P, "sources.json")); plan = jl(os.path.join(P, "plan.json")); by = {s["id"]: s for s in plan["shots"]}
        lent = {}
        for i in ids:
            e = reg.get(str(i)) or {}
            if e != before.get(str(i)) and e.get("file"):
                sc = (e.get("match") if e.get("pool") else G.score(os.path.join(P, e["file"]), G.wanted(by[i])))
                lent[i] = (e.get("pool") and f"subject photo {e.get('title', '')[5:45]}" or f"shot {e.get('reused_from')}'s clip", sc)
        for i, (what, sc) in sorted(lent.items()):
            print(f"       shot {i}: {what} (picture check for its line {sc:.3f})")
        ok(all(sc is not None and sc >= R.FILL_MIN for _w, sc in lent.values()),
           f"{slug}: every lend shows its line (>= {R.FILL_MIN}) - targets {ids}, filled {sorted(lent)}")
        if slug.endswith("ediacaran"):
            ok(9 in lent and "Dickinsonia" in lent[9][0], "Ediacaran 9 (Dickinsonia, nothing / a frond before): the pool's Dickinsonia photo")


def main():
    cwd, tmp = os.getcwd(), tempfile.mkdtemp(prefix="yta_redo_verdict_")
    saved = (R.SUB, R.BESIDE_FETCH)
    try:
        part1()
        os.chdir(tmp)
        R.SUB, R.BESIDE_FETCH = "", False
        fakes_on()
        part2(tmp)
        part2c()
        part2d()
        part2j()
        part2e()
        part2f()
        part2g()
        part2h()
        part2i()
        part3()
        part4()
    finally:
        fakes_off()
        R.SUB, R.BESIDE_FETCH = saved
        os.chdir(cwd)
        shutil.rmtree(tmp, ignore_errors=True)
    print(f"OK ({N[0]} checks) - {len(SKIP)} SKIPPED: {'; '.join(SKIP)}" if SKIP else f"ALL OK ({N[0]} checks)")


if __name__ == "__main__":
    main()
