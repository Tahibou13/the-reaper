"""Checks for gate.overlay_more - footage round 3, batch 9 (gaps 27, 28 and C gap 1 of bug mwb42qmv): the redo path's stricter
overlay passes the picture-check experiments measured on the builder PC (2026-11-12, research/qa/footage_r3/picture_exp/REPORT.md).
Synthetic clips burnt with ffmpeg drawtext / drawbox the way the report's synth.py made them (6 s, 1280x720, plain library clips
and a generated calm sea as bases), no network:
    .venv\\Scripts\\python.exe tools/overlay_more_selftest.py
1. WIRE IN: the report's synthetic cases today's overlay_reason passes are refused by overlay_more - one wide 1.5 s subtitle
   (cap1: CAPTION wide=0.35, one frame), a mark that appears after the first frame (mark4: 4 of 5 frames, opaque / 35 %
   see-through, the plain and the top-corner letter pass), a mark on the first frames only (med3: 3-frame medians)
2. ...while the clean re-encodes, a moving Mandelbrot, the static room and its NO ENTRY sign (tools/overlay_selftest.py) pass,
   and a late block the frame's edge cuts (mark4's edge rule: the report's scene parts at the edge, 4 of 5 frames find it);
   a line about text (gate.DOC_WORDS) and YTA_NO_OVERLAY keep it, a file that is no video gives None (it never raises), every
   reason starts with gate.OVERLAY_WHY (review._rejected_videos / the redo read verdicts back by it)
3. overlay_reason is unchanged on every clip here (it passes each one the report says it passes today) and the default paths of
   _mark / _captions / _median_text give what they gave
4. LOG ONLY (hints=[...]): a static bottom-left credit line (capleft, any line), a title over a flat calm sea (flat) and a
   see-through mark in a bottom corner (glyph m08, 4 of 5) are noted - never a refusal
5. the switches: the first fetch runs overlay_more only with YTA_GATE_EXP=1 (read through netproxy._get, default off) and
   review._redo_check on a soft miss's new clip / an overlay-kind miss's; the log-only face / species values (fetch._yn_presenter,
   fetch.species_share) as the report's rules
Every check FAILS on the gate before batch 9 (no overlay_more there)."""
import inspect, os, subprocess, sys, tempfile
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
os.chdir(ROOT)
os.environ.pop("YTA_NO_OVERLAY", None)
from studio import gate as G, fetch as F, review as R, netproxy  # noqa: E402

ok = bad = 0


def check(name, cond):
    global ok, bad
    ok, bad = (ok + 1, bad) if cond else (ok, bad + 1)
    print(("  ok   " if cond else "  FAIL ") + name, flush=True)


MORE = getattr(G, "overlay_more", None)


def more(path, line="", hints=None):
    """overlay_more, or a marker no check accepts (the gate before batch 9 has none: every check FAILS, the run goes on)"""
    if MORE is None:
        return "(no gate.overlay_more)"
    return MORE(path, line, hints) if hints is not None else MORE(path, line)


tmp = tempfile.mkdtemp(prefix="ovl_more_test_")
fp = lambda n: os.path.join(ROOT, "library", "fonts", n).replace("\\", "/").replace(":", "\\:")
ANTON, SANS = fp("Anton-Regular.ttf"), fp("AlegreyaSans-800.ttf")
STOCK = os.path.join(ROOT, "library", "stock")


def dt(text, size, x, y, color="white", extra="", font=SANS):
    return f"drawtext=fontfile='{font}':text='{text}':fontsize={size}:fontcolor={color}:x={x}:y={y}" + (":" + extra if extra else "")


