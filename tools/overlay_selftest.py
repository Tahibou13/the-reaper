"""Checks for the overlay check (gate.overlay_reason: another channel's logo / watermark / captions burnt in) and the 5-frame
face check rule (fetch._head_at) - synthetic clips, no network:
    python tools/overlay_selftest.py"""
import os, subprocess, sys, tempfile
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
os.chdir(ROOT)
from studio import gate as G, fetch as F

ok = bad = 0


def check(name, cond):
    global ok, bad
    ok, bad = (ok + 1, bad) if cond else (ok, bad + 1)
    print(("  ok   " if cond else "  FAIL ") + name)


tmp = tempfile.mkdtemp(prefix="ovl_test_")
font = os.path.join(ROOT, "library", "fonts", "Anton-Regular.ttf").replace("\\", "/").replace(":", "\\:")
# a moving picture: a zooming Mandelbrot (every frame different, edges that move - like real footage; a cellular automaton's
# edge-everywhere noise merged the logo into one frame-wide patch, which no real clip does)
BG = "mandelbrot=s=1280x720:rate=30,format=yuv420p"


def make(name, vf=None, dur=6):
    out = os.path.join(tmp, name + ".mp4")
    cmd = ["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", BG, "-t", str(dur)]
    if vf:
        cmd += ["-vf", vf]
    subprocess.run(cmd + ["-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p", out], check=True)
    return out


logo = make("logo", f"drawtext=fontfile='{font}':text='MYCHANNEL':fontsize=46:fontcolor=white:borderw=3:bordercolor=black:"
                    f"x=w-tw-40:y=34")
caps = make("caps", ",".join(
    f"drawtext=fontfile='{font}':text='{t}':fontsize=40:fontcolor=white:box=1:boxcolor=black@0.75:boxborderw=12:"
    f"x=(w-tw)/2:y=h-110:enable='between(t,{a},{b})'"
    for t, a, b in (("The plant built its last car that October", 0, 2.1), ("and three thousand workers lost their jobs", 2.1, 4.1),
                    ("nobody expected what came next", 4.1, 6.1))))
clean = make("clean")
for p in (logo, caps, clean):
    G.prefetch(p)
r = G.overlay_reason(logo)
check(f"a channel name burnt into the corner of a moving picture is refused ({r})", bool(r) and "logo / watermark" in r)
r = G.overlay_reason(caps)
check(f"captions changing over a moving picture are refused ({r})", bool(r) and "captions" in r)
check("the same moving picture without them passes", G.overlay_reason(clean) is None)
check("a line about text / screens / subtitles keeps them (DOC_WORDS)",
      G.overlay_reason(logo, "the subtitles on the screen said it all") is None)
src = open(F.__file__, encoding="utf-8").read()
OVL = "ovl = G.overlay_reason(dest, line_words, **okw) if clean else None"   # (batch 12: okw = the line's own broadcaster -
# its corner bug; 2026-11-17, e4f7c66 - commentary videos take any clean upload: clean = not work or reup, so a commentary
# re-upload gets the check too and an official clip never - the old line "ovl = None if work else ..." failed this check since)
check("fetch runs it after the QR check (not on official commentary clips, on a commentary re-upload too) and leaves the video "
      "for the run", OVL in src and "clean = not work or reup" in src and "if clean and has_qr(dest):" in src
      and src.index("if clean and has_qr(dest):") < src.index(OVL)
      and 'else "overlay")' in src and 'cl.set_bad(vid, "overlay-own" if' in src)
check("a video left for an overlay is not tried again by later shots (unless the line is about text; batch 12: a broadcaster's "
      "own upload left for its corner bug comes back on a line that names it)",
      'if not docs and (bv.get(c["id"]) == "overlay" or (' in src and 'bv.get(c["id"]) == "overlay-own" and not G.owner_mark(' in src
      and 'dropped["a burnt-in logo / captions earlier"]' in src)
check("prefetch decodes the overlay check's frames in its one pass",
      (G.OVERLAY_FR, 640) in G.CHECK_FRAMES and (G.OVERLAY_FR, "slide") in G.CHECK_FRAMES)

