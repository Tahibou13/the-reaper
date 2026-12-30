"""The final card gate (studio/cardgate.py, 2026-11-23 - the owner's 21-min yacht video showed 34 shots as a dark card with the
planner's footage note on it): no finished long b-roll video is delivered or posted with a dark text card where footage should be,
on every finish and post path.

    .venv\\Scripts\\python.exe tools\\cardgate_selftest.py      -> "ALL OK (N checks)" or the failed checks (exit 1)

1. the pages: an old build's card of a no-footage shot's must_show is HARD (its id, part, words, the fix with --only <part>); a plan
   card with words, a footage shot's own card, a page's first shot borrowing the card after it, a page that only holds: pass; a card
   of its shot's own search (3+ words) is HARD
2. hf/holds.json: 10 s or more of the backdrop loop alone is HARD, a shorter one a WARN; a 25-s photo hold a WARN only
3. stale files: an _sd.mp4 older than its render, a render older than a part rendered again after it - HARD; a page built again
   after its part's render: that part's frames decide (a stubbed reader: a card-like frame HARD, footage passes)
4. the stamp: the join writes it; with the part folders gone, the same final - and a newer _sd.mp4 - read it; an old final with no
   stamp and no pages: its no-footage shots' frames (stubbed), else "unchecked"
5. not a long b-roll video (a Shorts / hookdoc project, no plan): None - never a stop
6. the hooks: render_parts._run makes no HyperFrames call (STOPPED names the parts an --only run must add); join_and_qc never joins;
   the page pipeline's build and join raise (the join sets build + render back to pending: Resume); app.status done exits with
   job.json untouched; the Post box says cards_left (FIX), its plan says not_ready, its yes is refused; an unchecked video: a WARN,
   the plan looks at its frames and refuses one that shows a card; Autopilot's ready card (the page's sound pass, the console's
   render, `done`) is never ready
7. the frame reader: a dark card frame is card-like, footage is not (real ffmpeg on two made pictures)
No network, no model, no render: fixture projects (projects/_cgt_*) deleted at the end - this PC's own projects are never read."""
import os as _yo, sys as _ys; _ys.path.insert(0, _yo.path.dirname(_yo.path.dirname(_yo.path.abspath(__file__))))  # licence: also when run by path
from yta_license import require as _yta_require; _yta_require()
import contextlib, glob, io, json, os, shutil, socket, subprocess, sys, tempfile, time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
try:
    sys.stdout.reconfigure(encoding="utf-8", errors="backslashreplace")
except Exception:                                              # noqa: BLE001
    pass
TMP = tempfile.mkdtemp(prefix="yta_cardgate_selftest_")
os.environ["YTA_AUTOPILOT_DIR"] = os.path.join(TMP, "autopilot")   # (Autopilot's and the Post box's own files: in the temp folder)
os.environ["YTA_VIDEOPOST_DIR"] = os.path.join(TMP, "videopost")
os.environ.update(YTA_GEMKEYS_ENV=os.path.join(TMP, "_none.env"), YTA_GEMKEYS_DIR=os.path.join(TMP, "_gemkeys"))


def _no_net(*a, **k):
    raise RuntimeError("a network call in the card gate selftest")


socket.socket.connect = _no_net
from studio import cardgate as CG                              # noqa: E402

PROJ = CG.PROJ
N, BAD, MADE = [0], [], []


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


def wj(p, o):
    os.makedirs(os.path.dirname(p), exist_ok=True)
    json.dump(o, open(p, "w", encoding="utf-8"), indent=1)


def touch(p, t, data=b"x"):
    os.makedirs(os.path.dirname(p), exist_ok=True)
    if not os.path.exists(p):
        open(p, "wb").write(data)
    os.utime(p, (t, t))


NONE = {"platform": "none", "file": None, "kind": "card", "from": 0, "to": 0}
CLIP = lambda i: {"platform": "youtube", "kind": "video", "file": f"media/shot_{i}.mp4", "from": 0, "to": 5, "title": "t"}


def card_el(sid, text, a=0.0, d=4.0):
    """hf_build.card_html's statement card"""
    lines = "".join(f'<div class="ln">{x}</div>' for x in text.split("\n"))
    return (f'<div id="s{sid}" class="clip card" data-start="{a:.3f}" data-duration="{d:.3f}" data-track-index="0"><div class="halo">'
            f'</div><div class="rings"></div><div class="inner"><div class="body">{lines}</div><div class="rule"></div></div></div>')


def vid_el(sid, a=0.0, d=4.0):
    return (f'<video id="s{sid}" class="clip media" data-start="{a:.3f}" data-duration="{d:.3f}" data-track-index="0" data-media-start="0.3" '
            f'data-volume="0" muted playsinline src="media/s{sid}.mp4"></video>')


def project(slug, shots, reg, parts, dur=None):
    """projects/<slug> + its render parts: shots = the whole plan (starts), reg = sources.json, parts = [(shot ids, page elements,
    holds.json or None)] -> the project folder. Each part: its plan (local starts), sources, words, hf/index.html (+ holds.json)"""
    MADE.append(slug)
    for d in glob.glob(os.path.join(PROJ, slug + "*")):
        shutil.rmtree(d, ignore_errors=True)
    pd = os.path.join(PROJ, slug)
    by = {s["id"]: s for s in shots}
    total = dur if dur is not None else max(s["start"] for s in shots) + 4.0
    wj(os.path.join(pd, "plan.json"), {"subject": "trawlers", "da": {"background": "#0B1220"}, "shots": shots})
    wj(os.path.join(pd, "sources.json"), reg)
    wj(os.path.join(pd, "words.json"), {"duration": total, "words": []})
    wj(os.path.join(pd, "parts.json"), {"parts": len(parts)})
    for k, (ids, els, hj) in enumerate(parts, 1):
        pp = f"{pd}_p{k}"
        t0 = by[ids[0]]["start"]
        nxt = [s["start"] for s in shots if s["start"] > by[ids[-1]]["start"]]
        t1 = nxt[0] if nxt else total
        wj(os.path.join(pp, "plan.json"), {"shots": [dict(by[i], start=round(by[i]["start"] - t0, 3)) for i in ids],
                                           "da": {"background": "#0B1220"}})
        wj(os.path.join(pp, "sources.json"), {str(i): reg[str(i)] for i in ids if str(i) in reg})
        wj(os.path.join(pp, "words.json"), {"duration": round(t1 - t0, 3), "words": [], "voice_cut": [t0, t1]})
        os.makedirs(os.path.join(pp, "hf"), exist_ok=True)
        open(os.path.join(pp, "hf", "index.html"), "w", encoding="utf-8").write(
            '<!doctype html><html><body><div id="root" data-composition-id="main">\n' + "\n".join(els) + "\n</div></body></html>")
        if hj is not None:
            wj(os.path.join(pp, "hf", "holds.json"), hj)
    return pd


