"""Selftest: in a Viet Documentary (hook doc) render the narration right after a real clip plays AFTER the clip, never inside its
window (studio/hookdoc.py, the picture side of report mw6f22am).

    .venv\\Scripts\\python.exe tools\\hookdoc_seam_selftest.py         -> "ALL OK (N checks)" or the first failed check
    .venv\\Scripts\\python.exe tools\\hookdoc_seam_selftest.py --module <a copy of hookdoc.py>   the same checks on that copy
                                                                     (the code before this fix fails them)

The woven hook plays a real clip BETWEEN two back-to-back voice-over ranges: ["vo", 0, 11.8], ["clip", ...], ["vo", 11.8, ...].
Project.out_t took the FIRST range within 0.01 s of a voice-over time, so the seam VO 11.8 went to the range before the clip (its
very end) = the clip's START: build() drew the first narration shot after every such clip inside the clip's window, the same span
after the clip rendered black (5.5 s over the 5 seams of the diagnosis's member-shaped edit), and a fact pill on a seam showed on
the clip. A line heard twice (a teaser) lost its second telling the same way: those shots were drawn over the first telling. Now
out_t takes the range that PLAYS v first (a <= v < b), then the old tolerance, and build() puts every shot piece at its own
range's output start (o + s0 - va). studio/sounddesign.py's _hd_out / _hookdoc_items mirror both, so the sound designer's brief
lists every shot and pill where the render shows it (section 3).

The fixture (written by hand below, its truth too): an 84.1 s edit - a cold-open teaser (VO 40-44, heard again in its place), clip
c1, VO 0-11.8, clip c2, VO 11.8-30 (the woven seam VO 11.8: a shot runs across it), VO 33-50 (VO 30-33 cut from the edit, no clip
between), clip c3, VO 50-64 (a chapter card starts ON that seam), framed panels and a torn-paper wipe inside the ranges, pills on
both seams and in the cut line, a channel credit on every film and clip.
No ffmpeg, no render, nothing written into the repo: the module's ROOT points at a temp folder (its projects/ is there), the media
steps are stubbed (the clip / footage cuts, the page's media copies, the master track) and the real build() writes the page whose
<video>, pill and credit timings are checked.
"""
import contextlib, io, json, os, re, shutil, sys, tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
os.environ["YTA_NO_AUTO_SFX"] = "1"                                # no automatic whoosh / pop on the page (not what is tested)

import studio                                                      # noqa: E402,F401  (the licence check)
if "--module" in sys.argv:                                         # a copy of hookdoc.py (the code before this fix fails)
    import importlib.util
    SRC = os.path.abspath(sys.argv[sys.argv.index("--module") + 1])
    _sp = importlib.util.spec_from_file_location("hookdoc_under_test", SRC)
    HD = importlib.util.module_from_spec(_sp); _sp.loader.exec_module(HD)
else:
    from studio import hookdoc as HD                               # noqa: E402
    SRC = HD.__file__
from studio import motion as M                                     # noqa: E402
from studio import sounddesign as SDN                              # noqa: E402

TMP = tempfile.mkdtemp(prefix="hookdoc_seam_selftest_")
HD.ROOT = TMP                                                      # P() -> TMP/projects/<slug> (it reads ROOT at call time)
SDN.P = lambda slug, *a: os.path.join(TMP, "projects", SDN._proj(slug), *a)


class _Enc:                                                        # studio.enc: the clip / footage cuts (ffmpeg) are not run
    @staticmethod
    def run(args, check=True):
        return None

    @staticmethod
    def v():
        return []


HD.ENC = _Enc
HD.Project.master = lambda self, dst: None                         # the master track join (ffmpeg)
HD.Project._film_len = lambda self, film: 0.0                      # ffprobe of a pool film (there is none here)
M.Ctx.media = lambda self, src: "media/" + os.path.basename(src)   # the page's media copy / re-encode: the cut's own name is kept

# ------------------------------------------------------------------ the hook doc (every truth below is written by hand)
SLUG = "hd-seam"
EDIT = [["vo", 40.0, 44.0],                   # output 0-4: the cold-open teaser - VO 40-44 is heard again in its place later
        ["clip", "c1", 2.0, 8.0, True],        # output 4-10
        ["vo", 0.0, 11.8],                     # output 10-21.8
        ["clip", "c2", 0.0, 7.1, True],        # output 21.8-28.9: the woven hook - the ranges before and after it are back to back
        ["vo", 11.8, 30.0],                    # output 28.9-47.1
        ["vo", 33.0, 50.0],                    # output 47.1-64.1: VO 30-33 is cut from the edit (no clip between)
        ["clip", "c3", 5.0, 11.0, False],      # output 64.1-70.1: a second woven seam (VO 50.0), burned-in captions
        ["vo", 50.0, 64.0]]                    # output 70.1-84.1
