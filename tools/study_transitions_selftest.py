"""CUT, DISSOLVE OR DIP - the shot study's transitions (studio/doc3d/study.py: app.reaper study, the Channel Analyzer's study step and
the 3D Doc look clone read it). 2026-11-16, the Gaming Docs live test: the report said "cuts 79 %, dissolves 21 %" on a channel that
only cuts hard, and app.reaper show passed that mix into the STYLE plan - every "dissolve" was a camera move inside an animated
graphic, a card changing on the same shot or moving footage. Since then a dissolve is a cross-fade between two DIFFERENT shots: the
frames before and after differ as scenes AND every frame between is a mix of them.

  .venv\\Scripts\\python.exe tools\\study_transitions_selftest.py      -> "ALL OK (N checks)" or the failed checks (exit 1)

Synthetic clips made by ffmpeg in a temp folder (no network, no picture model), each read by the study itself (S.analyse):
1. two different clips cross-faded (xfade=fade) over 0.5 s and 1.0 s -> one dissolve, no cut
2. the same two clips hard cut -> one cut, no dissolve; faded through black -> one dip; cut into a black title card and out -> 2 cuts
3. over ONE clip: a card that fades and slides in (a zooming picture under it), a card that pops in, a slow zoom of a still -> no
   dissolve (the zoom: no cut either; a big card's entrance stays a cut of this study - the channel analysis tells pop-ins apart)
4. _is_dissolve on the frames themselves: why a run is or is not a cross-fade
"""
import os, shutil, subprocess, sys, tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
import studio                                                   # noqa: E402,F401  (the licence check)
from studio.doc3d import study as S                             # noqa: E402

TMP = tempfile.mkdtemp(prefix="study_transitions_selftest_")
N, BAD = [0], []
SZ, R = "640x360", 25
A_SRC = f"testsrc2=s={SZ}:r={R}"                                # a moving test picture
B_SRC = f"mandelbrot=s={SZ}:r={R}"                              # another one, nothing alike (a slow fractal zoom)


def ok(cond, what):
    N[0] += 1
    print(("ok   " if cond else "FAIL ") + what)
    if not cond:
        BAD.append(what)


def ff(out, args):
    subprocess.run(["ffmpeg", "-v", "error", "-y"] + args + ["-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p",
                                                            "-an", out], check=True, capture_output=True)
    return out


def kinds(clip):
    shots = S.analyse(clip, os.path.join(TMP, os.path.splitext(os.path.basename(clip))[0]))
    return [s["in"] for s in shots[1:]], shots


