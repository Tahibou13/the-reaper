"""Still-image moves (studio/stillmotion.py - handoff item 8, the image study's MOTION_LIBRARY_SPEC section 6 steps 1-2): the named
eases (kb, stepN_<ease>) on the pages and in premiere._ease, the movement dict and its templates (the DOC-CALM set), the resolution
guard, the picker (never the same move twice in a row), hf_build's page, the Premiere / CapCut keyframes of the same move, the
portrait-inset mirror, the per-shot burn flag, the image-first plan flag and slice keeping the picks in plan.json. Papa Tahibou TALL's basic Ken
Burns (2026-11-16): portraits tilt (a sharp flagged cover instead of its card), wide pictures pan, the landscapes' 42 / 25 / 25 / 8
mix (no pull-out cap), the guard on a tilt / pan's spare pixels, and the SAME tilt / pan on the page and in the Premiere / CapCut /
Fast export (premiere.Page as the browser draws the <img> box = premiere._lf_cam, frame by frame).

   .venv\\Scripts\\python.exe tools\\still_moves_selftest.py     -> "ALL OK (N checks)" or every failed check
   (no network; small projects in a temp folder, never in projects/; node + the vendored GSAP, when they are on the PC, check the
   page's named eases against the Python ones)"""
import contextlib, io, json, math, os, random, re, shutil, struct, subprocess, sys, tempfile, types, wave

sys.dont_write_bytecode = True
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
with contextlib.redirect_stdout(io.StringIO()):
    from studio import stillmotion as SM, hf_build as HB, premiere as PR, motion as M, plan_gemini as PG, plan_agents as PA   # noqa: E402
    from studio import capcut as CC, slice as SL                                                                               # noqa: E402

N, BAD = [0], []


def ok(cond, what):
    N[0] += 1
    if not cond:
        BAD.append(what)
    print(("  ok   " if cond else "  FAIL ") + what)


def near(a, b, tol):
    return abs(float(a) - float(b)) <= tol


W, H = 1920, 1080
GSAP = os.path.join(ROOT, "library", "vendor", "gsap-3.14.2", "gsap.min.js")
NODE = shutil.which("node")

# ------------------------------------------------------------------ 1. the named eases
print("named eases:")
ok(SM.kb(0) == 0 and near(SM.kb(1), 1, 1e-12) and near(SM.kb(0.5), 0.5, 1e-12), "kb runs 0 -> 1 through 0.5 at the middle")
d = lambda f, u, h=1e-6: (f(u + h) - f(u - h)) / (2 * h)
ok(near(d(SM.kb, 0.5), 1.257, 0.002) and near(d(SM.kb, 1e-5), 0.55, 0.002) and near(d(SM.kb, 1 - 1e-5), 0.55, 0.002),
   f"kb = 0.55 linear + 0.45 sine.inOut: the middle at 1.26x the mean speed, the ends at 0.55x ({d(SM.kb, 0.5):.3f} / {d(SM.kb, 1e-5):.3f})")
grid = [i / 40 for i in range(41)]
ok(all(near(PR._ease("kb")(u), SM.kb(u), 1e-12) for u in grid), "premiere._ease knows kb (no cubic-out fallback)")
p2o = lambda p: 1 - (1 - p) ** 3
ok(all(near(PR._ease("step4_power2out")(u), p2o(math.floor(u * 4) / 4), 1e-12) for u in grid),
   "premiere._ease step4_power2out = power2.out on 4 time steps (stop-motion holds)")
ok(PR._ease("step3_none")(0.7) == 2 / 3 and PR._ease("step3_none")(0.3) == 0.0 and PR._ease("step3_none")(1.0) == 1.0,
   "step3_none holds 0 / 1/3 / 2/3, lands on 1")
ok(all(near(PR._ease("step7_power1in")(u), (math.floor(u * 7) / 7) ** 2, 1e-12) for u in grid), "step7_power1in")
ok(all(near(PR._ease("step5_kb")(u), SM.kb(math.floor(u * 5) / 5), 1e-12) for u in grid), "step5_kb (the kb curve stepped)")
names = [f"step{n}_{e}" for n in range(2, SM.STEP_MAX + 1) for e in SM.STEP_EASES]
cub = lambda u: 1 - (1 - u) ** 3
fell = [x for x in names if all(near(PR._ease(x)(u), cub(u), 1e-9) for u in grid) and x != "step2_power2out"]
ok(len(names) == 11 * 23 and not fell, f"every one of the {len(names)} stepN_<ease> names is parsed by the export (none falls back to cubic-out)")
ok(near(PR._ease("elastic.out")(0.5), cub(0.5), 1e-12) and near(PR._ease("power2.inOut")(0.25), 0.0625, 1e-12),
   "the other GSAP eases parse as before (an unknown one still falls back to cubic-out)")
ok("registerEase('kb'" in SM.EASES_JS and "registerEase('step'+n+'_'+k" in SM.EASES_JS and "=>" not in SM.EASES_JS,
   "the page script registers kb + every stepN_<ease> by NAME (gsap.registerEase, no arrow functions)")
js_bad = re.search(r"ease:\s*(?:function|\()", SM.move_js("#x", SM.resolve({"move": "still_push_drift"}, 0, 4)))
ok(not js_bad, "a move's tween names its ease (never a JS function as ease)")
mp = M.page(types.SimpleNamespace(theme={"css": "", "faces": []}, accent="#fff", hf=tempfile.mkdtemp(prefix="sm_mp_"), els=[], js=[]), 3.0)
ok(SM.EASES_JS in mp and mp.index(SM.EASES_JS) < mp.index("const tl = gsap.timeline"), "motion.page registers them before its timeline")
if NODE and os.path.isfile(GSAP):
    js = ("const g=require(" + json.dumps(GSAP) + ");global.gsap=g.gsap||g.default||g;" + SM.EASES_JS +
          "const N=" + json.dumps(["kb"] + names + ["expo.in", "expo.out", "expo.inOut"]) + ";"
          "const U=" + json.dumps(grid) + ";const out={};N.forEach(n=>{const f=gsap.parseEase(n);out[n]=U.map(u=>f(u));});"
          "const o={v:1.1};const tl=gsap.timeline({paused:true});tl.fromTo(o,{v:1.1},{v:1.21,duration:4,ease:'kb'},0);tl.seek(1);out.tw=o.v;"
          "console.log(JSON.stringify(out));")
    r = subprocess.run([NODE, "-e", js], capture_output=True, text=True, timeout=60)
    try:
        got = json.loads(r.stdout.strip().splitlines()[-1])
    except (ValueError, IndexError):
        got = {}
    bad = [n for n in ["kb"] + names + ["expo.in", "expo.out", "expo.inOut"]
           if not got.get(n) or any(not near(a, PR._ease(n)(u), 1e-9) for a, u in zip(got[n], grid))]
    ok(got and not bad, f"real GSAP 3.14.2 (node): all {len(names) + 1} registered eases = the export's, value for value (GSAP's own Expo "
                        f"included) {bad[:5] or ''}")
    ok(got and near(got.get("tw", 0), 1.1 + 0.11 * SM.kb(0.25), 1e-5), f"a GSAP tween with ease:'kb' lands where the export's camera does ({got.get('tw')})")
else:
    print("  skip node / the vendored GSAP is not on this PC: the page's eases were not run in GSAP")

# ------------------------------------------------------------------ 2. the movement dict + the templates
print("the moves (the DOC-CALM set):")


def first_last(R):
    return SM.sample(R, R["segs"][0][0]), SM.sample(R, R["segs"][-1][0] + R["segs"][-1][1] + 1)


def covers(R, t):
    """the picture still covers the whole frame at t (no edge shows) - a tilt / pan's picture is its whole box (R["box"], centred)"""
    s, xp, yp = SM.sample(R, t)
    ox, oy = R["origin"][0] * W, R["origin"][1] * H
    tx, ty = xp / 100 * W, yp / 100 * H
    bw, bh = R.get("box") or (W, H)
    l, tp = (W - bw) / 2, (H - bh) / 2
    return (ox + s * (l - ox) + tx <= 0.5 and ox + s * (l + bw - ox) + tx >= W - 0.5 and oy + s * (tp - oy) + ty <= 0.5
            and oy + s * (tp + bh - oy) + ty >= H - 0.5)


def ok_try(fn, what):
    """a check that may not even run on an older stillmotion (a new move / function): its error is the FAIL"""
    try:
        cond = bool(fn())
    except Exception as e:                             # noqa: BLE001
        cond, what = False, f"{what} ({e.__class__.__name__}: {str(e)[:120]})"
    ok(cond, what)


R = SM.resolve({"move": "still_push_drift", "dir": "R"}, 2.0, 3.8)
(a0, x0, y0), (a1, x1, y1) = first_last(R)
ok(near(a1 / a0 - 1, 0.10, 1e-9) and near(a0, 1.10, 1e-9) and near(a1, 1.21, 1e-9),
   f"still_push_drift: 1.10 -> 1.21 = +10.0 % per clip (measured ref7 +10.0 %), whatever the clip length")
ok(near(x0 * a1 / a0 - x1, 9.3, 1e-3) and y0 == y1 == 0 and R["origin"] == (0.5, 0.5) and R["segs"][0][5] == "kb",
   "  ... the content at the frame centre drifts 9.3 %W on screen, as the study's tracker reads it (R: the camera goes right), "
   "origin centre, ease kb")
Rd = SM.resolve({"move": "still_push_drift", "dir": "D"}, 0, 3.8)
Rg = SM.resolve({"move": "still_push_drift", "dir": "UL"}, 0, 3.8)
h_ = round(9.3 / 2.1, 4)
ok(Rd["segs"][0][4] == (h_, -h_) and Rd["segs"][0][3] == (0, 0) and Rg["segs"][0][3] == (-h_, h_) and Rg["segs"][0][4] == (-h_, h_),
   "  ... D = 9.3 %H (5.2 %W) down the page; a diagonal does both")
ok(all(covers(SM.resolve({"move": "still_push_drift", "dir": dd}, 0, 3.8), t) for dd in SM.DIRS for t in (0, 0.5, 1.9, 3.0, 3.8)),
   "  ... no edge of the picture ever shows, in any of the 8 directions")
R = SM.resolve({"move": "still_push", "origin": [0.7, 0.3]}, 0, 2.8)
(a0, x0, y0), (a1, x1, y1) = first_last(R)
ok(near(a0, 1.0, 1e-9) and near(a1, 1.10, 1e-9) and x0 == x1 == 0 and R["origin"] == (0.7, 0.3) and covers(R, 1.4),
   "still_push: 1.00 -> 1.10 (+10 %), no drift, anchored on the subject (transform-origin), ease kb")
R = SM.resolve({"move": "still_pull"}, 0, 3.3)
(a0, _, _), (a1, _, _) = first_last(R)
ok(near(a0, 1.10, 1e-9) and near(a1, 1.0, 1e-9) and near(a1 / a0 - 1, -0.0909, 1e-4) and R["segs"][0][5] == "kb",
   "still_pull: 1.10 -> 1.00 = -9.1 %, kb, centred (ref7 @248.6 / @1062.4)")
R = SM.resolve({"move": "still_creep", "variant": "in"}, 0, 3.7)
ok(near(first_last(R)[1][0], 1.028, 1e-9) and R["segs"][0][5] == "none", "still_creep in: 1.00 -> 1.028 linear (ref7 median +2.8 %)")
R = SM.resolve({"move": "still_creep", "variant": "drift", "dir": "L"}, 0, 3.0)
R9 = SM.resolve({"move": "still_creep", "variant": "drift"}, 0, 9.0)
ok(R["segs"][0][3] == (-0.495, 0.495) and R["segs"][0][2] == (1.02, 1.02) and R["segs"][0][4] == (0, 0)
   and near(R9["segs"][0][3][0] - R9["segs"][0][3][1], 1.9, 1e-9) and covers(R9, 0) and covers(R9, 9),
   "still_creep drift: scale 1.02, 0.33 %W/s linear (capped at 1.9 %W so no edge shows)")
R = SM.resolve({"move": "still_settle", "variant": "callout"}, 10.0, 4.4)
R2 = SM.resolve({"move": "still_settle"}, 0.0, 2.0)
R3 = SM.resolve({"move": "still_settle", "dur": 1.6}, 0.0, 4.4)
ok(len(R["segs"]) == 2 and R["segs"][0][:3] == (10.0, 1.0, (1.04, 1.04)) and R["segs"][1][:3] == (11.0, 3.4, (1.04, 1.0015))
   and R["segs"][1][5] == "power4.out" and near(1.0015 / 1.04 - 1, -0.037, 0.0005)
   and R2["segs"][0][1] == 0.9 and near(R2["segs"][1][1], 1.1, 1e-9) and R3["segs"][1][:2] == (1.0, 1.6),
   "still_settle: holds 30 f at 1.04, then -3.7 % with power4.out until the cut (ref7's 5 callout settles, re-measured; a short "
   "clip holds at most 45 %; an explicit dur keeps its own length)")
R = SM.resolve({"move": "still_hold"}, 5.0, 4.0)
ok(SM.move_js("#s9", R) == 'tl.set("#s9",{scale:1,xPercent:0,yPercent:0},5.000);', "still_hold: locked at scale 1 from its start")
R = SM.resolve({"move": "still_push_drift", "dir": "L", "entrance": "settle"}, 0, 3.8)
ok(len(R["segs"]) == 2 and near(R["segs"][0][1], 8 / 30, 1e-4) and near(R["segs"][0][2][0], 1.10 * 1.04, 1e-4)
   and R["segs"][0][2][1] == 1.1 and R["segs"][0][5] == "power1.out" and near(R["segs"][1][0], 8 / 30, 1e-4)
   and near(R["segs"][1][1], 3.8 - 8 / 30, 1e-4),
   "entrance settle: x1.04 -> the push start in 8 f (power1.out, ref7's re-measured entrances), then the KB push over the rest")
js = SM.move_js("#s1", SM.resolve({"move": "still_push_drift", "dir": "R"}, 1.58, 3.8))
ok(js == 'tl.fromTo("#s1",{scale:1.1,xPercent:4.4286,yPercent:0},{scale:1.21,xPercent:-4.4286,yPercent:0,duration:3.800,ease:"kb"},1.580);',
   f"the GSAP line: {js}")
