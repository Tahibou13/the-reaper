"""Video Reaper PRECISION PROTOCOL (app/reaper.py study / compare / precision, 2026-11-07): every shot studied, every device proven,
the clone compared with the reference side by side before `done` lets a style into the catalog.
Why: Papa Tahibou TALL - members' clones came out loose because their requests were loose ("be super precise like I do with you: analyse the
shots across multiple videos, really see how the videos were edited").

  .venv\\Scripts\\python.exe tools\\reaper_precision_selftest.py     -> "ALL OK (N checks)" or the first failed check
  REAPER_ALL=1 ... reaper_precision_selftest.py                    -> every failed check, then "FAILED: x of N"

Runs in a temp user_styles folder (studio.user_styles.DIR pointed there) on a synthetic reference made by ffmpeg (8 coloured shots, a
title that pops in twice). No network, no render (the "preview" is a copy of the reference).

8-10 (2026-11-14, two members' reaps of a GTA 6 channel: "Claude hasn't been able to match the style" - check / done said OK while
the reap's own evidence said otherwise): done refuses (a) a one-off seen twice, (b) a graphic SHOTLIST.md names that devices.json
does not list, (c) one moment proving two devices / 2 sightings of one moment, (d) the member's own video studied only in windows
(its whole-video sheets + an INVENTORY), (e) a studied video in another look, kept without a word, (f) MATCH.md without a second
look (research/AUDIT.md) or claiming more than it, (g) a '?' anywhere in SHOTLIST.md / BREAKDOWN.md; reapchannel swap / app.reaper
own (a stand-in download); app.reaper preview with a page that holds '≈' (the node check read it as cp1252); the docs + the page.

11 (2026-11-15 review of those rules; every check of 11 that is no fixture / control fails on af9aab9): words on screen are never a
'?' of doubt or a [device] ('WHO WOULD WIN?', 'WHAT'S HIDING IN?'; since review 3 a '?'-only word and a [..] on screen go in
"double quotes": "???", "MODE [3 LIGHT]"); the messages carry no other reap's on-screen words; a one-off that names a video ('v2:
<its graphics>', 'v3 graphics'), lists 3 graphics or is seen nowhere is refused, a text one-off's plain seconds after its window are
each a moment; done refuses a compare of a reel that is no real render of theme.py as it is now (no research/preview.json, the
demo-page fallback, an older preview, a reel older than theme.py, another video than the reel); one device's variant written as a
sentence is never read for the look (review 3: only the "## Looks" lines are), and the "other look" refusal says a variant is
"vN: same look"; every device's template must be on screen in the reel at its "ours" (left out, cut short, started later - also a
later device of a shared template), compare prints a NOTE for each. The fixtures of 4 and 8 carry the real render's
research/preview.json (R.PREVIEW_V - 3 since 2026-11-16: a v2 record is refused, a template the renderer skipped is refused with its
error and what to fix, never "a clip of its own"), and 4's flow renders again after theme.py changes.

12 (2026-11-15 review 2 of 11, its prose readers replaced by review 3 the same day): ONE LOOK = ONE line per studied video in
BREAKDOWN.md's "## Looks" - exactly "vN: same look", "vN: other look - <what differs>" or "vN: kept - <why it stays although its look
differs>" (the study's skeleton writes a 'vN: ?' line for each studied video); a video with no line, two lines or another verdict is
refused with the exact line to write, "other look" with the swap command (never for the member's own video: keep it or mark the
others), "kept" without a 4+ word reason, and a bare "same look" for a video CHANNEL_STYLE.md measured in another background (its
"**differs between videos**" line); no sentence of BREAKDOWN.md is read for the look any more (review 2 read them: every rewording
fooled it one way or the other); a single-video reap needs no Looks section. A '?' is doubt only where it does not end a word ('?',
'dur ?', '(?)', '???'): 'WHO RULED THE '80s?' and '12 hours in vice city?' pass, words on screen go in "double quotes" and single
quotes mean nothing to the '?' and [name] rules ('???' and '24 hours [live]' in single quotes are refused, "???" passes). A device of a
shared template whose own call the preview left out is told so (two devices on one call are refused); an upload's own names
(My_GTA_video, My_GTA_video_end) and 'ref' are sightings of its one video, a dict sighting may be m:ss or a range; `done` puts a
finished style back as it was after a mistaken user_styles.download_ref when nothing else changed (else it runs today's checks and
says so), and a reference another program holds open stops it with a plain message - exit 1, no traceback, the undo record kept; the
planner text is never refused for STYLE plan "cut_mix" (the planner rule of review 2 refused honest texts - the skill says it); the
skill never calls from-style "a copy". Every check of 12 that changes behaviour in review 3 fails on d983454.

13 (2026-11-15, review 3's own check; every check of 13 that is no fixture / control fails on bb92fc5): the one-off hints read the
entry's own words (its name, why and every "seen", the INVENTORY lines that name it) for a single-QUOTED span ('9:41') - never a
dict's repr (it always holds single quotes) nor a lone apostrophe (the channel's, boss's) -, a "lists N graphics" refusal always ends
with where words on screen inside a name go, and a whole name in double quotes no longer hides a lump's commas; a '?' right after a
combining mark (क्या?, কি?, ดี?, a decomposed OÙ?) ends its word; the '?' refusals quote the words just before the refused '?', never
the first 40 / 50 characters of a long line; `check` prints a problem in any script / an emoji on a cp1252 console (a child
process); PRECISION_FLOW, the Faster flow and both '?' refusals carry the one doubt rule; study appends the "## Looks" section + its
'vN: ?' lines to a BREAKDOWN.md that has none (2+ videos studied), and the Looks texts say a video CHANNEL_STYLE.md measured as
different needs "vN: same look - <why, 4+ words>" - the section is read under today's heading and review 3's."""
import os as _yo, sys as _ys; _ys.path.insert(0, _yo.path.dirname(_yo.path.dirname(_yo.path.abspath(__file__))))  # licence: also when run by path
from yta_license import require as _yta_require; _yta_require()
import contextlib, io, json, os, re, shutil, subprocess, sys, tempfile, time, unicodedata

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from studio import user_styles as U                                    # noqa: E402
from app import reaper as R                                             # noqa: E402

TMP = tempfile.mkdtemp(prefix="reaper_precision_")
U.DIR = os.path.join(TMP, "user_styles")
SID = "zz_precision_test"
N, FAILED = [0], []
ALL = os.environ.get("REAPER_ALL") == "1"                               # report every failed check (the old code: which ones fail)


def ok(cond, what):
    N[0] += 1
    if not cond:
        if ALL:
            FAILED.append(what); print(f"  FAIL {what}", flush=True); return False
        shutil.rmtree(TMP, ignore_errors=True)
        raise SystemExit(f"FAILED: {what}")
    print(f"  ok  {what}", flush=True)
    return True


def run(*a):
    out = io.StringIO()
    code = 0
    with contextlib.redirect_stdout(out):
        try:
            R.main(list(a))
        except SystemExit as e:
            code = e.code if isinstance(e.code, int) else 1
            if not isinstance(e.code, int) and e.code:
                print(e.code)
    return code, out.getvalue()


def make_ref(dst, colors, secs, title_at=(), size="640x360", fps=24):
    font = os.path.join(ROOT, "library", "fonts", "AbrilFatface-400.ttf").replace("\\", "/").replace(":", r"\:")
    ins, chain = [], []
    for k, (c, d) in enumerate(zip(colors, secs)):
        ins += ["-f", "lavfi", "-i", f"color=c={c}:s={size}:r={fps}:d={d}"]
        chain.append(f"[{k}:v]")
    en = "+".join(f"between(t,{a},{a + 1.5})" for a in title_at) or "0"
    fc = ("".join(chain) + f"concat=n={len(colors)}:v=1:a=0[v];[v]drawtext=fontfile='{font}':text='BIG TITLE':fontsize=48:"
          f"fontcolor=white:x=(w-text_w)/2:y=h*0.2:enable='{en}'[o]")
    subprocess.run(["ffmpeg", "-v", "error", "-y", *ins, "-filter_complex", fc, "-map", "[o]", "-c:v", "libx264", "-preset", "veryfast",
                    "-pix_fmt", "yuv420p", dst], check=True)


os.makedirs(U.path(SID, "ref"), exist_ok=True)
COLS = ["0x1d3557", "0xe63946", "0xf1faee", "0x457b9d", "0x2a9d8f", "0xe9c46a", "0xf4a261", "0x264653"]
SECS = [3.0, 2.5, 3.5, 2.0, 4.0, 3.0, 2.5, 3.5]
make_ref(U.path(SID, "ref", "ref.mp4"), COLS, SECS, title_at=(1.0, 12.5))
REQ = {"id": SID, "name": "Precision Test", "niche": "Test niche", "notes": "", "files": ["ref/ref.mp4"], "status": "waiting",
       "stage": "", "pct": 0, "detail": "", "created": time.time()}
os.makedirs(U.path(SID), exist_ok=True)
json.dump(REQ, open(os.path.join(U.DIR, SID, "request.json"), "w"))

print("1. the protocol is said where the member's Claude starts")
c_, o_ = run("show", SID)
ok("PRECISION PROTOCOL" in o_ and f"pick {SID} --n 3" in o_,
   "show prints the 6 steps, with this request's id in the commands (widen a one-video link to 3 videos)")
ok("study " + SID in o_ and "compare " + SID in o_ and "MATCH.md" in o_ and "devices.json" in o_ and "{" in o_,
   "...study / compare / devices.json / MATCH.md named, the devices.json layout printed with its braces")
ok("INVENTORY" in o_ and f"sheets {SID} 2" in o_ and f"app.reaper own {SID}" in o_ and "AUDIT.md" in o_ and "borrow" in o_
   and "studio.animbuilder list --all --search" in o_ and f"reapchannel swap {SID}" in o_ and "never_copied" in o_
   and "[brackets]" in o_ and "60-second sample" in o_,
   "...and the 2026-11-14 steps: the member's own video in full (sheets + INVENTORY, `own` for a channel request's video), the "
   "catalog search + borrow before a one-off, one look (swap), names in [brackets], the second look (AUDIT.md), the member message")
c_, o_ = run("start", SID)
ok(c_ == 0 and "PRECISION PROTOCOL" in o_, "start says the protocol in one line")

print("2. every shot, measured")
c_, o_ = run("study", SID)
shots = json.load(open(U.path(SID, "research", "study", "ref", "shots.json"), encoding="utf-8"))
ok(c_ == 0 and 7 <= len(shots) <= 9 and abs(sum(SECS) - shots[-1]["end"]) < 0.6,
   f"study: {len(shots)} shots found in the 8-shot reference (cut times from studio.doc3d.study)")
ok(os.path.exists(U.path(SID, "research", "study", "ref", "sheet_00.jpg")) and os.path.exists(U.path(SID, "research", "study", "ref", "summary.md")),
   "...its sheets (each shot's first / middle / last frame) and summary")
sl = open(U.path(SID, "research", "SHOTLIST.md"), encoding="utf-8").read()
rows = [x for x in sl.splitlines() if re.match(r"^\| \d+ \|", x)]
ok(len(rows) == len(shots) and all(x.count("| ?") == 4 for x in rows) and "## ref" in sl, "SHOTLIST.md: one row per shot, 4 cells to describe")
bd = open(U.path(SID, "research", "BREAKDOWN.md"), encoding="utf-8").read()
ok("median" in bd and "cuts" in bd and "## Type" in bd and "## Devices" in bd and bd.count("?") >= 8,
   "BREAKDOWN.md: the measured rhythm / light filled in, every by-eye part a '?'")
c2, o2 = run("study", SID)
ok("already studied" in o2 and open(U.path(SID, "research", "SHOTLIST.md"), encoding="utf-8").read() == sl,
   "a second study reuses the work and never rewrites the shot list")

print("3. done refuses a lazy clone, in plain words")
R.scaffold(U.read(SID))
shutil.copy(U.path(SID, "ref", "ref.mp4"), U.path(SID, "preview.mp4"))
shutil.copy(U.path(SID, "ref", "ref.mp4"), U.path(SID, "reel.mp4"))
q = R.precision(U.read(SID))
txt = "\n".join(q)
ok("SHOTLIST.md" in txt and "still '?'" in txt and "BREAKDOWN.md" in txt and "devices.json is missing" in txt,
   f"precision(): the open shot list, the open breakdown, no devices.json ({len(q)} items)")
c_, o_ = run("done", SID)
ok(c_ != 0 and "precision protocol" in o_ and U.read(SID)["status"] != "ready", "done refuses - the style stays out of the catalog")

print("4. filled, proven, compared")
filled = re.sub(r"\| \? \| \? \| \? \| \? \|", "| a coloured plate | none | still | - |", sl)
open(U.path(SID, "research", "SHOTLIST.md"), "w", encoding="utf-8").write(filled)
open(U.path(SID, "research", "BREAKDOWN.md"), "w", encoding="utf-8").write(re.sub(r"(?m)(:\s*)?\?\s*$", r"\1measured: see the seq strips", bd))
mod = U._load(SID)
TPL = [fn.__name__ for fn in mod.TEMPLATES]
ok(len(TPL) >= 2 and all(t.startswith(SID + "_") for t in TPL), f"the scaffold's templates: {TPL}")


def fake_preview(sid, spans, **extra):
    """research/preview.json as `app.reaper preview` writes it for a real render through hf_build (R.PREVIEW_V: where each template is drawn in
    the reel) - the stand-in reel here is a copy of the reference"""
    os.makedirs(U.path(sid, "research"), exist_ok=True)
    json.dump(dict({"through": "hf_build", "v": R.PREVIEW_V, "at": time.time(), "project": f"projects/_reapprev_{sid}", "shots": len(spans),
                    "templates": [{"type": t_, "shot": k_ + 1, "demo": a_, "demo_end": b_, "reel": a_, "end": b_}
                                  for k_, (t_, a_, b_) in enumerate(spans)], "left_out": [], "keys": [], "notes": []}, **extra),
              open(U.path(sid, "research", "preview.json"), "w", encoding="utf-8"))


fake_preview(SID, [(TPL[0], 0.0, 24.0), (TPL[1], 0.0, 24.0)])
dev = {"devices": [{"name": "big title", "template": TPL[0], "ref": "ref@1.6", "seen": ["ref@1.6", "ref@13.1"], "ours": 1.6, "dur": 0.6}],
       "one_offs": [], "helpers": {t: "the scaffold's own example (test)" for t in TPL[2:]}}
json.dump(dev, open(U.path(SID, "research", "devices.json"), "w"))
txt = "\n".join(R.precision(U.read(SID)))
ok(f"theme.py builds {TPL[1]}" in txt and "no side-by-side compare" in txt,
   "a template no device of the reference uses is refused (nothing the reference does not do); no compare yet")
dev["devices"].append({"name": "photo card", "template": TPL[1], "ref": "ref@6.0", "seen": ["ref@6.0"], "ours": 4.0})
json.dump(dev, open(U.path(SID, "research", "devices.json"), "w"))
ok("seen 1 time(s)" in "\n".join(R.precision(U.read(SID))), "a device seen once is a one-off unless it says why it is once per video")
dev["devices"][1]["once"] = "the opening card of every video (one per video)"
json.dump(dev, open(U.path(SID, "research", "devices.json"), "w"))
c_, o_ = run("compare", SID)
cmp_ = os.path.join(U.DIR, SID, "research", "compare_01.jpg")
ok(c_ == 0 and os.path.exists(cmp_) and "MATCH.md" in o_, "compare: research/compare_01.jpg (reference | ours, the motion strips)")
from PIL import Image                                                    # noqa: E402
with Image.open(cmp_) as im:
    size = im.size
ok(size[0] == 640 * 2 + 30 and size[1] > 2 * 360, f"...one row per device, side by side ({size[0]}x{size[1]})")
txt = "\n".join(R.precision(U.read(SID)))
ok("MATCH.md is missing" in txt, "no MATCH.md yet: refused")
open(U.path(SID, "research", "MATCH.md"), "w", encoding="utf-8").write("big title: MATCH\nphoto card: CLOSE\n")
ok("CLOSE without saying" in "\n".join(R.precision(U.read(SID))), "CLOSE needs what still differs and why")
open(U.path(SID, "research", "MATCH.md"), "w", encoding="utf-8").write("big title: OFF - the font is too thin\nphoto card: CLOSE - "
                                                                       "the paper texture is ours, not theirs (theirs is a stock photo)\n")