def V(*a, **k):
    """CG.verdict, its memo cleared (the stubbed frame reader changes between two calls on the same files)"""
    CG._CACHE.clear()
    return CG.verdict(*a, **k)


S6 = [{"id": i, "start": (i - 1) * 4.0, "kind": "video", "queries": [f"trawler shot {i}"], "must_show": f"trawler detail {i}"}
      for i in range(1, 7)]
DESC = "Wikipedia page for recreational trawler design"
try:
    # ------------------------------------------------------------------------------------------------------------------------
    print("1. the pages")
    sh = json.loads(json.dumps(S6))
    sh[4]["must_show"] = DESC
    reg = {str(i): CLIP(i) for i in range(1, 7)}
    reg["5"] = dict(NONE)
    project("_cgt_old", sh, reg, [([1, 2, 3], [vid_el(1), vid_el(2, 4.0), vid_el(3, 8.0)], None),
                                  ([4, 5, 6], [vid_el(4), card_el(5, DESC, 4.0), vid_el(6, 8.0)], None)])
    v = CG.scan("_cgt_old")
    msg = CG.message("_cgt_old", v)
    ok(v and [(r["part"], r["id"], r["words"], r["why"]) for r in v["hard"]] == [(2, 5, DESC, "placeholder")],
       f"an old build's card of a no-footage shot's must_show: HARD - its part, id and words ({v and v['hard']})")
    ok("1 shot of _cgt_old shows a dark text card where footage should be" in msg and f'shot 5 "{DESC}"' in msg
       and "python -m studio.review redo _cgt_old 5 --hard --detach" in msg and "python -m studio.render_parts _cgt_old --only 2 --detach" in msg
       and "python -m app.status done" in msg and "press Resume" in msg,
       "the refusal names the shot, its words and its part, then the fix in order (redo, hardmiss, lines, --only 2, the sound pass, done)",
       msg)
    sh = json.loads(json.dumps(S6))
    sh[1].update(card={"text": "3,000 nautical miles"})           # 2: no footage, its own card
    sh[3].update(kind="card", card={"text": "Slow is the point"})  # 4: a plan card with words
    sh[4].update(kind="card", card={"text": "That is the whole idea"})   # 5: the next plan card - borrowed by shot 4 of part 2's page
    reg = {str(i): CLIP(i) for i in range(1, 7)}
    reg["2"] = dict(NONE); reg["3"] = dict(NONE); reg.pop("4"); reg.pop("5")
    project("_cgt_pass", sh, reg,
            [([1, 2, 3], [vid_el(1), card_el(2, "3,000 nautical miles", 4.0), card_el(3, "Slow is the point", 8.0)],
              {"held": {}, "backdrop": [], "t": {}}),
             ([4, 5, 6], [card_el(4, "Slow is the point"), card_el(5, "That is the whole idea", 4.0), vid_el(6, 8.0)],
              {"held": {"3": 4}, "backdrop": [], "t": {"3": [8.0, 12.0]}})])
    # (part 1's shot 3 - a footage shot with no file - drawn as the card of plan card 4 of ... its OWN page has no plan card 4: HARD;
    #  part 2's shots are a plan card and a card it borrows: they pass)
    v = CG.scan("_cgt_pass")
    ok([(r["part"], r["id"]) for r in v["hard"]] == [(1, 3)],
       f"a plan card with words, a footage shot's own card, a plan card on its own page: pass - a no-footage shot drawn as a card "
       f"whose words are on no plan card of ITS page is HARD ({v['hard']})")
    sh = json.loads(json.dumps(S6))
    sh[1].update(kind="card", card={"text": "Slow is the point"})
    reg = {str(i): CLIP(i) for i in (2, 3, 4, 5, 6)}
    reg["1"] = dict(NONE); reg.pop("2")
    project("_cgt_first", sh, reg, [([1, 2, 3], [card_el(1, "Slow is the point", 0.0, 8.0), vid_el(3, 8.0)],
                                     {"held": {"1": 2}, "backdrop": [], "t": {"1": [0.0, 4.0]}}),
                                    ([4, 5, 6], [vid_el(4), vid_el(5, 4.0), vid_el(6, 8.0)], {"held": {}, "backdrop": [], "t": {}})])
    v = CG.scan("_cgt_first")
    ok(not v["hard"] and any("shot 1 has no footage - it holds shot 2's picture" in w for w in v["warn"]),
       f"a page's first shot borrowing the plan card after it (fb24989), a page that only holds: pass - the holds are WARN lines "
       f"({v['hard']}, {v['warn']})")
    sh = json.loads(json.dumps(S6))
    sh[2].update(kind="card", queries=["steel hull plating close up"], card={"text": "steel hull plating close up"})
    reg = {str(i): CLIP(i) for i in (1, 2, 4, 5, 6)}
    project("_cgt_search", sh, reg, [([1, 2, 3], [vid_el(1), vid_el(2, 4.0), card_el(3, "Steel hull plating, close-up", 8.0)], None),
                                     ([4, 5, 6], [vid_el(4), vid_el(5, 4.0), vid_el(6, 8.0)], None)])
    v = CG.scan("_cgt_search")
    ok([(r["id"], r["why"]) for r in v["hard"]] == [(3, "search")],
       f"a card whose words are one of its shot's searches (3+ words) is HARD, a plan card too ({v['hard']})")

    # ------------------------------------------------------------------------------------------------------------------------
    print("2. hf/holds.json")
    reg = {str(i): CLIP(i) for i in range(1, 7)}
    for i in (2, 3, 4):
        reg[str(i)] = dict(NONE)
    project("_cgt_holds", json.loads(json.dumps(S6)), reg,
            [([1, 2, 3], [vid_el(1), vid_el(2, 4.0, 8.0)], {"held": {"2": None, "3": None}, "backdrop": [[0.0, 12.0, [2, 3]]],
                                                              "t": {"2": [4.0, 8.0], "3": [8.0, 12.0]}}),
             ([4, 5, 6], [vid_el(4, 0.0, 4.0), vid_el(5, 4.0), vid_el(6, 8.0)],
              {"held": {"4": None, "5": 6}, "backdrop": [[0.0, 5.0, [4]]], "t": {"4": [0.0, 5.0], "5": [0.0, 25.0]}})])
    v = CG.scan("_cgt_holds")
    ok([(r["part"], r["why"], r.get("ids")) for r in v["hard"]] == [(1, "backdrop", [2, 3])]
       and any("part 2: shots 4 - the style's backdrop loop, no footage (5.0 s)" in w for w in v["warn"])
       and any("part 2: shot 5 has no footage - it holds shot 6's picture (25.0 s)" in w for w in v["warn"]),
       f"12 s of the backdrop loop alone: HARD; 5 s: a WARN; a 25-s photo hold: a WARN only ({v['hard']}, {v['warn']})")
    ok("part 1: 12.0 s with no picture (shots 2, 3)" in CG.message("_cgt_holds", v), "  ...the refusal says where and how long")

    # ------------------------------------------------------------------------------------------------------------------------
    print("3. stale files; a page built again after its render")
    reg = {str(i): CLIP(i) for i in range(1, 7)}
    reg["5"] = dict(NONE)
    pd = project("_cgt_stale", json.loads(json.dumps(S6)), reg,
                 [([1, 2, 3], [vid_el(1), vid_el(2, 4.0), vid_el(3, 8.0)], {"held": {}, "backdrop": [], "t": {}}),
                  ([4, 5, 6], [vid_el(4), vid_el(5, 4.0, 8.0)], {"held": {"5": 4}, "backdrop": [], "t": {"5": [4.0, 8.0]}})])
    T = time.time() - 3600
    for k in (1, 2):
        touch(os.path.join(f"{pd}_p{k}", "hf", "index.html"), T)
        touch(os.path.join(f"{pd}_p{k}", "out", "part.mp4"), T + 60)
        for f_ in ("plan.json", "sources.json", "words.json"):  # (as rendered: written before the part's render)
            os.utime(os.path.join(f"{pd}_p{k}", f_), (T, T))
    final, sd = os.path.join(pd, "out", "_cgt_stale.mp4"), os.path.join(pd, "out", "_cgt_stale_sd.mp4")
    touch(final, T + 120); touch(sd, T + 100)
    v = V("_cgt_stale", sd)
    ok([r["why"] for r in v["hard"]] == ["stale_sound"] and "the sound pass ran on an older render" in CG.message("_cgt_stale", v),
       f"an _sd.mp4 older than its render: HARD - the sound pass ran on an older render ({v['hard']})")
    os.utime(sd, (T + 130, T + 130))
    os.utime(os.path.join(f"{pd}_p2", "out", "part.mp4"), (T + 200, T + 200))
    v = V("_cgt_stale", sd)
    ok([r["why"] for r in v["hard"]] == ["stale_join"] and "part 2 was rendered again after the join" in CG.message("_cgt_stale", v),
       f"a part rendered again after the join: HARD - join again ({v['hard']})")
    os.utime(os.path.join(f"{pd}_p2", "out", "part.mp4"), (T + 60, T + 60))
    os.utime(os.path.join(f"{pd}_p2", "hf", "index.html"), (T + 90, T + 90))   # (the page built again after its render)
    asked, real_frame = [], CG.FRAME
    CARD = bytes([11, 18, 32]) * (160 * 90 - 400) + bytes([240, 240, 240]) * 400   # (a card HAS text: 2.8 % bright - a flat dark
    #                                                                                 frame with none is a backdrop, never a card)
    FOOT = bytes([150, 120, 90]) * (160 * 90)
    CG.FRAME = lambda video, at: (asked.append((os.path.basename(os.path.dirname(os.path.dirname(video))), round(at, 2))), CARD)[1]
    v = V("_cgt_stale", sd)
    ok([(r["part"], r["id"], r["why"]) for r in v["hard"]] == [(2, 5, "frame")] and asked == [("_cgt_stale_p2", 6.0)],
       f"a page built again after its part's render: that render's frames decide - its no-footage shot 5 at its middle (6.0 s on "
       f"the part's clock): a card ({v['hard']}, {asked})")
    CG.FRAME = lambda video, at: FOOT
    v = V("_cgt_stale", sd)
    ok(not v["hard"], f"  ...footage there: it passes ({v['hard']})")
    CG.FRAME = real_frame
    os.utime(os.path.join(f"{pd}_p2", "hf", "index.html"), (T, T))

    # ------------------------------------------------------------------------------------------------------------------------
    print("4. the stamp")
    v0, said = quiet(CG.stamp, "_cgt_stale", final)
    st = json.load(open(os.path.join(pd, "out", "cardgate.json"), encoding="utf-8"))
    ok(st["video"] == "_cgt_stale.mp4" and st["size"] == os.path.getsize(final) and st["ok"] is True
       and any("shot 5 has no footage - it holds shot 4's picture" in w for w in st["warn"]) and v0["warn"] == st["warn"],
       f"the join stamps out/cardgate.json: the final's size and time, ok, the WARN lines ({st})")
    for k in (1, 2):
        shutil.rmtree(f"{pd}_p{k}")
    v = V("_cgt_stale", final)
    v2 = V("_cgt_stale", sd)
    ok(not v["hard"] and not v["unchecked"] and v["warn"] == st["warn"] and not v2["hard"] and not v2["unchecked"],
       f"the part folders gone: the same final - and its newer _sd.mp4 - read the stamp ({v['hard']}, {v2['hard']}, {v2['unchecked']})")
    with open(final, "ab") as f:
        f.write(b"more")                                     # (another final now: the stamp no longer matches it)
    os.utime(final, (T + 125, T + 125))
    os.utime(os.path.join(pd, "sources.json"), (T, T))          # (its footage as rendered: sources.json not newer than the final)
    os.utime(os.path.join(pd, "plan.json"), (T, T))             # (and its plan)
    os.remove(os.path.join(pd, "out", "cardgate.json"))
    v = V("_cgt_stale", final)
    ok(not v["hard"] and v["unchecked"] and any("--frames" in w for w in v["warn"]),
       f"an old final with no stamp and no pages: 'unchecked' - a WARN that names --frames ({v})")
    asked = []
    CG.FRAME = lambda video, at: (asked.append(round(at, 2)), CARD)[1]
    v = V("_cgt_stale", final, frames=True)
    CG.FRAME = real_frame
    ok([(r["id"], r["why"]) for r in v["hard"]] == [(5, "frame")] and asked == [18.0],
       f"...frames=True: the final's frame of each no-footage shot at its middle (shot 5: 18.0 s) - a card there is HARD ({v['hard']}, "
       f"{asked})")
    pl_ = json.load(open(os.path.join(pd, "plan.json"), encoding="utf-8"))
    pl_["shots"].append({"id": 7, "kind": "video", "queries": ["x"], "must_show": "a shot with no start time yet"})
    wj(os.path.join(pd, "plan.json"), pl_)
    os.utime(os.path.join(pd, "plan.json"), (T, T))             # (a plan as rendered)
    asked, err = [], None
    CG.FRAME = lambda video, at: (asked.append(round(at, 2)), CARD)[1]
    try:
        v = V("_cgt_stale", final, frames=True)
    except Exception as e:                                       # noqa: BLE001
        v, err = None, e
    CG.FRAME = real_frame
    ok(err is None and v and [(r["id"], r["why"]) for r in v["hard"]] == [(5, "frame")] and asked == [18.0],
       f"  ...a footage shot with no start time yet (no file either) is left out of the frames check, never a crash "
       f"({err!r} {v and v['hard']}, {asked})")
    pl_["shots"][-1]["start"] = None                             # (2026-11-24: "start": null - _shot_ends crashed on it)
    wj(os.path.join(pd, "plan.json"), pl_)
    os.utime(os.path.join(pd, "plan.json"), (T, T))
    asked, err = [], None
    CG.FRAME = lambda video, at: (asked.append(round(at, 2)), CARD)[1]
    try:
        v = V("_cgt_stale", final, frames=True)
    except Exception as e:                                       # noqa: BLE001
        v, err = None, e
    CG.FRAME = real_frame
    ok(err is None and v and [(r["id"], r["why"]) for r in v["hard"]] == [(5, "frame")] and asked == [18.0],
       f"  ...and one whose start is null: the same, never a crash ({err!r} {v and v['hard']}, {asked})")
    regg = {str(i): CLIP(i) for i in range(1, 7)}
    project("_cgt_gone", json.loads(json.dumps(S6)), regg, [([1, 2, 3], [vid_el(1), vid_el(2, 4.0), vid_el(3, 8.0)], None),
                                                           ([4, 5, 6], [vid_el(4), vid_el(5, 4.0), vid_el(6, 8.0)], None)])
    shutil.rmtree(os.path.join(PROJ, "_cgt_gone_p2"))
    cg = CG.check_parts("_cgt_gone")
    ok(cg["unchecked"] == [2] and not cg["hard"],
       f"  ...a part whose folder is gone entirely (no page, no part.mp4): unchecked - never a silent pass (2026-11-24) ({cg})")
    os.utime(os.path.join(pd, "sources.json"), (T + 200, T + 200))   # (a re-fetch after that render)
    v = V("_cgt_stale", final, frames=True)
    ok([r["why"] for r in v["hard"]] == ["stale_final"] and "render again" in v["hard"][0]["fix"],
       f"  ...an unstamped final older than its sources.json (a re-fetch since the render): refused, render again - its frames "
       f"would be read at the wrong shots (2026-11-24) ({[r['why'] for r in v['hard']]})")
    os.utime(os.path.join(pd, "sources.json"), (T, T))

    # ------------------------------------------------------------------------------------------------------------------------
    print("4b. parts no page can check: the final's frames at THEIR shots, as rendered (2026-11-24 review, round 3)")
    reg = {str(i): CLIP(i) for i in range(1, 7)}
    reg["2"] = dict(NONE); reg["5"] = dict(NONE)
    MX = "_cgt_mixed"
    mp = project(MX, json.loads(json.dumps(S6)), reg, [([1, 2, 3], [vid_el(1), card_el(2, DESC, 4.0), vid_el(3, 8.0)], None),
                                                        ([4, 5, 6], [vid_el(4), vid_el(5, 4.0), vid_el(6, 8.0)], None)])
    T2 = time.time() - 3600
    for k in (1, 2):
        touch(os.path.join(f"{mp}_p{k}", "hf", "index.html"), T2)
        touch(os.path.join(f"{mp}_p{k}", "out", "part.mp4"), T2 + 60)
        for f_ in ("plan.json", "sources.json", "words.json"):  # (as rendered: written before the part's render)
            os.utime(os.path.join(f"{mp}_p{k}", f_), (T2, T2))
    shutil.rmtree(os.path.join(f"{mp}_p2", "hf"))                # (free_space: part 2's page gone - its plan.json + sources.json kept)
    mfinal = os.path.join(mp, "out", f"{MX}.mp4")
    touch(mfinal, T2 + 120)
    os.utime(os.path.join(mp, "sources.json"), (T2, T2))
    asked, err = [], None
    CG.FRAME = lambda video, at: (asked.append(round(at, 2)), CARD)[1]
    try:
        v = V(MX, mfinal, frames=True)
        msg = CG.message(MX, v)
    except Exception as e:                                       # noqa: BLE001
        v, msg, err = None, "", e
    CG.FRAME = real_frame
    ok(err is None and v and len(v["hard"]) == 2 and {(r["part"], r["id"], r["why"]) for r in v["hard"]} == {(1, 2, "placeholder"),
                                                                                                         (2, 5, "frame")}
       and asked == [18.0] and "part 1: shot 2" in msg and "part 2: shot 5" in msg and f"render_parts {MX} --only 1,2 --detach" in msg,
       f"a part read on its page + one whose page is gone: the final's frames at the gone part's no-footage shots only (shot 5 at "
       f"18.0 s - never shot 2, its page said it), each row with its part, one refusal (--only 1,2) - a part number next to none "
       f"crashed the refusal and app.status done delivered the video ({err!r} {v and v['hard']}, {asked})")
    v = V(MX, mfinal)
    ok(v["unchecked"] and [(r["part"], r["id"]) for r in v["hard"]] == [(1, 2)] and any("not checked on them" in w for w in v["warn"]),
       f"  ...frames=False: part 1's card, and 'unchecked' for part 2 ({v['hard']}, {v['unchecked']})")
    mm = CG.message(MX, {"hard": [{"part": 2, "id": 5, "why": "frame", "words": "a"}, {"part": None, "id": 9, "why": "frame", "words": "b"}],
                         "warn": [], "unchecked": False})
    ok("part 2: shot 5" in mm and "on the final's frames: shot 9" in mm and f"render_parts {MX} --detach" in mm,
       f"  ...a row whose part is unknown: listed last, and the fix renders every part (no --only) ({mm[:240]})")
    open(os.path.join(f"{mp}_p1", "hf", "index.html"), "w", encoding="utf-8").write(
        '<!doctype html><html><body><div id="root" data-composition-id="main">\n' + "\n".join([vid_el(1), vid_el(2, 4.0), vid_el(3, 8.0)])
        + "\n</div></body></html>")
    os.utime(os.path.join(f"{mp}_p1", "hf", "index.html"), (T2, T2))
    quiet(CG.stamp, MX, mfinal)
    stj = json.load(open(os.path.join(mp, "out", "cardgate.json"), encoding="utf-8"))
    shutil.rmtree(os.path.join(f"{mp}_p1", "hf"))                # (the other page gone too: only the stamp knows the join)
    v0 = V(MX, mfinal)
    asked = []
    CG.FRAME = lambda video, at: (asked.append(round(at, 2)), CARD)[1]
    v1 = V(MX, mfinal, frames=True)
    p1 = CG.problem(MX, mfinal, frames=True)
    CG.FRAME = lambda video, at: FOOT
    v2 = V(MX, mfinal, frames=True)
    CG.FRAME = real_frame
    ok(stj["unchecked"] == [2] and stj["ok"] is False and not v0["hard"] and v0["unchecked"]
       and [(r["part"], r["id"], r["why"]) for r in v1["hard"]] == [(2, 5, "frame")] and asked == [18.0] and p1 and "shot 5" in p1
       and not v2["hard"] and not v2["unchecked"],
       f"a stamp that lists a part its join could not check (an --only re-join after free_space): frames=False 'unchecked'; frames=True "
       f"reads the final at THAT part's no-footage shots - a card there is HARD, footage passes ({stj['unchecked']}, {v1['hard']}, "
       f"{asked}, {v2['hard']} {v2['unchecked']})")
    os.remove(os.path.join(mp, "out", "cardgate.json"))          # (an old final: no stamp, no pages - the parts' plan + sources kept)
    rg = json.load(open(os.path.join(mp, "sources.json"), encoding="utf-8"))
    rg["5"] = CLIP(5)                                            # (shot 5 has footage NOW - a re-fetch after the render ...)
    wj(os.path.join(mp, "sources.json"), rg)
    os.utime(os.path.join(mp, "sources.json"), (T2 + 300, T2 + 300))   # (... or the render doctor's rewrite: newer than the final)
    asked = []
    CG.FRAME = lambda video, at: (asked.append(round(at, 2)), CARD)[1]
    v1 = V(MX, mfinal, frames=True)
    CG.FRAME = lambda video, at: FOOT
    v2 = V(MX, mfinal, frames=True)
    CG.FRAME = real_frame
    ok(len(v1["hard"]) == 2 and {(r["part"], r["id"], r["why"]) for r in v1["hard"]} == {(1, 2, "frame"), (2, 5, "frame")}
       and sorted(asked) == [6.0, 18.0] and not v2["hard"] and not v2["unchecked"],
       f"an old final, its pages gone, sources.json newer than it (the render doctor rewrites it; a re-fetch gave shot 5 footage): its "
       f"frames at the shots that had none AS RENDERED (the parts' own sources.json) - never 'render again' for a good video "
       f"({v1['hard']}, {sorted(asked)}, {v2['hard']})")
    p1p = os.path.join(f"{mp}_p1", "plan.json")
    pp0 = json.load(open(p1p, encoding="utf-8"))
    pp2 = json.loads(json.dumps(pp0))
    for s_ in pp2["shots"]:
        if s_["id"] == 2:
            s_["card"] = {"text": "3,000 nautical miles"}         # (shot 2: no footage, its OWN card - drawn on purpose)
    wj(p1p, pp2); os.utime(p1p, (T2, T2))
    asked = []
    CG.FRAME = lambda video, at: (asked.append(round(at, 2)), CARD)[1]
    v1 = V(MX, mfinal, frames=True)
    CG.FRAME = real_frame
    ok([(r["part"], r["id"]) for r in v1["hard"]] == [(2, 5)] and asked == [18.0],
       f"a no-footage shot with its OWN card (drawn on purpose - the page check passes it too) is never read as a placeholder on the "
       f"frames: only shot 5 is (round 4) ({v1['hard']}, {asked})")
    wj(p1p, pp0); os.utime(p1p, (T2, T2))
    pm = os.path.join(mp, "plan.json")
    pm0 = json.load(open(pm, encoding="utf-8"))
    pm2 = json.loads(json.dumps(pm0))
    pm2["shots"][4]["kind"] = "card"                             # (`review cards` after the final: shot 5 is a plan card now ...
    for s_ in pm2["shots"]:                                      #  ... and a retime moved every start)
        s_["start"] += 1.5
    wj(pm, pm2)
    asked = []
    CG.FRAME = lambda video, at: (asked.append(round(at, 2)), CARD)[1]
    v1 = V(MX, mfinal, frames=True)
    CG.FRAME = real_frame
    ok([(r["part"], r["id"]) for r in v1["hard"]] == [(1, 2), (2, 5)] and sorted(asked) == [6.0, 18.0],
       f"the project's plan changed after the final (`review cards`, a retime): the parts' kept plans decide - their kinds, their own "
       f"times (round 4) ({v1['hard']}, {sorted(asked)})")
    wj(pm, pm0)
    os.utime(pm, (T2, T2))
    asked = []
    CG.FRAME = lambda video, at: (asked.append(round(at, 2)), (CARD if at < 10 else b""))[1]
    v1 = V(MX, mfinal, frames=True)
    CG.FRAME = real_frame
    ok(v1["unchecked"] and [(r["part"], r["id"]) for r in v1["hard"]] == [(1, 2)] and any("could not be read" in w for w in v1["warn"]),
       f"a frame that cannot be read (past the end, an ffmpeg timeout) is never a pass: unchecked, said (round 4) ({v1['hard']}, "
       f"{v1['unchecked']})")
    mm2 = CG.message(MX, {"hard": [{"part": "2", "id": 5, "why": None, "words": "a"}, {"part": 1, "id": 2, "why": "frame", "words": "b"}],
                          "warn": [], "unchecked": False})
    ok("shot 5" in mm2 and "shot 2" in mm2 and f"render_parts {MX} --detach" in mm2 and "until it has ended" in mm2,
       f"a hand-edited stamp's rows (a part as text, no why) never crash the refusal; step 4 says to watch the render end (round 4)")
    rp2 = json.load(open(os.path.join(f"{mp}_p2", "sources.json"), encoding="utf-8"))
    rp2["5"] = CLIP(5)                                           # (an --only run rewrote part 2's files - shot 5 has footage in them -
    wj(os.path.join(f"{mp}_p2", "sources.json"), rp2)            #  then stopped: its part.mp4 and the final still show the card)
    asked = []
    CG.FRAME = lambda video, at: (asked.append(round(at, 2)), CARD)[1]
    v1 = V(MX, mfinal, frames=True)
    CG.FRAME = real_frame
    ok([r["why"] for r in v1["hard"]] == ["stale_final"] and not asked,
       f"a part's kept files newer than its render (an --only run that rewrote them, then stopped): never trusted as rendered - "
       f"the project's sources.json changed after the final too: refused, render again (round 4) ({[r['why'] for r in v1['hard']]}, "
       f"{asked})")
    st_ = os.stat(mfinal)
    wj(os.path.join(mp, "out", "cardgate.json"), {"video": f"{MX}.mp4", "size": st_.st_size, "mtime": st_.st_mtime, "ok": False,
                                                  "hard": [], "warn": [], "unchecked": [5], "at": time.time()})
    asked = []
    CG.FRAME = lambda video, at: (asked.append(round(at, 2)), CARD)[1]
    v1 = V(MX, mfinal, frames=True)
    CG.FRAME = real_frame
    ok([(r["id"], r["why"]) for r in v1["hard"]] == [(2, "frame")] and asked == [6.0],
       f"a stamp naming a part that is no part now (a re-split that never rendered): every no-footage shot of the project's plan is "
       f"read - never a silent pass (round 4) ({v1['hard']}, {asked})")
    os.remove(os.path.join(mp, "out", "cardgate.json"))
    st_ = os.stat(mfinal)
    wj(os.path.join(mp, "out", "cardgate.json"), {"video": f"{MX}.mp4", "size": st_.st_size, "mtime": st_.st_mtime, "ok": False,
                                                  "hard": [], "warn": [], "unchecked": [2], "at": time.time()})
    asked = []
    CG.FRAME = lambda video, at: (asked.append(round(at, 2)), CARD)[1]
    v1 = V(MX, mfinal, frames=True)
    CG.FRAME = real_frame
    ok([r["why"] for r in v1["hard"]] == ["stale_final"] and not asked,
       f"one untrusted part (an --only run that stopped) read on the project's files changed after ITS render, before the stamp (a "
       f"redo): refused, render again - never its old card shipped (round 5) ({[r['why'] for r in v1['hard']]}, {asked})")
    os.utime(os.path.join(mp, "sources.json"), (T2, T2))         # (the project's files older than part 2's render)
    asked = []
    CG.FRAME = lambda video, at: (asked.append(round(at, 2)), CARD)[1]
    v1 = V(MX, mfinal, frames=True)
    CG.FRAME = real_frame
    ok(not v1["hard"] and not asked, f"...the project's files older than its render: only ITS shots are read there - never part 1's "
                                     f"(checked at the join) - shot 5 has footage (round 5) ({v1['hard']}, {asked})")
    os.remove(os.path.join(mp, "out", "cardgate.json"))
    wj(os.path.join(mp, "out", "cardgate.json"), {"video": f"{MX}.mp4", "size": st_.st_size, "mtime": st_.st_mtime, "ok": False,
                                                  "hard": 1, "warn": True, "unchecked": [], "at": time.time()})
    try:
        v1, err = V(MX, mfinal, frames=True), None
    except Exception as e:                                       # noqa: BLE001
        v1, err = None, e
    ok(err is None and v1 is not None, f"a hand-edited stamp ('hard': 1, 'warn': true) never crashes the gate (round 5) ({err!r})")
    os.remove(os.path.join(mp, "out", "cardgate.json"))
    ok(CG._card_words({"type": "list", "items": 5}) == [] and CG._card_words({"type": "list", "items": ["Two", {"text": "Three"}]})
       == ["two", "three"], "a list card whose items are no list: no crash (round 5)")
    CG.FRAME = lambda video, at: CARD
    r1 = CG._frames(1, f"{mp}_p1", mfinal)
    CG.FRAME = lambda video, at: b""
    r2 = CG._frames(1, f"{mp}_p1", mfinal)
    CG.FRAME = real_frame
    ok(isinstance(r1, tuple) and len(r1[0]) == 1 and r1[1] == 0 and r2 == ([], 1),
       f"_frames gives its card rows AND how many frames it could not read - a card it saw is never thrown away (round 5) ({r1}, {r2})")

    # ------------------------------------------------------------------------------------------------------------------------
    print("5. not a long b-roll video")
    for slug_, f_ in (("_cgt_short", "shorts.json"), ("_cgt_hookdoc", "edit.json")):
        project(slug_, json.loads(json.dumps(S6)), {str(i): CLIP(i) for i in range(1, 7)}, [([1, 2, 3, 4, 5, 6], [card_el(1, DESC)], None)])
        wj(os.path.join(PROJ, slug_, f_), {})
    MADE.append("_cgt_noplan")
    os.makedirs(os.path.join(PROJ, "_cgt_noplan", "out"), exist_ok=True)
    ok(CG.verdict("_cgt_short") is None and CG.verdict("_cgt_hookdoc") is None and CG.verdict("_cgt_noplan") is None
       and CG.scan("_cgt_short") is None and CG.problem("_cgt_hookdoc") is None and CG.parts_problem("_cgt_noplan") is None,
       "a Shorts project, a hookdoc one and a project with no plan: None - never a stop")
    project("_cgt_rehook", json.loads(json.dumps(S6)), {str(i): CLIP(i) for i in range(1, 7)},
            [([1, 2, 3, 4, 5, 6], [card_el(1, DESC)], None)])
    wj(os.path.join(PROJ, "_cgt_rehook", "edit.json"), {"edit": [{"type": "x"}]})
    t_ed = os.path.getmtime(os.path.join(PROJ, "_cgt_rehook", "edit.json"))
    os.utime(os.path.join(PROJ, "_cgt_rehook", "plan.json"), (t_ed + 60, t_ed + 60))   # (re-made as a long video after the hook doc)
    ok(CG.applies("_cgt_rehook") and not CG.applies("_cgt_hookdoc"),
       "an edit.json OLDER than a long-form plan.json (a hook doc try, then the request re-made in another style): the gate applies "
       "- a hook doc's own edit.json still switches it off (2026-11-24)")

    # ------------------------------------------------------------------------------------------------------------------------
    print("6. the hooks: every finish and post path")
    reg = {str(i): CLIP(i) for i in range(1, 7)}
    reg["5"] = dict(NONE)
    HS = "_cgt_hook"
    hp = project(HS, json.loads(json.dumps(S6)), reg, [([1, 2, 3], [vid_el(1), vid_el(2, 4.0), vid_el(3, 8.0)], None),
                                                       ([4, 5, 6], [vid_el(4), card_el(5, DESC, 4.0), vid_el(6, 8.0)], None)])
    from studio import render_parts as RP, progress as PGS
    from studio import gtacue as GC
    calls, logs = {"render": [], "join": []}, []
    real = dict(render=RP._render, join=RP.join_parts, voice=RP.voice_problems, refresh=RP._refresh_parts, sweep=RP.sweep_tmp,
                pset=PGS.set, jp=GC.join_problem)
    RP._render = lambda slug, k, *a, **kw: (calls["render"].append(k), (k, True, 1.0))[1]
    RP.join_parts = lambda *a, **k: calls["join"].append(a)
    RP.voice_problems = lambda *a, **k: None
    RP._refresh_parts = lambda *a, **k: True
    RP.sweep_tmp = lambda *a, **k: (0, 0)
    PGS.set = lambda *a, **k: None
    GC.join_problem = lambda slug: None
    try:
        r_, out = quiet(RP._run, HS, None, 1, [2])
        ok(r_ is False and not calls["render"] and "STOPPED:" in out and "shot 5" in out,
           f"render_parts --only 2: STOPPED before any HyperFrames call (0 renders: {calls['render']})", out[-600:])
        r_, out = quiet(RP._run, HS, None, 1, [1])
        ok(r_ is False and not calls["render"] and "part 2 (not in this --only) still show them: add it: --only 1,2" in out,
           "  ...an --only run that leaves a part with a card out names it: --only 1,2", out[-600:])
        r_, out = quiet(RP.join_and_qc, HS, 2)
        ok(r_ is False and not calls["join"] and "STOPPED:" in out, f"join_and_qc: STOPPED - the parts are never joined ({calls['join']})")
    finally:
        RP._render, RP.join_parts, RP.voice_problems, RP._refresh_parts, RP.sweep_tmp = (real["render"], real["join"], real["voice"],
                                                                                          real["refresh"], real["sweep"])
        PGS.set, GC.join_problem = real["pset"], real["jp"]
    from app import jobs as J
    realj = (J.run_proc, J.stage, J.log, J.save, J.clean_parts, J.fill_empty, J.n_shots)
    J.run_proc = lambda j, args, **k: 0
    J.stage, J.log, J.save = (lambda j, *a, **k: None), (lambda j, m: logs.append(m)), (lambda j: None)
    J.clean_parts, J.fill_empty, J.n_shots = (lambda j: None), (lambda j: None), (lambda j: 20)
    try:
        jb = {"id": "x", "slug": HS, "options": {}, "stages": {"build": {"status": "done"}, "render": {"status": "done"}}}
        try:
            J.s_build(jb); raised = None
        except RuntimeError as e:
            raised = str(e)
        ok(raised and "shot 5" in raised and DESC in raised, f"the page pipeline's build: the pages just built are scanned - it raises, "
           f"nothing is rendered ({(raised or '')[:120]})")
        jb["parts"] = 2
        try:
            J.s_join(jb); raised = None
        except RuntimeError as e:
            raised = str(e)
        ok(raised and "press Resume" in raised and jb["stages"]["build"]["status"] == "pending"
           and jb["stages"]["render"]["status"] == "pending",
           f"the page pipeline's join: parts rendered before the update with a card - nothing joined, build + render back to pending, "
           f"'press Resume' ({(raised or '')[:140]})")
        realscan = CG.scan
        CG.scan = lambda slug: {}["no such key"]
        logs.clear()
        try:
            J.s_build({"id": "x", "slug": HS, "options": {}, "stages": {"build": {"status": "done"}, "render": {"status": "done"}}})
            raised = None
        except Exception as e:                                   # noqa: BLE001
            raised = f"{type(e).__name__}: {e}"
        finally:
            CG.scan = realscan
        ok(raised is None and any("[cards] the text-card check did not run" in m and "NOT checked" in m for m in logs),
           f"the page pipeline: a check that crashes says so in the job's own log - never a silent pass (2026-11-24 review) ({raised}, "
           f"{logs[-2:]})")
    finally:
        J.run_proc, J.stage, J.log, J.save, J.clean_parts, J.fill_empty, J.n_shots = realj
    os.makedirs(os.path.join(hp, "out"), exist_ok=True)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "color=c=gray:s=320x180:d=1", "-c:v", "libx264", "-pix_fmt",
                    "yuv420p", os.path.join(hp, "out", f"{HS}.mp4")], check=True)
    shutil.copy(os.path.join(hp, "out", f"{HS}.mp4"), os.path.join(hp, "out", f"{HS}_sd.mp4"))
    wj(os.path.join(hp, "job.json"), {"id": "cgt", "slug": HS, "status": "running", "options": {}, "stages": {}})
    jbytes = open(os.path.join(hp, "job.json"), "rb").read()
    from app import status as ST
    try:
        quiet(ST.main, ["done", HS, f"{HS}/out/{HS}_sd.mp4"]); code = 0
    except SystemExit as e:
        code = e.code
    ok(isinstance(code, str) and code.startswith(f"[cards] {HS} is not delivered:") and "shot 5" in code
       and open(os.path.join(hp, "job.json"), "rb").read() == jbytes,
       f"app.status done: exits with the refusal, job.json untouched ({str(code)[:100]})")
    from studio import videopost as VP
    rel = f"{HS}/out/{HS}_sd.mp4"
    d = VP.dry_run(rel)
    cl = [c for c in d["checks"] if c["id"].startswith("cards_")]
    ok(cl and cl[0]["id"] == "cards_left" and cl[0]["level"] == "bad" and cl[0]["p"] == {"n": 1, "ids": "5"} and d["level"] == "bad",
       f"the Post box: cards_left (FIX) - 1 shot, shot 5 ({cl})")
    pl = VP.plan(rel)
    try:
        VP.want(rel, by="chat"); wy = None
    except ValueError as e:
        wy = str(e)
    ok(not pl["ok"] and "not_ready" in pl["why"] and wy == "not_ready",
       f"its plan says not_ready, and a yes to the upload is refused: not_ready ({pl['why']}, {wy})")
    ok(VP._en("post.chk.cards_left", n=1, ids="5").startswith("1 shots still show a dark text card where footage should be (shots 5)"),
       "  the console's words for it (the page's en.json)")
    realv = CG.verdict
    CG.verdict = lambda slug, video=None, frames=False: (
        {"hard": [{"part": None, "id": 5, "why": "frame", "words": DESC}] if frames else [], "warn": [], "unchecked": not frames,
         "video": video})
    try:
        d = VP.dry_run(rel)
        cu = [c for c in d["checks"] if c["id"].startswith("cards_")]
        pl = VP.plan(rel)
    finally:
        CG.verdict = realv
    ok([c["id"] for c in cu] == ["cards_unchecked"] and cu[0]["level"] == "warn" and "not_ready" in pl["why"]
       and any(c["id"] == "cards_left" for c in pl["checks"]),
       f"made before the gate, its pages gone: the box WARNs (cards_unchecked); the plan looks at its frames and refuses one that "
       f"shows a card ({cu}, {pl['why']})")
    from studio import autopilot as AP
    realap = (AP.run_put, AP.state)
    AP.run_put = lambda r: r
    AP.state = lambda strict=False: {}
    try:
        r = {"id": "cgt-run", "slug": HS, "stage": "sound", "kind": "long", "render": "page"}
        AP._ready(r, rel, "sound pass done - ready to download")
        ok(r["stage"] == "error" and "not ready - 1 shot shows a text card where footage should be" in r.get("error", "")
           and "python -m studio.cardgate " + HS in r.get("error", "") and "video" not in r,
           f"Autopilot's ready card after the page's sound pass: never ready - the run fails with why ({r.get('error')})")
        jj = json.load(open(os.path.join(hp, "job.json"), encoding="utf-8"))
        wj(os.path.join(hp, "job.json"), dict(jj, status="done", video=rel))
        r2 = {"id": "cgt-run2", "slug": HS, "stage": "render", "kind": "long", "render": "claude", "created": time.time()}
        quiet(AP._step, r2, {}, False)
        ok(r2["stage"] == "error" and "not ready" in r2.get("error", "") and r2.get("stage") != "ready",
           f"...after a console render: never ready ({r2.get('error')})")
        os.makedirs(os.path.join(AP.D, "runs"), exist_ok=True)
        json.dump({"id": "cgt-run3", "slug": HS, "stage": "render", "kind": "long"}, open(os.path.join(AP.RUNS, "cgt-run3.json"), "w"))
        try:
            AP.done("cgt-run3", rel); why = None
        except SystemExit as e:
            why = str(e)
        ok(why and "cgt-run3 is not ready" in why, f"...`autopilot done <run> <video>`: refused ({why})")
    finally:
        AP.run_put, AP.state = realap

    # ------------------------------------------------------------------------------------------------------------------------
    print("6b. a held overlay and a holder's own cut")
    from studio import gtakit as GKK
    sh = [{"id": 1, "start": 0.0, "end": 3.0, "kind": "video", "template": {"type": "x"}},
          {"id": 2, "start": 3.0, "end": 5.5, "kind": "video"},
          {"id": 3, "start": 5.5, "end": 10.5, "_own_end": 8.0, "kind": "video"},   # (holds shot 4: its end stretched, its own cut 8.0)
          {"id": 4, "start": 8.0, "end": 10.5, "kind": "video", "template": {"type": "title"}, "_hold_by": 3}]
    rg = {"1": CLIP(1), "2": CLIP(2), "3": CLIP(3), "4": dict(NONE)}
    hh = GKK.span(sh, 0, "auto", rg, 0.4)
    hh0 = GKK.span([dict(s, end=s.get("_own_end", s["end"])) for s in sh], 0, "auto", rg, 0.4)
    ok(hh and abs(hh.room - 8.0) < 1e-6 and hh.cuts == hh0.cuts and abs(hh.room - hh0.room) < 1e-6,
       f"a held overlay's room ends at the last spanned shot's OWN cut (8.0) - never over the no-footage shot it holds, whose title "
       f"starts there (round 6; reaper_kit's parked card ran to 10.5) ({hh!r}, room {hh.room})")
    hm = GKK.span([{k_: v_ for k_, v_ in s.items() if k_ != "_own_end"} for s in sh], 0, "auto", rg, 0.4)
    ok(abs(hm.room - 10.5) < 1e-6, f"  ...without _own_end (main: nothing is stretched) the room is the shot's end, as before ({hm.room})")

    print("7. the frame reader")
    from PIL import Image
    cp, fp = os.path.join(TMP, "card.png"), os.path.join(TMP, "foot.png")
    im = Image.new("RGB", (1920, 1080), (11, 18, 32))
    for x in range(700, 1220):                                    # (the card's words and its accent rule: a few bright pixels)
        for y in range(500, 540):
            im.putpixel((x, y), (255, 255, 255))
    im.save(cp)
    Image.effect_noise((1920, 1080), 80).convert("RGB").point(lambda p: min(255, p + 60)).save(fp)
    dp = os.path.join(TMP, "dark.png")                            # (the learjet's callout template over a dark jet: mid-tones, no text)
    im = Image.new("RGB", (1920, 1080), (11, 18, 32))
    im.paste((110, 112, 118), (300, 400, 1500, 700))
    im.save(dp)
    pc, pf, pd_ = CG._frame(cp, 0.0), CG._frame(fp, 0.0), CG._frame(dp, 0.0)
    ok(len(pc) == 160 * 90 * 3 and CG.card_like(pc, (11, 18, 32)) and not CG.card_like(pf, (11, 18, 32))
       and not CG.card_like(pd_, (11, 18, 32)) and not CG.card_like(bytes([11, 18, 32]) * (160 * 90), (11, 18, 32)),
       "a dark card frame (its background + a little crisp text) is card-like; a busy picture is not, nor a dark one with a grey "
       "object in it (its mid-tones outnumber its bright pixels: a night shot, a template over a dark picture) - ffmpeg, 160x90")
except Exception as e:                                         # noqa: BLE001
    import traceback
    traceback.print_exc()
    ok(False, f"the selftest itself: {type(e).__name__}: {e}")
finally:
    for s_ in MADE:
        for d_ in glob.glob(os.path.join(PROJ, s_ + "*")):
            if os.path.basename(d_) == s_ or os.path.basename(d_).startswith(s_ + "_p"):
                shutil.rmtree(d_, ignore_errors=True)
    shutil.rmtree(TMP, ignore_errors=True)

if BAD:
    print(f"{len(BAD)} FAILED of {N[0]} checks:")
    for b in BAD:
        print("  - " + b)
    sys.exit(1)
print(f"ALL OK ({N[0]} checks)")
