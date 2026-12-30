"""Thumbnail self-test (studio/thumbnail.py + app/thumbnail_api.py): the Arena prompt, yt, frame, sheet and the page's API - with NO network
call (every socket connect / name lookup raises) and nothing written outside a temp folder and its own scratch projects (removed at the end).

  .venv\\Scripts\\python.exe tools\\thumbnail_selftest.py     -> "ALL OK (N checks)" or the first failed check
  TT_KEEP=1 ... keep the made pictures (the folder is printed: LOOK at the frame thumbnails);  TT_ALL=1 ... report every failed check

1. prompt: from an Autopilot kit (a fake run in a temp YTA_AUTOPILOT_DIR), a Script Reaper script (a scratch script_lab/scripts/<sid>),
   a project's script.md in the OLD THUMBNAIL layouts (saved scripts keep working), a bare description; the title and hook stay inside
   their quotes, 16:9 comes first, the no faces / no logos line is there, a double quote in a kit cannot break the quoted text; warm
   against cold in every prompt; a THUMBNAIL line with a missing part; title words guessed from video titles; the guide's worked
   example = what the code builds; the Script Reaper / Autopilot instructions ask for the 4 parts.
2. yt: 2:1 / 10:7 (trimmed: the far edges go, never stretched - a circle stays round), square / 3:1 (whole on a blurred copy, the
   title block top left still whole), webp, a transparent png, a huge noisy png -> 1920x1080 JPG under 2 MB, each saying how it
   fitted; refused: not a picture, a GIF, too small, too many pixels.
3. frame: a synthetic video (black, a sharp test pattern, a hard cut, a white flash, a text slide, black) -> auto never picks a black /
   flat / cut / flash / text moment; the title, the bar and the circle stay inside the picture (a long title too); the next candidate
   (auto:2 / pick); a slow cross-dissolve is refused; a video with burned-in captions is zoomed so no caption is on the thumbnail; a
   time outside the video is refused; a real finished project of ours when one is in projects/ (the output goes to the temp folder only).
4. the page's API on a bare Flask app: info, upload (a square picture says so), frame (the member's words in quotes, capped; the next
   candidate), the files list; refused: no video, ../, another drive, a network share, a reference folder, a file outside out/, not a
   picture, too big, a GIF, a vertical Short's frame; the wiring in server.py / the pages (the clips grid too).
5. the What's new entry, the member guide (neutral example, English, the honest notes), CLAUDE.md's section, the console commands."""
import os as _yo, sys as _ys; _ys.path.insert(0, _yo.path.dirname(_yo.path.dirname(_yo.path.abspath(__file__))))  # licence: also when run by path
from yta_license import require as _yta_require; _yta_require()
import io, json, math, os, re, shutil, socket, subprocess, sys, tempfile, time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
TMP = tempfile.mkdtemp(prefix="yta_thumb_selftest_")
os.environ["YTA_AUTOPILOT_DIR"] = os.path.join(TMP, "autopilot")      # before studio.autopilot is imported: its runs live here


def _no_net(*a, **k):
    raise RuntimeError("a network call in the thumbnail selftest")


socket.socket.connect = _no_net                                        # nothing here may reach the internet (Arena, Google, YouTube)
socket.socket.connect_ex = _no_net
socket.create_connection = _no_net
socket.getaddrinfo = _no_net

from PIL import Image, ImageDraw, ImageFont                            # noqa: E402
from studio import thumbnail as TH                                     # noqa: E402

N, FAILED = [0], []
KEEP_GOING = os.environ.get("TT_ALL") == "1"
PROJ = TH.PROJ
PID = os.getpid()
SLUG, VSLUG = f"_thumbtest_{PID}", f"_thumbtest_{PID}_v"
SID = f"_thumbtest_{PID}_sid"
RID = f"thumbtest{PID}"
MADE_PROJ = not os.path.isdir(PROJ)
MADE_LAB = not os.path.isdir(TH.LAB)


def ok(cond, what):
    N[0] += 1
    if not cond:
        if KEEP_GOING:
            FAILED.append(what); print(f"  FAIL {what}"); return False
        cleanup()
        raise SystemExit(f"FAILED: {what}")
    print(f"  ok  {what}")
    return True


def cleanup():
    for s in (SLUG, VSLUG):
        shutil.rmtree(os.path.join(PROJ, s), ignore_errors=True)
    shutil.rmtree(os.path.join(TH.LAB, "scripts", SID), ignore_errors=True)
    if MADE_LAB:
        shutil.rmtree(TH.LAB, ignore_errors=True)
    if MADE_PROJ and os.path.isdir(PROJ) and not os.listdir(PROJ):
        os.rmdir(PROJ)
    if os.environ.get("TT_KEEP") != "1":
        shutil.rmtree(TMP, ignore_errors=True)


import atexit                                                          # noqa: E402
atexit.register(cleanup)                                               # also after a crash: no scratch project / script stays behind


def ff(*args):
    r = subprocess.run(["ffmpeg", "-v", "error", "-y", *args], capture_output=True, text=True, errors="replace")
    if r.returncode:
        raise SystemExit(f"ffmpeg failed: {r.stderr[-400:]}")


def inside(box, w=TH.W, h=TH.H):
    return box is not None and 0 <= box[0] < box[2] <= w and 0 <= box[1] < box[3] <= h


def quoted(prompt):
    return re.findall(r'"([^"]*)"', prompt)


def pic(path):
    im = Image.open(path)
    return im.format, im.size, os.path.getsize(path)


# ------------------------------------------------------------------ 1. the prompt
print("1. the Arena prompt")
os.makedirs(os.path.join(TMP, "autopilot", "runs"), exist_ok=True)
KIT_LINE = '"LOST CITY" | buried for nine centuries | stone towers swallowed by jungle at dawn, mist between the roots | circle: the carved doorway'
json.dump({"id": RID, "stage": "ready", "kit": {"title": "The City the Jungle Ate", "thumbnail": KIT_LINE}, "idea": {"subject": "a lost jungle city"}},
          open(os.path.join(TMP, "autopilot", "runs", RID + ".json"), "w", encoding="utf-8"))
k = TH.make_prompt(RID)
p = k["prompt"]
ok(k["source"]["kind"] == "run" and k["title"] == "LOST CITY" and k["hook"] == "BURIED FOR NINE CENTURIES" and k["circle"] == "the carved doorway",
   f"from an Autopilot kit: title, hook, circle from its thumbnail idea ({k['title']} / {k['hook']})")
ok(p.startswith("16:9 YouTube documentary thumbnail") and quoted(p) == ["LOST CITY", "BURIED FOR NINE CENTURIES"],
   "16:9 first; the title and the hook are the only quoted text, exactly as the kit wrote them (in capitals)")
ok(p.endswith(TH.NO_EXTRA) and "No people's faces, no logos, no watermark, no other text." in p, "the no faces / no logos / no watermark line closes it")
ok("Stone towers swallowed by jungle at dawn" in p and "One thin red circle around the carved doorway." in p and TH.LIGHT in p,
   "the scene, the red circle and ONE warm light against cold colours (the scene had no warm light of its own)")
ok(TH.main(["prompt", RID]) == 0 and open(os.path.join(TMP, "autopilot", "runs", RID + ".thumbnail.txt"), encoding="utf-8").read().strip() == p,
   "console: prompt <run id> prints it and saves it next to the run")

os.makedirs(os.path.join(TH.LAB, "scripts", SID), exist_ok=True)
NEW_LINE = '"THE LAST SHAFT" | nobody came back up | an abandoned gold mine shaft at dusk, one warm lantern glow inside | circle: the cracked beam'
open(os.path.join(TH.LAB, "scripts", SID, "script.md"), "w", encoding="utf-8").write(
    f"# The Mine Nobody Left\nTITLES: a | b | c\nTHUMBNAIL: {NEW_LINE}\nLENGTH: 10 min, 1500 words\n## SCRIPT\nWords.\n")