ok("is OFF" in "\n".join(R.precision(U.read(SID))), "an OFF device must be fixed first")
open(U.path(SID, "research", "MATCH.md"), "w", encoding="utf-8").write("- big title: MATCH\n- photo card: CLOSE - the paper texture is "
                                                                       "ours, not theirs (theirs is a stock photo)\n")
txt = "\n".join(R.precision(U.read(SID)))
ok("whole-video sheets pass" in txt and "AUDIT.md is missing" in txt,
   "(2026-11-14) the member's own video still needs its whole-video sheets pass; MATCH.md its second look")
c_, o_ = run("sheets", SID, "2")
sj = json.load(open(U.path(SID, "research", "sheets.json"), encoding="utf-8")) if os.path.exists(U.path(SID, "research", "sheets.json")) else {}
ok(c_ == 0 and (sj.get("ref/ref.mp4") or {}).get("every") == 2 and abs((sj.get("ref/ref.mp4") or {}).get("duration", 0) - sum(SECS)) < 1,
   f"sheets {SID} 2: the whole video, recorded in research/sheets.json ({sj})")
sl2 = open(U.path(SID, "research", "SHOTLIST.md"), encoding="utf-8").read()
ok("## INVENTORY ref" in sl2 and "has no INVENTORY" not in "\n".join(R.precision(U.read(SID))),
   "...and SHOTLIST.md gets the INVENTORY skeleton of the member's own video (its '?' asks for the list)")
INV1 = ("## INVENTORY ref (the whole video, 0:24 - research/sheet_01.jpg)\n\n- [big title] 0:01, 0:12\n- [photo card] 0:06\n")
open(U.path(SID, "research", "SHOTLIST.md"), "w", encoding="utf-8").write(re.sub(r"(?s)## INVENTORY ref.*?(?=\n## |\Z)", INV1, sl2))
AUD1 = ("# AUDIT - a second look at MATCH.md\n- big title: MATCH - compare_01: same size and place, lands on the same frame\n"
        "- photo card: CLOSE - compare_01: the paper texture differs (theirs is a stock photo)\n")
open(U.path(SID, "research", "AUDIT.md"), "w", encoding="utf-8").write(AUD1)
ok(R.precision(U.read(SID)) == [], f"all there: nothing left {R.precision(U.read(SID))}")
os.utime(U.path(SID, "theme.py"), (time.time() + 5, time.time() + 5))
ok("older than the last change" in "\n".join(R.precision(U.read(SID))), "theme.py changed after the compare: preview + compare again")
c_, o_ = run("compare", SID)
os.utime(U.path(SID, "theme.py"), (time.time() - 5, time.time() - 5))
for f_ in (U.path(SID, "reel.mp4"), U.path(SID, "preview.mp4")):   # (the preview again after theme.py's change - a stand-in render)
    os.utime(f_, (time.time() - 4, time.time() - 4))
os.utime(U.path(SID, "research", "AUDIT.md"), (time.time() - 30, time.time() - 30))
ok("AUDIT.md is older than the last compare" in "\n".join(R.precision(U.read(SID))), "...and the second look runs again on the new pages")
open(U.path(SID, "research", "AUDIT.md"), "w", encoding="utf-8").write(AUD1)
c_, o_ = run("done", SID)
ok(c_ == 0 and U.read(SID)["status"] == "ready", f"done: ready (in the catalog) {o_[-300:]}")

print("5. which references are studied")
CH = "zz_precision_chan"
os.makedirs(U.path(CH, "refs"), exist_ok=True)
files = []
for v in range(1, 5):
    for w in range(1, 4):
        f = U.path(CH, "refs", f"v{v}_w{w}.mp4")
        make_ref(f, COLS[:2], [1.0, 1.0], size="160x90")
        files.append(f"refs/v{v}_w{w}.mp4")
json.dump(dict(REQ, id=CH, files=files, channel={"url": "https://youtu.be/xxxxxxxxxxx", "n": 4, "kind": "long"}),
          open(os.path.join(U.DIR, CH, "request.json"), "w"))
names = [n for n, *_ in R._study_refs(U.read(CH))]
ok(names == ["v1_w1", "v1_w2", "v2_w1", "v2_w2", "v3_w1", "v3_w2"], f"a channel request: the top 3 videos' first 2 windows ({names})")
LG = "zz_precision_long"
os.makedirs(U.path(LG, "ref"), exist_ok=True)
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "color=c=black:s=64x36:r=2:d=600", "-c:v", "libx264", "-preset", "ultrafast",
                U.path(LG, "ref", "ref.mp4")], check=True)
json.dump(dict(REQ, id=LG), open(os.path.join(U.DIR, LG, "request.json"), "w"))
sr = R._study_refs(U.read(LG))
ok([n for n, *_ in sr] == ["ref_open", "ref_mid", "ref_end"] and sr[1][2] == 270.0 and sr[2][2] == 520.0 and sr[0][3] == 150.0,
   f"a 10-min single reference: 3 windows in the video's own time ({[(n, a, l) for n, _, a, l in sr]})")

print("6. faster strips, the channel tool too")
c_, o_ = run("seq", SID, "pop:1.0:1.5:10")
ok(c_ == 0 and os.path.exists(U.path(SID, "research", "seq", "pop.jpg")) and "10 fps" in o_, "seq name:start:dur:10 = 10 fps strips")
c_, o_ = run("seq", SID, "slow:0:2")
ok(c_ == 0 and "fps" not in o_, "...4 fps as before without it")

print("7. the docs")
from tools._docs import docs_text                   # noqa: E402  CLAUDE.md + the .claude/skills (this section: the video-reaper skill)
cm = docs_text()
ok("PRECISION PROTOCOL" in cm and "app.reaper study" in cm and "app.reaper compare" in cm and "MATCH.md" in cm,
   "the docs: the Video Reaper section carries the protocol")
wn = json.load(open(os.path.join(ROOT, "library", "whatsnew.json"), encoding="utf-8"))
e_ = next((e for e in wn if e.get("id") == "2026-11-07-precise-clones"), {})
ok(e_ and e_["title"].startswith(("New:", "Fix:")) and e_.get("try") and not any(x in json.dumps(e_) for x in (".py", "studio.", "/api/")),
   "What's new: the entry, plain words")

# ================================================================== 8. complete + honest (2026-11-14)
print("8. complete + honest: what the reap's own evidence says, done says too (a GTA 6 channel's reaps, 2026-11-14)")
HS = "zz_honest"
os.makedirs(U.path(HS, "ref"), exist_ok=True)
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "color=c=0x223344:s=64x36:r=2:d=600", "-c:v", "libx264", "-preset",
                "ultrafast", "-pix_fmt", "yuv420p", U.path(HS, "ref", "ref.mp4")], check=True)
shutil.copy(U.path(HS, "ref", "ref.mp4"), U.path(HS, "preview.mp4"))
json.dump(dict(REQ, id=HS, name="Honest test", status="running"), open(os.path.join(U.DIR, HS, "request.json"), "w"))
open(U.path(HS, "theme.py"), "w", encoding="utf-8").write(
    'ID = "zz_honest"\n\n\ndef zz_honest_title(ctx, t0, dur, text=""):\n    return None\n\n\ndef zz_honest_map(ctx, t0, dur):\n    return None\n\n\n'
    'def zz_honest_chart(ctx, t0, dur):\n    return None\n\n\nTEMPLATES = [zz_honest_title, zz_honest_map, zz_honest_chart]\n'
    'THEME = {"accent": "#ffffff", "faces": [], "css": ""}\nSTYLE = {"name": "Honest test", "niche": "test", "tagline": "a test", "description": '
    '"a test", "templates": ["Title"], "plan": {}, "shot_len": "3-5", "planner": "x (zz_honest_title, zz_honest_map, zz_honest_chart)"}\n\n\ndef demo(hf):\n    return None\n')
for nm_, off_ in (("ref_open", 0.0), ("ref_mid", 270.0), ("ref_end", 520.0)):     # the 10-min reference's 3 study windows
    os.makedirs(U.path(HS, "research", "study", nm_), exist_ok=True)
    json.dump([{"i": 0, "start": 0.0, "end": 5.0, "len": 5.0, "in": "start", "motion": 1}],
              open(U.path(HS, "research", "study", nm_, "shots.json"), "w"))
    json.dump({"name": nm_, "video": "ref/ref.mp4", "offset": off_}, open(U.path(HS, "research", "study", nm_, "meta.json"), "w"))
ok([n for n, *_ in R._study_refs(U.read(HS))] == ["ref_open", "ref_mid", "ref_end"], "the fixture: a 10-min upload studied in 3 windows")
HDR = ("| # | at | len | in | motion | on screen | layers / device | camera | text |\n|---|---|---|---|---|---|---|---|---|\n")
INV_OK = ("## INVENTORY ref (the whole video, 10:00 - research/sheet_01-06.jpg)\n\n- [title] 0:10, 4:40, 7:30\n- [map] 0:40, 9:00\n"
          "- [chart] 5:00, 7:00\n- [watermark] 0:00-10:00\n")
ROWS_OK = ("## ref_open (4 shots, median 8.0 s)\n\n" + HDR +
           "| 0 | 0.0 | 9.0 | start | 3 | footage - a road at dusk | none | still | - |\n"
           "| 1 | 9.0 | 6.0 | cut | 3 | footage - a street | [title] pops in, centre | still | WHO WOULD WIN? |\n"
           "| 2 | 15.0 | 10.0 | cut | 2 | the drawn stage | [calendar card] flips NOV 9 -> 19 | push in | NOV 19 |\n"
           "| 3 | 25.0 | 30.0 | cut | 2 | footage - a city from above | [map] pins drop on the city | still | - |\n\n"
           "## ref_mid (2 shots, median 22.5 s)\n\n" + HDR +
           "| 0 | 270.0 | 25.0 | cut | 3 | footage - a harbour | [title] again, top | still | \"THE END?\" |\n"
           "| 1 | 295.0 | 20.0 | cut | 3 | the drawn stage | [chart] bars rise | still | - |\n\n"
           "## ref_end (2 shots, median 37.5 s)\n\n" + HDR +
           "| 0 | 520.0 | 30.0 | cut | 3 | footage - a road | [map] a route draws | still | - |\n"
           "| 1 | 550.0 | 45.0 | cut | 3 | footage - the sea | none | still | - |\n")
BD_OK = ("# BREAKDOWN - Honest test\nMeasured numbers by `study`; every \"?\" is filled by eye.\n\n## Rhythm\n- measured: 8 shots - median 9.0 s\n\n"
         "## Type\n- title: Montserrat 900, 96 px, white, the words \"WHO WOULD WIN?\"\n\n## Devices\n- title, map, chart (devices.json)\n")
DEV_OK = {"devices": [{"name": "title", "template": "zz_honest_title", "ref": "ref_open@10.0", "seen": ["ref_open@10.0", "ref_mid@280.0"],
                       "ours": 1.0, "dur": 0.5},
                      {"name": "map", "template": "zz_honest_map", "ref": "ref_open@40.0", "seen": ["ref_open@40.0", "ref_end@540.0"],
                       "ours": 3.0, "dur": 0.5},
                      {"name": "chart", "template": "zz_honest_chart", "ref": "ref_mid@300.0", "seen": ["ref_mid@300.0", "ref@420.0"],
                       "ours": 5.0, "dur": 0.5}],
          "one_offs": [{"name": "calendar card", "seen": ["ref_open@20.0"], "why": "the release countdown of one video"}],
          "never_copied": ["watermark: the channel's name, top-centre - their branding"], "helpers": {}}
MATCH_OK = "- title: MATCH\n- map: CLOSE - our pins are 10 % smaller (theirs are hand drawn)\n- chart: MATCH\n"
AUDIT_OK = ("# AUDIT - a second look at MATCH.md\n- title: MATCH - compare_01: the title lands on the same frame, same size\n"
            "- map: CLOSE - compare_01: our pins are smaller than theirs\n- chart: MATCH - compare_01: the bars rise the same way\n")
PV_OK = {"through": "hf_build", "v": R.PREVIEW_V, "at": 1.0, "project": "projects/_reapprev_zz_honest", "shots": 3, "keys": [], "notes": [],
         "templates": [{"type": "zz_honest_title", "shot": 1, "demo": 0.5, "demo_end": 2.0, "reel": 0.5, "end": 2.0},
                       {"type": "zz_honest_map", "shot": 2, "demo": 2.5, "demo_end": 4.0, "reel": 2.5, "end": 4.0},
                       {"type": "zz_honest_chart", "shot": 3, "demo": 4.5, "demo_end": 6.0, "reel": 4.5, "end": 6.0}],
         "left_out": []}                                  # (research/preview.json of a real render: each template's place in the reel)


def hs_put(sl=None, bd=None, dev=None, match=None, audit=None, pv=None, cmp_ours="preview.mp4"):
    """the pass state, with one thing changed: theme / preview / devices.json older than the compare, MATCH.md + AUDIT.md newer"""
    rs = U.path(HS, "research")
    pj_ = os.path.join(rs, "preview.json")
    if pv is False:
        if os.path.exists(pj_):
            os.remove(pj_)
    else:
        json.dump(PV_OK if pv is None else pv, open(pj_, "w", encoding="utf-8"))
    open(os.path.join(rs, "SHOTLIST.md"), "w", encoding="utf-8").write(
        "# SHOT LIST - every shot of the references (python -m app.reaper study)\nFill the rows; `done` refuses while a '?' is left.\n\n"
        + (INV_OK + "\n" + ROWS_OK if sl is None else sl))
    open(os.path.join(rs, "BREAKDOWN.md"), "w", encoding="utf-8").write(BD_OK if bd is None else bd)
    json.dump(DEV_OK if dev is None else dev, open(os.path.join(rs, "devices.json"), "w", encoding="utf-8"))
    from PIL import Image as _Im
    _Im.new("RGB", (64, 36), (20, 20, 20)).save(os.path.join(rs, "compare_01.jpg"))
    t_ = time.time()
    for f_ in (U.path(HS, "theme.py"), U.path(HS, "preview.mp4"), os.path.join(rs, "devices.json")):
        os.utime(f_, (t_ - 100, t_ - 100))
    os.utime(os.path.join(rs, "compare_01.jpg"), (t_ - 50, t_ - 50))
    json.dump({"at": t_ - 50, "ours": cmp_ours, "devices": 3, "files": ["compare_01.jpg"]}, open(os.path.join(rs, "compare.json"), "w"))
    open(os.path.join(rs, "MATCH.md"), "w", encoding="utf-8").write(MATCH_OK if match is None else match)
    if audit is not False:
        open(os.path.join(rs, "AUDIT.md"), "w", encoding="utf-8").write(AUDIT_OK if audit is None else audit)
    elif os.path.exists(os.path.join(rs, "AUDIT.md")):
        os.remove(os.path.join(rs, "AUDIT.md"))
    return "\n".join(R.precision(U.read(HS)))


def dev_with(**changes):
    d_ = json.loads(json.dumps(DEV_OK))
    for k_, v_ in changes.items():
        if k_ in ("one_offs", "never_copied", "helpers"):
            d_[k_] = v_
        else:
            next(x for x in d_["devices"] if x["name"] == k_)["seen"] = v_
    return d_


hs_put()
c_, o_ = run("sheets", HS, "2")
ok(c_ == 0 and "## INVENTORY ref (the whole" in open(U.path(HS, "research", "SHOTLIST.md"), encoding="utf-8").read(),
   "sheets over the whole own video (10 min, one frame every 2 s); an INVENTORY already there is kept")
txt = hs_put()
ok(txt == "", f"the PASS case: every device proven at 2 moments, every [name] listed, the whole own video inventoried, one look, "
   f"MATCH.md backed by its second look, no '?' ({txt[:300]})")
