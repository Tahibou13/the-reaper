"""Selftest: the NICHE BLUEPRINT ("reverse-engineer my niche", Builder 3 - studio/nichereverse.py), offline: a fake saturation check +
niche sample (5 channels, 40 uploads), fake thumbnails and captions - no YouTube, no network, this PC's library is never read or written
(library/nichereverse goes to a temp folder). The idea scorer (studio/nicheideas.py model / tables) runs for real on the fake sample.

    .venv\\Scripts\\python.exe tools\\nichereverse_selftest.py      -> "ALL OK (N checks)"

  LOCK      ON since its release (studio/flags.py REVERSE_DEFAULT); YTA_REVERSE=0 = off on one PC: the console refuses
  STEPS     the 9 steps in order, each saved; winners (settled 4+ days, 3x+, a tiny / one-hit channel capped at 2x), still growing (under
            4 days, 5x+, the breakout views), flops (7+ days, 0.5x or less; younger = too early), twins, title shapes + magnets, the
            two thumbnail sheets, hooks from captions, beat bars from chapters, what to avoid; then it waits for Claude
  RESUME    a stopped run goes on from its step (the steps before it are not run again); one run on this PC at a time
  PROMPT    the ONE prompt: every measured fact, the winners' ids, the sheets, the answer's shape
  SAVE      Claude's answer checked: 12-15 ideas, two real parents each (winners or still growing), the lanes, no near-copy of a winner's
            title, quotes of 10 words at most, a formula (two at most), DO / DON'T pairs - every formula and pair with this run's
            videos as its evidence -> report.json / .md / .html, each formula and pair with its real examples
  PICK      Write the script on a LONG-video blueprint: the niche's script format first (a catalogue of its best winner), then the
            idea's script request (catalog=, never ref=) by itself once it is saved; a Shorts blueprint: ref= = the parent winner;
            pressed twice = the same request; Not for me = marked, and out of the format's queue; both requests long (short=0); a
            failed format asked again from the best winner whose captions step 6 read (the Script Reaper's folder is a temp one too)
  ANY SCRIPT  Arabic / Cyrillic idea titles: different ones are saved, the same one twice and a copied one are refused
  ONE RUNNER  the same niche while its runner lives = that run; another niche / Refresh data on it refused; the lock refuses a second
            runner of one run; a refused lock is recorded as the reason (never "the PC slept")
  MANNERS   step 6's caption reads: the PC-wide pause first and again after the queue wait, under the shared YouTube lock on ONE
            download lane; a bot check written on that lane + the run stopped; an age gate = no captions, never a block
  STATE     a refused state read never wipes the run (one change at a time, read strictly); two picks at once are both kept
  VILLAIN   the idea scorer's [VILLAIN] titles now include "didn't want you to find" (the owner's pick 15)
"""
import os as _yo, sys as _ys; _ys.path.insert(0, _yo.path.dirname(_yo.path.dirname(_yo.path.abspath(__file__))))  # licence: also when run by path
from yta_license import require as _yta_require; _yta_require()
import contextlib, io, json, os, shutil, sys, tempfile, threading, time  # noqa: E402

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
os.environ.pop("YTA_REVERSE", None)
from studio import nichereverse as NR, nicheideas as NI, nichefinder as NF, scripter as SC, flags  # noqa: E402

TMP = tempfile.mkdtemp(prefix="yta_nichereverse_")
NR.D = os.path.join(TMP, "nichereverse")
SC.LAB = os.path.join(TMP, "script_lab")              # the Script Reaper's requests, catalogues and sources: the temp folder too
N = [0, 0]
NOW, DAY = time.time(), 86400


def ok(cond, what):
    N[0 if cond else 1] += 1
    print(("  ok   " if cond else "  FAIL ") + what, flush=True)


def section(name):
    print(f"\n[{name}]", flush=True)


def raises(fn, needle=""):
    try:
        fn()
    except SystemExit as e:
        return needle in str(e)
    return False


# ------------------------------------------------------------------ fakes: a "gta 6 secrets" niche, 5 channels x 8 uploads
CH = {"UC" + c * 22: {"name": n, "subs": s, "med": m, "dedicated": True, "videos": 8, "one_hit": False}
      for c, n, s, m in (("a", "Secret Hunter", 90_000, 20_000), ("b", "GTA Lore", 40_000, 8_000), ("c", "Vice City Files", 15_000, 3_000),
                         ("d", "Map Nerd", 6_000, 1_500), ("e", "Tiny New", 300, 400))}
TITLES = {
    "a": [("GTA 6 Secrets Rockstar Didn't Want You to Find", 160_000, 12), ("10 Hidden Easter Eggs in the GTA 6 Map", 70_000, 20),
          ("The Secret Room Under Vice City Nobody Found", 120_000, 9), ("GTA 6 Map Size Compared", 18_000, 30),
          ("I Played GTA 6 for 24 Hours", 9_000, 40), ("GTA 6 Patch Notes Explained", 6_000, 50), ("GTA 6 Ending Explained", 21_000, 60),
          ("The Mystery Island in GTA 6", 120_000, 1.5)],
    "b": [("The Hidden Story Behind Lucia's Prison", 40_000, 15), ("GTA 6 Secrets You Missed in the Trailer", 30_000, 22),
          ("Every Gang in GTA 6 Explained", 8_000, 35), ("GTA 6 Characters Ranked", 7_000, 45), ("GTA 6 Lore Timeline", 3_000, 55),
          ("Why Jason Is Not What He Seems", 9_000, 25), ("GTA 6 Secret Ending Found", 2_500, 18), ("GTA 6 Radio Stations", 2_000, 65)],
    "c": [("The Buried Secret of Vice Beach", 15_000, 14), ("GTA 6 Secrets Hidden in the Swamp", 12_000, 26),
          ("GTA 6 Map Tour Part 3", 1_000, 40), ("GTA 6 Cars List", 1_200, 50), ("GTA 6 Weather Explained", 900, 60),
          ("Rockstar Hid This in GTA 6", 11_000, 11), ("GTA 6 Glitches", 1_400, 33), ("GTA 6 Speedrun Attempt", 1_100, 44)],
    "d": [("GTA 6 Map Secrets Nobody Talks About", 6_000, 16), ("The Hidden Bunker on the GTA 6 Map", 5_000, 28),
          ("GTA 6 Map Grid Explained", 600, 38), ("GTA 6 Fast Travel Guide", 500, 48), ("GTA 6 Map Size vs GTA 5", 700, 58),
          ("GTA 6 Lighthouse Secret", 4_800, 12), ("GTA 6 Map Comparison", 1_400, 22), ("GTA 6 Water Map", 1_600, 1.0)],
    "e": [("GTA 6 Secret Found", 9_000, 20), ("GTA 6 Hidden Thing", 800, 25), ("GTA 6 Easter Egg", 300, 30), ("GTA 6 Map", 350, 35),
          ("GTA 6 Theory", 420, 40), ("GTA 6 Secrets Part 2", 380, 45), ("GTA 6 News", 410, 50), ("GTA 6 Clip", 390, 55)]}