# the report's synth.py overlays (research/qa/footage_r3/picture_exp/synth.py), the same words, sizes, places and times
SUB = "and three thousand workers lost their jobs"
V = {"clean": None,
     "sub_once": dt(SUB + " that year", 34, "(w-tw)/2", "h-84", "white", "borderw=3:bordercolor=black:enable='between(t,0,1.5)'"),
     "late_logo": dt("NEWS 24", 40, "w-tw-40", "28", "white@0.95", "box=1:boxcolor=red@0.85:boxborderw=8:enable='gte(t,1.0)'", ANTON),
     "seethru_late": dt("SKYVIEW", 40, "w-tw-36", "h-th-36", "white@0.35", "enable='gte(t,1.0)'", ANTON),
     "subs": ",".join(dt(s, 34, "(w-tw)/2", "h-84", "white", f"borderw=3:bordercolor=black:enable='between(t,{2 * i},{2 * i + 2})'")
                      for i, s in enumerate((SUB, "the factory closed its doors that winter",
                                             "nobody in the town expected it to happen"))),
     "credit_left": dt("Footage courtesy of Ocean Films", 26, "30", "h-56", "white@0.9", "borderw=2:bordercolor=black@0.6")}


def make(base, var, vf=None):
    """a base (a library/stock clip, 'sea' = the report's generated calm sea, 'mandel' = a zooming Mandelbrot) + one overlay (V's
    `var`, or the filter vf) -> a 6 s 1280x720 clip, prefetched like the fetch does"""
    out = os.path.join(tmp, f"{base}__{var}.mp4")
    vf = vf or V.get(var)
    if base == "sea":                    # (synth.py's 3-grey-level shimmer, drawn at 640 px and 5 fps: the same look, 10x faster)
        cmd = ["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i",
               "nullsrc=s=640x360:d=6:r=5,format=yuv444p,geq=lum='112+3*sin(X/23+T*3)*sin(Y/17-T*2)+2*sin((X+Y)/41+T*5)"
               "+1.5*sin(X/7-T*9)':cb='150':cr='112'"]
        chain = ["scale=1280:720", "format=yuv420p"]
    elif base == "mandel":
        cmd = ["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "mandelbrot=s=1280x720:rate=30,format=yuv420p", "-t", "6"]
        chain = []
    else:
        cmd = ["ffmpeg", "-v", "error", "-y", "-i", os.path.join(STOCK, base + ".mp4"), "-t", "6", "-an"]
        chain = ["scale=1280:720:force_original_aspect_ratio=decrease", "pad=1280:720:(ow-iw)/2:(oh-ih)/2"]
    if vf:
        chain.append(vf)
    if chain:
        cmd += ["-vf", ",".join(chain)]
    subprocess.run(cmd + ["-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p", out], check=True)
    G.prefetch(out)
    return out


print("1. WIRE IN (the redo path): what the report's synthetic sets showed today's gate misses")
ALL = {}
WIRE = (("clock-rotating-business-real", "sub_once", "burnt-in captions / text bar (1 of 5 frames: a wide line)"),
        ("land-broll-business-real", "sub_once", "burnt-in captions / text bar (1 of 5 frames: a wide line)"),
        ("reading-books-business-real", "sub_once", "burnt-in captions / text bar (1 of 5 frames: a wide line)"),
        ("clock-rotating-business-real", "seethru_late", "another channel's logo / watermark burnt in"),
        ("reading-books-business-real", "seethru_late", "another channel's logo / watermark burnt in"),
        ("bitcoin-falling-market-clips", "seethru_late", "another channel's logo / watermark burnt in"),
        ("land-broll-business-real", "late_logo", "another channel's logo / watermark burnt in"),
        ("cameramen-social-media", "late_logo", "another channel's logo / watermark burnt in"),
        ("circle-friends-emotion", "late_logo", "another channel's logo / watermark burnt in"),    # (the letter pass, 4 of 5)
        ("time-landscape-social-media", "late_logo", "burnt-in"),                                     # (med3)
        ("cameramen-social-media", "subs", "burnt-in"))                                               # (med3)
for base, var, want in WIRE:
    p = ALL[(base, var)] = make(base, var)
    now, r = G.overlay_reason(p, ""), more(p, "")
    check(f"{var} over {base}: today's overlay_reason passes it, overlay_more refuses it ({r})",
          now is None and bool(r) and r.startswith(want) and r.startswith(G.OVERLAY_WHY))
r1 = more(ALL[("land-broll-business-real", "late_logo")])
check(f"...a mark from 1.0 s is named for its 4 of 5 frames ({r1})", "4 of 5 frames" in str(r1))
r3 = more(ALL[("time-landscape-social-media", "late_logo")])
check(f"...a mark the 5-frame median misses is found on 3 frames in a row ({r3})", "3 frames in a row" in str(r3))

print("2. ...and what it must pass")
CLEAN = ("clock-rotating-business-real", "land-broll-business-real", "reading-books-business-real", "bitcoin-falling-market-clips",
         "cameramen-social-media", "circle-friends-emotion", "time-landscape-social-media")
for base in CLEAN:
    p = ALL[(base, "clean")] = make(base, "clean")
    check(f"the clean re-encode of {base} passes both", G.overlay_reason(p, "") is None and more(p, "") is None)
p = ALL[("mandel", "clean")] = make("mandel", "clean")
check("a zooming Mandelbrot (overlay_selftest's moving picture) passes", G.overlay_reason(p, "") is None and more(p, "") is None)
# the static room of tools/overlay_selftest.py and the NO ENTRY sign in its foreground (a static shot's own letters)
import numpy as np                                                  # noqa: E402
from PIL import Image, ImageDraw, ImageFont                       # noqa: E402
rng = np.random.default_rng(1)
yy, xx = np.mgrid[0:720, 0:1280].astype(np.float32)
room = Image.fromarray(np.clip(np.stack([90 + 60 * xx / 1280, 80 + 40 * yy / 720, 70 + 30 * (xx + yy) / 2000], -1)
                               + rng.normal(0, 3, (720, 1280, 3)), 0, 255).astype(np.uint8))
d = ImageDraw.Draw(room)
for y in (60, 130, 300, 520, 640):
    d.line([(0, y), (1280, y)], fill=(230, 225, 210), width=4)
for x in (120, 480, 900, 1180, 1240):
    d.line([(x, 0), (x, 720)], fill=(40, 35, 30), width=4)
d.rectangle([700, 330, 1100, 500], outline=(20, 20, 20), width=5)
sign = room.copy()
d = ImageDraw.Draw(sign)
d.rectangle((930, 555, 1150, 640), fill=(235, 235, 230), outline=(30, 30, 30), width=3)
d.text((948, 570), "NO ENTRY", font=ImageFont.truetype(os.path.join(ROOT, "library", "fonts", "Anton-Regular.ttf"), 46),
       fill=(25, 25, 25))
for name, im in (("room", room), ("room_sign", sign)):
    png = os.path.join(tmp, name + ".png")
    im.save(png)
    out = os.path.join(tmp, name + ".mp4")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-loop", "1", "-framerate", "30", "-i", png, "-t", "6", "-vf", "noise=alls=6:allf=t",
                    "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p", out], check=True)
    G.prefetch(out)
    ALL[(name, "clean")] = out
    check(f"the static {name.replace('_', ' with its ')} (a static shot's own steady edges / letters) passes",
          G.overlay_reason(out, "") is None and more(out, "") is None)