ok(SM.norm("still_hold") == {"move": "still_hold"} and SM.norm("zoom_in") is None and SM.norm({"move": "nope"}) is None
   and SM.name({"move": "still_pull"}) == "still_pull" and SM.name("pan_left") == "pan_left",
   "the movement dict: a name or {move, params}; the old cycle names stay old moves")

# Papa Tahibou TALL's basic Ken Burns for image shots (measured 2026-11-14 on DrZ2miNkC5M + mgn0fiqjoUw): portraits TILT, wide pictures PAN
print("the tilt / pan (Papa Tahibou TALL's basic Ken Burns for image shots):")
POR, PANO, LAND = (2000, 3000), (5000, 1600), (3000, 1688)


def travel(R, axis):
    """(px on screen the picture's centre travels along the axis, scale from, scale to) of a one-segment move"""
    a, d, (s0, s1), (x0, x1), (y0, y1), e = R["segs"][0]
    return abs((y1 - y0) / 100 * H if axis == "y" else (x1 - x0) / 100 * W), s0, s1


def end_y(R, f):
    """where (frame px from the top) the picture's point at fraction f of its height sits at the end of the move"""
    s, xp, yp = SM.sample(R, R["segs"][0][0] + R["segs"][0][1] + 1)
    bh = R["box"][1]
    return H / 2 + s * (f * bh - bh / 2) + yp / 100 * H


Rt = lambda mv, dur=4.0, size=POR: SM.resolve(mv, 0, dur, size)
ok_try(lambda: (lambda R: R["move"] == "still_tilt" and R["box"] == (1920.0, 2880.0) and travel(R, "y")[1:] == (1.0, 1.0)
                and near(travel(R, "y")[0], 0.06 * W * 4, 0.5) and R["segs"][0][3] == (0.0, 0.0) and R["segs"][0][5] == "kb"
                and all(covers(R, t) for t in (0, 1, 2, 3, 4)))(Rt({"move": "still_tilt", "dir": "D"})),
       "still_tilt on a 2000x3000 portrait: the WHOLE picture (box 1920x2880, its cover size), no zoom, ~6 %W a second along its "
       "height (24 %W = 461 px in 4 s), ease kb, no edge ever shows")
ok_try(lambda: (lambda d_, u_, r_, l_: d_["segs"][0][4][0] > d_["segs"][0][4][1] and u_["segs"][0][4][0] < u_["segs"][0][4][1]
                and r_["segs"][0][3][0] > r_["segs"][0][3][1] and l_["segs"][0][3][0] < l_["segs"][0][3][1])(
           Rt({"move": "still_tilt", "dir": "D"}), Rt({"move": "still_tilt", "dir": "U"}),
           Rt({"move": "still_pan", "dir": "R"}, size=PANO), Rt({"move": "still_pan", "dir": "L"}, size=PANO)),
       "  ... dir = where the CAMERA goes, as push_drift's (D: the picture slides up, U: down; a pan R: it slides left, L: right)")
ok_try(lambda: (lambda R: R["box"] == (3375.0, 1080.0) and travel(R, "x")[1:] == (1.0, 1.0) and near(travel(R, "x")[0], 0.04 * W * 4, 0.5)
                and all(covers(R, t) for t in (0, 2, 4)))(Rt({"move": "still_pan", "dir": "R"}, size=PANO)),
       "still_pan on a 5000x1600 panorama: across its own spare width (box 3375x1080), no zoom, ~4 %W a second (16 %W in 4 s)")
ok_try(lambda: (lambda R: near(travel(R, "x")[1], 1.16, 1e-4) and near(travel(R, "x")[0], 0.04 * W * 4, 0.5) and covers(R, 0)
                and covers(R, 4))(Rt({"move": "still_pan", "dir": "L"}, size=LAND)),
       "  ... on a 16:9 landscape (3000 px): scaled up just enough for its travel (1.16x), the same 4 %W a second")
ok_try(lambda: (lambda R: near(end_y(R, 0.2), H / 2, 0.6) and covers(R, 0) and covers(R, 4))(Rt({"move": "still_tilt", "dir": "U", "toward": 0.2})),
       '  ... "toward": the tilt ends ON its subject (a face at 20 % of the portrait\'s height lands on the frame centre)')
ok_try(lambda: near(SM.sample(Rt({"move": "still_tilt", "dir": "D", "toward": 0.0}), 0)[2] / 100 * H, (2880 - H) / 2, 0.6),
       "  ... a page (D, toward 0): it starts on the top of the page and reads down")
ok_try(lambda: near(travel(Rt({"move": "still_tilt", "speed": 3}), "y")[0], 0.03 * W * 4, 0.5)
       and near(travel(Rt({"move": "still_tilt"}, dur=3.0), "y")[0], 0.06 * W * 3, 0.5),
       '  ... its travel = speed x the shot\'s own length ("speed" in %W a second)')
ok_try(lambda: Rt({"move": "still_tilt"}, size=(1600, 2400))["amp"] == 0 and SM.guard_amp({"move": "still_tilt"}, (1600, 2400)) == 0
       and SM.static({"move": "still_tilt"}, (1600, 2400)) and not SM.static({"move": "still_tilt"}, POR),
       "  ... the 1.15x guard: a 1600 px wide portrait (cover already upscales it 1.2x) never tilts")
ok_try(lambda: (lambda R: near(travel(R, "x")[1] * SM.cover((1920, 1080)), 1.15, 1e-4) and near(R["amp"], 0.15 / 0.16, 2e-3))(
           Rt({"move": "still_pan"}, size=(1920, 1080))),
       "  ... a 1920 px landscape pans at most 1.15x (15 %W of the 16 %W its 4 s ask: amp 0.94, a little slower)")
worst_t, edge_t, moved_t = 0.0, [], 0
for size in ((2000, 3000), (1700, 2550), (1080, 1920), (2400, 2400), (5000, 1600), (3000, 1688), (1920, 1080), (1850, 1041),
             (2600, 1950), (4000, 1500), (1200, 1800)):
    for dur in (2.0, 4.0, 6.5):
        for m_ in ({"move": "still_tilt", "dir": "D"}, {"move": "still_tilt", "dir": "U", "toward": 0.1}, {"move": "still_pan", "dir": "R"},
                   {"move": "still_pan", "dir": "L", "toward": 0.9}):
            try:
                R = SM.resolve(m_, 0, dur, size)
            except Exception:                          # noqa: BLE001 - (an older stillmotion)
                continue
            if SM.max_scale(size) >= 1:
                worst_t = max(worst_t, max(max(sg[2]) for sg in R["segs"]) * SM.cover(size))
                moved_t += R.get("amp", 0) > 0.1 and bool(R.get("box"))
            if not all(covers(R, t) for t in (0, dur / 2, dur)):
                edge_t.append((size, dur, m_))
ok(worst_t <= 1.15 + 1e-4 and not edge_t and moved_t >= 100,
   f"tilts / pans on 11 picture sizes x 3 lengths: never past 1.15x of the source (worst {worst_t:.4f}), no edge shows {edge_t[:2]}, "
   f"and they really move wherever the guard leaves room ({moved_t} of the 108 on the 9 sharp sizes)")
ok_try(lambda: SM.origin_css(Rt({"move": "still_tilt"})) == "transform-origin:50.00% 50.00%;left:0.00px;top:-900.00px;width:1920.00px;"
       "height:2880.00px" and SM.origin_css(SM.resolve({"move": "still_push_drift"}, 0, 4, LAND)) == "transform-origin:50.00% 50.00%",
       "the page: a tilt's <img> is the whole picture at its cover size, centred (left / top / width / height) - every other move "
       "fills the frame as before")
ok_try(lambda: SM.move_js("#s3", Rt({"move": "still_tilt", "dir": "D"})) ==
       'tl.fromTo("#s3",{scale:1,xPercent:0,yPercent:8},{scale:1,xPercent:0,yPercent:-8,duration:4.000,ease:"kb"},0.000);',
       "  ... its GSAP line: yPercent of its OWN box (8 % of 2880 px = 230 px = 21.3 %H of the frame)")

# ------------------------------------------------------------------ 3. the resolution guard
print("the resolution guard (never upscaled more than 1.15x):")
pd = {"move": "still_push_drift"}
ok(SM.guard_amp(pd, (2320, 1305)) == 1.0 and SM.guard_amp(pd, (2030, 1142)) == 1.0 and SM.guard_amp(pd, (2000, 1125)) < 1.0,
   "push_drift's 1.21 is 1:1 from 2320 px wide and still fits whole from ~2020 px")
ok(near(SM.guard_amp(pd, (1850, 1041)), 0.51, 0.01) and SM.guard_amp(pd, (1800, 1013)) < SM.LOW_RES,
   f"under ~1850 px the guard leaves less than half the move ({SM.guard_amp(pd, (1850, 1041)):.2f} at 1850 px)")
ok(SM.guard_amp(pd, (1600, 900)) == 0.0 and SM.guard_amp(pd, (1600, 1200)) == 0.0, "a picture already upscaled past 1.15x: no move")
worst = 0.0
for size in ((1700, 956), (1850, 1041), (2000, 1125), (2200, 1400), (1400, 2400), (4000, 1500), (2600, 1950)):
    for mv in ({"move": "still_push_drift", "dir": "DR"}, {"move": "still_push"}, {"move": "still_pull"}, {"move": "still_settle"},
               {"move": "still_creep", "variant": "in"}, {"move": "still_push_drift", "entrance": "settle"},
               {"move": "still_tilt", "dir": "U"}, {"move": "still_pan", "dir": "L"}):
        R = SM.resolve(mv, 0, 4, size)
        top = max(max(sg[2]) for sg in R["segs"])
        if SM.max_scale(size) >= 1:
            worst = max(worst, top * SM.cover(size))
        ok_edges = all(covers(R, t) for t in (0, 0.1, 2, 4))
        if not ok_edges:
            ok(False, f"  edge shows: {mv} on {size}")
ok(worst <= 1.15 + 1e-4, f"every move on 7 picture sizes stays at or under 1.15x of the source (worst {worst:.4f}), no edge shows")
ok(SM.resolve(dict(pd, amp=0.5), 0, 4, (4000, 2250))["amp"] == 0.5 and SM.resolve(dict(pd, amp=1.0), 0, 4, (1850, 1041))["amp"] < 0.6,
   "the dict's amp only lowers the move; the file on disk always holds the guard (a smaller picture swapped in later)")

# ------------------------------------------------------------------ 4. the picker
print("the picker (spec section 4, DOC-CALM):")
INFO = {"w": 3000, "h": 1688, "aspect": 1.777, "faces": [], "face_share": 0.0, "subject": [0, 0, 3000, 1688], "subject_by": "centre",
        "kind": "photo"}


LAST = {}                                              # the last proj()'s sources + picture infos (again() picks on them)


def proj(specs, plan=None, step=4.0):
    shots, reg, infos = [], {}, {}
    for i, sp in enumerate(specs, 1):
        s = {"id": i, "start": step * (i - 1), "kind": sp.get("kind", "image"), "overlays": sp.get("ov", [])}
        for k_ in ("template", "movement", "beat", "layout", "hud"):
            if k_ in sp:
                s[k_] = json.loads(json.dumps(sp[k_]))
        shots.append(s)
        reg[str(i)] = {"kind": sp.get("src", "image"), "file": f"media/{i}.jpg", **sp.get("reg", {})}
        infos[f"media/{i}.jpg"] = sp.get("info", INFO)
    plan = dict(plan or {})
    LAST.update(reg=reg, infos=infos, plan=plan)
    n = SM.assign(shots, reg, plan, "projects/_none", info_of=lambda r: infos.get(r["file"]))
    return shots, n


def again(shots, **kw):
    """the picker run again on the same shots (as slice / --only run it on a plan.json that already holds its picks)"""
    infos = LAST["infos"]
    return SM.assign(shots, LAST["reg"], LAST["plan"], "projects/_none", info_of=lambda r: infos.get(r["file"]), **kw)


def mv(s):
    return SM.name(s.get("movement")) if s.get("movement") else None


OV = [{"type": "stat", "value": 3, "label": "x"}]
MIXN = ("still_push_drift", "still_pull", "still_pan", "still_creep")     # the landscapes' mix: push / pull / pan / gentle zoom
sh, n = proj([{}, {"ov": OV}, {"ov": [{"type": "lower_third", "text": "Capt. X"}]}, {"template": {"type": "part_callouts"}}])
ok(mv(sh[0]) in MIXN and [mv(s) for s in sh[1:]] == ["still_hold", "still_creep", "still_settle"] and n == 4,
   f"text on the still wins: clean -> the mix, an overlay -> hold, a name lower third -> creep in, a callout -> settle ({[mv(s) for s in sh]})")
sh, _ = proj([{"template": {"type": "callouts"}}, {"src": "video"}] * 10)
calls = [mv(s) for s in sh if s.get("movement")]
ok(calls.count("still_settle") == 2 and calls.count("still_hold") == 8, f"  ... a callout settles on 1 in 5 ({calls.count('still_settle')} of 10)")
sh, _ = proj([{"ov": OV}, {"ov": OV}, {"ov": OV}])
ok([mv(s) for s in sh] == ["still_hold"] * 3, "hold -> hold is the one repeat allowed: both carry text (ref7's 19 repeats)")
sh, _ = proj([{"info": dict(INFO, kind="document")}, {"kind": "screenshot"}, {"beat": "document"}])
ok(mv(sh[0]) == "still_push_drift" and sh[0]["movement"]["dir"] == "D" and sh[0]["movement"]["by"] == "document"
   and mv(sh[1]) == "still_push" and mv(sh[2]) == "still_push_drift" and sh[2]["movement"]["dir"] in ("DR", "DL"),
   "a document / screenshot pushes down the page (never twice the same move or direction in a row)")
face_r = dict(INFO, faces=[[2000, 300, 400, 400]], face_share=0.06, subject=[1880, 180, 640, 640], subject_by="face")
face_l = dict(face_r, subject=[300, 500, 640, 640])
sh, _ = proj([{"info": face_r}, {"src": "video"}, {"info": face_l}, {"info": face_l}])
ok(sh[0]["movement"]["dir"] == "R" and sh[2]["movement"]["dir"] == "L" and mv(sh[3]) == "still_push"
   and sh[3]["movement"]["origin"][0] < 0.5 and sh[3]["movement"]["by"] == "face",
   "a face >= 3 % of the frame: push_drift toward it (right face -> R, left -> L), or a push anchored on it")
