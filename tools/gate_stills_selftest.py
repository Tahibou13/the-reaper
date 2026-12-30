"""Checks for the footage gate's second round on the member report 2026-11-10 ("random footage": the first fetch and the redo took
pictures with burnt-in text and a 3D render) - text on STILL pictures and illustrations, small print, renders:
  1. small print: a photo credit bar in letters under the gate's smallest glyph, along the bottom of a slowly zooming picture,
     is refused by the frames' median (gate._median_text's small-print pass); the zoom without it and a short small label pass
  2. a still picture with a line of letters along its top / bottom edge - a credit line, a channel's mark - is refused
     (gate._still_text), also when the clip ends on another scene; the same still without it, with a sign in its middle, or not
     frozen (a static camera's noise), and a line about a document, pass
  3. a 3D render / architectural visualisation is refused by the picture check's second opinion (gate.slide_prob), unless the
     line is about a plan, a design, a model or a work's trailer (gate.RENDER_LINE) - the decision on fixed embeddings, no model
  4. the report's reproduced clips (third-party, never shipped: research/qa/footage_1110/fixtures/stills, pinned by md5 in its
     manifest.json, + the round-1 pins in fixtures/manifest.json): the 4 misses refused, the clips and photos the line checks
     passed still pass; skipped when absent, a FAIL when changed; the render check needs the picture-check model (skipped without)
--gate <gate.py>: the same checks on another copy of the gate (`git show HEAD:studio/gate.py` - its new checks FAIL there).
The last line says ALL OK only when nothing was skipped.
    python tools/gate_stills_selftest.py [--gate <gate.py>]"""
import hashlib, importlib.util, json, math, os, subprocess, sys, tempfile
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
os.chdir(ROOT)
if "--gate" in sys.argv:                                   # (another copy of the gate, imported by its path)
    _p = os.path.abspath(sys.argv[sys.argv.index("--gate") + 1])
    _s = importlib.util.spec_from_file_location("gate_under_test", _p)
    G = importlib.util.module_from_spec(_s)
    _s.loader.exec_module(G)
    print(f"gate under test: {_p}")
else:
    from studio import gate as G
import numpy as np
from PIL import Image, ImageDraw, ImageFont

ok = bad = skipped = 0


def check(name, cond):
    global ok, bad
    ok, bad = (ok + 1, bad) if cond else (ok, bad + 1)
    print(("  ok   " if cond else "  FAIL ") + name)


def skip(name):
    global skipped
    skipped += 1
    print(f"  skip {name}")


def call(f, *a):
    """a gate function, or None when this gate has none (the old gate: its check then FAILs, the run goes on)"""
    try:
        return getattr(G, f)(*a)
    except AttributeError:
        return None


TMP = tempfile.mkdtemp(prefix="gate_stills_")
FONTS = os.path.join(ROOT, "library", "fonts")