# ---- member report 2026-11-10: an AI data-center video's shots searched "data center" / "server racks" and said "artificial
# intelligence" - DOC_WORDS turned the overlay check off for all of them (a drone company's logo, a Fox Business ticker, a Bloomberg
# chart went through); a caption across the MIDDLE of a drone shot, a re-uploader's logo on a static shot and a faint name went
# through the checks that did run
print("member report 2026-11-10: topic words, text in the middle of the frame, a logo on a static shot")
_median_text = getattr(G, "_median_text", lambda gs: None)    # (the gate before the report has none: its checks FAIL, no stop)
for l in ("Stargate Abilene data center buildings", "OpenAI will train its next artificial intelligence models on machines run by Oracle",
          "data center server racks footage", "AI chips", "a Learjet 60 charter flight", "the virus spread across Europe",
          "the rail network", "the algorithm decides"):
    r = G.overlay_reason(logo, l)
    check(f"a topic word puts no text in the picture - the logo is refused for '{l}'", bool(r) and "logo / watermark" in r)
for l in ("the hackers broke into the network", "the attackers leaked the files online", "a scam on the internet", "the royal charter",
          "the newspaper reported it", "a computer virus spread"):
    check(f"...a line about text on screens / documents still keeps it: '{l}'", G.overlay_reason(logo, l) is None)
mid = make("mid", f"drawtext=fontfile='{font}':text='The name Texas comes from the Caddo word Tejas':fontsize=40:fontcolor=white:"
                  f"borderw=2:bordercolor=black:x=(w-tw)/2:y=h*0.45")
G.prefetch(mid)
import numpy as np
big = [np.asarray(im.convert("L")) for im in G._frames(mid, G.OVERLAY_FR, G.SLIDE_W)]
r = G.overlay_reason(mid)
check(f"a caption across the middle of a moving picture (above the caption band: the one-frame tests miss it) is refused ({r})",
      bool(r) and "burnt-in text" in r and G._captions(big) == 0 and G._mark([np.asarray(im.convert("L"))
                                                                               for im in G._frames(mid, G.OVERLAY_FR, 640)]) is None)
check("...by the frames' median: its letters keep their edges while the picture around them moves",
      (_median_text(big) or ("",))[0] == "text" and _median_text([np.asarray(im.convert("L"))
                                                                    for im in G._frames(clean, G.OVERLAY_FR, G.SLIDE_W)]) is None)
# a static shot: the median frame has no moving ring to compare with - a line counts only where captions / names sit (low, wide,
# centred); a sign in the middle of a still picture is not refused
W_, H_ = 960, 540
from PIL import Image, ImageDraw, ImageFont
_f = ImageFont.truetype(os.path.join(ROOT, "library", "fonts", "Anton-Regular.ttf"), 40)


def still_frames(y):
    rng = np.random.default_rng(5)
    yy, xx = np.mgrid[0:H_, 0:W_].astype(np.float32)
    im = Image.fromarray(np.clip(80 + 40 * xx / W_ + 30 * yy / H_, 0, 255).astype(np.uint8))
    d = ImageDraw.Draw(im)
    d.text(((W_ - d.textlength("JARED BURLESON", font=_f)) / 2, y * H_), "JARED BURLESON", font=_f, fill=235)
    a = np.asarray(im, dtype=np.float32)
    return [np.clip(a + rng.normal(0, 0.4, a.shape), 0, 255).astype(np.uint8) for _ in range(5)]


check("a static shot's name low in the frame, centred (a channel's name on a still drone shot) counts as a caption",
      (_median_text(still_frames(0.86)) or ("",))[0] == "caption")
check("...the same letters in the middle of a still picture (a sign) do not", _median_text(still_frames(0.40)) is None)
# a logo on a STATIC shot whose own long edges (a room's lines) merge with it: one frame-wide patch, skipped as "too big"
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
room_png = os.path.join(tmp, "room.png")
room.save(room_png)


def still(name, vf=""):
    out = os.path.join(tmp, name + ".mp4")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-loop", "1", "-framerate", "30", "-i", room_png, "-t", "6", "-vf",
                    "noise=alls=6:allf=t" + ("," + vf if vf else ""), "-c:v", "libx264", "-preset", "veryfast", "-crf", "20",
                    "-pix_fmt", "yuv420p", out], check=True)
    G.prefetch(out)
    return out


tdg = still("room_tdg", f"drawtext=fontfile='{font}':text='TDG':fontsize=46:fontcolor=white:borderw=3:bordercolor=black:"
                        f"x=w-tw-60:y=24")
g640 = [np.asarray(im.convert("L")) for im in G._frames(tdg, G.OVERLAY_FR, 640)]
r = G.overlay_reason(tdg)
check(f"a re-uploader's logo on a static shot, glued to the room's long edges, is refused ({r})", bool(r) and "logo / watermark" in r)
try:
    by_glyphs = G._mark(g640, glyph=True)
except TypeError:                                             # (the gate before the report: no glyph pass)
    by_glyphs = None