PANO_I = dict(INFO, w=5000, h=1600, aspect=3.125)
sh, _ = proj([{"info": PANO_I}])
ok(mv(sh[0]) == "still_pan" and sh[0]["movement"]["dir"] in ("R", "L") and sh[0]["movement"]["by"] == "wide picture",
   f"a panorama (aspect >= 1.9): a sideways PAN across its width ({sh[0]['movement']})")
small, tiny = dict(INFO, w=1800, h=1013, aspect=1.777), dict(INFO, w=1600, h=900, aspect=1.777)
sh, _ = proj([{"info": small}, {"src": "video"}, {"info": tiny}])
ok(mv(sh[0]) == "still_creep" and mv(sh[2]) == "still_hold" and "low resolution" in sh[2]["movement"]["by"],
   "a small picture: creep (1800 px) or hold (1600 px) - never upscaled more than 1.15x")
mid = dict(INFO, w=2000, h=1125)
sh, _ = proj([{"info": mid}, {"src": "video"}] * 6)
pd1 = next((s["movement"] for s in sh if mv(s) == "still_push_drift"), {})
ok(pd1 and near(pd1.get("amp", 1), SM.guard_amp(pd, (2000, 1125)), 1e-3) and pd1["amp"] < 1,
   f"a 2000 px picture: push_drift with the guard's amp written into the dict ({pd1.get('amp')})")
sh, n = proj([{"movement": {"move": "still_hold"}}, {"movement": {"move": "still_hold"}}, {"movement": "zoom_in"}, {"movement": "zoom_in"}, {}])
ok(n == 1 and sh[1]["movement"] == {"move": "still_hold"} and sh[3]["movement"] == "zoom_in" and mv(sh[4]) != "zoom_in",
   "a shot's own movement is kept exactly as written - a repeat too (only the shot without one is picked)")
sh, n = proj([{}, {}, {}], {"still_moves": "cycle"})
ok(n == 0 and not any(s.get("movement") for s in sh), 'plan "still_moves": "cycle" (a style that keeps its own still movement): nothing picked')
POR_SMALL = dict(INFO, w=1080, h=1600, aspect=0.675)
sh, n = proj([{"src": "video"}, {"reg": {"platform": "web"}}, {"reg": {"portrait": True}, "info": POR_SMALL}, {"layout": "inset"},
              {"kind": "card"}, {"reg": {"gta6": "gp_rec1:12"}}, {"reg": {"file": None}}, {"reg": {"gta6": "trailer2:41.00"}},
              {"reg": {"gta6": "extended:770.03", "hud": True}}])
ok(n == 0, "clips, web pages, small portrait pictures (their inset card), insets, cards, My-gameplay stills (HUD), official GTA 6 pack "
           "stills (their own push to 1.06 - a pack HUD one the drift: 2026-11-16, bug mwjmxkk5) and shots with no file get no still move")


def pt_dir(s):
    """a tilt / pan's direction as it plays: a tilt U / D (any other dir = D), a pan L / R (any other = R)"""
    m_ = s.get("movement")
    d = str((m_.get("dir") if isinstance(m_, dict) else None) or "").upper()
    return ("U" if d.startswith("U") else "D") if mv(s) == "still_tilt" else ("L" if d.startswith("L") else "R")


def repeat(a, b):
    """a and b (stills in a row) carry the same move: the rule's one exception is hold -> hold under text, and a tilt / pan right
    after one going the OTHER way"""
    if not (mv(a) and mv(b)) or mv(a) != mv(b):
        return False
    if mv(a) == "still_hold" and SM.has_text(a) and SM.has_text(b):
        return False
    return not (mv(a) in ("still_tilt", "still_pan") and pt_dir(a) != pt_dir(b))


# portraits TILT, wide pictures PAN (Papa Tahibou TALL's basic Ken Burns, measured 2026-11-14)
POR_I = dict(INFO, w=2000, h=3000, aspect=0.667)
POR_FACE = dict(POR_I, faces=[[800, 450, 400, 400]], face_share=0.05, subject=[680, 330, 640, 640], subject_by="face")
POR_SM = dict(POR_I, w=1200, h=1800)
ok_try(lambda: (lambda sh: mv(sh[0]) == "still_tilt" and sh[0]["movement"]["dir"] in ("U", "D") and sh[0]["movement"]["by"] == "portrait"
                and SM.layout_of(sh[0], {"kind": "image", "file": "x"}) == "full" and not SM.static(sh[0]["movement"], (2000, 3000)))(
           proj([{"info": POR_I}])[0]),
       "a sharp portrait (2000x3000) TILTS over its height (pan up / down) instead of a push on its middle strip")
ok_try(lambda: (lambda sh: mv(sh[0]) == "still_tilt" and "instead of its card" in sh[0]["movement"]["by"]
                and SM.layout_of(sh[0], {"kind": "image", "file": "x", "portrait": True}) == "full"
                and "movement" not in sh[2] and SM.layout_of(sh[2], {"kind": "image", "file": "x", "portrait": True}) == "inset"
                and "movement" not in sh[4])(
           proj([{"info": POR_I, "reg": {"portrait": True}}, {"src": "video"}, {"info": POR_SM, "reg": {"portrait": True}}, {"src": "video"},
                 {"info": POR_I, "reg": {"portrait": True}, "ov": OV}])[0]),
       "a portrait the web search flagged (a comic cover): tilts instead of its inset card when it is sharp enough (2000 px); a "
       "1200 px one or one with text on it keeps its card, as before")
ok_try(lambda: (lambda sh: mv(sh[0]) == "still_hold" and "low resolution" in sh[0]["movement"]["by"])(proj([{"info": POR_SM}])[0]),
       "a portrait too small to tilt within the guard (1200 px: cover upscales it 1.6x) falls back as before (low resolution: a hold)")
ok_try(lambda: (lambda sh: [mv(s) for s in sh] == ["still_tilt"] * 3 and pt_dir(sh[0]) != pt_dir(sh[1]) != pt_dir(sh[2]))(
           proj([{"info": POR_I}] * 3)[0]),
       "3 portraits in a row: they tilt by turns, up / down / up - never the same way twice in a row")
ok_try(lambda: (lambda m: m["move"] == "still_tilt" and m["dir"] == "U" and near(m.get("toward", -1), 650 / 3000, 1e-3))(
           proj([{"info": POR_FACE}])[0][0]["movement"]),
       "a portrait with a face in its upper part tilts UP and ends on the face (toward = the face's height)")
ok_try(lambda: (lambda m: m["move"] == "still_tilt" and m["dir"] == "D" and m.get("toward") == 0.0)(
           proj([{"info": dict(POR_I, kind="document")}])[0][0]["movement"]),
       "a page (a tall document) tilts DOWN from its top - read like a page")
ok_try(lambda: (lambda sh: [mv(s) for s in sh] == ["still_pan", "still_pan"] and pt_dir(sh[0]) != pt_dir(sh[1]))(
           proj([{"info": PANO_I}, {"info": PANO_I}])[0]),
       "2 panoramas in a row: each pans, the 2nd the other way")
ok_try(lambda: (lambda sh: [mv(s) for s in sh] == ["still_hold", "still_creep"] and mv(proj([{"info": POR_I, "ov": [{"type": "point",
                "text": "x"}]}])[0][0]) in ("still_hold", "still_settle"))(
           proj([{"info": POR_I, "ov": OV}, {"info": POR_I, "ov": [{"type": "lower_third", "text": "n"}]}])[0]),
       "text on a portrait still wins: it holds (a name lower third: creep), never a tilt under the text")
ok_try(lambda: all(s["movement"].get("ease", "none") == "none" for s in proj([{"info": POR_I}, {}, {"info": PANO_I}, {}, {}],
                                                                            {"still_ease": "linear"})[0])
       and all(s["movement"]["ease"] == "kb" for s in proj([{"info": POR_I}, {}, {"info": PANO_I}, {}, {}])[0] if mv(s) != "still_creep")
       and mv(proj([{"info": POR_I}])[0][0]) == "still_tilt",
       'easing: the soft kb by default; plan "still_ease": "linear" (a style switch) makes the picks move linearly')
# THE MIX: landscapes alternate a push with a pull / pan (and now and then a gentle zoom) - about 42 / 25 / 25 / 8 %
for label, specs in (("200 landscapes in a row", [{}] * 200), ("200 landscapes between clips", [{} if i % 2 == 0 else {"src": "video"}
                                                                                                   for i in range(400)])):
    sh, _ = proj(specs, {"cuts_only": True})
    fam = {}
    for s in sh:
        if mv(s):
            f_ = {"still_push_drift": "push", "still_push": "push", "still_pull": "pull", "still_pan": "pan", "still_tilt": "pan",
                  "still_creep": "creep"}.get(mv(s), mv(s))
            fam[f_] = fam.get(f_, 0) + 1
    tot = max(1, sum(fam.values()))
    sh_ = {k_: fam.get(k_, 0) / tot for k_ in ("push", "pull", "pan", "creep")}
    ok(all(abs(sh_[k_] - w_) <= 0.03 for k_, w_ in (("push", 0.42), ("pull", 0.25), ("pan", 0.25), ("creep", 0.08))) and tot == 200,
       f"the mix over {label}: push {sh_['push']:.0%} / pull {sh_['pull']:.0%} / pan {sh_['pan']:.0%} / gentle zoom "
       f"{sh_['creep']:.0%} (Papa Tahibou TALL's 42 / 25 / 25 / 8, each within 3 points) - the pull-out cap is gone")
    if "in a row" in label:
        famseq = [{"still_push_drift": "push", "still_push": "push"}.get(mv(s), mv(s)) for s in sh]
        ok(all(a != b for a, b in zip(famseq, famseq[1:])) and famseq.count("push") >= 70,
           "  ... in a row they alternate: never the same move (a push never after a push) twice in a row")
# a long fuzz: never the same move twice in a row, never the same push_drift direction twice in a row, the mix holds
rnd = random.Random(7)
fails, dirs_bad, n_still, mix, ents, txt_moved = [], 0, 0, {}, 0, []
for run in range(60):
    specs = []
    for i in range(rnd.randint(8, 60)):
        x = rnd.random()
        if x < 0.25:
            specs.append({"src": "video"})
        elif x < 0.45:
            specs.append({"ov": OV, **({"info": POR_I} if rnd.random() < 0.2 else {})})
        elif x < 0.5:
            specs.append({"ov": [{"type": "lower_third", "text": "n"}]})
        elif x < 0.55:
            specs.append({"template": {"type": "callouts"}})
        elif x < 0.62:
            specs.append({"info": face_r if rnd.random() < 0.5 else face_l})
        elif x < 0.66:
            specs.append({"info": small if rnd.random() < 0.5 else tiny})
        elif x < 0.70:
            specs.append({"info": dict(INFO, kind="document")})
        elif x < 0.75:
            specs.append({"info": POR_I, **({"reg": {"portrait": True}} if rnd.random() < 0.5 else {})})
        elif x < 0.78:
            specs.append({"info": PANO_I})
        else:
            specs.append({})
    sh, _ = proj(specs, {"cuts_only": run % 2 == 0})
    last_dir = None
    for a, b in zip(sh, sh[1:]):
        if repeat(a, b):
            fails.append((run, a["id"], mv(a)))
    for s in sh:
        if mv(s) == "still_push_drift":
            dirs_bad += s["movement"]["dir"] == last_dir
            last_dir = s["movement"]["dir"]
        if mv(s):
            n_still += 1
            if not SM.has_text(s):
                mix[mv(s)] = mix.get(mv(s), 0) + 1
            elif mv(s) not in ("still_hold", "still_creep", "still_settle"):
                txt_moved.append((run, s["id"], mv(s)))
            ents += bool(isinstance(s["movement"], dict) and s["movement"].get("entrance"))
ok(not fails, f"60 random plans ({n_still} stills): never the same move twice in a row (only hold -> hold under text, a tilt / pan "
              f"the other way) {fails[:3]}")
ok(dirs_bad == 0, "  ... push_drift never goes the same direction twice in a row")
ok(not txt_moved, f"  ... a still with text on it only ever holds, creeps or settles - never a push, pull, tilt or pan under its "
                  f"text {txt_moved[:3]}")
bare = sum(mix.values())
ok(mix.get("still_pull", 0) > 0.1 * bare and mix.get("still_tilt", 0) and mix.get("still_pan", 0),
   f"  ... the bare stills: pulls are a quarter of the mix now ({mix.get('still_pull', 0)} of {bare}), portraits tilt "
   f"({mix.get('still_tilt', 0)}), panoramas and landscapes pan ({mix.get('still_pan', 0)})")
ok(0 < ents, f"  ... the entrance settle shows up on hard-cut styles ({ents} pushes)")
sh, _ = proj([{} if i % 2 == 0 else {"src": "video"} for i in range(800)], {"cuts_only": True})
st_ = [s for s in sh if mv(s)]
dirs = [s["movement"]["dir"] for s in st_ if mv(s) == "still_push_drift"]
share = {k_: dirs.count(k_) / len(dirs) for k_ in ("R", "L", "D", "U")}
ent = sum(bool(s["movement"].get("entrance")) for s in st_)
n_pu = sum(mv(s) in ("still_push_drift", "still_push") for s in st_)
ok(share["R"] > share["L"] > share["U"] and share["R"] > share["D"] > share["U"] and 0.30 < share["R"] < 0.60,
   f"400 clean stills between clips: the pushes' directions by ref7's weights (R {share['R']:.0%} L {share['L']:.0%} "
   f"D {share['D']:.0%} U {share['U']:.0%} of {len(dirs)})")
ok(abs(ent - n_pu / 7) <= 4, f"  ... {ent} entrance settles (~1 in 7 of its {n_pu} pushes)")
sh2, _ = proj([{} if i % 2 == 0 else {"src": "video"} for i in range(800)], {"cuts_only": True})
ok([s.get("movement") for s in sh] == [s.get("movement") for s in sh2], "the picker is deterministic (the render and every export pick alike)")
mixed_specs = [{"info": POR_I}, {}, {"info": PANO_I}, {"src": "video"}, {"info": POR_FACE}, {"info": POR_I, "reg": {"portrait": True}}, {},
               {"ov": OV}, {}, {"info": dict(POR_I, kind="document")}] * 6
ok_try(lambda: [s.get("movement") for s in proj(mixed_specs, {"cuts_only": True})[0]] ==
       [s.get("movement") for s in proj(mixed_specs, {"cuts_only": True})[0]]
       and sum(mv(s) == "still_tilt" for s in proj(mixed_specs)[0]) >= 18,
       "  ... the same shots give the same moves twice - portraits, panoramas, a flagged cover and text included")
