"""Sound design shared by several designers + the doubled-sound and short-bed fixes - dry run (no agent, no YouTube, no render, no
download): every project lives in a temp folder, the library is a copy of the shipped free CC0 pack, the music a 12-s tone made with
ffmpeg and the "videos" tiny ffmpeg test clips.

  .venv\\Scripts\\python.exe tools\\sound_ranges_selftest.py        -> "ALL OK (N checks)" or the first failed check

What it checks (2026-10-31):
1. THE SPLIT of a 10-min long-form video: `brief` still writes brief.md + cuts.json exactly as one designer gets them, plus
   ranges.json and brief.r1-3.md - every boundary a picture cut near T*k/3 after a pause in the voice; each range brief holds its own
   slice (sentences, word times, on-screen events, cuts) + the neighbours' moments around it marked as context + the unchanged rules,
   engine notes, member's rules and library + ONE SFX family and ONE music piece for every designer, a moment budget, the guard band
   and its own output file; the launch line names N agents at once + merge; `--ranges 1` clears an older split; auto never splits.
2. `check --part r<k>`: cues outside the part, a whoosh in the guard band, a "music" key, music marks outside the part, another family.
3. `merge`: NOT DONE (nothing written) / bad json; dropped cues (outside their part, a file not on this PC, a vol that is no number);
   the seams: the same moment twice, a 4th sound at once, the same file within 30 s (swapped for another of its kind), a 5-s window
   with a 4th moment (whooshes first), the whole video's 2-s average, risers capped with the paid-off ones kept; ONE music object with
   every part's stops / lifts ("@word" read after the part's start); the old cues.json kept; check runs.
4. THE DOUBLED SOUND: the engine's own effects on the part pages (hf_build's fx tags) / a stickman scene's "auto" sounds are counted;
   apply stops on them (--force mixes); auto mixes voice + music only and says why; app.jobs.env builds every Autopilot request with
   them off; render_parts builds a console request with them off (full render and --only); Autopilot's ready card says it.
5. THE SHORT MUSIC BED: a 12-s piece under a 40-s video plays again (crossfaded) to the end; a stop after the piece's own end works.
6. PARALLEL SAFETY: 4 processes adding sounds to library/sfx_web/INDEX.json at once lose none; PEAKS.json is merged + written whole.
7. The page's estimate and the console's SOUND block for the split designers; the command line (--ranges / --part / merge)."""
import contextlib, glob, inspect, io, json, os, re, shutil, subprocess, sys, tempfile

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
for k in ("YTA_NO_EARS", "YTA_EARS_LISTEN", "YTA_NO_AUTO_SFX"):
    os.environ.pop(k, None)
os.environ["YTA_NO_EARS"] = "1"                                    # the optional listening layer stays out of this test
TMP = tempfile.mkdtemp(prefix="sound_ranges_selftest_")
PROJ = os.path.join(TMP, "projects"); os.makedirs(PROJ)
os.environ["YTA_AUTOPILOT_DIR"] = os.path.join(TMP, "autopilot")

from studio import sounddesign as SDN                              # noqa: E402
LIB = os.path.join(ROOT, "library", "sfx")
SFX = os.path.join(TMP, "sfx")                                     # the free CC0 pack only (+ the shipped index files)
os.makedirs(SFX)
for f in os.listdir(LIB):
    if f in ("INDEX.json", "INDEX_META.json") or (f.endswith(".wav") and SDN.family(f) == "cc0"):
        shutil.copy(os.path.join(LIB, f), os.path.join(SFX, f))
SDN.P = lambda slug, *a: os.path.join(PROJ, SDN._proj(slug), *a)
SDN.SFX, SDN.WEB, SDN.LOCAL, SDN.MUSIC = SFX, os.path.join(TMP, "sfx_web"), os.path.join(TMP, "sfx_local"), os.path.join(TMP, "music_web")
for d in (SDN.WEB, SDN.LOCAL, SDN.MUSIC):
    os.makedirs(d, exist_ok=True)


def _no_download(*a, **k):
    raise RuntimeError("no download in the selftest")


SDN.music = _no_download                                           # _pick_music never reaches incompetech here
N = [0]


def ok(cond, what):
    N[0] += 1
    if not cond:
        raise SystemExit(f"FAILED: {what}")
    print(f"  ok  {what}")


def out_of(fn, *a, **k):
    """stdout of a call (SystemExit -> its message appended)"""
    b = io.StringIO()
    with contextlib.redirect_stdout(b):
        try:
            fn(*a, **k)
        except SystemExit as e:
            if e.code not in (None, 0):
                print(f"EXIT: {e.code}")
    return b.getvalue()


def w(p, d):
    os.makedirs(os.path.dirname(p), exist_ok=True)
    if isinstance(d, (dict, list)):
        json.dump(d, open(p, "w", encoding="utf-8"), indent=1)
    else:
        open(p, "w", encoding="utf-8").write(d)


def ff(*a):
    subprocess.run(["ffmpeg", "-v", "error", "-y", *a], check=True)


def lib(prefix, n=0):
    """the n-th CC0 library file whose name starts with prefix"""
    return sorted(f for f in os.listdir(SFX) if f.startswith(prefix) and f.endswith(".wav"))[n]


# the music: a 12-s piece (a quiet 1-s intro, a 1.5-s fade-out end) the selftest's moods match (no download)
ff("-f", "lavfi", "-i", "sine=frequency=220:duration=12", "-f", "lavfi", "-i", "sine=frequency=330:duration=12", "-filter_complex",
   "[0][1]amix=inputs=2,volume=0.7,afade=t=in:d=1,afade=t=out:st=10.5:d=1.5,aformat=channel_layouts=stereo", os.path.join(SDN.MUSIC, "Test Piece.mp3"))
w(os.path.join(SDN.MUSIC, "INDEX.json"), {"Test Piece.mp3": {"title": "Test Piece", "feel": "Mysterious, Curious, Dark, Tense, Bright",
                                                            "length": "0:00:12", "credit": "\"Test Piece\" test credit"}})

# ------------------------------------------------------------------ a 10-min long-form project (sentences, pauses, shots on sentences)
VOC = ("the frigate left port at dawn and the crew watched the grey water for any sign of a periscope while the captain "
       "checked the charts again because the convoy needed every escort it could get that winter").split()
W, t, k, SENT = [], 0.3, 0, []
while t < 600:
    n = 6 + (k * 5) % 9
    SENT.append(round(t, 2))
    for j in range(n):
        x = VOC[(k + j) % len(VOC)] + ("." if j == n - 1 else "")
        W.append({"w": x, "s": round(t, 2), "e": round(t + 0.3, 2)}); t += 0.42
    t += 1.6 if k % 7 == 6 else 0.25                               # a paragraph pause now and then, short gaps otherwise
    k += 1
SLUG = "split-10min"
w(os.path.join(PROJ, SLUG, "words.json"), {"words": W, "duration": W[-1]["e"]})
starts = SENT[::2]                                                 # a shot every other sentence (cuts on sentence starts)
SHOTS = [{"id": i + 1, "start": 0.0 if i == 0 else s, "kind": "video", "must_show": f"the convoy at sea, scene {i + 1}",
          "overlays": ([{"type": "stat", "text": f"{i} ships", "at_word": "convoy"}] if i % 5 == 0 else [])} for i, s in enumerate(starts)]
w(os.path.join(PROJ, SLUG, "plan.json"), {"shots": SHOTS})
w(os.path.join(PROJ, SLUG, "rules.txt"), "No cartoon sounds. Keep the whooshes soft.")
TOTAL = W[-1]["e"] + 1.0

# ------------------------------------------------------------------ 1. the split
print("1. the split of a 10-min video")
out_of(SDN.brief, SLUG, None, sfx=True, ranges=1)
ONE = open(SDN.SD(SLUG, "brief.md"), encoding="utf-8").read()
ok(not os.path.exists(SDN.SD(SLUG, "ranges.json")) and not glob.glob(SDN.SD(SLUG, "brief.r*.md")), "ranges=1 (the default in Python): one brief, no split")
txt = out_of(SDN.brief, SLUG, None, sfx=True, ranges=None)
R = json.load(open(SDN.SD(SLUG, "ranges.json"), encoding="utf-8"))
ok(open(SDN.SD(SLUG, "brief.md"), encoding="utf-8").read() == ONE and os.path.isfile(SDN.SD(SLUG, "cuts.json")),
   "brief.md + cuts.json are exactly what one designer gets (the gap filler and apply read them)")
rg = R["ranges"]
CUTS = json.load(open(SDN.SD(SLUG, "cuts.json"), encoding="utf-8"))
ok(len(rg) == SDN.RANGES == 3 and rg[0]["a"] == 0 and abs(rg[-1]["b"] - TOTAL) < 0.02 and all(x["b"] == y["a"] for x, y in zip(rg, rg[1:])),
   f"3 ranges back to back from 0 to the end ({', '.join(f'''{g['id']} {g['a']}-{g['b']}''' for g in rg)})")
Ws = sorted(W, key=lambda x: x["s"])
pause = lambda c: SDN._pause_before(Ws, [x["s"] for x in Ws], c)
ok(all(g["a"] in CUTS and abs(g["a"] - TOTAL * i / 3) <= max(10, TOTAL / 3 * 0.15) and pause(g["a"]) >= 0.35 for i, g in enumerate(rg[1:], 1)),
   "every boundary is a picture cut near T*k/3, after a pause in the voice (no range starts mid-sentence)")
ok(R["family"] == "cc0" and R["music"] and R["music"]["file"] == "Test Piece.mp3" and abs(R["music"]["to"] - TOTAL) < 0.02,
   "ONE family (cc0) and ONE music piece decided before the designers, for the whole video")