c_, o_ = run("check", HS)
ok("precision protocol: OK" in o_, "...check says OK")

print("  (a) a one-off seen twice is no one-off")
txt = hs_put(dev=dev_with(one_offs=[{"name": "calendar card", "seen": ["ref_open@20.0", "ref_end@560.0"], "why": "a countdown"}]))
ok("one-off 'calendar card' is seen 2 times" in txt and "borrow" in txt and "device" in txt,
   "(a) its own 2 sightings: refused as a one-off - a device, a borrowed catalog template or a helper")
txt = hs_put(dev=dev_with(one_offs=["neon room - drawn scenes (v1 + v3: scenes, not overlays)", DEV_OK["one_offs"][0]]))
ok("one-off 'neon room' is seen 2 times" in txt, "(a) a one-off written as text that names 2 videos (v1 + v3)")
txt = hs_put(sl=INV_OK + "\n" + ROWS_OK.replace("| 1 | 550.0 | 45.0 | cut | 3 | footage - the sea | none |",
                                               "| 1 | 550.0 | 45.0 | cut | 3 | footage - the sea | [calendar card] again |"))
ok("one-off 'calendar card' is seen 2 times" in txt, "(a) ...or 2 shots of SHOTLIST.md that name it (2 times in one video)")
txt = hs_put(sl=INV_OK.replace("- [watermark]", "- [calendar card] 0:20, 8:00\n- [watermark]") + "\n" + ROWS_OK)
ok("one-off 'calendar card' is seen 2 times" in txt, "(a) ...or its INVENTORY line with 2 times")
txt = hs_put(dev=dev_with(one_offs=["calendar card"]))
ok("one-off 'calendar card' has no reason" in txt, "(a) a one-off says why it is one per video")
txt = hs_put(dev=dev_with(never_copied=["a glowing grid floor (v1 + v3)"]))
ok("never_copied" in txt and "grid floor" in txt, "never_copied is only the channel's own branding (logo, name, watermark, intro, music)")

print("  (b) every graphic SHOTLIST.md names is in devices.json")
txt = hs_put(sl=INV_OK + "\n" + ROWS_OK.replace("[chart] bars rise", "[chart] bars rise over a [grid floor]"))
ok("devices.json does not list" in txt and "grid floor" in txt and "ref_mid #1" in txt,
   "(b) a [name] in a shot row that devices.json lacks: refused, with where it is")
txt = hs_put(sl=INV_OK.replace("- [watermark]", "- [lower third] 3:00, 6:10\n- [watermark]") + "\n" + ROWS_OK)
ok("devices.json does not list" in txt and "lower third" in txt, "(b) ...a name in the INVENTORY too")
txt = hs_put(sl=INV_OK + "\n" + ROWS_OK.replace("[map] a route draws", "a pink ring round the car + a pill PATROL CAR"))
ok("without naming their device" in txt and "ref_end #0" in txt, "(b) a shot that shows a graphic without its [device name]")
txt = hs_put(sl=INV_OK + "\n" + ROWS_OK.replace("[map] a route draws", "[maps] a route draws"))
ok("devices.json does not list" not in txt, "(b) ...a plural, a template name or a one-off's longer name still resolve")

print("  (c) one moment proves one device; 2 sightings = 2 different moments")
txt = hs_put(dev=dev_with(chart=["ref_mid@300.0", "ref_open@10.0"]))
ok("the same moment" in txt and "'title'" in txt and "'chart'" in txt, "(c) ref_open@10.0 as a sighting of 2 devices: refused")
txt = hs_put(dev=dev_with(title=["ref_open@10.0", "ref_open@10.8"]))
ok("2 different moments" in txt and "'title'" in txt, "(c) 2 sightings 0.8 s apart = one moment: refused")
txt = hs_put(dev=dev_with(map=["ref_open@30.0", "ref_open@50.0"]))
ok("2 different moments" in txt and "'map'" in txt, "(c) 2 sightings inside ONE appearance (shot #3 shows it the whole time): refused")

print("  (d) the member's own video, all of it")
txt = hs_put(sl=ROWS_OK)
ok("has no INVENTORY" in txt and "ref/ref.mp4" in txt, "(d) no INVENTORY section: refused")
txt = hs_put(sl="## INVENTORY ref\n\n- [title] 0:10, 4:40\n- [map] 0:40, 9:00\n- [chart] 5:00\n\n" + ROWS_OK)
ok("inside the stretches the shot study already covered" in txt, "(d) an INVENTORY with only the study windows' times: refused")
txt = hs_put(sl=INV_OK.replace("9:00", "19:00") + "\n" + ROWS_OK)
ok("past the end" in txt, "(d) a time past the video's end: refused")
SJ = U.path(HS, "research", "sheets.json")
if os.path.exists(SJ):
    os.rename(SJ, SJ + ".bak")
txt = hs_put()
ok("whole-video sheets pass" in txt and f"sheets {HS} 2" in txt, "(d) no whole-video sheets pass recorded: refused (the command named)")
if os.path.exists(SJ + ".bak"):
    os.rename(SJ + ".bak", SJ)
SE = "zz_sent"                                      # a channel request made from a video: only windows of it on this PC
os.makedirs(U.path(SE, "refs"), exist_ok=True)
for w_ in (1, 2):
    for v_ in (1, 2):
        make_ref(U.path(SE, "refs", f"v{v_}_w{w_}.mp4"), COLS[:2], [1.0, 1.0], size="160x90")
json.dump(dict(REQ, id=SE, status="running", files=[f"refs/v{v}_w{w}.mp4" for v in (1, 2) for w in (1, 2)],
               channel={"url": "https://youtu.be/AAAAAAAAAA1", "n": 2, "kind": "long"}), open(os.path.join(U.DIR, SE, "request.json"), "w"))
json.dump({"id": SE, "kind": "long", "n": 2, "picks": [
    {"n": 1, "id": "AAAAAAAAAA1", "url": "https://www.youtube.com/watch?v=AAAAAAAAAA1", "title": "the video sent", "dur": 2.0, "seed": True,
     "refs": [{"file": "refs/v1_w1.mp4", "w": "w1", "a": 0.0, "b": 2.0}, {"file": "refs/v1_w2.mp4", "w": "w2", "a": 0.0, "b": 2.0}]},
    {"n": 2, "id": "BBBBBBBBBB2", "url": "https://www.youtube.com/watch?v=BBBBBBBBBB2", "title": "another", "dur": 2.0,
     "refs": [{"file": "refs/v2_w1.mp4", "w": "w1", "a": 0.0, "b": 2.0}, {"file": "refs/v2_w2.mp4", "w": "w2", "a": 0.0, "b": 2.0}]}],
    "bench": []}, open(U.path(SE, "channel.json"), "w"))
txt = "\n".join(R.precision(U.read(SE)))
ok(f"python -m app.reaper own {SE}" in txt and "the video sent" in txt,
   "(d) a channel request made from a video: that video is only here in windows - `own` downloads it whole first")
from studio import linkdl as LD                                           # noqa: E402
_dl, GOT = LD.download, []


def _fake_dl(url, out, progress=None, **k):                                # a stand-in: no YouTube download in a selftest
    GOT.append(url); shutil.copy(U.path(HS, "ref", "ref.mp4"), out)
    return {"title": "the video sent", "duration": 600, "uploader": "Somebody", "url": url, "id": "AAAAAAAAAA1", "site": "Youtube", "mb": 1}


LD.download = _fake_dl
try:
    c_, o_ = run("own", SE)
finally:
    LD.download = _dl
rq_ = U.read(SE)
ok(c_ == 0 and GOT == ["https://www.youtube.com/watch?v=AAAAAAAAAA1"] and rq_["files"][0] == "ref/ref.mp4"
   and (rq_.get("sent_video") or {}).get("id") == "AAAAAAAAAA1" and rq_["status"] == "running",
   f"own: the video sent, whole, into ref/ref.mp4 (first in files, the request keeps running) {o_[-200:]}")
txt = "\n".join(R.precision(U.read(SE)))
ok(f"own {SE}" not in txt and "whole-video sheets pass" in txt, "...then its whole-video sheets pass is what is left")
c_, o_ = run("own", SE)
ok(c_ == 0 and "already" in o_ and GOT == ["https://www.youtube.com/watch?v=AAAAAAAAAA1"], "own again: already here, nothing downloaded")

print("  (e) one look")
LK = "zz_looks"
os.makedirs(U.path(LK, "refs"), exist_ok=True)
for v_ in (1, 2, 3):
    for w_ in (1, 2):
        make_ref(U.path(LK, "refs", f"v{v_}_w{w_}.mp4"), COLS[:2], [1.0, 1.0], size="160x90")
        os.makedirs(U.path(LK, "research", "study", f"v{v_}_w{w_}"), exist_ok=True)
        json.dump([], open(U.path(LK, "research", "study", f"v{v_}_w{w_}", "shots.json"), "w"))
json.dump(dict(REQ, id=LK, status="running", files=[f"refs/v{v}_w{w}.mp4" for v in (1, 2, 3) for w in (1, 2)],
               channel={"url": "https://www.youtube.com/@looks", "n": 3, "kind": "long"}), open(os.path.join(U.DIR, LK, "request.json"), "w"))
json.dump({"id": LK, "kind": "long", "n": 3, "picks": [
    {"n": v, "id": f"VIDEO0000{v}X", "url": f"https://www.youtube.com/watch?v=VIDEO0000{v}X", "title": f"video {v}", "dur": 600, "seed": False,
     "refs": [{"file": f"refs/v{v}_w{w}.mp4", "w": f"w{w}", "a": [0.0, 270.0][w - 1], "b": [2.0, 272.0][w - 1]} for w in (1, 2)]}
    for v in (1, 2, 3)],
    "bench": [{"id": "NEWER00001X", "title": "a newer video", "views": 1000, "x": 1.5, "score": 1.5, "dur": 700, "ts": 1.0}]},
    open(U.path(LK, "channel.json"), "w"))
open(U.path(LK, "research", "SHOTLIST.md"), "w", encoding="utf-8").write(
    "# SHOT LIST\n\n" + "".join(f"## v{v}_w{w} (1 shots)\n\n{HDR}| 0 | 0.0 | 2.0 | start | 1 | footage - a road | none | still | - |\n\n"
                                for v in (1, 2, 3) for w in (1, 2)))
LKH = ('## Looks (ONE line per studied video, exactly: vN: same look / vN: other look - <what differs> / vN: kept - <why it stays '
       'although its look differs>; another look: python -m studio.reapchannel swap <id> <N> "<what differs>", then study again)')
LKH2 = ('## Looks (ONE line per studied video, exactly: vN: same look / vN: other look - <what differs> / vN: kept - <why it stays '
        'although its look differs>; a video CHANNEL_STYLE.md measured as different needs vN: same look - <why, 4+ words> (or other '
        'look / kept); another look: python -m studio.reapchannel swap <id> <N> "<what differs>", then study again)')
#   (LKH = review 3's heading, still in reaps made with it - the rule reads either; LKH2 = the one study writes since review 3's check)
LOOKY = ('"## Looks"', "CHANNEL_STYLE.md measured", "different look")   # (the one-look refusals - "different look": the old wording)


def bd_look(v3):
    """BREAKDOWN.md with its '## Looks' lines (review 3, 2026-11-15) - and the prose of a real reap above them, never read for the look"""
    return ("# BREAKDOWN\n\nTHE TWO LOOKS: v1 + v2 (the two newest) share every device below - the plum stage. v3 (two weeks older) is "
            "a different,\nearlier look: torn paper and a cork board.\n\n## Rhythm\n- 2 s shots\n\n" + LKH + "\nv1: same look\nv2: same look\n"
            + v3 + "\n")


def looky(sid):
    return "\n".join(x for x in R.precision(U.read(sid)) if any(k in x for k in LOOKY))


V3_OTHER = "v3: other look - torn paper and a cork board (an older template)"
BD_LOOK = bd_look(V3_OTHER)
open(U.path(LK, "research", "BREAKDOWN.md"), "w", encoding="utf-8").write(BD_LOOK)
txt = looky(LK)
ok("v3" in txt and f'python -m studio.reapchannel swap {LK} 3 "torn paper and a cork board (an older template)"' in txt
   and f"python -m app.reaper study {LK}" in txt,
   "(e) BREAKDOWN.md's Looks line 'v3: other look - <what>': swap it (the command named, with its <what>), then study again")
open(U.path(LK, "research", "BREAKDOWN.md"), "w", encoding="utf-8").write(bd_look("v3: kept - the member's notes ask for this paper look"))
ok(not looky(LK), "(e) ...'v3: kept - <why>': accepted")
open(U.path(LK, "research", "BREAKDOWN.md"), "w", encoding="utf-8").write(bd_look("v3: same look"))
ok(not looky(LK), "(e) ...'v3: same look': accepted - the prose above the Looks lines is never read for the look")
open(U.path(LK, "research", "BREAKDOWN.md"), "w", encoding="utf-8").write(BD_LOOK)
time.sleep(1.6)                                                           # (the swap is clearly newer than this BREAKDOWN.md)
from studio import reapchannel as RC                                       # noqa: E402
o_ = io.StringIO()
with contextlib.redirect_stdout(o_):
    try:
        RC.main(["swap", LK, "3", "an older template look (torn paper, cork board)"])
        c_ = 0
    except SystemExit as e:
        c_ = e.code
o_ = o_.getvalue()
ch_ = json.load(open(U.path(LK, "channel.json"), encoding="utf-8"))
p3 = next((p for p in ch_.get("picks") or [] if p.get("n") == 3), {})
ok(c_ in (0, None) and p3.get("id") == "NEWER00001X" and "VIDEO00003X" in (ch_.get("dead") or {})
   and (ch_.get("swaps") or [{}])[-1].get("n") == 3 and f"fetch {LK}" in o_,
   f"reapchannel swap {LK} 3: the bench's next video takes v3's place (the old one stays out of a later pick) {o_[-300:]}")
rq_ = U.read(LK)
ok(not os.path.exists(U.path(LK, "refs", "v3_w1.mp4")) and os.path.exists(U.path(LK, "refs", "spare", "VIDEO00003X_w1.mp4"))
   and not any(f.startswith("refs/v3_") for f in rq_["files"]) and not os.path.exists(U.path(LK, "research", "study", "v3_w1"))
   and "## v3_w1" not in open(U.path(LK, "research", "SHOTLIST.md"), encoding="utf-8").read(),
   "...its windows wait in refs/spare/, its shot study and SHOTLIST.md sections are put aside (the new v3 is studied fresh)")
txt = "\n".join(R.precision(U.read(LK)))
ok("written before v3 was swapped" in txt, "(e) BREAKDOWN.md from before the swap: update it for the new v3")
open(U.path(LK, "research", "BREAKDOWN.md"), "w", encoding="utf-8").write(bd_look("v3: same look").replace(
    "v3 (two weeks older) is a different,\nearlier look: torn paper and a cork board.", "v3 (swapped for 'a newer video') shares it."))
ok(not looky(LK) and "swapped" not in "\n".join(R.precision(U.read(LK))),
   "(e) ...rewritten after the swap (the new v3's line 'v3: same look'): accepted")
o_ = io.StringIO()
with contextlib.redirect_stdout(o_):
    try:
        RC.main(["swap", SE, "1", "x"])
        c_ = 0
    except SystemExit as e:
        c_ = str(e.code)
ok("the video the member sent" in str(c_), "swap never takes the member's own video")

print("  (f) a second look backs MATCH.md")
txt = hs_put(audit=False)
ok("AUDIT.md is missing" in txt and "sub-agent" in txt, "(f) no AUDIT.md: refused (a sub-agent / a fresh pass writes it)")
hs_put()
os.utime(U.path(HS, "research", "AUDIT.md"), (time.time() - 80, time.time() - 80))
ok("AUDIT.md is older than the last compare" in "\n".join(R.precision(U.read(HS))), "(f) an audit older than the last compare: refused")
txt = hs_put(audit=AUDIT_OK.replace("- title: MATCH - compare_01: the title lands on the same frame, same size",
                                    "- title: CLOSE - compare_01: theirs opens with a pink slash wipe, ours does not"))
