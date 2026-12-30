"""Selftest: the render doctor never re-renders a dark DESIGNED frame as "lost while rendering" (studio.renderdoctor._ymax), never
takes a plan card for frozen footage, and never renders a part again when that cannot change it.

    .venv\\Scripts\\python.exe tools\\renderdoctor_design_selftest.py      -> "ALL OK (N checks)"

1. A real 8 s video made with ffmpeg in a temp folder: 2 s colour, 3 s white text on black (a dark title card), 3 s pure black (a lost
capture). diagnose() runs on it with the project lookups faked: only the pure black is a render loss.
2. footage(): a plan card over the clip it replaced (test 3: 26 cards over hard-miss clips), a template, a shot with no file = drawn.
3. A real 2-part project (22 s) like test 3's: a plan card whose sources.json entry still names its old clip, a black flash that is in
the shot's own clip, a freeze the render made (the clip plays fine there) and a clip that ran out. diagnose() reads the real video and
clips; fix() runs with the render / clean_cuts / fill faked: the card is never touched, the black flash in the film is never rendered
again unless clean_cuts re-cut its window, the part with the render loss is rendered ONCE (the same problem is never tried twice), and
doctor.md says which problems are left as they are.
4. Bug mwq3d8sq (an 8-min War Tech video on a 7.3 GB PC, ~45 min lost): a real 2-part project (28 s) with a photo held on over a
no-footage shot (6-13 s) and a template still + a 2nd still of the same photo on a hard cut (21-28 s) - both holds run past their own
shot - and one freeze the render made on moving footage (14.5 s, its clip plays fine). Before: the QC called both holds "frozen", the
doctor "frames lost while rendering" and it rendered parts, the whole video (its --only run refused: the timings changed), then parts
AGAIN - the whole render had cut the parts anew, so the same freeze had another part number. Now: the holds are design (QC held_at,
never the doctor's), the footage freeze is still caught and tried once, and after the whole render it is left as it is (one line: the
same seconds) - never rendered again. A problem left as it is in a part the last check did not look at stays in the report, by its
seconds (the parts numbered anew) - and so does one whose freeze starts 0.63 s after the part the last check re-read (a real 14 s
2-part fixture: that check reads the part + 1 s around it, only 0.37 s of the freeze - freezedetect needs 0.5 s; judged by its
start alone, the report was empty and the video called clean with the freeze still in it).
"""
import contextlib, io, json, os, shutil, subprocess, sys, tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from studio import renderdoctor as R

N = [0]


def ok(cond, what):
    N[0] += 1
    print(("  ok  " if cond else "FAILED: ") + what)
    if not cond:
        sys.exit(1)


def ff(*a):
    subprocess.run(["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", *a], check=True)


MOVE = "testsrc2=s=640x360:r=30:d={d}"                  # a scrolling pattern: never frozen, never black
CARD = ("color=c=black:s=640x360:r=30:d={d},drawbox=x=40:y=160:w=560:h=4:color=white:t=fill,"
        "drawbox=x=120:y=200:w=400:h=30:color=white@0.9:t=fill")
BLACK = "color=c=black:s=640x360:r=30:d={d}"
PHOTO = ("color=c=0x1d2b44:s=640x360:r=30:d={d},drawbox=x=170:y=90:w=300:h=180:color=0xb8a070:t=fill,"   # a still photo: holds
         "drawbox=x=60:y=300:w=520:h=6:color=white:t=fill")
ENC = ["-c:v", "libx264", "-preset", "veryfast", "-pix_fmt", "yuv420p", "-r", "30"]


def video(path, pieces):
    """pieces = [(source, seconds, freeze seconds after it)] -> one file"""
    fl, labels = [], []
    for k, (src, d, hold) in enumerate(pieces):
        fl.append(src.format(d=d) + (f",tpad=stop_mode=clone:stop_duration={hold}" if hold else "") + f",format=yuv420p,setsar=1[v{k}]")
        labels.append(f"[v{k}]")
    fl.append("".join(labels) + f"concat=n={len(pieces)}:v=1:a=0[o]")
    ff("-filter_complex", ";".join(fl), "-map", "[o]", *ENC, path)