k = TH.make_prompt(SID)
ok(k["source"]["kind"] == "script" and quoted(k["prompt"]) == ["THE LAST SHAFT", "NOBODY CAME BACK UP"] and "One warm orange" not in k["prompt"]
   and TH.COLD_ONLY in k["prompt"], "from a Script Reaper script (the new THUMBNAIL layout); a scene with its own warm light gets no second "
   "one - only the cold, dark colours around it")
ok(TH.main(["prompt", SID]) == 0 and os.path.isfile(os.path.join(TH.LAB, "scripts", SID, "thumbnail_prompt.txt")),
   "console: prompt <script id> saves script_lab/scripts/<sid>/thumbnail_prompt.txt")

os.makedirs(os.path.join(PROJ, SLUG, "out"), exist_ok=True)
json.dump({"title": "Gone in 37 seconds", "status": "done", "video": f"{SLUG}/out/video.mp4"},
          open(os.path.join(PROJ, SLUG, "job.json"), "w", encoding="utf-8"))
open(os.path.join(PROJ, SLUG, "script.md"), "w", encoding="utf-8").write(
    '# Gone in 37 seconds\nTITLES: x | y\nTHUMBNAIL: "GONE IN 37s" + a burning airship over a field\n## SCRIPT\nWords.\n')
k = TH.make_prompt(SLUG)
ok(k["source"]["kind"] == "project" and quoted(k["prompt"]) == ["GONE IN 37s"] and "A burning airship over a field." in k["prompt"]
   and "yellow box" not in k["prompt"] and any("no hook" in n for n in k["notes"]) and TH.COLD_ONLY in k["prompt"],
   "an OLD saved script (\"TEXT\" + image): title kept as written (37s), no yellow box without a hook - and the note says so; the "
   "burning airship still gets its cold, dark colours (warm against cold, always)")
for scene, want in [("a burning airship over a field at night", ""), ("a neon sign in an empty street", TH.LIGHT),
                    ("a stone bridge over a dry canyon", TH.LIGHT), ("a lantern glow inside a mine", TH.COLD_ONLY)]:
    pr = TH.build_prompt("X Y", "", scene)
    ok((want in pr if want else TH.LIGHT not in pr and TH.COLD_ONLY not in pr), f"the light sentence for \"{scene}\": {want[:32] or 'none (warm + cold already)'}")
for line, want in [("DEEP SHAFT - A mine cart tipped over on rusted rails, dust in the air, red circle on the broken rail",
                    {"title": "DEEP SHAFT", "circle": "the broken rail", "scene": "A mine cart tipped over on rusted rails, dust in the air"}),
                   ("142 MILLION - a player head down on the left, a big price tag in the middle", {"title": "142 MILLION"}),
                   ("text: LOST CITY | hook: buried for ages | scene: stone towers | light: a golden sunrise",
                    {"title": "LOST CITY", "hook": "buried for ages", "scene": "stone towers, a golden sunrise"}),
                   ('"LOST CITY" | stone towers swallowed by jungle at dawn | circle: the carved doorway',
                    {"title": "LOST CITY", "hook": "", "scene": "stone towers swallowed by jungle at dawn", "circle": "the carved doorway"}),
                   ("SUNK IN 9 MINUTES | a quarry lake swallowing a dump truck at night", {"title": "SUNK IN 9 MINUTES", "hook": "",
                                                                                           "scene": "a quarry lake swallowing a dump truck at night"}),
                   ('"LOST CITY" | buried for nine centuries | circle: the carved doorway',
                    {"title": "LOST CITY", "hook": "buried for nine centuries", "scene": "", "circle": "the carved doorway"}),
                   ('"LOST CITY" | buried for nine centuries | stone towers in the jungle',
                    {"title": "LOST CITY", "hook": "buried for nine centuries", "scene": "stone towers in the jungle"})]:
    got = TH.parse_line(line)
    ok(all(got[a] == b for a, b in want.items()), f"old / labelled layouts still read: {line[:44]}... -> {[got[a] for a in want]}")
for t, want in [("My first documentary about lost cities", "LOST CITIES"), ("D.B. Cooper, 24 November 1971", "D.B. COOPER"),
                ("Why Nobody Can Find the Lost City of Z", "LOST CITY OF Z"), ("Pompeii: The Day the Sky Fell", "POMPEII"),
                ("How I Made $10,000 in 30 Days", "$10,000 IN 30 DAYS"), ("1971: The Hijacking", "HIJACKING"),
                ("The Truth About Area 51", "AREA 51"), ("Chernobyl 1986", "CHERNOBYL")]:
    got = TH.caps(TH.short_title(t))
    ok(got == want, f"title words guessed from a video title: {t!r} -> {got!r}")
k = TH.make_prompt("a volcano erupting over a mountain village at night")
ok(k["source"]["kind"] == "text" and k["derived"] and quoted(k["prompt"]) == [k["title"]] and 1 <= len(k["title"].split()) <= 3
   and k["prompt"].startswith("16:9") and k["prompt"].endswith(TH.NO_EXTRA), f"a bare description: title words taken from it ({k['title']})")
k = TH.make_prompt("anything", title='THE "REAL" END', hook="it was 'never' found", scene="a desert watchtower in a sandstorm")
ok(len(quoted(k["prompt"])) == 2 and quoted(k["prompt"])[0] == "THE 'REAL' END", "a double quote inside the title cannot break the quoted text")
GUIDE = open(os.path.join(ROOT, "library", "guides", "thumbnails.md"), encoding="utf-8").read()
blocks = re.findall(r"```\n(.*?)\n```", GUIDE, re.S)
ex_line = blocks[0].split("THUMBNAIL:", 1)[1].strip()
ok(" ".join(blocks[2].split()) == TH.make_prompt(ex_line)["prompt"], "the guide's worked example is exactly what the code builds")
from studio import scripter as SC                                     # noqa: E402
fmt_line = next(l for l in SC.SCRIPT_FORMAT.splitlines() if l.startswith("THUMBNAIL:"))
ok(all(w in fmt_line for w in ("2-3 WORD", "4-5 word hook", "ONE subject", "warm light", "circle:")) and "no people's faces" in fmt_line,
   "the Script Reaper asks for the 4 parts (title, hook, the one subject + one warm light, the detail to circle)")
src = open(os.path.join(ROOT, "studio", "autopilot.py"), encoding="utf-8").read()
ok('THUMBNAIL = \\"2-3 WORDS\\" | a 4-5 word hook' in src and "circle: the detail" in src, "the Autopilot kit rules ask for the same 4 parts")

# ------------------------------------------------------------------ 2. yt
print("2. yt: any picture -> 1920x1080 JPG under 2 MB")
import numpy as np                                                     # noqa: E402
GREEN, BLUE, RED, WHITE, BG = (0, 220, 0), (0, 60, 255), (230, 0, 0), (255, 255, 255), (20, 30, 60)


def blob(path, rgb, tol=60):
    """the box (x0, y0, x1, y1) of the pixels close to rgb in a picture, or None"""
    a_ = np.asarray(Image.open(path).convert("RGB")).astype(int)
    ys, xs = np.nonzero(np.abs(a_ - np.array(rgb)).sum(axis=2) < tol)
    return (int(xs.min()), int(ys.min()), int(xs.max()) + 1, int(ys.max()) + 1) if len(xs) else None


def band(px, rgb):
    """True when most of a row / column of pixels is that colour"""
    return float((np.abs(px.astype(int) - np.array(rgb)).sum(axis=-1) < 90).mean()) > 0.5


