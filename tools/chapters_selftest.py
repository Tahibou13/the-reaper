"""studio.chapters selftest: synthetic voice-overs, no project files, no network.  python tools/chapters_selftest.py"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from studio import chapters as C

ok = bad = 0


def check(name, cond):
    global ok, bad
    ok, bad = ok + bool(cond), bad + (not cond)
    print(("ok   " if cond else "FAIL ") + name)


def voice(sents, gap=0.4, wps=2.5):
    """[(sentence)] -> words with times, sentences back to back"""
    out, t = [], 0.3
    for s in sents:
        for w in s.split():
            out.append({"w": w, "s": round(t, 2), "e": round(t + 0.3, 2)}); t += 1 / wps
        t += gap
    return out


# 1. a list video: "Number 4." opens the section; "Trailer 2" later in a sentence is NOT chapter 2; "At four" is not chapter 4
filler = "This is a sentence that fills some time in the video for the test only."
S = (["Seven things cops let you do.", filler, filler] + ["Number 3. Disguises work.", filler, filler, filler, "Confirmed in Trailer 2 it seems.", filler]
     + ["Number 2. Hiding in bushes.", filler, "At one point it fails.", filler, filler, filler]
     + ["Number 1. Helicopters everywhere now.", filler, filler, filler, filler, "Tell me below."])
W = voice(S)
dur = W[-1]["e"] + 0.5
starts = {s: next(w["s"] for w in W if w["w"] == "Number" and W[W.index(w) + 1]["w"] == s) for s in ("3.", "2.", "1.")}
rows = [(0, "Intro", ""), (12, "3 - Disguise", ""), (40, "2 - Hiding", ""), (60, "1 - Helicopters", "")]
ch = C.place(rows, W, dur, None)
check("list: 4 chapters", len(ch) == 4)
check("list: chapter 3 on 'Number 3.'", abs(ch[1][0] - starts["3."]) < 0.01)
check("list: chapter 2 on 'Number 2.' (not 'Trailer 2')", abs(ch[2][0] - starts["2."]) < 0.01)
check("list: chapter 1 on 'Number 1.' (not 'At one point')", abs(ch[3][0] - starts["1."]) < 0.01)
check("first chapter at 0:00", ch[0][0] == 0)

# 2. guesses that drift: the script says 1:00, the voice says it at ~1:10 - the name's words win
S2 = [filler] * 20 + ["The engine story begins here.", filler] + [filler] * 20 + ["Finally the verdict comes in.", filler] + [filler] * 8
W2 = voice(S2)
d2 = W2[-1]["e"] + 0.5
real = [w["s"] for i, w in enumerate(W2) if w["w"] == "The" and W2[i + 1]["w"] == "engine"][0]
fin = [w["s"] for w in W2 if w["w"] == "Finally"][0]
ch2 = C.place([(0, "Start", ""), (real - 12, "The engine story", ""), (fin + 10, "The verdict", "")], W2, d2, None)
check("drift: engine chapter on its sentence", len(ch2) == 3 and abs(ch2[1][0] - real) < 0.01)
check("drift: verdict chapter on its sentence", len(ch2) == 3 and abs(ch2[2][0] - fin) < 0.01)

# 3. YouTube rules: every chapter >= 10 s; times formatted
ch3 = C.place([(0, "A", ""), (2, "B", ""), (4, "C", ""), (30, "D", "")], W2, d2, None)
check("min length: no chapter under 10 s", all(b[0] - a[0] >= 10 for a, b in zip(ch3, ch3[1:])))
check("fmt m:ss", C.fmt(117.5) == "1:57" and C.fmt(5) == "0:05")
check("fmt h:mm:ss", C.fmt(3725) == "1:02:05")

# 4. reading a script
md = """# T
LENGTH: 14 min, 2500 words
## SCRIPT
Hello.
## BEATS
0:00 | Cold open | x | y
1:12 | The rules | x | y
## DESCRIPTION
Some hook line.

0:00 The last update
1:53 Claim 1: New evidence?
2:39 Claim 2: Something