END = 84.1
T0 = [0.0, 4.0, 10.0, 21.8, 28.9, 47.1, 64.1, 70.1]               # every edit piece's output start
CLIPS = [(4.0, 10.0), (21.8, 28.9), (64.1, 70.1)]                 # the real clips' output windows
SHOTS = [[0.0, "fa", 10.0],                                        # 0  VO 0-8
         [8.0, "fb", 20.0],                                        # 1  VO 8-16: the seam VO 11.8 splits it (clip c2 between)
         [16.0, "FRAME", ["fc@5", "fd@9"]],                        # 2  VO 16-24: 2 framed panels
         [24.0, "fa", 30.0],                                       # 3  VO 24-31: VO 30-31 is cut
         [31.0, "fc", 40.0],                                       # 4  VO 31-38: starts in the cut line, heard from VO 33
         [38.0, "fd", 50.0],                                       # 5  VO 38-42: VO 40-42 is in the teaser too
         [42.0, "fa", 70.0],                                       # 6  VO 42-50: VO 42-44 is in the teaser too
         [50.0, "CHAPTER", ["fb@60", "The second file"]],          # 7  VO 50-55: a chapter card ON the seam VO 50.0 (clip c3 before)
         [55.0, "fc", 80.0],                                       # 8  VO 55-59 (+0.6 s under the torn wipe)
         [59.0, "TORN", ["fd@30"]]]                                # 9  VO 59-64: torn-paper wipe
# every narration piece on the render's clock: (shot, output from, output to) - each range draws its own pieces of the shots in it
PIECES = [(5, 0.0, 2.0), (6, 2.0, 4.0),                            # the teaser VO 40-44
          (0, 10.0, 18.0), (1, 18.0, 21.8),                        # VO 0-11.8
          (1, 28.9, 33.1), (2, 33.1, 41.1), (3, 41.1, 47.1),       # VO 11.8-30, right AFTER clip c2 (shot 1 goes on)
          (4, 47.1, 52.1), (5, 52.1, 56.1), (6, 56.1, 64.1),       # VO 33-50 (VO 40-44 told again: 54.1-58.1)
          (7, 70.1, 75.1), (8, 75.1, 79.7), (9, 79.1, 84.1)]       # VO 50-64, right AFTER clip c3
PILLS = [[5.0, 2.0, "1933"], [11.8, 2.5, "SEAM ONE"], [31.5, 2.0, "CUT LINE"], [50.0, 2.0, "SEAM TWO"]]
PILL_AT = {"1933": 15.0, "SEAM ONE": 28.9, "SEAM TWO": 70.1}       # the pill in the cut line is never drawn
CREDITS = {"fa": "Film A", "fb": "Film B", "fc": "Film C", "fd": "Film D", "c1": "News One", "c2": "Pod Two", "c3": "Archive Three"}
FOOTAGE = {"Film A", "Film B", "Film C", "Film D"}                 # the narration footage's channel credits (the rest: the clips')

N = [0]


def ok(cond, what, detail=""):
    N[0] += 1
    if not cond:
        print(f"FAILED: {what}" + (f"\n  {str(detail)[:1500]}" if detail != "" else ""))
        raise SystemExit(1)
    print(f"  ok  {what}")


def near(a, b, tol=0.002):
    return a is not None and abs(a - b) <= tol


VID = re.compile(r'<video id="[^"]+" class="[^"]*" data-start="(-?[\d.]+)" data-duration="([\d.]+)" data-track-index="\d+"[^>]*?\bsrc="([^"]+)"')
CUT = re.compile(r"s(\d{3})_\d+(?:_t)?(?:_\d)?_[0-9a-f]{8}\.mp4$")   # a narration piece's cut: s<shot>_<VO s>[_t][_<panel>]_<hash>
BOX = r'data-start="(-?[\d.]+)" data-duration="([\d.]+)" data-track-index="{}" style=""><div class="{}"[^>]*>(?:<i></i>)?([^<]*)</div>'