def part1():
    d = tempfile.mkdtemp(prefix="yta_rdoc_")
    try:
        v = os.path.join(d, "final.mp4")
        fl = ("color=c=0x3060a0:s=640x360:d=2[a];color=c=black:s=640x360:d=3,drawbox=x=40:y=160:w=560:h=4:color=white:t=fill,"
              "drawbox=x=120:y=200:w=400:h=30:color=white@0.9:t=fill[b];color=c=black:s=640x360:d=3[c];[a][b][c]concat=n=3:v=1:a=0,"
              "format=yuv420p[o]")
        subprocess.run(["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", "-filter_complex", fl, "-map", "[o]", "-r", "30", v], check=True)
        ok(R._ymax(v, 3.5) >= R.DESIGN_YMAX and (R._ymax(v, 6.5) or 0) < 40, "a dark card with white lines reads bright, a lost frame reads black")
        ok(R._ymax(os.path.join(d, "nothing.mp4"), 1.0) is None, "no file -> no answer (the old behaviour)")
        saved = {k: getattr(R, k) for k in ("_parts", "_shots", "scan_parallel", "probe", "_write", "_proj")}
        try:
            R._parts = lambda slug: [{"k": 1, "start": 0.0, "end": 8.0, "dur": 8.0, "codec": "h264", "pix_fmt": "yuv420p", "size": "640x360",
                                      "fps": "30/1"}]
            R._shots = lambda slug: [{"id": 1, "start": 0.0, "end": 2.0, "video": True}, {"id": 2, "start": 2.0, "end": 8.0, "video": False}]
            R.scan_parallel = lambda video, joins: [{"kind": "black", "t0": 2.6, "t1": 4.9}, {"kind": "black", "t0": 5.0, "t1": 8.0}]
            R.probe = lambda video: {"dur": 8.0}
            R._write = lambda slug, rep: None
            R._proj = lambda slug, *p: os.path.join(d, *p)   # the disk check looks at the project folder
            rep = R.diagnose("doctor-selftest", video=v)
        finally:
            for k, f in saved.items():
                setattr(R, k, f)
        got = [(i["t0"], i["cause"]) for i in rep["issues"]]
        ok(got == [(5.0, "render")], f"only the pure black stretch is a render loss; the dark card is the design: {got}")
    finally:
        shutil.rmtree(d, ignore_errors=True)


def part2():
    clip = {"kind": "video", "file": "clips/1.mp4"}
    ok(R.footage({"kind": "video"}, clip), "a video shot with a clip = footage")
    ok(not R.footage({"kind": "card", "card": {"type": "statement", "text": "x"}}, clip),
       "a plan card is drawn, whatever sources.json still says about the clip it replaced (test 3)")
    ok(not R.footage({"kind": "video", "template": {"type": "value_plate"}}, clip), "a template shot is a graphic")
    ok(not R.footage({"kind": "video"}, {"kind": "card", "file": None}) and not R.footage({"kind": "video"}, None),
       "a shot fetch found nothing for (no file) is drawn as a card")
    ok(not R.footage({"kind": "image"}, {"kind": "image", "file": "clips/x.jpg"}), "a photo is not footage (its stills are design)")
    src = open(os.path.join(ROOT, "studio", "render_parts.py"), encoding="utf-8").read()
    ok("win = shot_windows(plan, reg, held_map(slug))" in src and 'foot = [(w["start"], w["end"], w["id"]) for w in win if w["video"]]' in src
       and [w["video"] for w in R.shot_windows({"shots": [{"id": 2, "start": 3, "kind": "card"}, {"id": 1, "start": 0, "kind": "video"}]},
                                               {"1": clip, "2": clip})] == [True, False],
       "render_parts' own frozen-footage check uses the same rule (shot_windows -> footage(): no card in its FROZEN FOOTAGE list)")
    cc = open(os.path.join(ROOT, "studio", "clean_cuts.py"), encoding="utf-8").read()
    ok(cc.count('s.get("kind") == "card"') == 2, "clean_cuts never re-cuts the old clip under a plan card (both loops)")


SLUG = "doctor-cards"