#tag
## TAGS
a, b"""
r = C.from_script(md)
check("script: DESCRIPTION chapters first", r == [(0, "The last update"), (113, "Claim 1: New evidence?"), (159, "Claim 2: Something")])
check("script: LENGTH read", C.script_length(md) == 840)
check("script: BEATS when no DESCRIPTION chapters", C.from_script(md.split("## DESCRIPTION")[0]) == [(0, "Cold open"), (72, "The rules")])

# 5. the description's chapter block is replaced in place, the rest kept
d = "Hook.\n\n0:00 Old\n1:53 Old two\n2:39 Old three\n\nSources: x\n#tag"
nd = C.into_description(d, "0:00 New\n1:57 New two\n2:48 New three")
check("description: block replaced", "1:57 New two" in nd and "Old" not in nd and nd.startswith("Hook.") and nd.endswith("#tag"))
nd2 = C.into_description("Hook line.\n\nMore text.", "0:00 A\n1:00 B\n2:00 C")
check("description: block added after the first paragraph", nd2.startswith("Hook line.\n\n0:00 A") and "More text." in nd2)

# 6. (2026-11-15, report mwdw5pzs) 3D Doc, stickman and 3D long-form write words.json as a plain list [{w, s, e}]: build() crashed
#    ("'list' object has no attribute 'get'") - python -m studio.chapters <slug> --titles <file> stopped there, and Autopilot kept the
#    script's times. Projects in a temp folder; the "rendered video" is an empty out/video.mp4 whose length the probe (faked) gives
import contextlib, io, json, re, shutil, tempfile                              # noqa: E402
from studio import premiere as PR                                             # noqa: E402
from app import reqtool as R                                                  # noqa: E402
TMP = tempfile.mkdtemp(prefix="chapters_selftest_")
C.PROJ = PR.PROJ = R.PROJ = os.path.join(TMP, "projects")
PR.probe = lambda v: {"dur": dur} if v and os.path.exists(v) else None
DESC = ("# A list video\n## SCRIPT\n" + " ".join(S) + "\n## DESCRIPTION\nHook line.\n\n0:00 Intro\n0:12 3 - Disguise\n0:40 2 - Hiding\n"
        "1:00 1 - Helicopters\n\n#tag\n")


def project(slug, words, video, script="script.md", text=DESC):
    pd = os.path.join(C.PROJ, slug)
    os.makedirs(os.path.join(pd, "out"), exist_ok=True)
    json.dump(words, open(os.path.join(pd, "words.json"), "w", encoding="utf-8"))
    open(os.path.join(pd, script), "w", encoding="utf-8").write(text)
    if video:
        open(os.path.join(pd, "out", "video.mp4"), "wb").close()
    return pd


def built(slug):
    try:
        return C.build(slug)
    except Exception as e:                                                    # (the old code: AttributeError)
        return {"chapters": [], "text": "", "why": f"{type(e).__name__}: {e}"}


project("ch-dict", {"audio": "voice.mp3", "words": W}, True)
project("ch-list", W, True)
project("ch-list-norender", W, False)
want = [round(c[0], 2) for c in ch]
rd, rl, rn = built("ch-dict"), built("ch-list"), built("ch-list-norender")
check("a dict words.json {'words': [...]}: chapters as before", [round(c[0], 2) for c in rd["chapters"]] == want and rd["text"].startswith("0:00 Intro"))
check("a list words.json [{w, s, e}] (3D Doc / stickman / 3D long-form), video rendered: the same chapters "
      f"({rl['why'] or len(rl['chapters'])})", [round(c[0], 2) for c in rl["chapters"]] == want and rl["text"] == rd["text"])
check(f"...and before the render (no video: the length from the words) ({rn['why'] or len(rn['chapters'])})",
      [round(c[0], 2) for c in rn["chapters"]] == want)
buf = io.StringIO()
try:
    with contextlib.redirect_stdout(buf):
        rc = C.main(["ch-list-norender", "--print"])
except Exception as e:                                                        # noqa: BLE001
    rc = f"{type(e).__name__}: {e}"
check(f"--print on a list words.json before the render: the chapters, exit 0 ({rc})", rc == 0 and "0:00 Intro" in buf.getvalue()
      and "1 - Helicopters" in buf.getvalue() and not os.path.exists(os.path.join(C.PROJ, "ch-list-norender", "out", "CHAPTERS.txt")))
# the 3D Doc desk's done (app.doc3d_req done = reqtool). (2026-11-15 review) A real 3D Doc script.txt is the narration only:
# studio.doc3d voice speaks every line that does not start with '#', so it never holds DESCRIPTION or BEATS chapter lines. done
# delivers, makes no chapters file and prints how to make them; a titles file (what Claude writes when a member asks "make the
# chapters of my video") makes them
NARR = "# SOURCES: made-up placeholders for this test\n" + "\n\n".join(S) + "\n"
pd = project("ch-doc3d", W, True, script="script.txt", text=NARR)
json.dump({"id": "x1", "slug": "ch-doc3d", "title": "t", "created": 1.0, "kind": "doc3d", "status": "running", "stage": "render",
           "options": {}, "files": [], "stages": {k: {"label": k, "status": "pending", "pct": 0, "detail": ""} for k in ("request", "render")}},
          open(os.path.join(pd, "job.json"), "w", encoding="utf-8"))
buf = io.StringIO()
try:
    with contextlib.redirect_stdout(buf):
        R.main("doc3d", ["done", "ch-doc3d"], lambda j: "", "app.doc3d_req")
except (Exception, SystemExit) as e:                                          # noqa: BLE001
    print(f"  (done: {type(e).__name__}: {e})")
chp = os.path.join(pd, "out", "CHAPTERS.txt")
done_file = os.path.exists(chp)
check(f"app.doc3d_req done, a 3D Doc whose script.txt is the narration only: delivered, no chapters file, and it says how to make "
      f"them (a titles file) ({buf.getvalue().strip()[-120:]!r})",
      json.load(open(os.path.join(pd, "job.json"), encoding="utf-8"))["status"] == "done" and not done_file and "--titles" in buf.getvalue())
tf = os.path.join(TMP, "titles.txt")
NAMES = ["Intro", "3 - Disguise", "2 - Hiding", "1 - Helicopters"]
open(tf, "w", encoding="utf-8").write("Intro\n3 - Disguise | Number 3. Disguises work.\n2 - Hiding | Number 2. Hiding in bushes.\n"
                                     "1 - Helicopters | Number 1. Helicopters everywhere now.\n")
buf = io.StringIO()
try:
    with contextlib.redirect_stdout(buf):
        rc = C.main(["ch-doc3d", "--titles", tf])
except Exception as e:                                                        # noqa: BLE001
    rc = f"{type(e).__name__}: {e}"
got = open(chp, encoding="utf-8").read() if os.path.exists(chp) else ""
check(f"...and a titles file makes them on the voice's own times: python -m studio.chapters <slug> --titles <file> ({rc}, {got!r})",
      rc == 0 and got == "".join(f"{C.fmt(t)} {n}\n" for t, n in zip(want, NAMES)))
# What's new says only what a 3D Doc video really gets (2026-11-15 review: it promised "My videos > Copy chapters" and a chapters
# file next to the video). The page draws Copy chapters only under a video with no desk kind: a 3D Doc, stickman or 3D video is
# drawn in the grid of the desk's videos, which has no such button; and done made no file above
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
wn = json.load(open(os.path.join(ROOT, "library", "whatsnew.json"), encoding="utf-8"))
ent = next((e for e in wn if isinstance(e, dict) and e.get("id") == "2026-11-15-chapters-3d-models-french-voice"), {})
txt = " ".join([ent.get("title", "")] + list(ent.get("items") or []) + [ent.get("try", "")])
page = open(os.path.join(ROOT, "app", "static", "index.html"), encoding="utf-8").read()
grid = next((l for l in page.splitlines() if 'class="vgrid"' in l and "j.videos.map" in l), "")
check(f"What's new promises only what a 3D Doc video gets: no Copy chapters button (the grid of desk videos has one: {'chBtn(' in grid}), "
      f"no chapters file made by itself (done made one: {done_file}), and the way that works: ask Claude to make the chapters",
      bool(ent) and ("chBtn(" in grid or "Copy chapters" not in txt) and (done_file or not re.search(r"chapters file|CHAPTERS\.txt", txt, re.I))
      and "make the chapters of my video" in txt)
shutil.rmtree(TMP, ignore_errors=True)

print(f"\n{ok} ok, {bad} failed")
sys.exit(1 if bad else 0)
