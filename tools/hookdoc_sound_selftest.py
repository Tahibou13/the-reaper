"""Selftest: the sound pass on a Viet Documentary (hook doc) video runs on the RENDER's clock (studio/sounddesign.py, report mw6f22am).

    .venv\\Scripts\\python.exe tools\\hookdoc_sound_selftest.py         -> "ALL OK (N checks)" or the first failed check
    .venv\\Scripts\\python.exe tools\\hookdoc_sound_selftest.py --module <a copy of sounddesign.py>   the same checks on that copy
                                                                        (the code before this fix fails them)

2026-11-07, a member's hook doc: its words.json runs on the voice-over's clock (512.1 s), the render is longer (555.0 s) - the real
news / interview clips play WITH their own voice between the edit.json "vo" ranges, and a line cut from the edit is left out.
sounddesign had no hook doc branch: the brief mixed two clocks (word times on the voice-over's, picture cuts by scene detection on
the render's - up to 43 s apart), said "unknown: 0 timeline events" (no shot list), and the range briefs, check, gaps, merge, auto,
apply's duck gate and music bed and the exports all used voice-over times. Now _words maps every word through edit.json the way
hookdoc.Project plays it, items() reads its clips / shots / covers / pills (engine "hookdoc"), apply ducks the effects and dips the
bed under the clips' own voices too, and check / gaps / auto keep effects off a clip past its first frame (a riser into a moment
right after a clip builds up over the clip's voice: auto leaves it out, check WARNs).

The fixture (written by hand below, its truth too): a 120 s voice-over in a 139 s render - a clip at 0 s whose source starts on a
bumper (cover footage until 2.5 s), back-to-back voice-over ranges with a clip between them at VO 20.0 and VO 80.0 (the woven hook),
a line VO 45-47 cut from the edit with no clip between, a pill on a seam / in the cut line, words across every seam, a teaser edit,
an old hook doc edit.json beside a newer long-form plan.json.
No network, no agent, no render: every project lives in a temp folder (sounddesign.P points there), the library is a copy of the
shipped free CC0 pack, the music a pink-noise "piece", the "render" a tiny ffmpeg test video. Nothing is written into the repo.
"""
import contextlib, io, json, os, re, shutil, subprocess, sys, tempfile, time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
for k in ("YTA_NO_EARS", "YTA_EARS_LISTEN", "YTA_NO_AUTO_SFX"):
    os.environ.pop(k, None)
os.environ["YTA_NO_EARS"] = "1"                                    # the optional listening layer stays out of this test
TMP = tempfile.mkdtemp(prefix="hookdoc_sound_selftest_")
PROJ = os.path.join(TMP, "projects"); os.makedirs(PROJ)
os.environ["YTA_AUTOPILOT_DIR"] = os.path.join(TMP, "autopilot")

import studio                                                      # noqa: E402,F401  (the licence check)
if "--module" in sys.argv:                                         # a copy of sounddesign.py (the code before this fix fails)
    import importlib.util
    SRC = os.path.abspath(sys.argv[sys.argv.index("--module") + 1])
    _sp = importlib.util.spec_from_file_location("studio.sounddesign", SRC)
    SDN = importlib.util.module_from_spec(_sp); sys.modules["studio.sounddesign"] = SDN; _sp.loader.exec_module(SDN)
else:
    from studio import sounddesign as SDN                          # noqa: E402
    SRC = SDN.__file__

import numpy as np                                                 # noqa: E402
import soundfile as sf                                             # noqa: E402

LIB = os.path.join(ROOT, "library", "sfx")
SFX = os.path.join(TMP, "sfx")                                     # the free CC0 pack only (+ the shipped index / peak files)
os.makedirs(SFX)
for f in os.listdir(LIB):
    if f in ("INDEX.json", "INDEX_META.json", "PEAKS.json") or (f.endswith(".wav") and SDN.family(f) == "cc0"):
        shutil.copy(os.path.join(LIB, f), os.path.join(SFX, f))