sh3, _ = proj([{} if i % 2 == 0 else {"src": "video"} for i in range(40)])
ok(not any(s["movement"].get("entrance") for s in sh3 if mv(s)), "no entrance settle in a style without hard cuts")

# ------------------------------------------------------------------ 4b. the review fixes (2026-11-13) in the picker
print("the picker - review fixes (text-safe repeats, look-ahead, never still after still without text, re-picking its own picks):")
small_info = dict(INFO, w=1280, h=720, aspect=1.778)


def size_of(spec):
    i_ = spec.get("info", INFO)
    return (i_["w"], i_["h"])


def frozen(m, size):
    """the move does not move the picture on screen (a hold, or a move the resolution guard scales to nothing)"""
    R = SM.resolve(m, 0, 4, size)
    return all(abs(sg[2][0] - sg[2][1]) < 1e-6 and abs(sg[3][0] - sg[3][1]) < 1e-6 and abs(sg[4][0] - sg[4][1]) < 1e-6 for sg in R["segs"])


sh, _ = proj([{"info": small_info}, {"ov": OV}])
ok(mv(sh[1]) not in ("still_push_drift", "still_push"),
   f"a still with text right after a bare still on a small picture: never a push under the text ({[mv(s) for s in sh]})")
sh, _ = proj([{"template": {"type": "callouts"}}, {"src": "video"}, {"info": small_info}, {"ov": [{"type": "point", "text": "x"}]}])
ok(mv(sh[3]) == "still_hold", f"  ... the 2nd callout after a small bare still holds - its pointer stays on its target ({[mv(s) for s in sh]})")
sh, _ = proj([{"movement": {"move": "still_hold"}}, {"ov": OV}])
ok(mv(sh[1]) in ("still_creep", "still_hold") and frozen(sh[0]["movement"], size_of({})) is True,
   f"  ... after a plan's own bare hold: a text-safe creep or a hold, never a push ({mv(sh[1])})")
sh, _ = proj([{}, {}, {"movement": {"move": "still_push"}}, {}])
ok(mv(sh[1]) != "still_push" and mv(sh[3]) != "still_push",
   f"look-ahead: the still before a shot's own push never picks a push too ({[mv(s) for s in sh]})")
sh, _ = proj([{"src": "video"}, {}, {"movement": {"move": "still_push_drift", "dir": "R"}}])
ok(mv(sh[1]) != "still_push_drift", f"  ... nor a push_drift before an own push_drift ({mv(sh[1])})")
sh, _ = proj([{"src": "video"}, {}, {"movement": {"move": "still_push"}}, {"movement": {"move": "still_push_drift", "dir": "R"}}])
ok(mv(sh[1]) != "still_push_drift" or sh[1]["movement"]["dir"] != "R", "  ... and a push_drift never takes the direction of the next push_drift")
specs9 = [{"src": "video"}] + [{"info": small_info}] * 5 + [{"src": "video"}]
sh, _ = proj(specs9)
pairs = [(a, b) for a, b in zip(sh[1:6], sh[2:7]) if mv(a) and mv(b)]
ok(not any(frozen(a["movement"], (1280, 720)) and frozen(b["movement"], (1280, 720)) for a, b in pairs),
   "5 bare 1280 px photos in a row: never one still photo right after another (no text on them) - "
   + " | ".join(f"{mv(s)}{'(still)' if frozen(s['movement'], (1280, 720)) else ''}" for s in sh[1:6]))
ok(not any(mv(s) != "still_hold" and frozen(s["movement"], (1280, 720)) for s in sh[1:6]),
   "  ... and a move the guard scales to nothing is never counted as a move (it was a hold in disguise)")
sh, _ = proj([{"src": "video"}, {"info": small_info}, {"src": "video"}])
ok(mv(sh[1]) == "still_hold", "  ... a single small photo between clips still holds (spec: low resolution -> creep or static)")
rnd = random.Random(11)
rep, froz, dirs_bad2, n_pk, n_sq = [], [], 0, 0, 0
for run in range(80):
    specs = []
    for i in range(rnd.randint(6, 40)):
        x = rnd.random()
        if x < 0.2:
            specs.append({"src": "video"})
        elif x < 0.33:
            specs.append({"movement": {"move": rnd.choice(["still_push_drift", "still_push", "still_creep", "still_pull", "still_hold"]),
                                       "dir": rnd.choice("RLDU")}})
        elif x < 0.45:
            specs.append({"ov": OV, **({"info": small_info} if rnd.random() < 0.3 else {})})
        elif x < 0.6:
            specs.append({"info": small_info})
        elif x < 0.65:
            specs.append({"template": {"type": "callouts"}})
        elif x < 0.7:
            specs.append({"info": face_r})
        else:
            specs.append({})
    kept = {i + 1 for i, sp in enumerate(specs) if "movement" in sp}
    sh, _ = proj(specs, {"cuts_only": run % 2 == 0})
    n_pk += sum(1 for s in sh if mv(s) and s["id"] not in kept)
    for (a, sa), (b, sb) in zip(zip(sh, specs), zip(sh[1:], specs[1:])):
        if not (mv(a) and mv(b)) or (a["id"] in kept and b["id"] in kept):
            continue
        squeezed = any(s["id"] not in kept and s["movement"].get("lowres") for s in (a, b)) and (a["id"] in kept or b["id"] in kept)
        if repeat(a, b) and not (mv(a) == "still_hold" and (SM.has_text(a) or SM.has_text(b))):
            if squeezed:                               # (a small picture between a still photo and its neighbour's own creep: it moves)
                n_sq += 1
            else:
                rep.append((run, a["id"], mv(a)))
        fa, fb = frozen(a["movement"], size_of(sa)), frozen(b["movement"], size_of(sb))
        bare_picked = [s for s in (a, b) if s["id"] not in kept and not SM.has_text(s)]
        if fa and fb and bare_picked:
            froz.append((run, a["id"], mv(a), mv(b)))
    seq = [s for s in sh if mv(s) == "still_push_drift"]
    for a, b in zip(seq, seq[1:]):
        if not (a["id"] in kept and b["id"] in kept) and str(a["movement"].get("dir", "R")).upper() == str(b["movement"].get("dir", "R")).upper():
            dirs_bad2 += 1
ok(not rep and n_sq <= 3, f"80 random plans with own moves ({n_pk} picked stills): a pick never repeats a neighbour's move, before or "
                          f"after it {rep[:4]} (only {n_sq} small pictures squeezed between a still photo and an own creep: they creep too)")
ok(not froz, f"  ... a bare picked still never sits still next to a still one {froz[:4]}")
ok(dirs_bad2 == 0, f"  ... push_drift never the same direction twice in a row, own ones included ({dirs_bad2})")
rnd = random.Random(13)                                # the same rules among portraits, panoramas, flagged covers and own tilts / pans
rep3, froz3, n_pk3, n_pt3, cards3 = [], [], 0, 0, 0
for run in range(80):
    specs = []
    for i in range(rnd.randint(6, 40)):
        x = rnd.random()
        if x < 0.2:
            specs.append({"src": "video"})
        elif x < 0.35:
            specs.append({"movement": {"move": rnd.choice(["still_push_drift", "still_pull", "still_creep", "still_tilt", "still_pan"]),
                                       "dir": rnd.choice("RLDU")}, **({"info": rnd.choice([POR_I, PANO_I])} if rnd.random() < 0.4 else {})})
        elif x < 0.45:
            specs.append({"ov": OV, **({"info": POR_I} if rnd.random() < 0.3 else {})})
        elif x < 0.6:
            specs.append({"info": POR_I, **({"reg": {"portrait": True}} if rnd.random() < 0.4 else {})})
        elif x < 0.7:
            specs.append({"info": PANO_I})
        elif x < 0.75:
            specs.append({"info": POR_FACE})
        else:
            specs.append({})
    kept = {i + 1 for i, sp in enumerate(specs) if "movement" in sp}
    sh, _ = proj(specs, {"cuts_only": run % 2 == 0})
    n_pk3 += sum(1 for s in sh if mv(s) and s["id"] not in kept)
    n_pt3 += sum(1 for s in sh if mv(s) in ("still_tilt", "still_pan") and s["id"] not in kept)
    cards3 += sum(1 for s, sp in zip(sh, specs) if (sp.get("reg") or {}).get("portrait") and not mv(s))
    for (a, sa), (b, sb) in zip(zip(sh, specs), zip(sh[1:], specs[1:])):
        if not (mv(a) and mv(b)) or (a["id"] in kept and b["id"] in kept):
            continue
        if repeat(a, b):
            rep3.append((run, a["id"], mv(a), pt_dir(a)))
        if (frozen(a["movement"], size_of(sa)) and frozen(b["movement"], size_of(sb))
                and [s for s in (a, b) if s["id"] not in kept and not SM.has_text(s)]):
            froz3.append((run, a["id"], mv(a), mv(b)))
ok(not rep3 and not froz3 and n_pt3 > 150,
   f"80 random plans of portraits, panoramas, flagged covers and own tilts / pans ({n_pk3} picked, {n_pt3} tilts / pans): a pick never "
   f"repeats a neighbour (a tilt / pan right after one only the other way) {rep3[:3]}, never a still photo next to a still one "
   f"{froz3[:3]} ({cards3} flagged covers kept their card: text on them, or squeezed between two own tilts)")
sh, _ = proj([{}, {}, {}, {"movement": {"move": "still_push"}}])
first = [json.loads(json.dumps(s.get("movement"))) for s in sh]
ok(all(isinstance(m_, dict) and m_.get("by") for m_ in first[:3]) and "by" not in first[3], 'every pick says why ("by"); a shot\'s own move has no "by"')
sh[1]["overlays"] = OV                                 # an edit after the render: a stat overlay on still 2
try:
    again(sh)
except Exception as e:                                 # noqa: BLE001
    ok(False, f"again: {e}")
ok(mv(sh[1]) != first[1]["move"] and mv(sh[1]) in ("still_hold", "still_creep") and sh[3]["movement"] == {"move": "still_push"},
   f"the picker's own picks are picked again after an edit (an overlay on still 2: {first[1]['move']} -> {mv(sh[1])}); "
   "a shot's own move is kept")
sh2_ = json.loads(json.dumps(sh))
again(sh2_)
ok(sh2_ == sh, "  ... an unchanged plan picked again gives the same moves (the render, the parts and the exports agree)")
sh, _ = proj([{}, {"reg": {"gta6": "gp_rec1:12"}}, {"hud": True}])
sh[1]["movement"] = {"move": "still_push", "ease": "kb", "by": "calm"}
sh[2]["movement"] = {"move": "still_push_drift", "dir": "R", "ease": "kb", "by": "calm"}
again(sh)
ok("movement" not in sh[1] and "movement" not in sh[2], "a pick left on a My-gameplay / HUD still (a frame placed after the pick) is dropped")
sh, _ = proj([{}, {"reg": {"gta6": "trailer2:41.00"}}, {"reg": {"gta6": "extended:770.03", "hud": True}}])
sh[1]["movement"] = {"move": "still_push", "ease": "kb", "by": "calm"}
sh[2]["movement"] = {"move": "still_push_drift", "dir": "R", "ease": "kb", "by": "calm"}
again(sh)
ok("movement" not in sh[1] and "movement" not in sh[2],
   "a pick left on an official GTA 6 pack still (a HUD one too) is dropped: it plays the pack push (2026-11-16, bug mwjmxkk5)")
try:
    sh, _ = proj([{}, {"reg": {"gta6": "trailer2:41.00"}}, {}])
    for s_ in sh:
        s_.pop("movement", None)
    n_ = again(sh, pack_cam=False)
    ok(n_ == 3 and SM.is_still(sh[1].get("movement")),
       "  ... assign(pack_cam=False) - the export of a page rendered before the fix - picks a pack still as before")
    # (2026-11-16 review) place --recut writes "hud": true on an Extended Look HUD moment of a video rendered before the fix (no
    # re-cut: framed the same): the export of that page still plays the moves it showed - the HUD still and its neighbours
    sh, _ = proj([{}, {"reg": {"gta6": "extended:55.27"}}, {}, {"src": "video"}, {}])
    for s_ in sh:
        s_.pop("movement", None)
    again(sh, pack_cam=False)
    page_ = [json.dumps(s_.get("movement"), sort_keys=True) for s_ in sh]
    LAST["reg"]["2"].update(crop="", hud=True)
    for s_ in sh:
        s_.pop("movement", None)
    again(sh, pack_cam=False)
    ok([json.dumps(s_.get("movement"), sort_keys=True) for s_ in sh] == page_ and SM.is_still(sh[1].get("movement")),
       "  ... a pack HUD still's own \"hud\": true (place --recut's keys) changes no pick of a page rendered before the fix (pack_cam="
       f"False: its picker never left them out) ({[mv(s_) for s_ in sh]})")
    again(sh)
    ok("movement" not in sh[1], "  ... a page built now leaves it to its HUD drift")
except TypeError as e:
    ok(False, f"assign(pack_cam=): {e}")
try:
    sh, _ = proj([{}, {}, {}])
    sh[1]["overlays"] = OV
    kept_ = json.loads(json.dumps(sh[1]["movement"]))
    again(sh, repick=False)
    ok(sh[1]["movement"] == kept_, "a render part (repick=False) plays the whole video's picks as written")
    sh, _ = proj([{"info": POR_I, "reg": {"portrait": True}}, {}, {"info": POR_I, "reg": {"portrait": True}}])
    tilt0 = mv(sh[0])
    sh[0].pop("movement", None)                        # (a part sliced before the tilts: its cover has no pick - its page shows the card)
    again(sh, repick=False)
    ok(tilt0 == "still_tilt" and "movement" not in sh[0] and mv(sh[2]) == "still_tilt",
       "  ... a flagged cover tilts only when the whole video's pick says so: a part built before the tilts keeps the card its page "
       "shows (a later Premiere / CapCut export too)")
    sh, _ = proj([{}, {}, {}])
    sh[1].pop("movement")
    sh[2].pop("movement")
    again(sh, fixed={2})
    ok("movement" not in sh[1] and SM.is_still(sh[2].get("movement")), "a shot of a part that is not built again (fixed) is never picked")
except TypeError as e:
    ok(False, f"assign(repick=, fixed=): {e}")