ok("claims more than the second look" in txt and "'title'" in txt, "(f) MATCH.md says MATCH where AUDIT.md says CLOSE: refused")
txt = hs_put(audit=AUDIT_OK.replace("compare_01: our pins", "our pins"))
ok("compare page" in txt and "compare_01" in txt and "'map'" in txt, "(f) an audit line that names no compare page: refused")
txt = hs_put(audit="# AUDIT\n- title: MATCH - compare_01: same frame\n- chart: MATCH - compare_01: same bars\n")
ok("AUDIT.md has no line for 'map'" in txt, "(f) a device the audit never looked at: refused")
txt = hs_put(match=MATCH_OK.replace("- map: CLOSE - our pins are 10 % smaller (theirs are hand drawn)", "- map: CLOSE - pins smaller"),
             audit=AUDIT_OK.replace("- map: CLOSE - compare_01: our pins are smaller than theirs", "- map: OFF - compare_01: no pins at all"))
ok("second look says 'map' is OFF" in txt, "(f) the audit says OFF: fix it, preview + compare + audit again")

print("  (g) no '?' anywhere")
txt = hs_put(sl=INV_OK + "\n" + ROWS_OK.replace("[map] pins drop on the city", "[map] pins drop on the city (a phone ?)"))
ok("a '?' inside" in txt and "ref_open #3" in txt, "(g) a '?' inside a described shot: refused")
txt = hs_put(bd=BD_OK.replace("Montserrat 900", "Montserrat 900 (or Poppins ?)"))
ok("BREAKDOWN.md: 1 '?' left" in txt, "(g) a '?' of doubt inside a BREAKDOWN.md line: refused (review 3: one that does not end a word - "
                                      "'(or Poppins?)' is a question, 12(b))")
txt = hs_put(sl=INV_OK.replace("- [chart] 5:00, 7:00", "- [chart] 5:00, 7:00 ?") + "\n" + ROWS_OK)
ok("a '?' inside" in txt and "INVENTORY" in txt, "(g) ...in the INVENTORY too")
txt = hs_put()
ok(txt == "", "(g) words on screen that end with '?' (WHO WOULD WIN?, \"THE END?\") are no open question")
c_, o_ = run("done", HS)
ok(c_ == 0 and U.read(HS)["status"] == "ready", "done: the honest reap is ready")

# ================================================================== 9. preview: a page that holds '≈'
print("9. preview: a page with characters outside cp1252 ('≈ 3 SQ MI', '·') reaches the render")
AP = "zz_approx"
os.makedirs(U.path(AP), exist_ok=True)
json.dump(dict(REQ, id=AP, name="Approx", files=[]), open(os.path.join(U.DIR, AP, "request.json"), "w"))
open(U.path(AP, "theme.py"), "w", encoding="utf-8").write(
    "import os\n\n\ndef demo(hf):\n    os.makedirs(hf, exist_ok=True)\n    open(os.path.join(hf, 'index.html'), 'w', encoding='utf-8').write("
    "'<html><body><div>\\u2248 3 SQ MI</div><script>var t = \"\\u2248 3 SQ MI \\u00b7 GTA VI\";</script></body></html>')\n")
_real_run = subprocess.run


class _Render(Exception):
    pass


def _fake_run(cmd, *a, **k):
    if isinstance(cmd, (list, tuple)) and "hyperframes" in cmd:
        raise _Render()                                                   # the node check passed: this is the render (not in a selftest)
    return _real_run(cmd, *a, **k)


subprocess.run = _fake_run
err_ = None
try:
    R.preview(U.read(AP))
except _Render:
    err_ = "render"
except BaseException as e:                                                # noqa: BLE001 - UnicodeEncodeError on cp1252 (the old node check)
    err_ = f"{type(e).__name__}: {str(e)[:120]}"
finally:
    subprocess.run = _real_run
ok(err_ == "render", f"the node check reads the page as UTF-8 and the render starts ({err_})")

# ================================================================== 10. the docs + the page
print("10. the skill, the page")
sk = open(os.path.join(ROOT, ".claude", "skills", "video-reaper", "SKILL.md"), encoding="utf-8").read()
ok(all(x in sk for x in ("How to reap a style perfectly", "AUDIT.md", "INVENTORY", "borrow", "never_copied", "reapchannel swap",
                         "app.reaper own", "studio.animbuilder list --all --search", "60-second sample")),
   "the video-reaper skill: the checklist, the inventory, the catalog search + borrow, swap / own, the second look, the sample")
ok(re.search(r"5-10", sk) and "Full effort" in sk and "timestamps" in sk and "never required" in sk.lower(),
   "...the checklist: slider 5-10, Full effort, favourite graphics with timestamps, own recordings optional")
s6 = sk[sk.find("\n6. "):sk.find("\n6. ") + 4000]
ok("of 21" not in s6 and "weak points" in s6 and "AUDIT.md" in s6 and "confident" in s6.lower(),
   "...step 6's member message: confident, no 'N of M match', no weak-points list, never a MATCH beyond AUDIT.md")
sk_lo = sk[sk.find("research/preview.json records"):sk.find("research/preview.json records") + 1400]   # (2026-11-16, fixes 2)
ok("renderer skipped" in sk_lo and "fix" in sk_lo and "does not help" in sk_lo,
   "...the preview step: a template the renderer skipped is left out with its error - fix it, a clip of its own does not help (only "
   "the one-template-per-shot drop needs one)")
wn = json.load(open(os.path.join(ROOT, "library", "whatsnew.json"), encoding="utf-8"))   # (2026-11-16, the phase 2 final check: the
ids_ = [e.get("id") for e in wn]                                          #  preview fix's What's new entry was in no test)
i_ = ids_.index("2026-11-16-reaper-preview-honest") if "2026-11-16-reaper-preview-honest" in ids_ else -1
e_ = wn[i_] if i_ >= 0 else {}
tx_ = json.dumps(e_, ensure_ascii=False)
fx_ = lambda x: str(x.get("title", "")).startswith(("Fix:", "Fixes:"))
feats_ = [j for j, x in enumerate(wn[:max(i_, 0)]) if not fx_(x)]
ok(i_ > 0 and ids_.count(e_.get("id")) == 1 and fx_(e_) and e_.get("items") and e_.get("try") and feats_
   and all(fx_(x) and str(x.get("date", "")) >= str(e_.get("date")) for x in wn[max(feats_) + 1:i_])
   and "left out" in tx_ and "preview again" in tx_
   and not any(x in tx_ for x in (".py", "studio.", "/api/", "YTA_", "UNLOCK")) and not re.search(r"\bkit\b", tx_, re.I),
   "What's new: the preview fix's ONE entry heads the Fix block (only a Fix entry of its day or later above it), in plain words - "
   "the preview names a graphic it left out, preview a style again; nothing of the locked kit or a switch")
idx = open(os.path.join(ROOT, "app", "static", "index.html"), encoding="utf-8").read()
i_reap, i_form = idx.find('<div id="pReap"'), idx.find('id="rgo"')
i_card = idx.find('class="rperfect"')
ok(0 < i_reap < i_card < i_form, "the page: the 'How to reap a style perfectly' card on the Video Reaper tab, above the form's button")
card = idx[i_card:idx.find("</details>", i_card)]
keys = re.findall(r'data-i18n(?:-html)?="(idx\.reap\.perfect\.[a-z0-9_]+)"', card)
ok(len(keys) >= 7 and "confirm(" not in card and "alert(" not in card, f"...its texts are i18n keys ({len(keys)})")
langs = {lg: json.load(open(os.path.join(ROOT, "app", "static", "i18n", f"{lg}.json"), encoding="utf-8"))
         for lg in ("en", "de", "es", "pt-BR", "fr", "nl", "ar")}
ok(len(keys) > 1 and all(all(k in d and d[k].strip() for k in keys) for d in langs.values())
   and len({langs[lg].get(keys[1]) for lg in langs}) == 7, "...in all 7 languages, each its own translation")

# ================================================================== 11. the 2026-11-15 review of the rules above
print("11. (2026-11-15 review) words on screen in single quotes, one-off lumps, the reel the compare paired, one look of a device, "
      "every device's template on screen at its \"ours\"")
print("  (a) words on screen: a '?' that ends a word is a question in any quotes or none; \"???\" and a [..] on screen in double quotes")
ROWS_Q = (ROWS_OK.replace("| [title] pops in, centre | still | WHO WOULD WIN? |",
                          "| [title] 'WHO WOULD WIN?' pops in, centre | still | 'WHAT'S HIDING IN?' |")
          .replace("| [map] pins drop on the city | still | - |", "| [map] pins drop on the city, a red \"?\" on each | still | \"???\" / RICARDO |")
          .replace("[chart] bars rise", "[chart] bars rise to \"MODE [3 LIGHT]\""))
INV_Q = INV_OK.replace("- [title] 0:10, 4:40, 7:30", "- [title] 'WHO?' 0:10, 4:40, 7:30")
BD_Q = BD_OK.replace('the words "WHO WOULD WIN?"', "the words 'WHO WOULD WIN?'")
ok(ROWS_Q.count("'") >= 5 and ROWS_Q.count('"') >= 6 and INV_Q != INV_OK and BD_Q != BD_OK, "the fixture: the on-screen words")
txt = hs_put(sl=INV_Q + "\n" + ROWS_Q, bd=BD_Q)
ok(txt == "", "(a) a '?' that ends a word ('WHO WOULD WIN?', 'WHAT'S HIDING IN?', an INVENTORY 'WHO?', BREAKDOWN.md's 'WHO WOULD WIN?') "
              f"and a red \"?\", \"???\", \"MODE [3 LIGHT]\" in double quotes are what the screen shows: the honest reap passes ({txt[:300]})")
for old_, new_ in (('a red "?" on each', "a red '?' on each"), ('"???" / RICARDO', "'???' / RICARDO"),
                   ('"MODE [3 LIGHT]"', "'MODE [3 LIGHT]'")):
    txt = hs_put(sl=INV_Q + "\n" + ROWS_Q.replace(old_, new_), bd=BD_Q)
    ok(txt and '"double quotes"' in txt, f"(a) ...{new_!r} in single quotes is refused (review 3: single quotes mean nothing to the tool), "
                                          f"its message says \"double quotes\" ({txt[:160]})")
txt = hs_put(sl=INV_OK + "\n" + ROWS_OK.replace("[map] pins drop on the city", "[map] pins drop on the city (a phone ?)"))
ok("a '?' inside" in txt and '"double quotes"' in txt and "'...' or" not in txt,
   "(a) ...a '?' of doubt is still refused, and its message says words on screen go in \"double quotes\"")
txt = hs_put(sl=INV_OK + "\n" + ROWS_OK.replace("[chart] bars rise", "[chart] bars rise over a [grid floor]"))
ok("does not list" in txt and "G-BUFFER" not in txt and '"double quotes"' in txt and "'...' or" not in txt,
   "(a) ...the unknown-[name] message: \"double quotes\", never another reap's words on screen as its example")
HEAD_ = R._shotlist_head(U.read(HS))
ok('"double quotes"' in HEAD_.replace("\n", " ") and "'...' or" not in HEAD_,
   "(a) ...and SHOTLIST.md's head says words on screen go in \"double quotes\"")

print("  (b) a one-off is ONE graphic: a lump of a video's graphics is refused")
txt = hs_put(dev=dev_with(one_offs=[DEV_OK["one_offs"][0], "v2: magnifier lens, zoom-inset box, Euphoria stick figures, patent card"]))
ok("one-off 'v2'" in txt and "one entry per graphic" in txt, "(b) a one-off named after a video ('v2: <its graphics>') is refused: one entry per graphic")
txt = hs_put(dev=dev_with(one_offs=[DEV_OK["one_offs"][0], {"name": "v3 graphics", "why": "the older look: torn-paper timeline, cork board"}]))
ok("one-off 'v3 graphics'" in txt and "one entry per graphic" in txt, "(b) ...'v3 graphics' too (a video + a word for all of them)")
txt = hs_put(dev=dev_with(one_offs=[DEV_OK["one_offs"][0], "Euphoria stick figures, patent card, thumbnail selector (ref_end@530.0)"]))
ok("lists 3 graphics" in txt, "(b) a one-off whose name lists 3 graphics is refused (one entry each, with its own sighting)")
txt = hs_put(dev=dev_with(one_offs=[DEV_OK["one_offs"][0], {"name": "patent card", "why": "the game's patent drawn once, in one video"}]))
ok("one-off 'patent card'" in txt and '"seen"' in txt, "(b) a one-off seen nowhere (no \"seen\", no shot names it) is refused: its one moment")
txt = hs_put(dev=dev_with(one_offs=[{"name": "calendar card", "why": "the release countdown of one video"}]))
ok("one-off" not in txt, f"(b) ...a one-off a shot of SHOTLIST.md names (its moment) needs no \"seen\" of its own ({txt[:200]})")
txt = hs_put(dev=dev_with(one_offs=[DEV_OK["one_offs"][0], "stick figures (ref_end 530-535, 548-552, 570): drawn for one story"]))
ok("one-off 'stick figures' is seen 3 times" in txt, "(b) a text one-off's plain seconds after its window ('ref_end 530-535, 548-552, "
                                                     "570') are 3 moments, never one")
txt = hs_put(dev=dev_with(one_offs=[DEV_OK["one_offs"][0], "pager card (ref_end 530, 10 DAYS AWAY on it): the countdown of one video"]))
ok("one-off 'pager card'" not in txt, f"(b) ...words on screen after a sighting ('530, 10 DAYS AWAY') are no 2nd moment ({txt[:200]})")

print("  (c) the reel the compare paired is the style's real render, made after the last change to theme.py")
txt = hs_put(pv=False)
ok("preview.json is missing" in txt and f"preview {HS}" in txt,
   "(c) no research/preview.json (a reel from before the real render, or none made by preview): refused - preview, then compare")
c_, o_ = run("done", HS)
ok(c_ != 0 and "preview.json is missing" in o_, "(c) ...done refuses it")
txt = hs_put(pv=dict(PV_OK, through="demo", why="zz_honest_map: TypeError: Object of type object is not JSON serializable"))
ok("NOT a real render" in txt and "TypeError" in txt, "(c) the preview's fallback (the demo's own page, through: demo): refused with its why")
txt = hs_put(pv=dict(PV_OK, v=1))
ok("older preview" in txt, "(c) a reel made by an older preview (no record of where each template is drawn): refused")
txt = hs_put(pv=dict(PV_OK, v=2))                         # (2026-11-16, the phase 2 landing review fixes 2: PREVIEW_V 3)
ok("older preview" in txt and f"preview {HS}" in txt and "skipped" in txt,
   "(c) a v2 record (written before the preview left out a template the renderer skipped - one could be listed as drawn): refused - "
   f"preview again ({[x[:150] for x in txt.splitlines() if 'older preview' in x][:1]})")
hs_put()
os.utime(U.path(HS, "theme.py"), (time.time() - 70, time.time() - 70))   # theme.py edited after the reel (t-100), the compare (t-50) after both
txt = "\n".join(R.precision(U.read(HS)))
ok("older than the last change to theme.py" in txt and f"preview {HS}" in txt,
   "(c) compare run again on a reel older than theme.py: refused - preview again (a real render of theme.py as it is now), then compare")
txt = hs_put(cmp_ours="../elsewhere/a_short.mp4")
ok("not the style's reel" in txt, "(c) a catalog style compared on another video (--ours): refused")

print("  (e) one look: one device that looks different in one video is no other look")
L2 = "zz_looks2"
os.makedirs(U.path(L2, "refs"), exist_ok=True)
for v_ in (1, 2, 3):
    for w_ in (1, 2):
        make_ref(U.path(L2, "refs", f"v{v_}_w{w_}.mp4"), COLS[:2], [1.0, 1.0], size="160x90")
        os.makedirs(U.path(L2, "research", "study", f"v{v_}_w{w_}"), exist_ok=True)
        json.dump([], open(U.path(L2, "research", "study", f"v{v_}_w{w_}", "shots.json"), "w"))