cases = {}
im = Image.new("RGB", (2000, 1000), BG); d = ImageDraw.Draw(im)              # 2:1 = 11 % too wide: trimmed, more off the right
d.rectangle([0, 0, 49, 999], fill=GREEN); d.rectangle([1880, 0, 1999, 999], fill=GREEN); d.ellipse([800, 300, 1200, 700], fill=RED)
im.save(os.path.join(TMP, "wide.jpg"), quality=95); cases["wide.jpg"] = ("trim", "width", "a 2:1 picture (its sides trimmed)")
im = Image.new("RGB", (1000, 700), BG); d = ImageDraw.Draw(im)               # 10:7 = 20 % too tall: trimmed, more off the bottom
d.rectangle([0, 0, 999, 24], fill=BLUE); d.rectangle([0, 610, 999, 699], fill=BLUE); d.ellipse([380, 230, 620, 470], fill=RED)
im.save(os.path.join(TMP, "tall.png")); cases["tall.png"] = ("trim", "height", "a 10:7 picture (top and bottom trimmed)")
im = Image.new("RGB", (1024, 1024), BG); d = ImageDraw.Draw(im)              # square, the title top left as the prompt asks: 44 % too tall
d.rectangle([40, 40, 420, 140], fill=WHITE); d.ellipse([312, 412, 712, 812], fill=RED)
im.save(os.path.join(TMP, "square.png")); cases["square.png"] = ("blur", "height", "a square Arena picture (whole, on a blurred copy)")
im = Image.new("RGB", (3000, 1000), BG); ImageDraw.Draw(im).ellipse([1300, 300, 1700, 700], fill=RED)
im.save(os.path.join(TMP, "verywide.jpg"), quality=95); cases["verywide.jpg"] = ("blur", "width", "a 3:1 picture (whole, on a blurred copy)")
Image.new("RGB", (1360, 768), (200, 120, 40)).save(os.path.join(TMP, "arena.webp"))
cases["arena.webp"] = ("crop", "height", "an Arena webp (1360x768, 0.4 % off 16:9: cropped, nothing to say)")
im = Image.new("RGBA", (1600, 900), (0, 0, 0, 0)); ImageDraw.Draw(im).ellipse([600, 300, 1000, 600], fill=(255, 255, 255, 255))
im.save(os.path.join(TMP, "transparent.png")); cases["transparent.png"] = ("none", "", "a transparent png (on black)")
rng = np.random.default_rng(7)
Image.fromarray(rng.integers(0, 256, (1080, 1920, 3), dtype=np.uint8).repeat(2, 0).repeat(2, 1)).save(os.path.join(TMP, "huge_noise.png"))
cases["huge_noise.png"] = ("none", "", "a huge noisy png (3840x2160 of pure noise)")
for name, (mode, axis, what) in cases.items():
    out, rep = os.path.join(TMP, "yt", name + "_yt.jpg"), {}
    o, n, q = TH.to_youtube(os.path.join(TMP, name), out, rep)
    f, size, b = pic(o)
    ok(f == "JPEG" and size == (1920, 1080) and b < TH.MAX_BYTES == 2_000_000 and rep["mode"] == mode and (not axis or rep["axis"] == axis)
       and bool(rep["note"]) == (mode in ("trim", "blur")), f"{what} -> {size[0]}x{size[1]} JPG, {b // 1024} KB (quality {q}), {mode}")
yt = lambda name: os.path.join(TMP, "yt", name + "_yt.jpg")
ratios = {nm: (lambda bx: round((bx[2] - bx[0]) / (bx[3] - bx[1]), 3) if bx else 0)(blob(yt(nm), RED))
          for nm in ("wide.jpg", "tall.png", "square.png", "verywide.jpg")}
ok(all(0.96 <= r_ <= 1.04 for r_ in ratios.values()), f"never stretched: the red circle stays round (width / height {ratios})")
a_ = np.asarray(Image.open(yt("wide.jpg")).convert("RGB"))
ok(not band(a_[:, 5], GREEN) and not band(a_[:, 1914], GREEN), "a 2:1 picture: the far left / right edges were cut away (no green band)")
a_ = np.asarray(Image.open(yt("tall.png")).convert("RGB"))
ok(not band(a_[5, :], BLUE) and not band(a_[1074, :], BLUE), "a 10:7 picture: the far top / bottom edges were cut away (no blue band)")
bx = blob(yt("square.png"), WHITE)
ok(bx and abs((bx[2] - bx[0]) - 381 * 1080 / 1024) < 8 and abs((bx[3] - bx[1]) - 101 * 1080 / 1024) < 8 and bx[1] > 20,
   f"a square picture: the title block at its top left is still whole ({bx})")
side = np.asarray(Image.open(yt("square.png")).convert("RGB"))[540, 0:400].astype(float)
ok(4 < side.mean() < 60 and side[:, 2].mean() > side[:, 0].mean() + 5, "... and its sides are its own blurred, darker copy (navy, not black bars)")
ok(Image.open(os.path.join(TMP, "yt", "transparent.png_yt.jpg")).getpixel((20, 20))[0] < 10, "transparent corners become black, not noise")
ok(TH.to_youtube(os.path.join(TMP, "huge_noise.png"), os.path.join(TMP, "n.jpg"))[2] < 95, "the noisy one needed a lower JPG quality to fit under 2 MB")
open(os.path.join(TMP, "notes.png"), "w").write("this is not a picture")
Image.new("RGB", (800, 450), "red").save(os.path.join(TMP, "anim.gif"))
Image.new("RGB", (200, 100), "red").save(os.path.join(TMP, "tiny.png"))
for name, word in [("notes.png", "not a picture"), ("anim.gif", "GIF"), ("tiny.png", "too small")]:
    try:
        TH.to_youtube(os.path.join(TMP, name), os.path.join(TMP, "x.jpg")); got = "made"
    except TH.ThumbError as e:
        got = str(e)
    ok(word in got, f"refused: {name} ({got[:70]})")
old = TH.MAX_PIXELS
TH.MAX_PIXELS = 1_000_000
try:
    TH.to_youtube(os.path.join(TMP, "arena.webp"), os.path.join(TMP, "x.jpg")); got = "made"
except TH.ThumbError as e:
    got = str(e)
TH.MAX_PIXELS = old
ok("too big" in got, "refused before decoding: more pixels than the limit")
ok(TH.main(["yt", os.path.join(TMP, "arena.webp"), "--slug", SLUG]) == 0 and os.path.isfile(os.path.join(TH.folder(SLUG), "arena_yt.jpg")),
   "console: yt <image> --slug <slug> -> projects/<slug>/out/thumbnail/")

# ------------------------------------------------------------------ 3. frame
print("3. frame: a real frame of the video + the title")
slide = Image.new("RGB", (1280, 720), (52, 56, 66))
d = ImageDraw.Draw(slide)
fnt = ImageFont.truetype(os.path.join(ROOT, "library", "fonts", "Inter.ttf"), 34)
for i in range(9):
    d.text((90, 70 + i * 66), f"Chapter {i + 1}: the archive notes and every page of the old report", font=fnt, fill=(235, 235, 235))
slide.save(os.path.join(TMP, "slide.png"))
VID = os.path.join(PROJ, SLUG, "out", "video.mp4")
SEG = [("black", 2.0), ("test", 6.0), ("bars", 4.0), ("flash", 0.12), ("slide", 3.0), ("test2", 4.0), ("black", 2.0)]
src_args = {"black": ["-f", "lavfi", "-i", "color=black:s=1280x720:r=25:d={d}"], "test": ["-f", "lavfi", "-i", "testsrc2=s=1280x720:r=25:d={d}"],
            "bars": ["-f", "lavfi", "-i", "smptehdbars=s=1280x720:r=25:d={d}"], "flash": ["-f", "lavfi", "-i", "color=white:s=1280x720:r=25:d={d}"],
            "slide": ["-loop", "1", "-framerate", "25", "-t", "{d}", "-i", os.path.join(TMP, "slide.png")],
            "test2": ["-f", "lavfi", "-i", "testsrc2=s=1280x720:r=25:d={d},hue=h=140:s=1.4"]}
args = []
for name, dur in SEG:
    args += [a.replace("{d}", f"{dur:g}") for a in src_args[name]]
fc = "".join(f"[{i}:v]setsar=1,format=yuv420p[s{i}];" for i in range(len(SEG))) + "".join(f"[s{i}]" for i in range(len(SEG))) + \
     f"concat=n={len(SEG)}:v=1:a=0[v]"
