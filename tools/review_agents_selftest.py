"""TEAM REVIEW by Claude agents + the redo that never loses a clip (2026-10-31) - a dry run, fully offline: tiny ffmpeg clips in a
temp projects/ folder, a fake picture check, a fake headless Claude, a fake fetch. The real studio.review split / merge / redo /
agents / fill / requery and app/jobs.py auto_qc + rotate_queries.

  .venv\\Scripts\\python.exe tools\\review_agents_selftest.py      -> "ALL OK (N checks)" or the first failed check

1 the agents' prompt (Gemini's missing reject items, severity, search words with the subject, the commentary rules, the headless
answer), 2 split leaves plan cards out and lists shots with no footage, 3 merge checks every batch (missing rows, "ok": "false",
a dict result, unknown ids, a shot twice, bad json, old 4-key rows) and routes every miss (redo / rushes; a card never), 4 redo:
the agent's words first, the old video avoided for good (A -> B -> A impossible), hard / soft marks, backups once, the lock, the
fake fetch's summary, 5 the page's check without Gemini (QCRESULT / QCHARD from fake headless agents), 6 auto_qc: headless vs
Gemini, 7 rotate_queries = the old rephrasing + the persistent avoid + hard marks, 8 fill keeps a shot's old clip and splits a long
shot only when both halves get a clip (the 2nd half's overlays kept) - never the GTA UI end screen's shot (one clip over all of
it, its end screen kept), 9 renderdoctor passes int ids.
Review-3 fixes (2026-10-31): a NOT DONE merge offers no redo yet, a later hard row beats a soft one, planned web screenshots are never
reviewed (2026-11-16: one drawn as a card is, on the end of its zoom only - tools/web_card_selftest.py R6), the 2nd look ends with the
stop rule; redo --hard, done rows marked and skipped, a hand-fixed shot skipped, the rerun hint
names only the shots not done, a clip that only moved files is no new clip; headless agents read sheet copies outside the repo, a
failed batch is asked once more then named in QCMISSING (Gemini checks those), robust answer parsing; auto_qc: the agents' hard = their
QCHARD only (whole-word SEVERE ranks), every Gemini flag hard; fill never reuses a kept clip or a listed miss. Footage round 3, gap 24:
the 2nd look's merge names `review hardmiss <slug>` for the hard misses still wrong (a round-1 merge never does). Gap 32: a batch
with extinct-animal lines (plan "nofilm_name") gets RULES_NOFILM for its own marked shots - never for a deep-time line alone (often
filmed today: a living shark is right there); a hard miss there is routed "hardmiss" and stays a QCRESULT / QCHARD row (the page's
only fix is its re-fetch).
11 (2026-11-22 handoff item 1, bug mwq3d8sq - an 8-min War Tech video): `review split` crashed on cut-off JPEGs the fetch had saved.
The fetch's picture writers (Commons, Openverse, web image, the subject photo pool) stopped mid-write leave the shot's old picture,
never half of the new one; split / lines / merge on cut-off pictures: no crash, a file missing only its end marker is drawn as it is,
one that lost rows or its header says "picture unreadable - re-fetch" in its cell and is a hard miss whatever its reviewer says; a
cut-off line-check frame is grabbed again; PIL's LOAD_TRUNCATED_IMAGES is never left on. The split's review (2026-11-23): a cut-off
PROGRESSIVE JPEG fills its whole frame from its first pass (no flat row at its bottom) and was passed - now UNREAD wherever it is cut,
end to end; an interlaced PNG, a GIF and a BMP cut off are UNREAD too (an MPO's main picture is measured as a JPEG)."""
import contextlib, copy, glob, io, json, os, re, shutil, subprocess, sys, tempfile, time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
os.chdir(ROOT)
TMP = tempfile.mkdtemp(prefix="review_agents_selftest_")
N = [0]


def ok(cond, what):
    N[0] += 1
    if not cond:
        raise SystemExit(f"FAILED: {what}")
    print(f"  ok  {what}", flush=True)


from PIL import Image
from studio import review as R, gate as G, headless as H, joblock
from app import jobs as J
# 2026-11-15 (bug mwfjey50): review._fetch starts the fetch with Popen and ends one that never closes (detach_selftest part 4) -
# the fake fetches here still stand in for it through subprocess.run
R._fetch_wait = lambda slug, argv, env: subprocess.run(argv, env=env).returncode

G.warm = lambda: None
SCORE = {}
G.score = lambda path, texts: SCORE.get(os.path.basename(path), 0.5)   # (only hand-cut clips are scored: the others carry "match")
BASE = os.path.join(TMP, "base.mp4")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "testsrc=size=160x90:rate=10", "-t", "14", "-c:v", "libx264",
                "-preset", "ultrafast", "-pix_fmt", "yuv420p", BASE], check=True)
SHORT = os.path.join(TMP, "short.mp4")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "testsrc2=size=160x90:rate=10", "-t", "8", "-c:v", "libx264",
                "-preset", "ultrafast", "-pix_fmt", "yuv420p", SHORT], check=True)
os.makedirs(os.path.join(TMP, "projects"))
J.PROJ = os.path.join(TMP, "projects")
os.chdir(TMP)                                                   # studio.review works in projects/<slug> of the folder it runs in


def project(slug, shots, reg, dur, subject="USS Iowa", commentary=False, clips=None):
    """projects/<slug>: plan / sources / words + a real file for every entry with one (clips: file -> source clip)"""
    d = os.path.join(TMP, "projects", slug)
    shutil.rmtree(d, ignore_errors=True)
    os.makedirs(os.path.join(d, "media"))
    json.dump({"subject": subject, "commentary": commentary, "shots": shots}, open(os.path.join(d, "plan.json"), "w", encoding="utf-8"))
    json.dump(reg, open(os.path.join(d, "sources.json"), "w", encoding="utf-8"))
    words = [{"w": f"word{i}", "s": round(i * 0.5, 2), "e": round(i * 0.5 + 0.4, 2)} for i in range(int(dur * 2))]
    json.dump({"duration": dur, "words": words}, open(os.path.join(d, "words.json"), "w", encoding="utf-8"))
    for e in reg.values():
        if e.get("file"):
            p = os.path.join(d, e["file"])
            if p.endswith(".jpg"):
                Image.new("RGB", (160, 90), (40, 80, 160)).save(p)
            else:
                shutil.copy((clips or {}).get(e["file"], BASE), p)
    return d


def yt(i, vid, title="USS Iowa battleship at sea", match=0.02):
    return {"platform": "youtube", "id": vid, "title": title, "file": f"media/shot_{i}.mp4", "from": 10.0, "to": 16.0, "kind": "video",
            "query": "USS Iowa battleship", "match": match}


def shots12():
    s = [{"id": i, "kind": "video", "start": (i - 1) * 5.0, "must_show": f"the Iowa, line {i}",
          "queries": ["USS Iowa battleship b-roll", "Iowa class battleship at sea", "battleship 16 inch guns"]} for i in range(1, 13)]
    s[8]["kind"] = "card"                                       # 9: a plan card (a full-screen graphic: no footage)
    s[11]["kind"] = "image"                                     # 12: a photo shot
    return s


def reg12():
    reg = {str(i): yt(i, f"vid{chr(64 + i) * 6}") for i in range(1, 9)}
    reg["10"] = {"platform": "none", "file": None, "kind": "card", "from": 0, "to": 0}     # fetch found nothing for it
    reg["11"] = {"platform": "youtube", "id": "poolfilm01", "title": "USS Iowa film", "file": "media/shot_11.mp4", "from": 50.0, "to": 56.0,
                 "kind": "video", "query": "hand-cut", "pool_src": "film1"}             # a rushes clip of the real subject
    reg["12"] = {"platform": "wikimedia", "title": "Iowa photo", "url": "https://commons.example/iowa.jpg", "file": "media/shot_12.jpg",
                 "from": 0, "to": 0, "kind": "image", "query": "USS Iowa"}
    return reg


def run_quiet(fn, *a, **k):
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        r = fn(*a, **k)
    return r, out.getvalue()