SDN.P = lambda slug, *a: os.path.join(PROJ, SDN._proj(slug), *a)
SDN.SFX, SDN.WEB, SDN.LOCAL, SDN.MUSIC = SFX, os.path.join(TMP, "sfx_web"), os.path.join(TMP, "sfx_local"), os.path.join(TMP, "music_web")
for d in (SDN.WEB, SDN.LOCAL, SDN.MUSIC):
    os.makedirs(d, exist_ok=True)


def _no_download(*a, **k):
    raise RuntimeError("no download in the selftest")


SDN.music = _no_download                                           # _pick_music never reaches incompetech here
N = [0]


def ok(cond, what, detail=""):
    N[0] += 1
    if not cond:
        print(f"FAILED: {what}" + (f"\n  {str(detail)[:1500]}" if detail != "" else ""))
        raise SystemExit(1)
    print(f"  ok  {what}")


def run(fn, *a, **k):
    """(return value, stdout) of a call (a SystemExit: None + its message in the output)"""
    b, r = io.StringIO(), None
    with contextlib.redirect_stdout(b):
        try:
            r = fn(*a, **k)
        except SystemExit as e:
            if e.code not in (None, 0):
                print(f"EXIT: {e.code}")
    return r, b.getvalue()


def w(p, d):
    os.makedirs(os.path.dirname(p), exist_ok=True)
    if isinstance(d, (dict, list)):
        json.dump(d, open(p, "w", encoding="utf-8"), indent=1)
    else:
        open(p, "w", encoding="utf-8").write(d)


def ff(*a):
    subprocess.run(["ffmpeg", "-v", "error", "-y", *a], check=True)


def lib(prefix):
    return sorted(f for f in os.listdir(SFX) if f.startswith(prefix) and f.endswith(".wav"))[0]


def section(txt, md):
    """the lines of a brief between its "## <txt>" heading (and the heading's own "## " follow-on lines) and the next heading"""
    if "## " + txt not in md:
        return ""
    L = md.split("## " + txt, 1)[1].split("\n")[1:]
    while L and L[0].startswith("## "):
        L = L[1:]
    return "\n".join(L).split("\n## ", 1)[0]


def word_times(md):
    return [float(x) for x in re.findall(r"@(\d+\.\d+)", section("Word times", md))]


# ------------------------------------------------------------------ the hook doc (every truth below is written by hand)
SLUG = "hd-weave"
EDIT = [["clip", "c1", 2.0, 8.0, True],      # output 0-6 (its source starts on a bumper: cover footage until 2.5 s)
        ["vo", 0.0, 20.0],                   # output 6-26
        ["clip", "c2", 0.0, 5.0, True],      # output 26-31
        ["vo", 20.0, 45.0],                  # output 31-56: back to back with the range before it (the woven hook), the clip between
        ["vo", 47.0, 80.0],                  # output 56-89: the line VO 45-47 is cut from the edit, no clip between
        ["clip", "c3", 10.0, 20.0, False],   # output 89-99 (burned-in captions); it speaks only until output 91
        ["vo", 80.0, 120.0]]                 # output 99-139
RANGES = [(0.0, 20.0, 6.0), (20.0, 45.0, 31.0), (47.0, 80.0, 56.0), (80.0, 120.0, 99.0)]   # (VO from, VO to, output start)
CLIPS = [(0.0, 6.0), (26.0, 31.0), (89.0, 99.0)]                                          # the clips' output windows
END = 139.0
SHOTS = []
for k in range(40):                                                # a shot every 3 s of voice-over (VO time, as edit.json writes them)
    t = 3.0 * k
    SHOTS.append([t, "CHAPTER", ["fa@50", "The second file"]] if t == 39.0 else [t, "TORN", ["fb@12"]] if t == 60.0
                 else [t, "FRAME", ["fc@5", "fd@9"]] if t == 102.0 else [t, ["fa", "fb", "fc", "fd"][k % 4], 10.0 + k])