json.dump(dict(REQ, id=L2, status="running", files=[f"refs/v{v}_w{w}.mp4" for v in (1, 2, 3) for w in (1, 2)],
               channel={"url": "https://www.youtube.com/@looks2", "n": 3, "kind": "long"}), open(os.path.join(U.DIR, L2, "request.json"), "w"))
json.dump({"id": L2, "kind": "long", "n": 3, "picks": [
    {"n": v, "id": f"LOOKS0000{v}X", "url": f"https://www.youtube.com/watch?v=LOOKS0000{v}X", "title": f"video {v}", "dur": 600,
     "refs": [{"file": f"refs/v{v}_w{w}.mp4", "w": f"w{w}", "a": [0.0, 270.0][w - 1], "b": [2.0, 272.0][w - 1]} for w in (1, 2)]}
    for v in (1, 2, 3)], "bench": []}, open(U.path(L2, "channel.json"), "w"))
json.dump({"devices": [{"name": "chapter card", "template": "zz_looks2_chapter", "ref": "v1_w1@1.0", "seen": ["v1_w1@1.0", "v2_w1@1.0"],
                        "ours": 1.0, "dur": 0.4},
                       {"name": "map", "template": "zz_looks2_map", "ref": "v1_w2@271.0", "seen": ["v1_w2@271.0", "v3_w1@1.5"],
                        "ours": 3.0, "dur": 0.4}]}, open(U.path(L2, "research", "devices.json"), "w"))


def looks(v3="v3: same look", extra=""):
    """BREAKDOWN.md: `extra` (a sentence about a device) in its ## Devices, then the Looks lines (review 3) -> the one-look refusals"""
    open(U.path(L2, "research", "BREAKDOWN.md"), "w", encoding="utf-8").write(
        "# BREAKDOWN\n\n## Devices\n" + extra + "\n" + LKH + "\nv1: same look\nv2: same look\n" + v3 + "\n")
    return [x for x in R.precision(U.read(L2)) if any(k in x for k in LOOKY)]


ok(not looks(), "(e) the fixture: 'vN: same look' for the 3 videos, nothing refused")
for t_ in ("In v2 the chapter card has a different look over footage (no stage behind it), same template with bg=footage.",
           "The v1 map has an older look in the cold open (flat pins), the same map template.",
           "- chapter card: one device in two looks - over the stage in v1, over footage in v2 (a different look, the look a parameter).",
           "None of v1, v2 or v3 is in a different look."):
    ok(not looks(extra=t_), f"(e) a device's variant written as a sentence ({t_[:70]!r}) is never read for the look - the Looks lines "
                            f"decide")
f_ = looks("v3: other look - the channel's older stock-template look: torn paper and a cork board")
ok(f_ and "v3" in f_[0] and "swap" in f_[0], "(e) ...'v3: other look - <what>' is refused (swap it, or keep it with why)")
ok(f_ and "variant" in f_[0] and '"v3: same look"' in f_[0],
   "(e) ...and the refusal says one device that looks different is that device's variant: \"v3: same look\"")

print("  (f) every device's template is on screen in the reel at its \"ours\"")
LEFT = {"type": "zz_honest_chart", "demo": 4.6, "demo_end": 6.0,
        "why": "it starts 0.10 s into a clip that already shows a template - the renderer draws ONE template per shot"}
txt = hs_put(pv=dict(PV_OK, templates=PV_OK["templates"][:2], left_out=[LEFT]))
ok("'chart'" in txt and "not in the reel" in txt and "a clip of its own" in txt,
   "(f) a device whose template the preview left out (two templates on one demo clip): refused - give it a clip of its own")
# 2026-11-16 (the phase 2 landing review fixes 2): one the RENDERER skipped on its own shot (it raised) had the same refusal - "give it a
# clip of its own" (it had one: the reap looped preview -> compare -> done) and "(the build log above says why)" with no build log above
LEFT_R = {"type": "zz_honest_chart", "demo": 4.6, "demo_end": 6.0, "cause": "renderer",
          "why": "the renderer skipped it on its shot - ValueError: zz_honest_chart: 2 points or more"}
txt = hs_put(pv=dict(PV_OK, templates=PV_OK["templates"][:2], left_out=[LEFT_R]))
ln_ = [x for x in txt.splitlines() if "'chart'" in x]
ok(ln_ and "not in the reel" in ln_[0] and "ValueError: zz_honest_chart: 2 points or more" in ln_[0] and "fix" in ln_[0]
   and "a clip of its own" not in ln_[0] and "build log" not in ln_[0],
   f"(f) a device whose template the RENDERER skipped on its own shot: refused with the error itself and what to fix - never 'a clip "
   f"of its own' (it had one), never 'the build log above' ({ln_[:1]})")
c_, o_ = run("compare", HS)
nt_ = [x for x in o_.splitlines() if x.startswith("NOTE chart:")]
ok(c_ == 0 and nt_ and "ValueError" in nt_[0] and "fix" in nt_[0] and "a clip of its own" not in nt_[0],
   f"(f) ...compare's NOTE says the same ({nt_[:1]})")
pv_ = json.loads(json.dumps(PV_OK))
pv_["templates"][1]["end"] = 2.8                          # (cut short at the next template's shot: drawn 2.5-2.8 s, its "ours" 3.0)
txt = hs_put(pv=pv_)
ok("'map'" in txt and "does not show its template" in txt and "2.50-2.80" in txt,
   "(f) a device whose template ends before its \"ours\" in the reel (cut short at the next shot): refused, with where it is drawn")
dv_ = json.loads(json.dumps(DEV_OK))
dv_["devices"].append({"name": "end title", "template": "zz_honest_title", "ref": "ref_end@555.0", "seen": ["ref_end@555.0", "ref_mid@290.0"],
                       "ours": 9.0, "dur": 0.5})
pv_ = json.loads(json.dumps(PV_OK))
pv_["templates"].append({"type": "zz_honest_title", "shot": 4, "demo": 9.0, "demo_end": 11.0, "reel": 9.6, "end": 11.0})
txt = hs_put(dev=dv_, pv=pv_, match=MATCH_OK + "- end title: MATCH\n", audit=AUDIT_OK + "- end title: MATCH - compare_01: the same title\n")
ok("'end title'" in txt and "before its template" in txt and "'title'" not in txt,
   "(f) two devices of one template: each by its own place in the reel (the 2nd title starts at 9.60 s, after its \"ours\" 9.0 s)")
hs_put(dev=dv_, pv=dict(pv_, templates=[x for x in pv_["templates"] if x["type"] != "zz_honest_chart"], left_out=[LEFT]),
       match=MATCH_OK + "- end title: MATCH\n", audit=AUDIT_OK + "- end title: MATCH - compare_01: the same title\n")
c_, o_ = run("compare", HS)
ok(c_ == 0 and re.search(r"NOTE chart:[^\n]*not in the reel", o_) and re.search(r"NOTE end title:[^\n]*before its template", o_)
   and "NOTE title:" not in o_, f"(f) compare says it device by device, a NOTE for each ({[x for x in o_.splitlines() if 'NOTE' in x]})")
txt = hs_put()
ok(txt == "", f"(f) ...and the honest reap still passes ({txt[:200]})")

# ================================================================== 12. the 2026-11-15 review 2 of the rules of 11 (+ review 3)
print("12. (2026-11-15 review 2 + 3) one look = the '## Looks' lines, a '?' of doubt + double quotes, a shared template's own call, an "
      "upload's own names, cut_mix and the planner text, the Undo of a mistaken download_ref, from-style is no copy")
print("  (a) one look = ONE line per studied video in BREAKDOWN.md's \"## Looks\" (review 3: no sentence is read for the look)")
json.dump({"devices": [{"name": "chapter card", "template": "zz_looks2_chapter", "ref": "v1_w1@1.0", "seen": ["v1_w1@1.0", "v2_w1@1.0"],
                        "ours": 1.0, "dur": 0.4},
                       {"name": "map", "template": "zz_looks2_map", "ref": "v1_w2@271.0", "seen": ["v1_w2@271.0", "v3_w1@1.5"],
                        "ours": 3.0, "dur": 0.4},
                       {"name": "title", "template": "zz_looks2_title", "ref": "v2_w2@271.0", "seen": ["v2_w2@271.0", "v1_w1@1.8"],
                        "ours": 5.0, "dur": 0.3}]}, open(U.path(L2, "research", "devices.json"), "w"))
BDP2 = U.path(L2, "research", "BREAKDOWN.md")
os.remove(BDP2)
SH_ = {"i": 0, "len": 3.0, "in": "cut", "start": 0.0, "motion": 1, "luma": 0.4, "sat": 0.3, "warm": 0.01}
with contextlib.redirect_stdout(io.StringIO()):
    R._breakdown_skeleton(U.read(L2), [(f"v{v}_w{w}", 0.0, [dict(SH_), dict(SH_)]) for v in (1, 2, 3) for w in (1, 2)])
SKEL = open(BDP2, encoding="utf-8").read()
ok(SKEL.rstrip("\n").endswith("\n" + LKH2 + "\nv1: ?\nv2: ?\nv3: ?"),
   "(a) the skeleton of a 3-video study: the '## Looks' heading (the 3 exact forms, a video CHANNEL_STYLE.md measured as different "
   "needs 'vN: same look - <why, 4+ words>', the swap command), then one 'vN: ?' line per studied video - the '?' rule refuses them "
   f"until each is filled ({SKEL[-120:]!r})")
for items_, what_ in (([("ref", 0.0, [dict(SH_)])], "one upload"), ([("v1_w1", 0.0, [dict(SH_)]), ("v1_w2", 0.0, [dict(SH_)])],
                                                                     "2 windows of one video")):
    os.remove(BDP2)
    with contextlib.redirect_stdout(io.StringIO()):
        R._breakdown_skeleton(U.read(L2), items_)
    ok("## Looks" not in open(BDP2, encoding="utf-8").read(), f"(a) ...a single-video study ({what_}): no Looks section")
CSP2 = U.path(L2, "research", "CHANNEL_STYLE.md")
CJ2 = U.path(L2, "channel.json")
CJ2_0 = json.load(open(CJ2, encoding="utf-8"))
REAL3 = ("THE TWO LOOKS: v1 + v2 (the two newest outliers) share every device below - the plum neon stage. v3 (two weeks older) is a "
         "different,\nearlier look: stock footage + bought stock templates (torn-paper grunge timeline, cork investigation board).\n")


def look_bd(lines, cs=None, seed=None, prose=""):
    """BREAKDOWN.md = `prose` (a reap's own sentences - never read for the look) + its '## Looks' section with `lines`; CHANNEL_STYLE.md
    = `cs`; v<seed> = the member's own video (channel.json "seed") -> the one-look refusals"""
    open(BDP2, "w", encoding="utf-8").write("# BREAKDOWN - Looks test\n\n" + prose + "\n## Rhythm\n- 3 s shots\n\n" + LKH + "\n" + lines + "\n")
    if cs is None:
        if os.path.exists(CSP2):
            os.remove(CSP2)
    else:
        open(CSP2, "w", encoding="utf-8").write(cs)
    cj_ = json.loads(json.dumps(CJ2_0))
    for p_ in cj_["picks"]:
        p_["seed"] = p_["n"] == seed
    json.dump(cj_, open(CJ2, "w", encoding="utf-8"))
    return [x for x in R.precision(U.read(L2)) if any(k in x for k in LOOKY)]


SAME3 = "v1: same look\nv2: same look\nv3: same look"
f_ = look_bd("v1: ?\nv2: ?\nv3: ?")
ok(len(f_) == 3 and all('"## Looks"' in x and "is not filled yet" in x for x in f_) and '"v2: other look - <what differs>"' in f_[1]
   and '"v3: kept - <why it stays although its look differs>"' in f_[2],
   "(a) the skeleton's 'vN: ?' lines left as they are: refused for each video, with the exact forms to write")
V3O = "v3: other look - stock footage + bought stock templates (torn-paper timeline, cork board)"
f_ = look_bd("v1: same look\nv2: same look\n" + V3O, prose=REAL3)
ok(len(f_) == 1 and f'python -m studio.reapchannel swap {L2} 3 "stock footage + bought stock templates (torn-paper timeline, cork board)"'
   in f_[0] and f"python -m app.reaper study {L2}" in f_[0],
   "(a) the real bad case (glooby_test_3: v3 in the channel's older stock-template look, not swapped): refused - the swap command with "
   "its <what>, then study again")
f_ = look_bd("v1: ?\nv2: ?\nv3: ?", prose=REAL3)
ok(len(f_) == 3 and all("is not filled yet" in x for x in f_),
   "(a) ...that reap's prose alone (its Looks lines unfilled): refused for each video - a sentence is never the answer")
f_ = look_bd("v3 is in a different look: torn paper and a cork board.")
ok(len(f_) == 3 and "no line for v1" in f_[0] and "no line for v2" in f_[1] and "is no verdict the tool reads" in f_[2]
   and '"v3: other look - <what differs>"' in f_[2],
   "(a) a sentence in the Looks section: v1 / v2 have no line, v3's sentence is no verdict - each message gives the exact line to write")
ok(not look_bd("v1: same look\nv2: same look\nv3: kept - the member's notes ask for this paper look", prose=REAL3),
   "(a) control - 'v3: kept - <why>' (4+ words): accepted")
for l3_ in ("v3: kept", "v3: kept - paper look"):
    f_ = look_bd("v1: same look\nv2: same look\n" + l3_)
    ok(len(f_) == 1 and "keeps v3 without its reason" in f_[0] and "4+ words" in f_[0], f"(a) {l3_!r}: 'kept' needs its reason, 4+ words")
f_ = look_bd("v1: same look\nv2: same look")
ok(len(f_) == 1 and "no line for v3" in f_[0] and '"v3: same look"' in f_[0], "(a) a studied video with no line (v3): refused, its line named")
f_ = look_bd(SAME3 + "\nv3: other look - torn paper")
ok(len(f_) == 1 and "2 lines for v3" in f_[0] and "keep ONE" in f_[0], "(a) two lines for one video: refused - keep ONE")
f_ = look_bd("v1: same look\nv2: same look\nv3: a different look - torn paper and a cork board")
ok(len(f_) == 1 and "is no verdict the tool reads" in f_[0], "(a) another verdict ('v3: a different look - ...'): refused, the forms named")
ok(not look_bd("- V1 (the newest): Same look\n* v2: same look.\n- **v3**: kept - the member's notes ask for this paper look"),
   "(a) control - a '- ' / '* ' bullet, a '(...)' after vN, any case, bold: accepted")
f_ = look_bd("v1: other look - the plum stage\nv2: same look\nv3: same look", seed=1)
ok(len(f_) == 1 and "member's own video" in f_[0] and "never swapped" in f_[0] and '"v1: kept - <why it stays although its look differs>"'
   in f_[0] and f"swap {L2} 1" not in f_[0],
   "(a) the member's own video (v1, the one the request was made from) as 'other look': never told to swap it - keep it, or mark the others")
CS3 = ("# CHANNEL STYLE\n\n- Card / page background: v1 #2A1B3D plum, v2 #2B1C3E plum, v3 #C8B79A paper - **differs between videos** "
       "(v1/v2 plum, v3 paper): pick ONE with the member, never an average of them.\n")
f_ = look_bd(SAME3, cs=CS3)
ok(len(f_) == 1 and "CHANNEL_STYLE.md measured v3" in f_[0] and "paper" in f_[0] and "(v1/v2 plum, v3 paper)" in f_[0]
   and '"v3: same look - <why' in f_[0] and "4+ words" in f_[0],
   "(a) the measured cross-check: CHANNEL_STYLE.md measured v3's background as another one and its line is a bare 'v3: same look' - "
   "refused, naming the measured difference (v1 / v2, the largest group, need no reason)")
for l3_ in ("v3: same look - the paper is only the white of one title card", "v3: kept - the member's notes ask for this paper look"):
    ok(not look_bd("v1: same look\nv2: same look\n" + l3_, cs=CS3), f"(a) ...{l3_[:45]!r}: accepted")