def page(html):
    """what the built page shows: (real clip windows, narration pieces [(shot, from, to)], other videos, pills {text: from},
    channel credit boxes [(text, from, to)]) - the framed panels of one shot are one piece"""
    clips, pieces, other = set(), set(), []
    for a, d, src in VID.findall(html):
        a, b, name = round(float(a), 2), round(float(a) + float(d), 2), os.path.basename(src)
        m = CUT.match(name)
        if name.startswith("clip_"):
            clips.add((a, b))
        elif m:
            pieces.add((int(m.group(1)), a, b))
        else:
            other.append(name)
    pills = {t: round(float(a), 2) for a, d, t in re.findall(BOX.format(18, "hdpillb"), html)}
    creds = [(t, round(float(a), 2), round(float(a) + float(d), 2)) for a, d, t in re.findall(BOX.format(17, "hdcred"), html)]
    return sorted(clips), sorted(pieces), other, pills, creds


def black(spans, end):
    """the output spans that no real clip and no narration footage covers (the page's background: black)"""
    out, t = [], 0.0
    for a, b in sorted(spans):
        if a > t + 0.05:
            out.append((round(t, 2), round(a, 2)))
        t = max(t, b)
    return out + ([(round(t, 2), round(end, 2))] if end > t + 0.05 else [])