ff(*args, "-filter_complex", fc, "-map", "[v]", "-c:v", "libx264", "-preset", "veryfast", "-g", "50", "-pix_fmt", "yuv420p", VID)
edges, t = [], 0.0
for name, dur in SEG:
    edges.append((name, t, t + dur)); t += dur
cuts = [b for _n, _a, b in edges[:-1]]
bad_zone = lambda x: any(n in ("black", "flash", "slide") and a - 0.05 <= x <= b + 0.05 for n, a, b in edges) or any(abs(x - c) < 0.5 for c in cuts)
best, rows, keep = TH.candidates(VID, n=6, samples=24)
why = {r.get("reject", "") for r in rows}
ok(keep == 1.0, "no burned-in captions found in a video without them (the frame is not zoomed)")
ts = ", ".join("%.1fs" % r["t"] for r in best)
ok(best and all(not bad_zone(r["t"]) for r in best), f"auto: {len(best)} candidates, none dark, on a cut / flash or on the text slide ({ts})")
ok(any("dark" in w for w in why) and any("cut" in w for w in why), "the dark moments and the moments next to a cut were seen and refused")
slide_rows = [r for r in rows if edges[4][1] + 0.6 < r["t"] < edges[4][2] - 0.6]
ok(slide_rows and all(r.get("reject") for r in slide_rows), f"the text slide is never a candidate ({[r.get('reject') for r in slide_rows][:2]})")
row, _im = TH._sample(VID, edges[4][1] + 1.5)
ok(row.get("text", 0) >= 3 and "text" in (row.get("reject") or ""), f"a frame full of text is refused by the text check ({row.get('text')} lines)")
r = TH.make_frame(VID, "auto", "Lost City", "Buried for nine centuries", "1100,300,1500,700", out=os.path.join(TMP, "frame_auto.jpg"))
f, size, b = pic(r["path"])
ok(f == "JPEG" and size == (1920, 1080) and b < 2_000_000 and not bad_zone(r["at"]), f"frame auto -> 1920x1080 JPG {b // 1024} KB at {r['at']:.2f} s")
L = r["layout"]
ok(len(L["title"]) == 2 and all(inside(x) for x in L["title"]) and inside(L["bar"]) and inside(L["circle"]) and L["bar"][1] > L["title"][-1][3],
   "the 2 title lines, the yellow bar under them and the red circle are all inside the picture")
ok(os.path.isfile(r["sheet"]) and os.path.dirname(r["sheet"]) == TMP and Image.open(r["sheet"]).size[0] > 1000,
   "auto writes the 6-frame contact sheet next to the thumbnail (candidates.jpg)")
px = Image.open(r["path"]).convert("RGB")
ok(px.getpixel((L["bar"][0] + 6, L["bar"][1] + 4))[0] > 200 and px.getpixel((L["bar"][0] + 6, L["bar"][1] + 4))[2] < 90,
   "the bar is yellow")
r2_ = TH.make_frame(VID, "auto", "Lost City", "", pick=1, out=os.path.join(TMP, "frame_auto2.jpg"))
r3_ = TH.make_frame(VID, "auto:2", "Lost City", "", out=os.path.join(TMP, "frame_auto3.jpg"))
ok(r2_["pick"] == 1 and r2_["count"] >= 2 and abs(r2_["at"] - r["at"]) > 0.4 and r3_["at"] == r2_["at"] and not bad_zone(r2_["at"])
   and r2_["layout"]["bar"] is None, f"another frame (\"Try another frame\" / auto:2): the next candidate ({r2_['at']:.1f} s), no bar without a line")

DIS = os.path.join(TMP, "dissolve.mp4")                                # a slow 1.5 s cross-dissolve at 3.0-4.5 s (the 3D documentaries use them)
ff("-f", "lavfi", "-i", "testsrc2=s=640x360:r=25:d=4.5", "-f", "lavfi", "-i", "smptehdbars=s=640x360:r=25:d=4.5", "-filter_complex",
   "[0:v]format=yuv420p[a];[1:v]format=yuv420p[b];[a][b]xfade=transition=fade:duration=1.5:offset=3[v]", "-map", "[v]",
   "-c:v", "libx264", "-preset", "veryfast", "-pix_fmt", "yuv420p", DIS)
on = {t_: TH._on_cut(DIS, t_) for t_ in (1.5, 3.3, 3.75, 4.2, 6.5)}
ok(on[3.3] and on[3.75] and on[4.2] and not on[1.5] and not on[6.5], f"a moment inside a slow cross-dissolve is refused, steady shots are not ({on})")

CAPV, CAPD = os.path.join(TMP, "captioned.mp4"), os.path.join(TMP, "capframes")   # a video with burned-in captions (a stickman long-form's)
os.makedirs(CAPD, exist_ok=True)
fcap = ImageFont.truetype(os.path.join(ROOT, "library", "fonts", "Inter.ttf"), 30)
PHRASES = ["the rent went up again", "and the old car", "a nicer phone first", "", "then a big decision", "nobody saw it coming",
           "every single month", "", "until the money ran out", "so what changed", "the plan was simple", "one more time"]
yy, xx = np.mgrid[0:540, 0:960]
for i in range(72):                                                    # 12 s at 6 fps: a sharp, colourful moving scene + a caption a second
    t_ = i / 6
    arr = np.stack([(xx * 0.25 + 40 * np.sin(t_)) % 255, (yy * 0.4 + 60) % 255, ((xx + yy) * 0.15 + 90) % 255], -1).astype(np.uint8)
    im = Image.fromarray(arr); d = ImageDraw.Draw(im)
    for k_ in range(6):
        cx = int(120 + 140 * k_ + 30 * math.sin(t_ + k_)); d.ellipse([cx - 50, 160, cx + 50, 260], fill=(250, 200 - 30 * k_, 40 + 30 * k_), outline=(0, 0, 0), width=4)
    d.rectangle([300, 300, 660, 400], fill=(30, 60, 140), outline=(255, 255, 255), width=3)
    txt = PHRASES[int(t_)]
    if txt:
        w_ = d.textlength(txt, font=fcap)
        d.text(((960 - w_) / 2, 482), txt, font=fcap, fill="white", stroke_width=3, stroke_fill="black")
    im.save(os.path.join(CAPD, f"{i:03d}.png"))
ff("-framerate", "6", "-i", os.path.join(CAPD, "%03d.png"), "-r", "25", "-c:v", "libx264", "-preset", "veryfast", "-pix_fmt", "yuv420p", CAPV)
rows_c, _p, keep_c, _d = TH._rows(CAPV, 12)
ok(0.74 <= keep_c <= 0.9, f"burned-in captions found at the bottom (in {sum(1 for x in rows_c if x.get('_cap'))} of {len(rows_c)} frames): "
   f"the frame is zoomed {1 / keep_c:.2f}x from the top")
from studio import gate                                                # noqa: E402
cap_lines = lambda im: len([b_ for b_ in gate._text_lines(np.asarray(im.convert("L").resize((960, 540)))[int(540 * 0.74):])])
rc = TH.make_frame(CAPV, "auto", "Lost City", "", out=os.path.join(TMP, "frame_captioned.jpg"))
ok(rc["keep"] < 1 and cap_lines(TH.grab(CAPV, 0.5, enhance=False)) >= 1 and cap_lines(TH.grab(CAPV, 0.5, enhance=False, keep=rc["keep"])) == 0
   and cap_lines(Image.open(rc["path"])) == 0, "the frame thumbnail of a captioned video carries no cut-off caption (zoomed out of the picture)")
rcx = TH.make_frame(CAPV, "6.5", "Lost City", "", out=os.path.join(TMP, "frame_captioned_t.jpg"))
ok(rcx["keep"] == rc["keep"] and cap_lines(Image.open(rcx["path"])) == 0, "... also for a time given by hand (the caption check runs on 12 frames)")
r2 = TH.make_frame(VID, "4.5", "The extraordinarily long title that never ends here", "and an extremely long yellow line that keeps on going too",
                   out=os.path.join(TMP, "frame_long.jpg"))