# every picture start on the render's clock, by hand: the cover's end inside clip c1 (2.5), each range's shot pieces (a shot the
# seam splits starts again after the clip: 31 and 99; VO 45-48 is heard from 47: 56), the clips c2 (26) and c3 (89)
EXPECTED_CUTS = [2.5, 6.0, 9.0, 12.0, 15.0, 18.0, 21.0, 24.0, 26.0, 31.0, 32.0, 35.0, 38.0, 41.0, 44.0, 47.0, 50.0, 53.0, 56.0, 57.0,
                 60.0, 63.0, 66.0, 69.0, 72.0, 75.0, 78.0, 81.0, 84.0, 87.0, 89.0, 99.0, 100.0, 103.0, 106.0, 109.0, 112.0, 115.0,
                 118.0, 121.0, 124.0, 127.0, 130.0, 133.0, 136.0]
VOW = []                                                           # the voice-over transcript (VO time): a word every 0.5 s
for k in range(239):
    s = round(0.2 + 0.5 * k, 3)
    VOW.append({"w": f"w{k + 1}" + ("." if (k + 1) % 8 == 0 else ""), "s": s, "e": round(s + 0.3, 3)})
VOW[39].update(s=19.85, e=20.15)      # w40: across the seam VO 20.0 (clip c2 plays between its halves)
VOW[89].update(s=44.9, e=45.2)        # w90: its middle is in the cut line: kept where it plays (until the cut)
VOW[93].update(s=46.85, e=47.2)       # w94: starts in the cut line, its middle is heard: from the next range's first frame
NEVER = ("w91", "w92", "w93")         # wholly inside VO 45-47: never heard
CLIPW = {"c1": ("the letter came on a tuesday and nobody knew who sent it", 2.0),
         "c2": ("we never found it and we looked for years", 0.0),
         "c3": ("archive voice speaks here", 10.0)}


def truth(s, e):
    """where the master track plays a voice-over word: the range holding its middle, else the one that plays most of it, clamped"""
    m = (s + e) / 2
    r = next((r for r in RANGES if r[0] <= m < r[1]), None)
    if r is None:
        ov, r = max((min(e, b) - max(s, a), (a, b, o)) for a, b, o in RANGES)
        if ov <= 0:
            return None
    a, b, o = r
    return round(o + max(s, a) - a, 3), round(o + min(e, b) - a, 3)


def make(slug, edit=EDIT, words=VOW, vo=True):
    w(SDN.P(slug, "edit.json"), {"vo": "in/vo.mp3", "credits": {"c1": "News One", "c3": "Archive Three"}, "edit": edit, "shots": SHOTS,
                                 "pills": [[20.0, 2.0, "SEAM PILL"], [46.0, 2.0, "CUT PILL"], [81.0, 2.0, "1999"]],
                                 "cover": [[0.0, 2.5, "fa", 50.0]]})
    w(SDN.P(slug, "words.json"), {"audio": "in/vo.mp3", "duration": words[-1]["e"], "words": words})
    w(SDN.P(slug, "src", "clips.json"), {"c2": {"id": "x", "title": "t", "channel": "Pod Two", "url": "u"}})
    for name, (txt, t0) in CLIPW.items():
        ws = [{"w": x, "s": round(t0 + 0.5 * i, 3), "e": round(t0 + 0.5 * i + 0.4, 3)} for i, x in enumerate(txt.split())]
        if name == "c2":
            ws.append({"w": "cut", "s": 4.8, "e": 5.3})            # across the clip's out point: heard until output 31.0
        w(SDN.P(slug, "clipwords", name, "words.json"), {"duration": ws[-1]["e"], "words": ws})
    if vo:
        os.makedirs(SDN.P(slug, "in"), exist_ok=True)
        shutil.copy(VOF, SDN.P(slug, "in", "vo.mp3"))


print(f"testing {SRC}")
VOF = os.path.join(TMP, "vo.mp3")                                  # the 120 s voice-over file (silent: its length is what counts)
ff("-f", "lavfi", "-i", "anullsrc=r=16000:cl=mono", "-t", "120", "-c:a", "libmp3lame", "-b:a", "32k", VOF)
make(SLUG)
VIDEO = SDN.P(SLUG, "out", f"{SLUG}.mp4")                          # the 139 s render: a tone stands in for its voice
os.makedirs(os.path.dirname(VIDEO))
ff("-f", "lavfi", "-i", f"color=c=0x203040:s=96x54:r=10:d={END}", "-f", "lavfi", "-i", f"sine=frequency=220:sample_rate=48000:duration={END}",
   "-filter:a", "volume=0.3", "-c:v", "libx264", "-preset", "ultrafast", "-pix_fmt", "yuv420p", "-c:a", "aac", "-shortest", VIDEO)