def main():
    print(f"testing {SRC}")
    os.makedirs(HD.P(SLUG))
    with open(HD.P(SLUG, "edit.json"), "w", encoding="utf-8") as f:
        json.dump({"vo": "in/vo.mp3", "credits": CREDITS, "edit": EDIT, "shots": SHOTS, "pills": PILLS}, f, indent=1)
    pj = HD.Project(SLUG)

    # -------------------------------------------------------------- 1. out_t
    print("1. Project.out_t: a voice-over time on the render's clock")
    ok(near(pj.end, END) and [round(o, 2) for o in pj.t0] == T0, f"the edit: {END} s; teaser, clip c1, VO 0-11.8, clip c2, VO 11.8-30, "
       "VO 33-50, clip c3, VO 50-64 from " + " / ".join(f"{o:g}" for o in T0) + " s", (pj.end, pj.t0))
    ok(near(pj.out_t(11.8), 28.9), "the seam VO 11.8 (clip c2 between two back-to-back ranges) plays right AFTER clip c2: 28.90 "
       "(out_t gave the clip's first frame, 21.80)", pj.out_t(11.8))
    ok(near(pj.out_t(50.0), 70.1), "the 2nd seam VO 50.0 plays right after clip c3: 70.10 (it gave 64.10, on the clip)", pj.out_t(50.0))
    ok(near(pj.out_t(11.79), 21.79) and near(pj.out_t(49.99), 64.09) and near(pj.out_t(5.0), 15.0),
       "a hair before a seam is still the range before the clip (VO 11.79 -> 21.79, VO 49.99 -> 64.09); VO 5.0 -> 15.00",
       [pj.out_t(v) for v in (11.79, 49.99, 5.0)])
    ok(near(pj.out_t(64.0), 84.1) and near(pj.out_t(32.995), 47.095, 0.0005), "the 0.01 s tolerance still holds: the narration's last "
       "instant (VO 64.0 -> 84.10) and a hair before a range's start (VO 32.995 -> 47.095)", [pj.out_t(v) for v in (64.0, 32.995)])
    ok(pj.out_t(31.5) is None and pj.out_t(30.5) is None, "a line cut from the edit (VO 30-33): None - no pill, no shot there",
       [pj.out_t(v) for v in (31.5, 30.5)])

    # -------------------------------------------------------------- 2. build
    print("2. build(): the page it writes (the real build, its media steps stubbed)")
    log = io.StringIO()
    try:
        with contextlib.redirect_stdout(log):
            end = HD.build(SLUG)
    except Exception:
        print(log.getvalue())
        raise
    with open(HD.P(SLUG, "hf", "index.html"), encoding="utf-8") as f:
        clips, pieces, other, pills, creds = page(f.read())
    shot = lambda *ks: [x for x in pieces if x[0] in ks]
    ok(near(end, END) and clips == CLIPS and not other, f"the page: {END} s, the 3 real clips on their own windows, every other <video> "
       "a narration piece", (end, clips, other, log.getvalue()[-600:]))
    ok(shot(1) == [(1, 18.0, 21.8), (1, 28.9, 33.1)], "the first narration shot after clip c2 (shot 1 goes on from VO 11.8) plays when "
       "the clip ends: 28.90-33.10 (it was drawn inside the clip from 21.80, and 28.90-33.10 was black)", shot(1))
    ok(shot(7) == [(7, 70.1, 75.1)], "the chapter card ON the seam VO 50.0 opens right after clip c3: 70.10-75.10 (it was drawn inside "
       "the clip from 64.10, and 70.10-75.10 was black)", shot(7))
    ok(shot(5, 6) == [(5, 0.0, 2.0), (5, 52.1, 56.1), (6, 2.0, 4.0), (6, 56.1, 64.1)], "a line heard twice (the teaser VO 40-44): each "
       "telling shows its own footage (shot 6's second telling was drawn over the teaser from 2.00, and 56.10-64.10 was black)", shot(5, 6))
    ok(pieces == sorted(PIECES), f"every narration piece at its own range's output time ({len(PIECES)} pieces, written by hand)",
       {"page only": sorted(set(pieces) - set(PIECES)), "missing": sorted(set(PIECES) - set(pieces))})
    inside = [(x, c) for x in pieces for c in clips if x[1] < c[1] - 0.05 and x[2] > c[0] + 0.05]
    ok(not inside, "no narration footage inside a real clip's window", inside)
    holes = black(clips + [(a, b) for _, a, b in pieces], end)
    ok(not holes, f"no black: from 0 to {END} s every moment shows a real clip or narration footage", holes)
    ok(pills == PILL_AT, "fact pills: one on a seam shows right after its clip (28.90, 70.10 - on the clip before), 1933 at 15.00, the "
       "one in the cut line is left out", pills)
    over = [(t, a, b) for t, a, b in creds if t in FOOTAGE and any(a < c[1] - 0.05 and b > c[0] + 0.05 for c in clips)]
    ok(not over and sorted(t for t, a, b in creds if t not in FOOTAGE) == ["Archive Three", "News One", "Pod Two"],
       "no footage credit box over a real clip (only the clip's own channel credit shows there)", over or creds)

    # -------------------------------------------------------------- 3. the sound pass mirrors it
    print("3. the sound pass reads the same timeline (studio/sounddesign.py _hd_out / _hookdoc_items)")
    ok(callable(getattr(SDN, "_hd_out", None)) and callable(getattr(SDN, "_hookdoc_items", None)),
       "studio/sounddesign.py has the hook doc mirror (_hd_out, _hookdoc_items)")
    hd = SDN._hookdoc(SLUG)
    ok(hd is not None and [(a, b, round(o, 2)) for a, b, o in hd["vo"]] == [(40.0, 44.0, 0.0), (0.0, 11.8, 10.0), (11.8, 30.0, 28.9),
                                                                            (33.0, 50.0, 47.1), (50.0, 64.0, 70.1)],
       "it reads the same 5 voice-over ranges on the same output starts", hd and hd["vo"])
    vo = [(e[1], e[2]) for e in EDIT if e[0] == "vo"]
    cases = sorted({x + dx for a, b in vo for x in (a, b) for dx in (0.0, -0.005, 0.005, -0.01, 0.01, -0.011, 0.011)}
                   | {float(s[0]) for s in SHOTS} | {float(p[0]) for p in PILLS} | {41.0, 42.0, 43.99, 31.0, 31.5, 32.0, 64.02, -0.02})
    mine = lambda v: None if pj.out_t(v) is None else round(pj.out_t(v), 3)
    bad = [(v, mine(v), SDN._hd_out(hd["vo"], v)) for v in cases if mine(v) != SDN._hd_out(hd["vo"], v)]
    ok(not bad, f"_hd_out = Project.out_t on all {len(cases)} voice-over times of this edit (both seams, every range edge and +-5 / 10 / "
       "11 ms, the cut line, the teaser, every shot and pill)", bad)
    E, info, eng = SDN._hookdoc_items(SLUG, hd)
    listed = sorted((int(i), round(t, 2)) for t, k, w in E for i in re.findall(r"\bshot (\d+) ", w))
    shown = sorted((i, a) for i, a, _ in pieces)
    ok(eng == "hookdoc" and listed == shown, f"the brief lists every narration shot piece where the page shows it ({len(shown)}: the "
       "first shot after each clip, both tellings of the teaser)", {"brief only": sorted(set(listed) - set(shown)),
                                                                     "page only": sorted(set(shown) - set(listed))})
    bp = {re.search(r"fact pill '([^']*)'", w).group(1).upper(): round(t, 2) for t, k, w in E if "fact pill '" in w}
    bc = sorted(round(t, 2) for t, k, w in E for _ in re.findall(r"REAL CLIP \S+", w))
    ok(bp == pills and bc == [a for a, _ in clips], "...and every fact pill and REAL CLIP there too (a pill on a seam right after its "
       "clip, in both)", {"brief pills": bp, "page pills": pills, "brief clips": bc})
    print(f"ALL OK ({N[0]} checks)")


if __name__ == "__main__":
    try:
        main()
    finally:
        shutil.rmtree(TMP, ignore_errors=True)