f_ = look_bd("v1: same look\nv2: same look\nv3: same look - white card", cs=CS3)
ok(len(f_) == 1 and "4+ words" in f_[0], "(a) ...'v3: same look - white card' (2 words): refused - the reason in 4+ words")
ok(not look_bd(SAME3, cs=CS3.replace("**differs between videos** (v1/v2 plum, v3 paper): pick ONE with the member, never an average of "
                                     "them.", "the same in every video.")),
   "(a) control - CHANNEL_STYLE.md measured one background in every video: nothing refused")
CS_TIE = CS3.replace("(v1/v2 plum, v3 paper)", "(v1/v2 plum, v3/v4 paper)")
f_ = look_bd(SAME3, cs=CS_TIE)
ok(len(f_) == 1 and "measured v3" in f_[0], "(a) a tie (v1/v2 plum, v3/v4 paper), no member's own video: the first group is the look")
f_ = look_bd(SAME3, cs=CS_TIE, seed=3)
ok(len(f_) == 2 and "measured v1" in f_[0] and "measured v2" in f_[1],
   "(a) ...the same tie with v3 the member's own video: its group is the look - v1 and v2 need their why")
f_ = look_bd(SAME3, cs=CS3, seed=3)
ok(len(f_) == 1 and "measured v3" in f_[0] and f"swap {L2} 3" not in f_[0] and '"v3: kept - <why' in f_[0],
   "(a) the member's own video (v3) outside the largest group: 'same look - <why>' or 'kept - <why>', never told to swap it")
f_ = look_bd("v1: same look\nv2: same look\nv3: other look - torn paper",
             prose="## Type\n- title: Montserrat 900, 96 px; v3's title font is kept as Montserrat in all three videos.\n")
ok(len(f_) == 1 and "another look" in f_[0], "(a) a sentence elsewhere (\"v3's title font is kept as Montserrat\") keeps nothing - "
                                              "only v3's own line counts")
ok(not look_bd(SAME3, prose=REAL3), "(a) ...and no sentence makes a video another look either (THE TWO LOOKS prose + 'v3: same look')")
json.dump(CJ2_0, open(CJ2, "w", encoding="utf-8"))
txt = hs_put()
ok(txt == "" and "## Looks" not in BD_OK, "(a) a single-video reap (an upload studied in 3 windows) needs no Looks section")
SK3 = open(os.path.join(ROOT, ".claude", "skills", "video-reaper", "SKILL.md"), encoding="utf-8").read()
SK3 = SK3[SK3.find("\n3. "):SK3.find("\n4. ")]
ok("`## Looks`" in SK3 and "`vN: same look`" in SK3 and "`vN: other look - <what differs>`" in SK3
   and "`vN: kept - <why it stays although its look differs>`" in SK3,
   "(a) the skill's step 3: the Looks lines - one per studied video - and their 3 exact forms")

print("  (b) a '?' is doubt only where it does not end a word; words on screen in \"double quotes\" (review 3: single quotes mean nothing)")
txt = hs_put(sl=INV_OK + "\n" + ROWS_OK.replace("| footage - a city from above | [map] pins drop on the city |",
                                               "| footage - an '80s neon city from above | [map] 'VICE CITY' pins drop on it |"))
ok("without naming" not in txt and "does not list" not in txt,
   f"(b) on screen \"an '80s neon city\" + layers \"[map] 'VICE CITY' pins drop\": the [map] is read - single quotes hide nothing ({txt[:200]})")
txt = hs_put(sl=INV_OK + "\n" + ROWS_OK.replace("[map] pins drop on the city", "[map] '90s style pins (a phone ?) on the players' cards"))
ok("a '?' inside" in txt and "ref_open #3" in txt, "(b) \"[map] '90s style pins (a phone ?) on the players' cards\": the '?' after a "
                                                   "space is doubt - refused")
txt = hs_put(bd=BD_OK.replace('Montserrat 900, 96 px, white, the words "WHO WOULD WIN?"',
                              "an '80s retro font (Monoton or Righteous ?), 96 px, pink, the words 'VICE CITY'"))
ok("BREAKDOWN.md: 1 '?' left" in txt, "(b) BREAKDOWN.md \"an '80s retro font (Monoton or Righteous ?) ... 'VICE CITY'\": the '?' is read")
txt = hs_put(sl=INV_OK.replace("- [chart] 5:00, 7:00", "- [chart] '80s bars 5:00, 7:00 (the players' stats)") + "\n" + ROWS_OK)
ok(txt == "", f"(b) an INVENTORY line \"[chart] '80s bars 5:00, 7:00 (the players' stats)\" keeps its times ({txt[:200]})")
txt = hs_put(sl=INV_OK + "\n" + ROWS_OK.replace("| [calendar card] flips NOV 9 -> 19 | push in | NOV 19 |",
                                               "| [calendar card] flips to '10 DAYS AWAY?' | push in | '10 DAYS AWAY?' |"))
ok(txt == "", f"(b) control - words on screen that start with a number stay words on screen ('10 DAYS AWAY?') ({txt[:200]})")
TROW = "| 1 | 9.0 | 6.0 | cut | 3 | footage - a street | [title] pops in, centre | still | WHO WOULD WIN? |"


def trow(layers, text):
    """the honest reap with shot ref_open #1's layers / text cells changed -> precision()'s problems"""
    return hs_put(sl=INV_OK + "\n" + ROWS_OK.replace(TROW, TROW.replace("[title] pops in, centre", layers).replace("WHO WOULD WIN? |",
                                                                                                                 text + " |")))


ok(TROW in ROWS_OK, "the fixture: shot ref_open #1 (layers / text) to vary")
for lay_, tx_ in (("[title] 'WHO RULED THE '80s?' pops in", "'WHO RULED THE '80s?'"),
                  ("[title] pops in, the words '12 hours in vice city?' on top", "'12 hours in vice city?'"),
                  ("[title] \"WHAT\"? pops in", "WHAT?!"), ("[title] pops in", '"???"'), ("[title] pops in", "“???”"),
                  ("[title] \"24 hours [live]\" pops in", "-")):
    txt = trow(lay_, tx_)
    ok(txt == "", f"(b) layers {lay_!r} + text {tx_!r}: a '?' right after a letter, a digit or a closing quote is a question, words on "
                  f"screen in double quotes are what the screen shows - passes ({txt[:200]})")
txt = hs_put(bd=BD_OK.replace('the words "WHO WOULD WIN?"', "the words '30 days until launch?' (or is it Righteous?)"))
ok(txt == "", f"(b) BREAKDOWN.md \"the words '30 days until launch?' (or is it Righteous?)\": a '?' that ends a word is a question ({txt[:200]})")
for lay_, tx_, what_ in (("[title] pops in", "???", "'???' unquoted"), ("[title] pops in", "'???'", "'???' in single quotes"),
                         ("[title] pops in", "‘???’", "'???' in curly single quotes"), ("[title] pops in (?)", "-", "'(?)'"),
                         ("[title] pops in, dur ?", "-", "'dur ?'"), ("[title] pops in", "??", "'??'")):
    txt = trow(lay_, tx_)
    ok("a '?' inside" in txt and '"double quotes"' in txt, f"(b) {what_}: a '?' that does not end a word is doubt - refused, and the "
                                                           f"message says words on screen go in \"double quotes\" ({txt[:160]})")
for bl_ in ("- v1_w1 ? s", "- dur - ?", "- the dissolve: ??"):
    txt = hs_put(bd=BD_OK + bl_ + "\n")
    ok("BREAKDOWN.md: 1 '?' left" in txt and '"double quotes"' in txt,
       f"(b) BREAKDOWN.md {bl_!r}: doubt - refused, the message says words on screen go in \"double quotes\"")
txt = trow("[title] '24 hours [live]' pops in", "-")
ok("does not list" in txt and "[live]" in txt and '"double quotes"' in txt,
   "(b) layers \"[title] '24 hours [live]' pops in\": single quotes hide no [name] - [live] is in devices.json or the words go in "
   "\"double quotes\" (the message says so)")
SK2 = open(os.path.join(ROOT, ".claude", "skills", "video-reaper", "SKILL.md"), encoding="utf-8").read()
SK2 = SK2[SK2.find("\n2. "):SK2.find("\n3. ")]
ok('"double quotes"' in SK2 and "does not end a word" in SK2 and "'...' or" not in SK2 and "elision" not in SK2,
   "(b) the skill's step 2: a '?' of doubt is one that does not end a word; words on screen go in \"double quotes\" (no single quotes, "
   "no elisions)")

for bl_ in ("- map: seen ref_open@40.0 and ref_end@?", "- chart: enters in @? frames", "- the flash: white #?", "- title font: **?**",
            "- the glow: _?_ px", "- the wipe: enters in ~? frames", "- the vignette: opacity 40%?"):
    txt = hs_put(bd=BD_OK + bl_ + "\n")
    ok("BREAKDOWN.md: 1 '?' left" in txt, f"(b) BREAKDOWN.md {bl_!r}: a '?' after a symbol (@ # * _ ~ %) ends no word - doubt, refused "
                                          f"(review 3's own check: the rule listed what a doubt comes after and let these through)")
for lay_, tx_, what_ in (("[map] pins drop on the city, ~?s in", "-", "'~?s in'"), ("same as #?", "same as #?", "'same as #?'")):
    txt = trow(lay_, tx_)
    ok("a '?' inside" in txt, f"(b) {what_} in a shot row: doubt - refused ({txt[:160]})")
for tx_ in ("WHAT!?", '"WHO WOULD WIN"?', "WHAT??"):
    txt = trow("[title] pops in", tx_)
    ok(txt == "", f"(b) control - text {tx_!r}: a '?' right after ! or a word / a closing double quote (a run is judged by what comes "
                  f"before it) is a question ({txt[:160]})")
# a one-off whose words on screen are in single quotes: the refusal says where they go (review 3's check: a clock's '9:41' read as a
# 2nd sighting, '10 DAYS, 9 HOURS, 2 MINUTES' as 3 graphics - and neither message said "double quotes")
txt = hs_put(sl=INV_OK.replace("- [watermark]", "- [calendar card] '9:41' on its face 0:20\n- [watermark]") + "\n" + ROWS_OK)
ok("one-off 'calendar card' is seen" in txt and '"double quotes"' in txt,
   f"(b) INVENTORY \"[calendar card] '9:41' on its face 0:20\": the '9:41' reads as a time - the refusal says words on screen go in "
   f"\"double quotes\" ({txt[:200]})")
txt = hs_put(sl=INV_OK.replace("- [watermark]", '- [calendar card] "9:41" on its face 0:20\n- [watermark]') + "\n" + ROWS_OK)
ok("one-off 'calendar card' is seen" not in txt, f"(b) ...in double quotes the clock's words are what the screen shows: one sighting ({txt[:200]})")
txt = hs_put(dev=dev_with(one_offs=[{"name": "calendar card ('10 DAYS, 9 HOURS, 2 MINUTES' on it)", "seen": ["ref_open@20.0"],
                                     "why": "the release countdown of one video"}]))
ok("lists 3 graphics" in txt and 'go in its "why", never in its name' in txt,
   f"(b) a one-off named \"calendar card ('10 DAYS, 9 HOURS, 2 MINUTES' on it)\": the refusal says the words a graphic shows go in "
   f"its \"why\" ({txt[:200]})")

print("  (c) a device of a shared template whose own call the preview left out")
LEFT2 = {"type": "zz_honest_title", "demo": 8.8, "demo_end": 11.0,
         "why": "it starts 0.30 s into a clip that already shows a template - the renderer draws ONE template per shot"}
PV_L2 = dict(json.loads(json.dumps(PV_OK)), left_out=[LEFT2])
M_ET, A_ET = MATCH_OK + "- end title: MATCH\n", AUDIT_OK + "- end title: MATCH - compare_01: the same title\n"
txt = hs_put(dev=dv_, pv=PV_L2, match=M_ET, audit=A_ET)
et_ = [x for x in txt.splitlines() if "'end title'" in x]
ok(et_ and "left that call out" in et_[0] and "0.50-2.00" not in et_[0] and not [x for x in txt.splitlines() if "'title'" in x],
   f"(c) 'end title' (its own call left out, the 'title' call drawn 0.50-2.00 s): told its call was left out - never to move its "
   f"\"ours\" into the other device's span ({et_[:1]})")
dv2_ = json.loads(json.dumps(dv_))
dv2_["devices"][-1]["ours"] = 1.2                     # (what the old message offered: "set its "ours" inside the span it is drawn")
txt = hs_put(dev=dv2_, pv=PV_L2, match=M_ET, audit=A_ET)
ok("ONE call of zz_honest_title" in txt and "'end title'" in txt,
   f"(c) ...its \"ours\" moved into the 'title' call (the old remedy): refused - two devices on one call ({txt[:200]})")
hs_put(dev=dv_, pv=PV_L2, match=M_ET, audit=A_ET)
c_, o_ = run("compare", HS)
ok(c_ == 0 and re.search(r"NOTE end title:[^\n]*left that call out", o_) and "NOTE title:" not in o_,
   f"(c) compare's NOTE says the same ({[x for x in o_.splitlines() if 'NOTE' in x]})")

print("  (d) an upload's own names (My_GTA_video, My_GTA_video_end) and 'ref' are sightings of its one video")
UP = "zz_upload"
os.makedirs(U.path(UP, "ref"), exist_ok=True)
open(U.path(UP, "ref", "My_GTA_video.mp4"), "wb").close()               # (only its existence is read by these rules)
json.dump(dict(REQ, id=UP, files=["ref/My_GTA_video.mp4"], status="running"), open(os.path.join(U.DIR, UP, "request.json"), "w"))
UW = []
for tag_, off_ in (("open", 0.0), ("mid", 450.0), ("end", 920.0)):          # (a 16:40 upload studied in 3 windows)
    os.makedirs(U.path(UP, "research", "study", f"My_GTA_video_{tag_}"), exist_ok=True)
    json.dump({"name": f"My_GTA_video_{tag_}", "video": "ref/My_GTA_video.mp4", "offset": off_},
              open(U.path(UP, "research", "study", f"My_GTA_video_{tag_}", "meta.json"), "w"))
    UW.append(f"My_GTA_video_{tag_}")
UP_SL = ("# SHOT LIST\n\n## My_GTA_video_open (2 shots)\n\n" + HDR +
         "| 0 | 0.0 | 15.0 | start | 3 | footage - a road | [title] pops in | still | 'WHO WOULD WIN' |\n"
         "| 1 | 15.0 | 10.0 | cut | 2 | the drawn stage | [calendar card] flips NOV 9 -> 19 | push in | 'NOV 19' |\n\n"
         "## My_GTA_video_mid (1 shots)\n\n" + HDR + "| 0 | 450.0 | 25.0 | cut | 3 | footage - a harbour | [title] again | still | - |\n\n"
         "## My_GTA_video_end (1 shots)\n\n" + HDR + "| 0 | 920.0 | 30.0 | cut | 3 | footage - a road | [map] a route draws | still | - |\n\n"
         "## INVENTORY My_GTA_video\n\n- [title] 0:10, 7:31\n- [map] 0:40, 15:30\n")
UP_DEV = [{"name": "title", "template": "x_title", "ref": "My_GTA_video_open@10", "seen": ["My_GTA_video_open@10.0", "My_GTA_video_mid@460.0"],
           "ours": 1.0, "dur": 0.5},
          {"name": "map", "template": "x_map", "ref": "My_GTA_video_end@930", "seen": ["My_GTA_video@40.0", "My_GTA_video_end@930.0"],
           "ours": 3.0, "dur": 0.5}]


def up_oneoffs(*oo):
    d_ = {"devices": UP_DEV, "one_offs": list(oo), "never_copied": [], "helpers": {}}
    return [x for x in R._complete(U.read(UP), UW, UP_SL, d_, UP_DEV, None) if "one-off" in x]