def painting(seed, w=1920, h=1080):
    """a painted scene: smooth colour fields + brush texture - no letters, no flat areas"""
    rng = np.random.default_rng(seed)
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    base = np.stack([120 + 60 * np.sin(xx / 310 + seed) + 30 * np.cos(yy / 170), 100 + 50 * np.cos(xx / 260 - seed) + 25 * np.sin(yy / 210),
                     80 + 40 * np.sin((xx + yy) / 400 + seed)], -1)
    small = rng.normal(0, 1, (h // 8 + 1, w // 8 + 1, 3)).astype(np.float32)
    tex = np.asarray(Image.fromarray(np.clip(128 + 40 * small, 0, 255).astype(np.uint8)).resize((w, h), Image.BICUBIC), np.float32) - 128
    return Image.fromarray(np.clip(base + 0.6 * tex + rng.normal(0, 2, (h, w, 3)), 0, 255).astype(np.uint8))


def text(im, xy, s, size, fill, box=None, font="Anton-Regular.ttf"):
    d = ImageDraw.Draw(im)
    f = ImageFont.truetype(os.path.join(FONTS, font), size)
    if box:
        x0, y0, x1, y1 = d.textbbox(xy, s, font=f)
        d.rectangle((x0 - 12, y0 - 8, x1 + 12, y1 + 8), fill=box)
    d.text(xy, s, font=f, fill=fill)
    return im


def enc(cmd, out):
    subprocess.run(cmd + ["-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p", out], check=True,
                   capture_output=True)
    G.prefetch(out)
    return out


def zoom(name, im, over=None, secs=9, z1=1.12):
    """a slow zoom (Ken Burns) on one picture; over: a transparent layer put on AFTER the zoom - it stays put, as an uploader's
    caption bar does"""
    p = os.path.join(TMP, name + ".png")
    im.save(p)
    zf = f"scale=3840:-2,zoompan=z='1+{z1 - 1}*on/{int(secs * 30)}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=1:s=1920x1080:fps=30"
    cmd = ["ffmpeg", "-v", "error", "-y", "-loop", "1", "-framerate", "30", "-t", str(secs), "-i", p]
    if over is None:
        cmd += ["-vf", zf]
    else:
        q = os.path.join(TMP, name + "_over.png")
        over.save(q)
        cmd += ["-loop", "1", "-framerate", "30", "-t", str(secs), "-i", q, "-filter_complex",
                f"[0:v]{zf}[z];[z][1:v]overlay=0:0:shortest=1[o]", "-map", "[o]"]
    return enc(cmd, os.path.join(TMP, name + ".mp4"))


def stills(name, pics, secs, noise=0):
    """still pictures shown back to back (a slideshow upload: each one frozen); noise > 0 = a static CAMERA (its grain moves)"""
    cmd, fc = ["ffmpeg", "-v", "error", "-y"], ""
    for i, (im, s) in enumerate(zip(pics, secs)):
        p = os.path.join(TMP, f"{name}_{i}.png")
        im.save(p)
        cmd += ["-loop", "1", "-framerate", "30", "-t", str(s), "-i", p]
        fc += f"[{i}:v]scale=1920:1080,setsar=1,fps=30" + (f",noise=alls={noise}:allf=t" if noise else "") + f"[v{i}];"
    fc += "".join(f"[v{i}]" for i in range(len(pics))) + f"concat=n={len(pics)}:v=1:a=0[o]"
    return enc(cmd + ["-filter_complex", fc, "-map", "[o]"], os.path.join(TMP, name + ".mp4"))


A, B = painting(1), painting(7)
print("1. small print: a credit bar in letters under the gate's smallest glyph, along a slowly zooming photo")
bar = text(Image.new("RGBA", (1920, 1080), (0, 0, 0, 0)), (60, 990),
           "Cryoconite hole, Taylor Glacier, Antarctica - P. Photographer/Agency (public domain)", 22, (235, 235, 235, 255),
           box=(25, 25, 25, 230), font="SpaceGrotesk.ttf")
zb = zoom("zoom_bar", A, bar)
r = G.overlay_reason(zb, "")
check(f"a small-print caption bar along the bottom of a slow zoom is refused ({r})", bool(r) and "burnt-in text" in r)
big = [np.asarray(im.convert("L")) for im in G._frames(zb, G.OVERLAY_FR, G.SLIDE_W)]
H_, W_ = big[0].shape
check("...its letters are under the gate's smallest glyph (no line at the gate's own letter size) - read by the small-print pass",
      not any(x1 - x0 >= 0.14 * W_ for x0, x1, _, _ in G._text_lines(np.median(np.stack(big), axis=0).astype(np.uint8)))
      and "small_w" in getattr(G, "MEDTEXT", {}))
zp = zoom("zoom_plain", A)
check("the same zoom without it passes", G.overlay_reason(zp, "") is None)
lab = text(Image.new("RGBA", (1920, 1080), (0, 0, 0, 0)), (900, 520), "A320", 22, (235, 235, 235, 255), box=(25, 25, 25, 230))
zl = zoom("zoom_label", A, lab)
check("a short small label that stays put (a cockpit display's letters, a clock's numerals: 5-9 % wide) is not refused",
      G.overlay_reason(zl, "") is None)
# footage round 3, batch 9: the redo path's stricter passes (gate.overlay_more: 3-frame medians, a mark in 4 of 5 frames, one
# frame's wide line) on a slow zoom - "slow pans keep more steady edges" is med3's known false-alarm kind (REPORT.md)
check("...the redo path's stricter passes (gate.overlay_more) pass the plain slow zoom and the small label too",
      callable(getattr(G, "overlay_more", None)) and G.overlay_more(zp, "") is None and G.overlay_more(zl, "") is None)
check("...and still refuse nothing a line about text keeps", callable(getattr(G, "overlay_more", None))
      and G.overlay_more(zb, "the newspaper caption said so") is None)
check("a line about text / documents keeps the bar (DOC_WORDS)", G.overlay_reason(zb, "the newspaper caption said so") is None)

print("2. a still picture with a line of letters along its top / bottom edge (a credit line, a channel's mark)")
cred = text(A.copy(), (380, 30), "credit: A. Painter", 56, (30, 60, 120))
sc = stills("still_credit", [cred, B], [7.0, 2.5])        # (ends on another scene: file_reason's 3-frame still test misses it)
r = G.overlay_reason(sc, "")
check(f"a still illustration with a credit line along its top, then another scene, is refused ({r})",
      bool(r) and "still picture" in r and "top" in r)
check("...file_reason's still test alone does not catch it (its 3rd frame is the next scene)", G.file_reason(sc) is None)
mk = stills("still_mark", [A, text(B.copy(), (1700, 1020), "MyChannel", 34, (230, 230, 230))], [2.5, 6.5])
r = G.overlay_reason(mk, "")
check(f"a slideshow's next still picture with the channel's mark in its corner is refused ({r})",
      bool(r) and "still picture" in r and "bottom" in r)
sp_ = stills("still_plain", [A, B], [7.0, 2.5])
check("the same still picture without the credit passes", G.overlay_reason(sp_, "") is None)
ss_ = stills("still_sign", [text(A.copy(), (800, 480), "NO ENTRY", 56, (25, 25, 25), box=(235, 235, 230)), B], [7.0, 2.5])
check("a sign in the middle of the still picture is not refused (only a line along the top / bottom edge counts)",
      G.overlay_reason(ss_, "") is None)
# (footage round 3, batch 9: a still picture's steady edges are in 4 of 5 frames by nature - the stricter passes' mark4 must not
# read a still's own edges / a slideshow's cut as a mark)
hs_ = []
mo_ = G.overlay_more(sp_, "", hs_) if callable(getattr(G, "overlay_more", None)) else "(no overlay_more)"
check(f"...the redo path's stricter passes (gate.overlay_more) pass the plain slideshow, no log-only hint either ({mo_}, {hs_})",
      mo_ is None and not hs_)
# NOTE (measured here 2026-11-12, not in REPORT.md's sets): med3's window over the cut - 2 frames of the still with its sign, 1 of
# the next picture - reads the sign as burnt-in text (the "scene sign" false-alarm kind the report left to the main PC). Built as
# the report specifies; fetch's cut check (clean_offset) keeps such a cut out of the clips it hands over. Printed, not asserted
if callable(getattr(G, "overlay_more", None)):
    print(f"  note the still with a sign in its middle, then a cut: overlay_more -> {G.overlay_more(ss_, '')}")
check("the same credit on a static CAMERA shot (its grain moves: no frozen picture) is no still picture",
      callable(getattr(G, "_still_text", None)) and G._still_text(stills("cam_credit", [cred, B], [7.0, 2.5], noise=8)) is None)
check("a line about text / documents keeps it (DOC_WORDS)", G.overlay_reason(sc, "the document says so") is None)

print("3. a 3D render / architectural visualisation (the picture check's second opinion - fixed embeddings, no model)")
try:
    import torch
except ImportError:
    torch = None
if torch is None:
    skip("no torch on this PC")
else:
    RP = list(getattr(G, "RENDER_PROMPTS", ("a rendering of a proposed project", "an architectural visualization")))
    ALL = list(G.SLIDE_PROMPTS) + RP

    class _Fake:                                          # sigmoid(logit * exp(0) + 0): the logit is the image's own number
        logit_scale = torch.tensor(0.0)
        logit_bias = torch.tensor(0.0)

    def run(probs, line="", ws=0.0):
        """slide_prob with each wording's probability fixed (probs: wording -> p)"""
        lg = [math.log(max(probs.get(p, 1e-6), 1e-6) / (1 - max(probs.get(p, 1e-6), 1e-6))) for p in ALL]
        saved = G._load, G._image_emb, G._text_emb
        G._load = lambda: {"m": _Fake(), "p": None}
        G._image_emb = lambda M, path, fracs, cache=True: torch.tensor([lg])
        G._text_emb = lambda M, prompts: torch.stack([torch.nn.functional.one_hot(torch.tensor(ALL.index(p)), len(ALL)).float()
                                                      for p in prompts])
        env = os.environ.pop("YTA_NO_GATE", None)
        try:
            return G.slide_prob("x.mp4", ws, line)
        finally:
            G._load, G._image_emb, G._text_emb = saved
            if env is not None:
                os.environ["YTA_NO_GATE"] = env

    TOWN = "Stargate Abilene  Abilene Texas historic downtown Abilene Texas old downtown street small town Texas main street"
    r = run({RP[0]: 0.08}, TOWN, 0.0132)
    check(f"a render (0.08 'a rendering of a proposed project') for a line about the real town is refused ({r and r[1]})",
          bool(r) and bool(r[1]) and "3D render" in r[1])
    r = run({RP[-1]: 0.05}, TOWN, 0.0)
    check(f"...and by the other wording ('{RP[-1]}': 0.05)", bool(r) and bool(r[1]) and "3D render" in r[1])
    check("its slide probability stays the slide wordings' own (sources.json slide_p)", r is not None and r[0] < 0.001)
    check("a picture under the render bar passes (0.01: real streets, buildings and plazas scored at most 0.0034 here)",
          (run({RP[0]: 0.01}, TOWN) or (0, None))[1] is None)
    check("a line about the plan / a design / a model keeps it", all((run({RP[0]: 0.3}, l) or (0, None))[1] is None for l in (
        "the planned downtown plaza", "the architect's design", "a scale model of the campus", "a 3D rendering of the new terminal",
        "an animation of the reactor")))
    check("a commentary video's line (a work's trailer / gameplay / screenshot: CGI is the footage) keeps it",
          all((run({RP[0]: 0.3}, l) or (0, None))[1] is None for l in (
              "GTA 6 Vice City skyline official trailer", "GTA 6 police official screenshot", "Cyberpunk 2077 gameplay city")))
    check("a picture that shows the line better than it looks like a render keeps it (wanted 0.3 > render 0.08)",
          (run({RP[0]: 0.08}, TOWN, 0.3) or (0, None))[1] is None)
    r = run({G.SLIDE_PROMPTS[0]: 0.4}, TOWN, 0.0)
    check(f"a slide is still refused as a slide ({r and r[1]})", bool(r) and bool(r[1]) and r[1].startswith("slide / document page"))
    check("a line about documents / screens: no second opinion at all (as before)", run({RP[0]: 0.3}, "the document on the screen") is None)

print("4. the report's reproduced clips (third-party: research/qa/footage_1110/fixtures - skipped when absent)")
FIX = os.path.join(ROOT, "research", "qa", "footage_1110", "fixtures")


def pins(rel):
    try:
        m = json.load(open(os.path.join(FIX, rel), encoding="utf-8"))["files"]
    except (OSError, ValueError, KeyError):
        return {}
    return {k: (v["md5"] if isinstance(v, dict) else v) for k, v in m.items()}


PIN_S, PIN_R1 = pins(os.path.join("stills", "manifest.json")), pins("manifest.json")


def have(rel, pin):
    """the pinned file on this PC -> its path; absent -> skipped; there but changed (md5) -> a FAIL, never a quiet skip"""
    p = os.path.join(FIX, rel)
    if not os.path.exists(p) or not pin:
        skip(f"{rel} (not on this PC)")
        return None
    h = hashlib.md5()
    with open(p, "rb") as fh:
        for b in iter(lambda: fh.read(1 << 20), b""):
            h.update(b)
    if h.hexdigest() != pin:
        check(f"{rel} is the pinned file (md5 {h.hexdigest()} / {pin})", False)
        return None
    G.prefetch(p)
    return p


def S(name):
    return have(os.path.join("stills", name), PIN_S.get(name))


def R1(rel):
    return have(rel, PIN_R1.get("fixtures/" + rel))             # (the round-1 manifest names its files from research/qa/footage_1110)


# the misses, with the line words fetch checked them with (subject + the shot's searches)
for name, line, what in (
        ("ed4_cryoconite_caption_bar.mp4", "Ediacaran biota  Snowball Earth frozen globe Snowball Earth ice covered planet Earth "
         "covered in ice equator", "the redo's cryoconite photo with its caption bar (small print, a slow zoom)"),
        ("ed12_ginkgo_label_mark.mp4", "Ediacaran biota  Dickinsonia fossil White Sea Russia White Sea cliffs Russia Ediacaran biota "
         "White Sea fossils", "the redo's slideshow drawings with the 'Ginkgo Traces' mark"),
        ("ed14_credit_line.mp4", "Ediacaran biota  Ediacaran biota first animals Ediacaran biota extinction Ediacaran sea floor "
         "reconstruction", "the illustration with 'credit: Franz Anthony' along its top")):
    p = S(name)
    if p:
        r = G.overlay_reason(p, line)
        check(f"refused: {what} ({r})", bool(r))
M = None if os.environ.get("YTA_NO_GATE") else G._load()
p = S("sg4_render_plaza.mp4")
if p and not M:
    skip("the render check on the Stargate plaza render (no picture-check model here)")
elif p:
    r = G.slide_prob(p, 0.0132, "Stargate Abilene  Abilene Texas historic downtown Abilene Texas old downtown street small town Texas "
                     "main street")
    check(f"refused: the round-1 pick for 'historic downtown Abilene', a 3D render of a planned plaza ({r and r[1]})",
          bool(r) and bool(r[1]) and "3D render" in r[1])
    r = G.slide_prob(p, 0.0132, "Stargate Abilene  the planned downtown plaza")
    check("...kept for a line about the plan", r is not None and r[1] is None)
# what the line checks passed (both rounds) and the older projects' used clips that came closest to a new check
for rel in ("stills/ok_ed1_render_seafloor.mp4", "stills/ok_ed3_snowball_globe.mp4", "stills/ok_ed5_glacier.mp4",
            "stills/ok_ed6_bubbles.mp4", "stills/ok_ed10_mats.mp4", "stills/ok_ed13_mistaken_point.mp4", "stills/ok_sg1_ranch.mp4",
            "stills/ok_sg5_oracle_campus.mp4", "stills/ok_sg6_announcement.mp4", "stills/ok_sg9_campus.mp4",
            "stills/old_lj5_242_cockpit.mp4", "stills/old_lj5_12_drone.mp4",
            "projects/zz-fl-ediacaran/media/shot_11.mp4", "projects/zz-fl-stargate/media/shot_4.mp4"):
    p = S(rel[7:]) if rel.startswith("stills/") else R1(rel)
    if p:
        r = G.overlay_reason(p, "") or G.slide_reason(p, "") or G.file_reason(p)
        if M:
            r = r or (G.slide_prob(p, 0.0, "") or (0, None))[1]
        check(f"passes, as the line check / the finished video passed it: {rel}" + (f" ({r})" if r else ""), r is None)
for name in ("ok_ed2_fossil.jpg", "ok_ed7_fossils.jpg", "ok_ed8_charnia.jpg", "ok_ed9_dickinsonia.jpg"):
    p = S(name)
    if p:
        r = G.graphic_reason(p, "")
        check(f"a photo the line check passed still passes: {name}" + (f" ({r})" if r else ""), r is None)

import shutil
shutil.rmtree(TMP, ignore_errors=True)
print(f"\n{ok} ok, {bad} failed" + (f", {skipped} SKIPPED (reproduced files / the model not on this PC)" if skipped else
                                    (" - ALL OK" if not bad else "")))
sys.exit(1 if bad else 0)