VIDS = []
for c, rows in TITLES.items():
    cid = "UC" + c * 22
    for i, (t, v, age) in enumerate(rows):
        VIDS.append({"id": f"{c}{i:010d}", "title": t, "views": v, "x": round(v / CH[cid]["med"], 2), "ts": NOW - age * DAY, "cid": cid,
                     "channel": CH[cid]["name"], "subs": CH[cid]["subs"]})
CP = {"key": "sat:gta6-secrets", "kind": "niche", "label": "gta 6 secrets", "target": "gta 6 secrets", "mode": "long", "videos": VIDS,
      "channels": CH, "host": list(CH), "core": ["gta"], "family": None, "pool": [], "age_h": 1.0, "sat_key": "gta6-secrets"}
RES = {"key": "gta6-secrets", "verdict": "OPEN", "score": 31, "head": "room for new channels", "confidence": "medium", "mode": "long",
       "niche": {"query": "gta 6 secrets", "core": ["gta"]}, "channels": [{"cid": c} for c in CH], "sample": {"channels": 5, "videos": 40},
       "youtube_calls": 38, "criteria": [{"rule": "small winners", "status": "open", "measured": "3 channels under 100k at 1x+"}]}
CALLS = {"sat": 0, "thumb": 0, "src": 0}


def fake_saturation(link, mine=None, fresh=False, mode=None, cb=None, max_channels=14, words=None):
    CALLS["sat"] += 1
    return dict(RES)


def fake_thumb(vid):
    CALLS["thumb"] += 1
    from PIL import Image
    b = io.BytesIO()
    Image.new("RGB", (320, 180), (200, 40 + len(vid) * 3, 40)).save(b, "JPEG")
    return b.getvalue()


def fake_source(vid):
    CALLS["src"] += 1
    if vid.startswith("b"):                            # channel b: no captions
        return None, None
    return ({"duration": 600, "chapters": [{"t": 0, "title": "The rumour"}, {"t": 60, "title": "The first clue"},
                                           {"t": 300, "title": "The proof"}, {"t": 540, "title": "What it means"}],
             "heatmap": {"step": 6, "v": [0.2] * 50 + [1.0] + [0.3] * 49}},
            "Rockstar buried something under the map and nobody noticed it until last week " * 5)


NF.saturation = fake_saturation
NR._sat = lambda rid: dict(RES)
NI._niche_corpus = lambda res, now: json.loads(json.dumps(CP))
NR._thumb = fake_thumb
REAL_SOURCE, NR._source = NR._source, fake_source


def test_lock():
    section("LOCK")
    ok(flags.REVERSE_DEFAULT is True and flags.reverse() is True, "the release (2026-11-27): ON for every member")
    os.environ["YTA_REVERSE"] = "0"
    ok(flags.reverse() is False and raises(lambda: NR.main(["start", "gta 6 secrets"]), "not on yet"),
       "YTA_REVERSE=0 turns it off on one PC: the console refuses")
    os.environ["YTA_REVERSE"] = "1"
    ok(flags.reverse() is True, "YTA_REVERSE=1 turns it on (tests on this PC)")


def test_steps():
    section("STEPS")
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        rid = NR.start("gta 6 secrets", here=True, cb=lambda m: print(m))
    s = NR.state(rid)
    ok(s["state"] == "claude" and s["done"] == list(NR.STEPS[:8]) and os.path.exists(NR.rdir(rid, "prompt.md")),
       f"steps 1-8 run in order, each saved; the 9th waits for Claude ({s['state']}, {s['done']})")
    ok("step 1/9" in out.getvalue() and "step 8/9" in out.getvalue() and CALLS["sat"] == 1, "step k of 9 said as it goes; one saturation check")
    w = NR.facts(rid, "winners")
    ids = [r["id"] for r in w["winners"]]
    ok("a0000000000" in ids and "a0000000002" in ids and "c0000000005" in ids and all(r["xv"] >= 3 for r in w["winners"]),
       f"winners: settled, 3x+ their own channel's usual ({len(ids)}: {ids[:5]}...)")
    ok("e0000000000" not in ids, "the tiny channel's 22x is capped at 2x (the scorer's rule): never a winner")
    ok([r["id"] for r in w["growing"]] == ["a0000000007"] and "d0000000007" not in [r["id"] for r in w["growing"]],
       f"still growing: under 4 days at 5x+ with the breakout views (a 1.5-day 25k); a small one under the views floor is not ({w['growing']})")
    f = NR.facts(rid, "flops")
    fid = [r["id"] for r in f["flops"]]
    ok(fid and all(r["x"] <= 0.5 and r["age_d"] >= 7 for r in f["flops"]) and not any(i.startswith("e") for i in fid),
       f"flops: 7+ days, 0.5x or less, never the tiny channel's (its median says nothing): {fid[:4]}")
    ok(any(t["winner"]["id"] and t["flop"]["id"] and len(t["shared"]) >= 2 for t in f["twins"]) or not f["twins"],
       f"twins: a winner and a flop with 2+ subject words in common ({[(t['winner']['id'], t['flop']['id'], t['shared']) for t in f['twins']][:2]})")
    t = NR.facts(rid, "titles")
    ok(t["shapes"] and isinstance(t["magnets"], list) and t["n"] >= 30 and t["villain"]["n"] >= 2,
       f"title formulas from the idea scorer: {len(t['shapes'])} shapes, magnets {[m['token'] for m in t['magnets']][:4]}, "
       f"\"they hid it\" titles {t['villain']['n']}")
    th = NR.facts(rid, "thumbs")
    ok(th["winners"]["n"] == min(len(ids), NR.N_SHEET) and os.path.exists(th["winners"]["path"]) and th["flops"]["n"] >= 1,
       f"two thumbnail sheets ({th['winners']['n']} winners, {th['flops']['n']} flops)")
    h = NR.facts(rid, "hooks")
    ok(any(x["hook"] for x in h["hooks"]) and any(x["why"] == "no captions" for x in h["hooks"] if x["id"].startswith("b")),
       "hooks: the first words from the captions; a video without captions is said so")
    fo = NR.facts(rid, "formula")
    ok(fo["bars"] and [b["share"] for b in fo["bars"][0]["beats"]] == [10, 40, 40, 10] and fo["bars"][0]["replayed_at_pct"] == 50,
       f"the video formula: beat bars from the chapters (10/40/40/10 %), the most replayed point ({fo['minutes']})")
    av = NR.facts(rid, "avoid")
    ok(av["risks"] and "Reused content" in av["risks"][0], "what to avoid: the anti-magnets, weak shapes, twins and the studio's risk rules")
    return rid