CAL = {"name": "calendar card", "seen": ["My_GTA_video_open@20"], "why": "the release countdown of one video"}
ok(not up_oneoffs(CAL), "(d) control - the fixture: its one-off filed with a study name of its own")
for o_ in ("pager card (My_GTA_video 750): the countdown of one video", "pager card (My_GTA_video_end 750): the countdown of one video",
           {"name": "pager card", "seen": ["My_GTA_video_end@12:30"], "why": "the countdown of one video"},
           {"name": "pager card", "seen": ["My_GTA_video@750-755"], "why": "the countdown of one video"}):
    f_ = up_oneoffs(CAL, o_)
    ok(not f_, f"(d) {o_!r}: the upload's own name, m:ss or a range's start is its one sighting - never 'says no moment' ({f_[:1]})")
for o_ in ("calendar card (ref 20): the release countdown of one video",
           {"name": "calendar card", "seen": ["ref_open@20"], "why": "the release countdown of one video"}):
    f_ = up_oneoffs(o_)
    ok(not f_, f"(d) {o_!r} on an upload: 'ref' is its one video, the same moment as the SHOTLIST row that names it - never 'seen 2 "
               f"times' ({f_[:1]})")
f_ = up_oneoffs(CAL, {"name": "patent card", "why": "the game's patent drawn once, in one video"})
ok(f_ and "says no moment" in f_[0] and "My_GTA_video_open" in f_[0] and "My_GTA_video@<s>" in f_[0],
   f"(d) a one-off seen nowhere is still refused - its message gives this request's own names ({f_[:1]})")
f_ = up_oneoffs(CAL, "pager card (My_GTA_video 750, 800): the countdown of one video")
ok(f_ and "is seen 2 times" in f_[0], "(d) two moments under the upload's own name are 2 sightings: refused as a one-off")

print("  (e) STYLE plan \"cut_mix\" and the planner text: never refused (review 3 withdrew review 2's planner rule) - the skill says it")
TP_ = U.path(HS, "theme.py")
TH0 = open(TP_, encoding="utf-8").read()


def hs_theme(plan, planner):
    open(TP_, "w", encoding="utf-8").write(TH0.replace('"plan": {}', '"plan": ' + plan).replace('"planner": "x (zz_honest_title, zz_honest_map, zz_honest_chart)"', '"planner": ' + json.dumps(planner + ' (zz_honest_title, zz_honest_map, zz_honest_chart)')))
    return hs_put()


EVERY_ = 'Shots 2-3 s; EVERY shot gets "transition": "fade" (the reference dissolves ~0.35-0.45 s between shots - never push / whip).'
ok(TH0.count('"plan": {}') == 1 and TH0.count('"planner": "x (zz_honest_title, zz_honest_map, zz_honest_chart)"') == 1, "the fixture: theme.py's STYLE plan / planner text to vary")
for pl_ in (EVERY_, "Shots 2-3 s. Transitions: hard cuts between shots, a 0.4 s dissolve into each chapter.",
            "Transition between shots: none (hard cuts, the cut_mix key).", "Transition on every shot: none - cut_mix decides.",
            '- a wipe "transition" into each chapter-card shot', 'Shots 2-3 s; a whip into each chapter: "transition": "whip" on its first shot.'):
    txt = hs_theme('{"cut_mix": {"cut": 0.4, "dissolve": 0.6}}', pl_)
    ok(txt == "", f"(e) plan cut_mix + planner {pl_[:70]!r}: no refusal - reading the planner's sentences refused honest texts and "
                  f"missed others ({txt[:160]})")
txt = hs_theme("{}", EVERY_)
ok(txt == "", f"(e) control - without cut_mix the planner's own transitions are the style's grammar: passes ({txt[:200]})")
open(TP_, "w", encoding="utf-8").write(TH0)
ok(not any(hasattr(R, x) for x in ("_grammar_rules", "EVERY_SHOT", "NOT_EVERY")), "(e) ...the rule's code is gone from app/reaper.py")
SK4 = open(os.path.join(ROOT, ".claude", "skills", "video-reaper", "SKILL.md"), encoding="utf-8").read()
SK4 = SK4[SK4.find("\n4. "):SK4.find("\n5. ")]
ok("a shot's own `\"transition\"` beats the mix" in SK4 and "cancels cut_mix" in SK4 and "one-off" in SK4 and "refuses a planner" not in SK4,
   "(e) the skill's build step keeps the advice - a shot's own \"transition\" beats cut_mix: only for one-off moments, a planner line "
   "that gives every shot one cancels cut_mix - and never says done refuses it")

print("  (f) the Undo after a mistaken user_styles.download_ref on a FINISHED style")
txt = hs_put(pv=False)
ok("preview.json is missing" in txt, "the fixture: a style finished before 2026-11-15 (no research/preview.json): today's checks refuse it")
rq_ = U.read(HS)
rq_.update(status="ready", stage="done", pct=100, detail="Your style is in the catalog")
U.write(rq_)
ok(HS in [e_["id"] for e_ in U.entries()], "...it was finished: in the catalog")
OWN_SZ = os.path.getsize(U.path(HS, "ref", "ref.mp4"))
_dl2 = LD.download


def _side_dl(url, out, progress=None, **k):                                # a competitor's video (a stand-in: no YouTube here)
    shutil.copy(U.path(SID, "ref", "ref.mp4"), out)
    return {"title": "a competitor's video", "duration": 24, "uploader": "Someone", "url": url, "id": "SIDEVIDEO01", "site": "Youtube", "mb": 1}


def side_download():
    LD.download = _side_dl
    try:
        with contextlib.redirect_stdout(io.StringIO()):
            return U.download_ref(HS, "https://youtu.be/SIDEVIDEO01")
    finally:
        LD.download = _dl2


got_ = side_download()
rq_ = U.read(HS)
ok(got_ and rq_["status"] == "waiting" and HS not in [e_["id"] for e_ in U.entries()] and os.path.getsize(U.path(HS, "ref", "ref.mp4")) != OWN_SZ,
   "the fixture - the mistake: download_ref with a side link takes the style out of the catalog, the side video on its ref/ref.mp4")
c_, o_ = run("done", HS)
rq_ = U.read(HS)
ok(c_ == 0 and rq_["status"] == "ready" and HS in [e_["id"] for e_ in U.entries()] and os.path.getsize(U.path(HS, "ref", "ref.mp4")) == OWN_SZ
   and "url" not in rq_ and "undo" not in rq_ and rq_.get("files") == ["ref/ref.mp4"]
   and not os.path.exists(U.path(HS, "ref", "ref_before_download.mp4")),
   f"(f) the skill's Undo = done: nothing but the reference changed - its own reference is back and the style is back in the catalog "
   f"as it was, without a re-verification ({o_[-300:]})")
side_download()                                       # (the mistake again: the side video on ref/ref.mp4, the style's own set aside)
_rep = os.replace


def _held(src, dst, *a, **k):                         # Windows: a video player / an Explorer preview holds the side video open
    if os.path.basename(str(dst)) == "ref.mp4" and os.path.basename(str(src)) == "ref_before_download.mp4":
        raise PermissionError(13, "The process cannot access the file because it is being used by another process", str(src))
    return _rep(src, dst, *a, **k)


os.replace, err_ = _held, None
try:
    c_, o_ = run("done", HS)
except Exception as e:                                                    # noqa: BLE001 - d983454: the PermissionError traceback
    c_, o_, err_ = None, "", f"{type(e).__name__}: {e}"
finally:
    os.replace = _rep
rq_ = U.read(HS)
ok(err_ is None and c_ == 1 and "ref/ref.mp4" in o_ and "is open in another program (a video player, an Explorer preview): close it, then "
   f"run python -m app.reaper done {HS} again" in o_ and isinstance(rq_.get("undo"), dict) and rq_["status"] != "ready"
   and os.path.exists(U.path(HS, "ref", "ref_before_download.mp4")),
   f"(f) ref/ref.mp4 held open by another program (os.replace raises PermissionError): done says to close it and run done again - exit "
   f"1, no traceback, the undo record kept ({err_ or o_[-220:]})")
c_, o_ = run("done", HS)
rq_ = U.read(HS)
ok(c_ == 0 and rq_["status"] == "ready" and os.path.getsize(U.path(HS, "ref", "ref.mp4")) == OWN_SZ and "undo" not in rq_,
   f"(f) ...once it is closed, done puts the style back as it was ({o_[-200:]})")
side_download()
open(TP_, "a", encoding="utf-8").write("\n# edited after the mistake\n")
c_, o_ = run("done", HS)
rq_ = U.read(HS)
ok(c_ != 0 and "[done] this style was finished" in o_ and "preview.json is missing" in o_ and rq_["status"] != "ready"
   and os.path.getsize(U.path(HS, "ref", "ref.mp4")) == OWN_SZ and "url" not in rq_,
   f"(f) ...theme.py changed after the mistake: done puts the reference back, says so and runs today's checks ({o_[-240:]})")
open(TP_, "w", encoding="utf-8").write(TH0)
rq_ = U.read(HS)
rq_.update(status="ready", stage="done", pct=100, detail="Your style is in the catalog")
U.write(rq_)
side_download()
with contextlib.suppress(OSError):                                         # (its own reference taken away by hand)
    os.remove(U.path(HS, "ref", "ref_before_download.mp4"))
c_, o_ = run("done", HS)
ok(c_ != 0 and "no longer there" in o_ and "put its own video back in user_styles/zz_honest/ref/ref.mp4" in o_
   and "precision protocol" not in o_ and U.read(HS)["status"] != "ready",
   f"(f) ...its own reference gone from ref/: done stops and says how to put it back - no checks on the side video ({o_[-200:]})")

print("  (g) the skill: from-style is a NICHE MATCH reap, never 'a copy'; the Undo is done alone")
sk = open(os.path.join(ROOT, ".claude", "skills", "video-reaper", "SKILL.md"), encoding="utf-8").read()
ok("own copy of a pack" not in sk and "`from-style` is no copy" in sk and "NICHE MATCH reap" in sk and "edit <id> --add <key>" in sk
   and "--preset like:<pack>" in sk, "(g) the video-reaper skill: a pack's template goes into the member's style through the Animation "
                                     "Builder or borrow; from-style is a NICHE MATCH reap, never 'the member's own copy of a pack'")
ok("ref_before_download.mp4" in sk and "nothing but the reference changed" in sk, "(g) ...and its Undo after a mistaken download_ref "
                                                                                  "is `done` alone")

# ================================================================== 13. review 3's own check (2026-11-15)
print("13. (2026-11-15, review 3's check) the one-off hints on the entry's own words, a name all in quotes, a '?' after a vowel sign, "
      "where the refused '?' is, check on a cp1252 console, one doubt rule in every text, the Looks lines")
shutil.rmtree(U.path(HS, "ref"), ignore_errors=True)       # (12 (f) left a side video + an undo record: section 8's own video again)
os.makedirs(U.path(HS, "ref"), exist_ok=True)
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "color=c=0x223344:s=64x36:r=2:d=600", "-c:v", "libx264", "-preset",
                "ultrafast", "-pix_fmt", "yuv420p", U.path(HS, "ref", "ref.mp4")], check=True)
AT8 = json.load(open(U.path(HS, "research", "sheets.json"), encoding="utf-8"))["ref/ref.mp4"]["at"]
os.utime(U.path(HS, "ref", "ref.mp4"), (AT8 - 10, AT8 - 10))  # (older than section 8's whole-video sheets pass of it)
shutil.copy(U.path(HS, "ref", "ref.mp4"), U.path(HS, "preview.mp4"))
json.dump(dict(REQ, id=HS, name="Honest test", status="running"), open(os.path.join(U.DIR, HS, "request.json"), "w"))
txt = hs_put()
ok(txt == "", f"the fixture: zz_honest as section 8 made it, the PASS case ({txt[:200]})")

print("  (a) the one-off hints read the entry's own words (its name, why, every \"seen\") and the INVENTORY lines that name it - a "
      "single-quoted span ('9:41'), never a dict's repr nor a lone apostrophe")
CLOCK = "a time or a count read here may be words on screen"
txt = hs_put(dev=dev_with(one_offs=[{"name": "calendar card", "seen": ["ref_open@20.0", "ref_end@540.0"],
                                     "why": "the release countdown of one video"}]))
ok("one-off 'calendar card' is seen 2 times" in txt and CLOCK not in txt,
   f"(a) a dict one-off with no quote anywhere, seen twice: refused - never told its sightings may be words on screen (bb92fc5 read "
   f"str(o): a dict's repr always holds single quotes) ({txt[-160:]})")
BOSS = {"name": "boss's phone", "seen": ["ref_open@20.0"], "why": "the boss calls once in one video"}
txt = hs_put(sl=INV_OK.replace("- [watermark]", "- [boss's phone] 0:20, 9:41\n- [watermark]") + "\n" + ROWS_OK,
             dev=dev_with(one_offs=[DEV_OK["one_offs"][0], BOSS]))
ok("one-off \"boss's phone\" is seen 2 times" in txt and CLOCK not in txt,
   f"(a) a one-off named \"boss's phone\" (an apostrophe, no words on screen) seen twice: refused, no clock hint ({txt[-160:]})")
txt = hs_put(dev=dev_with(one_offs=[DEV_OK["one_offs"][0], "boss's phone (ref_open 30, ref_end 540): the boss calls once in one video"]))
ok("one-off \"boss's phone\" is seen 2 times" in txt and CLOCK not in txt,
   f"(a) ...the same one-off written as text: refused, no clock hint ({txt[-160:]})")
txt = hs_put(sl=INV_OK.replace("- [watermark]", "- [calendar card] ‘9:41’ on its face 0:20\n- [watermark]") + "\n" + ROWS_OK)
ok("one-off 'calendar card' is seen" in txt and CLOCK in txt and '"double quotes"' in txt,
   f"(a) control - INVENTORY \"[calendar card] ‘9:41’ on its face 0:20\" (curly single quotes): the clock reads as a 2nd sighting - the "
   f"hint says where words on screen go ({txt[-160:]})")
txt = hs_put(dev=dev_with(one_offs=[{"name": "calendar card", "seen": ["ref_open@20.0", "ref_end@540.0"],
                                     "why": "its face reads '9:41' in one video"}]))
ok("one-off 'calendar card' is seen 2 times" in txt and CLOCK not in txt,
   "(a) a single-quoted time in a dict's \"why\": no hint - no sighting is read from a why (the last check: the hint was noise)")
txt = hs_put(dev=dev_with(one_offs=["calendar card - its face reads '9:41' (ref_open 20, ref_end 540): the countdown of one video"]))
ok("one-off 'calendar card' is seen" in txt and CLOCK in txt,
   f"(a) control - a text one-off (its text IS read for sightings) with a quoted '9:41': the hint ({txt[-160:]})")
txt = hs_put(sl=INV_OK.replace("- [watermark]", "- [calendar card] an '80s card 0:20, 9:00 - the players' names\n- [watermark]") + "\n"
             + ROWS_OK)
ok("one-off 'calendar card' is seen" in txt and CLOCK not in txt,
   f"(a) INVENTORY \"an '80s card 0:20, 9:00 - the players' names\": a long apostrophe pair holding the REAL times is no clock face - "
   f"no hint that would hide them (the last check) ({txt[-160:]})")
for nm_ in ("magnifier lens / zoom-inset box / patent card", "magnifier lens + zoom-inset box + patent card",
            "magnifier lens & zoom-inset box & patent card", "wireframe neon room / isometric 3D city / police grid illustrations"):
    txt = hs_put(dev=dev_with(one_offs=[{"name": nm_, "seen": ["ref_open@20.0"], "why": "drawn for one story in one video"}]))
    ok("lists 3 graphics" in txt, f"(a) one-off {nm_!r}: ' / ', ' + ', ' & ' list graphics too - refused (the last check: glooby_test_1's "
                                  f"real lump passed as ONE) ({txt[:160]})")
for nm_ in ("map / zoomed", "rock and roll card", "AC/DC poster"):
    txt = hs_put(dev=dev_with(one_offs=[DEV_OK["one_offs"][0], {"name": nm_, "seen": ["ref_end@560.0"],
                                                                "why": "drawn for one story in one video"}]))
    ok(txt == "", f"(a) control - one-off {nm_!r}: one graphic, passes ({txt[:160]})")