# ------------------------------------------------------------------ 4c. the 2nd review (2026-11-13)
print("the picker - 2nd review (one part picked again = the full pick; held / run-on / spanned text over the next stills):")
# --only, the assembly line, the render doctor: the parts not built again are fixed, one part is picked again - with NO edit it must
# get exactly the full pick (the look-ahead put a far-away fixed push_drift into every earlier pick's avoid list: other directions)
rnd = random.Random(23)
moved, n_cmp, n_pd = [], 0, 0
for run in range(60):
    specs = []
    for i in range(rnd.randint(8, 40)):
        x = rnd.random()
        if x < 0.22:
            specs.append({"src": "video"})
        elif x < 0.28:
            specs.append({"movement": {"move": rnd.choice(["still_push_drift", "still_push", "still_creep", "still_hold"]), "dir": rnd.choice("RLDU")}})
        elif x < 0.38:
            specs.append({"ov": OV})
        elif x < 0.44:
            specs.append({"info": face_r if rnd.random() < 0.5 else face_l})
        elif x < 0.49:
            specs.append({"info": dict(INFO, kind="document")})
        elif x < 0.53:
            specs.append({"info": dict(INFO, w=5000, h=1600, aspect=3.125)})
        elif x < 0.60:                                 # (portraits: a tilt, a flagged cover's tilt instead of its card, an own tilt)
            specs.append({"info": POR_I, **({"reg": {"portrait": True}} if rnd.random() < 0.4 else {}),
                          **({"movement": {"move": "still_tilt", "dir": rnd.choice("UD")}} if rnd.random() < 0.2 else {})})
        else:
            specs.append({})
    full, _ = proj(specs, {"cuts_only": run % 2 == 0})
    want = [s.get("movement") for s in full]
    n_pd += sum(mv(s) == "still_push_drift" for s in full)
    for parts in (2, 3, 4):
        bounds = [int(round(i * len(full) / parts)) for i in range(parts)] + [len(full)]
        for k in range(parts):
            work = json.loads(json.dumps(full))
            again(work, fixed={s["id"] for j, s in enumerate(work) if not bounds[k] <= j < bounds[k + 1]})
            n_cmp += 1
            diff = [(s["id"], SM.name(a), (a or {}).get("dir"), (s.get("movement") or {}).get("dir")) for s, a in zip(work, want)
                    if s.get("movement") != a]
            if diff:
                moved.append((run, f"{k + 1}/{parts}", diff[:2]))
ok(not moved, f"an UNCHANGED plan picked again for one part (the other parts fixed: --only, the assembly line, the render doctor) "
              f"gives exactly the full pick - {n_cmp} part re-picks over {n_pd} push_drifts, {len(moved)} changed {moved[:3]}")
seq_bad = 0
for run in range(40):                                  # (and with the look-ahead only on a real clash: still never the same direction)
    specs = [{"movement": {"move": "still_push_drift", "dir": rnd.choice("RLDU")}} if rnd.random() < 0.2 else
             {"src": "video"} if rnd.random() < 0.3 else {} for _ in range(rnd.randint(6, 30))]
    sh, _ = proj(specs)
    seq = [s["movement"] for s in sh if mv(s) == "still_push_drift"]
    seq_bad += sum(1 for a, b in zip(seq, seq[1:])
                   if ("by" in a or "by" in b) and str(a.get("dir") or "R").upper() == str(b.get("dir") or "R").upper())
ok(seq_bad == 0, f"  ... a pick right before an own push_drift still never takes its direction ({seq_bad})")
bare_r, bare_n = 0, 0
for n_ in range(1, 25):                                # an own push_drift written as a bare name (no dict): it plays R
    sh, _ = proj([{"src": "video"}] * n_ + [{}, {"src": "video"}, {"movement": "still_push_drift"}, {"src": "video"}, {}])
    for s in (sh[n_], sh[n_ + 4]):
        if mv(s) == "still_push_drift":
            bare_n += 1
            bare_r += s["movement"]["dir"] == "R"
ok(bare_n >= 10 and bare_r == 0, f'  ... an own "still_push_drift" written as a bare name plays R: the push_drifts before and after it '
                                 f"never take R ({bare_r} of {bare_n} - the mix pushes about 4 stills in 10)")

# held text: a template that stays on through the next cuts (its `hold`: teal_dossier lower third / date, GTA phones, checklists,
# captions ...), gta_countdown_caption's run-on and an overlay with "span": true sit over the stills after their own shot - those
# stills carry that text too (DOC-CALM: text on a still holds, a name lower third creeps - never a push under text)
PUSHY = ("still_push_drift", "still_push", "still_pull", "still_settle")
low3 = {"template": {"type": "teal_dossier_lower", "name": "Jane Doe", "role": "CEO, Acme"}}
sh, _ = proj([low3, {}, {}, {}, {}, {}], {"motion": True, "cuts_only": True}, step=2.0)
ok(not any(mv(s) in PUSHY for s in sh[1:3]) and all(mv(s) in ("still_creep", "still_hold") for s in sh[1:3])
   and not SM.static(sh[3]["movement"], (3000, 1688)),
   f"teal_dossier_lower held over the next 2 stills (2 s cuts, its hold_max 4.92 s): they creep / hold under the name, the 3rd "
   f"(past its span) moves again - {[mv(s) for s in sh]}")
sh, _ = proj([{"template": {"type": "teal_dossier_date", "text": "12/03/2026"}}, {}, {}, {}], {"motion": True}, step=2.0)
ok(all(mv(s) == "still_hold" for s in sh[1:3]), f"  ... teal_dossier_date held over 2 stills: they hold ({[mv(s) for s in sh]})")
sh, _ = proj([{"src": "video", "template": {"type": "gta_guide_phone", "app": "chat"}}] + [{}] * 5, {"motion": True, "cuts_only": True}, step=3.0)
ok(all(mv(s) == "still_hold" for s in sh[1:]), f"  ... a gta_guide_phone (hold auto) over 5 stills: all hold ({[mv(s) for s in sh]})")
sh, _ = proj([{"src": "video", "template": {"type": "gta_guide_phone", "app": "chat", "hold": 1}}, {}, {}, {}], {"motion": True}, step=3.0)
ok(mv(sh[1]) == "still_hold" and mv(sh[2]) not in ("still_hold", None), f'  ... "hold": 1 = over the next still only ({[mv(s) for s in sh]})')
sh, _ = proj([{"src": "video", "template": {"type": "gta_guide_phone", "app": "chat"}}, {"ov": OV}, {}, {}], {"motion": True}, step=3.0)
ok(not SM.static(sh[2]["movement"], (3000, 1688)), f"  ... a hold stops at a shot with its own overlay (gtakit.plain): the still after it moves ({[mv(s) for s in sh]})")
sh, _ = proj([{"src": "video", "template": {"type": "gta_countdown_caption", "hl": "x"}}, {}, {"ov": OV}, {"src": "video"}, {},
              {"kind": "card"}, {}], {"motion": True, "cuts_only": True}, step=3.0)
ok(all(mv(sh[i]) == "still_hold" for i in (1, 2, 4)) and not SM.static(sh[6]["movement"], (3000, 1688)),
   f"  ... gta_countdown_caption's run-on (no hold parameter: gtakit.run_on) over the footage after it until a card: those stills "
   f"hold, the one after the card moves ({[mv(s) for s in sh]})")
sh, _ = proj([{"ov": [{"type": "lower_third", "text": "Capt. X", "span": True, "dur": 6}]}, {}, {}])
ok(mv(sh[1]) in ("still_creep", "still_hold") and not SM.static(sh[2]["movement"], (3000, 1688)),
   f'  ... a lower third with "span": true (6 s) over the next still: it creeps / holds, the one after moves ({[mv(s) for s in sh]})')
sh, _ = proj([low3, {}, {}], {"cuts_only": True}, step=2.0)
ok(mv(sh[1]) in PUSHY, f"  ... plan motion off (hf_build draws no template): nothing held ({[mv(s) for s in sh]})")