# mark4's frame-edge rule (footage round 3, batch 9 review, measured 2026-11-12: with the rule at gate._mark's 'the frame's edge cuts
# it' line made a no-op, every other check here still passed - yet it is the rule that drops the report's 3 scene-part hits, an Earth
# render, a frond cut by the edge, bubbles at the edge): a late block the top-right edge cuts must pass overlay_more, AND the bare
# 4-of-5 persistence must find it - else the case proves nothing (the patch would be missed for another reason)
import cv2                                                          # noqa: E402
V["edge_late"] = dt("NEWS 24", 40, "w-tw", "0", "white@0.95", "box=1:boxcolor=red@0.85:boxborderw=0:enable='gte(t,1.0)'", ANTON)
k3 = np.ones((3, 3), np.uint8)
for base in ("land-broll-business-real", "cameramen-social-media", "circle-friends-emotion"):
    p = ALL[(base, "edge_late")] = make(base, "edge_late")
    g = [np.asarray(im.convert("L")) for im in G._frames(p, G.OVERLAY_FR, 640)]
    e = [cv2.Canny(x, *G.MARK["canny"]) > 0 for x in g]
    per = (np.sum([cv2.dilate(x.astype(np.uint8), k3) > 0 for x in e], axis=0) >= 4) & e[len(g) // 2]
    hit = G._mark_patch(g, per, G.MARK, [])
    H, W = g[0].shape
    cut = hit is not None and min(hit[0], hit[1], W - hit[0] - hit[2], H - hit[1] - hit[3]) <= 0
    check(f"a late block the frame's edge cuts over {base} (a scene part running out of the picture): 4 of 5 frames find it "
          f"({hit}), overlay_more passes it (mark4's edge rule)", cut and G.overlay_reason(p, "") is None and more(p, "") is None)
sub = ALL[("clock-rotating-business-real", "sub_once")]
check("a line about text / subtitles keeps it (DOC_WORDS, as overlay_reason)", more(sub, "the subtitles on the screen said it all") is None
      and MORE is not None)
os.environ["YTA_NO_OVERLAY"] = "1"
try:
    check("YTA_NO_OVERLAY=1: no check (as overlay_reason)", more(sub, "") is None and MORE is not None)
finally:
    os.environ.pop("YTA_NO_OVERLAY", None)
junk = os.path.join(tmp, "junk.mp4")
open(junk, "wb").write(b"LOGO not a video" + b"\0" * 64)
try:
    rj = more(junk, "", [])
except Exception as e:                                              # noqa: BLE001
    rj = f"raised {type(e).__name__}"
check(f"a file that is no video: None, never an exception (review._redo_check keeps a clip whose check raised) ({rj})", rj is None)
rs = [more(ALL[(b, v)], "") for b, v, _ in WIRE]
check("every reason starts with gate.OVERLAY_WHY", all(r and r.startswith(G.OVERLAY_WHY) for r in rs))

print("3. overlay_reason unchanged")
# (the cases above: today's verdict - None - on every WIRE clip and every clean one; the report measured exactly these as passed)
check("overlay_reason passes every synthetic case the report says it passes today, and every clean clip",
      all(G.overlay_reason(p, "") is None for p in ALL.values()) and MORE is not None)
g640 = [np.asarray(im.convert("L")) for im in G._frames(ALL[("land-broll-business-real", "late_logo")], G.OVERLAY_FR, 640)]
b960 = [np.asarray(im.convert("L")) for im in G._frames(sub, G.OVERLAY_FR, G.SLIDE_W)]
try:
    same = (G._mark(g640) is None and G._mark(g640, need=None) is None and G._mark(g640, need=4) is not None
            and G._captions(b960) == 0 and G._captions(b960, wide=True) == 1 and G._median_text(b960) is None
            and G._median_text(b960, flat=False) is None)
except TypeError as e:                                              # (the gate before batch 9: no need / wide / flat)
    same = False
    print("       ", e)
check("the default paths of _mark / _captions / _median_text are the old rules (5 of 5 frames, 2 frames, no flat) - the new ones "
      "only when asked (need=4, wide=True)", same)

print("4. LOG ONLY: hints, never a refusal")
HINT = (("clock-rotating-business-real", "credit_left", "capleft"), ("reading-books-business-real", "credit_left", "capleft"),
        ("time-landscape-social-media", "seethru_late", "m08"))
for base, var, kind in HINT:
    p = ALL[(base, var)] = make(base, var)
    h = []
    r = more(p, "", h)
    check(f"{var} over {base}: no refusal, a '{kind}' hint logged ({h})", r is None and G.overlay_reason(p, "") is None
          and any(x.startswith(kind) for x in h))
p = ALL[("sea", "title")] = make("sea", "title", dt("Seal Island, False Bay", 34, "(w-tw)/2", "h*0.30", "white@0.9"))
h = []
r = more(p, "", h)
check(f"a thin title over a generated calm sea (no moving ring: no rule reads it today): no refusal, a 'flat' hint ({h})",
      r is None and G.overlay_reason(p, "") is None and any(x.startswith("flat") for x in h))
p = ALL[("sea", "clean")] = make("sea", "clean")
h = []
check("...the same sea without it: nothing", more(p, "", h) is None and not h and MORE is not None)
hs = {}
for base in CLEAN:
    h = []
    more(ALL[(base, "clean")], "", h)
    if h:
        hs[base] = h
check(f"no hint on the clean re-encodes ({hs})", not hs and MORE is not None)
h = []
more(ALL[("clock-rotating-business-real", "seethru_late")], "", h)
check("a refused clip gets no hint pass (hints are only worth their time on a clip that passes)", not h and MORE is not None)

print("5. the switches and the log-only values")
src_f, src_r = open(F.__file__, encoding="utf-8").read(), inspect.getsource(R._redo_check)
# (batch 12: okw = the line's own owner; 2026-11-17, e4f7c66 - commentary videos take any clean upload: both checks run on a
# clean clip, clean = not work or reup - an official commentary clip never; the old "if ... not work" lines failed this check since)
check("the first fetch runs overlay_reason exactly as before, then overlay_more only when fetch._gate_exp() (YTA_GATE_EXP=1)",
      "ovl = G.overlay_reason(dest, line_words, **okw) if clean else None" in src_f and "clean = not work or reup" in src_f
      and "if not ovl and clean and _gate_exp():" in src_f and "G.overlay_more(dest, line_words, hint, **okw)" in src_f)
ge, saved = getattr(F, "_gate_exp", None), netproxy._get
try:
    vals = {}
    for v in ("", "0", "1", "on", "off"):
        netproxy._get = lambda name, v=v: v if name == "YTA_GATE_EXP" else saved(name)
        vals[v] = ge() if ge else None
finally:
    netproxy._get = saved
check(f"fetch._gate_exp reads YTA_GATE_EXP through netproxy._get (.env or the environment): off by default ({vals})",
      vals == {"": False, "0": False, "1": True, "on": True, "off": False})
check("review._redo_check calls overlay_more after the gate's own checks: an overlay-kind miss's new clip and a soft miss's",
      'G.overlay_more(f, "")' in src_r and "G.overlay_more(f, said(s), **okw)" in src_r)   # (batch 12: okw = the line's owner)
ynp = getattr(F, "_yn_presenter", None)
fr = lambda cx, w=0.07, s=0.95, yaw=0.1: [w, cx, 0.4, s, yaw]
cases = [([[fr(0.5)], [], [fr(0.52)], [], [fr(0.49)]], True, "a frontal 0.07-wide face at one place in 3 of 5 frames"),
         ([[fr(0.1)], [fr(0.3)], [fr(0.5)], [fr(0.7)], [fr(0.9)]], False, "...drifting 0.2 of the width a frame"),
         ([[fr(0.5, yaw=0.5)]] * 5, False, "...turned (yaw 0.5)"), ([[fr(0.5, s=0.7)]] * 5, False, "...score 0.7"),
         ([[fr(0.5, w=0.04)]] * 5, False, "...0.04 wide"), ([[fr(0.5)], [fr(0.5)], [], [], []], False, "...2 frames only")]
for faces, want, what in cases:
    check(f"YuNet's presenter rule (score >= 0.9, w >= 0.06, yaw <= 0.25, the same place in >= 3 of 5 frames): {what} -> {want}",
          ynp is not None and ynp(faces) is want)
ss = getattr(F, "species_share", None)
names = ["great white shark", "tiger shark", "hammerhead shark", "whale shark"]
tiger = [[-9.0, -2.0, -9.0, -9.0], [-9.0, -2.5, -9.0, -9.0]]          # (logits: tiger leads both seen frames by far)
mixed = [[-3.0, -2.0, -9.0, -9.0], [-2.0, -3.0, -9.0, -9.0]]          # (the wanted species leads one frame)
dark = [[-9.0] * 4, [-9.5] * 4]                                       # (no species prompt reaches SPECIES_SEEN: open water)
got = [ss(x, names) if ss else "-" for x in (tiger, mixed, dark)]
check(f"gap 29's own-species share (the video's own species, leader >= 0.6 on every seen frame): tiger leads -> 'other' tiger; "
      f"the wanted species leads a frame -> none; nothing seen -> None ({got})",
      ss is not None and got[0]["other"] == "tiger shark" and got[0]["want"] == "great white shark"
      and got[1]["other"] is None and got[2] is None and got[0]["shares"]["tiger shark"] > 0.99)

print(f"\n{ok} ok, {bad} failed")
sys.exit(1 if bad else 0)