def project(d):
    """projects/doctor-cards (+ _p1, _p2) in d: 22 s, part 1 = 0-14 s (shots 1-3), part 2 = 14-22 s (shots 4-5)"""
    P = os.path.join(d, "projects", SLUG)
    os.makedirs(os.path.join(P, "clips"))
    os.makedirs(os.path.join(P, "out"))
    final = os.path.join(P, "out", f"{SLUG}.mp4")
    video(final, [(MOVE, 4, 0),                  # 0-4    shot 1 footage
                  (CARD, 5, 0),                  # 4-9    shot 2: a plan card, still - its old clip still in sources.json
                  (MOVE, 2, 0), (BLACK, 0.25, 0), (MOVE, 2.75, 0),   # 9-14 shot 3: a black flash at 11.0 that is in its own clip
                  (MOVE, 1.5, 1.1), (MOVE, 1.4, 0),                    # 14-18 shot 4: frozen 15.5-16.6, its clip plays fine there
                  (MOVE, 1.8, 2.2)])             # 18-22  shot 5: its 1 s clip ran out (frozen from 19.8)
    video(os.path.join(P, "clips", "1.mp4"), [(MOVE, 6, 0)])
    video(os.path.join(P, "clips", "2.mp4"), [(MOVE, 6, 0)])
    video(os.path.join(P, "clips", "3.mp4"), [(MOVE, 2.72, 0), (BLACK, 0.25, 0), (MOVE, 3, 0)])   # 0.3 + (11.0 - (9 - 0.42)) = 2.72
    video(os.path.join(P, "clips", "4.mp4"), [(MOVE, 6, 0)])
    video(os.path.join(P, "clips", "5.mp4"), [(MOVE, 1, 0)])
    video(os.path.join(P, "clips", "5b.mp4"), [(MOVE, 6, 0)])
    shots = [{"id": 1, "start": 0.0, "kind": "video", "queries": ["a"]},
             {"id": 2, "start": 4.0, "kind": "card", "card": {"type": "statement", "text": "A card"}, "queries": ["b"]},
             {"id": 3, "start": 9.0, "kind": "video", "queries": ["c"]},
             {"id": 4, "start": 14.0, "kind": "video", "queries": ["d"]},
             {"id": 5, "start": 18.0, "kind": "video", "queries": ["e"]}]
    reg = {str(k): {"kind": "video", "file": f"clips/{k}.mp4", "from": 0, "to": 6, "title": f"clip {k}"} for k in range(1, 6)}
    json.dump({"shots": shots}, open(os.path.join(P, "plan.json"), "w", encoding="utf-8"))
    json.dump(reg, open(os.path.join(P, "sources.json"), "w", encoding="utf-8"))
    json.dump({"duration": 21.6, "words": []}, open(os.path.join(P, "words.json"), "w", encoding="utf-8"))
    json.dump({"parts": 2}, open(os.path.join(P, "parts.json"), "w", encoding="utf-8"))
    for k, (a, b, ids) in enumerate([(0, 14, [1, 2, 3]), (14, 22, [4, 5])], 1):
        pp = os.path.join(d, "projects", f"{SLUG}_p{k}")
        os.makedirs(os.path.join(pp, "out"))
        ff("-ss", str(a), "-t", str(b - a), "-i", final, *ENC, os.path.join(pp, "out", "part.mp4"))
        json.dump({"shots": [dict(s, start=s["start"] - a) for s in shots if s["id"] in ids]}, open(os.path.join(pp, "plan.json"), "w", encoding="utf-8"))
    return P


def part3():
    from studio import render_parts as RP, clean_cuts as CC, review as RV
    d = tempfile.mkdtemp(prefix="yta_rdoc3_")
    saved = {"proj": R._proj, "run": RP.run, "cc": CC.run, "fill": RV.fill}
    try:
        P = project(d)
        R._proj = lambda slug, *p: os.path.join(d, "projects", slug, *p)
        sh = {s["id"]: s for s in R._shots(SLUG)}
        ok(sh[1]["video"] and not sh[2]["video"] and sh[2]["clip"] is None and sh[5]["stop"] == 22.0,
           "the plan card is not footage although sources.json still names its old clip; the last shot ends with the voice + 0.4 s")
        rep = R.diagnose(SLUG)
        got = [(i["t0"], i["kind"], i["shot"], i["cause"], bool(i.get("ran_out"))) for i in rep["issues"]]
        ok(not any(i["shot"] == 2 for i in rep["issues"]), f"the plan card holding still (4-9 s) is design, never frozen footage: {got}")
        ok([g[1:] for g in got] == [("black", 3, "shot", False), ("frozen", 4, "render", False), ("frozen", 5, "shot", True)]
           and all(abs(g[0] - t) < 0.2 for g, t in zip(got, (11.0, 15.5, 19.8))),
           f"the black flash is in shot 3's own clip, shot 4's clip plays fine where the render froze, shot 5's clip ran out: {got}")
        ok("source film is black there itself" in rep["issues"][0]["why"] and "clip plays fine there" in rep["issues"][1]["why"],
           "each why says it in plain words")

        def scenario(recut):
            json.dump({str(k): {"kind": "video", "file": f"clips/{k}.mp4", "from": 0, "to": 6, "title": f"clip {k}"} for k in range(1, 6)},
                      open(os.path.join(P, "sources.json"), "w", encoding="utf-8"))
            calls = {"run": [], "cc": 0, "fill": []}

            def fake_run(slug, parts=None, jobs=None, only=None, doctor=True):
                calls["run"].append((tuple(only or ()), jobs))
                return True

            def fake_cc(slug, apply=False):
                calls["cc"] += 1
                return ([(3, "re-cut from source", 2.0)] if recut else []), ([] if recut else [(3, 9.0, 2.0, 5.4, "clip 3")])

            def fake_fill(slug, targets):
                calls["fill"].append(list(targets))
                reg = json.load(open(os.path.join(P, "sources.json"), encoding="utf-8"))
                for t in targets:
                    reg[str(t)] = {"kind": "video", "file": "clips/5b.mp4", "from": 0, "to": 6, "title": "another clip", "reused_from": 1}
                json.dump(reg, open(os.path.join(P, "sources.json"), "w", encoding="utf-8"))
            RP.run, CC.run, RV.fill = fake_run, fake_cc, fake_fill
            return R.fix(SLUG), calls

        rep, calls = scenario(recut=False)
        ok(calls["fill"] == [[5]], f"review fill only for the clip that ran out - never the card, never shot 4's good clip: {calls['fill']}")
        ok(calls["run"] == [((2,), 1)],
           f"rendered again: part 2 ONCE (shot 5 refilled + shot 4's render loss, one at a time); part 1 never - its black flash is in "
           f"the film and clean_cuts could not re-cut it; nothing tried twice: {calls['run']}")
        left = [(i["shot"], bool(i.get("left"))) for i in rep["issues"]]
        ok(len(rep["issues"]) == 3 and all(x for _, x in left), f"the 3 problems still in the video are all 'left as it is': {left}")
        md = open(os.path.join(P, "out", "doctor.md"), encoding="utf-8").read()
        ok(md.count("LEFT AS IT IS") == 3 and "another window or clip" in md and "once more would not change it" in md,
           "doctor.md says what is left and why (in the shot's own clip / still there after a re-render)")
        ok("3 left as they are" in R.summary(rep), "the summary line counts them: " + R.summary(rep)[:150])
        rep, calls = scenario(recut=True)
        ok(sorted(calls["run"]) == [((1,), None), ((2,), 1)],
           f"clean_cuts re-cut shot 3's window -> its part 1 IS rendered again (normal), part 2 once (one at a time): {calls['run']}")
    finally:
        R._proj, RP.run, CC.run, RV.fill = saved["proj"], saved["run"], saved["cc"], saved["fill"]
        shutil.rmtree(d, ignore_errors=True)