ff("-f", "lavfi", "-i", "anoisesrc=d=145:c=pink:r=48000:a=0.2", "-filter:a", "aformat=channel_layouts=stereo", "-c:a", "libmp3lame",
   "-b:a", "128k", os.path.join(SDN.MUSIC, "Pink Bed.mp3"))
w(os.path.join(SDN.MUSIC, "INDEX.json"), {"Pink Bed.mp3": {"title": "Pink Bed", "feel": "Mysterious, Calm, Dark, Tense, Somber, Curious",
                                                          "length": "0:02:25", "credit": "\"Pink Bed\" test credit"}})

# ------------------------------------------------------------------ 1. the member's report: brief on the render, as the CLI runs it
print("1. brief on the 139 s render of a 120 s voice-over (the member's report: 'unknown: 0 timeline events', word times 43 s early)")
r, out = run(SDN.brief, SLUG, VIDEO, ranges=1, sfx=True)
ok("(hookdoc:" in out, "brief reads edit.json: the hook doc engine (it said 'unknown: ... 0 timeline events')", out)
E, info, engine, cuts, total = r
ok(engine == "hookdoc" and len(E) >= 45 and abs(total - END) < 0.1, f"{len(E)} timeline events, engine {engine!r}, {total:.2f} s")
ok(cuts == EXPECTED_CUTS, f"the {len(cuts)} picture cuts = the edit's own shot / clip / cover starts on the render's clock", cuts)
md = open(SDN.SD(SLUG, "brief.md"), encoding="utf-8").read()
wt = word_times(md)
ok(len(wt) == 236 and abs(max(wt) - 138.2) < 0.006, f"brief.md: {len(wt)} word times (3 never heard: a line cut from the edit), "
   f"the last at {max(wt):.2f} s of the 139 s video (the voice-over's own 119.20 before)")
ok(not any(a <= t < b for t in wt for a, b in CLIPS), "no narration word time inside a real clip (the clips speak there)")
said = [float(x) for x in re.findall(r"^\s*(\d+\.\d+)s  w", section("What is said", md), re.M)]
ok(len(said) > 1 and not any(a <= t < b for t in said for a, b in CLIPS) and abs(said[1] - 10.2) < 0.006,
   f"the sentence times are the render's too (the 2nd sentence at {said[1] if len(said) > 1 else '-'} s = VO 4.20 after clip c1)")
scr = section("What is on screen", md)
ok(re.search(r"^\s*26\.00s\s+cut\s+REAL CLIP c2 \(Pod Two\) plays WITH ITS OWN VOICE until 31\.00s \(caps captions\) - says: we never found it",
             scr, re.M) and re.search(r"^\s*89\.00s\s+cut\s+REAL CLIP c3 \(Archive Three\) plays WITH ITS OWN VOICE until 99\.00s - says: "
                                      r"archive voice speaks here", scr, re.M) and re.search(r"^\s*0\.00s\s+start\s+REAL CLIP c1 \(News One\)", scr, re.M),
   "the shot list names every REAL CLIP on its own output window, its channel and what it says (src/clips.json + edit.json credits)", scr[:900])
ok("3 REAL CLIP(S) play with their own voice (21.0 s of the video" in md and "Hook doc (Viet Documentary)" in md,
   "the brief tells the designer to keep effects off the clips (the info line + the hook doc engine note)")

# ------------------------------------------------------------------ 2. every word where the master track plays it
print("2. _words: the voice-over words on the render's clock")
W = SDN._words(SLUG)
exp = sorted(x for x in (truth(v["s"], v["e"]) for v in VOW) if x)
got = [(x["s"], x["e"]) for x in W]
ok(len(got) == len(exp) == 236 and all(abs(a[0] - b[0]) < 0.002 and abs(a[1] - b[1]) < 0.002 for a, b in zip(got, exp)),
   "every word at the time the master track plays it (in order)", [(a, b) for a, b in zip(got, exp) if a != b][:5])