def test_resume(rid0):
    section("RESUME")
    s = NR.state(rid0)
    NR._put(rid0, done=s["done"][:4], state="stopped", error="the PC slept")
    c0 = dict(CALLS)
    with contextlib.redirect_stdout(io.StringIO()):
        NR.run(rid0)
    ok(CALLS["sat"] == c0["sat"] and CALLS["thumb"] > c0["thumb"] and NR.state(rid0)["state"] == "claude",
       "a stopped run goes on from its step: the saturation check is not run again, the steps after it are")
    NR._w(os.path.join(NR.D, ".lock"), {"rid": "20990101-000000-other", "pid": os.getpid(), "at": time.time()})
    ok(raises(lambda: NR.run(rid0), "Another niche blueprint"), "one run on this PC at a time (a live runner's lock)")
    NR._w(os.path.join(NR.D, ".lock"), {"rid": "20990101-000000-other", "pid": 999999, "at": time.time()})
    with contextlib.redirect_stdout(io.StringIO()):
        NR.run(rid0)
    ok(NR.state(rid0)["state"] == "claude", "a dead runner's lock is taken over")


def good_answer(rid):
    w = NR.facts(rid, "winners")
    win = [r["id"] for r in w["winners"]]
    grow = [r["id"] for r in w["growing"]]
    fl = [r["id"] for r in NR.facts(rid, "flops")["flops"]]
    subjects = ["Lighthouse", "Swamp Bunker", "Prison Tunnel", "Radio Tower", "Airport Hangar", "Old Pier", "Train Yard", "Mall Roof",
                "Golf Course", "Sewer Gate", "Casino Vault", "Ferris Wheel", "Oil Rig"]
    ideas = [{"title": f"The {sub} Clue That Changes the Whole GTA 6 Map", "parents": [win[i % len(win)], win[(i + 1) % len(win)]],
              "lane": "proven", "why": "a hidden place (W1) + the proof beat (W3)", "hook": f"Everyone walked past the {sub.lower()}.",
              "thumbnail": "one circled spot on a dark map"} for i, sub in enumerate(subjects)]
    ideas.append({"title": "Why the Mystery Island Is Not on Any Leak", "parents": [grow[0], win[0]], "lane": "growing",
                  "why": "the breakout's subject in the proven mould", "hook": "It is on the map. It is not on any leak.", "thumbnail": "the island, circled"})
    return {"formulas": [{"name": "the hidden place", "title": "<a place> + secret / hidden + nobody found", "thumbnail": "a circled spot",
                          "hook": "the rumour in 10 seconds, the first clue at 1:00", "video": "rumour 10% > clues 40% > proof 40% > meaning 10%",
                          "evidence": win[:3]}],
            "do_dont": [{"do": "name one hidden place", "dont": "a generic list title", "evidence": [win[0], fl[0]]},
                        {"do": "show the proof on the map", "dont": "explain without the map", "evidence": [win[1], fl[1]]}],
            "ideas": ideas}


def test_save(rid):
    section("PROMPT")
    p = open(NR.rdir(rid, "prompt.md"), encoding="utf-8").read()
    w = NR.facts(rid, "winners")
    ok(all(r["id"] in p for r in w["winners"]) and "STILL GROWING" in p and "thumbs_winners.jpg" in p and '"ideas"' in p
       and "two real parent" in p.lower(), "the prompt: every winner's id, the growing lane, the sheets, the answer's shape")
    section("SAVE")
    ans = good_answer(rid)
    path = os.path.join(TMP, "answer.json")

    def try_save(a):
        json.dump(a, open(path, "w", encoding="utf-8"))
        try:
            NR.save(rid, path)
            return ""
        except SystemExit as e:
            return str(e)
    bad = dict(ans, ideas=ans["ideas"][:11])
    ok("12-15 of them" in try_save(bad), "11 ideas: refused (12-15)")
    a2 = json.loads(json.dumps(ans)); a2["ideas"][0]["parents"] = [a2["ideas"][0]["parents"][0]]
    ok("two different parent ids" in try_save(a2), "one parent: refused")
    a3 = json.loads(json.dumps(ans)); a3["ideas"][1]["parents"][1] = "zzzzzzzzzzz"
    ok("is not a winner" in try_save(a3), "a parent that is no winner of this run: refused")
    a4 = json.loads(json.dumps(ans)); a4["ideas"][2]["title"] = "GTA 6 Secrets Rockstar Didn't Want You to Find!"
    ok("near-copy of the winner" in try_save(a4), "a near-copy of a winner's title: refused")
    a5 = json.loads(json.dumps(ans)); a5["ideas"][3]["why"] = "he said \"this is the single biggest secret anyone has ever found in a game\""
    ok("a quote of more than 10 words" in try_save(a5), "a quote of more than 10 words: refused")
    a6 = json.loads(json.dumps(ans)); a6["ideas"][-1]["lane"] = "proven"
    ok("still growing - lane" in try_save(a6), "a still-growing parent in the proven lane: refused")
    a7 = json.loads(json.dumps(ans)); a7["formulas"] = []
    ok("formulas: one, two at most" in try_save(a7), "no formula: refused")
    a8 = json.loads(json.dumps(ans)); a8["do_dont"][0]["evidence"] = []
    ok("do_dont 1: evidence" in try_save(a8), "a DO / DON'T pair with no evidence: refused (the review's SHOULD 5)")
    a9 = json.loads(json.dumps(ans)); a9["formulas"][0]["evidence"] = ["zzzzzzzzzzz"]
    ok("formula 1: evidence" in try_save(a9), "a formula whose evidence is no winner of this run: refused")
    ok(try_save(ans) == "" and NR.state(rid)["state"] == "done", "a good answer: saved, the run is done")
    rep = json.load(open(NR.rdir(rid, "report.json"), encoding="utf-8"))
    md = open(NR.rdir(rid, "report.md"), encoding="utf-8").read()
    page = open(NR.rdir(rid, "report.html"), encoding="utf-8").read()
    ok(len(rep["ideas"]) == 14 and rep["ideas"][0]["parents"][0].get("title") and "Still growing" in md and "DO vs DON'T" in md
       and "The studio's own risk rules" in md and NR.RISKS[0] in md,
       "the report: the verdict, the formula, DO / DON'T + the studio's own risk rules, the ideas with their parents' titles + x")
    ok("<h2>Ideas</h2>" in page and "<h2>Still growing" in page and "<th>DON'T</th>" in page and "Reused content" in page,
       "report.html: the two lanes (Ideas / Still growing), DO vs DON'T with its headers, the risk rules")
    ok(rep["do_dont"][0]["examples"] and rep["do_dont"][0]["examples"][1]["won"] is False and rep["formulas"][0]["examples"]
       and "real examples:" in md and "flopped" in md and "Real examples:" in page,
       "the report shows each formula's and DO / DON'T's real examples (a flop says so) - what What's new promises")