STILLS = "doctor-stills"
WT = [{"id": 1, "start": 0.0, "kind": "video"}, {"id": 2, "start": 3.0, "kind": "video"},
      {"id": 3, "start": 6.0, "kind": "image"},                   # a photo (its still_hold) ...
      {"id": 4, "start": 10.0, "kind": "video"},                  # ... held on over a no-footage shot with no words (hf_build)
      {"id": 5, "start": 13.0, "kind": "video"},                  # footage: the render lost frames 14.5-15.7 (its clip plays fine)
      {"id": 6, "start": 17.0, "kind": "video"},
      {"id": 7, "start": 21.0, "kind": "image", "template": {"type": "wt_hero", "headline": "SM-6 INTERCEPTOR", "red": "SM-6"}},
      {"id": 8, "start": 25.0, "kind": "image"}]                  # a 2nd still of the same photo, on a hard cut (cuts_only)


def wt_parts(d, cuts):
    """the render parts of projects/doctor-stills cut from its final video: [(start, end, shot ids)] -> the _pK folders + parts.json"""
    P = os.path.join(d, "projects", STILLS)
    for k, (a, b, ids) in enumerate(cuts, 1):
        pp = os.path.join(d, "projects", f"{STILLS}_p{k}")
        shutil.rmtree(pp, ignore_errors=True)
        os.makedirs(os.path.join(pp, "out"))
        ff("-ss", str(a), "-t", str(b - a), "-i", os.path.join(P, "out", f"{STILLS}.mp4"), *ENC, os.path.join(pp, "out", "part.mp4"))
        json.dump({"shots": [dict(s, start=s["start"] - a) for s in WT if s["id"] in ids]},
                  open(os.path.join(pp, "plan.json"), "w", encoding="utf-8"))
    json.dump({"parts": len(cuts)}, open(os.path.join(P, "parts.json"), "w", encoding="utf-8"))