ok(all(inside(x) for x in r2["layout"]["title"]) and inside(r2["layout"]["bar"]) and abs(r2["at"] - 4.5) < 0.01,
   "a very long title and line shrink to fit inside the picture (a given time is used as given)")
try:
    TH.make_frame(VID, "99", "X Y", out=os.path.join(TMP, "x.jpg")); got = "made"
except TH.ThumbError as e:
    got = str(e)
ok("outside the video" in got, f"a time outside the video is refused ({got[:60]})")
try:
    os.makedirs(os.path.join(PROJ, SLUG, "ref"), exist_ok=True)
    shutil.copy(VID, os.path.join(PROJ, SLUG, "ref", "theirs.mp4"))
    TH.make_frame(os.path.join(PROJ, SLUG, "ref", "theirs.mp4"), "5", "X Y", out=os.path.join(TMP, "x.jpg")); got = "made"
except TH.ThumbError as e:
    got = str(e)
ok("reference" in got, "a competitor's reference video is refused (own finished videos only)")
ok(TH.main(["frame", SLUG, "auto"]) == 0 and any(x["name"].startswith("frame_") for x in TH.made(SLUG))
   and os.path.isfile(os.path.join(TH.folder(SLUG), "candidates.jpg")), "console: frame <slug> auto -> projects/<slug>/out/thumbnail/ + candidates.jpg")
ok(TH.main(["sheet", SLUG]) == 0 and Image.open(os.path.join(TH.folder(SLUG), "sheet.jpg")).size[0] >= 2 * 360,
   "console: sheet <slug> -> every thumbnail side by side at feed size (candidates / sheet itself left out)")
ok({x["name"] for x in TH.made(SLUG)}.isdisjoint(TH.SKIP), "the contact sheet and the feed sheet are not listed as thumbnails")
REAL = [s for s in ("stick_long_demo_cozy", "test-45s-v2-786a", "dbcooper_1971", "doc3d_clone_morris", "threed_r5_showcase")
        if os.path.isdir(os.path.join(PROJ, s))]
from studio import premiere as PR                                     # noqa: E402
REAL = [s for s in REAL if PR._pick_video(s)][:1]
if not REAL:
    print("  --  no finished project of ours in projects/ here: the real-video check is skipped")
for s in REAL:
    before = set(os.listdir(os.path.join(PROJ, s, "out")))
    t0 = time.time()
    rr = TH.make_frame(s, "auto", out=os.path.join(TMP, f"real_{s}.jpg"), samples=10)
    f, size, b = pic(rr["path"])
    ok(f == "JPEG" and size == (1920, 1080) and b < 2_000_000 and all(inside(x) for x in rr["layout"]["title"]) and rr["title"] == TH.make_prompt(s)["title"],
       f"a real project ({s}): auto frame at {rr['at']:.1f} s, title \"{rr['title']}\" from its kit / title, {b // 1024} KB, {time.time() - t0:.0f} s")
    ok(set(os.listdir(os.path.join(PROJ, s, "out"))) == before, f"nothing was written into {s}'s own folder")
    if s == "stick_long_demo_cozy":                                     # its sentence subtitles sit at y 1000 of 1080
        ok(rr["keep"] < 1 and cap_lines(Image.open(rr["path"])) == 0, f"{s}: its subtitles are zoomed out of the thumbnail ({1 / rr['keep']:.2f}x)")

# ------------------------------------------------------------------ 4. the page's API
print("4. the page's API (bare Flask app)")
from flask import Flask                                                # noqa: E402
from app import thumbnail_api as TA                                    # noqa: E402
fa = Flask("thumb_selftest")
fa.register_blueprint(TA.bp)
cl = fa.test_client()
REL = f"{SLUG}/out/video.mp4"
j = cl.get("/api/thumbnail", query_string={"video": REL}).get_json()
js = open(os.path.join(ROOT, "app", "static", "thumbs.js"), encoding="utf-8").read()
EN = json.load(open(os.path.join(ROOT, "app", "static", "i18n", "en.json"), encoding="utf-8"))   # the page's texts (interface languages)
jt = js + "\n" + "\n".join(v for k, v in EN.items() if k.startswith("thumbs."))           # thumbs.js + its en.json texts (t("thumbs.*"))
ok(j and not j.get("vertical") and j["prompt"].startswith("16:9") and j["prompt"].endswith(TH.NO_EXTRA) and j["arena"] == "https://arena.ai"
   and "steps" not in j and all(x in jt for x in TH.STEPS) and TH.PRIVACY in jt and "log in" in TH.STEPS[0] and "public" in TH.PRIVACY,
   "info: the prompt and Arena's link; the 3 steps and the privacy line are page text of thumbs.js (en.json thumbs.*: the console's words, translated in the interface languages)")
ok(all(f_["url"].startswith(f"/media/{SLUG}/out/thumbnail/") for f_ in j["files"]) and j["files"], "info: the made thumbnails, served from the project")
png = io.BytesIO(); Image.new("RGB", (2688, 1536), (30, 90, 160)).save(png, "PNG")
rv = cl.post("/api/thumbnail/upload", data={"video": REL, "file": (io.BytesIO(png.getvalue()), "image.webp")}, content_type="multipart/form-data")
jj = rv.get_json()
ok(rv.status_code == 200 and jj["file"]["name"].startswith("ai_") and pic(os.path.join(TH.folder(SLUG), jj["file"]["name"]))[1] == (1920, 1080),
   f"upload: the dropped picture -> {jj['file']['name']} (1920x1080) in projects/<slug>/out/thumbnail/")
sq = io.BytesIO(); Image.new("RGB", (1024, 1024), (90, 40, 30)).save(sq, "PNG")
rv = cl.post("/api/thumbnail/upload", data={"video": REL, "file": (io.BytesIO(sq.getvalue()), "square.png")}, content_type="multipart/form-data")
jj = rv.get_json()
ok(rv.status_code == 200 and jj["file"]["fit"] == "blur" and jj["file"]["axis"] == "height" and 't("thumbs.blur_fit")' in js and 't("thumbs.trim_tb")' in js,
   "upload: a square picture says so (fit blur: kept whole on a blurred copy - the page tells the member to send the prompt again)")
for data, name, code, word in [(b"not a picture at all", "x.png", 400, "not a picture"), (b"\0" * (TH.MAX_UPLOAD + 300_000), "big.jpg", 413, "too big")]:
    rv = cl.post("/api/thumbnail/upload", data={"video": REL, "file": (io.BytesIO(data), name)}, content_type="multipart/form-data")
    ok(rv.status_code == code and word in rv.get_json()["error"], f"upload refused: {word} ({rv.status_code})")
gif = io.BytesIO(); Image.new("RGB", (800, 450), "red").save(gif, "GIF")
rv = cl.post("/api/thumbnail/upload", data={"video": REL, "file": (io.BytesIO(gif.getvalue()), "a.gif")}, content_type="multipart/form-data")
ok(rv.status_code == 400 and "GIF" in rv.get_json()["error"], "upload refused: a GIF (JPG, PNG or WEBP only)")
rv = cl.post("/api/thumbnail/upload", data={"video": REL}, content_type="multipart/form-data")
ok(rv.status_code == 400, "upload refused: no file")
shutil.copy(VID, os.path.join(PROJ, SLUG, "video_raw.mp4"))
for v in ["", "../video.mp4", f"../{SLUG}/out/video.mp4", "C:/Windows/video.mp4", "\\\\server\\share\\video.mp4", f"{SLUG}/ref/theirs.mp4",
          f"{SLUG}/video_raw.mp4", f"{SLUG}/out/../../{SLUG}/out/video.mp4", f"{SLUG}/out/nothere.mp4", f"{SLUG}/script.md"]:
    a_ = cl.get("/api/thumbnail", query_string={"video": v}).status_code
    b_ = cl.post("/api/thumbnail/frame", json={"video": v}).status_code
    c_ = cl.post("/api/thumbnail/upload", data={"video": v, "file": (io.BytesIO(png.getvalue()), "p.png")}, content_type="multipart/form-data").status_code
    ok(a_ == b_ == c_ == 400, f"refused everywhere: video={v!r}")