ok("ONE message with 3 Agent calls" in txt and "NOT in the background (run_in_background: false - all 3 come back in ONE turn)" in txt
   and "brief.r<k>.md and follow it" in txt and f"merge {SLUG}" in txt and "GAP" in txt and "YTA_NO_AUTO_SFX=1" in txt
   and txt.find("a render still to do starts FIRST") < txt.find("ONE message with 3 Agent calls"),
   "the launch line: the render first, then ONE message with 3 agents at once, NOT in the background (2026-11-28: all back in one "
   "turn), then merge -> gaps + the GAP FILLER -> check -> apply")
B2 = open(SDN.SD(SLUG, "brief.r2.md"), encoding="utf-8").read()
a2, b2 = rg[1]["a"], rg[1]["b"]
said = B2.split("## What is said")[1].split("\n## ")[0]
times = [float(m) for m in re.findall(r"(?m)^(?:\(context: r\d's\) )?\s*([\d.]+)s  ", said)]
own = [s for s in SENT if a2 - 0.05 <= s < b2]
ok(all(f"{s:7.2f}s" in said for s in own) and times and min(times) >= a2 - SDN.RANGE_MARGIN_S - 0.01 and max(times) < b2 + SDN.RANGE_MARGIN_S,
   f"r2's brief: every sentence of its part ({len(own)}) and nothing beyond its {SDN.RANGE_MARGIN_S:g}-s context margin")
ctx = [x for x in said.split("\n") if x.startswith("(context")]
ok(ctx and all(("r1's" in x and float(x.split(")")[1].split("s")[0]) < a2) or ("r3's" in x and float(x.split(")")[1].split("s")[0]) >= b2) for x in ctx)
   and not any(x.startswith("(context") and a2 <= float(x.split(")")[1].split("s")[0]) < b2 for x in said.split("\n")),
   f"the neighbours' sentences are marked as context, with their owner ({len(ctx)} lines)")
wt = B2.split("## Word times")[1].split("\n## ")[0]
ok(all(f"{x['w']}@{x['s']:.2f}" in wt for x in W if a2 <= x["s"] < b2) and not any(f"@{x['s']:.2f}" in wt for x in W if x["s"] < a2 - 25 or x["s"] > b2 + 25),
   "every word time of its part, none far outside it")
scr = B2.split("## What is on screen")[1].split("\nMusic: ")[0]           # (its header runs over 2 "## " lines)
ok(all(f"shot {s['id']} " in scr for s in SHOTS if a2 <= s["start"] < b2) and not any(f"shot {s['id']} " in scr for s in SHOTS if s["start"] < a2 - 15 or s["start"] > b2 + 15),
   "the on-screen events of its part (+ the margin), not the whole video's")
ok("## Rules (what good sound design is" in B2 and "No cartoon sounds. Keep the whooshes soft." in B2 and SDN.ENGINE_NOTES["long-form"][:40] in B2
   and lib("whoosh-cc0") in B2 and "SFX FAMILY: cc0" in B2 and "Test Piece.mp3" in B2 and "music_marks" in B2,
   "the unchanged rules, engine notes, member's rules and library + the shared family and music piece")
ok(f"YOUR PART: r2 = {a2:.2f}s to {b2:.2f}s" in B2 and f"Leave {b2 - SDN.RANGE_GUARD_S:.2f}-{b2:.2f}s free" in B2 and f"The picture cut at {a2:.2f}s is YOURS" in B2
   and re.search(r"about \d+ sound moments", B2) and f"sound/cues.r2.json" in B2 and f"check {SLUG} --part r2" in B2 and "no \"music\" key" in B2,
   "its part, the guard band before b, its first cut, a moment budget, its own output file + check --part")
B3 = open(SDN.SD(SLUG, "brief.r3.md"), encoding="utf-8").read()
ok("(the end of the video)" in B3 and "Leave " not in B3.split("## What is said")[0] and max(len(x) for x in (B2 + B3).split("\n")) <= SDN.LINE_MAX,
   "the last part has no guard band; no line over the Read tool's limit")
ok(len(B2) < 0.75 * len(ONE), f"a part's brief is much smaller than the whole one ({len(B2) // 1024} KB vs {len(ONE) // 1024} KB)")
w(SDN.SD(SLUG, "cues.r1.json"), {"v": 2, "range": "r1", "cues": []})
out_of(SDN.brief, SLUG, None, sfx=True, ranges=None)
ok(os.path.isfile(SDN.SD(SLUG, "cues.r1.json")), "the same split again (a refreshed timeline): the designers' files stay")
out_of(SDN.brief, SLUG, None, sfx=True, ranges=2)
ok(len(json.load(open(SDN.SD(SLUG, "ranges.json")))["ranges"]) == 2 and not os.path.exists(SDN.SD(SLUG, "cues.r1.json"))
   and os.path.isfile(SDN.SD(SLUG, "cues.r1.old.json")) and not os.path.exists(SDN.SD(SLUG, "brief.r3.md")),
   "other ranges: an old part file is set aside as cues.r<k>.old.json (never merged), old briefs removed")
out_of(SDN.main, ["brief", SLUG, "--ranges", "1", "--sfx"])
ok(not os.path.exists(SDN.SD(SLUG, "ranges.json")) and not glob.glob(SDN.SD(SLUG, "brief.r*.md")), "`brief --ranges 1`: one designer again, the split's files gone")
txt = out_of(SDN.main, ["brief", SLUG, "--ranges", "3", "--sfx", "--family", "cc0", "--music", "Test Piece.mp3"])
R = json.load(open(SDN.SD(SLUG, "ranges.json"), encoding="utf-8")); rg = R["ranges"]
ok(len(rg) == 3 and "EXIT" not in txt and "3 Agent calls" in txt, "the command line: --ranges 3 is never taken for the video, --family / --music used")
ok('ONE message with 3 Agent calls, subagent_type "sound-designer" (Sonnet without CLAUDE.md' in txt,
   "...the range designers start as the project agent sound-designer (2026-11-28: Sonnet without CLAUDE.md)")
b1_ = open(SDN.SD(SLUG, "brief.r1.md"), encoding="utf-8").read()
ok(f"{SDN.PY} -m studio.sounddesign check {SLUG} --part r1" in b1_ and f"{SDN.PY} -m studio.sounddesign fetch" in b1_
   and (os.name == "nt" or ".venv/Scripts/python.exe" not in b1_),
   "a range brief names this PC's own Python in its commands (a Mac's .venv/bin/python - CLAUDE.md's macOS note, which the "
   "designer no longer loads)")
ok("EXIT" in out_of(SDN.main, ["brief", SLUG, "--ranges", "x"]), "--ranges x: the usage line")
AUTO = "split-auto"
shutil.copytree(os.path.join(PROJ, SLUG), os.path.join(PROJ, AUTO), ignore=shutil.ignore_patterns("sound"))
out_of(SDN.auto, AUTO, None, apply_=False)
ok(os.path.isfile(SDN.SD(AUTO, "cues.json")) and not os.path.exists(SDN.SD(AUTO, "ranges.json")), "auto (no agent): one rule-based pass, never a split")
short = "split-short"
w(os.path.join(PROJ, short, "words.json"), {"words": [x for x in W if x["s"] < 100]})
w(os.path.join(PROJ, short, "plan.json"), {"shots": [s for s in SHOTS if s["start"] < 100]})
out_of(SDN.brief, short, None, sfx=True, ranges=None)
ok(not os.path.exists(SDN.SD(short, "ranges.json")), "a 100-s video (under 6 min): one designer by default")

# ------------------------------------------------------------------ 2. check --part
print("2. check --part")
a1, b1 = rg[0]["a"], rg[0]["b"]
w(SDN.SD(SLUG, "cues.r1.json"), {"v": 2, "range": "r1", "music": {"file": "Test Piece.mp3"}, "music_marks": {"stops": [b1 + 40]},
                                  "cues": [{"t": 5.0, "file": lib("whoosh-cc0"), "vol": 0.3, "why": "a cut"},
                                           {"t": b1 + 20, "file": lib("impact-cc0"), "vol": 0.3, "why": "r2's moment"},
                                           {"t": b1 - 1.0, "file": lib("whoosh-cc0", 1), "vol": 0.3, "why": "the guard band"},
                                           {"t": b1 - 0.8, "file": lib("pop-cc0"), "vol": 0.2, "why": "text appears"},
                                           {"t": 40.0, "file": "whoosh-muaaz-not-here.wav", "vol": 0.3, "why": "another family"}]})
txt = out_of(SDN.check, SLUG, part="r1")
ok("outside your part r1" in txt and "guard band" in txt and txt.count("guard band") == 1 and "no \"music\" key" in txt
   and "music_marks stops" in txt and "family muaaz" in txt and "file not in the library" in txt,
   "outside the part, a whoosh in the guard band (a pop there is fine), a music key, a mark outside, another family: all said")