def part4():
    from studio import render_parts as RP, clean_cuts as CC, review as RV
    W = [{"id": 1, "start": 0, "end": 6, "video": True}, {"id": 3, "start": 6, "end": 10, "video": False},
         {"id": 4, "start": 10, "end": 13, "video": False}, {"id": 5, "start": 13, "end": 17, "video": True}]
    ok(R.design_freeze(W, 6.0, 10.0) and R.design_freeze(W, 6.0, 13.0) and R.design_freeze(W, 6.0, 13.4),
       "a still holding in its own shot, and held on over the next drawn shot (a no-footage shot holds it) = the design")
    ok(not R.design_freeze(W, 6.0, 14.2) and not R.design_freeze(W, 14.5, 15.7) and not R.design_freeze(W, 2.0, 7.0),
       "a freeze that runs on into footage, one inside footage, one that starts in footage = still a problem")
    P_ = lambda f, u=None, t="a photo": {"file": f, "url": u, "title": t}
    W2 = [{"id": 1, "start": 0, "end": 6, "video": False, "pic": P_("media/shot_1.jpg", "https://x.org/a.jpg")},
          {"id": 2, "start": 6, "end": 10, "video": False, "pic": P_("media/shot_2.jpg", "https://x.org/b.jpg")},
          {"id": 3, "start": 10, "end": 14, "video": False, "pic": P_("media/shot_3.jpg", "https://x.org/b.jpg")},
          {"id": 4, "start": 14, "end": 18, "video": False, "pic": None},
          {"id": 5, "start": 18, "end": 22, "video": False, "pic": P_("media/shot_5.jpg", None, "The Battle Of Midway 1942")},
          {"id": 6, "start": 22, "end": 26, "video": False, "pic": P_("media/shot_6.jpg", None, "File:The_Battle_of_Midway_1942.jpg")}]
    ok(not R.design_freeze(W2, 1.0, 7.5) and R.design_freeze(W2, 7.0, 12.0) and R.design_freeze(W2, 11.0, 16.0)
       and R.design_freeze(W2, 19.0, 24.0) and R.design_freeze(W2, 1.0, 5.5),
       "a freeze from photo A into photo B = lost frames (a problem); into the same picture (its url, its named title) or a shot "
       "holding one, or inside its own shot = the design (the War Tech review, 2026-11-24)")
    W3 = [{"id": 1, "start": 0, "end": 6, "video": False, "pic": {"shot": 1}},
          {"id": 2, "start": 6, "end": 10, "video": False, "pic": {"shot": 2}}]
    ok(not R.design_freeze(W3, 1.0, 7.5) and R.design_freeze(W3, 1.0, 5.5),
       "card -> card, a template -> another drawing: each its own picture - a freeze across the cut is lost frames (round 2)")
    pl3 = {"shots": [{"id": 1, "start": 0.0, "kind": "image"}, {"id": 2, "start": 6.0, "kind": "video"},
                     {"id": 3, "start": 10.0, "kind": "image"}, {"id": 4, "start": 14.0, "kind": "video", "template": {"type": "x"}}]}
    rg3 = {"1": {"kind": "image", "file": "media/shot_1.jpg", "url": "https://x.org/a.jpg", "platform": "wikimedia"},
           "3": {"kind": "image", "file": "media/shot_3.jpg", "url": "https://x.org/b.jpg", "title": "A page about ships and planes",
                 "platform": "web"},
           "4": {"kind": "video", "file": "clips/4.mp4"}}
    w3h, w3n = R.shot_windows(pl3, rg3, {"2": 1}), R.shot_windows(pl3, rg3)
    ok(R.design_freeze(w3h, 1.0, 7.5) and not R.design_freeze(w3h, 7.0, 11.5) and R.design_freeze(w3n, 7.0, 11.5)
       and w3h[2]["pic"]["title"] is None and w3h[3]["pic"] == {"shot": 4},
       "a held shot shows its OWNER's picture (hf/holds.json): photo A held, then photo B frozen across the cut = lost frames; "
       "without the note it holds one (lenient); a web picture's page title is never its name; a template over a clip is its "
       "own picture (round 2)")
    d4 = tempfile.mkdtemp(prefix="yta_rdoc_held_")
    p0 = R._proj
    try:
        os.makedirs(os.path.join(d4, "projects", "_held", "clips"))
        os.makedirs(os.path.join(d4, "projects", "_held_p1", "hf"))
        json.dump({"shots": [{"id": 3, "start": 0.0, "kind": "video"}, {"id": 4, "start": 4.0, "kind": "video"},
                             {"id": 5, "start": 8.0, "kind": "image"}]},
                  open(os.path.join(d4, "projects", "_held", "plan.json"), "w", encoding="utf-8"))
        json.dump({"3": {"kind": "video", "file": "clips/3.mp4", "from": 0, "to": 9},
                   "4": {"platform": "none", "file": None, "kind": "card"},
                   "5": {"kind": "image", "file": "media/shot_5.jpg"}},
                  open(os.path.join(d4, "projects", "_held", "sources.json"), "w", encoding="utf-8"))
        json.dump({"duration": 12.0, "words": []}, open(os.path.join(d4, "projects", "_held", "words.json"), "w", encoding="utf-8"))
        json.dump({"parts": 1}, open(os.path.join(d4, "projects", "_held", "parts.json"), "w", encoding="utf-8"))
        json.dump({"held": {"4": 3}, "backdrop": []}, open(os.path.join(d4, "projects", "_held_p1", "hf", "holds.json"), "w",
                                                          encoding="utf-8"))
        R._proj = lambda slug, *p: os.path.join(d4, "projects", slug, *p)
        try:
            sh4 = R._shots("_held")
            crash4 = None
        except Exception as e:                                   # noqa: BLE001
            sh4, crash4 = [], f"{type(e).__name__}: {e}"
    finally:
        R._proj = p0
        shutil.rmtree(d4, ignore_errors=True)
    w4 = {w["id"]: w for w in sh4}
    ok(crash4 is None and w4.get(4, {}).get("video") is True and w4.get(4, {}).get("clip") is None
       and str(w4.get(3, {}).get("clip") or "").endswith("3.mp4"),
       f"a NOTHING FOUND shot held by a clip (hf/holds.json of part 1): footage, its own clip none - the doctor never "
       f"crashes on it (round 4) ({crash4 or [(k, w.get('video'), bool(w.get('clip'))) for k, w in w4.items()]})")
    ok(R._same({"kind": "frozen", "part": 1, "t0": 14.47}, {"kind": "frozen", "part": 2, "t0": 14.5})
       and not R._same({"kind": "frozen", "part": 1, "t0": 14.5}, {"kind": "black", "part": 1, "t0": 14.5})
       and not R._same({"kind": "frozen", "part": 1, "t0": 14.5}, {"kind": "frozen", "part": 1, "t0": 15.1}),
       "the same problem = the same kind at the same seconds, whatever part number a new split gave it")
    d = tempfile.mkdtemp(prefix="yta_rdoc4_")
    saved = {"proj": R._proj, "run": RP.run, "cc": CC.run, "fill": RV.fill, "diag": R.diagnose, "write": R._write}
    try:
        P = os.path.join(d, "projects", STILLS)
        os.makedirs(os.path.join(P, "clips"))
        os.makedirs(os.path.join(P, "out"))
        final = os.path.join(P, "out", f"{STILLS}.mp4")
        video(final, [(MOVE, 3, 0), (MOVE, 3, 0), (PHOTO, 7, 0), (MOVE, 1.5, 1.2), (MOVE, 1.3, 0), (MOVE, 4, 0), (PHOTO, 7, 0)])
        for k in (1, 2, 5, 6):
            video(os.path.join(P, "clips", f"{k}.mp4"), [(MOVE, 6, 0)])
        reg = {str(k): {"kind": "video", "file": f"clips/{k}.mp4", "from": 0, "to": 6, "title": f"clip {k}"} for k in (1, 2, 5, 6)}
        reg.update({str(k): {"kind": "image", "file": f"media/shot_{k}.jpg", "from": 0, "to": 0, "title": "a photo",
                             **({"url": "https://commons.example/sm6.jpg"} if k in (7, 8) else {})}   # (7, 8: ONE photo - its url,
                    for k in (3, 7, 8)})                                                             #  the War Tech review)
        json.dump({"style": "wartech", "cuts_only": True, "shots": WT}, open(os.path.join(P, "plan.json"), "w", encoding="utf-8"))
        json.dump(reg, open(os.path.join(P, "sources.json"), "w", encoding="utf-8"))
        json.dump({"duration": 27.6, "words": []}, open(os.path.join(P, "words.json"), "w", encoding="utf-8"))
        wt_parts(d, [(0, 17, [1, 2, 3, 4, 5]), (17, 28, [6, 7, 8])])
        R._proj = lambda slug, *p: os.path.join(d, "projects", slug, *p)
        win = R.shot_windows({"shots": WT}, reg)
        q = RP.qc(final, [(w["start"], w["end"], w["id"]) for w in win if w["video"]], win)
        ff_ = q["frozen_footage"]
        ok(q["frozen_at"] == [] and [round(x) for x in q["held_at"]] == [6, 21] and len(ff_) == 1 and ff_[0][1] == 5
           and abs(ff_[0][0] - 14.5) < 0.2,
           f"the final QC: both holds are the design (held at {q['held_at']}), the footage freeze is still frozen footage ({ff_}) - "
           f"the doctor still starts for it (frozen at {q['frozen_at']})")
        rep = R.diagnose(STILLS)
        got = [(i["t0"], i["shot"], i["cause"]) for i in rep["issues"]]
        ok(len(got) == 1 and got[0][1:] == (5, "render") and abs(got[0][0] - 14.5) < 0.2 and "clip plays fine there" in rep["issues"][0]["why"],
           f"the doctor: the holds are never 'frames lost while rendering'; the freeze on moving footage still is: {got}")
        calls, state = [], {"whole": False}

        def fake_run(slug, parts=None, jobs=None, only=None, doctor=True):
            calls.append((tuple(only or ()), jobs))
            if only and not state["whole"]:
                return False                                      # STOPPED: the shot timings changed since the last full render
            if not only:                                          # the whole render cuts the parts anew (a low-RAM PC's smaller
                state["whole"] = True                             # parts): the same freeze is in part 2 now
                wt_parts(d, [(0, 3, [1]), (3, 17, [2, 3, 4, 5]), (17, 28, [6, 7, 8])])
            return True
        RP.run, CC.run = fake_run, (lambda slug, apply=False: ([], []))
        RV.fill = lambda slug, targets: calls.append(("fill", tuple(targets)))
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            rep = R.fix(STILLS)
        print("\n".join("        " + x for x in out.getvalue().splitlines()))
        ok(calls == [((1,), 1), ((), None)],
           f"rendered again: part 1 one at a time (refused - the timings changed), then the whole video; never the holds, never parts "
           f"again for the same freeze in its new part 2: {calls}")
        said = [x for x in out.getvalue().splitlines() if "left as it is" in x]
        ok(len(said) == 1 and "frozen at 14.5 s" in said[0] and "same seconds" in said[0] and "once more would not change it" in said[0],
           f"one plain line says so and the doctor goes on: {said}")
        md = open(os.path.join(P, "out", "doctor.md"), encoding="utf-8").read()
        ok(len(rep["issues"]) == 1 and rep["issues"][0].get("left") and md.count("LEFT AS IT IS") == 1
           and "| 6.0-" not in md and "| 21.0-" not in md, "doctor.md: the footage freeze is left as it is, the holds are not in it")
        # a problem left as it is stays in the report by its SECONDS when the last check looked at other parts (numbered anew)
        def rp(cuts, issues):
            return {"video": os.path.join(d, "projects", "x", "out", "x.mp4"), "duration": 28.0, "issues": issues, "mismatched_parts": [],
                    "parts": [{"k": k, "start": a, "end": b, "dur": b - a} for k, (a, b) in enumerate(cuts, 1)], "ram_gb": 7.3,
                    "free_gb": 50.0, "counts": R._counts(issues)}

        def iss(kind, t0, part, cause, shot):
            return {"kind": kind, "t0": t0, "t1": t0 + 1.0, "len": 1.0, "part": part, "shot": shot, "cause": cause, "why": cause,
                    "fix_parts": [part]}
        a_, b_ = iss("black", 20.0, 2, "shot", 7), iss("frozen", 5.0, 1, "render", 2)   # (a black cut in shot 7's own clip: left)
        seq, looked = [rp([(0, 10), (10, 28)], [b_, a_]),                              # the parts as first cut, then numbered anew:
                       rp([(0, 3), (3, 12), (12, 28)], [iss("frozen", 5.0, 2, "render", 2), iss("frozen", 8.0, 2, "render", 3),
                                                         iss("black", 20.0, 3, "shot", 7)]),   # + a new freeze at 8 s
                       rp([(0, 3), (3, 12), (12, 28)], [iss("frozen", 5.0, 2, "render", 2)])], []
        R.diagnose = lambda slug, video=None, only_parts=None: looked.append(only_parts) or seq.pop(0)
        R._write = lambda slug, rep: None
        calls[:], state["whole"] = [], False

        def scripted_run(slug, parts=None, jobs=None, only=None, doctor=True):
            calls.append((tuple(only or ()), jobs))
            state["whole"] = state["whole"] or not only          # (--only refused until the whole video was rendered again)
            return state["whole"]
        RP.run = scripted_run
        with contextlib.redirect_stdout(io.StringIO()):
            rep = R.fix("x")
        ok(calls == [((1,), 1), ((), None), ((2,), 1)] and looked == [None, None, {2}],
           f"after the whole render: the new freeze (8 s) is rendered, the unchanged one (5 s) is not: {calls}, checked {looked}")
        ok([(i["t0"], bool(i.get("left"))) for i in rep["issues"]] == [(5.0, True), (20.0, True)],
           "the black cut left in round 1 (its part 2 of the first split) stays in the report: its seconds were not checked again "
           f"(the last check: the new part 2, 2-13 s): {[(i['t0'], i['part'], bool(i.get('left'))) for i in rep['issues']]}")
    finally:
        R._proj, RP.run, CC.run, RV.fill = saved["proj"], saved["run"], saved["cc"], saved["fill"]
        R.diagnose, R._write = saved["diag"], saved["write"]
        shutil.rmtree(d, ignore_errors=True)


