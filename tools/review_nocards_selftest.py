"""Selftest: a shot with no usable footage gets a real moment, a style device or - only as the last resort, capped - a text card
(studio.review fill / hardmiss / cards, 2026-11-08).

    .venv\\Scripts\\python.exe tools\\review_nocards_selftest.py      -> "ALL OK (N checks)"

The owner rejected a 24-min video that ended with 72 plain text cards ("I hate these text cards"). Now: fill gives every filled shot
its OWN media file (a later `rushes place` that made the lender a still deleted the lender's file and the borrower's build crashed
with FileNotFoundError); the cards prompt asks for a pick of a real moment of the video's films first, then a full-screen device of
the request's style (checked like the graphics merge checks a template: spoken numbers only, its own keys, it builds), and a text
card only within max(3, 3 % of the shots); `review cards` hands the picks to studio.rushes place (faked here: no ffmpeg) and
prints N real-film picks / N style devices / N text cards / N refused. Pure Python, temp folders, no network, no render.
1c (the Smart finder's boat re-test, 2026-11-17 - Papa Tahibou TALL: "1 softer", "not everyone is doing boats"): in a top list fill refuses a donor
only when it names / was kept for a SPECIFIC thing that is not the line's own (smartlib.PoolLock -> _live_why: another entry, another
named boat - the uploader's own series, shot 17's 'Sailing Florence' clip never on a Northabout line); a donor that names nothing
specific (an unknown boat) or misses a name the line says is lent - fill is the last step before a card.
"""
import contextlib, io, json, os, shutil, subprocess, sys, tempfile, time, types

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from studio import review as R, renderdoctor as RD, rushes as RU, plan_gemini as PG

N = [0]


def ok(cond, what):
    N[0] += 1
    print(("  ok  " if cond else "FAILED: ") + what, flush=True)
    if not cond:
        raise SystemExit(1)


def quiet(fn, *a, **k):
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        r = fn(*a, **k)
    return r, out.getvalue()


@contextlib.contextmanager
def no_ffprobe(length="30"):
    """fill asks ffprobe how long each pool clip is: every clip `length` s here (the media are a few bytes)"""
    run, ff = R.subprocess.run, R._ff
    R.subprocess.run = lambda *a, **k: types.SimpleNamespace(stdout=length, returncode=0)
    R._ff = lambda: ""
    try:
        yield
    finally:
        R.subprocess.run, R._ff = run, ff


def words(text, t0, step=0.4):
    return [{"w": w, "s": round(t0 + k * step, 2), "e": round(t0 + k * step + 0.3, 2)} for k, w in enumerate(text.split())]


def write(p, obj):
    os.makedirs(os.path.dirname(p), exist_ok=True)
    json.dump(obj, open(p, "w", encoding="utf-8"), indent=1)


def rb(p):
    return open(p, "rb").read()


def yt(i, vid, title, **kw):
    return dict({"platform": "youtube", "id": vid, "title": title, "kind": "video", "file": f"media/shot_{i}.mp4", "from": 10.0, "to": 16.0,
                 "query": "USS Iowa"}, **kw)


def project(slug, shots, reg, said, dur, files=None, **plan_keys):
    """projects/<slug>: plan / sources / words, every entry's file as a few bytes (files: {path: bytes})"""
    d = os.path.join("projects", slug)
    shutil.rmtree(d, ignore_errors=True)
    os.makedirs(os.path.join(d, "media")); os.makedirs(os.path.join(d, "review"))
    write(os.path.join(d, "plan.json"), dict({"subject": "USS Iowa", "shots": shots}, **plan_keys))
    write(os.path.join(d, "sources.json"), reg)
    wl = [w for s in shots for w in words(said.get(s["id"], "and then"), s["start"] + 0.2)]
    write(os.path.join(d, "words.json"), {"duration": dur, "words": wl})
    for e in reg.values():
        if e.get("file") and not os.path.exists(os.path.join(d, e["file"])):
            open(os.path.join(d, e["file"]), "wb").write((files or {}).get(e["file"], f"CLIP:{e['file']}".encode()))
    return d, wl