by = {x["w"].rstrip("."): (x["s"], x["e"]) for x in W}
ok(by.get("w40") == (31.0, 31.15), f"the word across the seam VO 20.0 (19.85-20.15 VO): heard right after clip c2, {by.get('w40')}")
ok(by.get("w90") == (55.9, 56.0), f"a word whose middle is cut (44.90-45.20 VO): kept where it plays, ending on the cut, {by.get('w90')}")
ok(by.get("w94") == (56.0, 56.2), f"a word that starts in the cut line (46.85-47.20 VO): from the next range's first frame, {by.get('w94')}")
ok(not any(n in by for n in NEVER), "the 3 words wholly inside the cut line VO 45-47 are left out (never heard)")
ok(not any(a <= x["s"] < b for x in W for a, b in CLIPS), "no narration word starts inside a real clip's window")

# ------------------------------------------------------------------ 3. the timeline: clips, covers, shots, pills
print("3. items: what hookdoc.build draws, when")
E2, info2, eng2 = SDN.items(SLUG)
at = lambda t: " | ".join(x for tt, k, x in E2 if abs(tt - t) < 0.006)
pills = {x.split("'")[1]: tt for tt, k, x in E2 if x.startswith("fact pill")}
ok(pills == {"SEAM PILL": 31.0, "1999": 100.0}, "fact pills: the one on a seam after clip c2 (31.00 - never on the clip), 1999 at "
   "100.00, the one in a cut line left out", pills)
ok("the clip's own picture (after the cover footage fa)" in at(2.5), "the cover footage over clip c1's bumper ends at 2.50: the clip's own picture", at(2.5))
ok("CHAPTER CARD 'The second file'" in at(50.0) and "torn-paper wipe to fb" in at(69.0) and "2 framed panels (fc, fd)" in at(121.0),
   "the chapter card (50.00), the torn-paper wipe (69.00) and the framed panels (121.00) on their output times")
ok("(the same shot again after the clip)" in at(31.0) and "(the same shot again after the clip)" in at(99.0) and "again" not in at(56.0),
   "a shot split by a clip shows again after it (31.00, 99.00); the shot whose start was cut from the edit is new at 56.00", at(56.0))
ok(eng2 == "hookdoc" and any("REAL CLIP" in i for i in info2), "items() engine hookdoc with the REAL CLIP info line")

# ------------------------------------------------------------------ 4. the range designers
print("4. two range designers (brief --ranges 2): every part on the render's clock")
r, out = run(SDN.brief, SLUG, VIDEO, ranges=2, sfx=True)
R = json.load(open(SDN.SD(SLUG, "ranges.json"), encoding="utf-8"))
ok(len(R["ranges"]) == 2 and R["ranges"][1].get("cut") is True and R["ranges"][1]["a"] in EXPECTED_CUTS and R["engine"] == "hookdoc",
   f"the seam {R['ranges'][1]['a']:.2f} s is one of the edit's picture cuts", R["ranges"])
for g in R["ranges"]:
    txt = open(SDN.SD(SLUG, f"brief.{g['id']}.md"), encoding="utf-8").read()
    own = [float(x) for x in re.findall(r"^\s+(\d+\.\d+)s  ", section("What is said", txt), re.M)]
    wts = word_times(txt)
    ok(own and all(g["a"] - 0.01 <= t < g["b"] + 0.01 for t in own) and not any(a <= t < b for t in own + wts for a, b in CLIPS)
       and (g["id"] == "r1" or abs(max(wts) - 138.2) < 0.006),
       f"{g['id']} {g['a']:.1f}-{g['b']:.1f} s: its {len(own)} own sentences are spoken inside it, none inside a clip")

# ------------------------------------------------------------------ 5. no render yet / the render's parts
print("5. no final render yet (it renders in 42 s parts)")
NR = "hd-norender"
make(NR)
os.makedirs(SDN.P(NR, "out"))
ff("-f", "lavfi", "-i", "color=c=black:s=96x54:r=10:d=2", "-c:v", "libx264", "-preset", "ultrafast", "-pix_fmt", "yuv420p",
   SDN.P(NR, "out", "part3.mp4"))