w(SDN.SD(SLUG, "cues.r1.json"), {"v": 2, "range": "r1", "music_marks": {"stops": [30.0], "lifts": [60.0]},
                                  "cues": [{"t": round(10.0 + 9 * i, 2), "file": lib("whoosh-cc0", i % 5), "vol": 0.3, "why": "a cut"} for i in range(int((b1 - 20) // 9))]})
ok(SDN.check(SLUG, quiet=True, part="r1") and "r1 (0.00-" in out_of(SDN.check, SLUG, part="r1"), "a clean part file passes (its own length for the density)")
ok("EXIT" in out_of(SDN.main, ["check", SLUG, "--part", "r9"]), "check --part with an unknown part: says which parts exist")

# ------------------------------------------------------------------ 3. merge
print("3. merge")
for p in glob.glob(SDN.SD(SLUG, "cues.r*.json")):
    os.remove(p)
w(SDN.SD(SLUG, "cues.r1.json"), {"v": 2, "range": "r1", "cues": [{"t": 5.0, "file": lib("whoosh-cc0"), "vol": 0.3, "why": "x"}]})
txt = out_of(SDN.merge, SLUG)
ok("NOT DONE: r2" in txt and "NOT DONE: r3" in txt and not os.path.exists(SDN.SD(SLUG, "cues.json")), "a missing part: NOT DONE, nothing written")
ok("EXIT: 1" in out_of(SDN.main, ["merge", SLUG]), "  ... and the command exits 1")
open(SDN.SD(SLUG, "cues.r2.json"), "w").write("{not json")
w(SDN.SD(SLUG, "cues.r3.json"), {"v": 2, "range": "r3", "cues": []})
txt = out_of(SDN.merge, SLUG)
ok("r2: invalid JSON" in txt and "fix that file" in txt and "fix the broken file(s)" in txt and "NOT DONE" not in txt,
   "a broken part file: said with JSON's own error and 'fix that file' (never 'start the designer again'), nothing written")
a2, b2, a3 = rg[1]["a"], rg[1]["b"], rg[2]["a"]
wh = [lib("whoosh-cc0", i) for i in range(6)]
r1 = [{"t": 5.0, "file": wh[0], "vol": 0.3, "why": "cut"},
      {"t": b1 - 10.0, "file": wh[1], "vol": 0.3, "why": "a cut before the seam"},
      {"t": b1 - 0.1, "file": lib("pop-cc0"), "vol": 0.2, "why": "text appears"},
      {"t": b1 + 30.0, "file": wh[2], "vol": 0.3, "why": "outside r1"},
      {"t": 50.0, "file": "whoosh-cc0-not-on-this-pc.wav", "vol": 0.3, "why": "missing"},
      {"t": 60.0, "file": wh[3], "vol": "loud", "why": "bad vol"}]
r2 = [{"t": a2 + 0.1, "file": lib("pop-cc0", 1), "vol": 0.2, "why": "the same text pop again"},
      {"t": a2 + 5.0, "file": wh[1], "vol": 0.3, "why": "the same whoosh 15 s later"},
      {"t": a2 + 20.0, "file": lib("pop-cc0", 2), "vol": 0.2, "why": "a"}, {"t": a2 + 20.1, "file": lib("click-cc0"), "vol": 0.15, "why": "b"},
      {"t": a2 + 20.2, "file": lib("ding-cc0"), "vol": 0.25, "why": "c"}, {"t": a2 + 20.25, "file": lib("impact-cc0"), "vol": 0.4, "why": "d"},
      {"t": b2 - 4.0, "file": lib("impact-cc0", 1), "vol": 0.35, "why": "hit"}, {"t": b2 - 2.8, "file": wh[4], "vol": 0.2, "why": "cut"}]
r3 = [{"t": a3 + 0.0, "file": wh[5], "vol": 0.25, "why": "the cut at the seam"}, {"t": a3 + 0.6, "file": lib("impact-cc0", 2), "vol": 0.35, "why": "hit"}]
w(SDN.SD(SLUG, "cues.r1.json"), {"v": 2, "range": "r1", "cues": r1, "music_marks": {"stops": [[30.0, 2.0]], "lifts": ["@convoy"]}})
w(SDN.SD(SLUG, "cues.r2.json"), {"v": 2, "range": "r2", "cues": r2, "music_marks": {"lifts": ["@convoy", b2 + 50]}})
w(SDN.SD(SLUG, "cues.r3.json"), {"v": 2, "range": "r3", "cues": r3, "music_marks": {}})
w(SDN.SD(SLUG, "cues.json"), {"v": 2, "cues": [{"t": 1.0, "file": wh[0], "vol": 0.3, "why": "the old design"}]})
txt = out_of(SDN.merge, SLUG)
M = json.load(open(SDN.SD(SLUG, "cues.json"), encoding="utf-8"))
C = M["cues"]
at = lambda t0, f=None: [c for c in C if abs(c["t"] - t0) < 0.01 and (f is None or c["file"] == f)]
ok(os.path.isfile(SDN.SD(SLUG, "cues.before_merge.json")) and json.load(open(SDN.SD(SLUG, "cues.before_merge.json")))["cues"][0]["why"] == "the old design",
   "the old cues.json is kept (cues.before_merge.json)")
ok(not at(b1 + 30.0) and "outside its part" in txt and not any("not-on-this-pc" in c["file"] for c in C) and "not in the library" in txt
   and not at(60.0) and "is not a number" in txt, "dropped and said: a cue outside its part, a file not on this PC, a vol that is no number")
ok(at(b1 - 0.1) and not at(a2 + 0.1) and "the same moment as" in txt, "the same moment twice across the seam (two text pops 0.2 s apart): one kept")
ok(len([c for c in C if abs(c["t"] - (a2 + 20.1)) < 0.2]) == 3 and not at(a2 + 20.1) and "a 4th sound at once" in txt,
   "4 sounds within 0.35 s: the quietest dropped (3 left)")
sw = at(a2 + 5.0)
ok(sw and sw[0]["file"] != wh[1] and SDN._cat(sw[0]["file"], SDN._lib()[1]) == "whoosh" and SDN.family(sw[0]["file"]) == "cc0"
   and not [c for c in C if c["file"] == sw[0]["file"] and c is not sw[0] and abs(c["t"] - sw[0]["t"]) < 30] and "swapped for" in txt,
   f"the same whoosh 15 s apart across the seam: the later one swapped for another CC0 whoosh ({sw[0]['file'] if sw else '-'})")
Mo = SDN._moments_of(C)
ok(not any(sum(1 for t2, _ in Mo if t1 <= t2 < t1 + 5) > 3 for t1, _ in Mo) and at(b2 - 4.0) and at(a3 + 0.6) and not (at(b2 - 2.8) and at(a3 + 0.0))
   and "a 4th moment within 5 s" in txt, "4 moments within 5 s across the seam: a whoosh dropped, the hits kept")
mu = M.get("music") or {}
conv = [x["s"] for x in W if x["w"].strip(".").lower() == "convoy"]
ok(mu.get("file") == "Test Piece.mp3" and [30.0, 2.0] in mu["stops"] and conv[0] in mu["lifts"]
   and next(c for c in conv if c >= a2 - 0.05) in mu["lifts"] and not any(x > b2 + 1 for x in mu["lifts"] if isinstance(x, (int, float)))
   and abs(mu["to"] - TOTAL) < 0.02, "ONE music object: the shared piece + every part's stops / lifts, '@convoy' read after EACH part's start, a mark outside its part skipped")
ok(M["merged"]["family"] == "cc0" and M["merged"]["from"] > M["merged"]["kept"] > 0 and all(c.get("r") in ("r1", "r2", "r3") for c in C)
   and "[sound] merge" in txt and "next: python -m studio.sounddesign gaps" in txt and "cues in" in txt.split("next:")[1],
   "the merged note, each cue's part, the next step (gaps -> GAP FILLER) and check's line")
out_of(SDN.merge, SLUG)
ok(os.path.isfile(SDN.SD(SLUG, "cues.before_merge.2.json")), "a 2nd merge keeps the 1st one too (cues.before_merge.2.json)")
# the whole video's 2-s average and the riser cap: two 60-s projects in two parts each
def small(slug, r1c, r2c):
    w(os.path.join(PROJ, slug, "words.json"), {"words": [{"w": "word", "s": round(0.5 + 0.6 * i, 2), "e": round(0.8 + 0.6 * i, 2)} for i in range(95)]})
    w(os.path.join(PROJ, slug, "plan.json"), {"shots": [{"id": i + 1, "start": float(i * 6), "kind": "video", "must_show": "x"} for i in range(10)]})
    w(SDN.SD(slug, "ranges.json"), {"v": 1, "total": 60.0, "engine": "long-form", "family": "cc0", "music": None, "guard_s": 2.5, "margin_s": 10.0,
                                    "ranges": [{"id": "r1", "a": 0.0, "b": 30.0}, {"id": "r2", "a": 30.0, "b": 60.0}]})
    w(SDN.SD(slug, "cues.r1.json"), {"v": 2, "range": "r1", "cues": r1c})
    w(SDN.SD(slug, "cues.r2.json"), {"v": 2, "range": "r2", "cues": r2c})
    txt_ = out_of(SDN.merge, slug)
    return txt_, json.load(open(SDN.SD(slug, "cues.json"), encoding="utf-8"))


FILES = [lib("whoosh-cc0", i) for i in range(13)] + [lib("impact-cc0", i) for i in range(5)]   # 18 different files, each used twice 30.5 s apart
dense = lambda off: [{"t": round(off + 1.7 * i, 2), "file": FILES[i], "vol": round(0.4 if "impact" in FILES[i] else 0.2 + 0.005 * i, 3), "why": "cut"}
                     for i in range(17)]                                               # 3 moments in any 5 s: legal there, 34 in 60 s = too dense
txt, D2 = small("merge-dense", dense(1.0), dense(31.5))
Mo2 = SDN._moments_of(D2["cues"])
dl = [x for x in txt.split("\n") if "too dense overall" in x]
hits_in = sum("impact" in c["file"] for c in dense(1.0) + dense(31.5) if not 27.5 <= c["t"] < 30.0)   # (a hit in r1's guard band
ok(60.0 / len(Mo2) >= 2.0 and dl and all("whoosh" in x for x in dl) and len([c for c in D2["cues"] if "impact" in c["file"]]) == hits_in == 7   # goes: #15)
   and "music" not in D2,
   f"the whole video's 2-s average: only whooshes go ({len(Mo2)} moments left in 60 s), every hit kept; no music piece = no music object")
ris = [lib("riser-cc0", i) for i in range(6)]
r2s = []
for i, tt in enumerate((32.0, 38.0, 44.0, 50.0, 56.0, 59.0)):
    r2s.append({"t": tt, "file": ris[i], "vol": 0.3, "why": "riser", "until": "full"})
    if i not in (1, 4):                                            # two risers with no payoff where they top out
        r2s.append({"t": tt, "file": lib("impact-cc0", i), "vol": 0.4, "why": "payoff"})
txt, D3 = small("merge-risers", [{"t": 5.0, "file": wh[0], "vol": 0.3, "why": "cut"}], r2s)
rs = [c for c in D3["cues"] if "riser" in c["file"]]
ok(len(rs) == 4 and all(any("impact" in c["file"] and abs(c["t"] - r["t"]) < 0.01 for c in D3["cues"]) for r in rs) and "no payoff where it tops out" in txt,
   "6 risers in 60 s (max 4): the 2 with no payoff dropped, the paid-off ones kept")

# ------------------------------------------------------------------ 4. the doubled sound
print("4. the doubled sound")
EN = "eng-test"
w(os.path.join(PROJ, EN, "words.json"), {"words": [{"w": "hello.", "s": 0.3, "e": 0.8}, {"w": "world.", "s": 1.4, "e": 1.9}]})
w(os.path.join(PROJ, EN, "plan.json"), {"shots": [{"id": 1, "start": 0.0, "kind": "video", "must_show": "x"}, {"id": 2, "start": 1.4, "kind": "video", "must_show": "y"}]})
w(os.path.join(PROJ, EN, "parts.json"), {"parts": 2})
w(os.path.join(PROJ, EN + "_p1", "hf", "index.html"), '<audio id="vo" src="voice.mp3"></audio><audio id="fx1" class="clip" data-start="0.2" src="a.wav"></audio>'
                                                     '<audio id="fx2" class="clip" data-start="1.4" src="b.wav"></audio><audio data-yta-premix="1" src="mix.wav"></audio>')
w(os.path.join(PROJ, EN + "_p2", "hf", "index.html"), '<audio id="vo" src="voice.mp3"></audio>')
ok(SDN.engine_sfx(EN) == (2, "part 1: 2"), f"the engine's own effects on the part pages are counted ({SDN.engine_sfx(EN)})")
ST = "stick-test"
w(os.path.join(PROJ, ST, "hf", "built.json"), {"scene": {"sfx": [{"t": 1, "kind": "pop", "auto": True}, {"t": 2, "kind": "pop"}]}})
ok(SDN.engine_sfx(ST) == (1, "its stickman scene: 1") and SDN.engine_sfx(SLUG) == (0, ""), "a stickman scene's automatic sounds too (the hand-placed one is not); none = (0, '')")
VID = os.path.join(PROJ, EN, "out", EN + ".mp4")
os.makedirs(os.path.dirname(VID))
ff("-f", "lavfi", "-i", "color=c=navy:s=320x180:d=3", "-f", "lavfi", "-i", "sine=frequency=200:duration=3", "-shortest", "-c:v", "libx264",
   "-pix_fmt", "yuv420p", "-c:a", "aac", VID)
w(SDN.SD(EN, "cues.json"), {"v": 2, "cues": [{"t": 1.4, "file": lib("whoosh-cc0"), "vol": 0.3, "why": "cut"}]})
txt = out_of(SDN.apply, EN, VID)
ok("EXIT" in txt and "already has 2 of the engine's own automatic sound effects (part 1: 2)" in txt and f"--only 1" in txt and "--force" in txt
   and not os.path.exists(os.path.join(PROJ, EN, "out", EN + "_sd.mp4")), "apply stops on the doubled layer and says how to fix it (re-render part 1 / --force)")
txt = out_of(SDN.apply, EN, VID, force=True)
ok(os.path.isfile(os.path.join(PROJ, EN, "out", EN + "_sd.mp4")) and "EXIT" not in txt, "apply --force mixes anyway")
txt = out_of(SDN.auto, EN, VID)
d = json.load(open(SDN.SD(EN, "cues.json"), encoding="utf-8"))
ok("no second layer" in txt and not d["cues"] and d["auto"]["no_sfx"].startswith("the render already has the engine's own sound effects")
   and "member" not in d["auto"]["no_sfx"], "auto: voice + music only, and it says the real reason (never 'the member's choice')")
from app import jobs                                                # noqa: E402
ok(jobs.env({"options": {"autopilot": "run1"}}).get("YTA_NO_AUTO_SFX") == "1" and "YTA_NO_AUTO_SFX" not in jobs.env({"options": {}})
   and jobs.env({"options": {"sound_pass": True}}).get("YTA_NO_AUTO_SFX") == "1", "app.jobs.env: every Autopilot request builds with the engine's sounds off")
from studio import render_parts as RP                               # noqa: E402
RP_ROOT = RP.ROOT
RP.ROOT = TMP
try:
    w(os.path.join(PROJ, "rp-claude", "job.json"), {"options": {"runner": "claude"}})
    w(os.path.join(PROJ, "rp-page", "job.json"), {"options": {"runner": "page"}})
    ok((RP._build_env("rp-claude") or {}).get("YTA_NO_AUTO_SFX") == "1" and RP._build_env("rp-page") is None and RP._build_env("no-such") is None,
       "render_parts: a console request (runner claude) builds with the engine's sounds off; others as before")
    import studio.slice as SL                                       # noqa: E402
    seen, real_run, real_slice = [], RP.subprocess.run, SL.slice_project
    RP.subprocess.run = lambda args, **k: seen.append(k.get("env"))
    SL.slice_project = lambda slug, parts: None
    try:
        RP.build_parts("rp-claude", 2, report=False)
    finally:
        RP.subprocess.run, SL.slice_project = real_run, real_slice
    ok(len(seen) == 2 and all((e or {}).get("YTA_NO_AUTO_SFX") == "1" for e in seen), "  ... every part's hf_build gets it (the full render)")
    ok("env=_build_env(slug)" in inspect.getsource(RP._refresh_parts), "  ... and the --only refresh builds with it too")
finally:
    RP.ROOT = RP_ROOT
from studio import autopilot as AP                                  # noqa: E402
J_PROJ = jobs.PROJ
jobs.PROJ = PROJ
try:
    ok(AP._engine_kept(EN) and AP._engine_kept(SLUG) is None and AP._engine_kept("no-such") is None,
       "Autopilot's ready card knows when the pass kept the engine's sounds (voice + music only)")
finally:
    jobs.PROJ = J_PROJ
txt = out_of(SDN.brief, EN, VID, sfx=True)
ok("WARNING" in txt and "engine's own automatic sound effects" in txt, "brief warns at once (before any designer works) when the render has them")

# ------------------------------------------------------------------ 5. the short music bed
print("5. the short music bed")
y = SDN._decode(os.path.join(SDN.MUSIC, "Test Piece.mp3"), SDN.SR, mono=False)
need = int(35 * SDN.SR)
out, plays = SDN._loop_music(y, need)
lv = [20 * np.log10(np.sqrt(np.mean(out[i:i + SDN.SR // 2].astype(np.float64) ** 2)) + 1e-9) for i in range(SDN.SR, need - SDN.SR // 2, SDN.SR // 2)]
ok(len(out) == need and plays >= 3 and min(lv) > max(lv) - 12, f"_loop_music: a 12-s piece fills 35 s ({plays} plays), never a silent stretch (min {min(lv):.1f} dB vs max {max(lv):.1f})")
same = SDN._loop_music(y, len(y) - 10)
ok(same[1] == 1 and len(same[0]) == len(y) - 10, "a piece long enough: unchanged (one play)")
words = [{"w": "w", "s": round(0.5 + 2.0 * i, 2), "e": round(1.6 + 2.0 * i, 2)} for i in range(19)]
bed = os.path.join(TMP, "bed.wav")
st = SDN._music_bed({"file": "Test Piece.mp3", "db": -22, "from": 0, "to": 40, "stops": [[30.0, 1.5]], "tail": True}, 40.0, words, -20.0, bed)
import soundfile as sf                                             # noqa: E402
yb, sr = sf.read(bed, dtype="float32", always_2d=True)
yb = yb.mean(1)
rms = lambda a_, b_: 20 * np.log10(np.sqrt(np.mean(yb[int(a_ * sr):int(b_ * sr)].astype(np.float64) ** 2)) + 1e-9)
ok(st["plays"] >= 3 and rms(20, 29) > -60 and rms(31.8, 36) > -60 and st["tail_at"] and st["tail_at"] > 36,
   f"the bed covers the whole 40-s video ({st['plays']} plays; level at 20-29 s {rms(20, 29):.0f} dB, ends on a beat at {st['tail_at']} s + tail)")
ok(rms(30.1, 31.3) < rms(26, 29) - 20 and st["stops"] == [(30.0, 1.5)], f"a stop at 30 s (after the piece's own 12 s) works ({rms(30.1, 31.3):.0f} vs {rms(26, 29):.0f} dB)")

# ------------------------------------------------------------------ 6. parallel safety
print("6. parallel safety")
WEB2 = os.path.join(TMP, "web_race")
os.makedirs(WEB2)
code = (f"import sys; sys.path.insert(0, {ROOT!r}); from studio import sounddesign as S; S.WEB = {WEB2!r}\n"
        "for k in range(15): S._index_web(f'w{sys.argv[1]}-{k}.wav', {'dur': 1.0, 'title': 'a test sound', 'source': 'test'})")
ps = [subprocess.Popen([sys.executable, "-c", code, str(i)], stdout=subprocess.DEVNULL, stderr=subprocess.PIPE) for i in range(4)]
errs = [p.communicate()[1] for p in ps]
idx = json.load(open(os.path.join(WEB2, "INDEX.json"), encoding="utf-8"))
ok(len(idx) == 60 and all(p.returncode == 0 for p in ps) and not glob.glob(os.path.join(WEB2, "*.tmp")) and not os.path.exists(os.path.join(WEB2, ".index.lock")),
   f"4 processes adding 15 fetched sounds each at once: all 60 in INDEX.json, no temp / lock file left ({len(idx)}; {b''.join(errs)[-200:]!r})")
PK = os.path.join(TMP, "peaks"); os.makedirs(PK)
w(os.path.join(PK, "PEAKS.json"), {"a.wav": {"size": 1, "peak": 0.1}})
SDN._PK[PK] = {"b.wav": {"size": 2, "peak": 0.2}, "_dirty": True}
SDN._save_peaks()
pk = json.load(open(os.path.join(PK, "PEAKS.json")))
ok(set(pk) == {"a.wav", "b.wav"} and not glob.glob(os.path.join(PK, "*.tmp")), "PEAKS.json: merged with what another process measured, written whole")
SDN._PK.pop(PK, None)

# ------------------------------------------------------------------ 7. the estimate, the SOUND block
print("7. the estimate and the console's SOUND block")
e = SDN.estimate("long", 600)
ok((e["about"], e["min"], e["max"]) == (8, 3, 15) and "3 real AI sound-design agents (Claude) share your video" in e["text"] and e["rough"],
   f"a 10-min video: 3 designers at once -> about 8 min (usually 3-15), still a rough guess ({e['text'][:70]}...)")
ok((SDN.estimate("long", 300)["about"], SDN.estimate("long", 30)["about"]) == (8, 3) and "A real AI sound-design agent" in SDN.estimate("long", 300)["text"],
   "under 6 min: one designer, as before")
ok("3 at the same time on a video over 6 minutes" in SDN.estimate("long")["text"], "length unknown: says when the split happens")
from app import reqtool as RQ                                       # noqa: E402
blk = RQ.sound_block({"slug": "x", "options": {"sfx": True}, "audio_seconds": 620})
ok("3 agents AT ONCE" in blk and "NOT in the background: all back in one turn" in blk and "brief.r<k>.md" in blk and "merge x" in blk
   and "GAP FILLER agent (NOT in the background)" in blk and "real AI sound-design agents" in blk and "background agent" not in blk,
   "app.status show (a 10-min video): the 3 range designers + merge, then gaps + the GAP FILLER - all NOT in the background")
blk = RQ.sound_block({"slug": "x", "options": {"sfx": True}, "audio_seconds": 200})
ok("-> ONE agent" in blk and "(subagent_type sound-designer: Sonnet without CLAUDE.md, NOT in the background" in blk
   and "brief.r<k>" not in blk and "background agent" not in blk,
   "  ... a 3-min video: ONE designer, as before (NOT in the background)")
blk620 = RQ.sound_block({"slug": "x", "options": {"sfx": True}, "audio_seconds": 620})
ok("3 agents AT ONCE" in blk620 and "(subagent_type sound-designer: Sonnet without CLAUDE.md; ONE message" in blk620,
   "...the 3 range designers are the project agent sound-designer (2026-11-28: Sonnet without CLAUDE.md)")
sd_ = open(os.path.join(ROOT, ".claude", "skills", "sound-design", "SKILL.md"), encoding="utf-8").read()
sl_ = next((l for l in sd_.splitlines() if l.startswith("- **SOUND DESIGN AGENT")), "")
ok(sl_ and not any(w in sl_ for w in ("ONE background agent", "background Agent calls", "2nd background agent"))
   and sl_.count("NOT in the background") >= 3
   and "a render still to do starts BEFORE the designers' message" in sl_ and sl_.count('`subagent_type: "sound-designer"`') == 2,
   "the sound-design skill: the designer, the 3 range designers and the GAP FILLER start NOT in the background (2026-11-28: one "
   "turn each, no wake per agent), the render started before them")
sv_ = sl_[sl_.find("**Several clips / shorts / videos in one request**"):][:600]
ok(sv_ and "`brief` EVERY finished one first, then ONE message with all their designers" in sv_
   and "ONE message with all their GAP FILLERs" in sv_ and sl_.find("**Several clips") > sl_.find("the GAP FILLER (NOT in the background")
   and "ONE message with all their designers" in SDN.SEVERAL and "ONE message with all their GAP FILLERs" in SDN.SEVERAL,
   "...and several clips / shorts / videos of one request (podcast clips, Shorts Studio, Head Cast) start their designers together, "
   "then their gap fillers (2026-11-29 review: one after another, N videos took ~N x as long) - the skill and the line brief / "
   "gaps print")

# ------------------------------------------------------------------ 8. the review's fixes (2026-10-31, review 2)
print("8. the review's fixes")
# -- #2 / #6: a brief run again after the render (0.3 s shorter than the voice) keeps the split and the designers' files
ST2 = "sticky"
shutil.copytree(os.path.join(PROJ, SLUG), os.path.join(PROJ, ST2), ignore=shutil.ignore_patterns("sound", "out"))
os.remove(os.path.join(PROJ, ST2, "rules.txt"))
out_of(SDN.brief, ST2, None, sfx=True, ranges=None)
R0 = json.load(open(SDN.SD(ST2, "ranges.json"), encoding="utf-8"))
for g in R0["ranges"]:                                                   # one quiet cue in the middle of each part
    w(SDN.SD(ST2, f"cues.{g['id']}.json"), {"v": 2, "range": g["id"], "cues": [{"t": round((g["a"] + g["b"]) / 2, 2), "file": lib("impact-cc0"), "vol": 0.3, "why": "x"}]})
VID2 = os.path.join(PROJ, ST2, "out", ST2 + ".mp4")
os.makedirs(os.path.dirname(VID2))
ff("-f", "lavfi", "-i", f"color=c=black:s=16x16:r=25:d={TOTAL - 0.3:.2f}", "-f", "lavfi", "-i", "anullsrc=r=8000:cl=mono", "-t", f"{TOTAL - 0.3:.2f}",
   "-c:v", "libx264", "-pix_fmt", "yuv420p", "-c:a", "aac", VID2)
txt = out_of(SDN.brief, ST2, None, sfx=True, ranges=None)
R1 = json.load(open(SDN.SD(ST2, "ranges.json"), encoding="utf-8"))
ok([g["a"] for g in R1["ranges"]] == [g["a"] for g in R0["ranges"]] and abs(R1["ranges"][-1]["b"] - SDN._dur(VID2)) < 0.05 and abs(R1["total"] - R0["total"]) > 0.2
   and all(os.path.isfile(SDN.SD(ST2, f"cues.{g['id']}.json")) for g in R1["ranges"]) and not glob.glob(SDN.SD(ST2, "cues.r*.old*.json"))
   and "set aside" not in txt, "#2/#6 brief again with the render (0.3 s shorter): the same seams, only the last end moves, every designer's file stays")
ok(SDN.merge(ST2, quiet=True) is not None and os.path.isfile(SDN.SD(ST2, "cues.json")), "  ... and merge writes cues.json (no NOT DONE)")
open(VID2, "wb").close()                                                 # a still-joining / unreadable render: 0 s long
out_of(SDN.brief, ST2, None, sfx=True, ranges=None)
R2_ = json.load(open(SDN.SD(ST2, "ranges.json"), encoding="utf-8"))
ok(len(R2_["ranges"]) == 3 and abs(R2_["total"] - TOTAL) < 0.05, "  ... a 0-s render never replaces the voice's length (no split cleared)")
os.remove(VID2)
w(SDN.SD(ST2, "cues.r1.old.json"), {"v": 2, "cues": [], "keep": "me"})
txt = out_of(SDN.brief, ST2, None, sfx=True, ranges=2)
ok(json.load(open(SDN.SD(ST2, "cues.r1.old.json"))).get("keep") == "me" and os.path.isfile(SDN.SD(ST2, "cues.r1.old.2.json"))
   and "set aside" in txt, "  ... other seams: the part file is set aside as .old.2.json - an older .old.json is never overwritten - and it says so")
SIX = "six"                                                              # the 6-min edge: 360.4 s of voice, a 359.9-s render
W6 = [x for x in W if x["e"] <= 359.0] + [{"w": "end.", "s": 359.0, "e": 359.4}]
w(os.path.join(PROJ, SIX, "words.json"), {"words": W6})
w(os.path.join(PROJ, SIX, "plan.json"), {"shots": [s for s in SHOTS if s["start"] < 355]})
out_of(SDN.brief, SIX, None, sfx=True, ranges=None)
n6 = len(json.load(open(SDN.SD(SIX, "ranges.json")))["ranges"])
VID6 = os.path.join(PROJ, SIX, "out", SIX + ".mp4"); os.makedirs(os.path.dirname(VID6))
ff("-f", "lavfi", "-i", "color=c=black:s=16x16:r=1:d=359.9", "-f", "lavfi", "-i", "anullsrc=r=8000:cl=mono", "-t", "359.9", "-c:v", "libx264",
   "-pix_fmt", "yuv420p", "-c:a", "aac", VID6)
out_of(SDN.brief, SIX, None, sfx=True, ranges=None)
ok(n6 == 3 and os.path.isfile(SDN.SD(SIX, "ranges.json")) and len(json.load(open(SDN.SD(SIX, "ranges.json")))["ranges"]) == 3,
   "  ... the 6-min edge: 360.4 s of voice then a 359.9-s render keeps its 3 designers (no flip to one)")
# -- #3: the member's rules about the music pick the bed (or block it with a warning)
ff("-f", "lavfi", "-i", "sine=frequency=440:duration=12", "-af", "aformat=channel_layouts=stereo", os.path.join(SDN.MUSIC, "Happy Piece.mp3"))
MI = json.load(open(os.path.join(SDN.MUSIC, "INDEX.json"), encoding="utf-8"))
MI["Happy Piece.mp3"] = {"title": "Happy Piece", "feel": "Upbeat, Happy, Bright", "length": "0:00:12", "credit": "test"}
w(os.path.join(SDN.MUSIC, "INDEX.json"), MI)
for nm, rule in (("rules-happy", "Background music: upbeat and happy only - nothing dark or tense."), ("rules-own", "Use my own music please.")):
    shutil.copytree(os.path.join(PROJ, ST2), os.path.join(PROJ, nm), ignore=shutil.ignore_patterns("sound", "out"))
    w(os.path.join(PROJ, nm, "rules.txt"), rule)
txt = out_of(SDN.brief, "rules-happy", None, sfx=True, ranges=None)
Rh = json.load(open(SDN.SD("rules-happy", "ranges.json"), encoding="utf-8"))
ok((Rh.get("music") or {}).get("file") == "Happy Piece.mp3" and Rh["music"]["mood"] == "upbeat happy",
   "#3 a member's rule 'upbeat and happy music only' picks the bed by THEIR mood (never the dark one the words would get)")
txt = out_of(SDN.brief, "rules-own", None, sfx=True, ranges=None)
ok(json.load(open(SDN.SD("rules-own", "ranges.json"))).get("music") is None and "WARNING" in txt and "--music" in txt,
   "  ... rules that talk about the music with no mood: no bed is locked, the console is told to pick it (--music)")
# -- #4 / #15 / #20 / #16 / #17 / #23: merge
txt, D4 = small("merge-moments", [{"t": 25.5, "file": lib("riser-cc0"), "vol": 0.3, "why": "riser", "until": "full"},
                                  {"t": 25.5, "file": lib("impact-cc0"), "vol": 0.4, "why": "its payoff"},
                                  {"t": 26.5, "file": lib("impact-cc0", 1), "vol": 0.45, "why": "hit"}],
                [{"t": 30.0, "file": lib("impact-cc0", 2), "vol": 0.5, "why": "the seam cut"}, {"t": 30.45, "file": lib("impact-cc0", 3), "vol": 0.6, "why": "hit"}])
c4 = {round(c["t"], 2) for c in D4["cues"]}
ok(c4 == {25.5, 30.0, 30.45} and len(D4["cues"]) == 4 and txt.count("the weakest moment dropped") == 1,
   "#4 a 4th moment in 5 s: ONE whole moment goes (the 26.5 hit) - the riser keeps its payoff, nothing more is cut")
txt, D15 = small("merge-guard", [{"t": 5.0, "file": wh[0], "vol": 0.3, "why": "cut"}, {"t": 29.8, "file": lib("impact-cc0"), "vol": 0.4, "why": "late hit"}],
                 [{"t": 30.0, "file": lib("impact-cc0", 1), "vol": 0.4, "why": "the seam cut"}])
ok(any(abs(c["t"] - 30.0) < 0.01 for c in D15["cues"]) and not any(abs(c["t"] - 29.8) < 0.01 for c in D15["cues"]) and "guard band" in txt,
   "#15 a hit r1 left in its guard band is dropped - r2's sound on the seam's cut stays")
ok("too dense" not in out_of(SDN.check, "merge-dense"), "#20 merge thins to the length check measures (the voice's end, no render yet): its own check finds it not too dense")
w(os.path.join(PROJ, "merge-marks", "words.json"), {"words": [{"w": "word", "s": round(0.5 + 0.6 * i, 2), "e": round(0.8 + 0.6 * i, 2)} for i in range(95)]})
w(os.path.join(PROJ, "merge-marks", "plan.json"), {"shots": [{"id": i + 1, "start": float(i * 6), "kind": "video", "must_show": "x"} for i in range(10)]})
w(SDN.SD("merge-marks", "ranges.json"), {"v": 1, "total": 60.0, "engine": "long-form", "family": "cc0", "guard_s": 2.5, "margin_s": 10.0,
                                         "music": {"file": "Test Piece.mp3", "db": -23, "from": 0, "to": 60.0, "tail": True},
                                         "ranges": [{"id": "r1", "a": 0.0, "b": 30.0}, {"id": "r2", "a": 30.0, "b": 60.0, "cut": True}]})
w(SDN.SD("merge-marks", "cues.r1.json"), {"v": 2, "range": "r1", "cues": [{"t": 5.0, "file": wh[0], "vol": 0.3, "why": "x"}],
                                          "music_marks": {"stops": [{"t": 20.0, "secs": 2.0, "why": "the reveal"}], "lifts": [[12.0, 6]]}})
w(SDN.SD("merge-marks", "cues.r2.json"), {"v": 2, "range": "r2", "cues": [{"t": 40.0, "file": wh[1], "vol": 0.3, "why": "x"}],
                                          "music_marks": {"stops": [[44.0, None], [50.0, "2s"]]}})
ok("not a number" in out_of(SDN.check, "merge-marks", part="r2") and "not a number" not in out_of(SDN.check, "merge-marks", part="r1"),
   "#17 check --part: a stop [t, null] is a FIX ('not a number'); a dict stop and a [t, db] lift are fine")
txt = out_of(SDN.merge, "merge-marks")
mm = json.load(open(SDN.SD("merge-marks", "cues.json"), encoding="utf-8"))["music"]
ok([20.0, 2.0] in mm["stops"] and 44.0 in mm["stops"] and [50.0, 2.0] in mm["stops"] and {"t": 12.0, "db": 6.0} in mm["lifts"] and "kept as a plain stop" in txt,
   f"#16/#23 merge turns every mark into what the bed reads (a dict stop -> [t, s], [t, db] -> {{t, db}}, [t, null] -> t, '2s' -> 2) ({mm['stops']}, {mm['lifts']})")
w(SDN.SD("merge-marks", "cues.r2.json"), {"v": 2, "range": "r2", "cues": [{"t": 40.0, "file": wh[1], "vol": 0.3, "why": "x"}], "music": {"stops": [45.0]}})
txt = out_of(SDN.merge, "merge-marks")
ok(45.0 in json.load(open(SDN.SD("merge-marks", "cues.json"), encoding="utf-8"))["music"]["stops"] and "one-designer format" in txt,
   "  ... a part's stops left under \"music\" are read as its marks (said), never lost")
# -- #5 / #18: check --part reads a part file the way merge does
open(SDN.SD("merge-marks", "cues.r2.json"), "w", encoding="utf-8").write('{"v": 2, "cues": [{"t": 40.0, "file": "x.wav",},]}')
txt = out_of(SDN.check, "merge-marks", part="r2")
ok("not valid JSON" in txt and SDN.check("merge-marks", quiet=True, part="r2") is False, "#5 a part file that is not valid JSON: a FIX (never '0 cues ... clean')")
open(SDN.SD("merge-marks", "cues.r2.json"), "w", encoding="utf-8-sig").write(json.dumps({"v": 2, "range": "r2", "cues": [{"t": 40.0, "file": wh[1], "vol": 0.3, "why": "x"}]}))
ok(SDN.check("merge-marks", quiet=True, part="r2"), "  ... a file PowerShell wrote with a BOM reads like any other")
w(SDN.SD("merge-marks", "cues.r2.json"), {"range": "r2", "cues": [{"t": 40.0, "file": lib("riser-cc0"), "vol": 0.3, "why": "riser"},
                                                                    {"t": 40.0, "file": lib("impact-cc0"), "vol": 0.4, "why": "payoff"}]})
txt = out_of(SDN.check, "merge-marks", part="r2")
ok("tops out" not in txt and "old cues.json" not in txt, "#18 a part file without \"v\": 2 is read as v2 (t = the moment), as merge reads it")
# -- #12 / #13 / #27: boundaries that are no cut, the guard band's own list, one owner per time
Rn = {"total": 60.0, "engine": "long-form", "family": "cc0", "music": None, "guard_s": 2.5, "margin_s": 10.0,
      "ranges": [{"id": "r1", "a": 0.0, "b": 30.0}, {"id": "r2", "a": 30.0, "b": 60.0, "cut": False}]}
t1 = SDN._range_text("merge-marks", Rn["ranges"][0], Rn, [], [], [], [], "")
t2 = SDN._range_text("merge-marks", Rn["ranges"][1], Rn, [], [], [], [], "")
ok("no picture cut there" in t1 and "Leave " not in t1.split("## What is said")[0] and "a pause in the voice - no picture cut there" in t2
   and "is YOURS" not in t2, "#12 a boundary that is a pause, not a cut, is worded so (no guard band, no 'the picture cut is YOURS')")
w(SDN.SD("merge-marks", "ranges.json"), Rn)
w(SDN.SD("merge-marks", "cues.r1.json"), {"v": 2, "range": "r1", "cues": [{"t": 29.0, "file": wh[0], "vol": 0.3, "why": "x"}]})
ok("guard band" not in out_of(SDN.check, "merge-marks", part="r1"), "  ... and check --part keeps no guard band before it")
Rn["ranges"][1]["cut"] = True
w(SDN.SD("merge-marks", "ranges.json"), Rn)
w(SDN.SD("merge-marks", "cues.r1.json"), {"v": 2, "range": "r1", "cues": [{"t": 28.0, "file": lib("cash-cc0"), "vol": 0.5, "why": "money appears"},
                                                                          {"t": 29.0, "file": lib("swoosh-cc0"), "vol": 0.2, "why": "soft swoosh"}]})
txt = out_of(SDN.check, "merge-marks", part="r1")
ok(txt.count("guard band") == 1 and "swoosh" in txt.split("guard band")[0].split("FIX:")[-1],
   "#13 the guard band blocks exactly the brief's list: a soft swoosh is flagged, a cash sound on money appearing is fine")
own = lambda t: [g["id"] for g in Rn["ranges"] if SDN._owns(g["a"], g["b"], g is Rn["ranges"][0], g is Rn["ranges"][-1], t)]
ok(all(len(own(t)) == 1 for t in (29.94, 29.949, 29.996, 30.0, 30.004, 0.0, -0.03, 60.03)) and own(29.996) == ["r2"] and own(29.949) == ["r1"],
   "#27 one owner per time at a seam (2-decimal rule): 29.949 is r1's, 29.996 and 30.0 are r2's - never both")
# -- #19: the same file twice -> a spare from the INDEX category (core money-1 is 'cash'), a web sound -> another fetch of its search
for f in ("money-1.wav", "money-2.wav", "money-3.wav"):
    shutil.copy(os.path.join(LIB, f), os.path.join(SFX, f))
meta = SDN._lib()[1]
c1 = {"t": 35.0, "file": "money-1.wav"}
ok(SDN._cat("money-1.wav", meta) == "cash" and SDN._swap_file(c1, [{"t": 20.0, "file": "money-1.wav"}, c1], meta, 35.0) in ("money-2.wav", "money-3.wav"),
   "#19 money-1.wav is 'cash' (its INDEX section), so a repeat swaps to money-2 / money-3 instead of being dropped")
for vid_ in ("AAAAAAAAAAA", "BBBBBBBBBBB"):
    shutil.copy(os.path.join(SFX, lib("impact-cc0")), os.path.join(SDN.WEB, f"web-yt-ocean-waves-crashing-{vid_}.wav"))
    SDN._index_web(f"web-yt-ocean-waves-crashing-{vid_}.wav", {"dur": 1.0, "title": "ocean waves", "source": "test"})
cw = {"t": 36.0, "file": "web-yt-ocean-waves-crashing-AAAAAAAAAAA.wav"}
ok(SDN._swap_file(cw, [{"t": 24.0, "file": cw["file"]}, cw], meta, 36.0) == "web-yt-ocean-waves-crashing-BBBBBBBBBBB.wav",
   "  ... a fetched YouTube sound swaps to another download of the same search")
# -- #1 / #7 / #28: the engine's own sounds on clip pages, a hook doc / 3D page; parts.json as a list; a page newer than the video
w(os.path.join(PROJ, "farm", "hf_v1", "index.html"), '<audio id="sx1" class="clip" src="w.wav"></audio><audio id="sx2" class="clip"></audio>'
                                                     '<audio id="ssx3" class="clip"></audio><audio id="vo" src="v.mp3"></audio>')
ok(SDN.engine_sfx("farm:v1") == (3, "clip v1: 3") and SDN.engine_sfx("farm:v2") == (0, ""),
   "#1 a podcast / stream clip page's own whooshes (sx / ssx) are counted - apply stops on them too")
w(os.path.join(PROJ, "doc3d", "hf", "index.html"), '<script>window.SCENE = {"sfx": [{"t": 1, "kind": "whoosh", "auto": true}, {"t": 2, "kind": "pop"}], '
                                                    '"fx": [{"type": "slowmo", "auto": true}]};</script><audio id="sx5" class="clip"></audio>')
ok(SDN.engine_sfx("doc3d")[0] == 2, "  ... a 3D scene's auto sounds (not its auto camera fx) and a hook doc's sx tags on the project's own page")
w(os.path.join(PROJ, "listparts", "parts.json"), [{"dir": "a", "t0": 0, "t1": 5}])
ok(SDN.engine_sfx("listparts") == (0, "") and "render it again" in SDN._engine_msg("listparts", 1, "its page: 1"),
   "#7 parts.json written as a list (a project's own build.py) never crashes brief / apply / auto")
n_, wh_ = SDN.engine_sfx(EN, VID)
os.utime(os.path.join(PROJ, EN + "_p2", "hf", "index.html"), (os.path.getmtime(VID) + 60,) * 2)
n2_, wh2_ = SDN.engine_sfx(EN, VID)
ok("rebuilt after" not in wh_ and "rebuilt after this video was made: part 2" in wh2_ and n2_ == 2, "#28 a part page rebuilt after the video being mixed is named")
# -- #21 / #22: Without + the engine's sounds; apply guards on the cues it really mixes
RP.ROOT = TMP
try:
    for nm, o in (("rp-auto", {"runner": "autopilot", "autopilot": "r1", "sound_pass": True}), ("rp-without", {"sfx": False})):
        w(os.path.join(PROJ, nm, "job.json"), {"options": o})
    ok((RP._build_env("rp-auto") or {}).get("YTA_NO_AUTO_SFX") == "1" and (RP._build_env("rp-without") or {}).get("YTA_NO_AUTO_SFX") == "1"
       and RP._build_env("rp-page") is None, "#21 render_parts: Autopilot and Without requests build with the engine's sounds off too (app.jobs.env's rule)")
finally:
    RP.ROOT = RP_ROOT
w(SDN.SD(EN, "cues.json"), {"v": 2, "cues": [{"t": 1.4, "file": lib("whoosh-cc0"), "vol": 0.3, "why": "cut"}]})
ok("already has 2 of the engine's own" in out_of(SDN.apply, EN, VID, no_sfx=True), "#22 apply stops whenever designed cues meet the engine's own sounds (also on a Without request)")
w(os.path.join(PROJ, EN, "job.json"), {"options": {"sfx": False}})
txt = out_of(SDN.auto, EN, VID)
ok("WARNING" in txt and "chose NO sound effects" in txt and "render again with YTA_NO_AUTO_SFX=1" in txt,
   "#21 auto --no-sfx says so when the render still has the engine's own sounds the member chose to leave out")
os.remove(os.path.join(PROJ, EN, "job.json"))
# -- #25: the web-sound lock on Windows; _put_json's last resort
real_open, n_err = os.open, [0]
def flaky_open(p, *a, **k):
    if p.endswith(".index.lock") and n_err[0] < 3:
        n_err[0] += 1
        raise PermissionError(13, "delete pending")
    return real_open(p, *a, **k)
SDN.os.open = flaky_open
try:
    with SDN._web_lock() as mine_:
        pass
finally:
    SDN.os.open = real_open
ok(mine_ and n_err[0] == 3, "#25 a lock file that is 'delete pending' (PermissionError) is waited for, then taken - never written without it")
real_replace, real_sleep = os.replace, SDN.time.sleep
def no_replace(*a, **k):
    raise PermissionError(13, "held open")
pj_ = os.path.join(TMP, "inplace.json")
SDN.os.replace, SDN.time.sleep = no_replace, lambda s: None
try:
    SDN._put_json(pj_, {"a": 1}, inplace_ok=True)
    try:
        SDN._put_json(pj_, {"a": 2}); raised = False
    except PermissionError:
        raised = True
finally:
    SDN.os.replace, SDN.time.sleep = real_replace, real_sleep
ok(json.load(open(pj_)) == {"a": 1} and raised and not glob.glob(pj_ + ".*.tmp"), "  ... the lock holder writes INDEX.json in place rather than lose it; others still raise")
# -- #8 / #9 / #24: the music loop
y12 = SDN._decode(os.path.join(SDN.MUSIC, "Test Piece.mp3"), SDN.SR, mono=False)
st8 = SDN._music_bed({"file": "Test Piece.mp3", "db": -22, "from": 0, "to": 13.5, "tail": True}, 13.5, [], None, os.path.join(TMP, "bed8.wav"))
yb8, _sr = sf.read(os.path.join(TMP, "bed8.wav"), dtype="float32", always_2d=True)
ok(st8["plays"] == 1 and np.sqrt(np.mean(yb8[:int(1.0 * _sr)] ** 2)) < np.sqrt(np.mean(yb8[int(6 * _sr):int(8 * _sr)] ** 2)) * 0.3,
   "#8 a piece 1.5 s shorter than the bed is not looped (no restart cut off by the tail): it comes in later and ends on its own ending")
sr_ = SDN.SR
body = np.random.default_rng(1).standard_normal((80 * sr_, 2)).astype(np.float32) * 0.2
outro = np.random.default_rng(2).standard_normal((10 * sr_, 2)).astype(np.float32) * 0.2 * 10 ** (-12 / 20)
for k_ in range(3):                                                      # a few loud 100-ms frames inside the quiet outro
    outro[(2 + 3 * k_) * sr_:(2 + 3 * k_) * sr_ + sr_ // 10] *= 10 ** (11 / 20)
a9, b9, _x9 = SDN._loop_points(np.vstack([body, outro]))
ok(b9 <= 81 * sr_, f"#9 a 10-s outro 12 dB down (with loud frames in it) is never repeated: the play ends by {b9 / sr_:.1f} s of 90")
clk = np.zeros((int(20.3 * sr_), 2), np.float32)                         # 20.3 s: its own end is NOT on the beat grid
for k_ in range(40):                                                     # a click track at 120 bpm: a beat every 0.5 s from 0.25 s
    s_ = int((0.25 + 0.5 * k_) * sr_)
    clk[s_:s_ + 240] += np.random.default_rng(k_).standard_normal((240, 2)).astype(np.float32) * 0.8
clk += np.random.default_rng(9).standard_normal(clk.shape).astype(np.float32) * 0.01
a24, b24, x24 = SDN._loop_points(clk)
on_grid = lambda s: abs(((s / sr_ - 0.25) + 0.25) % 0.5 - 0.25) <= 0.05
ok(on_grid(a24) and on_grid(b24) and abs(round(x24 / sr_ / 0.5) * 0.5 - x24 / sr_) <= 0.05 and x24 >= 0.2 * sr_,
   f"#24 the seam is on the beat: in {a24 / sr_:.3f} s / out {b24 / sr_:.3f} s on the 0.5-s grid, a {x24 / sr_:.2f}-s crossfade of whole beats")
lp, _pl = SDN._loop_music(clk, 50 * sr_)
env = np.abs(lp.mean(1))
pk = [i for i in range(sr_ // 4, len(env) - sr_ // 4, sr_ // 100) if env[i:i + sr_ // 100].max() > 0.4]
ons = sorted({round(i / sr_, 2) for i in pk})
ok(len(ons) > 60 and all(on_grid(t * sr_) for t in ons), f"  ... in the looped bed every click stays on the grid ({len(ons)} onsets over {_pl} plays)")

# ------------------------------------------------------------------ 9. round 2 of the review's fixes (2026-11-01, review 4)
print("9. round 2")
# -- #20: "score" / "bed" alone are not music talk
ok(SDN._rules_music("Show the score on screen after every goal.") is None and SDN._rules_music("Show the wreck on the sea bed.") is None
   and SDN._rules_music("Keep the background music quiet.") == "" and SDN._rules_music("A film score that feels epic.") == "epic",
   "#20 'score' / 'bed' alone are no music talk (a football score, the sea bed); 'background music' with no mood is; a film score's mood counts")
# -- #19: rules about the music with no mood: the console's --music pick stays when brief runs again without --music
MK = "music-keep"
shutil.copytree(os.path.join(PROJ, ST2), os.path.join(PROJ, MK), ignore=shutil.ignore_patterns("sound", "out"))
w(os.path.join(PROJ, MK, "rules.txt"), "Keep the background music quiet.")
out_of(SDN.brief, MK, None, sfx=True, ranges=None, music_="Test Piece.mp3")
m1 = (json.load(open(SDN.SD(MK, "ranges.json"))).get("music") or {}).get("file")
txt = out_of(SDN.brief, MK, None, sfx=True, ranges=None)
m2 = (json.load(open(SDN.SD(MK, "ranges.json"))).get("music") or {}).get("file")
ok(m1 == "Test Piece.mp3" and m2 == "Test Piece.mp3" and "WARNING" not in txt,
   "#19 rules with no mood: the console's --music bed stays when brief runs again without --music (no warning, no bed lost)")
# -- #24: one designer is remembered too: a re-brief with a render just over 360 s keeps ONE designer (no flip to 3)
ONE = "one-edge"
W1 = [x for x in W if x["e"] <= 358.0] + [{"w": "end.", "s": 358.2, "e": 358.6}]           # 359.6 s of voice: one designer
w(os.path.join(PROJ, ONE, "words.json"), {"words": W1})
w(os.path.join(PROJ, ONE, "plan.json"), {"shots": [s for s in SHOTS if s["start"] < 355]})
out_of(SDN.brief, ONE, None, sfx=True, ranges=None)
sp1 = json.load(open(SDN.SD(ONE, "split.json"), encoding="utf-8"))
VIDO = os.path.join(PROJ, ONE, "out", ONE + ".mp4"); os.makedirs(os.path.dirname(VIDO))
ff("-f", "lavfi", "-i", "color=c=black:s=16x16:r=1:d=360.4", "-f", "lavfi", "-i", "anullsrc=r=8000:cl=mono", "-t", "360.4", "-c:v", "libx264",
   "-pix_fmt", "yuv420p", "-c:a", "aac", VIDO)
txt = out_of(SDN.brief, ONE, None, sfx=True, ranges=None)
ok(sp1.get("designers") == 1 and SDN._dur(VIDO) > 360 and not os.path.exists(SDN.SD(ONE, "ranges.json")) and "3 Agent calls" not in txt,
   "#24 one designer at 359.6 s is remembered (sound/split.json): a re-brief with a 360.4-s render keeps ONE designer")
out_of(SDN.brief, ONE, None, sfx=True, ranges=3)
ok(os.path.isfile(SDN.SD(ONE, "ranges.json")) and not os.path.exists(SDN.SD(ONE, "split.json")),
   "  ... --ranges 3 still splits it, and the one-designer marker goes")
# -- #5: a clip whose sounds are mixed into its mix.m4a shows no tag: its build counts them in clip.json "auto_sfx"
w(os.path.join(PROJ, "farm", "hf_v3", "index.html"), '<audio id="vo" class="clip" src="media/mix.m4a"></audio>')
w(os.path.join(PROJ, "farm", "hf_v3", "clip.json"), {"mixed": True, "auto_sfx": 4})
w(os.path.join(PROJ, "farm", "hf_v4", "index.html"), '<audio id="sx1" class="clip"></audio><audio id="sx2" class="clip"></audio>')
w(os.path.join(PROJ, "farm", "hf_v4", "clip.json"), {"mixed": False, "auto_sfx": 2})
w(os.path.join(PROJ, "farm", "hf_v5", "clip.json"), {"mixed": True, "auto_sfx": 0})
ok(SDN.engine_sfx("farm:v3") == (4, "clip v3: 4") and SDN.engine_sfx("farm:v4") == (2, "clip v4: 2") and SDN.engine_sfx("farm:v5") == (0, ""),
   "#5 sounds mixed into a clip's mix.m4a (no tag) are counted from clip.json auto_sfx; a tag and its count are never added up")
# -- #5 / #6: a real clipper build (ffmpeg faked): its automatic sounds are counted, and YTA_NO_AUTO_SFX leaves none - devices' pops too
from studio import clipper as CL, clipstyles as CST, shorts as SHO      # noqa: E402
CLP = os.path.join(TMP, "clipproj")
_cl = (CL.P, CL.cut_pieces, CL.run, CL._music_file, SHO.mix_audio)
CL.P = lambda slug, *a: os.path.join(CLP, slug, *a)
CL.cut_pieces = lambda *a, **k: []
CL.run = lambda cmd: open(cmd[-1], "wb").close() if cmd and isinstance(cmd[-1], str) and os.path.isdir(os.path.dirname(cmd[-1]) or ".") else None
CL._music_file = lambda *a, **k: os.path.join(SDN.MUSIC, "Test Piece.mp3")
SHO.mix_audio = lambda *a, **k: None
w(os.path.join(CLP, "pod", "words.json"), {"words": [{"w": x, "s": round(0.2 + i * 0.4, 2), "e": round(0.5 + i * 0.4, 2)}
                                                     for i, x in enumerate("the frigate left port at dawn and the crew watched the water".split())]})
open(os.path.join(CLP, "pod", "podcast.mp4"), "wb").close()
got = {}
try:
    for mus in (False, True):
        for env in (None, "1"):
            if env:
                os.environ["YTA_NO_AUTO_SFX"] = env
            else:
                os.environ.pop("YTA_NO_AUTO_SFX", None)
            c_ = {"id": "c1", "segments": [[0.0, 5.0]], "fx": [{"type": "arrow", "a": 1.0, "b": 2.0}], **({"music": "auto"} if mus else {})}
            with contextlib.redirect_stdout(io.StringIO()):
                CL.build_short("pod", c_, CST.get("pop"), {"style": "pop"})
            html = open(os.path.join(CLP, "pod", "hf_c1", "index.html"), encoding="utf-8").read()
            cj_ = json.load(open(os.path.join(CLP, "pod", "hf_c1", "clip.json"), encoding="utf-8"))
            got[(mus, env)] = (len(re.findall(r'<audio\b[^>]*\bid="sx\d+"', html)), cj_.get("auto_sfx"), cj_.get("mixed"))
finally:
    os.environ.pop("YTA_NO_AUTO_SFX", None)
    CL.P, CL.cut_pieces, CL.run, CL._music_file, SHO.mix_audio = _cl
ok(got[(False, None)][0] >= 2 and got[(False, None)][1] == got[(False, None)][0] and got[(True, None)] == (0, got[(False, None)][0], True),
   f"#5 a clip's automatic sounds (the start whoosh, a device's pop) are counted - as tags, or mixed into its music with no tag ({got})")
ok(got[(False, "1")][:2] == (0, 0) and got[(True, "1")][:2] == (0, 0),
   "#6 built with YTA_NO_AUTO_SFX=1 a clip has none of the engine's sounds - a shorts device's pop included - so apply never refuses it")
# -- #7 / #9: the Head Cast box asks the page's estimate for ONE designer (as brief makes it), the same text the SOUND block quotes
src_srv = open(os.path.join(ROOT, "app", "server.py"), encoding="utf-8").read()
src_js = open(os.path.join(ROOT, "app", "static", "sfxpick.js"), encoding="utf-8").read()
src_ix = open(os.path.join(ROOT, "app", "static", "index.html"), encoding="utf-8").read()
hc = re.search(r'SfxPick\.set\("headcast",hl\?\{([^}]*)\}', src_ix)
e1, e3 = SDN.estimate("long", [663], 1, 1, guess=False, single=True), SDN.estimate("long", [663], 1, 1, guess=False)
ok(hc and "single:true" in hc.group(1) and 'b.single ? "&single=1"' in src_js and 'single=(a.get("single") or "") in ("1", "true")' in src_srv
   and e1["text"] == SDN.estimate("long", 663, single=True)["text"] and "3 real" not in e1["text"] and e1["text"] != e3["text"],
   "#7/#9 the Head Cast box sends single=1, the endpoint passes it on: the page shows the one-designer estimate the SOUND block quotes")

# -- the brief times an overlay where hf_build draws it: a word INSIDE its shot that starts with at_word, 0.12 s before it
# (2026-11-01 test: an exact-word search over the rest of the video put "Fight to the last shell" 130 s late)
W = [{"w": "They", "s": 10.0, "e": 10.2}, {"w": "kept", "s": 10.2, "e": 10.5}, {"w": "fighting,", "s": 10.6, "e": 11.0},
     {"w": "fight", "s": 40.0, "e": 40.3}]
t_, d_ = SDN._overlay_at({"type": "lower_third", "at_word": "Fight", "dur": 3.0}, W, 9.5, 14.0)
t2_, _d2 = SDN._overlay_at({"type": "tag", "at_word": "Yamato", "at": 1.0, "dur": 3.0}, W, 9.5, 14.0)
_t3, d3 = SDN._overlay_at({"type": "tag", "dur": 3.2}, W, 9.5, 10.6)
ok(abs(t_ - 10.48) < 1e-6 and d_ == 3.0 and abs(t2_ - 10.5) < 1e-6 and d3 < 0.8,
   "an overlay is timed as hf_build draws it: a word in its shot that starts with at_word (fight -> fighting, never the later 'fight'), "
   "0.12 s early; no such word: shot start + at; too short to draw: skipped")

shutil.rmtree(TMP, ignore_errors=True)
print(f"ALL OK ({N[0]} checks)")