def test_pick(rid):
    """Write the script (the review's MUST 0: a LONG-video blueprint's request carried ref= = a SHORTS script): a long blueprint makes
    the niche's script format first (a catalogue of its best winner, tagged with the blueprint) and the idea's script request -
    catalog=, never ref= - follows by itself once that format is saved; a Shorts blueprint keeps ref= (its parent winner)"""
    section("PICK")
    req = lambda i: SC._j(SC.D("requests", f"{i}.json"), {}) or {}      # noqa: E731 (the Script Reaper's requests: the temp folder)
    w = NR.facts(rid, "winners")
    r1 = NR.pick(rid, 1, "write")
    r1b = NR.pick(rid, 1, "write")
    NR.pick(rid, 2, "no")
    r6 = NR.pick(rid, 6, "write")                      # (the review's NIT: Write, then Not for me while the format is made - in the
    NR.pick(rid, 6, "no")                              # chat, or on a page opened before: the idea leaves the queue)
    q1, s = req(r1), NR.state(rid)
    ok(q1.get("kind") == "catalog" and q1.get("blueprint") == rid and q1["args"].get("url") == w["winners"][0]["url"]
       and q1["args"].get("niche") == "gta 6 secrets" and r1b == r1 and s["picks"]["1"] == f"format request {r1}" and s["write_after"] == [1],
       "a long-video blueprint with no format yet: Write the script makes the niche's script format first (its best winner); pressed twice: "
       "the same request")
    ok(q1["args"].get("short") == "0" and r6 == r1 and s["picks"]["6"] == "not for me",
       "the format request is a LONG-form catalogue (short=0: a best winner of 3 minutes or less made it a Shorts format - the review's "
       "SHOULD); Write, then Not for me while it is made: marked, and out of the queue (the review's NIT)")
    w1 = w["winners"][1]                               # (the review's SHOULD: a failed format request stranded its ideas and a new
    os.makedirs(SC.D("sources", w1["id"]), exist_ok=True)   # one read the same dead video) - step 6 read the 2nd winner's captions,
    open(SC.D("sources", w1["id"], "transcript.txt"), "w", encoding="utf-8").write("the captions step 6 read")   # not the 1st's
    SC.set_status(r1, "error", "the prompt could not be built: ERROR: [youtube] q: Video unavailable")
    r1f, r1 = r1, NR.pick(rid, 1, "write")
    q1, s = req(r1), NR.state(rid)
    ok(r1 != r1f and q1.get("kind") == "catalog" and q1.get("blueprint") == rid and q1["args"].get("url") == w1["url"]
       and q1["args"].get("short") == "0" and s["picks"]["1"] == f"format request {r1}" and s["write_after"] == [1]
       and NR.pick(rid, 1, "write") == r1,
       "a failed format request: Write the script (the page keeps that button) asks again - from the best winner whose captions step 6 "
       "read, never the unreadable one again; while it is made: the same request")
    cat = "bp-format-test"
    os.makedirs(SC.D("catalogs", cat), exist_ok=True)
    json.dump({"name": "the hidden place"}, open(SC.D("catalogs", cat, "catalog.json"), "w", encoding="utf-8"))
    SC.set_status(r1, "done", "Catalogue ready", {"catalog": cat})
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        SC._blueprint_after(r1)
    s = NR.state(rid)
    q = req(s["picks"]["1"].split()[2]) if s["picks"]["1"].startswith("script request ") else {}
    ok(q.get("kind") == "write" and q["args"].get("catalog") == cat and q["args"]["topic"].startswith("The Lighthouse Clue")
       and not {"ref", "seconds", "format", "find", "niche"} & set(q["args"]) and "built from two winners" in q["args"]["notes"]
       and s["write_after"] == [] and s.get("catalog") == cat and "Niche blueprint: script request" in out.getvalue(),
       "the format saved (scripter.save -> _blueprint_after): the waiting idea's script request follows by itself - catalog=, never ref=")
    ok((q.get("args") or {}).get("short") == "0" and s["picks"]["6"] == "not for me"
       and out.getvalue().count("Niche blueprint: script request") == 1,
       "the idea's script request is long (short=0, whatever the saved format says); the idea marked Not for me while it waited gets "
       "none (the review's NIT: its script was queued anyway)")
    r3 = NR.pick(rid, 3, "write")
    ok(req(r3).get("kind") == "write" and req(r3)["args"].get("catalog") == cat and NR.pick(rid, 3, "write") == r3,
       "the next idea: straight to its script request in the niche's format; pressed twice: the same request (the review's NIT 8)")
    NR._w(NR.rdir(rid, "facts", "winners.json"), dict(w, mode="shorts"))
    try:
        r5 = NR.pick(rid, 5, "write")
    finally:
        NR._w(NR.rdir(rid, "facts", "winners.json"), w)
    ok(req(r5)["args"].get("ref") == NR.report(rid)["ideas"][4]["parents"][0]["url"] and "catalog" not in req(r5)["args"],
       "a Shorts blueprint: ref= = its parent winner (the Shorts playbook)")
    rep = json.load(open(NR.rdir(rid, "report.json"), encoding="utf-8"))
    ok(rep["ideas"][0]["pick"].startswith("script request") and rep["ideas"][1]["pick"] == "not for me", "Not for me: marked in the report")