# ------------------------------------------------------------------ 5. hf_build's page + the editor exports of the same moves
print("the page (hf_build) and the Premiere / CapCut keyframes:")
TMP = tempfile.mkdtemp(prefix="still_moves_")
HERE = os.getcwd()
old_env = os.environ.get("YTA_NO_AUTO_SFX")
parts_made = []
try:
    from PIL import Image, ImageDraw
    os.chdir(TMP)
    os.environ["YTA_NO_AUTO_SFX"] = "1"
    wav = os.path.join(TMP, "voice.wav")
    CLIP = os.path.join(TMP, "clipA.mp4")
    with wave.open(wav, "w") as w_:
        w_.setnchannels(1); w_.setsampwidth(2); w_.setframerate(16000)
        w_.writeframes(struct.pack("<h", 0) * 16000 * 34)        # (as long as the longest video's words, sm_burn's 32 s: a voice-over
        #                                                           shorter than its words is refused by studio.slice since 2026-11-16)

    def picture(path, size, seed):
        r_ = random.Random(seed)
        im = Image.new("RGB", size, (60 + seed * 20 % 120, 90, 120))
        dr = ImageDraw.Draw(im)
        for _ in range(40):
            x, y = r_.randrange(size[0]), r_.randrange(size[1])
            dr.rectangle([x, y, x + r_.randrange(20, 300), y + r_.randrange(20, 200)], fill=(r_.randrange(256), r_.randrange(256), r_.randrange(256)))
        im.save(path)

    def project(slug, specs, plan_extra, step=4.0):
        pdir = os.path.join("projects", slug)
        os.makedirs(os.path.join(pdir, "media"), exist_ok=True)
        shots, reg = [], {}
        for i, sp in enumerate(specs, 1):
            s = {"id": i, "start": step * (i - 1), "kind": "image", "overlays": sp.get("ov", []), "queries": ["x"], "must_show": "x"}
            for k_ in ("movement", "burn", "hud", "template", "beat"):
                if k_ in sp:
                    s[k_] = sp[k_]
            if sp.get("video"):                        # a real 1.5 s clip (hf_build normalises it to its shot)
                f = f"media/clip{i}.mp4"
                if not os.path.isfile(CLIP):
                    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "testsrc=size=640x360:rate=30", "-t", "1.5",
                                    "-pix_fmt", "yuv420p", CLIP], check=True)
                shutil.copy(CLIP, os.path.join(pdir, f))
                s["kind"] = "video"
                reg[str(i)] = {"kind": "video", "file": f}
            else:
                f = f"media/p{i}.png"
                picture(os.path.join(pdir, f), sp.get("size", (3000, 1688)), i)
                reg[str(i)] = {"kind": "image", "file": f, **sp.get("reg", {})}
            shots.append(s)
        words = [{"w": f"w{j}", "s": j * 0.5, "e": j * 0.5 + 0.4} for j in range(int(step * len(specs) / 0.5) - 2)]
        json.dump({"subject": "", "da": {"accent": "#E33", "background": "#000", "text": "#FFF"}, "captions": False, "motion": False,
                   "wipes": 0, "glitch": False, "burns": 0, "icons": False, "money_rain": False, "shots": shots, **plan_extra},
                  open(os.path.join(pdir, "plan.json"), "w", encoding="utf-8"))
        json.dump(reg, open(os.path.join(pdir, "sources.json"), "w", encoding="utf-8"))
        json.dump({"words": words, "duration": step * len(specs) - 0.4, "audio": wav}, open(os.path.join(pdir, "words.json"), "w", encoding="utf-8"))
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            HB.build(slug)
        return os.path.abspath(pdir), open(os.path.join(pdir, "hf", "index.html"), encoding="utf-8").read(), buf.getvalue()

    specs = [{"beat": "document"}, {"ov": OV}, {"movement": "zoom_in"}, {"movement": "zoom_in"}, {"size": (1080, 1600), "reg": {"portrait": True}},
             {"burn": True}]
    pdir, page, log = project("sm_page", specs, {"cuts_only": True})
    plan_after = json.load(open(os.path.join(pdir, "plan.json"), encoding="utf-8"))
    ok(SM.EASES_JS in page and page.index(SM.EASES_JS) < page.index("const tl = gsap.timeline"),
       "the page registers kb + stepN_<ease> before its timeline")
    m1 = re.search(r'tl\.fromTo\("#s1",\{scale:([\d.]+),xPercent:(-?[\d.]+),yPercent:(-?[\d.]+)\},\{scale:([\d.]+),xPercent:(-?[\d.]+),'
                   r'yPercent:(-?[\d.]+),duration:([\d.]+),ease:"kb"\},0\.000\)', page)
    ok(bool(m1) and near(float(m1.group(4)) / float(m1.group(1)), 1.10, 1e-3), "every style's photo gets a DOC-CALM move: shot 1 (a "
       f"page) pushes +10 % down it with ease kb (was +18 % linear) - {m1.group(0) if m1 else 'no tween'}")
    ok(re.search(r'<img id="s1" class="clip media"[^>]*style="transform-origin:[\d.]+% [\d.]+%"', page) is not None,
       "  ... the picture carries its anchor as its transform-origin")
    ok('tl.set("#s2",{scale:1,xPercent:0,yPercent:0},4.000);' in page, "shot 2 (an overlay on it) holds still")
    ok(len(re.findall(r'tl\.fromTo\("#s[34]",\{scale:1\.0\},\{scale:1\.18,', page)) == 2,
       "shots 3 + 4: their OWN zoom_in twice in a row - kept as planned (no repeat override any more)")
    ok('id="s5c" class="icard"' in page and not re.search(r'tl\.(fromTo|set)\("#s5",\{scale', page), "shot 5 (a portrait picture): the inset card, no move")
    m6 = re.search(r'tl\.(?:fromTo|set)\("#s6",[^;]*?,(\d+\.\d+)\);', page)
    ok(bool(m6) and m6.group(1) == "20.000", f"cuts-only: shot 6's move starts ON its cut (20.000 s) - the whole move is seen ({m6.group(1) if m6 else None})")
    films = [x for x in os.listdir(HB.FX_DIR) if x.startswith("film-") and x.endswith(".mp4")] if os.path.isdir(HB.FX_DIR) else []
    if films:
        bn = re.findall(r'<video id="bn(\d+)" class="clip burn" data-start="([\d.]+)" data-duration="([\d.]+)"', page)
        ok(len(bn) == 1 and bn[0][0] == "5" and 0.30 <= float(bn[0][2]) <= 0.40 + 1e-9 and near(float(bn[0][1]) + float(bn[0][2]) / 2, 20 - HB.T / 2, 0.01),
           f'the per-shot "burn": a 9-12 f film burn into shot 6 only (plan burns 0) - {bn}')
    else:
        print("  skip no film burns in library/fx on this PC: the per-shot burn was not checked")
    ok(HB.burn_for(None, 3, ["film-01.mp4"], [], [], {}) is None and HB.burn_for("leak", 0, ["film-01.mp4"], ["burn-02.mp4"], [], {}) == "burn-02.mp4"
       and HB.burn_for(True, 0, ["film-13.mp4", "film-14.mp4"], [], [], {"film-13.mp4": {"dur": 0.2}, "film-14.mp4": {"dur": 0.4}}) == "film-14.mp4",
       "burn_for: true / film / leak / glitch, the clip lasting 9-12 frames")
    ok(not any(s.get("movement") for s in plan_after["shots"] if s["id"] in (1, 2, 6)), "hf_build never writes plan.json (it picks in memory)")
    # the export of the same project: _lf_motion + _lf_cam against the page's own tweens
    job = types.SimpleNamespace(slug="sm_page", P=lambda *a: os.path.join(pdir, *a))
    with contextlib.redirect_stdout(io.StringIO()):
        lm = PR._lf_motion(job)
    ok(SM.is_still(lm.get(1, (None,))[0]) and lm[1][1] == 0.0 and lm[6][1] == 20.0 and lm[3][0] == lm[4][0] == "zoom_in" and 5 not in lm,
       "Premiere / CapCut (_lf_motion): the same still moves, from the cut, both own zoom_ins kept, no move on the portrait card")
    pg = PR.Page(os.path.join(pdir, "hf", "index.html"), W, H)
    ctx = types.SimpleNamespace(fps=30, w=W, h=H)
    worst, worst_x = 0.0, 0.0
    for sid in (1, 2, 6):
        mvd, cs, dur = lm[sid]
        src = os.path.join(pdir, "media", f"p{sid}.png")
        info = PR.probe(src)
        at, jumps = PR._lf_cam(mvd, cs, dur, info, ctx)
        f = SM.cover((info["v"]["w"], info["v"]["h"]))
        R = SM.resolve(mvd, cs, dur, (info["v"]["w"], info["v"]["h"]))
        el = pg.by_id[f"s{sid}"]
        for i in range(0, int(dur * 30)):
            t = cs + i / 30
            k, px, py = at(t)
            sp = pg.value(el, "scale", t)
            xp = pg.value(el, "xPercent", t)
            s_ = k / f
            ox = R["origin"][0] * W
            worst = max(worst, abs(s_ - sp))
            worst_x = max(worst_x, abs((px - (s_ * W / 2 + ox * (1 - s_))) / W * 100 - xp))
    ok(worst < 1e-6 and worst_x < 1e-6, f"the exported camera = the page's own tweens frame by frame, kb included (scale off {worst:.1e}, "
                                        f"drift off {worst_x:.1e} %W): the same move, the same ease, no cubic-out")
    mvd, cs, dur = lm[1]
    src = os.path.join(pdir, "media", "p1.png")
    at, _ = PR._lf_cam(mvd, cs, dur, PR.probe(src), ctx)
    c = {"src": src, "file": "p1.png", "t0": 0.0, "t1": 4.0, "a": 0.0, "name": "shot 1", "still": True, "cam_still": True, "cam": at, "cam_steps": []}
    cl = PR._camera([c], ctx)[0]
    sk, ck = cl.get("skeys") or [], cl.get("ckeys") or []

    def lerp(keys, t):
        for (ta, va), (tb, vb) in zip(keys, keys[1:]):
            if ta - 1e-9 <= t <= tb + 1e-9:
                u = 0 if tb == ta else (t - ta) / (tb - ta)
                return va + (vb - va) * u if not isinstance(va, tuple) else tuple(a + (b - a) * u for a, b in zip(va, vb))
        return keys[-1][1]
    err = max(abs(lerp(sk, F / 30) - at(F / 30 + 1e-4)[0] * 100) for F in range(0, 119))
    ok(len(sk) >= 4 and err <= 0.05 + 1e-9 and near(sk[-1][1] / sk[0][1], 1.21 / 1.10, 0.004),
       f"Premiere keyframes: {len(sk)} Scale keys follow the kb curve within {err:.3f} % (2 linear keys could not) and carry the +10 %")
    lin = max(abs((sk[0][1] + (sk[-1][1] - sk[0][1]) * F / 119) - at(F / 30 + 1e-4)[0] * 100) for F in range(0, 119))
    ok(lin > 0.3, f"  ... (a straight line between the ends would be off by {lin:.2f} % - the ease is really there)")
    ok(len(ck) == len(sk) and max(abs(ck[0][1][0] - ck[-1][1][0]), abs(ck[0][1][1] - ck[-1][1][1])) > 0.01,
       f"  ... and Center keys carry the drift ({mvd.get('dir')})")
    cc_sk = CC.Draft._offsets(sk, 0, 4_000_000, lambda v: v)
    cc_ck = CC.Draft._offsets(ck, 0, 4_000_000, lambda v: v)
    ok(len(cc_sk) == len(sk) and cc_sk[0][0] == 0 and cc_sk[-1][0] <= 4_000_000 and all(b[0] > a[0] for a, b in zip(cc_sk, cc_sk[1:]))
       and len(cc_ck) == len(ck), f"CapCut keyframes: the same {len(cc_sk)} Scale / Position keys on the clip's own clock")
    # the old cycle, after a portrait still: the export no longer runs one step off
    specs = [{}, {"size": (1080, 1600), "reg": {"portrait": True}}, {}]
    pdir2, page2, _ = project("sm_cycle", specs, {"still_moves": "cycle"})
    job2 = types.SimpleNamespace(slug="sm_cycle", P=lambda *a: os.path.join(pdir2, *a))
    with contextlib.redirect_stdout(io.StringIO()):
        lm2 = PR._lf_motion(job2)
    ok('tl.fromTo("#s3",{scale:1.2,xPercent:4}' in page2 and lm2.get(3, (None,))[0] == "pan_right" and lm2.get(1, (None,))[0] == "zoom_in" and 2 not in lm2,
       f"a portrait still before it: the page and the export both give the next still pan_right (the export was one step off) - {lm2}")
    real_extras = PR._lf_extras
    PR._lf_extras = lambda *a, **k: []                 # (the V2 pieces are not what is checked here)
    try:
        with contextlib.redirect_stdout(io.StringIO()):
            v1, _v2 = PR.pic_longform(types.SimpleNamespace(
                job=types.SimpleNamespace(slug="sm_cycle", P=job2.P), words=[], dur=11.6, notes=[], plain=[], fps=30, w=W, h=H,
                slice=lambda a, b, n: {"name": n, "rendered": True, "t0": a, "t1": b, "src": "", "a": a},
                S=types.SimpleNamespace(_txt=lambda o: "")))
    finally:
        PR._lf_extras = real_extras
    ok(any(c_.get("rendered") and c_["name"] == "shot 2" for c_ in v1) and not any(c_.get("still") and "shot 2" in c_["name"] for c_ in v1),
       "  ... and the portrait picture is taken as the rendered card (V1 slice), not a full-frame still")

    # ------------------------------------------------------------------ 5b. tilts / pans: the page and every export (the same move)
    print("tilts / pans on the page and in the Premiere / CapCut / Fast export (Papa Tahibou TALL's basic Ken Burns - the same move everywhere):")
    specT = [{"size": (2000, 3000), "reg": {"portrait": True}}, {}, {"size": (2000, 3000)}, {"size": (5000, 1600)}, {},
             {"size": (1200, 1800), "reg": {"portrait": True}}, {}]
    pdirT, pageT, _ = project("sm_tilt", specT, {"cuts_only": True})
    jobT = types.SimpleNamespace(slug="sm_tilt", P=lambda *a: os.path.join(pdirT, *a))
    with contextlib.redirect_stdout(io.StringIO()):
        lmT = PR._lf_motion(jobT)
    nmT = {i: SM.name(lmT[i][0]) if i in lmT else None for i in range(1, 8)}
    ok(nmT[1] == "still_tilt" and nmT[3] == "still_tilt" and nmT[4] == "still_pan" and nmT[6] is None
       and all(nmT[i] in MIXN for i in (2, 5, 7)),
       f"the export (_lf_motion) plays what the page plays: the flagged 2000 px cover + the portrait tilt, the panorama pans, the "
       f"landscapes take the mix, the 1200 px flagged cover stays its card - {nmT}")
    ok('id="s1c" class="icard"' not in pageT and 'id="s6c" class="icard"' in pageT
       and re.search(r'<img id="s1" class="clip media"[^>]*style="transform-origin:50\.00% 50\.00%;left:0\.00px;top:-900\.00px;'
                     r'width:1920\.00px;height:2880\.00px"', pageT) is not None
       and re.search(r'<img id="s4" class="clip media"[^>]*style="transform-origin:50\.00% 50\.00%;left:-727\.50px;top:0\.00px;'
                     r'width:3375\.00px;height:1080\.00px"', pageT) is not None,
       "the page: the flagged cover is no inset card any more - its <img> is the whole picture at its cover size (1920x2880, centred), "
       "the panorama's too (3375x1080); the small cover keeps its card")
    tw1 = re.search(r'tl\.fromTo\("#s1",\{scale:1,xPercent:0,yPercent:(-?[\d.]+)\},\{scale:1,xPercent:0,yPercent:(-?[\d.]+),'
                    r'duration:([\d.]+),ease:"kb"\}', pageT)
    ok(bool(tw1) and near(abs(float(tw1.group(1)) - float(tw1.group(2))) / 100 * 2880 / float(tw1.group(3)), 0.06 * W, 0.6),
       f"  ... its tween: a tilt at 6 %W a second across its own height, no zoom, ease kb ({tw1.group(0)[:110] if tw1 else 'no tween'})")
    pgT = PR.Page(os.path.join(pdirT, "hf", "index.html"), W, H)
    worstT, n_fr, n_pt = 0.0, 0, 0
    for sid, (mvd, cs, dur) in sorted(lmT.items()):
        if not SM.is_still(mvd) or f"s{sid}" not in pgT.by_id:
            continue
        info = PR.probe(os.path.join(pdirT, "media", f"p{sid}.png"))
        at, _ = PR._lf_cam(mvd, cs, dur, info, ctx)
        cam = pgT.cam(pgT.by_id[f"s{sid}"], info)       # (premiere's page reader: the <img> box, its origin + tweens, cover)
        n_pt += SM.name(mvd) in ("still_tilt", "still_pan")
        for i in range(0, int(dur * 30)):
            t = cs + i / 30
            (k1, x1, y1), (k2, x2, y2) = at(t), cam(t)
            worstT = max(worstT, abs(k1 - k2) * max(info["v"]["w"], info["v"]["h"]), abs(x1 - x2), abs(y1 - y2))
            n_fr += 1
    ok(n_pt == 3 and n_fr > 400 and worstT < 0.05,
       f"KEYFRAME EQUIVALENCE: the exported camera (premiere._lf_cam - Premiere, CapCut and Fast export all use it) = the page as the "
       f"browser draws it (premiere.Page: the <img> box + its tweens + object-fit cover), {n_fr} frames of 6 stills (3 tilts / pans): "
       f"off by at most {worstT:.4f} px")
    if SM.name((lmT.get(1) or (None,))[0]) != "still_tilt":                  # (an export with no tilt: both checks fail, the rest runs)
        ok(False, f"Premiere keyframes of the tilt: the export has no tilt on the cover ({lmT.get(1)})")
        ok(False, "CapCut keyframes of the tilt: no tilt to carry")
    else:
        mvd, cs, dur = lmT[1]
        src = os.path.join(pdirT, "media", "p1.png")
        at, _ = PR._lf_cam(mvd, cs, dur, PR.probe(src), ctx)
        clT = PR._camera([{"src": src, "file": "p1.png", "t0": cs, "t1": cs + dur, "a": 0.0, "name": "shot 1", "still": True,
                           "cam_still": True, "cam": at, "cam_steps": []}], ctx)[0]
        skT, ckT = clT.get("skeys") or [], clT.get("ckeys") or []
        frs = range(int(round(cs * 30)), int(round((cs + dur) * 30)) - 1)
        errT = max((abs(lerp(ckT, F / 30)[1] - (at(F / 30 + 1e-4)[2] - H / 2) / 3000) for F in frs), default=1.0) if ckT else 1.0
        trv = abs(ckT[0][1][1] - ckT[-1][1][1]) * 3000 if ckT else 0.0
        full = abs(at(cs)[2] - at(cs + dur)[2])                # (the keys end on the clip's last frame, 1/30 s before the move does)
        ok(len(ckT) >= 4 and errT <= 0.0005 and near(trv, abs(at(ckT[-1][0] + 1e-4)[2] - at(ckT[0][0] + 1e-4)[2]), 0.5)
           and near(full, 0.06 * W * dur, 0.5) and skT and all(near(v, skT[0][1], 1e-6) for _, v in skT) and near(skT[0][1], 96.0, 0.01),
           f"Premiere keyframes of the tilt: {len(ckT)} Center keys follow its kb curve (off {errT:.5f} of the picture), {full:.0f} px of "
           f"travel in {dur:.1f} s (6 %W a second), Scale held at {skT[0][1] if skT else None} % (its cover size, no zoom)")
        cc_ckT = CC.Draft._offsets(ckT, 0, int(round(dur * 1e6)), lambda v: v)
        ok(len(cc_ckT) == len(ckT) and cc_ckT[0][0] == 0 and all(b[0] > a[0] for a, b in zip(cc_ckT, cc_ckT[1:])),
           f"CapCut keyframes of the tilt: the same {len(cc_ckT)} Position keys on the clip's own clock")
    real_extras = PR._lf_extras
    PR._lf_extras = lambda *a, **k: []
    try:
        with contextlib.redirect_stdout(io.StringIO()):
            v1T, _ = PR.pic_longform(types.SimpleNamespace(
                job=types.SimpleNamespace(slug="sm_tilt", P=jobT.P), words=[], dur=27.6, notes=[], plain=[], fps=30, w=W, h=H,
                slice=lambda a, b, n: {"name": n, "rendered": True, "t0": a, "t1": b, "src": "", "a": a},
                S=types.SimpleNamespace(_txt=lambda o: "")))
    finally:
        PR._lf_extras = real_extras
    ok(any(c_.get("still") and c_["name"].startswith("shot 1") and c_.get("cam") for c_ in v1T)
       and any(c_.get("rendered") and c_["name"] == "shot 6" for c_ in v1T),
       "Premiere / CapCut / Fast export (pic_longform): the tilting cover is the PICTURE on V1 with its camera, the small cover the "
       "rendered card")
    footT = [e.id for e in pgT.els if e.tag in ("video", "img") and re.fullmatch(r"s\d+", e.id or "") and "media" in e.cls
             and "bgvid" not in e.cls]
    ok("s1" in footT and "s4" in footT and "s6" not in footT,
       f"Fast export's graphics page (studio/fastx.py's footage rule) takes the tilting cover + the panorama off to V1, like every "
       f"photo - the small cover stays a graphic ({footT})")

    # ------------------------------------------------------------------ 6. slice keeps the picks in plan.json
    print("slice (render parts) keeps the picks:")
    pdir3, _, _ = project("sm_slice", [{}, {}, {"ov": OV}, {}, {}, {}], {"cuts_only": True})
    with contextlib.redirect_stdout(io.StringIO()):
        SL.slice_project("sm_slice", 2)
    parts_made += [os.path.join("projects", "sm_slice_p1"), os.path.join("projects", "sm_slice_p2")]
    main = json.load(open(os.path.join(pdir3, "plan.json"), encoding="utf-8"))
    p1 = json.load(open(os.path.join("projects", "sm_slice_p1", "plan.json"), encoding="utf-8"))
    p2 = json.load(open(os.path.join("projects", "sm_slice_p2", "plan.json"), encoding="utf-8"))
    by = {s["id"]: s.get("movement") for s in main["shots"]}
    ok(all(SM.is_still(m_) for m_ in by.values()) and all(s.get("movement") == by[s["id"]] for s in p1["shots"] + p2["shots"]),
       "the picks are written into plan.json once and every part plays them as written")
    ok(all(SM.name(by[a]) != SM.name(by[b]) or SM.name(by[a]) == "still_hold" for a, b in zip(range(1, 6), range(2, 7))),
       "  ... never twice the same move across the part join")
    t_before = os.path.getmtime(os.path.join(pdir3, "plan.json"))
    with contextlib.redirect_stdout(io.StringIO()):
        SL.slice_project("sm_slice", 2)
    ok(os.path.getmtime(os.path.join(pdir3, "plan.json")) == t_before, "  ... a 2nd slice changes nothing (plan.json is not written again)")

    # ------------------------------------------------------------------ 7. the image-first plan flag
    print("the image-first plan flag (style-agnostic, off by default):")
    base = PG._base_prompt("Learjet 60")
    img = PG._base_prompt("Learjet 60", image_first=True)
    ok(PG._MIX in base and PG.IMAGE_FIRST not in base, "off: the prompt is the old one (55 % video, never two non-video in a row)")
    ok(PG._MIX not in img and PG._MIX_IMG in img and PG.IMAGE_FIRST in img and img.index(PG.IMAGE_FIRST) < img.index("OVERLAY RULES"),
       "on: the image-first mix (stills up to 5 in a row, clips only where motion is the point)")
    ok(img.format(k=1, n=1, lines="0.0 | x", subject="Learjet 60").count("IMAGE-FIRST") == 2, "  ... and the prompt still formats")
    ok(PG.image_first(None, {}) is False and PG.image_first({"plan": {"image_first": True}}, {}) is True
       and PG.image_first(None, {"image_first": True}) is True and PG.image_first({"plan": {"image_first": False}}, {"image_first": True}) is False
       and PG.image_first({"plan": {}}, {"image_first": "yes"}) is False,
       "on only when a style's plan or plan.json says image_first: true (a style's false wins)")
    from studio import styles as ST
    ok(not any(isinstance(x.get("plan"), dict) and x["plan"].get("image_first") for x in ST.STYLES),
       "no catalog style turns it on yet (item 7 waits for Papa Tahibou TALL)")
    slug = "sm_plan"
    pp = os.path.join("projects", slug)
    os.makedirs(pp, exist_ok=True)
    sent = [f"The jet number {i} flew over the city of Wichita in the year {1990 + i}." for i in range(12)]
    words, t = [], 0.0
    for sx in sent:
        for wd_ in sx.split():
            words.append({"w": wd_, "s": round(t, 2), "e": round(t + 0.3, 2)}); t += 0.3
        t += 0.4
    json.dump({"duration": words[-1]["e"] + 0.5, "words": words, "audio": wav}, open(os.path.join(pp, "words.json"), "w", encoding="utf-8"))
    json.dump({"slug": slug, "status": "waiting", "options": {}}, open(os.path.join(pp, "job.json"), "w", encoding="utf-8"))
    with contextlib.redirect_stdout(io.StringIO()):
        P = PG.prepare(slug, None, "Learjet 60", log=lambda *a: None)
    starts = P["starts"]

    def plan_with(flag):
        P["image_first"] = flag
        raw = [{"start": s0, "kind": "video" if i in (0, len(starts) - 1) else "image", "queries": ["Learjet 60 jet"],
                "must_show": "the jet", "overlays": [], "beat": "place", "burn": "film" if i == 3 else None}
               for i, s0 in enumerate(starts)]
        with contextlib.redirect_stdout(io.StringIO()):
            return PG.finish(slug, P, raw, log=lambda *a: None)

    def runs(pl):
        out, cur = [], 0
        for s in pl["shots"]:
            if s["kind"] != "video":
                cur += 1
            elif cur:
                out.append(cur); cur = 0
        return out + ([cur] if cur else [])
    p_off, p_on = plan_with(False), plan_with(True)
    ok(max(runs(p_off)) == 1 and "image_first" not in p_off, f"off: never two non-video shots in a row (runs {runs(p_off)})")
    ok(max(runs(p_on)) == PG.IMAGE_RUN and p_on.get("image_first") is True and sum(runs(p_on)) > sum(runs(p_off)),
       f"on: stills run up to {PG.IMAGE_RUN} in a row (runs {runs(p_on)}), plan.json says image_first")
    ok(any(s.get("beat") == "place" for s in p_on["shots"] if s["kind"] != "video") and not any(s.get("beat") for s in p_on["shots"] if s["kind"] == "video")
       and any(s.get("burn") == "film" for s in p_on["shots"]),
       'the planner\'s "beat" (stills) and "burn" (any cut) tags reach plan.json')
    part = {"k": 1, "t0": 0.0, "t1": float(P["wd"]["duration"]) + 0.4, "first": 0, "last": len(P["sents"]) - 1}
    P["image_first"] = False
    br_off = PA._prompt(slug, P, part, 1, "", [], [])
    P["image_first"] = True
    P["prompt"] = PG._base_prompt("Learjet 60", image_first=True)
    br_on = PA._prompt(slug, P, part, 1, "", [], [])
    ok("Never two non-video shots (image / screenshot) in a row." in br_off and "Never two non-video" not in br_on
       and f"up to {PG.IMAGE_RUN} in a row" in br_on, "the planner agents' brief says the same rule as the merge (off / on)")

    # ------------------------------------------------------------------ 8. the review fixes on the build / slice / --only / export paths
    print("review fixes (2026-11-13) on the real paths:")
    real_sc, seen = HB._shot_copies, []
    HB._shot_copies = lambda els, own_, hf: (seen.append(own_), [])[1]
    try:
        for i_, (label, specs, extra) in enumerate((
                ("DOC-CALM, video - photo - video", [{"video": True}, {}, {"video": True}], {}),
                ('plan still_moves "cycle", photo - video', [{}, {"video": True}], {"still_moves": "cycle"}),
                ('a photo\'s own "zoom_in", then a video', [{"movement": "zoom_in"}, {"video": True}], {}),
                ("a HUD still, then a video", [{"hud": True}, {"video": True}], {}))):
            seen.clear()
            err = None
            try:
                project(f"sm_own{i_}", specs, dict(extra, motion=True))
            except Exception as e:                     # noqa: BLE001
                err = f"{e.__class__.__name__}: {e}"
            stems = {f"clip{j}" for j, sp in enumerate(specs, 1) if sp.get("video")}
            got = seen[-1] if seen else None
            ok(err is None and isinstance(got, dict) and set(got) == stems and all(isinstance(v, tuple) for v in got.values()),
               f"hf_build with motion on, {label}: builds, and the template copies of every shot clip are normalised "
               f"({err or got})")
    finally:
        HB._shot_copies = real_sc
    _, page_h, _ = project("sm_hudpick", [{"hud": True, "movement": {"move": "still_push", "ease": "kb", "by": "calm"}}, {}], {})
    ok('tl.fromTo("#s1",{scale:1.0},{scale:1.012,' in page_h,
       "a pick left on a HUD still (My gameplay placed after it) plays the HUD drift, never a push that crops the HUD")
    _, page_p, _ = project("sm_pack", [{"reg": {"gta6": "trailer2:41.00"}}, {"reg": {"gta6": "extended:770.03", "hud": True}},
                                       {"reg": {"gta6": "trailer2:13.67"}, "movement": {"move": "still_push", "ease": "kb", "by": "calm"}}], {})
    ok('tl.fromTo("#s1",{scale:1},{scale:1.06,' in page_p and 'tl.fromTo("#s2",{scale:1.0},{scale:1.012,' in page_p
       and 'tl.fromTo("#s3",{scale:1},{scale:1.06,' in page_p and page_p.count('data-cam="pack"') == 3,
       "an official GTA 6 pack still plays the pack push 1.00 -> 1.06 (no still move - a pick left on it neither), a pack HUD still the "
       "1.2 % drift; each one marked data-cam=\"pack\" (2026-11-16, bug mwjmxkk5)")

    # an edit after the render, then slice again (a full render / Fast export): the picker's picks are picked again
    pdir4, _, _ = project("sm_edit", [{}, {}, {}, {}, {"movement": {"move": "still_push"}}, {}], {"cuts_only": True})
    with contextlib.redirect_stdout(io.StringIO()):
        SL.slice_project("sm_edit", 2)
    parts_made += [os.path.join("projects", "sm_edit_p1"), os.path.join("projects", "sm_edit_p2")]
    pl4 = json.load(open(os.path.join(pdir4, "plan.json"), encoding="utf-8"))
    first4 = {s["id"]: s.get("movement") for s in pl4["shots"]}
    pl4["shots"][1]["overlays"] = OV                   # a stat overlay on still 2
    json.dump(pl4, open(os.path.join(pdir4, "plan.json"), "w", encoding="utf-8"))
    picture(os.path.join(pdir4, "media", "p3.png"), (1500, 844), 33)   # still 3's picture swapped for a small one
    with contextlib.redirect_stdout(io.StringIO()):
        SL.slice_project("sm_edit", 2)
    pl4 = json.load(open(os.path.join(pdir4, "plan.json"), encoding="utf-8"))
    after4 = {s["id"]: s.get("movement") for s in pl4["shots"]}
    fresh = json.loads(json.dumps(pl4["shots"]))
    for s in fresh:
        if isinstance(s.get("movement"), dict) and s["movement"].get("by"):
            s.pop("movement")
    with contextlib.redirect_stdout(io.StringIO()):
        SM.assign(fresh, json.load(open(os.path.join(pdir4, "sources.json"), encoding="utf-8")), pl4, pdir4)
    fresh4 = {s["id"]: s.get("movement") for s in fresh}
    ok(SM.name(after4[2]) in ("still_hold", "still_creep") and after4 == fresh4 and after4[5] == {"move": "still_push"},
       f"slice again after an edit: still 2 (a new overlay) {SM.name(first4[2])} -> {SM.name(after4[2])}, still 3 (a smaller picture) "
       f"{SM.name(first4[3])} -> {SM.name(after4[3])} - the same as a fresh pick; the own push of still 5 kept")
    p2_4 = json.load(open(os.path.join("projects", "sm_edit_p2", "plan.json"), encoding="utf-8"))
    ok(all(s.get("movement") == after4[s["id"]] for s in p2_4["shots"]), "  ... and the parts get the new picks")
    pl4["shots"] = [s for s in pl4["shots"] if s["id"] != 3]          # a shot removed between two picks
    json.dump(pl4, open(os.path.join(pdir4, "plan.json"), "w", encoding="utf-8"))
    with contextlib.redirect_stdout(io.StringIO()):
        SL.slice_project("sm_edit", 2)
    nm4 = [SM.name(s.get("movement")) for s in json.load(open(os.path.join(pdir4, "plan.json"), encoding="utf-8"))["shots"]]
    ok(all(a != b or a == "still_hold" for a, b in zip(nm4, nm4[1:])), f"  ... a shot removed: no move twice in a row ({nm4})")

    # the assembly line: slice before the fetch (no pictures yet), then each part built when it is final (render_parts._refresh_parts)
    from studio import render_parts as RP, procprio
    pdir5, _, _ = project("sm_line", [{}] * 6, {"cuts_only": True})
    src5 = os.path.join(pdir5, "sources.json")
    reg5 = json.load(open(src5, encoding="utf-8"))
    json.dump({}, open(src5, "w", encoding="utf-8"))
    with contextlib.redirect_stdout(io.StringIO()):
        SL.slice_project("sm_line", 2)
    parts_made += [os.path.join("projects", "sm_line_p1"), os.path.join("projects", "sm_line_p2")]
    json.dump(reg5, open(src5, "w", encoding="utf-8"))
    real_root, real_run = RP.ROOT, procprio.run
    RP.ROOT = TMP
    procprio.run = lambda cmd, low=None, say=None, **kw: (HB.build(cmd[-1]) or 0)
    try:
        with contextlib.redirect_stdout(io.StringIO()):
            r1, r2 = RP._refresh_parts("sm_line", [1], 2), RP._refresh_parts("sm_line", [2], 2)
    finally:
        RP.ROOT, procprio.run = real_root, real_run
    pl5 = json.load(open(os.path.join(pdir5, "plan.json"), encoding="utf-8"))
    fresh5 = json.loads(json.dumps(pl5["shots"]))
    for s in fresh5:
        s.pop("movement", None)
    with contextlib.redirect_stdout(io.StringIO()):
        SM.assign(fresh5, reg5, pl5, pdir5)
    g5 = {s["id"]: s.get("movement") for s in fresh5}
    parts5 = [json.load(open(os.path.join("projects", f"sm_line_p{k}", "plan.json"), encoding="utf-8"))["shots"] for k in (1, 2)]
    ok(r1 and r2 and all(s.get("movement") == g5[s["id"]] for ps_ in parts5 for s in ps_),
       "assembly line (slice before the fetch, each part built later by --only): every part plays the WHOLE video's picks - "
       + ", ".join(SM.name(g5[i]).replace("still_", "") for i in sorted(g5)))
    pages5 = [open(os.path.join("projects", f"sm_line_p{k}", "hf", "index.html"), encoding="utf-8").read() for k in (1, 2)]

    def scales(page, sid):
        m_ = re.search(r'tl\.(?:fromTo|set)\("#s%d",\{scale:([\d.]+)[^}]*\}(?:,\{scale:([\d.]+))?' % sid, page)
        return (float(m_.group(1)), float(m_.group(2) or m_.group(1))) if m_ else None
    want = {i: SM.resolve(g5[i], 0, 4, (3000, 1688))["segs"][0][2] for i in g5}
    ok(all(scales(pages5[0 if i <= 3 else 1], i) and near(scales(pages5[0 if i <= 3 else 1], i)[0], want[i][0], 1e-3)
           and near(scales(pages5[0 if i <= 3 else 1], i)[1], want[i][1], 1e-3) for i in g5)
       and SM.name(g5[3]) != SM.name(g5[4]),
       f"  ... the built pages play them: no move twice in a row across the part join ({SM.name(g5[3])} | {SM.name(g5[4])})")

    # 2nd review: the assembly line renders a part (a thread: _refresh_parts) while its main loop writes plan.json (review steps: a
    # hard-miss card, a redo's new searches + avoid list, a fill split) - the render's whole-video pick must never write back the
    # plan.json it loaded before (it undid those edits)
    import threading
    from studio import review as RV
    pdir8, _, _ = project("sm_race", [{}] * 6, {"cuts_only": True})
    src8 = os.path.join(pdir8, "sources.json")
    reg8 = json.load(open(src8, encoding="utf-8"))
    json.dump({}, open(src8, "w", encoding="utf-8"))
    with contextlib.redirect_stdout(io.StringIO()):
        SL.slice_project("sm_race", 2)                 # (sliced before the fetch: no picks in plan.json yet)
    parts_made += [os.path.join("projects", "sm_race_p1"), os.path.join("projects", "sm_race_p2")]
    json.dump(reg8, open(src8, "w", encoding="utf-8"))
    began, wrote, res8 = threading.Event(), threading.Event(), []
    real_info, real_root, real_run = SM.info_for, RP.ROOT, procprio.run

    def slow_info(root_, rel_):                        # (the picker reads the first picture: the review step lands meanwhile)
        began.set()
        wrote.wait(30)
        return real_info(root_, rel_)
    SM.info_for, RP.ROOT = slow_info, TMP
    procprio.run = lambda cmd, low=None, say=None, **kw: 0
    try:
        with contextlib.redirect_stdout(io.StringIO()):
            th = threading.Thread(target=lambda: res8.append(RP._refresh_parts("sm_race", [1], 2)))
            th.start()
            began.wait(30)
            pl8 = json.load(open(os.path.join(pdir8, "plan.json"), encoding="utf-8"))
            pl8["shots"][4].update(kind="card", card={"text": "THE CANAL"}, miss="hard", avoid=["vid123"])
            RV._write_json(os.path.join(pdir8, "plan.json"), pl8)
            wrote.set()
            th.join(120)
    finally:
        wrote.set()
        SM.info_for, RP.ROOT, procprio.run = real_info, real_root, real_run
    s8 = json.load(open(os.path.join(pdir8, "plan.json"), encoding="utf-8"))["shots"][4]
    p8 = json.load(open(os.path.join("projects", "sm_race_p1", "plan.json"), encoding="utf-8"))["shots"]
    ok(res8 == [True] and s8.get("kind") == "card" and s8.get("miss") == "hard" and s8.get("avoid") == ["vid123"]
       and all(SM.is_still(s.get("movement")) for s in p8),
       f"assembly line: a review step's plan.json edit made while a part renders is kept (shot 5: {s8.get('kind')}, miss "
       f"{s8.get('miss')}, avoid {s8.get('avoid')}) - the part still gets the whole video's picks")

    # 2nd review: render_parts --only / the assembly line / the render doctor with NO edit: the parts keep exactly their moves
    pdir9, _, _ = project("sm_only", [{}] * 12, {"cuts_only": True}, step=2.0)
    real_root, real_run = RP.ROOT, procprio.run
    RP.ROOT = TMP
    procprio.run = lambda cmd, low=None, say=None, **kw: 0
    changed9, n9 = [], 0
    try:
        for parts9 in (2, 3):
            with contextlib.redirect_stdout(io.StringIO()):
                SL.slice_project("sm_only", parts9)
            parts_made += [os.path.join("projects", f"sm_only_p{k}") for k in range(1, parts9 + 1)]
            pp9 = lambda k: os.path.join("projects", f"sm_only_p{k}")
            before9 = {k: json.load(open(os.path.join(pp9(k), "plan.json"), encoding="utf-8")) for k in range(1, parts9 + 1)}
            for k in range(1, parts9 + 1):                 # (every part built: the others are fixed when one is built again)
                os.makedirs(os.path.join(pp9(k), "hf"), exist_ok=True)
                open(os.path.join(pp9(k), "hf", "index.html"), "w", encoding="utf-8").write("<html></html>")
            for k in range(1, parts9 + 1):
                with contextlib.redirect_stdout(io.StringIO()):
                    RP._refresh_parts("sm_only", [k], parts9)
                after9 = json.load(open(os.path.join(pp9(k), "plan.json"), encoding="utf-8"))
                n9 += 1
                changed9 += [(f"--only {k}/{parts9}", a["id"], (a.get("movement") or {}).get("dir"), (b.get("movement") or {}).get("dir"))
                             for a, b in zip(before9[k]["shots"], after9["shots"]) if a.get("movement") != b.get("movement")]
                if after9 != before9[k]:
                    changed9.append((f"--only {k}/{parts9}", "plan.json"))
    finally:
        RP.ROOT, procprio.run = real_root, real_run
    ok(not changed9, f"render_parts --only with no edit ({n9} part re-builds of 12 stills in 2 / 3 parts): every part's plan.json and its "
                     f"still moves stay exactly as slice wrote them {changed9[:4]}")

    # 2nd review: a held name lower third over 2 s stills (teal_dossier: "cut every ~2 s") - the page and the export
    pdir10, page10, _ = project("sm_held", [{"template": low3["template"]}, {}, {}, {}, {}],
                                {"motion": True, "theme": "teal_dossier", "style": "teal_dossier", "cuts_only": True}, step=2.0)

    def tween(page, sid):
        m_ = re.search(r'tl\.(?:fromTo|set)\("#s%d",\{scale:([\d.]+),xPercent:(-?[\d.]+)[^}]*\}(?:,\{scale:([\d.]+),xPercent:(-?[\d.]+))?' % sid, page)
        return (float(m_.group(1)), float(m_.group(3) or m_.group(1)), float(m_.group(2)), float(m_.group(4) or m_.group(2))) if m_ else None
    tw10 = {i: tween(page10, i) for i in range(1, 6)}
    with contextlib.redirect_stdout(io.StringIO()):
        lm10 = PR._lf_motion(types.SimpleNamespace(slug="sm_held", P=lambda *a: os.path.join(pdir10, *a)))
    ok(all(tw10[i] and tw10[i][1] / tw10[i][0] <= 1.029 and tw10[i][2] == tw10[i][3] for i in (2, 3))
       and all(SM.name(lm10.get(i, (None,))[0]) in ("still_creep", "still_hold") for i in (2, 3)),
       f"teal_dossier_lower held over shots 2 + 3 on the page: they creep / hold under it, no push or drift (page {tw10[2]} / {tw10[3]}; "
       f"the Premiere / CapCut export: {SM.name(lm10.get(2, (None,))[0])} / {SM.name(lm10.get(3, (None,))[0])})")

    # Premiere / CapCut export of a video rendered BEFORE this update: its pages play the old cycle
    pdir6, page6, _ = project("sm_old", [{}, {}, {}], {"still_moves": "cycle"})
    open(os.path.join(pdir6, "hf", "index.html"), "w", encoding="utf-8").write(page6.replace(SM.EASES_JS, ""))
    pl6 = json.load(open(os.path.join(pdir6, "plan.json"), encoding="utf-8"))
    pl6.pop("still_moves")
    json.dump(pl6, open(os.path.join(pdir6, "plan.json"), "w", encoding="utf-8"))
    with contextlib.redirect_stdout(io.StringIO()):
        lm6 = PR._lf_motion(types.SimpleNamespace(slug="sm_old", P=lambda *a: os.path.join(pdir6, *a)))
    ok([lm6.get(i, (None,))[0] for i in (1, 2, 3)] == ["zoom_in", "pan_right", "zoom_out"],
       f"an export of a video rendered before the still moves: the stills keep the cycle its pages play ({[lm6.get(i, (None,))[0] for i in (1, 2, 3)]})")

    # a shot's own "burn" on the first shot of a render part
    pdir7, _, _ = project("sm_burn", [{}, {}, {"burn": "film"}, {}, {"burn": "film"}, {}, {}, {}], {})
    with contextlib.redirect_stdout(io.StringIO()):
        SL.slice_project("sm_burn", 2)
        parts_made += [os.path.join("projects", "sm_burn_p1"), os.path.join("projects", "sm_burn_p2")]
        HB.build("sm_burn_p1")
        HB.build("sm_burn_p2")
    if films:
        pg7 = [open(os.path.join("projects", f"sm_burn_p{k}", "hf", "index.html"), encoding="utf-8").read() for k in (1, 2)]
        bn1 = re.findall(r'<video id="bn(\d+)" class="clip burn" data-start="([\d.]+)" data-duration="([\d.]+)"', pg7[0])
        bn2 = re.findall(r'<video id="bn(\d+)" class="clip burn" data-start="([\d.]+)" data-duration="([\d.]+)"', pg7[1])
        ok([b[0] for b in bn1] == ["2"] and len(bn2) == 1 and bn2[0][:2] == ("0", "0.000") and 0.30 <= float(bn2[0][2]) <= 0.40 + 1e-9,
           f'a "burn" on the shot that opens a render part: its flash starts on the part\'s first frame (p1 {bn1}, p2 {bn2})')
        job7 = types.SimpleNamespace(slug="sm_burn", P=lambda *a: os.path.join(pdir7, *a))
        ctx7 = types.SimpleNamespace(job=job7, fps=30, dur=31.6, w=W, h=H, words=[], chrome=[], persist=[], notes=[])
        pl7 = json.load(open(os.path.join(pdir7, "plan.json"), encoding="utf-8"))
        reg7 = json.load(open(os.path.join(pdir7, "sources.json"), encoding="utf-8"))
        clean7 = {s["id"] for s in pl7["shots"]}
        real_proj = PR.PROJ
        PR.PROJ = os.path.join(TMP, "projects")        # (the export finds the parts next to the project)
        try:
            with contextlib.redirect_stdout(io.StringIO()):
                ex_page = PR._lf_extras(ctx7, pl7, pl7["shots"], reg7, clean7)
            os.replace(os.path.join("projects", "sm_burn_p2", "hf", "index.html"), os.path.join("projects", "sm_burn_p2", "hf", "gone.html"))
            ctx7.notes = []
            with contextlib.redirect_stdout(io.StringIO()):
                ex_gone = PR._lf_extras(ctx7, pl7, pl7["shots"], reg7, clean7)
        finally:
            PR.PROJ = real_proj
        ok(any(near(a, 16.0, 0.05) and lab.startswith("bn") for a, b, lab in ex_page)
           and any(16.0 - 1e-6 <= a <= 16.05 and lab == "light leak" for a, b, lab in ex_gone),
           f"  ... the Premiere / CapCut export carries it, from the page and by the rules when the page is gone "
           f"({[x for x in ex_page if 15 < x[0] < 17]} / {[x for x in ex_gone if 15 < x[0] < 17]})")
    else:
        print("  skip no film burns in library/fx on this PC: the burn on a part's first shot was not checked")

    wn = json.load(open(os.path.join(ROOT, "library", "whatsnew.json"), encoding="utf-8"))
    wn = wn.get("entries", wn) if isinstance(wn, dict) else wn
    ent = next((e for e in wn if isinstance(e, dict) and e.get("id") == "2026-11-13-still-moves"), {})
    txt = " ".join([ent.get("title", "")] + ent.get("items", []))
    ok(ent and "same quick zoom on every picture" not in txt and "never get the same move" not in txt and "never blown up" not in txt,
       "What's new says what the moves really do (no 'the same zoom on every picture', 'never the same move', 'never blown up')")
    ids_ = [e.get("id") for e in wn if isinstance(e, dict)]
    km = next((e for e in wn if isinstance(e, dict) and e.get("id") == "2026-11-16-photo-moves"), {})
    tk_ = json.dumps(km, ensure_ascii=False)
    wd_ = [e for e in wn if isinstance(e, dict)]
    v5_, pm_ = (ids_.index("2026-11-16-v5") if "2026-11-16-v5" in ids_ else -1), (ids_.index(km["id"]) if km else -1)
    # (2026-11-18 builder: the owner's order since e3952fe - V5 on top, Smart finder right under it, newer feature entries next -
    #  moved this entry down; it stays BELOW V5 with only feature entries between them, never a Fix or a V5.x point entry)
    ok(km and v5_ >= 0 and pm_ > v5_ and all(not str(e.get("title", "")).startswith(("Fix:", "Fixes:", "V5")) for e in wd_[v5_ + 1:pm_])
       and not km.get("title", "").startswith(("Fix:", "Fixes:")) and all(w in tk_ for w in ("tilt", "pan", "pull", "Premiere", "CapCut"))
       and not any(w in tk_ for w in (".py", "studio.", "still_", "plan.json", "%W", "kb")) and km.get("try"),
       f"What's new: the tilt / pan entry BELOW the V5 entry (not on top; only feature entries between them), in plain words ({ids_[:4]})")
finally:
    os.chdir(TMP)
    for p_ in parts_made:
        with contextlib.suppress(Exception):
            SL._remove_part(p_)
    os.chdir(HERE)
    if old_env is None:
        os.environ.pop("YTA_NO_AUTO_SFX", None)
    else:
        os.environ["YTA_NO_AUTO_SFX"] = old_env
    shutil.rmtree(TMP, ignore_errors=True)

print(f"\n{'ALL OK' if not BAD else f'{len(BAD)} FAILED'} ({N[0]} checks)")
sys.exit(1 if BAD else 0)