def main():
    cwd, tmp = os.getcwd(), tempfile.mkdtemp(prefix="yta_nocards_")
    saved = {"place": RU.place, "P": RU.P, "fill": R.fill, "SUB": R.SUB, "BESIDE": R.BESIDE_FETCH}
    try:
        os.chdir(tmp)
        # ======================================================================== 1. fill: every filled shot its OWN file
        print("1. fill gives each filled shot its own copy of the clip - never another shot's file")
        shots = [{"id": i, "kind": "video", "start": (i - 1) * 5.0, "queries": ["USS Iowa battleship"], "must_show": "the Iowa"}
                 for i in (1, 2, 3)]
        reg = {"1": yt(1, "vidREJECT01", "a presenter's review"), "2": yt(2, "vidLENDER02", "USS Iowa leaves port"),
               "3": yt(3, "vidREJECT01", "a presenter's review", file="media/shot_1.mp4", reused_from=1)}   # an OLDER fill's borrower
        d1, _ = project("nf1", shots, reg, {}, 15.0, files={"media/shot_1.mp4": b"OLD-CLIP-OF-1", "media/shot_2.mp4": b"LENDER-TWO"})
        os.remove(os.path.join(d1, "media", "shot_3.mp4")) if os.path.exists(os.path.join(d1, "media", "shot_3.mp4")) else None
        with no_ffprobe():
            _, out = quiet(R.fill, "nf1", [1])
        r1 = json.load(open(os.path.join(d1, "sources.json"), encoding="utf-8"))
        ok(r1["1"]["reused_from"] == 2 and r1["1"]["file"] == "media/shot_1.mp4" and rb(os.path.join(d1, "media", "shot_1.mp4")) == b"LENDER-TWO",
           "the filled shot plays its OWN copy media/shot_1.mp4 of the lender's clip (sources.json never names shot_2.mp4 for it)")
        ok(r1["3"]["file"] not in ("media/shot_1.mp4", "media/shot_2.mp4") and rb(os.path.join(d1, r1["3"]["file"])) == b"OLD-CLIP-OF-1",
           f"an older fill's borrower of shot 1's file got its own copy first ({r1['3']['file']}) - its picture never changes")
        files = [e["file"] for e in r1.values() if e.get("file")]
        ok(len(files) == len(set(files)), f"no two shots play one file: {files}")
        os.remove(os.path.join(d1, "media", "shot_2.mp4"))       # `rushes place` makes the lender a still: its .mp4 goes (2026-11-08)
        ok(all(os.path.isfile(os.path.join(d1, e["file"])) for k, e in r1.items() if k != "2"),
           "the lender's file deleted later: every borrower still has its clip (tonight's FileNotFoundError at build)")
        ok("each filled shot plays its own copy" in out and "played their lender's own file (3)" in out,
           "the console says so (the older borrower got its own copy first, once - before fill wrote anything)")
        # a shot playing the very name fill writes (not a borrower: a hand-made duplicate) gets its own copy as well
        shots = [{"id": i, "kind": "video", "start": (i - 1) * 5.0, "queries": ["USS Iowa battleship"], "must_show": "the Iowa"}
                 for i in (1, 2, 3)]
        reg = {"1": yt(1, "vidREJECT01", "a presenter's review"), "2": yt(2, "vidLENDER02", "USS Iowa leaves port"),
               "3": yt(3, "vidOTHER03", "a hand edit", file="media/shot_1.mp4")}
        d1b, _ = project("nf1b", shots, reg, {}, 15.0, files={"media/shot_1.mp4": b"OLD-1", "media/shot_2.mp4": b"LENDER-2"})
        with no_ffprobe():
            _, out = quiet(R.fill, "nf1b", [1])
        r1b = json.load(open(os.path.join(d1b, "sources.json"), encoding="utf-8"))
        ok(r1b["3"]["file"] not in ("media/shot_1.mp4", "media/shot_2.mp4") and rb(os.path.join(d1b, r1b["3"]["file"])) == b"OLD-1"
           and "played a file fill writes now" in out, "a shot that plays the name fill writes (no borrower) gets its own copy first too")

        # F1: uses are counted by the clip's LINEAGE (its lender + window), never by file name: three fill runs one after another
        # (hardmiss, the render doctor, a re-run) - the lender's window stays on 2 shots at most
        shots = [{"id": i, "kind": "video", "start": (i - 1) * 5.0, "queries": ["navy ship"], "must_show": "x"} for i in range(1, 9)]
        reg = {str(i): yt(i, f"vid{i:08d}", "harbor at night") for i in range(1, 9)}
        reg["1"] = yt(1, "vidLENDER", "USS Iowa leaves port")
        dl, _ = project("nflin", shots, reg, {}, 40.0)
        for t in (3, 5, 7):
            with no_ffprobe():
                quiet(R.fill, "nflin", [t])
        rl = json.load(open(os.path.join(dl, "sources.json"), encoding="utf-8"))
        on = sorted(int(k) for k, e in rl.items() if e.get("id") == "vidLENDER" and e.get("from") == 10.0)
        ok(on == [1, 3] and rl["5"]["id"] == "vid00000005" and rl["7"]["id"] == "vid00000007"
           and rb(os.path.join(dl, rl["5"]["file"])) == b"CLIP:media/shot_5.mp4",
           f"three fill runs: the lender's window is on shots {on} (max 2 uses in all - its own copies count); shots 5 and 7 keep their "
           f"old clips (before: [1, 3, 5, 7])")
        shots = [{"id": 1, "kind": "video", "start": 0.0, "queries": ["USS Iowa battleship"], "must_show": "the Iowa",
                  "overlays": [{"type": "tag", "at": 1.0, "text": "A"}, {"type": "tag", "at": 8.0, "text": "B"}]},
                 {"id": 2, "kind": "video", "start": 12.0, "queries": ["x"]}, {"id": 3, "kind": "video", "start": 17.0, "queries": ["x"]}]
        reg = {"1": yt(1, "vidOLD", "something else"), "2": yt(2, "vidA", "USS Iowa leaves port"), "3": yt(3, "vidB", "USS Iowa at sea")}
        d2, _ = project("nf2", shots, reg, {}, 22.0)
        with no_ffprobe("8"):
            quiet(R.fill, "nf2", [1])
        p2 = json.load(open(os.path.join(d2, "plan.json"), encoding="utf-8")); r2 = json.load(open(os.path.join(d2, "sources.json"), encoding="utf-8"))
        new = [s["id"] for s in p2["shots"] if s["id"] not in (1, 2, 3)]
        ok(len(new) == 1 and r2[str(new[0])]["file"] == f"media/shot_{new[0]}.mp4" and r2["1"]["file"] == "media/shot_1.mp4"
           and os.path.isfile(os.path.join(d2, r2[str(new[0])]["file"])) and {r2["1"]["reused_from"], r2[str(new[0])]["reused_from"]} == {2, 3},
           "a long shot cut in two: each half plays its own file (shot_1.mp4, shot_<new id>.mp4)")

        # ======================================================================== 1c. a top list: the donor's name / entry check
        print("1c. a top list (the boat re-test, 2026-11-17 - Papa Tahibou TALL: '1 softer', 'not everyone is doing boats'): fill refuses a donor "
              "only when it names a specific thing that is not the line's own - never shot 17's 'Sailing Florence' clip on a "
              "Northabout line; an unknown boat and a name the line says that the donor does not are no refusal")
        said = {16: "She was built for one goal to sail all the way around the Arctic.",
                17: "It is light, it does not rust, and it is tough when it meets ice.",
                18: "Out there the sea turned grey and hard.",
                25: "The Northwest Passage Leg, about 1800 miles, took 14 days, and her crew stayed calm.",
                28: "She came home in the autumn, tired and proud. Number two, Polar Bound.",
                29: "She is a motor yacht built for the ice."}
        shots = [{"id": 16, "kind": "video", "start": 0.0, "entry": "Northabout", "must_show": "Aluminium sailboat navigating arctic sea",
                  "queries": ["Northabout Jarlath Cunnane", "Northabout aluminium boat Arctic", "Northabout Northwest Passage yacht"]},
                 {"id": 17, "kind": "video", "start": 6.0, "entry": "Northabout", "ms_parent": True,
                  "must_show": "Aluminium sailboat navigating arctic sea",
                  "queries": ["Northabout sailing yacht arctic ocean", "Northabout cutter sailboat polar ice",
                              "Northabout aluminium sailboat arctic sea"]},
                 {"id": 18, "kind": "video", "start": 12.0, "entry": "Northabout", "must_show": "Sailboat crossing a grey arctic sea",
                  "queries": ["sailboat grey arctic sea"]},
                 {"id": 25, "kind": "video", "start": 18.0, "entry": "Northabout", "must_show": "Young sailor on yacht deck",
                  "queries": ["Northwest Passage Leg", "Northwest Passage Leg Young sailor yacht deck"]},
                 {"id": 28, "kind": "video", "start": 24.5, "entry": "Northabout", "must_show": "Aluminium sailboat arriving in a harbour",
                  "queries": ["Northabout sailboat harbour arctic"]},
                 {"id": 29, "kind": "video", "start": 30.5, "entry": "Polar Bound", "must_show": "Motor yacht Polar Bound in arctic ice",
                  "queries": ["Polar Bound Northwest Passage", "Polar Bound yacht Arctic"]}]
        card = {"platform": "none", "file": None, "kind": "card", "from": 0, "to": 0}
        reg = {"16": yt(16, "rtNorthab16", "Northabout", channel="Unu Mondo Expedition"),
               "17": yt(17, "txW9Sug59v0", "Arctic Ocean Crossing – 550 miles Offshore | Sailing Florence Ep.215",
                        channel="Sailing Florence", **{"from": 419.15, "to": 426.76}),
               "18": yt(18, "rtArcCro018", "Arctic Ocean Crossing – 550 miles Offshore", channel="Blue Water Cam"),
               "25": dict(card), "28": dict(card), "29": dict(card)}
        dt, _ = project("nfent", shots, reg, said, 36.0, subject="", topic=True,
                        list=[{"t": 0.0, "name": "Northabout"}, {"t": 28.3, "name": "Polar Bound"}])
        with no_ffprobe():
            _, out = quiet(R.fill, "nfent", [25, 28, 29])
        rt = json.load(open(os.path.join(dt, "sources.json"), encoding="utf-8"))
        lent = {k: e.get("reused_from") for k, e in rt.items() if e.get("reused_from") is not None}
        ok(17 not in lent.values(),
           f"shot 17's 'Arctic Ocean Crossing ... | Sailing Florence Ep.215' (its series names the yacht Florence - another named "
           f"boat) is never lent: {lent}")
        ok(lent == {"25": 16, "28": 18},
           f"...the clip whose title names Northabout fills the Northwest Passage Leg line (shot 25: a name the line says that the "
           f"donor does not is no refusal in live fill), shot 18's crossing with no series (a boat it does not name) fills "
           f"Northabout's shot 28 - each clip at most twice on screen; Polar Bound's line (29) never gets the Northabout clip: {lent}")
        ok("the entry lock" in out and "another named boat" in out and "Sailing Florence" in out,
           "the console says why (fill's entry-lock line names the Sailing Florence series)")

        # ======================================================================== 2. the style's full-screen devices
        print("2. the style's devices: maps, charts, timelines, document pages, quotes that draw their own page")
        from studio import styles as STY
        dv = lambda sid: R._devices(STY.get(sid), set())
        ft = dv("flighttest")
        ok({"ft_timeline", "ft_map", "ft_quote", "ft_paper", "ft_range"} <= set(ft), f"Flight Test: {sorted(ft)}")
        ok(not ({"ft_bignum", "ft_chapter", "ft_question", "ft_define", "ft_inset", "ft_polaroids", "ft_kicker", "ft_punch", "ft_note"} & set(ft)),
           "...never a text card in the style's dress (big number, chapter, question, definition), nor one that frames the shot's picture")
        ok(ft["ft_timeline"]["kind"] == "timeline" and ft["ft_map"]["kind"] == "map" and "points" in ft["ft_timeline"]["sig"]
           and '"type":"ft_timeline"' in ft["ft_timeline"]["line"] and "{{" not in ft["ft_timeline"]["line"],
           "each with its kind, its parameters and the style's own JSON line (single braces)")
        ci, dd, doc = dv("carinvest"), dv("deepdive"), dv("documentary")
        ok({"arc_map", "gauge_share"} <= set(ci) and "compare_bars" not in ci and "type_statement" not in ci,
           f"Car Investigation: {sorted(ci)} - compare_bars draws ON the footage, type_statement is a text card")
        ok({"country_map", "multiplier_bars"} <= set(dd) and "article_card" not in dd and "chapter_line" not in dd,
           f"Deep Dive: {sorted(dd)} - article_card needs the shot's footage, chapter_line is a chapter card")
        ok("quote_type" not in doc and dv("consumer") == {}, "a quote typed at the lower third over footage is no page; a style without one: none")

        # ======================================================================== 3. hardmiss: the prompt
        print("3. hardmiss: fill first, then the prompt - a real moment, then a device, a text card only as the last resort")
        said = {1: "The battleship Iowa was built for speed.", 2: "Her guns could hit targets far away.",
                3: "In 1943 she was launched and in 1944 she sailed.", 4: "She crossed the Atlantic with the president aboard.",
                5: "Fourteen hundred and eighteen men served aboard her.", 6: "Her engines made two hundred thousand horsepower.",
                7: "A sailor wrote that the sea was calm that night.", 8: "The crew remembered the noise.",
                9: "Then she was laid up for years.", 10: "Today she is a museum ship."}
        shots = [{"id": i, "kind": "video", "start": (i - 1) * 5.0, "queries": [f"USS Iowa {i}"], "must_show": f"the Iowa {i}",
                  "overlays": [{"type": "lower_third", "at": 1.0, "kicker": "IOWA", "text": f"line {i}"}]} for i in range(1, 11)]
        shots[9].update(kind="card", card={"type": "statement", "text": "A MUSEUM SHIP"}, overlays=[])   # a text card already
        shots[0]["template"] = {"type": "zz_pair", "img_a": "media:3", "img_b": "media:9"}   # (a counter mapping's picture of shot 3)
        reg = {str(i): yt(i, f"vid{i:08d}", "a presenter's channel") for i in range(1, 10)}
        reg["1"] = yt(1, "vid00000002", "USS Iowa film", file="media/shot_2.mp4", reused_from=2)    # an older fill's borrower of 2
        d3, wl = project("nc", shots, reg, said, 50.0, style="flighttest", theme="flighttest")
        pool = os.path.join(d3, "pool")
        os.makedirs(os.path.join(pool, "cat"))
        for f in ("a", "b"):
            open(os.path.join(pool, f + ".mp4"), "wb").close()
        open(os.path.join(pool, "cat", "cat_00.jpg"), "wb").close()
        write(os.path.join(pool, "films.json"), {"a": {"id": "vidFILMA", "title": "USS Iowa (BB-61) documentary", "channel": "Navy",
                                                      "url": "https://www.youtube.com/watch?v=vidFILMA"},
                                                "b": {"id": "vidFILMB", "title": "USS Iowa engine room tour", "channel": "Museum"}})
        write(os.path.join(pool, "cat", "cuts.json"), {"a": {"cuts": [], "dur": 120.0}, "b": {"cuts": [], "dur": 60.0}})
        write(os.path.join(pool, "cat", "segments.json"), [
            {"film": "a", "a": 10.0, "e": 20.0, "face": 0, "luma": 90, "dup": 0.0, "i": 0},     # clean, on the sheets
            {"film": "a", "a": 30.0, "e": 40.0, "face": 80, "luma": 90, "dup": 0.0, "i": 1},    # a big face: off the sheets
            {"film": "b", "a": 5.0, "e": 15.0, "face": 0, "luma": 90, "dup": 0.0, "i": 2},
            {"film": "b", "a": 20.0, "e": 30.0, "face": 0, "luma": 12, "dup": 0.0, "i": 3},     # too dark
            {"film": "a", "a": 50.0, "e": 52.0, "face": 0, "luma": 90, "dup": 0.0, "i": 4}])    # a 2 s take: a still
        write(os.path.join(pool, "picks.json"), {"1": {"film": "a", "from": 11.0, "title": "an older pick"},
                                                "3": {"film": "b", "from": 7.0, "title": "the member's hand pick of 3"},
                                                "4": {"film": "b", "from": 9.0, "title": "the member's hand pick of 4"}})
        seen = lambda k: R._seen_now(d3, reg[str(k)])
        write(os.path.join(d3, "review", "misses.json"),
              [{"id": i, "ok": False, "severity": "hard", "problem": "a presenter", "seen": seen(i)} for i in range(2, 10)])
        R.fill = lambda slug, targets: None                       # fill finds nothing on-topic here (its own test is part 1)
        left, out = quiet(R.hardmiss, "nc")
        R.fill = saved["fill"]
        ok(left == list(range(2, 10)), f"the hard misses fill could not place go to the agent: {left}")
        pr = open(os.path.join(d3, "review", "cards.prompt.md"), encoding="utf-8").read()
        pos = [pr.find(x) for x in ("1. A REAL MOMENT", "2. A STYLE DEVICE", "3. A TEXT CARD")]
        ok(all(p > 0 for p in pos) and pos == sorted(pos), "the order of preference: a real moment, a style device, a text card")
        ok("At most 2 in this answer" in pr and "at most 3 text cards (3 % of its 10 shots, at least 3); 1 are in it" in pr,
           "the cap: max(3, 3 % of the shots), the text card the video has already counted - at most 2 more")
        ok("- a: \"USS Iowa (BB-61) documentary\" (Navy), 2:00, 2 clean take(s) on the sheets" in pr
           and os.path.abspath(os.path.join(pool, "cat", "cat_00.jpg")) in pr and '"take": <the take\'s number on the sheet>' in pr,
           "the films with their titles and clean takes, the catalog sheets to LOOK at, the pick row {id, take | film, from, window, crop}")
        ok(("ft_timeline(points)" in pr or "ft_timeline(points, times=None)" in pr)      # (2026-11-15, R4: + the renderer's `times`)
           and "ft_bignum" not in pr and '{"type": "<device>"' in pr and "EVERY number on it" in pr,
           "the style's devices with their parameters and the checks they go through")
        ok("WHOLE number" in pr and "shot 3 (10.0-15.0 s): \"In 1943 she was launched and in 1944 she sailed.\"" in pr
           and "[its overlays now: lower_third IOWA / line 3]" in pr and pr.rstrip().endswith("python -m studio.review cards nc"),
           "every shot with its words and overlays; the text-card rules as before; the command to run")
        ok("[the shot before shows: USS Iowa film" in pr, "each shot says what its neighbours show (never the same moment twice in a row)")
        ok("ONE agent" in out and "a real moment of the video's own films (2 in pool/)" in out and "ft_timeline" in out,
           "the console names the agent step and what it may use")
        R.SUB = "p2"
        cp = R._cards_prompt("nc", json.load(open(os.path.join(d3, "review", "cards.todo.json"), encoding="utf-8")))
        R.SUB = ""
        ok("review/p2/cards.result.json" in cp and "studio.review cards" not in cp and "Then stop" in cp,
           "the assembly line's part: its own folder, no command to run")
        ok(R.card_cap(10) == 3 and R.card_cap(134) == 4 and R.card_cap(265) == 7, "card_cap: max(3, 3 % of the shots) - 7 for tonight's 265")

        # ======================================================================== 4. cards: each row checked
        print("4. every row checked: picks, devices, text cards (the cap)")
        ctx = R._hm_ctx("nc")
        claimed = {}
        pk, why = R._pick_row({"id": 2, "take": 0, "crop": "crop=iw*0.75:ih*0.75:iw*0.125:ih*0.125"}, 2, ctx, claimed)
        ok(pk == {"film": "a", "from": 10.0, "crop": "crop=iw*0.75:ih*0.75:iw*0.125:ih*0.125,",
                  "title": "USS Iowa (BB-61) documentary", "url": "https://www.youtube.com/watch?v=vidFILMA"},
           f"a take from the sheet -> film / from, NO window (studio.rushes place keeps it inside its camera take by the cut list - a "
           f"window of the whole take took the old window path past the take's end), the crop ending in ',': {pk}")
        pk, why = R._pick_row({"id": 6, "film": "a", "from": 31.5}, 6, ctx, {})
        ok(pk and "window" not in pk and pk["from"] == 31.5 and "LOOK at it" in why and "big face" in why,
           "a film + from inside a take the sheets left out for a big face: taken, with a LOOK note (an official at a briefing)")
        pk, _ = R._pick_row({"id": 2, "take": 0, "window": [12.0, 18.0]}, 2, ctx, {})
        pk2, _ = R._pick_row({"id": 2, "take": 0, "window": [5.0, 25.0]}, 2, ctx, {})
        ok(pk and pk["window"] == [12.0, 18.0] and pk["from"] == 12.0 and pk2 and "window" not in pk2,
           "a window that NARROWS the take is kept (it leaves out a logo / another person); one as wide as the take or wider: no window")
        pk, why = R._pick_row({"id": 2, "take": 0, "crop": "crop=iw*0.8:ih*0.8:0:0"}, 2, ctx, {})
        ok(pk and pk["crop"] == "crop=iw*0.8:ih*0.8:0:0,", f"a crop from the top-left corner (0:0) is a share too ({why})")
        for row, i, reason, what in (({"id": 9, "take": 3}, 9, "too dark", "a dark take"),
                                     ({"id": 9, "film": "zz", "from": 3}, 9, "no film 'zz'", "a film not in pool/"),
                                     ({"id": 9, "film": "a", "from": 25.0}, 9, "lies in no clean take", "a moment between takes (a cut)"),
                                     ({"id": 9, "take": 99}, 9, "is not in the catalog", "a take not in segments.json"),
                                     ({"id": 9, "take": 2, "crop": "scale=10:10"}, 9, "no crop=iw*K:ih*K", "a filter that is no crop"),
                                     ({"id": 9, "take": 2, "crop": "crop=1600:900:160:90"}, 9, "never pixel sizes",
                                      "a crop in pixels (ffmpeg fails on a 720p film: 'Invalid too big')"),
                                     ({"id": 9, "take": 2, "crop": "crop=iw*1.2:ih*1.2:0:0"}, 9, "at most 1", "a crop wider than the frame"),
                                     ({"id": 9, "take": 2, "crop": "crop=iw*0.8:ih*0.8:iw*0.3:ih*0.1"}, 9, "leaves the frame",
                                      "a crop whose margin pushes it off the frame"),
                                     ({"id": 9, "take": 2, "window": [40, 50]}, 9, "lies outside take", "a window outside its take"),
                                     ({"id": 3, "take": 0}, 3, "right next to it", "the moment the shot right before took")):
            pk, why = R._pick_row(row, i, ctx, claimed)
            ok(pk is None and reason in why, f"{what}: refused - {why}")
        c2 = {}
        R._pick_row({"id": 2, "take": 2}, 2, ctx, c2); R._pick_row({"id": 5, "take": 2}, 5, ctx, c2)
        pk, why = R._pick_row({"id": 8, "take": 2}, 8, ctx, c2)
        ok(pk is None and "already twice" in why, "one moment at most twice in the video (as fill's cap)")
        ok(R._pick_row({"id": 2, "take": 0}, 2, dict(ctx, pool=None), {})[0] is None, "no catalogued films: no pick")
        tl = {"type": "ft_timeline", "points": [["1943", "launched"], ["1944", "sailed"]]}
        tp, why = R._device_row({"id": 3, "template": dict(tl, color="red", bg="media/shot_3.mp4")}, 3, ctx)
        ok(tp == dict(tl, on_cut=True) and "left out" in why,
           f"a timeline of the years said there: kept, on the cut, its unknown / footage keys left out ({why})")
        for row, i, reason, what in (({"id": 4, "template": {"type": "ft_timeline", "points": [["1942", "the crossing"]]}}, 4,
                                      "'1942' is not said", "a year the line does not say"),
                                     ({"id": 5, "template": {"type": "ft_bignum", "value": 1418, "text": "MEN"}}, 5,
                                      "not one of this style's full-screen devices", "a big number (a text card in the style's dress)"),
                                     ({"id": 7, "template": {"type": "ft_quote", "lines": ["media:7"]}}, 7, "media:7",
                                      "a shot id no planner can fill"),
                                     ({"id": 7, "template": {"type": "ft_timeline"}}, 7, "would not build", "a device without its points"),
                                     ({"id": 6, "template": {"type": "ft_range", "bars": [["ENGINES", 0, 250000]]}}, 6,
                                      "250000 is not said", "a chart value the line does not say")):
            tp, why = R._device_row(row, i, ctx)
            ok(tp is None and reason in why, f"{what}: refused - {why}")
        tp, why = R._device_row({"id": 6, "template": {"type": "ft_range", "bars": [["ENGINES", 0, 200000]], "max_v": 250000}}, 6, ctx)
        ok(tp is not None, f"a chart's values said there (two hundred thousand), its axis from 0: kept ({why})")
        ok(R._rkind({"id": 7, "type": "ft_quote", "lines": ["x"]}, ctx["devices"]) == "device"
           and R._rkind({"id": 2, "take": 1}, ctx["devices"]) == "pick" and R._rkind({"id": 4, "type": "list"}, ctx["devices"]) == "card",
           "a row's kind: a device written inline too")

        # ======================================================================== 5. cards: applied
        print("5. review cards: picks to studio.rushes place, devices into the plan, text cards within the cap, a summary")
        calls = []

        segs = json.load(open(os.path.join(pool, "cat", "segments.json"), encoding="utf-8"))

        def take_len(p):
            """the pick's window, else the catalog take its from is in (as studio.rushes place reads the take)"""
            if p.get("window"):
                return p["window"][1] - p["window"][0]
            t = next(s for s in segs if s["film"] == p["film"] and s["a"] - 0.05 <= p["from"] < s["e"])
            return t["e"] - t["a"]

        def fake_place(slug, picks_json, tail=1.5):
            """studio.rushes.place as far as review cards needs it: deletes media/shot_<id>.* of each pick, cuts a new file,
            writes the shot's entry ("pick", "pool_src") and its kind - a take shorter than the shot = a still"""
            pj = json.load(open(picks_json, encoding="utf-8")); calls.append(sorted(pj))
            pp_, sp_ = os.path.join("projects", slug, "plan.json"), os.path.join("projects", slug, "sources.json")
            plan_, reg_ = json.load(open(pp_, encoding="utf-8")), json.load(open(sp_, encoding="utf-8"))
            for sid, p in pj.items():
                for f in os.listdir(os.path.join("projects", slug, "media")):
                    if f.startswith(f"shot_{sid}."):
                        os.remove(os.path.join("projects", slug, "media", f))
                still = take_len(p) < 5.5
                dst = f"media/shot_{sid}.{'jpg' if still else 'mp4'}"
                open(os.path.join("projects", slug, dst), "wb").write(f"CUT:{p['film']}@{p['from']}".encode())
                reg_[sid] = {"platform": "youtube-frame" if still else "youtube", "kind": "image" if still else "video", "file": dst,
                             "from": p["from"], "to": p["from"] + 5, "query": "hand-picked" if still else "hand-cut", "pool_src": p["film"],
                             "pick": {k: p[k] for k in ("film", "from", "window", "crop") if k in p}}
                next(s for s in plan_["shots"] if str(s["id"]) == sid)["kind"] = "image" if still else "video"
            json.dump(reg_, open(sp_, "w", encoding="utf-8")); json.dump(plan_, open(pp_, "w", encoding="utf-8"))
        RU.place = fake_place
        RU.P = lambda slug, *a: os.path.join(tmp, "projects", slug, *a)
        rows = [{"id": 2, "take": 0, "crop": "crop=iw*0.8:ih*0.8:iw*0.1:ih*0.1,"},                 # a real moment
                {"id": 2, "type": "statement", "text": "BIG GUNS"},                               # ...its fallback: not needed
                {"id": 3, "template": tl},                                                        # a style device
                {"id": 4, "template": {"type": "ft_timeline", "points": [["1942", "x"]]}},          # refused (a year not said)...
                {"id": 4, "type": "statement", "text": "ACROSS THE\\nATLANTIC"},                  # ...its fallback: a text card
                {"id": 5, "type": "stat", "value": 1418, "unit": "", "label": "men aboard"},      # a text card (the cap's 2nd)
                {"id": 6, "film": "a", "from": 33.0, "window": [32.0, 34.0]},                     # off the sheets, 2 s: a still
                {"id": 7, "type": "ft_quote", "lines": ["the sea was calm that night"], "source": "A sailor"},   # a device, inline
                {"id": 8, "type": "statement", "text": "THE NOISE"},                              # over the cap: refused
                {"id": 9, "take": 3},                                                             # a dark take: refused, keeps its clip
                {"id": 1, "type": "statement", "text": "X"}]                                      # not in the todo
        write(os.path.join(d3, "review", "cards.result.json"), rows)
        done, out = quiet(R.cards, "nc")
        plan = json.load(open(os.path.join(d3, "plan.json"), encoding="utf-8")); by = {s["id"]: s for s in plan["shots"]}
        reg3 = json.load(open(os.path.join(d3, "sources.json"), encoding="utf-8"))
        ok(done == [2, 3, 4, 5, 6, 7], f"applied: picks 2 and 6, devices 3 and 7, text cards 4 and 5 ({done})")
        ok("[cards] summary: 2 real-film picks / 2 style devices / 2 text cards / 5 refused" in out, "the summary line")
        ok(calls == [["2", "6"]] and json.load(open(os.path.join(d3, "review", "cards.picks.json"), encoding="utf-8"))["2"]["film"] == "a",
           "studio.rushes place ran ONCE on these two shots only (review/cards.picks.json) - never a full re-place")
        allp = json.load(open(os.path.join(pool, "picks.json"), encoding="utf-8"))
        ok(set(allp) == {"1", "2", "6"} and allp["1"]["title"] == "an older pick" and os.path.exists(os.path.join(pool, "picks.before_cards.json")),
           "...and recorded in pool/picks.json once cut (its other rows kept, picks.before_cards.json once): a later full re-place keeps them")
        bk = json.load(open(os.path.join(pool, "picks.before_cards.json"), encoding="utf-8"))
        ok("3" not in allp and "4" not in allp and set(bk) == {"1", "3", "4"}
           and "pool/picks.json: shot(s) 3,4 are a device / a text card now" in out,
           "F6: shots 3 (a device) and 4 (a text card) leave pool/picks.json - a full re-place never cuts their rejected picks back "
           "(picks.before_cards.json keeps them)")
        tp1 = by[1]["template"]
        ok(tp1["img_a"] == "projects/nc/media/shot_1_img_a.mp4" and rb(os.path.join(d3, "media", "shot_1_img_a.mp4")) == b"CLIP:media/shot_3.mp4"
           and tp1["img_b"] == "media:9" and "showed a picture of a shot made a device / a card now" in out,
           f"F10: shot 1's \"media:3\" picture (shot 3 is a device now: no file) became its OWN copy of that clip; media:9 untouched ({tp1})")
        from studio import hf_build as HB
        ok(HB._resolve("media:3", d3) is None and HB._resolve("media:404", d3) is None
           and HB._resolve("media:9", d3) == os.path.join(d3, "media/shot_9.mp4"),
           "hf_build: a media: ref to a shot with no file (a device) or no entry is None (left out) - no TypeError / KeyError at render")
        ok(reg3["2"]["pool_src"] == "a" and by[2]["kind"] == "video" and by[2]["overlays"][0]["text"] == "line 2"
           and reg3["6"]["pool_src"] == "a" and by[6].get("template") is None,
           "a real moment: the shot is footage again, its overlays kept")
        ok(reg3["1"]["file"] == "media/shot_1.mp4" and rb(os.path.join(d3, "media", "shot_1.mp4")) == b"CLIP:media/shot_2.mp4",
           "shot 1 played shot 2's file (an older fill): it got its own copy before place deleted media/shot_2.* - no crash")
        ok(by[3]["kind"] == "card" and by[3]["template"] == dict(tl, on_cut=True) and by[3]["overlays"] == [] and "card" not in by[3]
           and by[3]["no_footage"]["as"] == "device" and by[3]["no_footage"]["overlays"][0]["text"] == "line 3",
           "a device: a card shot drawn by the style's template on the cut, its overlays gone (kept aside in no_footage)")
        ok(not reg3["3"].get("file") and reg3["3"]["device"] == "ft_timeline" and reg3["3"]["rejected"]["id"] == "vid00000003"
           and not RD.footage(by[3], reg3["3"]),
           "...its sources.json entry has no footage (the rejected clip kept inside as 'rejected'): never under the device")
        ok(by[7]["template"]["type"] == "ft_quote" and by[7]["template"]["source"] == "A sailor", "an inline device row works too")
        ok(by[4]["card"] == {"type": "statement", "text": "ACROSS THE\nATLANTIC"} and by[5]["card"]["value"] == 1418
           and "template" not in by[4] and by[4]["overlays"] == [] and reg3["4"]["file"] == "media/shot_4.mp4",
           "text cards as before: kind card + card, overlays / template gone, the old clip still in sources.json")
        ok(by[8]["kind"] == "video" and by[9]["kind"] == "video" and reg3["9"]["id"] == "vid00000009" and reg3["8"]["id"] == "vid00000008",
           "refused rows (over the cap, a dark take): their shots keep their clips")
        for x in ("8: over the text-card cap", "9: take 3", "too dark", "4: points '1942' is not said", "2: its card row is not needed",
                  "1: shot 1 is not in cards.todo.json", "2 card(s) applied (1 statement, 1 stat), 5 refused", "pick 6: take 1 - LOOK at it",
                  "real-film picks: 2 placed by studio.rushes place (1 clip(s), 1 still(s))", "style devices: 2 (ft_timeline x1, ft_quote x1)",
                  "no card yet for shot(s) 8,9", "text cards in this video: 3 of at most 3"):
            ok(x in out, f"printed: {x!r}")
        ok(os.path.exists(os.path.join(d3, "plan_before_cards.json")) and os.path.exists(os.path.join(d3, "sources_before_cards.json")),
           "plan_before_cards.json / sources_before_cards.json kept once")
        ok(R.hard_misses("nc") == [9, 8] or set(R.hard_misses("nc")) <= {8, 9},
           f"hard_misses after: only the refused shots are left - the device / card shots are plan cards ({R.hard_misses('nc')})")
        hm = R.hard_misses("nc")
        ok(3 not in hm and 7 not in hm, "a device shot (kind card, no file) is never a 'no footage' hard miss again")
        with no_ffprobe():
            _, out = quiet(R.fill, "nc", [3])
        ok("plan cards - left out" in out, "fill leaves a device shot out (and never lends its rejected clip)")

        # ======================================================================== 6. a re-run, a failed place, a running fetch
        print("6. a re-run, a failed place, a running fetch")
        done2, out = quiet(R.cards, "nc")
        reg4 = json.load(open(os.path.join(d3, "sources.json"), encoding="utf-8"))
        ok(done2 == done and reg4["3"]["rejected"]["id"] == "vid00000003", "the same answer again: the same result (idempotent)")
        write(os.path.join(d3, "review", "cards.result.json"), [{"id": 3, "take": 4}])      # shot 3: a real moment after all
        def failing(slug, picks_json, tail=1.5):
            for f in os.listdir(os.path.join("projects", slug, "media")):
                if f.startswith("shot_3."):
                    os.remove(os.path.join("projects", slug, "media", f))
            raise subprocess.CalledProcessError(1, ["ffmpeg"])
        open(os.path.join(d3, "media", "shot_3.mp4"), "wb").write(b"KEEP-ME")
        plan_before = open(os.path.join(d3, "plan.json"), encoding="utf-8").read()
        RU.place = failing
        _, out = quiet(R.cards, "nc")
        ok("studio.rushes place stopped" in out and rb(os.path.join(d3, "media", "shot_3.mp4")) == b"KEEP-ME"
           and open(os.path.join(d3, "plan.json"), encoding="utf-8").read() == plan_before,
           "a failed cut: the shot's files and the plan are put back - never a shot without its file")
        ok("3" not in json.load(open(os.path.join(pool, "picks.json"), encoding="utf-8")) and "pool/picks.json unchanged" in out,
           "F5: a pick place could not cut never goes into pool/picks.json (every later full re-place failed on it)")
        RU.place = fake_place
        _, out = quiet(R.cards, "nc")
        p5 = {s["id"]: s for s in json.load(open(os.path.join(d3, "plan.json"), encoding="utf-8"))["shots"]}
        ok(p5[3]["kind"] == "image" and "no_footage" not in p5[3] and p5[3]["overlays"][0]["text"] == "line 3" and "template" not in p5[3],
           "a device shot given a real moment later: footage again (a still of the 2 s take), its own overlays back, the device gone")
        write(os.path.join(d3, "review", "cards.result.json"),
              [{"id": 9, "take": 2},                                                                   # only a pick: it waits
               {"id": 8, "take": 0},                                                                   # a pick + a device:
               {"id": 8, "type": "ft_quote", "lines": ["the crew remembered the noise"], "source": "The crew"}])   # the device now
        lock = os.path.join(d3, ".fetch.lock")
        json.dump({"pid": os.getppid(), "what": R.FETCH_WHAT, "started": time.time()}, open(lock, "w"))
        R.BESIDE_FETCH = True                                     # (the assembly line: a part's cards beside the running fetch)
        calls.clear()
        try:
            _, out = quiet(R.cards, "nc")
        finally:
            R.BESIDE_FETCH = False
            os.remove(lock)
        allp = json.load(open(os.path.join(pool, "picks.json"), encoding="utf-8"))
        ok(not calls and "NOT cut yet" in out and "python -m studio.rushes place nc" in out and "1 wait for it: 9" in out
           and allp["9"]["film"] == "b" and json.load(open(os.path.join(d3, "review", "cards.picks.json"), encoding="utf-8")).keys() == {"9"},
           "a fetch of the project running: nothing is cut, the pick with no other row is written and the command to run after printed")
        p6 = {s["id"]: s for s in json.load(open(os.path.join(d3, "plan.json"), encoding="utf-8"))["shots"]}
        ok(p6[8]["kind"] == "card" and p6[8]["template"]["type"] == "ft_quote" and "8" not in allp
           and "its real moment (a @ 10.0 s) cannot be cut now" in out,
           "F4: a shot whose real moment cannot be cut now gets its next row NOW (the device) - the part never renders the rejected clip")

        # ======================================================================== 6b. shots with no footage at all
        # (2026-11-23, the owner's yacht video: hf_build never draws a no-footage shot as a card of its words any more - it holds
        # the picture next to it - so a text-card row there is one card MORE: it counts against the cap like any other, no free card)
        print("6b. a hard miss with no file: a text card on it counts against the cap like any other (hf_build holds it)")
        said = {i: f"Line {i} tells the story of the ship." for i in range(1, 11)}
        shots = [{"id": i, "kind": "video", "start": (i - 1) * 5.0, "queries": [f"q {i}"], "must_show": f"thing {i}"} for i in range(1, 11)]
        reg = {str(i): yt(i, f"v{i}", "a presenter's channel") for i in range(1, 11)}
        for i in range(2, 7):                                     # the fetch found nothing for shots 2-6
            reg[str(i)] = {"platform": "none", "kind": "card", "file": None, "title": f"thing {i}"}
        d6, _ = project("nocap", shots, reg, said, 50.0, style="flighttest", theme="flighttest")
        write(os.path.join(d6, "review", "misses.json"),
              [{"id": i, "ok": False, "severity": "hard", "problem": "a presenter", "seen": R._seen_now(d6, reg[str(i)])} for i in (7, 8)])
        ok(R._text_cards(shots, reg=reg) == [] and R._text_cards(shots) == [],
           "_text_cards: a shot with no file is no text card (hf_build holds the picture next to it - never a card of its words)")
        R.fill = lambda slug, targets: None
        left, out = quiet(R.hardmiss, "nocap")
        R.fill = saved["fill"]
        pr = open(os.path.join(d6, "review", "cards.prompt.md"), encoding="utf-8").read()
        ok(left == [7, 8, 2, 3, 4, 5, 6] and "[NO FOOTAGE AT ALL]" in pr and "the renderer holds the picture next to it - never a card of "
           "its plan words" in pr and "at most 3 text-card rows are applied" in pr and "counts against the cap" in pr
           and "shot(s) 2,3,4,5,6 have no footage at all: when nothing else fits the renderer holds the picture next to it" in out,
           "the prompt / console: the no-footage shots are marked, the renderer holds them, a text card counts against the cap (3)")
        write(os.path.join(d6, "review", "cards.result.json"),
              [{"id": 6, "type": "ft_quote", "lines": ["the story of the ship"], "source": "The crew"}]       # a device: as before
              + [{"id": i, "type": "statement", "text": f"LINE {i}"} for i in (2, 3, 4, 5, 7, 8)])
        done6, out = quiet(R.cards, "nocap")
        b6 = {s["id"]: s for s in json.load(open(os.path.join(d6, "plan.json"), encoding="utf-8"))["shots"]}
        ok(done6 == [2, 3, 4, 6] and all(b6[i]["card"]["text"] == f"LINE {i}" for i in (2, 3, 4))
           and b6[6]["kind"] == "card" and (b6[6].get("template") or {}).get("type") == "ft_quote"
           and b6[5]["kind"] == "video" and b6[7]["kind"] == "video" and b6[8]["kind"] == "video",
           f"3 text cards (the cap) - the 4th row on a no-footage shot is refused like any other; a device row on a no-footage shot "
           f"works as before ({done6})")
        ok("5: over the text-card cap" in out and "the shot has no footage: the renderer holds the picture next to it" in out
           and "7: over the text-card cap" in out and "text cards in this video: 3 of at most 3" in out
           and "on shots with no footage at all" not in out,
           "the refusals are honest: shot 5 has no footage - the renderer holds it; 7 keeps its clip; the summary counts 3 of 3")
        d6g, _ = project("nocapg", shots, reg, said, 50.0, style="flighttest", theme="flighttest")
        write(os.path.join(d6g, "review", "cards.todo.json"), [{"id": 3, "start": 10.0, "end": 15.0, "said": said[3], "must_show": "x",
                                                                 "overlays": []}])
        write(os.path.join(d6g, "review", "cards.result.json"), [{"id": 3, "type": "statement", "text": "LINE 3"}])
        real_ctx = R._hm_ctx
        R._hm_ctx = lambda *a, **k: dict(real_ctx(*a, **k), gta6=True, cap=0)   # (a GTA 6 video: studio.gta6's own test says so)
        try:
            done6g, out = quiet(R.cards, "nocapg")
        finally:
            R._hm_ctx = real_ctx
        ok(done6g == [] and "3: a GTA 6 video gets no text card where footage should be" in out
           and json.load(open(os.path.join(d6g, "plan.json"), encoding="utf-8"))["shots"][2]["kind"] == "video",
           f"a GTA 6 video refuses a text card on a no-footage shot as on any shot ({done6g})")

        # ======================================================================== 7. old answers, the CLI
        print("7. an old answer (text cards only) and the command line")
        shots = [{"id": i, "kind": "video", "start": (i - 1) * 5.0, "queries": ["q"], "must_show": "x"} for i in range(1, 5)]
        reg = {str(i): yt(i, f"v{i}", "t") for i in range(1, 5)}
        d7, wl7 = project("old", shots, reg, {2: "It cost eight hundred dollars.", 3: "Steel and oil ran out."}, 20.0)
        write(os.path.join(d7, "review", "cards.todo.json"), [{"id": 2, "start": 5.0, "end": 10.0, "said": "x", "must_show": "", "overlays": []},
                                                             {"id": 3, "start": 10.0, "end": 15.0, "said": "y", "must_show": "", "overlays": []}])
        write(os.path.join(d7, "review", "cards.result.json"), [{"id": 2, "type": "stat", "value": 800, "label": "the cost"},
                                                               {"id": 3, "type": "list", "items": ["STEEL", "OIL"]}])
        env = dict(os.environ, PYTHONIOENCODING="utf-8")
        p = subprocess.run([sys.executable, os.path.join(ROOT, "studio", "review.py"), "cards", "old"], capture_output=True, text=True,
                           encoding="utf-8", env=env, timeout=300)
        b7 = {s["id"]: s for s in json.load(open(os.path.join(d7, "plan.json"), encoding="utf-8"))["shots"]}
        ok(p.returncode == 0 and "2 card(s) applied (1 list, 1 stat), 0 refused" in p.stdout
           and "summary: 0 real-film picks / 0 style devices / 2 text cards / 0 refused" in p.stdout
           and b7[2]["card"]["value"] == 800 and b7[3]["card"]["items"] == ["STEEL", "OIL"],
           "`python -m studio.review cards <slug>`: an old answer of text cards applies as before (within the cap)"
           + ("" if p.returncode == 0 else f" - exit {p.returncode}: {p.stderr[-400:]}"))
        p = subprocess.run([sys.executable, os.path.join(ROOT, "studio", "review.py"), "hardmiss", "old", "4"], capture_output=True, text=True,
                           encoding="utf-8", env=env, timeout=300)
        ok(p.returncode == 0 and "ONE agent" in p.stdout and os.path.exists(os.path.join(d7, "review", "cards.prompt.md"))
           and [t["id"] for t in json.load(open(os.path.join(d7, "review", "cards.todo.json"), encoding="utf-8"))] == [4],
           "`python -m studio.review hardmiss <slug> <ids>`: fill, then the todo + the prompt"
           + ("" if p.returncode == 0 else f" - exit {p.returncode}: {p.stderr[-400:]}"))
    finally:
        RU.place, RU.P, R.fill, R.SUB, R.BESIDE_FETCH = saved["place"], saved["P"], saved["fill"], saved["SUB"], saved["BESIDE"]
        os.chdir(cwd)
        shutil.rmtree(tmp, ignore_errors=True)
    print(f"ALL OK ({N[0]} checks)")


if __name__ == "__main__":
    main()