ok(SDN._video_of(NR) is None, "a hook doc's render part out/part3.mp4 is never 'the video'", SDN._video_of(NR))
ok(abs(SDN._video_len(NR) - END) < 0.01, f"the length check measures the edit's {END} s (not the voice-over's 120.5)", SDN._video_len(NR))
r, out = run(SDN.brief, NR, None, ranges=1, sfx=True)
ok(r and abs(r[4] - END) < 0.01 and f"({END:.1f} s, made by the hookdoc engine)" in open(SDN.SD(NR, "brief.md"), encoding="utf-8").read(),
   "brief without a render: the video is the edit's 139.0 s", out)

# ------------------------------------------------------------------ 6. the member's workaround (words.json written on the render's clock)
print("6. a words.json already on the render's clock (the member's workaround) is never shifted twice")
WK = "hd-clock"
make(WK, words=[{"w": v["w"], "s": t[0], "e": t[1]} for v, t in ((v, truth(v["s"], v["e"])) for v in VOW) if t])
r1, o1 = run(SDN._words, WK)
r2, o2 = run(SDN._words, WK)
ok(r1 and [(x["s"], x["e"]) for x in r1] == exp and abs(r1[-1]["s"] - 138.2) < 0.006, f"used as it is: the last word at {r1[-1]['s'] if r1 else '-'} s (not ~157 s)")
ok("already runs on the render's clock" in o1 and "already runs" not in o2, "said once (the first time), in plain words", o1 + o2)
NV = "hd-novo"
make(NV, vo=False)
ok([(x["s"], x["e"]) for x in SDN._words(NV)] == got, "no voice-over file to compare with: the voice-over words are mapped as always")

# ------------------------------------------------------------------ 7. seams written from rounded word times, a teaser
print("7. a seam a few ms after a word's start, a teaser (a line heard twice)")
SM = "hd-seam"
w(SDN.P(SM, "edit.json"), {"edit": [["vo", 0.0, 10.0], ["clip", "c", 0.0, 5.0, True], ["vo", 10.0, 20.0]]})
w(SDN.P(SM, "words.json"), {"words": [{"w": "before", "s": 9.5, "e": 9.9}, {"w": "seam", "s": 9.998, "e": 10.3}, {"w": "after", "s": 10.5, "e": 10.9}]})
W3 = {x["w"]: (x["s"], x["e"]) for x in SDN._words(SM)}
ok(W3 == {"before": (9.5, 9.9), "seam": (15.0, 15.3), "after": (15.5, 15.9)}, "a word 2 ms before a seam (a range written from a "
   "rounded word time) is heard AFTER the clip", W3)
TZ = "hd-teaser"
make(TZ, edit=[["vo", 100.0, 104.0], ["clip", "c1", 2.0, 7.0, True], ["vo", 0.0, 120.0]])
WT = SDN._words(TZ)
st_ = [x["s"] for x in WT]
ok(st_ == sorted(st_) and sum(1 for t in st_ if t < 4) == 8 and sum(1 for t in st_ if 109 <= t < 113) == 8 and len(WT) == 239 + 8,
   "a teaser (VO 100-104 first, then the whole narration): its 8 words at 0-4 s AND at 109-113 s, in time order")
ok(SDN._speech(WT)[0][0] < 0.3, "...so the duck gate opens on the teaser (an unsorted list hid it in a later span)", SDN._speech(WT)[:2])