def test_scripts(rid):
    """the review's SHOULD 6: titles in any script (an Arabic-speaking member bends an English niche into Arabic)"""
    section("ANY SCRIPT")
    ok(NR._norm("أسرار GTA 6 المخفية!") == "أسرار gta 6 المخفية" and NR._norm("Секреты карты") == "секреты карты",
       "a title's words in any script")
    ans = good_answer(rid)
    words = ["المنارة", "المستنقع", "السجن", "البرج", "المطار", "الرصيف", "القطار", "السطح", "الملعب", "البوابة", "الخزنة", "العجلة", "المنصة"]
    for i, x in enumerate(ans["ideas"][:13]):
        x["title"] = f"سر {words[i]} الذي يغير خريطة GTA 6 بالكامل"
    bad = NR.check(rid, ans)
    ok(not [b for b in bad if "the same title twice" in b], f"13 different Arabic titles: none is 'the same title twice' ({bad[:2]})")
    ans["ideas"][1]["title"] = ans["ideas"][0]["title"]
    ok(any("idea 2: the same title twice" in b for b in NR.check(rid, ans)), "the same Arabic title twice: refused")
    t = "أسرار الخريطة التي لم يجدها أحد في GTA 6"
    ok(NR._copy(t, t + "!") and not NR._copy(t, "لماذا لا تظهر الجزيرة الغامضة في أي تسريب"),
       "a copied non-Latin title is a near-copy; a new one is not")


def test_onniche():
    """(2026-11-23, the first real run) the niche's channels also upload about other games: a MAFIA cameo list and a Crimson Desert
    guide came out as "GTA 6 secrets" winners. Their titles say "secret" - the format - but never the niche's subject"""
    section("ON NICHE")
    ok(NR._anchors(CP, "gta 6 secrets") == ["gta"] and NR._anchors({"videos": [{"title": "Ancient Egypt Mystery"}, {"title": "Ancient Rome"},
                                                                              {"title": "The Mystery of the Pyramids"}], "core": []},
                                                                  "ancient mysteries") == ["ancient", "mystery"],
       "the anchors: \"gta\" (in every title) - the format word \"secret\" is not; two words about as common are both kept")
    extra = [("Crimson Desert Secrets Guide (Jetpack, Best Weapon)", 300_000, 30), ("5 Secret Cameos in MAFIA: The Old Country", 260_000, 40),
             ("Activision Is Suing the Zombies Community", 240_000, 17), ("GTA 6 Water Physics Test", 40_000, 25),
             ("Anno 117 DLC Explained", 9_000, 33), ("Modern Warfare 4 Loot Spots", 8_000, 45)]
    cp2 = json.loads(json.dumps(CP))
    mix = "UC" + "m" * 22                              # a MIXED channel (other games most of the time): its other games are another topic
    cp2["channels"][mix] = {"name": "Game Mix", "subs": 400_000, "med": 30_000, "dedicated": False, "videos": 6, "one_hit": False}
    for i, (t, v, age) in enumerate(extra):
        cp2["videos"].append({"id": f"{'z' if i < 3 else 'm'}{i:010d}", "title": t, "views": v, "x": round(v / 30_000, 2), "ts": NOW - age * DAY,
                              "cid": mix, "channel": "Game Mix", "subs": 400_000})
    real, keep = NI._niche_corpus, NR.MIN_ON_WIN
    NI._niche_corpus = lambda res, now: json.loads(json.dumps(cp2))
    try:
        r1 = NR.start("gta 6 secrets", here=True, fresh=True)
        w1, t1, p1 = NR.facts(r1, "winners"), NR.facts(r1, "titles"), open(NR.rdir(r1, "prompt.md"), encoding="utf-8").read()
        NR.MIN_ON_WIN = 99
        r2 = NR.start("gta 6 secrets", here=True, fresh=True)
        w2, p2 = NR.facts(r2, "winners"), open(NR.rdir(r2, "prompt.md"), encoding="utf-8").read()
    finally:
        NI._niche_corpus, NR.MIN_ON_WIN = real, keep
    ids1, ids2 = [r["id"] for r in w1["winners"]], [r["id"] for r in w2["winners"]]
    ok(not any(i.startswith("z") for i in ids1) and w1["on_niche"]["only"] and w1["anchors"] == ["gta"]
       and "only the ones on the niche's own subject (gta" in p1 and t1["on_niche_only"] is True and t1["n_off"] == 5
       and "settled uploads on the niche's own subject" in p1 and any(i.startswith("a0000000002") for i in ids1)
       and 'Nobody Found | its title does not say "gta" - use it only if it is this niche' in p1,
       f"enough winners on the niche's own subject: the mixed channel's other games are left out ({len(ids1)} winners) and the prompt "
       f"says so; a dedicated channel's \"Vice City\" title stays, marked for Claude to judge; the title shapes from the {NR.MIN_ON_TITLES}+ "
       f"on-subject uploads")
    ok(sum(1 for i in ids2 if i.startswith("z")) == 3 and not w2["on_niche"]["only"] and p2.count("ANOTHER TOPIC of the niche's channels") >= 3,
       "too few on the subject: every winner stays, the other topics marked ANOTHER TOPIC in the prompt")