EDGE = "doctor-edge"


def part4_left_edge():
    """a problem left as it is whose freeze starts 0.6-0.7 s after the end of the part the last check re-read: that check reads the
    part + 1 s around it and freezedetect needs 0.5 s of a freeze inside it - it holds the freeze's start, never the freeze. Judged by
    its start alone, the problem was dropped from the report and the video called clean, the freeze still in it (review of the fix)."""
    from studio import render_parts as RP, clean_cuts as CC, review as RV
    d = tempfile.mkdtemp(prefix="yta_rdoc4e_")
    saved = {"proj": R._proj, "run": RP.run, "cc": CC.run, "fill": RV.fill, "diag": R.diagnose}
    try:
        P = os.path.join(d, "projects", EDGE)
        os.makedirs(os.path.join(P, "clips"))
        os.makedirs(os.path.join(P, "out"))
        final, fixed = os.path.join(P, "out", f"{EDGE}.mp4"), os.path.join(d, "fixed.mp4")
        tail = [(MOVE, 0.65, 1.5), (MOVE, 3.82, 0)]          # shot 3 (8-14 s, part 2): A frozen 8.63-10.17 s - in its own clip
        video(final, [(MOVE, 4, 0), (MOVE, 1.5, 1.2), (MOVE, 1.3, 0)] + tail)   # shot 2 (4-8 s): B frozen 5.47-6.7 s (render loss)
        video(fixed, [(MOVE, 4, 0), (MOVE, 4, 0)] + tail)     # part 1 rendered again: B is gone, A is not
        video(os.path.join(P, "clips", "m.mp4"), [(MOVE, 6, 0)])                # shots 1 + 2: their clip plays fine
        video(os.path.join(P, "clips", "3.mp4"), [(MOVE, 1.32, 1.6), (MOVE, 6, 0)])   # still at 0.3 + (8.63 - (8 - 0.42)) = 1.35 s
        shots = [{"id": k, "start": 4.0 * (k - 1), "kind": "video"} for k in (1, 2, 3)]
        reg = {str(k): {"kind": "video", "file": f"clips/{'3' if k == 3 else 'm'}.mp4", "from": 0, "to": 6, "title": f"clip {k}"}
               for k in (1, 2, 3)}
        json.dump({"shots": shots}, open(os.path.join(P, "plan.json"), "w", encoding="utf-8"))
        json.dump(reg, open(os.path.join(P, "sources.json"), "w", encoding="utf-8"))
        json.dump({"duration": 13.6, "words": []}, open(os.path.join(P, "words.json"), "w", encoding="utf-8"))
        json.dump({"parts": 2}, open(os.path.join(P, "parts.json"), "w", encoding="utf-8"))
        for k, (a, b) in enumerate([(0, 8), (8, 14)], 1):
            pp = os.path.join(d, "projects", f"{EDGE}_p{k}")
            os.makedirs(os.path.join(pp, "out"))
            ff("-ss", str(a), "-t", str(b - a), "-i", final, *ENC, os.path.join(pp, "out", "part.mp4"))
            json.dump({"shots": [dict(s, start=s["start"] - a) for s in shots if a <= s["start"] < b]},
                      open(os.path.join(pp, "plan.json"), "w", encoding="utf-8"))
        R._proj = lambda slug, *p: os.path.join(d, "projects", slug, *p)
        calls, seen = [], []

        def fake_run(slug, parts=None, jobs=None, only=None, doctor=True):
            calls.append((tuple(only or ()), jobs))
            shutil.copyfile(fixed, final)                         # the re-render fixed B
            return True

        def diag(slug, video=None, only_parts=None):             # the real check, its reads noted
            r = saved["diag"](slug, video, only_parts)
            seen.append((only_parts, [(i["t0"], i["t1"], i["part"], i["shot"], i["cause"]) for i in r["issues"]]))
            return r
        RP.run, CC.run, R.diagnose = fake_run, (lambda slug, apply=False: ([], [])), diag
        RV.fill = lambda slug, targets: calls.append(("fill", tuple(targets)))
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            rep = R.fix(EDGE)
        print("\n".join("        " + x for x in out.getvalue().splitlines()))
        end1 = rep["parts"][0]["end"]
        first = seen[0][1] if seen else []
        a_ = first[-1] if len(first) == 2 else None
        ok(len(first) == 2 and first[0][2:] == (1, 2, "render") and abs(first[0][0] - 5.47) < 0.2 and a_[2:] == (2, 3, "shot")
           and 0.6 <= a_[0] - end1 <= 0.7 and a_[1] > end1 + 1,
           f"the fixture: B lost while rendering in part 1, A in shot 3's own clip starting {a_ and round(a_[0] - end1, 2)} s after "
           f"part 1's end (0-{end1} s) - part 1's re-read window holds less than 0.5 s of it: {first}")
        ok(calls == [((1,), 1)] and [s[0] for s in seen] == [None, {1}] and seen[1][1] == [],
           f"part 1 rendered again once, one at a time (B gone); the last check re-read part 1 + 1 s only and saw nothing: {calls}, {seen[1:]}")
        md = open(os.path.join(P, "out", "doctor.md"), encoding="utf-8").read()
        still = [round(e["t0"], 2) for e in R.scan(final, 7.0, 12.0) if e["kind"] == "frozen" and abs(e["t0"] - a_[0]) < 0.1]
        ok([(i["t0"], i["part"], bool(i.get("left"))) for i in rep["issues"]] == [(a_[0], 2, True)] and md.count("LEFT AS IT IS") == 1
           and "Clean" not in md and "1 left as they are" in R.summary(rep) and still,
           f"A stays in the report, LEFT AS IT IS - never 'clean' while the freeze is still in the video (frozen at {still}): "
           f"{R.summary(rep)[:100]}")
    finally:
        R._proj, RP.run, CC.run, RV.fill, R.diagnose = saved["proj"], saved["run"], saved["cc"], saved["fill"], saved["diag"]
        shutil.rmtree(d, ignore_errors=True)


def main():
    print("1. dark designed frames")
    part1()
    print("2. what is footage")
    part2()
    print("3. a test-3 project: the card, a black cut in the film, a render loss, a clip that ran out")
    part3()
    print("4. bug mwq3d8sq (War Tech): stills held past their own cut are design; an unchanged freeze is never rendered again")
    part4()
    part4_left_edge()
    print(f"ALL OK ({N[0]} checks)")


if __name__ == "__main__":
    main()