check("...by its letter-sized pieces (the whole persistence map is one frame-wide patch: too big for the first pass)",
      G._mark(g640) is None and by_glyphs is not None)
check("the same static shot without it passes", G.overlay_reason(still("room")) is None)
# ...but a static shot's own letters in its foreground are the scene (a NO TRESPASSING sign on an airport fence, a cockpit's
# instrument panel - this PC's real frames): the letter-sized pass looks at the top corners only
sign = room.copy()
d = ImageDraw.Draw(sign)
d.rectangle((930, 555, 1150, 640), fill=(235, 235, 230), outline=(30, 30, 30), width=3)
d.text((948, 570), "NO ENTRY", font=_f.font_variant(size=46), fill=(25, 25, 25))
sign.save(room_png)
check("a sign in the foreground of a static shot (bottom right) is not refused", G.overlay_reason(still("room_sign")) is None)

print("face check: 5 frames, frontal + side, >= 2 of them")
check("5 frames, the overlay check's moments (one decode)", F.HEAD_AT == G.OVERLAY_FR and F.HEAD_MIN == 2)


class _Casc:                                                 # a fake face finder: a big face in the frames listed
    def __init__(self, big_in):
        self.big, self.n = set(big_in), -1

    def detectMultiScale(self, g, *a, **k):
        return [(10, 10, int(0.2 * g.shape[1]), 50)] if self.n in self.big else []


import numpy as np
import cv2
img = os.path.join(tmp, "f.jpg")
cv2.imwrite(img, np.zeros((360, 640, 3), np.uint8))
_ff, _fp, _mj = F._face, F._profile, G.memo_jpg
jpg = open(img, "rb").read()
try:
    for big, want in (({1}, False), ({1, 3}, True), ((), False), ({0, 1, 2, 3, 4}, True)):
        front = _Casc(big)
        none = _Casc(())

        def memo(path, t, vf, front=front, none=none):      # each frame asked: the next frame index for the fakes
            front.n += 1
            return jpg
        G.memo_jpg = memo
        F._face, F._profile = (lambda front=front: front), (lambda none=none: none)
        got = F._head_at("x.mp4", [0.5, 1.5, 2.5, 3.5, 4.5])
        check(f"a big face in frames {sorted(big)}: talking head = {want}", got is want)
finally:
    F._face, F._profile, G.memo_jpg = _ff, _fp, _mj

# ---- member report mwfvj41r (2026-11-15): the small yellow labels and pills of the generic overlays (lower_third's .lk3, the tag /
# list pills .pill3 - every style without its own overlays, reaped ones too) are set in 'Mono', which most pages never declared:
# Chrome on Windows drew Times New Roman, a Linux render box its fontconfig pick (`hyperframes lint`: font_family_without_font_face)
print("fonts: the overlays' small labels and pills are set in a declared Mono")
from studio import motion as M, hf_build as HB, reapborrow as RB, animbuilder_rt as RT   # noqa: E402
MONO = "font-family:'Mono';src:url('fonts/JetBrainsMono.ttf');font-weight:100 800"
check("motion.font_css() declares Mono (JetBrainsMono.ttf, 100 800) - every page builder starts from it", MONO in M.font_css())
hf_doc = os.path.join(tmp, "doc_part", "hf")
css = HB._motion_css(M.Ctx(hf_doc, theme="documentary"))
check("a b-roll part page of Documentary (hf_build._motion_css: the render) declares it, its fonts/ holds the file, and .lk3 / "
      ".pill3 use it", MONO in css and css.index(MONO) < css.index(".lk3{") and ".pill3{" in css
      and os.path.isfile(os.path.join(hf_doc, "fonts", "JetBrainsMono.ttf")))
check("motion.page() (the previews, the Animation Builder's reel) too", MONO in M.page(M.Ctx(os.path.join(tmp, "doc_prev", "hf"),
                                                                                              theme="documentary"), 4.0))
rcss = HB._motion_css(M.Ctx(os.path.join(tmp, "report_part", "hf"), theme="report"))
check("a theme that declares its own Mono (Report) names the same file, later in the CSS: nothing changes for it",
      rcss.count("font-family:'Mono';src:url('fonts/JetBrainsMono.ttf')") == 2 and rcss.index(MONO) == M.font_css().index(MONO))
check("the readers of font_css() see it (reapborrow._base_faces, animbuilder_rt._base_aliases)",
      ("Mono", "JetBrainsMono.ttf", "100 800") in RB._base_faces() and RT._base_aliases().get("Mono") == frozenset({"JetBrainsMono.ttf"}))

print(f"\n{ok} ok, {bad} failed")
sys.exit(1 if bad else 0)