n_before = len(TH.made(SLUG))
rv = cl.post("/api/thumbnail/frame", json={"video": REL})
jj = rv.get_json()
ok(rv.status_code == 200 and jj["file"]["name"].startswith("frame_") and len(jj["files"]) >= n_before and not bad_zone(jj["at"])
   and jj["pick"] == 0 and jj["captions"] is False, f"frame: the auto frame thumbnail ({jj['file']['name']}, at {jj['at']:.1f} s)")
rv = cl.post("/api/thumbnail/frame", json={"video": REL, "title": "Never found", "line": "", "pick": 1})
j2 = rv.get_json()
ok(rv.status_code == 200 and j2["title"] == "NEVER FOUND" and j2["line"] == "" and j2["pick"] == 1 and abs(j2["at"] - jj["at"]) > 0.4,
   "frame: the words in quotes from the member's prompt box go on the picture (not the kit's), \"Try another frame\" = the next candidate")
rv = cl.post("/api/thumbnail/frame", json={"video": REL, "title": "word " * 40 + '"', "line": "x" * 300})
j3 = rv.get_json()
ok(rv.status_code == 200 and len(j3["title"]) <= TA.TITLE_MAX and '"' not in j3["title"] and len(j3["line"]) <= TA.LINE_MAX,
   f"frame: the member's words are capped ({len(j3['title'])} / {len(j3['line'])} characters) and cannot carry a double quote")
os.makedirs(os.path.join(PROJ, VSLUG, "out"), exist_ok=True)
ff("-f", "lavfi", "-i", "testsrc2=s=720x1280:r=25:d=3", "-c:v", "libx264", "-preset", "veryfast", "-pix_fmt", "yuv420p",
   os.path.join(PROJ, VSLUG, "out", "short.mp4"))
jv = cl.get("/api/thumbnail", query_string={"video": f"{VSLUG}/out/short.mp4"}).get_json()
rv = cl.post("/api/thumbnail/frame", json={"video": f"{VSLUG}/out/short.mp4"})
ok(jv.get("vertical") is True and "prompt" not in jv and rv.status_code == 400 and "Short" in rv.get_json()["error"],
   "a vertical Short: no prompt, no frame thumbnail (the Shorts feed shows the video - a cover frame in the YouTube app)")
srv = open(os.path.join(ROOT, "app", "server.py"), encoding="utf-8").read()
idx = open(os.path.join(ROOT, "app", "static", "index.html"), encoding="utf-8").read()
apx = open(os.path.join(ROOT, "app", "static", "autopilot.html"), encoding="utf-8").read()
ok("from app.thumbnail_api import bp" in srv and "register_blueprint(_thumb_bp)" in srv, "server.py registers the blueprint")
grid = next(l for l in idx.splitlines() if '"idx.vids.your_clips"' in l)
ok('src="/static/thumbs.js"' in idx and "ThumbBox.slot(j.video)" in idx and "ThumbBox.slot(v)" in grid and '!["shorts","podcast"].includes(j.kind)' in grid
   and 'ThumbBox.hold($("#dVid"))' in idx, "My videos: the single video card AND the clips grid of every desk request (3D Doc, Stickman, Head Cast "
   "...) have the area (not Shorts / podcast clips); a repaint keeps the live areas")
ok('src="/static/thumbs.js"' in apx and "ThumbBox.slot(r.video)" in apx and 'ThumbBox.hold($("#ready"))' in apx,
   "Autopilot: the ready card has the area; the minute's repaint keeps the box being typed in (ThumbBox.hold)")
ok('tabindex="0"' in js and 'role="button"' in js and "ThumbBox.key(event,this)" in js and "Try another frame" in jt and "d.steps" not in js
   and "replaceWith(ta)" in js, "the page script: the drop zone takes the keyboard (Enter / Space), Try another frame, a repaint never drops the box "
   "being typed in")
ok(all(s_ in jt for s_ in ("/api/thumbnail/upload", "/api/thumbnail/frame", "Open Arena", "Use a frame of my video instead", "noopener"))
   and "arena.ai" not in js, "the page script: Copy, Open Arena (the link comes from the studio), the drop zone, the frame button")

# ------------------------------------------------------------------ 4b. the niche winners first (2026-10-31: a frame + the kit's words looked weak)
print("4b. the niche winners first: winners.jpg, the pattern in the prompt, feed.jpg")
from studio import apthumbs as APT                                     # noqa: E402 - its cache follows YTA_AUTOPILOT_DIR (TMP)
from studio import autopilot as AP                                     # noqa: E402
PAT = {"look": "hyper-real photo, bright and saturated", "subject": "one big white boat bow-on, throwing white spray",
       "light": "vivid deep-blue sea, bright sun", "text": "huge white words with a thick black outline across the top, one word in red",
       "device": "a dashed route line with a \"number\""}
house = TH.build_prompt("LOST CITY", "BURIED FOR NINE CENTURIES", "a stone gate in the jungle", "the gate")
pp = TH.build_prompt("LOST CITY", "BURIED FOR NINE CENTURIES", "a stone gate in the jungle", "the gate", pattern=PAT)
ok(TH.build_prompt("LOST CITY", "BURIED FOR NINE CENTURIES", "a stone gate in the jungle", "the gate", pattern=None) == house
   and TH.build_prompt("LOST CITY", "BURIED FOR NINE CENTURIES", "a stone gate in the jungle", "the gate", pattern={"look": " "}) == house,
   "no pattern (None / empty parts) = the house look, byte for byte")
ok(pp.startswith("16:9 YouTube documentary thumbnail, hyper-real photo") and pp.endswith(TH.NO_EXTRA)
   and re.findall(r'"([^"]*)"', pp) == ["LOST CITY", "BURIED FOR NINE CENTURIES"] and "bow-on" in pp and "deep-blue" in pp
   and "route line" in pp and TH.LIGHT not in pp and "High contrast" not in pp and "red circle" not in pp and "yellow box" in pp,
   "the pattern: the winners' look / framing / light / words / device replace the house look; 16:9 first, ONLY the title and hook "
   "in quotes (a quote in a part becomes '), the no faces line last, the hook keeps its yellow box (the page's frame button finds it)")
pc = TH.build_prompt("LOST CITY", "", "a stone gate", "the gate", pattern={"text": "giant red letters"})
ok("One thin red circle around the gate." in pc and pc.count('"') == 2 and "Giant red letters: \"LOST CITY\"." in pc,
   "a pattern without a device keeps the kit's circle; without a hook no yellow box")
default = TH.make_prompt(SLUG)["prompt"]
saved = TH.save_pattern(SLUG, dict(PAT, scene="a stone gate in the jungle, told their way"))
k = TH.make_prompt(SLUG)
ok(set(saved) == set(PAT) | {"scene"} and k["pattern"] and "told their way" in k["prompt"] and "bow-on" in k["prompt"]
   and TH.load_pattern(SLUG)["device"].count('"') == 0, "pattern.json: saved, read back by the prompt (the scene too), no double quote kept")
TH.save_pattern(SLUG, {"scene": "a new scene only"})
lp = TH.load_pattern(SLUG)
ok(lp["scene"] == "a new scene only" and lp["look"] == PAT["look"], "a new --scene alone keeps the saved pattern")
jp = cl.get("/api/thumbnail", query_string={"video": REL}).get_json()
ok(jp["pattern"] is True and "new scene only" in jp["prompt"], "the page's prompt is the console's (the pattern + the saved scene)")
ok(TH.make_prompt(SLUG, pattern=False)["prompt"] == default and TH.clear_pattern(SLUG) and TH.make_prompt(SLUG)["prompt"] == default
   and TH.load_pattern(SLUG) is None, "pattern=False / --clear = the house look again, exactly as before")