try:
    # ================================================================ 1. the prompt
    print("1. the agents' prompt")
    P = R._prompt("p1", {"subject": "USS Iowa"}, "b1", [1, 2], ["C:/x/b1_1.jpg"])
    ok(all(x in P for x in ("watermark or channel banner", "title card / intro slate / disclaimer", "slide / diagram / screen recording",
                            "talking heads / presenters", "burnt-in text or subtitles")),
       "every reject item the page's Gemini check had is in the agents' list (watermark / banner, title card / slate / disclaimer, slide / diagram / screen)")
    ok('"severity"' in P and '"hard" = a talking head' in P and "ANOTHER named subject" in P and '"soft" = the right kind of thing' in P,
       "each miss says how bad it is: hard (a presenter, text, a logo, a slide, black, another subject) / soft (close, but not what is said)")
    ok('"queries"' in P and 'with "USS Iowa" in it when the line is about USS Iowa' in P and "no stock words" in P,
       "each miss proposes 2-3 YouTube searches carrying the plan's subject, no stock words")
    ok("Write ONLY this file and nothing else: projects/p1/review/b1.result.json" in P and "C:/x/b1_1.jpg" in P and "{" in P and "{{" not in P,
       "the console's agent writes its own result file (the sheets' paths listed, the JSON layout with single braces)")
    Pt = R._prompt("p1", {"subject": "the topic"}, "b1", [1], ["a.jpg"])
    ok('with "the topic"' not in Pt and "the exact names / numbers the line says, 2-6 words" in Pt,
       "an old plan's placeholder subject 'the topic' is no subject")
    Pw = R._prompt("p1", {"subject": "Doctor Doom"}, "b1", [1], ["a.jpg"], com=True)
    ok("COMMENTARY video" in Pw and "the work's own title logo" in Pw and "NOT misses" in Pw and 'red "match"' not in Pw
       and "official trailer / clip / scene words are fine" in Pw and "the WRONG work or character" in Pw,
       "a commentary video: the work's own footage / title logo / lettered panels are right, no red-score line, the work's search words")
    Ph = R._prompt("p1", {"subject": "USS Iowa"}, "b1", [1], ["(in your current folder, X)", "b1_1.jpg"], headless=True)
    ok("You cannot write files here: reply with ONLY this JSON list" in Ph and "Write ONLY this file" not in Ph and "b1_1.jpg" in Ph,
       "a headless agent answers the JSON (it has no file tool), its sheets named in its own folder")
    # footage round 3, gap 32: a batch with lines no camera filmed (plan "nofilm") tells its reviewer a fossil / reconstruction /
    # drawing is right there - and names only ITS marked shots; a commentary video's never
    nfplan = {"subject": "Great White Shark", "shots": [{"id": 1, "nofilm": "an extinct animal (megalodon)", "nofilm_name": "megalodon"},
                                                        {"id": 2, "nofilm": "deep time (450 million years ago)"},
                                                        {"id": 7, "nofilm": "an extinct animal (megalodon)", "nofilm_name": "megalodon"}]}
    Pn = R._prompt("p1", nfplan, "b1", [1, 2], ["a.jpg"])
    ok("Shots 1: no camera ever filmed" in Pn and "a drawing (paleo-art) of THAT animal" in Pn and "LIVING animal" in Pn
       and "no camera ever filmed" not in P and "no camera ever filmed" not in R._prompt("p1", nfplan, "b1", [1, 2], ["a.jpg"], com=True),
       "gap 32: the batch's extinct-animal lines get RULES_NOFILM (its fossils / a reconstruction / a drawing are right, a living "
       "animal / a game a hard miss) - only its own marked ids (7 is another batch's), never on a commentary video")
    ok("Shots 1, 2" not in Pn and "no camera ever filmed" not in R._prompt("p1", nfplan, "b1", [2], ["a.jpg"]),
       "...never a deep-time line alone (2: 'Sharks first appeared 450 million years ago' - a living shark is right there)")

    # ================================================================ 2. split
    print("2. split: plan cards left out, shots with no footage listed")
    d1 = project("p1", shots12(), reg12(), 60.0)
    SCORE["shot_11.mp4"] = 0.004
    made, out = run_quiet(R.split, "p1", None, 2)                  # (--agents 2: these checks need two batches - one by default
    rv = os.path.join(d1, "review")                                 #  for 10 shots since 2026-11-28, section 12)
    in_b = set()
    for name, _n in made:
        in_b |= {int(k) for k in json.load(open(os.path.join(rv, name + ".json"), encoding="utf-8"))}
    ok(len(made) == 2 and in_b == {1, 2, 3, 4, 5, 6, 7, 8, 11, 12},
       f"2 batches over the 10 shots with footage when asked for 2 ({made}); the plan card (9) and the shot with nothing (10) are in none")
    ok(json.load(open(os.path.join(rv, "nofile.json"), encoding="utf-8")) == [10]
       and "no footage - straight to the redo list (merge adds them, no agent needed): 10" in out,
       "the shot with no footage goes straight to the redo list (review/nofile.json, said in the hint)")
    pr1 = open(os.path.join(rv, "b1.prompt.md"), encoding="utf-8").read()
    ok(os.path.abspath(os.path.join(rv, "b1_1.jpg")) in pr1 and '"severity"' in pr1 and "ONE message with 2 Agent calls" in out,
       "each batch prompt lists its sheets (absolute paths) and asks for severity; the console's launch line")
    # 2026-11-15: the launch line names the project's review agent (.claude/agents/review-batch.md - Sonnet without CLAUDE.md, ~10k
    # tokens less per agent; its prompt file is complete) and asks for the foreground (2.1.321 starts agents in the background)
    agent_md = os.path.join(ROOT, ".claude", "agents", "review-batch.md")
    ok(R.REVIEW_AGENT == "review-batch" if hasattr(R, "REVIEW_AGENT") else False, "studio.review names its batch agent: review-batch")
    ok('subagent_type "review-batch"' in out and "run_in_background: false" in out and os.path.isfile(agent_md)
       and "omitClaudeMd: true" in open(agent_md, encoding="utf-8").read() if os.path.isfile(agent_md) else False,
       "the launch line starts each batch as subagent_type \"review-batch\" (Sonnet, omitClaudeMd: true), in the foreground")
    _, outq = run_quiet(R.split, "p1", None, 2, quiet=True)      # (two batches again: section 3 merges both)
    ok("Agent calls" not in outq, "split quiet=True (the page's agents): no console launch line")
    # 2026-11-28 (the token audit's S5): step 4 no longer sends the chat over every contact sheet when the TEAM REVIEW runs - its
    # agents' sheets show every shot (3 frames + the words) and their rules carry step 4's reject list
    mv4 = open(os.path.join(ROOT, ".claude", "skills", "make-video", "SKILL.md"), encoding="utf-8").read()
    s4_ = next((l for l in mv4.splitlines() if l.startswith("4. **REVIEW")), "")
    ok(s4_.find("The TEAM REVIEW (4b") < s4_.find("never look again at a sheet they covered") < s4_.find("No agent tool: `python -m "
                                                                                                         "studio.review sheets <slug>`")
       and s4_.find("The TEAM REVIEW (4b") >= 0,
       "make-video step 4: the TEAM REVIEW is the look (never a 2nd look at its agents' sheets); `review sheets` only with no agent tool")
    ok(all(w in R.RULES for w in ("talking heads", "slide / diagram / screen recording", "game / screen captures", "black frames",
                                  "the same clip twice in a row", "the named product / person /\nplace"))
       and "ANOTHER named subject" in R.HARD,
       "...the reviewers' rules carry step 4's reject list (talking heads, slides / text, game / screen captures, namesakes = another "
       "named subject, duplicates, black frames)")
    # 2026-12-02 (item 3's follow-up): the Hard rules' "Round 2, redo" pitfall says the 2nd look's agents look for what the gate can
    # miss - its last item, a repeated picture inside another video's frame, was on no reviewer's list (the chat's own look had it)
    rr_ = next((l for l in mv4.splitlines() if l.lstrip().startswith("- Round 2, redo:")), "")
    ok("The 2nd look's agents LOOK at the sheets" in rr_ and "a repeated picture inside another video's frame" in rr_
       and "a picture already shown on another row of these sheets, repeated inside this clip's frame" in " ".join(R.RULES.split()),
       "...and the pitfall 'Round 2, redo' holds: the 2nd look's agents look for a repeated picture inside another video's frame - "
       "their rules reject a picture already shown on another row of their own sheets, repeated inside this clip's frame")

    # ================================================================ 3. merge
    print("3. merge: every batch checked, every miss routed")
    b1 = sorted(int(k) for k in json.load(open(os.path.join(rv, "b1.json"), encoding="utf-8")))
    b2 = sorted(int(k) for k in json.load(open(os.path.join(rv, "b2.json"), encoding="utf-8")))
    x1, x2 = b1[0], b1[1]                                       # x1 = a text "false" miss; b1's last shot gets no row (NOT DONE)
    rows1 = [{"id": x1, "ok": "false", "problem": "a similar battleship, not the Iowa", "fix": "USS Iowa",
              "queries": ["USS Iowa 16 inch guns firing b-roll", "Iowa class battleship at sea 4k"]},
             {"id": x2, "ok": True, "problem": "", "fix": ""}] + [{"id": i, "ok": True} for i in b1[2:-1]] + [{"id": 99, "ok": False}]
    json.dump(rows1, open(os.path.join(rv, "b1.result.json"), "w", encoding="utf-8"))
    y1, y2, y3 = b2[0], b2[1], b2[2]
    rows2 = {"rows": [{"id": y1, "ok": True}, {"id": y1, "ok": False, "severity": "soft", "problem": "generic sea", "fix": "the Iowa"},
                      {"id": str(y2), "ok": False, "problem": "HARD: presenter talking to the camera", "fix": "the Iowa firing"},
                      {"id": y3, "ok": False, "problem": "wrong ship", "fix": "the Iowa"}]
             + [{"id": i, "ok": True} for i in b2[3:]]}
    json.dump(rows2, open(os.path.join(rv, "b2.result.json"), "w", encoding="utf-8"))
    open(os.path.join(rv, "b3.prompt.md"), "w").write("x")     # a 3rd batch whose agent wrote broken JSON
    open(os.path.join(rv, "b3.result.json"), "w").write("[{\"id\": 1, ")
    bad, out = run_quiet(R.merge, "p1")
    by = {r["id"]: r for r in bad}
    ok(f"NOT DONE: b1 (no row for 1 shot(s): {b1[-1]})" in out and "b3 (bad json)" in out,
       "a batch with a shot missing is NOT DONE (its id named); a broken result is '(bad json)'")
    ok(x1 in by and by[x1]["severity"] == "soft" and by[x1]["queries"] == ["USS Iowa 16 inch guns firing", "Iowa class battleship at sea 4k"],
       f"'ok': 'false' (text) is a miss; its searches kept without stock words ({by.get(x1, {}).get('queries')})")
    ok(99 not in by and "1 row(s) for shots not in their batch left out" in out, "an id that is not in the batch is left out (and said)")
    ok(y1 in by and by[y1]["severity"] == "soft", "a shot written twice (ok, then a miss): the miss wins; a dict {'rows': [...]} result is read")
    ok(by.get(y2, {}).get("severity") == "hard" and by.get(y3, {}).get("severity") == "soft",
       "old 4-key rows: 'HARD: presenter ...' is hard, a plain 'wrong ship' soft")
    ok(by.get(10, {}).get("problem") == "no footage" and by[10]["severity"] == "hard" and by[10]["route"] == "redo" and 9 not in by,
       "the shot with no footage is a hard redo miss; the plan card is never a miss")
    routes = {r["id"]: r["route"] for r in bad}
    ok(all(v == "redo" for k, v in routes.items() if k != 11), f"every other miss goes to redo ({routes})")
    ok([r["severity"] for r in bad] == sorted((r["severity"] for r in bad), key=lambda s: s != "hard"),
       "hard misses first")
    ok("python -m studio.review redo p1" not in out and "the redo comes once every batch is done" in out,
       "a batch NOT DONE: no redo hint yet (merge again when every batch is done, then redo)")
    ok('run their agent again (subagent_type "review-batch"' in out, "... and its agent is run again as the review agent (2026-11-15)")
    # a hand-cut shot flagged: the rushes route
    r11 = {"id": 11, "ok": False, "severity": "soft", "problem": "the wrong deck", "fix": "the Iowa's bow"}
    if 11 in b2:
        rows2["rows"].append(r11)
    else:
        rows1.insert(0, r11)
    rows1.append({"id": b1[-1], "ok": True})                   # (every batch done now)
    json.dump(rows1, open(os.path.join(rv, "b1.result.json"), "w", encoding="utf-8"))
    json.dump(rows2, open(os.path.join(rv, "b2.result.json"), "w", encoding="utf-8"))
    os.remove(os.path.join(rv, "b3.prompt.md"))
    bad, out = run_quiet(R.merge, "p1")
    by = {r["id"]: r for r in bad}
    ok(f"python -m studio.review redo p1" in out and "before any `review lines`" in out and "python -m studio.review split p1 <ids>" in out,
       "every batch done: the hint names the redo, its timing, and the 2nd look (split + agents + merge)")
    ok(all(isinstance(r.get("seen"), list) for r in bad if r.get("batch")),
       "every reviewed miss keeps the clip its agent judged ('seen': video, window, file, size, mtime)")
    ok(by.get(11, {}).get("route") == "rushes" and "rushes (1 hand-cut shots" in out and "studio.rushes place p1 picks.json" in out,
       "a hand-cut (rushes) shot is routed to rushes: picks.json + rushes place, never a generic fetch")
    ms = json.load(open(os.path.join(rv, "misses.json"), encoding="utf-8"))
    ok(ms == bad and all({"id", "ok", "severity", "problem", "fix", "queries", "route"} <= set(r) for r in ms),
       "misses.json keeps every miss with its severity, searches and route")
    ok(R.merge.__code__.co_varnames[:3] == ("slug", "ids", "quiet"), "merge(slug, ids=None, quiet=False): the old call merge(slug, ids) still works")
    # (another project: section 4 goes on with p1's misses.json)
    sh3 = shots12(); sh3[6]["kind"] = "screenshot"; sh3[6]["url"] = "https://en.wikipedia.org/wiki/USS_Iowa_(BB-61)"
    rg3 = reg12(); rg3["7"] = {"platform": "web", "title": "USS Iowa - Wikipedia", "file": "media/shot_7.jpg", "from": 0, "to": 0,
                               "kind": "image", "query": "https://en.wikipedia.org/wiki/USS_Iowa_(BB-61)"}
    d3 = project("p3x", sh3, rg3, 60.0)
    rv3 = os.path.join(d3, "review")
    made3, _ = run_quiet(R.split, "p3x")
    in3 = set()
    for name, _n in made3:
        in3 |= {int(k) for k in json.load(open(os.path.join(rv3, name + ".json"), encoding="utf-8"))}
    pr3 = "".join(open(os.path.join(rv3, name + ".prompt.md"), encoding="utf-8").read() for name, _n in made3)
    ok(7 in in3 and 6 in in3 and "Shots 7 are WEBSITE CARDS" in pr3,
       "a planned website screenshot drawn as a card (the named article's page) is reviewed on the END of its zoom only - its batch's "
       "prompt names it a website card, never a text / screen-capture miss (2026-11-16 review: left out like a card, its end-of-zoom "
       "tile was on no team review sheet)")
    sh3f = shots12(); sh3f[6]["kind"] = "screenshot"; sh3f[6]["layout"] = "full"
    project("p3f", sh3f, rg3, 60.0)
    made3f, _ = run_quiet(R.split, "p3f")
    in3f = set()
    for name, _n in made3f:
        in3f |= {int(k) for k in json.load(open(os.path.join(TMP, "projects", "p3f", "review", name + ".json"), encoding="utf-8"))}
    ok(7 not in in3f and 6 in in3f, "... one drawn full-frame (its own \"layout\": \"full\") is never reviewed - like a card")
    for name, _n in made3:
        gid = sorted(int(k) for k in json.load(open(os.path.join(rv3, name + ".json"), encoding="utf-8")))
        rows = [{"id": i, "ok": True} for i in gid]
        if name == "b1":
            rows += [{"id": gid[0], "ok": False, "severity": "soft", "problem": "a similar ship", "queries": ["Iowa class"]},
                     {"id": gid[0], "ok": False, "severity": "hard", "problem": "a presenter on deck", "queries": ["USS Iowa bow"]}]
        json.dump(rows, open(os.path.join(rv3, name + ".result.json"), "w", encoding="utf-8"))
    g3 = sorted(int(k) for k in json.load(open(os.path.join(rv3, "b1.json"), encoding="utf-8")))[0]
    bad3, out3 = run_quiet(R.merge, "p3x")
    b3m = {r["id"]: r for r in bad3}
    ok(b3m[g3]["severity"] == "hard" and b3m[g3]["problem"] == "a presenter on deck" and "USS Iowa bow" in b3m[g3]["queries"]
       and "Iowa class" in b3m[g3]["queries"], "a shot written twice as a miss: a later HARD row beats an earlier soft one (searches joined)")
    json.dump({"ids": [g3], "at": time.time()}, open(os.path.join(rv3, "redone.json"), "w", encoding="utf-8"))   # (after the full look)
    run_quiet(R.split, "p3x", [g3], quiet=True)                 # the 2nd look: just the redone shot
    gid = sorted(int(k) for k in json.load(open(os.path.join(rv3, "b1.json"), encoding="utf-8")))
    json.dump([{"id": g3, "ok": False, "severity": "soft", "problem": "still a similar ship"}], open(os.path.join(rv3, "b1.result.json"), "w", encoding="utf-8"))
    for f_ in glob.glob(os.path.join(rv3, "b*.prompt.md")):     # (the 2nd look has one batch per shot here)
        if os.path.basename(f_) != "b1.prompt.md":
            os.remove(f_)
    bad3, out3 = run_quiet(R.merge, "p3x")
    ok(gid == [g3] and "2nd look done: 1 still weak -> the final report" in out3 and "python -m studio.review redo" not in out3
       and bad3 and bad3[0].get("round") == 2,
       "the 2nd look's merge: its misses go to the final report (the stop rule) - no redo, no 3rd look offered")
    hm3 = [x for x in out3.splitlines() if "python -m studio.review hardmiss p3x" in x]
    ok(hm3 and "(10)" in hm3[0],
       f"...and names `review hardmiss p3x` for the hard misses still wrong - shot 10 has no footage (footage round 3, gap 24: a kept "
       f"hard miss shipped, no console line named it) ({(hm3 or [''])[0].strip()[:80]!r})")
    _, out3 = run_quiet(R.redo, "p3x", None, fetch=False)
    ok("the 2nd look's misses - the stop rule sends them to the final report" in out3 and "no shot to redo" in out3,
       "redo with no ids after the 2nd look: its misses are not fetched again (name the ids to redo one anyway)")

    # ================================================================ 4. redo
    print("4. redo: the agent's words first, the old video avoided for good, hard / soft, backups once")
    plan0 = json.load(open(os.path.join(d1, "plan.json"), encoding="utf-8"))
    t, out = run_quiet(R.redo, "p1", None, fetch=False)
    plan1 = json.load(open(os.path.join(d1, "plan.json"), encoding="utf-8"))
    S1 = {s["id"]: s for s in plan1["shots"]}
    ok(sorted(t) == sorted(i for i, r in by.items() if r["route"] == "redo") and 11 not in t and 9 not in t,
       f"every redo miss is redone ({sorted(t)}), not the rushes shot (11), never the card")
    ok("not fetched - hand-cut shots 11" in out, "the rushes shot is said (picks.json + rushes place)")
    ok(S1[x1]["queries"][:2] == ["USS Iowa 16 inch guns firing", "Iowa class battleship at sea 4k"]
       and any(q.endswith((" b-roll", " drone footage", " stock footage 4k", " footage no copyright")) for q in S1[x1]["queries"][2:])
       and len(S1[x1]["queries"]) <= 6 and S1[x1].get("tried") == 1,
       f"the agent's searches first, then the rephrased old ones (<= 6): {S1[x1]['queries']}")
    ok(S1[x1]["avoid"] == [reg12()[str(x1)]["id"]] and S1[x1]["miss"] == "soft" and S1[y2]["miss"] == "hard",
       "its current video is avoided (plan.json, for good) and its miss marked soft / hard")
    ok("avoid" not in S1[10] and S1[10]["miss"] == "hard" and S1[10]["queries"], "a shot with no footage: no None in 'avoid', still redone")
    ok(json.load(open(os.path.join(d1, "plan_before_redo.json"), encoding="utf-8")) == plan0
       and os.path.exists(os.path.join(d1, "sources_before_redo.json"))
       and open(os.path.join(rv, "misses_before_redo.json"), encoding="utf-8").read() == open(os.path.join(rv, "misses.json"), encoding="utf-8").read(),
       "plan / sources backed up before the change; misses.json copied (the 2nd look's merge rewrites it)")
    # the fake fetch: one new clip, one kept, one card
    a, k_, c_ = x1, y1, 10
    calls = []

    def fake_run(args, *aa, **kk):
        calls.append(args)
        reg = json.load(open(os.path.join(d1, "sources.json"), encoding="utf-8"))
        reg[str(a)] = yt(a, "vidNEWNEW1")
        reg[str(k_)] = dict(reg[str(k_)], kept="2026-10-31 20:00:00")
        reg[str(c_)] = {"platform": "none", "file": None, "kind": "card", "from": 0, "to": 0}
        json.dump(reg, open(os.path.join(d1, "sources.json"), "w", encoding="utf-8"))
        return subprocess.CompletedProcess(args, 0)
    real_run = R.subprocess.run
    R.subprocess.run = fake_run
    try:
        t2, out = run_quiet(R.redo, "p1", [a, k_, c_])
    finally:
        R.subprocess.run = real_run
    ok(bool(calls) and calls[0][1:] == ["-u", "-m", "studio.fetch", "p1", f"{a},{k_},{c_}"],
       f"the redo runs the fetch of just its shots itself ({calls[0][1:] if calls else None})")
    ok(f"1 new clip(s) ({a})" in out and f"or the final report): {k_}" in out and f"(cards): {c_}" in out
       and f"python -m studio.review split p1 {a} -> the agents" in out,
       "the summary: new clips (the 2nd look at those), shots that kept their old clip (still misses), cards")
    plan2 = json.load(open(os.path.join(d1, "plan.json"), encoding="utf-8"))
    ok(json.load(open(os.path.join(d1, "plan_before_redo.json"), encoding="utf-8")) == plan0, "a 2nd redo never overwrites the first backup")
    _, out = run_quiet(R.redo, "p1", [a], fetch=False)
    S3 = {s["id"]: s for s in json.load(open(os.path.join(d1, "plan.json"), encoding="utf-8"))["shots"]}
    ok(S3[a]["avoid"] == [reg12()[str(a)]["id"], "vidNEWNEW1"],
       f"A -> B -> A cannot happen: the 2nd redo avoids the first clip AND the second ({S3[a]['avoid']})")
    ok(S3[a]["miss"] == "soft", "a 2nd redo of the shot marks it from its miss row again (soft)")
    lockp = os.path.join(d1, ".fetch.lock")
    json.dump({"pid": os.getppid(), "what": "footage fetch (studio.fetch)", "started": time.time()}, open(lockp, "w"))
    try:
        refused = None
        try:
            run_quiet(R.redo, "p1", [a], fetch=False)
        except SystemExit as e:
            refused = str(e)
    finally:
        os.remove(lockp)
    ok(refused and "[lock]" in refused and "ALREADY RUNNING" in refused, "another process downloading this project: redo refuses (the plan lock)")
    _, out = run_quiet(R.redo, "p1", [9, 77], fetch=False)
    ok("shots 9,77 left out" in out and "no shot to redo" in out, "a card or an unknown id named by hand is left out")
    _, out = run_quiet(R.redo, "p1", [y3], fetch=False, hard=True)
    ok({s["id"]: s for s in json.load(open(os.path.join(d1, "plan.json"), encoding="utf-8"))["shots"]}[y3]["miss"] == "hard",
       "`redo <ids> --hard`: shots named by hand as clear rejects (a talking head, text, a slide, black) are hard")
    # rows the first redo did are marked (new / kept / card): a plain 2nd redo leaves them to their 2nd look; a shot whose clip
    # changed since the review (fixed by hand) is skipped too - its new clip was never reviewed
    ms4 = {m["id"]: m for m in json.load(open(os.path.join(rv, "misses.json"), encoding="utf-8"))}
    ok(ms4[a].get("redone") == "new" and ms4[k_].get("redone") == "kept" and ms4[c_].get("redone") == "card",
       "after the fetch, misses.json marks each redone row (new / kept / card)")
    reg4 = json.load(open(os.path.join(d1, "sources.json"), encoding="utf-8"))
    reg4[str(y2)] = yt(y2, "vidHANDFIX1")                      # the console replaced shot y2 by hand after the merge
    json.dump(reg4, open(os.path.join(d1, "sources.json"), "w", encoding="utf-8"))
    t5, out = run_quiet(R.redo, "p1", None, fetch=False)
    ok(t5 == [y3] and f"shots {y2} hold another clip than the one the agents judged" in out and "were redone already" in out,
       f"a plain 2nd redo: only the rows still to do ({t5}); the hand-fixed shot and the redone ones are left alone (said)")
    calls.clear()

    def fake_stop(args, *aa, **kk):                             # the fetch finishes y3, then stops with an error before y2
        reg = json.load(open(os.path.join(d1, "sources.json"), encoding="utf-8"))
        reg[str(y3)] = yt(y3, "vidNEWY3000")
        json.dump(reg, open(os.path.join(d1, "sources.json"), "w", encoding="utf-8"))
        return subprocess.CompletedProcess(args, 1)
    R.subprocess.run = fake_stop
    try:
        msg = None
        try:
            run_quiet(R.redo, "p1", [y3, y2])
        except SystemExit as e_:
            msg = str(e_)
    finally:
        R.subprocess.run = real_run
    ok(msg and f"redo p1 {y2}`" in msg and f"{y3}," not in msg.split("redo p1")[-1] and f",{y3}" not in msg.split("redo p1")[-1],
       f"a fetch that stops half-way: the rerun command names only the shots not done (never the finished one, whose new clip it would ban)")

    def fake_same(args, *aa, **kk):                             # a fill shot put back on its own file: only "file" changes
        reg = json.load(open(os.path.join(d1, "sources.json"), encoding="utf-8"))
        reg[str(y3)] = dict(reg[str(y3)], file=f"media/shot_{y3}_own.mp4")
        json.dump(reg, open(os.path.join(d1, "sources.json"), "w", encoding="utf-8"))
        return subprocess.CompletedProcess(args, 0)
    R.subprocess.run = fake_same
    try:
        _, out = run_quiet(R.redo, "p1", [y3])
    finally:
        R.subprocess.run = real_run
    ok("0 new clip(s)" in out and f"unchanged (the same footage came back" in out and "not done (the fetch stopped)" not in out,
       "a clip that only moved to its own file is no NEW clip; nothing changed with a clean exit = 'unchanged', never 'the fetch stopped'")

    # ================================================================ 5. the page's check without Gemini
    print("5. review agents: headless Claude agents -> QCRESULT / QCHARD")
    d5 = project("p5", shots12(), reg12(), 60.0)
    rv5 = os.path.join(d5, "review")
    seen, listed = [], []

    ctx_seen = []                                         # (the token audit's S15: where the agents' tokens are counted)

    def fake_many(jobs, parallel=3, log=print):
        seen.extend(jobs)
        ctx_seen.append(dict(getattr(H._CTX, "to", None) or {}))
        out_ = {}
        for j_ in jobs:
            listed.append((j_["name"], sorted(os.listdir(j_["cwd"]))))
            gid = sorted(int(k) for k in json.load(open(os.path.join(rv5, j_["name"] + ".json"), encoding="utf-8")))
            if j_["name"] == "b1":
                rows = [{"id": i, "ok": True} for i in gid]
                rows[0] = {"id": gid[0], "ok": False, "severity": "hard", "problem": "presenter talking", "fix": "the Iowa", "queries": ["USS Iowa at sea"]}
                rows[1] = {"id": gid[1], "ok": False, "severity": "soft", "problem": "a similar ship", "fix": "the Iowa"}
                out_[j_["name"]] = "Here is my review:\n```json\n" + json.dumps(rows) + "\n```\nDone."
            else:
                out_[j_["name"]] = RuntimeError("claude stopped (exit 1)")
        return out_
    H.run_many, real_many = fake_many, H.run_many
    real_split = R.split                                             # (two batches here, as the checks below need: since 2026-11-28
    R.split = lambda slug, ids=None, agents=None, quiet=False, new_round=False: real_split(slug, ids, agents or 2, quiet, new_round)
    try:                                                             #  a 10-shot round is ONE batch - section 12)
        res, out = run_quiet(R.agents, "p5")
    finally:
        H.run_many, R.split = real_many, real_split
    g1 = sorted(int(k) for k in json.load(open(os.path.join(rv5, "b1.json"), encoding="utf-8")))
    ok([j_["name"] for j_ in seen] == ["b1", "b2", "b2"] and all(j_["tools"] == "Read" for j_ in seen)
       and all(os.path.abspath(j_["cwd"]) != os.path.abspath(rv5) and not os.path.abspath(j_["cwd"]).startswith(ROOT) for j_ in seen)
       and all(f"{n_}_1.jpg" in names_ for n_, names_ in listed)
       and all("You cannot write files here" in j_["prompt"] and f"(in your current folder, {j_['cwd']})" in j_["prompt"]
               and re.search(r"^b\d_1\.jpg$", j_["prompt"], re.M) for j_ in seen)
       and not any(os.path.exists(j_["cwd"]) for j_ in seen),
       "one headless agent per batch: Read only, its sheets COPIED to a temp folder outside the repo (never the console's CLAUDE.md), "
       "it answers the JSON; the failed batch asked once more; the temp folders removed")
    exp = {str(g1[0]): "presenter talking", str(g1[1]): "a similar ship"}
    if 11 in g1[:2] or 10 in g1[:2]:
        raise SystemExit("FAILED: the test's batch order changed (shot 10 / 11 first) - adjust the test")
    qh = next(l for l in out.splitlines() if l.startswith("QCHARD"))
    qr = next(l for l in out.splitlines() if l.startswith("QCRESULT"))
    ok(res == exp and json.loads(qr.split(" ", 1)[1]) == exp and json.loads(qh.split(" ", 1)[1]) == [g1[0]]
       and out.splitlines()[-1].startswith("QCRESULT"),
       f"QCRESULT = the misses a redo can fix ({{id: why}}, as qc_gemini prints), QCHARD = the clear ones; b2's failed agent is NOT DONE")
    ok(len(ctx_seen) == 2 and all(c.get("slug") == "p5" and c.get("step") == "review" for c in ctx_seen)
       and getattr(H._CTX, "to", None) is None,
       "the page's check counts its agents' tokens (the first ask and the one more) to step 'review' of the video's effort.json")
    ok("NOT DONE: b2" in out and "10" not in json.loads(qr.split(" ", 1)[1]),
       "a failed agent's batch is NOT DONE; the shot with no footage is not in QCRESULT (the page's check judges footage that exists)")
    g2 = sorted(int(k) for k in json.load(open(os.path.join(rv5, "b2.json"), encoding="utf-8")))
    qm = next((l for l in out.splitlines() if l.startswith("QCMISSING")), "")
    ok(qm and json.loads(qm.split(" ", 1)[1]) == g2, f"QCMISSING names the unchecked batch's shots ({g2}): the page asks Gemini about those")
    ok(R._parse_rows('[2 sheets read] Here: [{"id": 3, "ok": true}] - done') == [{"id": 3, "ok": True}]
       and R._parse_rows('{"rows": [{"id": 4, "ok": false}]}') == [{"id": 4, "ok": False}] and R._parse_rows("I looked at them.") is None,
       "an answer with a bracketed aside before the list (or a {rows: [...]} object) is read; prose alone is none")
    H.run_many = lambda jobs, parallel=3, log=print: {j_["name"]: RuntimeError("not logged in") for j_ in jobs}
    try:
        res0, out0 = run_quiet(R.agents, "p5")
    finally:
        H.run_many = real_many
    ok(res0 is None and "QCRESULT" not in out0 and "no agent answered" in out0, "no agent answered: no QCRESULT (the page falls back to Gemini)")
    # footage round 3, gap 32 / critic C2-32(ii): a hard miss on a line no camera filmed is routed "hardmiss" (the console's step,
    # which the page has not) - the page's check keeps it a QCRESULT / QCHARD row as before (its fix is a re-fetch: on an extinct
    # animal's shot only its fossil searches), never dropped without a word; the batch's agent read RULES_NOFILM for it
    shn = shots12()
    for s_ in shn[:6]:
        s_.update(nofilm="an extinct animal (megalodon)", nofilm_name="megalodon")
    d5n = project("p5n", shn, reg12(), 60.0, subject="Great White Shark")
    rv5n, seen_n = os.path.join(d5n, "review"), []

    def fake_many_n(jobs, parallel=3, log=print):
        out_ = {}
        for j_ in jobs:
            seen_n.append(j_)
            gid = sorted(int(k) for k in json.load(open(os.path.join(rv5n, j_["name"] + ".json"), encoding="utf-8")))
            nfid = [i for i in gid if i <= 6][:1]
            out_[j_["name"]] = json.dumps([{"id": i, "ok": True} for i in gid if i not in nfid]
                                          + [{"id": i, "ok": False, "severity": "hard", "problem": "a game's megalodon",
                                              "fix": "megalodon fossil"} for i in nfid])
        return out_
    H.run_many = fake_many_n
    try:
        resn, outn = run_quiet(R.agents, "p5n")
    finally:
        H.run_many = real_many
    hmn = [r["id"] for r in json.load(open(os.path.join(rv5n, "misses.json"), encoding="utf-8")) if r.get("route") == "hardmiss"]
    gids_n = lambda j_: sorted(int(k) for k in json.load(open(os.path.join(rv5n, j_["name"] + ".json"), encoding="utf-8")))
    nf_ids = lambda j_: [int(x) for x in re.findall(r"\d+", (re.search(r"Shots ([\d, ]+): no camera", j_["prompt"]) or [None, ""])[1])]
    qhn = json.loads(next(l for l in outn.splitlines() if l.startswith("QCHARD")).split(" ", 1)[1])
    ok(hmn and set(hmn) <= set(qhn) and all(str(i) in (resn or {}) for i in hmn)
       and all(nf_ids(j_) == [i for i in gids_n(j_) if i <= 6] for j_ in seen_n) and any(nf_ids(j_) for j_ in seen_n),
       f"gap 32: a hard miss on a megalodon line is routed hardmiss ({hmn}) and still in QCHARD ({qhn}) / QCRESULT - the page's "
       f"re-fetch is its fix; the agents read RULES_NOFILM")

    # ================================================================ 6. auto_qc
    print("6. auto_qc: the member's Claude when logged in, else Gemini")
    LOGS, RP, ROT, SF = [], [], [], []
    real = (J.save, J.stage, J.log, J.run_proc, J.rotate_queries, J.s_fetch, H.available, J.no_footage)
    J.no_footage = lambda j: []                     # (the routing only - p5's shot 10 has no footage: auto_qc's own redo of such
    #                                                 shots, 2026-11-23 channel-test item 7, is tools/no_footage_selftest.py's section 6)
    J.save = lambda j: None
    J.stage = lambda j, *a, **k: None
    J.log = lambda j, m: LOGS.append(m)
    feed = {}

    def fake_proc(j, args, cwd=None, poll=None, interval=3.0, filt=None):
        RP.append(args)
        kind = "agents" if "studio.review" in args else "gemini"
        for l in feed.get(kind, []):
            if filt is None or filt(l):
                LOGS.append(l)
        return 0
    J.run_proc = fake_proc
    J.rotate_queries = lambda j, ids, hard=None: ROT.append((list(ids), hard))
    J.s_fetch = lambda j, redo=None, **k: SF.append(redo)
    try:
        jq = {"id": "x", "slug": "p5", "options": {}}
        H.available = lambda ask=True: True
        feed = {"agents": ["[review] 10 shots reviewed", "QCHARD [3]", 'QCRESULT {"5": "a similar ship", "3": "presenter talking"}'],
                "gemini": ['QCRESULT {"4": "black frame"}']}
        J.auto_qc(jq)
        ok(len(RP) == 1 and RP[0][-4:] == ["-m", "studio.review", "agents", "p5"] and ROT[-1] == ([3, 5], {3}) and SF[-1] == [3, 5],
           f"logged in: the Claude agents check it (no Gemini), the hard miss first, marked hard ({RP[-1][-4:]}, {ROT[-1]})")
        ok(any(l.startswith("[review]") for l in LOGS), "the agents' [review] lines reach the page's log")
        RP.clear(); jq = {"id": "x", "slug": "p5", "options": {}}
        feed = {"agents": ["[agents] no agent answered - no result"], "gemini": ['QCRESULT {"4": "black frame"}']}
        J.auto_qc(jq)
        ok(len(RP) == 2 and "qc_gemini" in RP[1][-1] and ROT[-1] == ([4], None) and any("the Gemini check instead" in l for l in LOGS),
           "the agents gave no result: the Gemini check runs instead (said in the log); every Gemini flag is a clear reject (all hard)")
        RP.clear(); jq = {"id": "x", "slug": "p5", "options": {}}
        H.available = lambda ask=True: False
        J.auto_qc(jq)
        ok(len(RP) == 1 and "qc_gemini" in RP[0][-1] and ROT[-1] == ([4], None), "not logged in: Gemini exactly as before (one run, its QCRESULT), all hard")
        RP.clear(); jq = {"id": "x", "slug": "p5", "options": {}}
        H.available = lambda ask=True: True
        feed = {"agents": ["QCHARD []", 'QCRESULT {"5": "a generic frigate of the Black Sea Fleet", "6": "surface view, personnel out of context"}'],
                "gemini": []}
        J.auto_qc(jq)
        ok(sorted(ROT[-1][0]) == [5, 6] and ROT[-1][1] == set(),
           "the agents' SOFT misses stay soft even when their words hold 'black' / 'face' / 'person' / 'text' inside another word or a name")
        RP.clear(); jq = {"id": "x", "slug": "p5", "options": {}}
        feed = {"agents": ["QCHARD [3]", "QCMISSING [7, 8]", 'QCRESULT {"3": "presenter talking"}'],
                "gemini": ['QCRESULT {"7": "car instead of a ship"}']}
        J.auto_qc(jq)
        ok(len(RP) == 2 and "only=[7, 8]" in RP[1][-1] and ROT[-1] == ([3, 7], {3, 7}),
           f"batches the agents could not check: Gemini looks at just those shots, its flags hard ({ROT[-1]})")
    finally:
        J.save, J.stage, J.log, J.run_proc, J.rotate_queries, J.s_fetch, H.available, J.no_footage = real

    # ================================================================ 7. rotate_queries
    print("7. rotate_queries: the old rephrasing + the persistent avoid + hard marks")
    def old_requery(s, com):                                    # the code app/jobs.py rotate_queries had (2026-10-30)
        SUF = (" official trailer", " clip", " scene", " featurette") if com else (" b-roll", " drone footage", " stock footage 4k", " footage no copyright")
        base = []
        for q in s.get("queries", []):
            q = re.sub(r"\b(b-roll|drone footage|stock footage 4k|footage no copyright|footage|stock video|stock|drone)\b", "", q, flags=re.I)
            q = " ".join(q.split())
            if com:
                q = re.sub(r"\s+(official trailer|featurette|clip|scene)$", "", q, flags=re.I)
            if q and q not in base:
                base.append(q)
        tried = s.get("tried", 0)
        if s.get("kind") in ("image", "screenshot"):
            s["queries"] = (base[1:] + base[:1]) if len(base) > 1 else base
            s["tried"] = tried + 1
            return
        new = [q + SUF[(tried + i) % len(SUF)] for i, q in enumerate(base[:3])] + [q + SUF[(tried + 2) % len(SUF)] for q in base[:2]]
        s["queries"] = new or s.get("queries", [])
        s["tried"] = tried + 1
    cases = [({"kind": "video", "queries": ["Iowa battleship drone footage", "battleship stock video", "Panama canal locks", "x y"]}, False),
             ({"kind": "video", "queries": ["Whitechapel crime scene 1888 b-roll", "paper clip macro"], "tried": 3}, False),
             ({"kind": "video", "queries": ["Doctor Doom origin scene", "Doom official trailer"], "tried": 1}, True),
             ({"kind": "image", "queries": ["USS Iowa", "Iowa class"]}, False), ({"kind": "video", "queries": []}, False)]
    same = True
    for s0, com in cases:
        for _ in range(3):
            a_, b_ = copy.deepcopy(s0), copy.deepcopy(s0)
            R.requery(a_, com); old_requery(b_, com)
            same &= a_ == b_
            s0 = a_
    ok(same, "requery (shared by the page's rotate_queries and review redo) rephrases exactly as the old rotate_queries, round after round")
    d7 = project("p7", [{"id": 1, "kind": "video", "start": 0.0, "queries": ["USS Iowa battleship"]},
                        {"id": 2, "kind": "image", "start": 5.0, "queries": ["USS Iowa"]}],
                 {"1": yt(1, "vidOLDOLD1"), "2": {"platform": "openverse", "file": "media/shot_2.jpg", "kind": "image", "from": 0, "to": 0}}, 10.0)
    J.rotate_queries({"slug": "p7"}, [1, 2], hard={1})
    S7 = {s["id"]: s for s in json.load(open(os.path.join(d7, "plan.json"), encoding="utf-8"))["shots"]}
    ok(S7[1]["avoid"] == ["vidOLDOLD1"] and S7[1]["miss"] == "hard" and S7[2]["miss"] == "soft" and "avoid" not in S7[2]
       and S7[1]["queries"][0] == "USS Iowa battleship b-roll",
       "rotate_queries: the old video avoided for good (no None for a photo), hard / soft marked, the queries rephrased")
    J.rotate_queries({"slug": "p7"}, [1])
    S7 = {s["id"]: s for s in json.load(open(os.path.join(d7, "plan.json"), encoding="utf-8"))["shots"]}
    ok(S7[1]["avoid"] == ["vidOLDOLD1"] and S7[1]["miss"] == "hard", "again: no duplicate in avoid; the page's Replace (hard None) = hard")
    json.dump({"pid": os.getppid(), "what": "footage fetch (studio.fetch)", "started": time.time()}, open(os.path.join(d7, ".fetch.lock"), "w"))
    try:
        err = None
        try:
            J.rotate_queries({"slug": "p7"}, [1])
        except RuntimeError as e:
            err = str(e)
    finally:
        os.remove(os.path.join(d7, ".fetch.lock"))
    ok(err and "ALREADY RUNNING" in err, "a fetch of this project running elsewhere: a RuntimeError the page shows (never a silent SystemExit)")

    # ================================================================ 8. fill
    print("8. fill: a shot keeps its old clip; a long shot split only when both halves get one")
    def fill_project(slug, d1_, pool, clips=None):
        """shot 1 = the target (d1_ s long, its own clip, overlays at 1 s and 8 s), then the pool shots (title, file length)"""
        shots = [{"id": 1, "kind": "video", "start": 0.0, "queries": ["USS Iowa battleship"], "must_show": "the Iowa",
                  "overlays": [{"type": "tag", "at": 1.0, "text": "A"}, {"type": "tag", "at": 8.0, "text": "B"}]}]
        reg = {"1": yt(1, "vidTARGET1", title="some old clip")}
        t_ = d1_
        for k, (title, _l) in enumerate(pool, 2):
            shots.append({"id": k, "kind": "video", "start": t_, "queries": ["x"]})
            reg[str(k)] = dict(yt(k, f"vidPOOL{k:03d}", title=title))
            t_ += 5.0
        d = project(slug, shots, reg, t_ + 5.0, clips={f"media/shot_{k}.mp4": (BASE if l_ >= 14 else SHORT) for k, (_t, l_) in enumerate(pool, 2)})
        return d
    d8 = fill_project("f1", 5.0, [("random city timelapse", 14)])
    _, out = run_quiet(R.fill, "f1", ["1"])
    r8 = json.load(open(os.path.join(d8, "sources.json"), encoding="utf-8"))
    ok(r8["1"]["id"] == "vidTARGET1" and os.path.exists(os.path.join(d8, r8["1"]["file"])) and "shots [1] keep their old clip" in out,
       "no on-topic clip in the pool: the shot KEEPS its old clip (it used to become a card); string ids work")
    d8 = fill_project("f2", 12.0, [("USS Iowa leaves port", 14)])
    _, out = run_quiet(R.fill, "f2", [1])
    p8 = json.load(open(os.path.join(d8, "plan.json"), encoding="utf-8")); r8 = json.load(open(os.path.join(d8, "sources.json"), encoding="utf-8"))
    ok(len(p8["shots"]) == 2 and r8["1"].get("reused_from") == 2, "a long shot with ONE pool clip long enough: one cut over the whole shot, no split")
    d8 = fill_project("f3", 12.0, [("USS Iowa leaves port", 8), ("USS Iowa at sea", 8)])
    _, out = run_quiet(R.fill, "f3", [1])
    p8 = json.load(open(os.path.join(d8, "plan.json"), encoding="utf-8")); r8 = json.load(open(os.path.join(d8, "sources.json"), encoding="utf-8"))
    nw = [s for s in p8["shots"] if s["id"] not in (1, 2, 3)]
    ok(len(nw) == 1 and nw[0]["start"] == 6.0 and [o["text"] for o in p8["shots"][0]["overlays"]] == ["A"]
       and [(o["text"], o["at"]) for o in nw[0]["overlays"]] == [("B", 2.0)] and r8[str(nw[0]["id"])]["reused_from"] != r8["1"]["reused_from"],
       "two clips: the long shot is cut in two, each half its own clip - and the 2nd half KEEPS its overlay (it was lost)")
    es_dirs = {}
    for sl_, es_on_ in (("f3b", True), ("f3c", False)):            # (2026-11-26) one pool, with and without the end screen
        es_dirs[sl_] = fill_project(sl_, 12.0, [("USS Iowa leaves port", 14), ("USS Iowa at sea", 14)])
        if es_on_:
            p8 = json.load(open(os.path.join(es_dirs[sl_], "plan.json"), encoding="utf-8"))
            p8["shots"][0]["template"] = {"type": "gta_ui_endscreen", "on_cut": True}
            json.dump(p8, open(os.path.join(es_dirs[sl_], "plan.json"), "w", encoding="utf-8"))
        run_quiet(R.fill, sl_, [1])
    p8, p8c = (json.load(open(os.path.join(es_dirs[k_], "plan.json"), encoding="utf-8")) for k_ in ("f3b", "f3c"))
    r8 = json.load(open(os.path.join(es_dirs["f3b"], "sources.json"), encoding="utf-8"))
    ok(len(p8["shots"]) == 3 and p8["shots"][0].get("template") == {"type": "gta_ui_endscreen", "on_cut": True}
       and r8["1"].get("reused_from") in (2, 3) and len(p8c["shots"]) == 4,
       "a long shot holding the GTA UI end screen is never cut in two (hf_build draws it on the video's last shot only: cut, the "
       "video ended without one) - one clip over all of it, its end screen kept; the same pool cuts a plain 12 s shot in two")
    d8 = fill_project("f4", 12.0, [("USS Iowa leaves port", 8)])
    _, out = run_quiet(R.fill, "f4", [1])
    p8 = json.load(open(os.path.join(d8, "plan.json"), encoding="utf-8")); r8 = json.load(open(os.path.join(d8, "sources.json"), encoding="utf-8"))
    ok(len(p8["shots"]) == 2 and r8["1"]["id"] == "vidTARGET1" and "reused_from" not in r8["1"],
       "one short clip for a long shot (no 2nd half, too short for the whole): no split, the shot keeps its old clip")
    d8 = fill_project("f5", 5.0, [("USS Iowa leaves port", 14), ("USS Iowa at sea", 14)])
    r8 = json.load(open(os.path.join(d8, "sources.json"), encoding="utf-8")); r8["2"]["kept"] = "2026-10-31 20:00:00"
    json.dump(r8, open(os.path.join(d8, "sources.json"), "w", encoding="utf-8"))
    os.makedirs(os.path.join(d8, "review"), exist_ok=True)
    json.dump([{"id": 3, "ok": False, "severity": "soft", "problem": "a similar ship", "route": "redo"}],
              open(os.path.join(d8, "review", "misses.json"), "w", encoding="utf-8"))
    _, out = run_quiet(R.fill, "f5", [1])
    r8 = json.load(open(os.path.join(d8, "sources.json"), encoding="utf-8"))
    ok(r8["1"]["id"] == "vidTARGET1" and "reused_from" not in r8["1"] and "kept" not in r8["1"],
       "fill never reuses a redo's known miss ('kept') nor a clip still in misses.json: the shot keeps its old clip")
    d8 = fill_project("f5b", 5.0, [("USS Iowa leaves port", 14)])
    p8 = json.load(open(os.path.join(d8, "plan.json"), encoding="utf-8")); p8["shots"][1]["kind"] = "card"   # hardmiss made shot 2 a card
    json.dump(p8, open(os.path.join(d8, "plan.json"), "w", encoding="utf-8"))
    _, out = run_quiet(R.fill, "f5b", [1])
    r8 = json.load(open(os.path.join(d8, "sources.json"), encoding="utf-8"))
    ok("reused_from" not in r8["1"], "a shot that became a card never lends its old (rejected) clip to another shot (GTA test 2026-11-05)")
    d8 = fill_project("f5c", 5.0, [("USS Iowa leaves port", 14), ("USS Iowa at sea", 14)])
    r8 = json.load(open(os.path.join(d8, "sources.json"), encoding="utf-8"))
    r8["3"] = dict(r8["2"], reused_from=2)                          # shot 3 already shows shot 2's clip (an earlier fill)
    json.dump(r8, open(os.path.join(d8, "sources.json"), "w", encoding="utf-8"))
    _, out = run_quiet(R.fill, "f5c", [1])
    r8 = json.load(open(os.path.join(d8, "sources.json"), encoding="utf-8"))
    ok("reused_from" not in r8["1"] and "at most 2 uses" in out,
       "max 2 uses of one clip in ALL: a copy on screen counts (it used to show one window 3 times), copies never join the pool")
    d8 = fill_project("f6", 5.0, [("USS Iowa leaves port", 14), ("USS Iowa at sea", 14)])
    r8 = json.load(open(os.path.join(d8, "sources.json"), encoding="utf-8")); r8["2"]["kept"] = "2026-10-31 20:00:00"
    json.dump(r8, open(os.path.join(d8, "sources.json"), "w", encoding="utf-8"))
    _, out = run_quiet(R.fill, "f6", [1])
    r8 = json.load(open(os.path.join(d8, "sources.json"), encoding="utf-8"))
    ok(r8["1"].get("reused_from") == 3 and "kept" not in r8["1"], "...it takes another on-topic clip, never copying a 'kept' stamp")
    d8 = fill_project("f7", 5.0, [("USS Iowa leaves port", 14)])
    p8 = json.load(open(os.path.join(d8, "plan.json"), encoding="utf-8"))
    p8["shots"][0].update(kind="card", card={"type": "statement", "text": "A card for a hard miss"})
    json.dump(p8, open(os.path.join(d8, "plan.json"), "w", encoding="utf-8"))
    r_before = open(os.path.join(d8, "sources.json"), encoding="utf-8").read()
    _, out = run_quiet(R.fill, "f7", [1])
    p8 = json.load(open(os.path.join(d8, "plan.json"), encoding="utf-8"))
    ok(p8["shots"][0]["kind"] == "card" and open(os.path.join(d8, "sources.json"), encoding="utf-8").read() == r_before
       and "plan cards - left out" in out,
       "a plan card is never refilled with a reused clip (the render doctor refilled 26 cards in test 3): left out, plan + sources untouched")

    # ================================================================ 9. renderdoctor
    print("9. renderdoctor")
    src = open(os.path.join(ROOT, "studio", "renderdoctor.py"), encoding="utf-8").read()
    ok("review.fill(slug, [int(x) for x in ran_out])" in src and "[str(x) for x in ran_out]" not in src,
       "renderdoctor passes int shot ids to review.fill (string ids raised KeyError)")

    # ================================================================ 10. round-2 review fixes (2026-11-01)
    print("10. round-2 fixes: review/ made by the redo, the round recorded, --hard kept, put-back clips, fill chains, fresh scores")
    from types import SimpleNamespace
    from studio import fetch as F
    real_run10 = R.subprocess.run

    def fake_fetch(slug, change, rc=0):
        """a fake `studio.fetch <slug> <ids>`: the shots in change get a new YouTube clip; rc = its exit code"""
        def run_(args, *aa, **kk):
            d_ = os.path.join(TMP, "projects", slug)
            reg_ = json.load(open(os.path.join(d_, "sources.json"), encoding="utf-8"))
            for i in change:
                reg_[str(i)] = yt(i, f"vidNEW{i:05d}")
            json.dump(reg_, open(os.path.join(d_, "sources.json"), "w", encoding="utf-8"))
            return subprocess.CompletedProcess(args, rc)
        return run_

    def redo_with(run_, *a, **k):
        """redo with a fake fetch -> (its targets, its output, the SystemExit message or None)"""
        R.subprocess.run = run_
        try:
            try:
                r_, out_ = run_quiet(R.redo, *a, **k)
                return r_, out_, None
            except SystemExit as e_:
                return None, "", str(e_)
        finally:
            R.subprocess.run = real_run10

    def answer(rv_, miss):
        """the fake review agents: every shot of every batch passes, except the ids in miss (soft misses)"""
        for f_ in glob.glob(os.path.join(rv_, "b*.prompt.md")):
            name = os.path.basename(f_)[:-len(".prompt.md")]
            gid = sorted(int(k) for k in json.load(open(os.path.join(rv_, name + ".json"), encoding="utf-8")))
            json.dump([{"id": i, "ok": i not in miss, "severity": "soft", "problem": "a similar ship" if i in miss else "",
                        "fix": "", "queries": ["USS Iowa"]} for i in gid], open(os.path.join(rv_, name + ".result.json"), "w", encoding="utf-8"))

    # #4 + #14: a redo right after `review sheets` (the make-video skill's process step 4) - no review/ yet
    d10 = project("r4", shots12(), reg12(), 60.0)
    ok(not os.path.exists(os.path.join(d10, "review")), "(setup) a project that never had a TEAM REVIEW: no review/ folder")
    t10, _o, e10 = redo_with(fake_fetch("r4", [2, 3]), "r4", [2, 3], hard=True)
    ok(e10 is None and t10 == [2, 3] and json.load(open(os.path.join(d10, "review", "redone.json"), encoding="utf-8"))["ids"] == [2, 3],
       "a redo with no review/ folder yet: no crash after the fetch - review/redone.json is written")
    _t, _o, e14 = redo_with(fake_fetch("r4", [4], rc=1), "r4", [4, 5], hard=True)
    ok(e14 and "redo r4 5 --hard`" in e14, f"a fetch that stops: the rerun hint keeps --hard for the shots not done ({(e14 or '')[-150:]})")
    ok(json.load(open(os.path.join(d10, "review", "redone.json"), encoding="utf-8"))["ids"] == [2, 3, 4],
       "a 2nd redo in the same round adds its shots to the round's redone ones (the first run's are kept)")

    # #8: the round is recorded - a redo that ran twice, a 2nd look that covers a rushes shot too
    d8b = project("r8", shots12(), reg12(), 60.0)
    rv8 = os.path.join(d8b, "review")
    run_quiet(R.split, "r8", quiet=True)
    sp8 = json.load(open(os.path.join(rv8, "split.json"), encoding="utf-8"))
    ok(sp8["ids"] is None and sp8["full_at"] == sp8["at"], "a full look starts the round: split.json full_at = its own time")
    answer(rv8, {1, 2, 3})
    bad8, out8 = run_quiet(R.merge, "r8")
    ok({1, 2, 3} <= {r["id"] for r in bad8} and "python -m studio.review redo r8" in out8, "(setup) round 1: misses 1, 2, 3 -> the redo is offered")
    _t, _o, e8 = redo_with(fake_fetch("r8", [1], rc=1), "r8", [1, 2, 3])
    ok(e8 and "redo r8 2,3`" in e8, "(setup) the fetch stops after shot 1: the rerun names 2,3")
    redo_with(fake_fetch("r8", [2, 3]), "r8", [2, 3])
    ok(json.load(open(os.path.join(rv8, "redone.json"), encoding="utf-8"))["ids"] == [1, 2, 3],
       "the rerun's redone.json keeps the stopped run's shot 1 (both runs are this round's redo)")
    time.sleep(0.02)
    run_quiet(R.split, "r8", [1, 2, 3, 11], quiet=True)              # the 2nd look: the redone shots + a hand-cut (rushes) one
    sp8b = json.load(open(os.path.join(rv8, "split.json"), encoding="utf-8"))
    ok(sp8b["ids"] == [1, 2, 3, 11] and sp8b["full_at"] == sp8["full_at"], "a look at some shots keeps the round's full_at")
    answer(rv8, {2})
    bad8, out8 = run_quiet(R.merge, "r8")
    ok("2nd look done: 1 still weak" in out8 and "python -m studio.review redo" not in out8 and bad8 and bad8[0].get("round") == 2,
       "a 2nd look after a redo that ran twice, a rushes shot in it too: round 2 (the stop rule) - no 3rd redo offered")
    hm8 = [x for x in out8.splitlines() if "python -m studio.review hardmiss r8" in x]
    ok(hm8 and "(10)" in hm8[0] and out8.strip().splitlines()[-1] == hm8[0],
       "...its last line names `review hardmiss r8` for the shot with no footage (10) - the soft miss keeps its clip (gap 24)")
    time.sleep(0.02)
    run_quiet(R.split, "r8", quiet=True)                             # a NEW full look later = a new round
    answer(rv8, set())
    run_quiet(R.merge, "r8")
    time.sleep(0.02)
    run_quiet(R.split, "r8", [5], quiet=True)
    answer(rv8, {5})
    _b, out8 = run_quiet(R.merge, "r8")
    ok("2nd look done" not in out8 and "python -m studio.review redo r8" in out8 and "hardmiss" not in out8,
       "after a new full look, a look at some shots with no redo since is not a 2nd look (the redo is offered - no hardmiss yet)")

    # #15 (review side): a judged clip that is due back, a fill shot that only got its own copy - neither is 'changed'
    d15 = project("r15", shots12(), reg12(), 60.0)
    run_quiet(R.split, "r15", quiet=True)
    answer(os.path.join(d15, "review"), {4, 6})
    run_quiet(R.merge, "r15")
    shutil.copy(SHORT, os.path.join(d15, "media", "shot_4.mp4"))    # a refused try of a stopped redo overwrote shot 4's file...
    open(os.path.join(d15, "media", "shot_4.prev.json"), "w").write("{}")   # ...its copy waits for the next fetch
    reg15 = json.load(open(os.path.join(d15, "sources.json"), encoding="utf-8"))
    shutil.copy2(os.path.join(d15, reg15["6"]["file"]), os.path.join(d15, "media", "shot_6_own.mp4"))   # (a redo's own copy: same time)
    reg15["6"] = dict(reg15["6"], file="media/shot_6_own.mp4")
    json.dump(reg15, open(os.path.join(d15, "sources.json"), "w", encoding="utf-8"))
    t15, out15 = run_quiet(R.redo, "r15", None, fetch=False)
    ok(4 in t15 and 6 in t15 and "hold another clip" not in out15,
       "a shot whose judged clip is due back (a .prev.json waiting) and a fill shot that only got its own copy are redone - not 'changed'")
    os.remove(os.path.join(d15, "media", "shot_4.prev.json"))
    t15b, out15b = run_quiet(R.redo, "r15", None, fetch=False)
    ok(4 not in t15b and "shots 4 hold another clip" in out15b and 6 in t15b,
       "...a shot whose file really changed (no copy waiting) is 'changed since the review' (its 2nd look first)")

    # #16 + #15 (fetch side): fill chains get their own copies under free names; a stopped redo's clip goes back stat-identical
    d16 = os.path.join(TMP, "projects", "r16")
    os.makedirs(os.path.join(d16, "media"), exist_ok=True)
    reg16 = {"5": yt(5, "vid555555"), "7": dict(yt(7, "vid555555"), file="media/shot_5.mp4", reused_from=5),
             "9": dict(yt(9, "vid777777"), file="media/shot_7.mp4", reused_from=7)}      # fills: 7 <- 5, 9 <- 7 (7's old clip)
    plan16 = {"shots": [{"id": i, "kind": "video", "start": i * 5.0, "must_show": "x", "queries": ["USS Iowa"]} for i in (5, 7, 9)]}
    rb = lambda rel: open(os.path.join(d16, rel), "rb").read()

    def setup16():
        for f_ in glob.glob(os.path.join(d16, "media", "*")):
            os.remove(f_)
        for n_, b_ in (("shot_5.mp4", b"CLIP-FIVE"), ("shot_7.mp4", b"CLIP-SEVEN"), ("shot_9.mp4", b"OLD-NINE-UNUSED")):
            open(os.path.join(d16, "media", n_), "wb").write(b_)
        return SimpleNamespace(root=d16, media=os.path.join(d16, "media"), reg=copy.deepcopy(reg16), plan=copy.deepcopy(plan16),
                               reg_path=os.path.join(d16, "sources.json"), prev={})
    c16 = setup16()
    run_quiet(F._redo_keep, c16, [5])
    ok(rb("media/shot_7.mp4") == b"CLIP-SEVEN" and c16.reg["9"]["file"] == "media/shot_7.mp4"
       and c16.reg["7"]["file"] == "media/shot_7_own.mp4" and rb("media/shot_7_own.mp4") == b"CLIP-FIVE"
       and json.load(open(os.path.join(d16, "sources.json"), encoding="utf-8"))["7"]["file"] == "media/shot_7_own.mp4",
       "a redo of 5 (9 plays 7's file, 7 plays 5's): 7 gets its own copy under a name nobody plays - shot 9's clip is never overwritten")
    c16 = setup16()
    run_quiet(F._redo_keep, c16, [7])
    ok(c16.reg["9"]["file"] == "media/shot_9.mp4" and rb("media/shot_9.mp4") == b"CLIP-SEVEN" and c16.reg["5"]["file"] == "media/shot_5.mp4"
       and c16.reg["7"]["file"] == "media/shot_5.mp4",
       "a redo of 7 (its tries write media/shot_7.*): shot 9, which plays that file, gets its own copy first; shot 5 is left as it is")
    c16 = setup16()
    m5 = os.path.join(d16, "media", "shot_5.mp4")
    sig0 = [os.stat(m5).st_size, os.stat(m5).st_mtime_ns]
    run_quiet(F._redo_keep, c16, [5])
    keep5 = os.path.join(d16, "media", "shot_5.prev.mp4")
    ok(os.path.isfile(keep5) and os.stat(keep5).st_mtime_ns == sig0[1], "the redo's copy keeps the clip's own time (copy2)")
    time.sleep(0.05)
    open(m5, "wb").write(b"A-REFUSED-TRY")                           # a refused try overwrote it, then the run stopped
    c16.prev = {}                                                    # (_stopped: no worker is left)
    run_quiet(F._prev_back, c16)
    ok(rb("media/shot_5.mp4") == b"CLIP-FIVE" and [os.stat(m5).st_size, os.stat(m5).st_mtime_ns] == sig0 and not os.path.exists(keep5),
       "a stopped redo's old clip goes back stat-identical (bytes, size and time) - its review row still matches it")

    # #17: the old clip is scored for THIS shot's words (a fill clip's stored match was scored for another shot's)
    keep7 = os.path.join(d16, "media", "shot_7.prev.mp4")
    open(keep7, "wb").write(b"x")
    SCORE["shot_7.prev.mp4"] = 0.001
    old7 = dict(yt(7, "vid555555"), match=0.04, reused_from=5)
    sh7 = {"id": 7, "kind": "video", "must_show": "the Iowa at sea", "queries": ["USS Iowa at sea"]}
    ok(abs(F._old_match((old7, keep7, None), sh7) - 0.001) < 1e-9 and F._old_beats((old7, keep7, None), False, 0.008, sh7) is False,
       "a fill clip's borrowed match (0.04, scored for shot 5's words) is not trusted: its copy scores 0.001 for this shot - a weak "
       "clip at 0.008 replaces it")
    ok(F._old_match((old7, "", None), sh7) == 0.04, "...the stored match only when there is no copy to score")

    # ================================================================ 11. a cut-off picture (2026-11-22 handoff item 1, bug mwq3d8sq)
    print("11. a cut-off picture: the fetch writes its pictures whole; split / lines / merge survive one and never pass it")
    import numpy as np
    from PIL import ImageFile

    def jpg(seed, w=640, h=360, **kw):
        b_ = io.BytesIO()
        Image.fromarray(np.random.default_rng(seed).integers(0, 256, (h, w, 3), dtype=np.uint8)).save(b_, "JPEG", quality=90, **kw)
        return b_.getvalue()
    PHOTO, OLD, PROG = jpg(11), jpg(12), jpg(11, progressive=True)    # (PROG: the same photo, progressive - common on the web)

    def whole(p):
        try:
            with Image.open(p) as im_:
                im_.load()                                           # (strict: a cut-off file raises)
            return True
        except Exception:                                            # noqa: BLE001
            return False

    # 11a. the fetch: a run stopped mid-write (KeyboardInterrupt, as the member's stop - a killed run never even gets that far) leaves
    # the shot's old picture, never half of the new one under its name (before: open(dest, "wb").write / .save(dest) wrote in place)
    d11 = os.path.join(TMP, "projects", "pcut")
    med = os.path.join(d11, "media")
    os.makedirs(os.path.join(d11, "pool_photos"), exist_ok=True)
    os.makedirs(med, exist_ok=True)
    open(os.path.join(d11, "pool_photos", "p01.jpg"), "wb").write(PHOTO)
    dest = os.path.join(med, "shot_9.jpg")

    class _Resp:
        def __init__(self, js=None, content=b""):
            self.status_code, self.content, self.headers, self._js = 200, content, {"content-type": "image/jpeg"}, js

        def json(self):
            return self._js
    api = {"query": {"pages": {"1": {"title": "File:Strait of Hormuz tanker.jpg", "imageinfo": [{
        "thumburl": "https://upload.example.org/hormuz.jpg", "width": 2560, "height": 1440,
        "descriptionurl": "https://commons.example.org/wiki/File:Hormuz.jpg", "extmetadata": {}}]}}}}
    ovr = {"results": [{"license": "by", "width": 2560, "title": "Strait of Hormuz tanker", "tags": [{"name": "hormuz"}],
                        "url": "https://live.example.org/hormuz.jpg", "foreign_landing_url": "https://flickr.example.org/p/1"}]}
    bing = '<a m="%s"></a>' % json.dumps({"murl": "https://cdn.example.org/hormuz.jpg", "t": "Strait of Hormuz tanker",
                                           "purl": "https://news.example.org/hormuz"}).replace('"', "&quot;")

    class _Pool:
        dir = os.path.join(d11, "pool_photos")
        photos = [{"file": "p01.jpg", "title": "File:Strait of Hormuz.jpg", "url": "https://commons.example.org/p01"}]

        def pick(self, si, texts, floor, **kw):
            return self.photos[0], 0.5

        def give_back(self, si, f):
            pass
    sh9 = {"id": 9, "kind": "image", "start": 0.0, "must_show": "the Strait of Hormuz", "queries": ["Strait of Hormuz tanker"]}
    cx11 = SimpleNamespace(pool=_Pool(), plan={"subject": "Strait of Hormuz", "shots": [sh9]}, subj_word="hormuz", media=med, com=False)
    line11 = "the Strait of Hormuz"
    writers = [("wiki_image (Commons)", lambda: F.wiki_image("Strait of Hormuz tanker", dest, line=line11), True),
               ("openverse_image", lambda: F.openverse_image("Strait of Hormuz tanker", dest, line=line11), True),
               ("web_image", lambda: F.web_image("Strait of Hormuz tanker", dest, subject="hormuz", min_w=600, line=line11), False),
               ("the subject photo pool", lambda: F._pool_pick(cx11, 0, 9, sh9, lambda m_: None), False)]

    def cut_open(path, mode="r", *a, **k):
        fh_ = open(path, mode, *a, **k)
        if "w" not in mode or "b" not in mode:
            return fh_

        class _Cut:
            def write(self, b_):
                fh_.write(b_[:len(b_) // 2]); fh_.close()
                raise KeyboardInterrupt("the run was stopped mid-write")

            def __enter__(self):
                return self

            def __exit__(self, *e_):
                fh_.close()
        return _Cut()
    real_save = Image.Image.save

    def cut_save(im_, fp, format=None, **kw):
        b_ = io.BytesIO()
        real_save(im_, b_, format or "JPEG", **kw)
        with open(fp, "wb") as fh_:
            fh_.write(b_.getvalue()[:len(b_.getvalue()) // 2])
        raise KeyboardInterrupt("the run was stopped mid-save")
    keep11 = (F.requests.get, F._bing, os.environ.pop("YTA_WEB_VIA_PROXY", None))
    F.requests.get = lambda url, params=None, headers=None, timeout=None, **kw: (
        _Resp(js=api) if "api.php" in url else _Resp(js=ovr) if "openverse" in url else _Resp(content=PHOTO))
    F._bing = lambda q: bing
    F._OV["until"] = 0
    try:
        for name, call, raw in writers:
            open(dest, "wb").write(OLD)
            F.open, Image.Image.save = cut_open, cut_save
            try:
                call()
                stop = False
            except KeyboardInterrupt:
                stop = True
            finally:
                Image.Image.save = real_save
                del F.open
            ok(stop and open(dest, "rb").read() == OLD and not glob.glob(os.path.join(med, "*.tmp")),
               f"{name} stopped mid-write: the shot keeps its old whole picture, no temp file left (before: half of the new "
               f"picture under its name - the cut-off JPEG review split crashed on)")
            got = call()
            ok(got and whole(dest) and (open(dest, "rb").read() == PHOTO if raw else open(dest, "rb").read() != OLD),
               f"{name}: its picture written whole under the shot's name")
    finally:
        F.requests.get, F._bing = keep11[0], keep11[1]
        if keep11[2] is not None:
            os.environ["YTA_WEB_VIA_PROXY"] = keep11[2]

    # 11b. the review: the member's run had such files (fetched before 11a) - split crashed on them ("OSError: image file is
    # truncated", "Truncated File Read"). Shots: 1 a clip, 2 a photo cut at 60 %, 3 one cut inside its header, 4 one whose end
    # marker alone is missing (every row of it decodes), 5 a whole one, 6 a PROGRESSIVE one cut at 30 % (the split's review: read as
    # far as it goes, its first pass fills the whole frame - no flat row at its bottom, normal on a sheet tile, so it was passed)
    sh11 = [{"id": i, "kind": "video" if i == 1 else "image", "start": (i - 1) * 4.0, "must_show": f"the Strait of Hormuz, line {i}",
             "queries": ["Strait of Hormuz tanker"]} for i in range(1, 7)]
    rg11 = {"1": yt(1, "vidHORMUZ01", title="Strait of Hormuz tankers", match=0.3)}
    for i in range(2, 7):
        rg11[str(i)] = {"platform": "wikimedia", "title": f"File:Strait of Hormuz {i}.jpg", "url": f"https://commons.example.org/{i}.jpg",
                        "file": f"media/shot_{i}.jpg", "from": 0, "to": 0, "kind": "image", "query": "Strait of Hormuz", "match": 0.3}
    d11 = project("pcut", sh11, rg11, 24.0, subject="Strait of Hormuz")
    rv11 = os.path.join(d11, "review")
    for i, data in {2: PHOTO[:int(len(PHOTO) * 0.6)], 3: PHOTO[:200], 4: PHOTO[:-2], 5: PHOTO, 6: PROG[:int(len(PROG) * 0.3)]}.items():
        open(os.path.join(d11, "media", f"shot_{i}.jpg"), "wb").write(data)
    try:
        made11, out11 = run_quiet(R.split, "pcut")
        crash = None
    except Exception as e:                                           # noqa: BLE001
        made11, out11, crash = [], "", f"{type(e).__name__}: {e}"
    ok(crash is None and made11, f"split survives cut-off / broken pictures ({crash or 'no crash'})")
    in11 = set()
    for name, _n in made11:
        in11 |= {int(k) for k in json.load(open(os.path.join(rv11, name + ".json"), encoding="utf-8"))}
    ok(json.load(open(os.path.join(rv11, "unread.json"), encoding="utf-8")) == [2, 3, 6] and in11 == {1, 2, 3, 4, 5, 6}
       and f"{R.UNREAD} - the file is cut off or broken: a hard miss whatever its reviewer says (merge adds them): 2,3,6" in out11,
       "the 60 % one, the header-cut one and the progressive one are listed (review/unread.json, said) and stay on their batches' "
       "sheets; the one missing only its end marker is a picture like any other")

    def tiles(path_, q):                                             # a sheet row's 3 tiles: (red pixels, share of bright ones)
        a_ = np.asarray(Image.open(path_).convert("RGB")).astype(int)[q * (R.LINE_TH + 6) + 30:q * (R.LINE_TH + 6) + R.LINE_TH,
                                                                         0:3 * R.LINE_TW]
        return int(((a_[..., 0] > 180) & (a_[..., 1] < 150) & (a_[..., 2] < 150)).sum()), float((a_.max(axis=2) > 60).mean())
    at11 = {int(k): (name, q) for name, _n in made11                  # (a batch's rows: its json's order, likely misses first)
            for q, k in enumerate(json.load(open(os.path.join(rv11, name + ".json"), encoding="utf-8")))}
    tl11 = {i: tiles(os.path.join(rv11, f"{at11[i][0]}_1.jpg"), at11[i][1]) for i in sorted(at11)}
    ok(all(tl11[i][0] > 100 and tl11[i][1] < 0.1 for i in (2, 3, 6)) and all(tl11[i][1] > 0.5 for i in (1, 4, 5)),
       f"the reviewers' own sheets: rows 2, 3 and 6 (the progressive one: before, a picture that looks whole on a tile) show no "
       f"picture and say '{R.UNREAD}' in red; the clip and the other two pictures are drawn ({tl11})")
    ok(R._picture(os.path.join(d11, "media", "shot_4.jpg")).size == (640, 360) and not whole(os.path.join(d11, "media", "shot_4.jpg"))
       and R._picture(os.path.join(d11, "media", "shot_2.jpg")) is None and R._picture(os.path.join(d11, "media", "shot_3.jpg")) is None
       and ImageFile.LOAD_TRUNCATED_IMAGES is False,
       "_picture: a file missing only its end marker is read as far as it goes (LOAD_TRUNCATED_IMAGES: all of it), one that lost 40 % "
       "of its rows or its header is None - and PIL's switch is back off afterwards")
    # the split's review: a cut-off PROGRESSIVE JPEG was kept however much it lost (cut at 15-95 %: blocky to blurry at full size) -
    # what it lost has no measure, so it is None wherever it is cut, even when only its end marker is missing; whole, it is read
    pj11, prog11 = os.path.join(TMP, "prog.jpg"), {}
    for cut_ in (0.2, 0.5, None):
        open(pj11, "wb").write(PROG[:-2] if cut_ is None else PROG[:int(len(PROG) * cut_)])
        prog11[cut_] = R._picture(pj11)
    open(pj11, "wb").write(PROG)
    ok(Image.open(io.BytesIO(PROG)).info.get("progressive") and all(v is None for v in prog11.values())
       and R._picture(pj11).size == (640, 360) and ImageFile.LOAD_TRUNCATED_IMAGES is False,
       "_picture: a progressive JPEG cut at 20 % or 50 %, or missing only its end marker, is None (before: kept every time - its first "
       "pass covers the whole frame, no flat row at its bottom); a whole one is read")
    mb_ = io.BytesIO()                                               # an MPO: a phone's JPEG with a 2nd picture inside
    Image.open(io.BytesIO(PHOTO)).save(mb_, "MPO", save_all=True, append_images=[Image.new("RGB", (160, 90), (40, 80, 160))])
    open(pj11, "wb").write(mb_.getvalue()[:mb_.getvalue().index(b"\xff\xd9\xff\xd8")])   # (from its main picture's end marker on: gone)
    ok(Image.open(io.BytesIO(mb_.getvalue())).format == "MPO" and not whole(pj11) and R._picture(pj11).size == (640, 360),
       "...an MPO whose main picture lost only its end marker is read like any baseline JPEG (every row of it decodes)")
    # ...and so is every other picture not stored top to bottom in one pass, cut at 40 % (each kept before: black holes or a black top,
    # no flat row at its bottom) - an interlaced PNG (PIL writes none: its 7 passes by hand), a GIF (PIL writes them interlaced), a BMP
    # (rows stored bottom-up); whole, each is read
    import struct, zlib
    a11 = np.asarray(Image.open(io.BytesIO(PHOTO)).convert("RGB"))
    adam7 = b"".join(b"\0" + r_.tobytes() for x0, y0, dx, dy in ((0, 0, 8, 8), (4, 0, 8, 8), (0, 4, 4, 8), (2, 0, 4, 4), (0, 2, 2, 4),
                                                                  (1, 0, 2, 2), (0, 1, 1, 2)) for r_ in a11[y0::dy, x0::dx])

    def chunk(t_, d_):
        return struct.pack(">I", len(d_)) + t_ + d_ + struct.pack(">I", zlib.crc32(t_ + d_))
    pics11 = {"interlaced PNG": b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", 640, 360, 8, 2, 0, 0, 1))
              + chunk(b"IDAT", zlib.compress(adam7)) + chunk(b"IEND", b"")}
    for fmt_ in ("GIF", "BMP"):
        b_ = io.BytesIO()
        Image.fromarray(a11).save(b_, fmt_)
        pics11[fmt_] = b_.getvalue()
    got11 = {}
    for nm_, dt_ in pics11.items():
        p_ = os.path.join(TMP, "pass_" + nm_.replace(" ", "_"))
        open(p_, "wb").write(dt_)
        w_ = R._picture(p_) is not None
        open(p_, "wb").write(dt_[:int(len(dt_) * 0.4)])
        got11[nm_] = (w_, R._picture(p_) is None)
    ok(Image.open(io.BytesIO(pics11["interlaced PNG"])).info.get("interlace") == 1
       and np.array_equal(np.asarray(Image.open(io.BytesIO(pics11["interlaced PNG"])).convert("RGB")), a11)
       and all(w_ and c_ for w_, c_ in got11.values()) and ImageFile.LOAD_TRUNCATED_IMAGES is False,
       f"_picture: an interlaced PNG, a GIF and a BMP cut at 40 % are None too; whole, each is read ((whole read, cut None): {got11})")
    png = io.BytesIO()
    Image.open(io.BytesIO(PHOTO)).save(png, "PNG")
    open(os.path.join(TMP, "cut.png"), "wb").write(png.getvalue()[:len(png.getvalue()) // 2])
    ok(R._picture(os.path.join(TMP, "cut.png")) is None, "...a website card's PNG cut in half too")
    # every agent says ok, even on the three pictures nobody could judge: they are hard misses all the same, routed to the redo
    for name, _n in made11:
        json.dump([{"id": int(k), "ok": True} for k in json.load(open(os.path.join(rv11, name + ".json"), encoding="utf-8"))],
                  open(os.path.join(rv11, name + ".result.json"), "w", encoding="utf-8"))
    bad11, mo11 = run_quiet(R.merge, "pcut")
    b11 = {r["id"]: r for r in bad11}
    ok(sorted(b11) == [2, 3, 6] and all(b11[i]["severity"] == "hard" and b11[i]["problem"] == R.UNREAD and b11[i]["route"] == "redo"
                                        and isinstance(b11[i].get("seen"), list) for i in (2, 3, 6)) and "NOT DONE" not in mo11,
       f"merge: all three are hard misses '{R.UNREAD}' (redo; the file they had in 'seen') whatever their reviewer said - the "
       f"progressive one too (before: passed, it looks normal on its sheet tile) - never a silent pass ({sorted(b11)})")
    for name, _n in made11:
        json.dump([{"id": int(k), "ok": True} for k in json.load(open(os.path.join(rv11, name + ".json"), encoding="utf-8"))
                   if int(k) not in (2, 3, 6)], open(os.path.join(rv11, name + ".result.json"), "w", encoding="utf-8"))
    bad11, mo11 = run_quiet(R.merge, "pcut")
    ok(sorted(r["id"] for r in bad11) == [2, 3, 6] and "NOT DONE" not in mo11,
       "...and a batch whose agent wrote no row for them is still done (no picture to judge)")
    for name, _n in made11:
        json.dump([{"id": int(k), "ok": True} for k in json.load(open(os.path.join(rv11, name + ".json"), encoding="utf-8"))],
                  open(os.path.join(rv11, name + ".result.json"), "w", encoding="utf-8"))
    open(os.path.join(d11, "media", "shot_2.jpg"), "wb").write(PHOTO)    # (shots 2 and 6 fetched again since: whole)
    open(os.path.join(d11, "media", "shot_6.jpg"), "wb").write(PROG)
    bad11, mo11 = run_quiet(R.merge, "pcut")
    ok([r["id"] for r in bad11] == [3], "a picture fetched again whole since the split - a progressive one too - is judged by its "
                                        "reviewer again (only 3 left)")
    pp11 = os.path.join(d11, "plan.json")
    raw11p = open(pp11, "rb").read()
    a11 = {s_["id"]: list(s_.get("avoid_photos") or []) for s_ in json.loads(raw11p.decode("utf-8"))["shots"]}
    try:
        run_quiet(R.redo, "pcut", [3], fetch=False)
        s3_ = next(s_ for s_ in json.load(open(pp11, encoding="utf-8"))["shots"] if s_["id"] == 3)
    finally:
        open(pp11, "wb").write(raw11p)                                 # (the checks below read the plan as it was)
    ok(list(s3_.get("avoid_photos") or []) == a11.get(3, []) and not s3_.get("avoid") and not s3_.get("avoid_lib")
       and R._unread(s3_.get("miss_why")) and R._unread({"problem": R.UNREAD}) and not R._unread({"problem": "a wrong picture"}),
       "the redo of an UNREAD picture (its FILE cut off): never avoided - not its photo, video or library row - and its miss_why "
       "says UNREAD, so the redo's own check takes the same picture back, whole (the War Tech review)")
    from studio import fetch as F11
    cl11 = F11.Claims({"3": {"kind": "image", "url": "https://x.org/p3.jpg", "file": "media/shot_3.jpg"},
                       "5": {"kind": "image", "url": "https://x.org/p5.jpg", "file": "media/shot_5.jpg"}}, {"3": 0.0, "5": 9.0})
    cl11.own(3, "https://x.org/p3.jpg", None)
    ok(not cl11.photo("https://x.org/p3.jpg", os.path.join("m", "shot_5.jpg"))
       and "https://x.org/p3.jpg" in cl11.photo_snapshot(os.path.join("m", "shot_5.jpg"))
       and "https://x.org/p3.jpg" not in cl11.photo_snapshot(os.path.join("m", "shot_3.jpg"))
       and cl11.photo("https://x.org/p3.jpg", os.path.join("m", "shot_3.jpg"))
       and not cl11.photo("https://x.org/p5.jpg", os.path.join("m", "shot_3.jpg")),
       "an UNREAD target's own picture: only ITS shot may take it back - every other shot still finds it taken, its other "
       "claims untouched (War Tech round 3)")
    open(os.path.join(d11, "media", "shot_2.jpg"), "wb").write(PHOTO[:int(len(PHOTO) * 0.6)])
    open(os.path.join(d11, "media", "shot_6.jpg"), "wb").write(PROG[:int(len(PROG) * 0.3)])
    # the console's line check (`review lines`): the same rows, the same words in their cells, said in its hint
    _, lo11 = run_quiet(R.lines, "pcut")
    cells = [tiles(os.path.join(d11, "lines_1.jpg"), q) for q in range(6)]
    ok(all(c_[0] > 100 and c_[1] < 0.1 for c_ in (cells[1], cells[2], cells[5]))
       and all(c_[1] > 0.5 for c_ in (cells[0], cells[3], cells[4]))
       and f"{R.UNREAD} (3: the file is cut off or broken - replace it like a miss): 2, 3, 6" in lo11,
       f"review lines: rows 2, 3 and 6 (the progressive one) show no picture and say '{R.UNREAD}' in red, the clip and the other two "
       f"pictures are drawn; its hint names them ({[(c_[0], round(c_[1], 2)) for c_ in cells]})")
    fr11 = sorted(glob.glob(os.path.join(d11, "_lines_tmp", "1_0_*.jpg")))
    raw11 = open(fr11[0], "rb").read()
    open(fr11[0], "wb").write(raw11[:len(raw11) // 2])                # (a line-check frame a stopped run cut off: cached, newer)
    try:
        run_quiet(R.lines, "pcut")
        crash = None
    except Exception as e:                                           # noqa: BLE001
        crash = f"{type(e).__name__}: {e}"
    gone11 = not os.path.exists(fr11[0])
    run_quiet(R.lines, "pcut")
    ok(crash is None and gone11 and whole(fr11[0]),
       f"a cut-off line-check frame in the cache: no crash ({crash or 'none'}), the file dropped and grabbed again at the next look")
    ok(ImageFile.LOAD_TRUNCATED_IMAGES is False, "PIL's LOAD_TRUNCATED_IMAGES is off after every look (never left on for the process)")

    # ================================================================ 12. the stop rule in code + one reviewer per 40 shots
    # (2026-11-28, the token savers item 4 = the audit's S8 + S9: a member's 16-min video ran 3-4 review rounds where the stop rule
    # allows one round + its 2nd look; Full gave a 6-shot 2nd look two agents)
    print("12. the stop rule in code (a 3rd full split refused unless the member asks: --new-round) + one reviewer per 40 shots")
    d12 = project("p12", shots12(), reg12(), 60.0)
    rv12 = os.path.join(d12, "review")
    m12, o12 = run_quiet(R.split, "p12")
    ok(m12 and len(m12) == 1 and m12[0][1] == 10 and "ONE message with 1 Agent calls" in o12,
       f"S9: a small round (10 shots with footage) on Full = ONE batch, one reviewer ({m12}) - it took 2 at least before")
    json.dump({"ids": [1, 2, 3], "at": time.time()}, open(os.path.join(rv12, "redone.json"), "w", encoding="utf-8"))
    time.sleep(0.02)
    m12b, _ = run_quiet(R.split, "p12", [1, 2, 3])
    ok(m12b and len(m12b) == 1 and m12b[0][1] == 3 and len(R.full_rounds("p12")) == 1,
       f"S9: Full's 2nd look of 3 shots = ONE batch ({m12b}); a look at some shots is never counted as a full round")
    time.sleep(0.02)
    m12c, o12c = run_quiet(R.split, "p12")
    ok(m12c and "not started" not in o12c and len(R.full_rounds("p12")) == 2, "the 2nd full split of the same plan runs (2 full rounds)")
    # (2026-12-02 review) a full look is counted when its batches are DEALT, not when they are judged: two full deals whose
    # reviewers never answered (a usage limit, a restart during their turn - no b<N>.result.json), then a 3rd split, were refused
    # with "what is still weak goes in the final report" - and no shot had been judged. The ONE line now reads what the last deal
    # left: its agents then merge, or the merge alone - never the final report there, and never a new round
    keep12 = {f_: os.path.getmtime(os.path.join(rv12, f_)) for f_ in os.listdir(rv12)}
    m12n, o12n = run_quiet(R.split, "p12")
    ok(m12n is None and len(o12n.strip().splitlines()) == 1 and "not started - this plan had 2 full review rounds already" in o12n
       and "its last batches are not all judged - b1 (no result file) (" in o12n and "it is no new one" in o12n
       and "the final report" not in o12n
       and 'run them now (subagent_type "review-batch": "read projects/p12/review/<bN>.prompt.md and follow it"), then python -m '
           'studio.review merge p12 - ' in o12n and "--new-round" not in o12n
       and {f_: os.path.getmtime(os.path.join(rv12, f_)) for f_ in os.listdir(rv12)} == keep12,
       "two full deals NO reviewer answered, then a 3rd full split: refused, and its ONE line names the batch still to judge and "
       "the step that finishes that round (its agent, then merge) - not the final report; nothing touched")
    mp12, rp12 = os.path.join(rv12, "misses.json"), os.path.join(rv12, "b1.result.json")
    ids12 = [int(i_) for i_ in json.load(open(os.path.join(rv12, "b1.json"), encoding="utf-8"))]
    open(rp12, "w", encoding="utf-8").write('[{"id": 1, "ok": true},')   # (a reviewer cut off while it wrote: merge's "bad json")
    m12q, o12q = run_quiet(R.split, "p12")
    json.dump([{"id": i_, "ok": True} for i_ in ids12[1:]], open(rp12, "w", encoding="utf-8"))   # (...or one that skipped a shot)
    m12r_, o12r_ = run_quiet(R.split, "p12")
    ok(m12q is None and m12r_ is None and "not all judged - b1 (a result file merge cannot read) (" in o12q
       and "not all judged - b1 (no row for 1 shot(s)) (" in o12r_
       and all(len(o_.strip().splitlines()) == 1 and "the final report" not in o_
               and "then python -m studio.review merge p12 - that finishes this round" in o_ for o_ in (o12q, o12r_)),
       "...a result file merge cannot read, or one with no row for a shot (merge's NOT DONE too): the line names that batch and "
       "why - its agent again, then merge")
    json.dump([{"id": i_, "ok": True} for i_ in ids12], open(rp12, "w", encoding="utf-8"))
    m12o, o12o = run_quiet(R.split, "p12")                          # every batch answered, never merged: no misses.json yet
    run_quiet(R.merge, "p12")
    os.utime(mp12, (os.path.getmtime(rp12) - 5,) * 2)               # ...or an answer written after the last merge (a NOT DONE
    m12p, o12p = run_quiet(R.split, "p12")                          #    batch's agent, run again)
    ok(m12o is None and m12p is None
       and all(len(o_.strip().splitlines()) == 1 and "this plan had 2 full review rounds already, but its last batches' answers were "
               "never merged: python -m studio.review merge p12 - " in o_ and "the final report" not in o_ for o_ in (o12o, o12p)),
       "...every batch answered but never merged (no misses.json, or one older than an answer): the line says the merge - it "
       "finishes that round, no new one")
    run_quiet(R.merge, "p12")                                       # (judged and merged: the round is done - the stop rule's own line)
    keep12 = {f_: os.path.getmtime(os.path.join(rv12, f_)) for f_ in os.listdir(rv12)}
    m12d, o12d = run_quiet(R.split, "p12")
    ok(m12d is None and len(o12d.strip().splitlines()) == 1 and "not started - this plan had 2 full review rounds already" in o12d
       and "the final report" in o12d and "only when the member asks for another full round: python -m studio.review split p12 "
                                             "--new-round" in o12d
       and {f_: os.path.getmtime(os.path.join(rv12, f_)) for f_ in os.listdir(rv12)} == keep12,
       "S8: a 3rd full split of the same plan is REFUSED - ONE plain line says why (the stop rule: the final report) and how "
       "(--new-round, only on the member's ask); nothing of the last round is touched")
    cli12 = subprocess.run([sys.executable, os.path.join(ROOT, "studio", "review.py"), "split", "p12"], cwd=TMP, capture_output=True,
                           text=True, encoding="utf-8", errors="replace", env=dict(os.environ, PYTHONIOENCODING="utf-8"), timeout=300)
    ok(cli12.returncode == 3 and "not started - this plan had 2 full review rounds already" in cli12.stdout,
       f"...the console says it too and exits 3 ({cli12.returncode}: {(cli12.stdout or cli12.stderr).strip()[-120:]!r})")
    # ...and a redo that ran AFTER the last deal (redone.json newer than split.json; its rows marked "new" in misses.json - here by
    # hand: this test starts no fetch): its new clips were never looked at, so the line names their 2nd look by ids - not the
    # final report. Once that look is dealt, its batch is what waits
    json.dump(json.load(open(mp12, encoding="utf-8"))
              + [{"id": i_, "ok": False, "severity": "soft", "problem": "a generic warship", "fix": "the Iowa", "queries": [],
                  "batch": "b1", "route": "redo", "redone": r_} for i_, r_ in ((4, "new"), (2, "new"), (6, "kept"))],
              open(mp12, "w", encoding="utf-8"))
    json.dump({"ids": [2, 4, 6], "at": time.time()}, open(os.path.join(rv12, "redone.json"), "w", encoding="utf-8"))
    m12r, o12r = run_quiet(R.split, "p12")
    time.sleep(0.02)
    m12s, _ = run_quiet(R.split, "p12", [2, 4])
    m12w, o12w = run_quiet(R.split, "p12")
    ok(m12r is None and len(o12r.strip().splitlines()) == 1 and "the final report" not in o12r
       and "this plan had 2 full review rounds already, but the new clips of its last redo were never looked at (2 shot(s)): python "
           "-m studio.review split p12 2,4 - their 2nd and last look" in o12r
       and m12s and sum(n_ for _, n_ in m12s) == 2 and m12w is None and "not all judged - b1 (no result file) (" in o12w,
       "a redo after the last deal whose new clips no look has seen: the line names their 2nd look (the 2 new ones by their ids, "
       "not the kept one) - then, that look dealt and not judged yet, its batch")
    m12e, o12e = run_quiet(R.split, "p12", new_round=True)
    rr12 = json.load(open(os.path.join(rv12, "rounds.json"), encoding="utf-8"))
    ok(m12e and "not started" not in o12e and len(rr12["full"]) == 3 and len(rr12["asked"]) == 1,
       "--new-round (the member asked for another full round): it runs, recorded as asked")
    _q12, oq12 = run_quiet(R.split, "p12", quiet=True)
    ok(_q12 and "not started" not in oq12 and len(R.full_rounds("p12")) == 4,
       "the page's own check (agents(): quiet) is never refused - it runs once per job - and is counted")
    pl12p = os.path.join(d12, "plan.json")
    raw12 = open(pl12p, "rb").read()
    pl12 = json.loads(raw12.decode("utf-8"))
    pl12["shots"].append(dict(pl12["shots"][-1], id=13, start=57.5))
    json.dump(pl12, open(pl12p, "w", encoding="utf-8"))
    ok(len(R.full_rounds("p12")) == 4, "a shot more (review fill cut one in two): still the same plan - its rounds kept")
    for s_ in pl12["shots"]:
        s_["start"] = round(s_["start"] + 1.3, 2)
    json.dump(pl12, open(pl12p, "w", encoding="utf-8"))
    ok(R.full_rounds("p12") == [], "another plan (planned again / re-timed to a new take): no full round of it yet")
    open(pl12p, "wb").write(raw12)
    ok(len(R.full_rounds("p12")) == 4 and R._same_plan([[1, 0.0]], [[1, 0.0], [2, 5.0]]) and not R._same_plan([], [[1, 0.0]]),
       "...the plan back as it was: its 4 rounds again; no record = no round (nothing refused on a project from before)")
    # (2026-11-30 review) planned AGAIN on the same take: the planner cut on the same sentence starts, so every shot keeps its id and
    # start - every kind and search new (plan_agents' re-plan signature: another plan, its footage set aside). It inherited the old
    # plan's rounds and its first full split was refused; plan_gemini.finish (Gemini's plan and the agents' merge) now starts over
    from studio import plan_gemini as PG
    pl12_0 = json.loads(raw12.decode("utf-8"))
    P12 = PG.prepare("p12", None, "USS Iowa", log=lambda *a: None)
    P12.update(starts=[s_["start"] for s_ in pl12_0["shots"]], split_over=99.0)
    new12 = [{"start": s_["start"], "kind": "image" if s_["id"] % 2 == 0 else "video", "must_show": f"the Iowa's crew, line {s_['id']}",
              "queries": [f"USS Iowa crew drill {s_['id']}", f"battleship Iowa deck crew {s_['id']}"]} for s_ in pl12_0["shots"]]
    lg12 = []
    PG.finish("p12", P12, json.loads(json.dumps(new12)), log=lg12.append)
    np12 = json.load(open(pl12p, encoding="utf-8"))
    ok(R._plan_sig(np12) == R._plan_sig(pl12_0) and PG.replan_sig(np12) != PG.replan_sig(pl12_0)
       and not os.path.exists(os.path.join(rv12, "rounds.json")) and R.full_rounds("p12") == []
       and any("footage review starts at round 1" in x for x in lg12),
       "planned again on the same take (every shot keeps its id and start, every kind and search new): ANOTHER plan - its plan "
       "check drops the old plan's 4 full rounds and says it (they were inherited: its first full split was refused)")
    m12f, o12f = run_quiet(R.split, "p12")
    ok(m12f and "not started" not in o12f and len(R.full_rounds("p12")) == 1, "...its first full split runs: round 1 of the new plan")
    lg12 = []
    PG.finish("p12", P12, json.loads(json.dumps(new12)), log=lg12.append)
    ok(len(R.full_rounds("p12")) == 1 and not any("round 1" in x for x in lg12),
       "the same plan written again (the same shots, kinds and searches): its full round still counts")
    # (2026-12-02, on main's two clean takes from one clip - studio/twotake.py: the fetch's end, every render and every look make a
    # two-take's shot two plan shots) a shot cut in two takes is the SAME plan - the parent keeps its id and start, its 2nd take is
    # a new shot ("two_of") - so split's own apply never starts the count over: the round counts, the 3rd is still refused
    d12t = project("p12t", shots12(), reg12(), 60.0)
    run_quiet(R.split, "p12t")
    reg12t = json.load(open(os.path.join(d12t, "sources.json"), encoding="utf-8"))
    shutil.copy(BASE, os.path.join(d12t, "media", "shot_3_two.mp4"))
    reg12t["3"]["two"] = {"at": 12.5, "file": "media/shot_3_two.mp4", "from": 20.0, "to": 22.5, "match": 0.02}
    json.dump(reg12t, open(os.path.join(d12t, "sources.json"), "w", encoding="utf-8"))
    time.sleep(0.02)
    m12t, o12t = run_quiet(R.split, "p12t")
    pl12t = json.load(open(os.path.join(d12t, "plan.json"), encoding="utf-8"))
    kid12 = next((s_ for s_ in pl12t["shots"] if s_.get("two_of") == 3), None)
    ok(m12t and kid12 is not None and len(pl12t["shots"]) == 13 and len(m12t) == 1 and m12t[0][1] == 11
       and "[two-take] shot 3: split at 12.50 s" in o12t and len(R.full_rounds("p12t")) == 2,
       f"a two-take's shot (two clean takes from one clip): the 2nd full split makes it two plan shots first and looks at both "
       f"({m12t}) - still the SAME plan: its 2nd full round, never a count that starts over")
    raw12t = open(os.path.join(d12t, "plan.json"), "rb").read()
    m12u, o12u = run_quiet(R.split, "p12t")
    ok(m12u is None and "this plan had 2 full review rounds already" in o12u
       and open(os.path.join(d12t, "plan.json"), "rb").read() == raw12t,
       "...and a 3rd full split of the two-taken plan is refused (the stop rule holds across the split)")
    m12v, _ = run_quiet(R.split, "p12t", [3, kid12["id"]])
    ok(m12v and sum(n_ for _, n_ in m12v) == 2 and len(R.full_rounds("p12t")) == 2,
       "a look at the two takes alone (their ids) runs and is never counted")
finally:
    os.chdir(ROOT)
    shutil.rmtree(TMP, ignore_errors=True)
print(f"ALL OK ({N[0]} checks)")