def test_clean():
    """(2026-11-23, the second real run) captions keep YouTube's HTML entities (&nbsp;), a title's own ' | ' read as the prompt's
    column separator, and a 615x outlier was printed raw although the cap counts it 20x"""
    section("CLEAN")
    ok(NR._x({"x": 615.38, "xv": 20.0}) == "615.38x (counted 20.0x)" and NR._x({"x": 5.1, "xv": 5.1}) == "5.1x"
       and NR._t("Treasures Found | Ancient Gold") == "Treasures Found / Ancient Gold",
       "the prompt: an outlier says what it counts as; a title's own ' | ' becomes ' / '")
    rid = "20000101-000000-clean"
    NR._w(NR.rdir(rid, "facts", "winners.json"), {"winners": [{"id": "q0000000001", "title": "T", "x": 4.0}], "mode": "long"})
    NR._w(NR.rdir(rid, "facts", "flops.json"), {"flops": []})
    real = NR._source
    NR._source = lambda vid: ({"duration": 60}, "Ancient&nbsp;civilizations reached&amp;nbsp;levels\xa0of knowledge")
    try:
        h = NR.step_hooks(rid, {}, lambda m: None)
    finally:
        NR._source = real
    ok(h["hooks"][0]["hook"] == "Ancient civilizations reached levels of knowledge", f"hooks: the captions' HTML entities read as spaces ({h['hooks'][0]['hook']!r})")


def test_api(rid):
    """the page's API (app/nichereverse_api.py): 404 while locked, the live run, one run at a time, the picks, the sheets. Its start
    is pointed at the in-process runner (here=True): the test's fakes stand in for YouTube, nothing is read from the network"""
    section("API")
    from flask import Flask
    from app import nichereverse_api as NA
    app = Flask(__name__)
    app.register_blueprint(NA.bp)
    c = app.test_client()
    os.environ["YTA_REVERSE"] = "0"
    off = c.get("/api/niche/blueprint").status_code
    os.environ["YTA_REVERSE"] = "1"
    j = c.get("/api/niche/blueprint").get_json()
    ok(off == 404 and any(r["id"] == rid for r in j["runs"]), "locked: every route answers 404 (no panel); on: the runs, newest first")
    s = c.get(f"/api/niche/blueprint/{rid}").get_json()
    ok(s["state"] == "done" and s["report"]["ideas"] and s["report"]["risks"] == NR.RISKS and set(s["sheets"]) == {"winners", "flops"}
       and len(s["done"]) == 9, "a done run: its 9 steps, the report (with the studio's risk rules) and both sheets")
    img = c.get(f"/api/niche/blueprint/{rid}/sheet/winners")
    ok(img.status_code == 200 and img.mimetype == "image/jpeg" and c.get(f"/api/niche/blueprint/{rid}/sheet/x").status_code == 404
       and c.get("/api/niche/blueprint/not-a-run").status_code == 404, "the sheet as a jpg; a wrong kind or id: 404")
    real_status = NR.status
    NR.status = lambda r: (_ for _ in ()).throw(SystemExit("the run's state could not be read just now - try again in a moment"))
    try:
        g = c.get(f"/api/niche/blueprint/{rid}")
    finally:
        NR.status = real_status
    ok(g.status_code == 503 and (g.get_json() or {}).get("code") == "failed",
       "a state read refused for a moment: a JSON answer (503), never a dead request (the review's NIT 7)")
    r3 = c.post(f"/api/niche/blueprint/{rid}/skip", json={"n": 3})
    bad = c.post(f"/api/niche/blueprint/{rid}/skip", json={"n": 99})
    rep = c.get(f"/api/niche/blueprint/{rid}").get_json()["report"]
    ok(r3.status_code == 200 and rep["ideas"][2]["pick"] == "not for me" and bad.status_code == 400 and bad.get_json()["code"] == "bad_idea",
       "Not for me from the page: marked in the report; an idea that is not there: code bad_idea (the page shows its own words)")
    w = c.post(f"/api/niche/blueprint/{rid}/write", json={"n": 4})
    wj = w.get_json() or {}
    q4 = SC._j(SC.D("requests", f"{wj.get('script')}.json"), {}) or {}
    srv = open(os.path.join(ROOT, "app", "server.py"), encoding="utf-8").read()
    work, opn = srv.split("WORK = {", 1)[1].split("}", 1)[0], srv.split("OPEN = {", 1)[1].split("}", 1)[0]
    ok(w.status_code == 200 and q4.get("kind") == "write" and (q4.get("args") or {}).get("catalog") == "bp-format-test" and wj.get("format") is False
       and '"nichereverse.start"' in work and '"nichereverse.write"' in work and '"nichereverse.skip"' in opn,
       "Write the script from the page: a Script Reaper request; server.py's 48-hour update rule: start + write are WORK (new work), "
       "Not for me is OPEN")
    real, started = NR.start, []
    NR.start = lambda words, **kw: (started.append((words, kw)), real(words, here=True, **kw))[1]
    try:
        e1 = c.post("/api/niche/blueprint", json={"words": "", "link": "https://youtu.be/x"})
        busy = "20000101-000001-busy-run"
        NR._w(NR.rdir(busy, "state.json"), {"id": busy, "words": "another niche", "link": None, "mode": None, "state": "running",
                                            "pid": os.getpid(), "created": time.time()})
        e2 = c.post("/api/niche/blueprint", json={"words": "gta 6 secrets"})
        e3 = c.post("/api/niche/blueprint", json={"words": "another niche", "fresh": True})
        NR._put(busy, state="stopped")
        new = (c.post("/api/niche/blueprint", json={"words": "gta 6 secrets", "mode": "long", "fresh": True}).get_json() or {}).get("id")
        s2 = c.get(f"/api/niche/blueprint/{new}").get_json() if new else {}
    finally:
        NR.start = real
    ok(e1.status_code == 400 and e1.get_json()["code"] == "no_words" and e2.status_code == 409 and e2.get_json()["code"] == "busy"
       and e3.status_code == 409 and e3.get_json()["code"] == "busy"
       and new and s2["state"] == "claude" and len(s2["done"]) == 8 and started and started[-1][1].get("fresh") is True,
       "start from the page: words always needed (a link alone, no); one run on this PC at a time (busy - Refresh data on the running "
       "niche too: it would start a second runner); a run goes and waits for "
       "the member's Claude")
    en = json.load(open(os.path.join(ROOT, "app", "static", "i18n", "en.json"), encoding="utf-8"))
    ok("another" not in NA.ERR["busy"].lower() and "another" not in en["niche.blueprint.err.busy"].lower(),
       "busy also answers Refresh data on the niche that is running: its words never say ANOTHER blueprint runs (the review's NIT)")