try:
    TH.save_pattern(SLUG, {"look": "  "})
    ok(False, "an empty pattern is refused")
except TH.ThumbError as e:
    ok("at least one" in str(e), "an empty pattern is refused")
WIDS = [f"wintest{i:04d}" for i in range(5)]                          # 11 characters, like a YouTube id
os.makedirs(APT.P("img"), exist_ok=True)
for i, w_ in enumerate(WIDS):
    Image.new("RGB", (480, 270), (40 * i + 20, 120, 220 - 30 * i)).save(APT.P("img", f"{w_}.jpg"), quality=90)
ITEMS = [{"id": w_, "title": f"Gone forever: the lost airship number {i}", "views": 10 ** (6 - i % 3), "xn": 3.0 - i / 2,
          "channel": "Rival"} for i, w_ in enumerate(WIDS)] + [{"id": "notcached01", "title": "not on this PC"}]
_wc = TH.winner_candidates
TH.winner_candidates = lambda slug, short=False: (list(ITEMS), ["My feeds: test"])
try:
    r_ = TH.winners(SLUG, fetch=False)                                 # cached pictures only: never the real YouTube lock / session
    wj = json.load(open(os.path.join(TH.folder(SLUG), "winners.json"), encoding="utf-8"))
    with Image.open(os.path.join(TH.folder(SLUG), "winners.jpg")) as im_:
        wsize = im_.size
    ok(len(r_["items"]) == 5 and [x["n"] for x in r_["items"]] == [f"W{i}" for i in range(1, 6)] and wj["items"][0]["id"] == WIDS[0]
       and wsize == (14 + 4 * (400 + 14), 14 + 2 * (225 + 46 + 14)) and r_["stats"] and r_["stats"]["n"] == 5
       and not any("another niche" in n_ for n_ in r_["notes"]),
       "winners: 5 cached winners (the one not on this PC skipped) on a 4-column winners.jpg, winners.json + measured medians")
    fd_ = os.path.join(TH.folder(SLUG), "feed.jpg")
    with Image.open(fd_) as im_:
        fpic = im_.convert("RGB")
    ok(os.path.isfile(fd_) and fpic.getpixel((14 - 3, 14 + 100))[0] > 200 and fpic.getpixel((14 - 3, 14 + 100))[2] < 120
       and {x["name"] for x in TH.made(SLUG)}.isdisjoint({"winners.jpg", "feed.jpg", "sheet.jpg", "candidates.jpg"}),
       "feed.jpg: made by itself, the newest thumbnail framed in yellow among the winners; winners / feed are never listed as thumbnails")
    t0 = os.path.getmtime(fd_)
    time.sleep(1.1)
    rv = cl.post("/api/thumbnail/upload", data={"video": REL, "file": (io.BytesIO(png.getvalue()), "again.png")}, content_type="multipart/form-data")
    jj = rv.get_json()
    jw = cl.get("/api/thumbnail", query_string={"video": REL}).get_json()
    ok(rv.status_code == 200 and (jj.get("feed") or "").startswith(f"/media/{SLUG}/out/thumbnail/feed.jpg?v=") and os.path.getmtime(fd_) > t0
       and (jw.get("winners") or "").startswith(f"/media/{SLUG}/out/thumbnail/winners.jpg"), "the page: a dropped picture rebuilds feed.jpg "
       "and the answer carries it; GET shows the winners and the feed")
    ok(TH.main(["winners", SLUG, "--cached"]) == 0 and TH.main(["pattern", SLUG, "--look", "bright"]) == 0 and TH.main(["pattern", SLUG]) == 0
       and TH.main(["pattern", SLUG, "--clear"]) == 0 and TH.main(["feed", SLUG]) == 0, "console: winners, pattern (save / show / --clear), feed")
    TH.winner_candidates = lambda slug, short=False: ([dict(x, title="Cheap pasta recipes") for x in ITEMS], ["My feeds: food"])
    r2 = TH.winners(SLUG, fetch=False)
    ok(any("another niche" in n_ for n_ in r2["notes"]), "winners sharing no word with the video's title: a NOTE (their style, never their "
       "subjects; add this niche's channels in My feeds)")
    TH.winner_candidates = lambda slug, short=False: ([], [])
    try:
        TH.winners(SLUG)
        ok(False, "no winners: a plain-words error")
    except TH.ThumbError as e:
        ok("My feeds" in str(e), "no winners on this PC: a plain-words error that says how to get them (My feeds)")
finally:
    TH.winner_candidates = _wc
# the review's fixes (2026-10-31): the picture fetch never walks the list inside the shared YouTube lock, never while footage is sourced
from studio import nichefinder as NF_, aptrack as APTR                 # noqa: E402
import contextlib as _cl                                               # noqa: E402
_fx = (APT.fetch, NF_._lock, APTR.sourcing)
calls, locks = [], []
NF_._lock = lambda *a, **k: (locks.append(1), _cl.nullcontext())[1]   # a fake lock: the real research/.yt.lock is never touched
APTR.sourcing = lambda *a, **k: []
try:
    APT.fetch = lambda vid: calls.append(vid)                          # YouTube's picture server answers nothing
    many = [{"id": f"nopic{i:06d}"} for i in range(30)]
    g_, n_ = TH._thumb_files(many, 8, True)
    ok(len(calls) == TH.FETCH_FAILS and len(locks) == 1 and not g_ and any("did not answer" in x for x in n_),
       f"a picture server that never answers: {len(calls)} tries, then it stops (one lock for the batch, never the whole list)")
    old_ = APT.P("img", f"{WIDS[0]}.jpg")
    os.utime(old_, (time.time() - APT.REFETCH - 99, time.time() - APT.REFETCH - 99))
    calls.clear(); locks.clear()
    g_, n_ = TH._thumb_files([{"id": WIDS[0]}, {"id": WIDS[1]}], 8, True)
    ok(calls == [WIDS[0]] and len(locks) == 1 and len(g_) == 2, "a 30-day-old cached picture is asked again INSIDE the batch lock "
       "(and still used when the server does not answer)")
    APTR.sourcing = lambda *a, **k: [{"what": "Nordhavn is finding its footage"}]
    calls.clear(); locks.clear()
    g_, n_ = TH._thumb_files([{"id": WIDS[0]}, {"id": "nopic999999"}], 8, True)
    ok(not calls and not locks and len(g_) == 1 and any("finding its footage" in x for x in n_),
       "while footage is being sourced: no YouTube read at all, the cached pictures only, and it says so")
    seq = iter([[], [], [{"what": "a link download is running"}]])
    APTR.sourcing = lambda *a, **k: next(seq, [{"what": "x"}])
    calls.clear(); locks.clear()
    g_, n_ = TH._thumb_files([{"id": "nopic000001"}, {"id": "nopic000002"}], 8, True)
    ok(calls == ["nopic000001"] and any("link download" in x for x in n_), "a download that starts while the lock waited stops the "
       "picture reads at the next picture")
finally:
    APT.fetch, NF_._lock, APTR.sourcing = _fx
ok("halsey" in TH._words_of("Why Halsey's Battleships Survived") and not TH._words_of("The Untold Truth of the World, Ever") and
   "word" not in TH._topic(SLUG), "subject words: a possessive is the name, every-niche words never count, the script's narration "
   "is not read (its everyday words matched any niche)")
TH.save_words(SLUG, title="SHORT WORDS", hook="", scene="a scene for the page")
jw2 = cl.get("/api/thumbnail", query_string={"video": REL}).get_json()
ok(jw2["pattern"] is False and '"SHORT WORDS"' in jw2["prompt"] and "yellow box" not in jw2["prompt"] and "scene for the page" in
   jw2["prompt"], "prompt --title / --hook \"\" / --scene are kept: the page shows the console's prompt, and words alone never claim "
   "the winners' pattern")