for why_ in ("an '80s neon card with the players' names, one video", "a rock 'n' roll card, drawn for one video"):
    txt = hs_put(dev=dev_with(one_offs=[{"name": "calendar card", "seen": ["ref_open@20.0", "ref_end@540.0"], "why": why_}]))
    ok("one-off 'calendar card' is seen 2 times" in txt and CLOCK not in txt,
       f"(a) why {why_!r}: an apostrophe pair holds no quoted time - no clock hint (round 4's check) ({txt[-160:]})")
txt = hs_put(sl=INV_OK.replace("- [watermark]", "- [calendar card] an '80s card, the players' names 0:20, 9:00\n- [watermark]") + "\n"
             + ROWS_OK)
ok("one-off 'calendar card' is seen" in txt and CLOCK not in txt,
   f"(a) INVENTORY \"an '80s card, the players' names 0:20, 9:00\": the real 9:00 is a sighting - no hint to hide it ({txt[-160:]})")
SHORT_Q = '(the words a graphic shows go in its "why", never in its name)'
for nm_ in ("the channel's own logo intro, name card, subscribe card and watermark", "calendar card (10 DAYS, 9 HOURS, 2 MINUTES on it)"):
    txt = hs_put(dev=dev_with(one_offs=[DEV_OK["one_offs"][0], {"name": nm_, "seen": ["ref_end@560.0"], "why": "drawn for one story in "
                                                                                                                 "one video"}]))
    ln_ = next((x for x in txt.splitlines() if "lists 3 graphics" in x), "")
    ok(ln_.endswith(SHORT_Q), f"(a) one-off {nm_!r}: 'lists 3 graphics', the refusal always ends with {SHORT_Q} - never a hint read off "
                              f"an apostrophe, never missing for words on screen left unquoted ({ln_[-140:]!r})")
for nm_ in ('"magnifier lens, zoom-inset box, patent card"', "“magnifier lens, zoom-inset box, patent card”"):
    txt = hs_put(dev=dev_with(one_offs=[DEV_OK["one_offs"][0], {"name": nm_, "seen": ["ref_end@560.0"], "why": "drawn for one story in "
                                                                                                                 "one video"}]))
    ok("lists 3 graphics" in txt, f"(a) a whole name in double quotes ({nm_}) still lists 3 graphics - quotes keep words on screen "
                                  f"inside a name, never a lump's commas ({txt[:160]})")
for nm_ in ('calendar card ("10 DAYS, 9 HOURS, 2 MINUTES" on it)', 'story props: "magnifier lens, zoom-inset box, patent card"',
            '"magnifier lens, zoom-inset box, patent card" (one story)', "the “magnifier lens, zoom-inset box, patent card” set"):
    txt = hs_put(dev=dev_with(one_offs=[{"name": nm_, "seen": ["ref_open@20.0"], "why": "the release countdown of one video"}]))
    ok("lists 3 graphics" in txt and SHORT_Q in txt,
       f"(a) one-off {nm_!r}: its commas count as written - quotes never hide a lump (round 4's check: half-quoted lumps passed); "
       f"the words a graphic shows go in its \"why\" ({txt[:160]})")
txt = hs_put(dev=dev_with(one_offs=[{"name": "calendar card", "seen": ["ref_open@20.0"],
                                     "why": 'the release countdown of one video - its face reads "10 DAYS, 9 HOURS, 2 MINUTES"'}]))
ok(txt == "", f"(a) control - the countdown's words in its \"why\": one graphic, passes ({txt[:200]})")
LK_BD = U.path(HS, "research", "BREAKDOWN.md")
bd_old_ = open(LK_BD, encoding="utf-8").read()
st_ = os.stat(LK_BD)
os.utime(LK_BD, (st_.st_atime - 900, st_.st_mtime - 900))
mt_ = os.stat(LK_BD).st_mtime_ns
R._looks_append(LK_BD, [("v1_w1", 0, 0), ("v2_w1", 0, 0)])
ok(os.stat(LK_BD).st_mtime_ns == mt_, "(f) _looks_append keeps BREAKDOWN.md's modified time - the tool's own write never counts as "
                                      "Claude's update (round 4's check: it cleared \"written before v3 was swapped\")")
open(LK_BD, "w", encoding="utf-8").write(bd_old_)
R_DOC = R.__doc__ or ""
ok("is a question" in R_DOC and "any other '?' is doubt" in R_DOC, "(e) the module's own help (python -m app.reaper) states the doubt rule's clause")

print("  (b) a '?' right after a combining mark - the vowel sign of क्या? / কি? / ดี?, a decomposed accent - ends its word: a question")
WORDS_M = ("क्या होगा?", "क्यों?", "কি?", "ดี?", unicodedata.normalize("NFD", "TU VAS OÙ?"))
ok(all(unicodedata.category(w_[-2]).startswith("M") for w_ in WORDS_M), "the fixture: the character before each word's '?' is a combining mark")


def everywhere(w):
    """the honest reap with `w` in shot ref_open #1's layers and text cells, an INVENTORY line and a BREAKDOWN.md line"""
    rows_ = ROWS_OK.replace(TROW, TROW.replace("[title] pops in, centre", f"[title] {w} pops in, centre").replace("WHO WOULD WIN? |", f"{w} |"))
    return hs_put(sl=INV_OK.replace("- [title] 0:10, 4:40, 7:30", f"- [title] {w} 0:10, 4:40, 7:30") + "\n" + rows_,
                  bd=BD_OK + f"- title words seen: {w}\n")


for w_ in WORDS_M:
    txt = everywhere(w_)
    ok(txt == "", f"(b) {w_!r} unquoted in a shot's layers + text, an INVENTORY line and BREAKDOWN.md: a question - passes ({txt[:200]})")
txt = everywhere("क्या होगा ?")
ok("a '?' inside 2 line(s)" in txt and "BREAKDOWN.md: 1 '?' left" in txt,
   f"(b) control - 'क्या होगा ?' (a space before the '?'): doubt in the shot row, the INVENTORY and BREAKDOWN.md ({txt[:200]})")

print("  (c) the '?' refusals show where the refused '?' is: the words just before it, never only the start of a long line")
txt = hs_put(bd=BD_OK.replace('the words "WHO WOULD WIN?"', 'the words "WHO WOULD WIN?" - it fades out on the cut, slower in v2 (12 '
                                                            'frames...?)'))
ok("BREAKDOWN.md: 1 '?' left" in txt and "v2 (12 frames...?)" in txt and "…" in txt,
   f"(c) a long BREAKDOWN.md line - an honest \"WHO WOULD WIN?\", the refused '...?' at its end: the message quotes the words before "
   f"the refused one ({txt[:220]})")
txt = hs_put(sl=INV_OK.replace("- [title] 0:10, 4:40, 7:30", '- [title] "WHO WOULD WIN?" 0:10, 4:40, 7:30 (and in v2...?)') + "\n" + ROWS_OK)
ok("a '?' inside 1 line(s)" in txt and "(and in v2...?)" in txt, f"(c) ...a long INVENTORY line ({txt[:220]})")
txt = hs_put(sl=INV_OK + "\n" + ROWS_OK + "\nnote: does the chip ever say 'WITNESSES'?\n")
ok("a '?' inside 1 line(s)" in txt and "say 'WITNESSES'?" in txt, f"(c) ...a SHOTLIST.md note ({txt[:220]})")
txt = trow('[title] pops in, the words "WHO WOULD WIN?" in pink, then a white flash for (12 frames...?)', "WHO WOULD WIN?")
ok("ref_open #1" in txt and "flash for (12 frames...?)" in txt,
   f"(c) ...a shot row: its name and the words before the refused '?' in its cell ({txt[:220]})")

print("  (d) python -m app.reaper check on a cp1252 console (Windows: a pipe) - a problem in any script, an emoji, prints")
txt = hs_put(bd=BD_OK + "- title words seen: क्या होगा ? 🔥\n")
ok("BREAKDOWN.md: 1 '?' left" in txt and "क्या होगा ?" in txt and "🔥" in txt, "the fixture: a refused BREAKDOWN.md line in Hindi, with an emoji")
RUNNER = os.path.join(TMP, "run_reaper.py")                # app.reaper's own main() on this test's user_styles/ (never the real one)
open(RUNNER, "w", encoding="utf-8").write(f"import sys\nsys.path.insert(0, {ROOT!r})\nfrom studio import user_styles as U\nU.DIR = "
                                          f"{U.DIR!r}\nfrom app import reaper as R\nR.main(sys.argv[1:])\n")
ENV_1252 = {k: v for k, v in os.environ.items() if k not in ("PYTHONIOENCODING", "PYTHONUTF8")}
ENV_1252["PYTHONIOENCODING"] = "cp1252"                     # (a US / Western Europe PC's pipe - the same on every PC)
p_ = subprocess.run([sys.executable, "-B", RUNNER, "check", HS], stdout=subprocess.PIPE, stderr=subprocess.PIPE, env=ENV_1252, cwd=ROOT,
                    timeout=600)
o_, e_ = p_.stdout.decode("utf-8", "replace"), p_.stderr.decode("utf-8", "replace")
ok(p_.returncode == 0 and "precision protocol:" in o_ and "क्या होगा ?" in o_ and "🔥" in o_ and "Traceback" not in e_,
   f"(d) check {HS} as a child process with a cp1252 stdout: exit 0 and the problem printed whole - never a UnicodeEncodeError (exit "
   f"{p_.returncode} {e_.strip().splitlines()[-1][:120] if e_.strip() else ''})")

print("  (e) one doubt rule, in one clause, in every text that defines it")
RULE = ("a '?' right after a letter, a digit, ) ] ! or the closing quote of 'words on screen' is a question; any other '?' is doubt "
        "('?', 'dur ?', '(?)', '#?', '…?', '40%?')")
flat = lambda s: re.sub(r"\s+", " ", str(s).replace('"', "'"))     # noqa: E731 - (the flows quote with " and wrap their lines)
SL_MSG = hs_put(sl=INV_OK + "\n" + ROWS_OK.replace("[map] pins drop on the city", "[map] pins drop on the city (a phone ?)"))
BD_MSG = hs_put(bd=BD_OK + "- dur - ?\n")
for nm_, t_ in (("PRECISION_FLOW (Full, `show`)", R.PRECISION_FLOW), ("the Faster flow", R.PRECISION_FLOW_FAST),
                ("SHOTLIST.md's '?' refusal", SL_MSG), ("BREAKDOWN.md's '?' refusal", BD_MSG)):
    ok(RULE in flat(t_), f"(e) {nm_} carries the rule: {RULE}")
ok(all("right after a letter, a digit, ) ] ! or the closing quote of 'words on screen'" in flat(t_) for t_ in (HEAD_, SK2)),
   "(e) control - the same words as SHOTLIST.md's head and the skill's step 2")

print("  (f) the Looks lines: study adds the section to a BREAKDOWN.md that has none; a video measured as different needs its why")
ITEMS3 = [(f"v{v}_w{w}", 0.0, [dict(SH_), dict(SH_)]) for v in (1, 2, 3) for w in (1, 2)]
OLD_BD = ("# BREAKDOWN - Looks test\r\n\r\n## Rhythm\r\n- 3 s shots, the hook faster (by eye)\r\n\r\n## Type\r\n"
          "- title: Montserrat 900, 96 px, white\r\n")


def skel(raw, items):
    """BREAKDOWN.md = `raw` (its bytes on disk), then the study's skeleton step -> the file's bytes after it"""
    open(BDP2, "wb").write(raw)
    with contextlib.redirect_stdout(io.StringIO()):
        R._breakdown_skeleton(U.read(L2), items)
    return open(BDP2, "rb").read()


WANT = (OLD_BD + "\r\n" + LKH2 + "\r\nv1: ?\r\nv2: ?\r\nv3: ?\r\n").encode("utf-8")
got_ = skel(OLD_BD.encode("utf-8"), ITEMS3)
ok(got_ == WANT, "(f) an EXISTING BREAKDOWN.md with no '## Looks' section (a reap started before review 3, or by a one-video study), "
                 "3 videos studied now: study appends the section + a 'vN: ?' line per video - the rest byte for byte, in the file's "
                 f"own CRLF line ends ({got_[-150:]!r})")
with contextlib.redirect_stdout(io.StringIO()):
    R._breakdown_skeleton(U.read(L2), ITEMS3)
ok(open(BDP2, "rb").read() == WANT, "(f) ...study again: nothing more (the section is there now)")
f_ = [x for x in R.precision(U.read(L2)) if any(k in x for k in LOOKY)]
ok(len(f_) == 3 and all("is not filled yet" in x for x in f_), f"(f) ...and its 'vN: ?' lines are refused until filled ({f_[:1]})")
LF_ = OLD_BD.replace("\r\n", "\n").rstrip("\n").encode("utf-8")
got_ = skel(LF_, ITEMS3)
ok(got_ == LF_ + ("\n\n" + LKH2 + "\nv1: ?\nv2: ?\nv3: ?\n").encode("utf-8"),
   f"(f) ...a BREAKDOWN.md with LF line ends and no newline at its end: the section after a blank line, in LF ({got_[-120:]!r})")
for raw_, items_, what_ in (((OLD_BD + "\r\n" + LKH + "\r\nv1: same look\r\nv2: same look\r\nv3: same look\r\n").encode("utf-8"), ITEMS3,
                             "a Looks section under review 3's heading"),
                            (OLD_BD.encode("utf-8"), [("v1_w1", 0.0, [dict(SH_)]), ("v1_w2", 0.0, [dict(SH_)])], "a one-video study")):
    ok(skel(raw_, items_) == raw_, f"(f) control - {what_}: BREAKDOWN.md untouched")
CS_NOTE = "a video CHANNEL_STYLE.md measured as different needs vN: same look - <why, 4+ words> (or other look / kept)"
for nm_, t_ in (("the heading study writes (LOOKS_HEAD)", R.LOOKS_HEAD), ("PRECISION_FLOW", R.PRECISION_FLOW),
                ("the Faster flow", R.PRECISION_FLOW_FAST)):
    ok(CS_NOTE in re.sub(r"\s+", " ", t_.replace('"', "")), f"(f) {nm_}: each line exactly 'vN: same look' ... - and {CS_NOTE}")


def look_head(head, lines, cs=None):
    """BREAKDOWN.md with its Looks section under `head`, CHANNEL_STYLE.md = `cs` -> the one-look refusals"""
    open(BDP2, "w", encoding="utf-8").write("# BREAKDOWN - Looks test\n\n## Rhythm\n- 3 s shots\n\n" + head + "\n" + lines + "\n")
    if cs is None:
        if os.path.exists(CSP2):
            os.remove(CSP2)
    else:
        open(CSP2, "w", encoding="utf-8").write(cs)
    return [x for x in R.precision(U.read(L2)) if any(k in x for k in LOOKY)]


for head_, what_ in ((LKH2, "today's heading"), (LKH, "review 3's heading")):
    ok(not look_head(head_, SAME3), f"(f) {what_}: the section is found - 'vN: same look' for each video, accepted")
    f_ = look_head(head_, "v1: ?\nv2: same look\nv3: same look")
    ok(len(f_) == 1 and "is not filled yet" in f_[0], f"(f) {what_}: ...a 'v1: ?' line is refused")
    f_ = look_head(head_, SAME3, cs=CS3)
    ok(len(f_) == 1 and "CHANNEL_STYLE.md measured v3" in f_[0],
       f"(f) {what_}: ...a bare 'v3: same look' for a video CHANNEL_STYLE.md measured as different: refused")
    ok(not look_head(head_, "v1: same look\nv2: same look\nv3: same look - the paper is only the white of one title card", cs=CS3),
       f"(f) {what_}: ...'v3: same look - <why, 4+ words>': accepted")

shutil.rmtree(TMP, ignore_errors=True)
if FAILED:
    raise SystemExit(f"FAILED: {len(FAILED)} of {N[0]}:\n  " + "\n  ".join(FAILED))
print(f"ALL OK ({N[0]} checks)")