def test_page():
    section("PAGE")
    page = open(os.path.join(ROOT, "app", "static", "niche.html"), encoding="utf-8").read()
    sk = open(os.path.join(ROOT, ".claude", "skills", "ideation", "SKILL.md"), encoding="utf-8").read()
    srv = open(os.path.join(ROOT, "app", "server.py"), encoding="utf-8").read()
    part = page.split("/* ---------- 3 · Niche blueprint (BETA", 1)[1].split("async function load(quiet)", 1)[0]   # (the panel's own JS)
    ok('id="bpBox" hidden' in page and 'if(!r.ok){$("bpBox").hidden=true;return false}' in page and "bpLoad().then(" in page,
       "the panel stays hidden until /api/niche/blueprint answers (404 while locked)")
    ok("finish my niche blueprint " in page and "finish my niche blueprint" in sk and "/api/niche/auto" not in part and "headless" not in part,
       "the page never runs Claude: it copies 'finish my niche blueprint <id>' for a Claude tab; the ideation skill knows the phrase")
    ok("from app.nichereverse_api import bp as _nichereverse_bp" in srv and "app.register_blueprint(_nichereverse_bp)" in srv,
       "the API is registered in the studio's server")
    ok(all(f"niche.blueprint.{k}" in page for k in ("heading", "go", "claude_title", "write", "no")) and "niche.blueprint.step." in page,
       "the panel's words come from the dictionaries (niche.blueprint.*: its own keys, apart from the board picker's niche.bp.*)")
    ok('const c=j.code;toast(c&&I18N.has("niche.blueprint.err."+c)' in part and "(j.error||" in part,
       "an answer without a code of the panel's own (the 48-hour update stop's 423) shows the server's words (the review's NIT 9)")
    ok('pk.startsWith("format request")' in part and "niche.blueprint.toast.format" in part and "b.disabled=true" in part
       and "niche.blueprint.seen_in" in part and "bpOpen(id,true)" in part,
       "the panel: a long-video pick says the format comes first, the buttons wait for the answer, formulas and DO / DON'T show their "
       "real examples, a failed poll tries again")
    ok('(pk.startsWith("format request")?`<button class="ghost" onclick=\'bpPick(${js(id)},${Number(x.n)},"write",this)\'>'
       '${th("niche.blueprint.write")}</button>`:"")' in part and "${+x.n}," not in part,
       "a pick waiting for the niche's script format keeps Write the script: a failed or cancelled format request is asked again from "
       "the page, never stranded (the review's SHOULD); the idea number in a handler goes through Number() (escape_handlers' rule)")


def test_live():
    """the review's SHOULD 4: the same niche started again while its runner lives = that run (never a second runner in its folder);
    another niche, or Refresh data on the running one, is refused; a lock refused for another niche is recorded as the reason"""
    section("ONE RUNNER")
    rid = "20000101-000002-gta-6-secrets"
    NR._w(NR.rdir(rid, "state.json"), {"id": rid, "words": "gta 6 secrets", "link": None, "mode": None, "state": "running",
                                       "pid": os.getpid(), "created": time.time(), "done": [], "step": None, "error": None})
    lock = os.path.join(NR.D, ".lock")
    try:
        same = NR.start("gta 6 secrets")
        ok(same == rid and NR.state(rid)["pid"] == os.getpid(), "the same niche while its runner is alive: that run - no second runner")
        ok(raises(lambda: NR.start("another niche"), "Another niche blueprint runs on this PC")
           and raises(lambda: NR.start("gta 6 secrets", fresh=True), "is running now"),
           "another niche, or Refresh data on the running one: refused with why (the runner's lock stopped it silently before)")
        NR._w(lock, {"rid": rid, "pid": os.getppid(), "at": time.time()})
        ok(raises(lambda: NR._lock(rid), NR.RUNNING), "the lock: a live runner of the SAME run refuses a second one")
        NR._put(rid, state="stopped")
        rid2 = "20000101-000003-other-niche"
        NR._w(NR.rdir(rid2, "state.json"), {"id": rid2, "words": "other niche", "link": None, "mode": None, "state": "running",
                                            "pid": 999999, "created": time.time(), "done": [], "step": None, "error": None})
        with contextlib.redirect_stdout(io.StringIO()):
            r2 = raises(lambda: NR.run(rid2), "Another niche blueprint")
        s2 = NR.status(rid2)
        ok(r2 and s2["state"] == "stopped" and "Another niche blueprint" in (s2.get("error") or ""),
           f"a runner refused by the lock records the real reason - never 'the PC slept' ({str(s2.get('error'))[:60]})")
        NR._unlock(rid)
        ok(os.path.exists(lock), "a runner removes only its own lock (a live one's stays)")
    finally:
        try:
            os.remove(lock)
        except OSError:
            pass
        NR._put(rid, state="stopped")