# ------------------------------------------------------------------ 8. apply: the duck gate and the bed follow every voice
print("8. apply: the effects duck and the bed dips under the narration AND the real clips' own voices")
w(SDN.SD(SLUG, "cues.json"), {"v": 2, "cues": [], "music": {"file": "Pink Bed.mp3", "db": -22, "from": 0, "to": END, "tail": False, "fade": 0.25}})
r, out = run(SDN.apply, SLUG, VIDEO, no_sfx=False)
ok(r and os.path.exists(r), "apply mixed the hook doc (voice + bed) -> <video>_sd.mp4", out)
g, gsr = sf.read(SDN.SD(SLUG, "duck_gate.wav"), dtype="float32")
gw = lambda a, b: g[int(a * gsr):int(b * gsr)]
ok(gw(10, 20).min() > 0.99 and gw(125, 135).min() > 0.99, "the gate is open on the narration on the render's clock (10-20 s, 125-135 s)")
ok(gw(27, 30).min() > 0.99, "...and on clip c2's own voice (27-30 s): an effect over a clip ducks too")
ok(gw(92, 98).max() < 0.01, "...and shut where nobody speaks (clip c3 after its words, 92-98 s - the voice-over's words were there)")
bed, bsr = sf.read(SDN.SD(SLUG, "music_bed.wav"), dtype="float32", always_2d=True)
lev = lambda a, b: float(20 * np.log10(np.sqrt(np.mean(bed[int(a * bsr):int(b * bsr)].mean(1).astype(np.float64) ** 2)) + 1e-12))
n1, c2, g3, n4 = lev(10, 20), lev(26.6, 30.0), lev(92.5, 97.5), lev(125, 135)
ok(abs(c2 - n1) < 1.0, f"the bed under clip c2's voice sits where it sits under the narration ({c2 - n1:+.1f} dB - it rose +5 dB there)")
ok(abs(n4 - n1) < 1.0, f"the bed under the narration at 125-135 s = at 10-20 s ({n4 - n1:+.1f} dB)")
ok(g3 - n1 > 3.0, f"the bed rises in a real gap (clip c3 after its words: {g3 - n1:+.1f} dB)")
NT = "hd-notrans"
make(NT)
shutil.rmtree(SDN.P(NT, "clipwords", "c3"))
spn = SDN._speech(SDN._speech_words(NT)) if getattr(SDN, "_speech_words", None) else []
ok(any(a <= 89.0 and b >= 99.0 for a, b in spn), "a clip with no transcript: its whole window counts as its voice (no bed rise over it)", spn)

# ------------------------------------------------------------------ 9. effects stay off the clips: auto, check, gaps
print("9. auto / check / gaps keep effects off a clip past its first frame")
r, out = run(SDN.auto, SLUG, VIDEO, apply_=False)
cues = (json.load(open(SDN.SD(SLUG, "cues.json"), encoding="utf-8")) or {}).get("cues") or []
inside = [c for c in cues if any(a + 0.3 < float(c["t"]) < b - 0.05 for a, b in CLIPS)]
ok(len(cues) >= 5 and not inside, f"auto: {len(cues)} cues, none inside a real clip (the cover's cut at 2.50 s is inside clip c1)", inside or out[-600:])
d9 = json.load(open(SDN.SD(SLUG, "cues.json"), encoding="utf-8"))
builds = [c for c in cues if "riser" in c["file"] and any(SDN.cue_start(c) < b - 0.05 and float(c["t"]) > a + 0.3 for a, b in CLIPS)]
ok(not builds and 100.0 in d9["auto"]["payoffs"] and any(abs(float(c["t"]) - 100.0) < 0.01 and c.get("why") == "payoff hit" for c in cues)
   and [100.0, 1.5] in ((d9.get("music") or {}).get("stops") or []),
   "auto: no payoff riser builds up over a real clip (the 1999 pill at 100.00 s, right after clip c3: its riser started at 96.48 s, "
   "inside the clip) - the payoff hit and the music stop stay", builds or d9.get("auto"))
w(SDN.SD(SLUG, "cues.json"), {"v": 2, "cues": [{"t": 26.0, "file": lib("whoosh-cc0-light"), "vol": 0.2, "why": "into clip c2"},
                                               {"t": 28.0, "file": lib("pop-cc0-pop"), "vol": 0.2, "why": "over the interview"},
                                               {"t": 40.0, "file": lib("click-cc0-soft"), "vol": 0.2, "why": "narration"},
                                               {"t": 60.0, "file": lib("riser-cc0-dark"), "vol": 0.2, "why": "a riser over narration only"},
                                               {"t": 100.0, "file": lib("riser-cc0-synth"), "vol": 0.2, "why": "into the 1999 pill"},
                                               {"t": 100.0, "file": lib("impact-cc0-bass"), "vol": 0.3, "why": "the 1999 pill"}]})