try:
    p = lambda nm: os.path.join(TMP, nm)
    ff(p("a.mp4"), ["-f", "lavfi", "-i", A_SRC, "-t", "4"])
    ff(p("b.mp4"), ["-f", "lavfi", "-i", B_SRC, "-t", "4"])
    print("1. cross-fades between two different clips")
    for d in (0.5, 1.0):
        clip = ff(p(f"xfade_{d}.mp4"), ["-i", p("a.mp4"), "-i", p("b.mp4"), "-filter_complex",
                                       f"[0][1]xfade=transition=fade:duration={d}:offset={4 - d - 1}"])
        k, sh = kinds(clip)
        at = [s["start"] for s in sh[1:]]
        ok(k == ["dissolve"], f"xfade fade {d} s: one dissolve {k} at {at} s")
    print("2. a hard cut, a dip to black")
    k, sh = kinds(ff(p("cut.mp4"), ["-i", p("a.mp4"), "-i", p("b.mp4"), "-filter_complex", "[0][1]concat=n=2:v=1:a=0"]))
    ok(k == ["cut"], f"a hard cut: one cut {k}")
    k, sh = kinds(ff(p("dip.mp4"), ["-i", p("a.mp4"), "-i", p("b.mp4"), "-f", "lavfi", "-i", f"color=c=black:s={SZ}:r={R}:d=0.5",
                                     "-filter_complex", "[0]fade=t=out:st=3.4:d=0.6[x];[1]fade=t=in:st=0:d=0.6[y];[x][2][y]concat=n=3:v=1:a=0"]))
    ok(k == ["dip"], f"through black: one dip {k}")
    k, sh = kinds(ff(p("blackcard.mp4"), ["-i", p("a.mp4"), "-f", "lavfi", "-i", f"color=c=black:s={SZ}:r={R}:d=1.2", "-i", p("b.mp4"),
                                          "-filter_complex", "[1]drawbox=x=220:y=165:w=200:h=24:c=0x202020@1:t=fill[c];[0][c][2]concat=n=3:v=1:a=0"]))
    ok(k == ["cut", "cut"], f"a hard cut into a black title card and out of it: two cuts, no dip {k}")
    print("3. one clip with a graphic over it - never a dissolve")
    card = ("color=c=0xF5F3EA:s=400x180:r=25:d=5,format=rgba,drawbox=x=24:y=30:w=330:h=10:c=0x303030@1:t=fill,"
            "drawbox=x=24:y=60:w=300:h=10:c=0x303030@1:t=fill,drawbox=x=24:y=90:w=340:h=10:c=0x303030@1:t=fill,"
            "drawbox=x=24:y=120:w=200:h=12:c=0xDED46F@1:t=fill")
    k, sh = kinds(ff(p("card_in.mp4"), ["-f", "lavfi", "-i", f"{B_SRC}:end_scale=0.01", "-f", "lavfi", "-i", card, "-filter_complex",
                                         "[1]fade=t=in:st=1.5:d=0.8:alpha=1[c];[0][c]overlay=x='if(lt(t,1.5),-400,min(120,-400+(t-1.5)*700))':y=90",
                                         "-t", "5"]))
    ok("dissolve" not in k, f"a card fading + sliding in over one clip (a zooming picture under it): no dissolve {k}")
    k, sh = kinds(ff(p("pop.mp4"), ["-f", "lavfi", "-i", f"{A_SRC}", "-f", "lavfi", "-i", card, "-filter_complex",
                                     "[0][1]overlay=x=120:y=90:enable='gte(t,2)'", "-t", "5"]))
    ok("dissolve" not in k, f"a card popping in over one clip: no dissolve {k}")
    ff(p("still.png").replace(".png", "_src.mp4"), ["-f", "lavfi", "-i", f"{A_SRC}", "-t", "0.2"])
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", p("still_src.mp4"), "-frames:v", "1", p("still.png")], check=True, capture_output=True)
    k, sh = kinds(ff(p("zoom.mp4"), ["-loop", "1", "-i", p("still.png"), "-vf",
                                      f"zoompan=z='min(zoom+0.004,1.6)':d=125:s={SZ}:fps=25", "-t", "5"]))
    ok("dissolve" not in k and "cut" not in k, f"a slow zoom into one picture: no dissolve, no cut {k}")
    print("4. the test itself")
    F = [S.feats(f) for f in S.frames(p("xfade_1.0.mp4"), 10)]
    import numpy as np
    dh = [0.0] + [float(np.abs(F[i]["hist"] - F[i - 1]["hist"]).sum()) for i in range(1, len(F))]
    i0 = max(range(len(dh)), key=lambda i: dh[i])
    yes, why = S._is_dissolve(F, max(1, i0 - 4), min(len(F) - 1, i0 + 5))
    ok(yes and why == "a cross-fade", f"_is_dissolve on the 1 s cross-fade: {why}")
    F = [S.feats(f) for f in S.frames(p("card_in.mp4"), 10)]
    yes, why = S._is_dissolve(F, 15, 23)
    ok(not yes and why != "a cross-fade", f"_is_dissolve on the card's entrance: no - {why}")
finally:
    shutil.rmtree(TMP, ignore_errors=True)
print(f"\n{'ALL OK' if not BAD else 'FAILED: ' + str(len(BAD)) + ' of'} ({N[0]} checks)")
sys.exit(1 if BAD else 0)