def test_manners():
    """the review's SHOULD 3: step 6's caption reads ask YouTube like every studio call - the PC-wide pause first, under the shared
    YouTube lock - and the first bot check stops the run (never 'no captions' for the other videos). Round 2: the read holds ONE
    download lane (wait=0, never a resting one) and its bot check is written on that lane, the pause is read again after the queue
    wait, and an age gate is no bot check (it paused the PC's other YouTube jobs for 1 h and the run never got past step 6)"""
    section("YOUTUBE MANNERS")
    from studio import netproxy as NP
    real = (SC.fetch, SC._yt_lock, NF._check_block, NF._blocked, NP.light)
    seen, lanes = [], []

    class Lock:
        def __enter__(self):
            seen.append("lock")

        def __exit__(self, *a):
            seen.append("unlock")

    @contextlib.contextmanager
    def light(what="a YouTube lookup", wait=20, pick=None):   # netproxy.light: the download lane the read holds
        lanes.append((wait, pick))
        seen.append("lane")
        try:
            yield None
        finally:
            seen.append("unlane")

    def bot(url, with_channel=True):
        seen.append("fetch")
        raise RuntimeError("ERROR: [youtube] q: Sign in to confirm you're not a bot. Use --cookies-from-browser")

    def paused(lane=NF.VIA):
        raise NF.YtBlocked("YouTube is blocking this PC (since 10:00) - wait ~40 min before the next check")

    def later(lane=NF.VIA):                            # a pause another job writes while step 6 waits in the YouTube queue
        seen.append("check")
        if seen.count("check") > 1:
            raise NF.YtBlocked("YouTube is blocking this PC (since 10:01) - wait ~59 min before the next check")
    try:
        SC._yt_lock = lambda: Lock()
        NP.light = light
        NF._check_block = lambda lane=NF.VIA: seen.append("check")
        NF._blocked = lambda why, lane=NF.VIA, kin=True: (seen.append("blocked"), NF.YtBlocked("YouTube is blocking this PC - we stopped at the first block"))[1]
        SC.fetch = bot
        r1 = raises(lambda: REAL_SOURCE("q0000000009"), "stopped at the first block")
        ok(r1 and seen == ["check", "lock", "lane", "check", "fetch", "blocked", "unlane", "unlock"] and lanes == [(0, NF.lane_free)],
           f"a bot check: the pause read first and again after the queue wait, the read under the shared YouTube lock on ONE download "
           f"lane (wait=0, never one resting after a bot check), the block written while that lane is held - the lane YouTube refused "
           f"(GitHub issue #14) - and the run stopped ({seen})")
        seen.clear()
        SC.fetch = lambda url, with_channel=True: (_ for _ in ()).throw(RuntimeError("ERROR: [youtube] q: There are no subtitles"))
        ok(REAL_SOURCE("q0000000009") == (None, None) and "blocked" not in seen, "no captions: skipped and said so - no block written")
        seen.clear()
        SC.fetch = lambda url, with_channel=True: (_ for _ in ()).throw(RuntimeError(
            "ERROR: [youtube] q: Sign in to confirm your age. This video may be inappropriate for some users. Use --cookies-from-browser"))
        ok(REAL_SOURCE("q0000000009") == (None, None) and "blocked" not in seen,
           "an age gate (\"Sign in to confirm your age\") is no bot check: 'no captions', nothing written - the PC's other YouTube jobs "
           "go on and the run gets past step 6 (the review's round 2 MUST)")
        seen.clear()
        NF._check_block = paused
        SC.fetch = bot
        ok(raises(lambda: REAL_SOURCE("q0000000009"), "YouTube is blocking this PC") and "fetch" not in seen and "lock" not in seen,
           "the PC-wide pause (cache/blocked.json): nothing is asked - not even the queue - and the run stops at this step")
        seen.clear()
        NF._check_block = later
        ok(raises(lambda: REAL_SOURCE("q0000000009"), "since 10:01") and "lock" in seen and "fetch" not in seen
           and "blocked" not in seen and seen[-2:] == ["unlane", "unlock"],
           "a pause written while it waited in the YouTube queue: read again after the wait - not one request into it, nothing written")
        os.makedirs(SC.D("sources", "q0000000008"), exist_ok=True)
        open(SC.D("sources", "q0000000008", "transcript.txt"), "w", encoding="utf-8").write("cached words here")
        ok(REAL_SOURCE("q0000000008")[1] == "cached words here" and "fetch" not in seen,
           "a cached source is read as it is - no YouTube call, even during a pause")
    finally:
        SC.fetch, SC._yt_lock, NF._check_block, NF._blocked, NP.light = real


def test_state(rid):
    """the review's NIT 7: state.json is changed by the runner and the page's poll - one change at a time, read strictly"""
    section("STATE")
    real = NR.JIO.read_json
    NR.JIO.read_json = lambda p, default=None, strict=False: None
    try:
        r = raises(lambda: NR._put(rid, k=3), "could not be read just now")
    finally:
        NR.JIO.read_json = real
    s = NR.state(rid)
    ok(r and s["words"] == "gta 6 secrets" and s.get("done"), "a refused / half-visible state read never wipes the run's words, mode and done list")
    real_facts, other = NR.facts, []                   # (the review's NIT: two picks at once - a click on the page and the Claude

    def facts(r, step):                                # tab's after_save - erased each other's): pick 7 has read the state, the
        if not other:                                  # member's Not for me on idea 8 comes in now
            other.append(threading.Thread(target=NR.pick, args=(rid, 8, "no"), daemon=True))
            other[0].start()
            other[0].join(1.0)                         # (a pick waiting for the lock is still waiting after 1 s)
        return real_facts(r, step)
    NR.facts = facts
    try:
        r7 = NR.pick(rid, 7, "write")
    finally:
        NR.facts = real_facts
    if other:
        other[0].join(30)
    pk = NR.state(rid).get("picks") or {}
    ok(pk.get("7") == f"script request {r7}" and pk.get("8") == "not for me" and NR.report(rid)["ideas"][7]["pick"] == "not for me",
       "two picks at once (the Claude tab's after_save and a click on the page): one at a time under the run's state lock - both kept, "
       "the report too")


def test_villain():
    section("VILLAIN")
    for t in ("GTA 6 Secrets Rockstar Didn't Want You to Find", "What They Don't Want You to See", "The Map They Never Wanted You to Discover"):
        ok("[VILLAIN]" in NI._mask(t)[1], f"[VILLAIN]: \"{t}\"")
    ok("[VILLAIN]" not in NI._mask("I Didn't Want to Leave Vice City")[1], "\"I didn't want to leave\" is no villain")


def main():
    try:
        test_lock()
        rid = test_steps()
        test_resume(rid)
        test_save(rid)
        test_pick(rid)
        test_scripts(rid)
        test_onniche()
        test_clean()
        test_api(rid)
        test_live()
        test_manners()
        test_state(rid)
        test_page()
        test_villain()
    except Exception as e:                             # noqa: BLE001
        import traceback
        traceback.print_exc()
        ok(False, f"crashed: {type(e).__name__}: {e}")
    finally:
        shutil.rmtree(TMP, ignore_errors=True)
    print(f"\n{'ALL OK' if not N[1] else 'FAILED'} ({N[0]} checks{'' if not N[1] else f', {N[1]} failed'})")
    return 1 if N[1] else 0


if __name__ == "__main__":
    from studio.progress import live_output
    live_output()
    sys.exit(main())