r, out = run(SDN.check, SLUG)
wl = next((x for x in out.splitlines() if "inside a REAL CLIP" in x), "")
rs = SDN.cue_start({"t": 100.0, "file": lib("riser-cc0-synth")})
ok(wl.startswith("  WARN: 2 sound(s) inside a REAL CLIP") and "28.00s" in wl and "26.00s" not in wl and "60.00s" not in wl
   and f"100.00s {lib('riser-cc0-synth')} (builds up from {rs:.2f}s)" in wl and rs < 98.95,
   "check WARNs on the pop over clip c2's voice (28.00 s) and on a riser into the 1999 pill that builds up over clip c3 "
   f"(from {rs:.2f} s), not on the whoosh into clip c2's first frame (26.00 s) nor a riser over narration only (60.00 s)", out)
r, out = run(SDN.gaps, SLUG, sfx=True)
ok("the clip's own picture" not in out and re.search(r"^\s*89\.00s\s+cut\s+REAL CLIP c3", out, re.M),
   "gaps: the cover's cut inside clip c1 is no silent gap to fill; clip c3's first frame (89.00 s) is", out)

# ------------------------------------------------------------------ 10. every other project: unchanged
print("10. projects without a hook doc's edit.json: unchanged")
LF = "lf-plain"
w(SDN.P(LF, "words.json"), {"words": [{"w": f"x{i}", "s": 0.3 + 0.5 * i, "e": 0.6 + 0.5 * i} for i in range(20)]})
w(SDN.P(LF, "plan.json"), {"shots": [{"id": 1, "start": 0.0, "kind": "video", "must_show": "a ship"},
                                     {"id": 2, "start": 4.0, "kind": "video", "must_show": "a port"}]})
ok(SDN._words(LF) == SDN._raw_words(LF) and SDN.items(LF)[2] == "long-form", "a long-form project: its words and timeline as before")
ok(getattr(SDN, "_speech_words", None) is not None and SDN._speech_words(LF) == SDN._words(LF) and SDN._hd_clip_spans(LF) == [],
   "...no clip voices, no clip windows")
OT = "ed-other"
w(SDN.P(OT, "edit.json"), {"title": "not a hook doc"})
w(SDN.P(OT, "words.json"), {"words": [{"w": "a", "s": 1.0, "e": 1.2}]})
ok(SDN._words(OT) == SDN._raw_words(OT) and SDN.items(OT)[2] == "unknown" and SDN._hookdoc(OT) is None,
   "an edit.json with no \"edit\" list is no hook doc")
ST = "hd-stale"                                                    # a hook doc try, then the request went to a long-form style
make(ST)
w(SDN.P(ST, "plan.json"), {"shots": [{"id": 1, "start": 0.0, "kind": "video", "must_show": "a ship"},
                                     {"id": 2, "start": 4.0, "kind": "video", "must_show": "a port"}]})
now = time.time()
os.utime(SDN.P(ST, "edit.json"), (now - 3600, now - 3600))         # the old try's edit.json: an hour older than the plan
ok(SDN._hookdoc(ST) is None and SDN.items(ST)[2] == "long-form" and SDN._words(ST) == SDN._raw_words(ST) and SDN._hd_clip_spans(ST) == [],
   "an old hook doc edit.json beside a NEWER long-form plan.json: the plan made the render (engine long-form, its words as they are)")
os.utime(SDN.P(ST, "plan.json"), (now - 7200, now - 7200))         # a plan.json OLDER than the edit.json (a planner run first)
ok(SDN._hookdoc(ST) is not None and SDN.items(ST)[2] == "hookdoc" and [(x["s"], x["e"]) for x in SDN._words(ST)] == got,
   "...a plan.json OLDER than the edit.json: still the hook doc (the edit.json is what was built last)")
ok(SDN._hookdoc("pod:c1") is None, "a podcast clip slug is never a hook doc")
ok(SDN.ranges_for("long", 555.0, "hookdoc") == 3, "a 9-min hook doc still gets 3 range designers (the member's video)")

shutil.rmtree(TMP, ignore_errors=True)
print(f"ALL OK ({N[0]} checks)")