TH.clear_pattern(SLUG)
pyl = TH.build_prompt("LOST LINER", "SANK IN FOUR MINUTES", "an old liner in yellow sunlight", "", pattern={"text": "two huge "
      "white words, the key word in yellow", "light": "warm yellow sunlight"})
def _words_js(txt):                                                    # thumbs.js words(), the same steps in Python
    m = re.search(r'["“”]([^"“”\n]{1,80})["“”]', txt)
    frm = m.end() if m else 0
    yi = re.search(r"yellow", txt[frm:], re.I)
    l_ = re.search(r'["“”]([^"“”\n]{1,80})["“”]', txt[frm + yi.start():]) if yi else None
    return (m.group(1).strip() if m else "", l_.group(1).strip() if l_ else "")
ok(_words_js(pyl) == ("LOST LINER", "SANK IN FOUR MINUTES") and "txt.slice(from).search(/yellow/i)" in js,
   "a pattern that says yellow before the title: the page's frame button still finds the hook (searched after the title)")
fdp = os.path.join(TH.folder(SLUG), "feed.jpg")
t1 = os.path.getmtime(fdp)
time.sleep(1.1)
ok(TH.main(["frame", f"{SLUG}/out/video.mp4", "auto"]) == 0 and os.path.getmtime(fdp) > t1,
   "frame <slug>/out/<video>.mp4 rebuilds feed.jpg too")
own_ = {"UCownownownownownownown1"}
rk = TH._rank([{"id": "a1234567890", "title": "x", "xn": 1.0, "vph": 900}, {"id": "b1234567890", "title": "y", "xn": 2.5, "vph": 10},
               {"id": "c1234567890", "title": "z", "cid": "UCownownownownownownown1", "xn": 9}, {"id": "d1234567890", "prox": "far", "xn": 9},
               {"id": "e1234567890", "short": True, "xn": 9}], own_)
ok([x["id"] for x in rk] == ["b1234567890", "a1234567890"], "ranking as Autopilot's: x >= 2 first, then views / hour; never own / far / a Short")
ok(TH._VID.search("https://youtu.be/wgr-gCJG1vw").group(1) == "wgr-gCJG1vw" and TH._CID.search("https://www.youtube.com/channel/UC94tG7F8D"
   "kriAiLheXN1yDQ").group(0) == "UC94tG7F8DkriAiLheXN1yDQ" and TH._words_of("Why Yachts Can't Cross Oceans") >= {"yacht", "cross", "ocean"},
   "a source video / channel id from its link; title words, singular")
from studio import nichefeed as NFD                                    # noqa: E402
_sv = (NFD.sections, NFD.feed, AP.topic_words, AP._hide_off_topic, AP.own_cids, AP._other_topics)
hidden = []
NFD.sections = lambda: [{"id": "s1", "name": "boats"}]
NFD.feed = lambda sid: {"items": [{"id": f"boat{i:07d}", "title": f"ocean yacht crossing {i}", "xn": 2.2, "vph": 5} for i in range(5)]
                        + [{"id": "bus00000001", "title": "city bus driver"}]}
AP.topic_words, AP.own_cids, AP._other_topics = (lambda: {"ocean": 3, "yacht": 3}), (lambda st=None: set()), (lambda: [])
AP._hide_off_topic = lambda nfd, sid, it: hidden.append(it["id"])
try:
    a_ = AP.niche_winners(hide=False)
    n_ro = len(hidden)
    b_ = AP.niche_winners()
finally:
    NFD.sections, NFD.feed, AP.topic_words, AP._hide_off_topic, AP.own_cids, AP._other_topics = _sv
ok(n_ro == 0 and hidden == ["bus00000001"] and [x["id"] for x in a_] == [x["id"] for x in b_],
   "Autopilot's niche_winners(hide=False) only reads: the drifted-off item is skipped, never hidden from the feed (the default still hides it)")
langs = {l_: json.load(open(os.path.join(ROOT, "app", "static", "i18n", f"{l_}.json"), encoding="utf-8")) for l_ in ("en", "de", "es", "pt-BR", "fr", "nl", "ar")}
ok(all(k_ in d_ and d_[k_].strip() for d_ in langs.values() for k_ in ("thumbs.winners", "thumbs.winners_on", "thumbs.feed"))
   and 't("thumbs.winners_on")' in js and 't("thumbs.winners")' in js and 't("thumbs.feed")' in js and "s.data.feed=j.feed" in js,
   "the page: the winners above the steps, the feed check under the thumbnails, in all 7 interface languages")

# ------------------------------------------------------------------ 5. words
print("5. What's new, the guide, CLAUDE.md")
wn = json.load(open(os.path.join(ROOT, "library", "whatsnew.json"), encoding="utf-8"))
ids = [e["id"] for e in wn]
fix = min([i for i, e in enumerate(wn) if str(e.get("title", "")).startswith(("Fix:", "Fixes:"))] or [len(wn)])
top = wn[ids.index("2026-10-27-ai-thumbnails")] if "2026-10-27-ai-thumbnails" in ids else {}   # newer features may sit above it
ok(top and top["title"].startswith("New:") and top["try"] and len(top["items"]) >= 4 and ids.index(top["id"]) < fix
   and len(set(ids)) == len(ids) and not any(x in json.dumps(top) for x in (".py", "studio.", "1920x1080 JPG", "ffmpeg")),
   "What's new: the feature entry among the features on top (above every Fix), plain words, no duplicate id")
low = GUIDE.lower()
ok('"THE LAST SHAFT"' in GUIDE and "est meilleur" not in low and "a is better / b is better" in low,
   "the guide: our own neutral example, the Arena words in English")
ok(all(w in GUIDE for w in ("altered or synthetic content", "Commercial use", "made public", "never paste it in a chat", "0 images a day",
                            "thumbnail_frame_example.jpg")) and os.path.isfile(os.path.join(ROOT, "library", "guides", "thumbnail_frame_example.jpg")),
   "the guide keeps the AI-label, commercial-use and privacy notes; its example picture ships")
from tools._docs import docs_section, docs_text      # noqa: E402  CLAUDE.md + the .claude/skills (thumbnails; the Autopilot line: autopilot)
cm = docs_text()
sec = docs_section('## Thumbnails: "make my thumbnail"')
ok("never logs in to Arena, never accepts its terms" in sec and "studio.thumbnail yt" in sec and "check my thumbnails" in sec
   and "studio.thumbnail prompt <run id>" in cm, "the docs: the console flow (Claude never logs in), yt / frame, the Autopilot line")
ok(all(x in sec for x in ("Winners first - ALWAYS, before the prompt", "studio.thumbnail winners <slug>", "studio.thumbnail pattern <slug>",
                          "studio.thumbnail feed <slug>", "naturalWidth", "SQUARE")) and sec.index("Winners first") < sec.index("1. `python -m studio.thumbnail prompt"),
   "the docs: winners first (before the prompt), the pattern, the feed check, Arena's square previews -> keep the 16:9 picture")
ok(all(x in GUIDE for x in ("**Winners first:**", "## 3b. Check it next to the winners", "studio.thumbnail winners", "studio.thumbnail feed",
                            "winners.jpg", "keep a wide 16:9 one")), "the guide: winners first, the feed check, the 16:9 pick, the commands")
nw = wn[ids.index("2026-10-31-thumbnail-winners")] if "2026-10-31-thumbnail-winners" in ids else {}
ok(nw and nw["title"].startswith("New:") and nw.get("try") and ids.index(nw["id"]) < fix and not any(x in json.dumps(nw) for x in (".py", "studio.", "json")),
   "What's new: the winners-first entry among the features on top, plain words")

cleanup()
if os.environ.get("TT_KEEP") == "1":
    print(f"pictures kept in {TMP}")
if FAILED:
    raise SystemExit(f"FAILED {len(FAILED)} of {N[0]} checks: " + " | ".join(FAILED))
print(f"ALL OK ({N[0]} checks)")
