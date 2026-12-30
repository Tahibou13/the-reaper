"""talkfx self-test (studio/talkfx): no network, no real footage - synthetic frames and a 2 s lavfi test video only.

  .venv\\Scripts\\python.exe tools\\talkfx_selftest.py [--batch core|a|b|c|d] [--quick]   -> "ALL OK (N checks)" or the failures

 1 REGISTRY   every batch file imports on its own, every effect has complete metadata, names are planned ones, aliases / looks resolve
              (an alias of an effect a batch has not ported yet is reported as pending, not a failure)
 2 BRAND LINT every string / colour in the batch files: no platform / AI brand names, no @handles, no brand colours (use c.accent)
 3 REFUSAL    effects that need images / numbers / text refuse without them (check() and Refuse at draw time)
 4 SYNTHETIC  every effect (and every look) at 360x640 (9:16) and 640x360 (16:9) at 3 moments: finite, 0-1, deterministic; NOTHING
              over the face (the flat synthetic face stays one colour wherever the effect's camera moved it - every effect but the
              face="rebuild" ones, whose frame IS the effect for a moment); the FACE GUARD (face="guard" graphics that leave the camera
              alone change < 12 % of the face pixels; face="grade" effects regrade the whole frame on purpose); ms a frame vs its class
 5 PIPELINE   request parsing (word / second time params, windows, zoom schedules), cam_at, the facecam / clipper hooks' HTML on a
              fake render, the density guard's talkfx kinds, video_hash == facecam.face_hash, and one real render of a lavfi video
              (decode -> matte -> faces -> effects -> encode): exact frame count, colours round-trip within 3/255
 6 REVIEW     RIM (the lights-off effects leave no pale rim at the hair on a light wall), GROUP (other faces = tracks that share frames
              with the speaker's, their matte, the face guard on them, the share of the behind content they hide, the report + the
              engine's skip), MEMORY (a render streams: no growth per frame), the member's big photos capped, STYLES (#facev rules reach
              the talkfx clips, window / card layouts skip them), PLACEMENT (comment bar off the face guard, carousel + stamp inside
              the frame in 16:9, cover-star editorial ink on a dark / light top)
"""
import os as _yo, sys as _ys; _ys.path.insert(0, _yo.path.dirname(_yo.path.dirname(_yo.path.abspath(__file__))))  # licence: also when run by path
from yta_license import require as _yta_require; _yta_require()
import argparse
import ast
import importlib
import json
import math
import os
import shutil
import subprocess
import sys
import tempfile
import time

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PLANNED = {
    "core": ["locked-on", "backdrop-word"],
    "a": ["lean-in", "slow-push", "moody", "spotlight", "led-sign", "rabbit-hole", "dot-reveal", "pause-point", "glass-widgets"],
    "b": ["red-collage", "headline-box", "split-headline", "cover-star", "reject-stamp", "countdown-flip", "scribble", "match-cut",
          "comment-box"],
    "c": ["noise", "lineup", "orbit", "carousel-spin", "phone-fan", "profile-wall", "check-pills", "broll-split", "headline-wall",
          "pastel-word"],
    "d": ["glass-graph", "the-bill", "checklist", "todo", "toggles", "tier-list", "timeline", "tap", "uninstall", "shortcut-rain"],
}
ALL_PLANNED = {n for v in PLANNED.values() for n in v}
COST_MS = {"low": 60, "medium": 200, "high": 400}       # ms a 1080x1920 frame

FAILS, OKS = [], [0]


def ok(cond, msg):
    if cond:
        OKS[0] += 1
    else:
        FAILS.append(msg); print("  FAIL", msg)
    return cond


# ================================================================ synthetic frame
def synth(W, H, seed=0):
    """a gradient room + a speaker: ellipse head + shoulders (matte), face box -> (img, m, (fx, fy, fw))"""
    rng = np.random.default_rng(seed)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    img = np.dstack([0.25 + 0.4 * xx / W, 0.3 + 0.3 * yy / H, 0.45 - 0.2 * xx / W]).astype(np.float32)
    img += rng.normal(0, 0.01, img.shape).astype(np.float32)
    D = min(W, 0.75 * H)
    fx, fy, fw = W * 0.5, H * (0.38 if H > W else 0.42), D * 0.26
    head = ((xx - fx) / (fw * 0.6)) ** 2 + ((yy - fy) / (fw * 0.8)) ** 2 < 1
    body = (((xx - fx) / (fw * 1.6)) ** 2 + ((yy - (fy + fw * 2.2)) / (fw * 1.6)) ** 2 < 1) | ((yy > fy + fw * 1.4) & (abs(xx - fx) < fw * 1.6))
    m = (head | body).astype(np.float32)
    img[head] = np.float32([0.85, 0.65, 0.55]); img[body & ~head] = np.float32([0.15, 0.3, 0.7])
    return np.clip(img, 0, 1), m, (fx, fy, fw)


def run_effect(spec, params, W, H, lts, d=2.4, words=(), seed=0):
    from studio.talkfx import core as C
    e = C.Fx(dict(params, fx=spec.name, start=10.0, end=10.0 + d), spec, words=words)
    if "images" in spec.needs:
        e.cards = C.load_images(params.get("images"), ROOT)
    outs, times = [], []
    for lt in lts:
        base, m, (fx, fy, fw) = synth(W, H, seed)
        c = C.Ctx(); c.W, c.H, c.D, c.fps, c.t, c.lt = W, H, min(W, 0.75 * H), 30.0, 10.0 + lt, lt
        c.img, c.m, c.fx, c.fy, c.fw, c.accent, c.words = base.copy(), m.copy(), fx, fy, fw, (40, 200, 120), words
        t = time.perf_counter(); spec.fn(c, e); times.append(time.perf_counter() - t)
        outs.append((base, m, (fx, fy, fw), c))
    return outs, times


# ================================================================ 1 registry
def t_registry(batch):
    print("1 REGISTRY")
    from studio import talkfx as R
    for b in R.BATCHES:
        if batch and b not in (batch, "core"):
            continue
        r = subprocess.run([sys.executable, "-c", f"import studio.talkfx.fx_{b} as m; print(len(getattr(m, 'SELFTEST', [])))"], cwd=ROOT,
                           capture_output=True, text=True)
        ok(r.returncode == 0, f"batch {b} does not import on its own: {r.stderr.strip()[-300:]}")
    R.load()
    ok(not R.LOAD_ERRORS, f"batches failed to load: {R.LOAD_ERRORS}")
    seen_fn = set()
    for name, s in R.EFFECTS.items():
        tag = f"{name} ({s.batch})"
        ok(name in ALL_PLANNED, f"{tag}: not a planned effect name (typo?) - planned: {sorted(ALL_PLANNED)}")
        ok(name in PLANNED.get(s.batch, []), f"{tag}: belongs to batch {[b for b, v in PLANNED.items() if name in v]}")
        ok(isinstance(s.desc, str) and len(s.desc) > 8, f"{tag}: no description")
        ok(callable(s.kind) or s.kind in ("camera", "grade", "graphic"), f"{tag}: kind {s.kind!r}")
        ok(s.value in (1, 2, 3), f"{tag}: value {s.value}")
        ok(callable(s.caps) or s.caps in ("keep", "off"), f"{tag}: caps {s.caps!r}")
        ok(s.aspect in ("any", "9:16"), f"{tag}: aspect {s.aspect!r}")
        ok(len(s.dur) == 2 and 0.3 <= s.dur[0] <= s.dur[1] <= 8, f"{tag}: dur {s.dur}")
        ok(all(isinstance(k, str) for k in s.needs), f"{tag}: needs {s.needs}")
        ok(s.params and all(isinstance(v, str) for v in s.params.values()), f"{tag}: params must document every key")
        ok(id(s.fn) not in seen_fn, f"{tag}: function registered twice"); seen_fn.add(id(s.fn))
        ok(s.face_of() in R.FACE_POLICIES, f"{tag}: face {s.face_of()!r}")
        dd = float(s.demo.get("dur") or min(max(2.4, s.dur[0]), s.dur[1]))
        mk = s.marks_of(dict(s.demo), dd)
        ok(isinstance(mk, list) and all(0 <= x < dd for x in mk), f"{tag}: marks {mk}")
        if s.marks or getattr(s.fn, "marks", None):
            ok(bool(mk), f"{tag}: has a marks function but no hit inside a {dd:g} s beat")
        if not callable(s.kind):
            ok(s.kind_of({}) in ("camera", "grade", "graphic"), f"{tag}: kind_of")
    pending = []
    for a, target in R.ALIASES.items():
        if target in R.EFFECTS or target in R.LOOKS:
            ok(R.resolve(a)[0] in R.EFFECTS, f"alias {a} -> {target} does not resolve")
        else:
            ok(target in ALL_PLANNED or target in R.LOOKS, f"alias {a} -> {target}: not a planned effect")
            pending.append(a)
    for lk, (eff, look) in R.LOOKS.items():
        ok(eff in R.EFFECTS and look in R.EFFECTS[eff].looks, f"look {lk} -> {eff}:{look} not registered")
    for k in R.SKIPPED:
        try:
            R.resolve(k); ok(False, f"skipped effect {k} resolves")
        except KeyError as ex:
            ok("not ported" in str(ex), f"skipped {k}: message {ex}")
    n = len(R.EFFECTS)
    print(f"  {n}/{len(ALL_PLANNED)} effects ported" + (f"; {len(pending)} aliases wait for their batch" if pending else ""))


# ================================================================ 2 brand lint
def t_brand(batch):
    print("2 BRAND LINT")
    from studio import talkfx as R
    files = ["core.py"] + [f"fx_{b}.py" for b in R.BATCHES if not batch or b in (batch, "core")]
    for f in files:
        p = os.path.join(ROOT, "studio", "talkfx", f)
        tree = ast.parse(open(p, encoding="utf-8").read())
        docs = set()
        for node in ast.walk(tree):                       # docstrings explain the rules (they may NAME the brands they avoid)
            if isinstance(node, (ast.Module, ast.FunctionDef, ast.ClassDef)) and node.body and isinstance(node.body[0], ast.Expr) \
                    and isinstance(getattr(node.body[0], "value", None), ast.Constant):
                docs.add(id(node.body[0].value))
        for node in ast.walk(tree):
            if isinstance(node, ast.Constant) and isinstance(node.value, str) and id(node) not in docs:
                hits = R.brand_hits(node.value)
                ok(not hits, f"{f}:{node.lineno}: brand / handle in a string {node.value[:60]!r}: {hits}")
            if isinstance(node, ast.Tuple) and len(node.elts) in (3, 4) and all(isinstance(x, ast.Constant) and isinstance(x.value, int) for x in node.elts):
                rgb = tuple(x.value for x in node.elts[:3])
                ok(rgb not in R.BANNED_RGB, f"{f}:{node.lineno}: brand colour {rgb} - use c.accent")
    ok(R.brand_hits("follow @someone") == ["@handle"], "the @handle lint")
    ok(not R.brand_hits("word@end money#2"), "the @handle lint must not flag word specs")
    ok("apple" in R.brand_hits("An Apple dialog"), "the brand lint")


# ================================================================ 3 refusal
def t_refusal(batch):
    print("3 REFUSAL")
    from studio import talkfx as R
    from studio.talkfx import core as C
    for name, s in R.EFFECTS.items():
        if batch and s.batch not in (batch,):
            continue
        if s.needs:
            ok(R.check(s, {}, aspect="9:16", root=ROOT) is not None, f"{name}: check() accepts a beat without {s.needs}")
        if s.aspect == "9:16":
            ok(R.check(s, dict(s.demo), aspect="16:9", root=ROOT) is not None, f"{name}: not refused in 16:9")
        try:                                              # no params, no words: draw or refuse - nothing else
            if not s.needs:
                run_effect(s, {}, 360, 640, [0.5])
        except C.Refuse:
            pass
        except Exception as ex:                           # noqa: BLE001
            ok(False, f"{name}: crashes without params ({type(ex).__name__}: {ex}) - raise Refuse with the reason instead")
    s = R.EFFECTS.get("backdrop-word")
    if s:
        try:
            run_effect(s, {}, 360, 640, [0.5]); ok(False, "backdrop-word draws with no text and no spoken word")
        except C.Refuse:
            OKS[0] += 1
        outs, _ = run_effect(s, {}, 360, 640, [1.0], words=[{"w": "the", "s": 10.1, "e": 10.2}, {"w": "Canada.", "s": 10.3, "e": 10.8}])
        e = C.Fx({"fx": "backdrop-word", "start": 10, "end": 12}, s, words=[{"w": "Canada.", "s": 10.3, "e": 10.8}])
        ok(e.text(upper=True) == "CANADA", f"key word default: {e.text(upper=True)!r}")
        e2 = C.Fx({"fx": "backdrop-word", "start": 10, "end": 12}, s, words=[{"w": "everyone", "s": 10.3, "e": 10.8},
                                                                             {"w": "Canada.", "s": 11, "e": 11.4}], emph=["canada"])
        ok(e2.key_word() == "Canada", f"emph word wins: {e2.key_word()!r}")
    # `info <fx>` prints a TEMPLATE: required keys as <placeholders>, never the NASA demo's words / numbers / names (a copied demo
    # value would ship invented data); a beat that still holds a placeholder is refused
    from studio.talkfx.__main__ import info_template
    for name, s in R.EFFECTS.items():
        if batch and s.batch not in (batch,):
            continue
        tpl = json.loads(info_template(s))
        leaked = [k for k, v in s.demo.items() if k != "dur" and k in tpl and tpl[k] == v]
        ok(not leaked, f"{name}: info template carries demo values {leaked}")
        ok(all(k in tpl and R.PLACEHOLDER.fullmatch(str(tpl[k])) for k in s.needs), f"{name}: info template misses a required key")
        if s.needs:
            data = {k: v for k, v in tpl.items() if k not in ("type", "fx", "at", "dur")}
            why = R.check(s, data, aspect="9:16" if s.aspect == "9:16" else "16:9", root=ROOT)
            ok(why is not None and "placeholder" in why, f"{name}: a beat with info's placeholders is not refused: {why}")
    ok(R.check(R.EFFECTS["backdrop-word"], {"text": "<the member's own text>"}, root=ROOT) is not None, "a <placeholder> text accepted")
    ok(R.check(R.EFFECTS["backdrop-word"], {"text": "I <3 this"}, root=ROOT) is None, "a text with < > inside refused as a placeholder")
    if not batch or batch == "d":
        r = subprocess.run([sys.executable, "-m", "studio.talkfx", "info", "glass-graph"], cwd=ROOT, capture_output=True, text=True)
        line = next((x for x in r.stdout.splitlines() if "facecam.json:" in x), "")
        ok(r.returncode == 0 and line and "CREW" not in line and '"13"' not in line and "<the member's REAL number>" in line,
           f"info glass-graph template: {line!r} {r.stderr[-200:]}")
    try:
        C.image_files("ref/x.mp4", ROOT); ok(False, "images from ref/ accepted")
    except C.Refuse:
        OKS[0] += 1
    try:
        C.load_images("no_such_folder_xyz/", ROOT); ok(False, "an empty images folder is accepted")
    except C.Refuse:
        OKS[0] += 1


# ================================================================ 4 synthetic render
def t_synthetic(batch, quick=False):
    print("4 SYNTHETIC")
    from studio import talkfx as R
    from studio.talkfx import core as C
    tests = []
    for b in R.BATCHES:
        if batch and b != batch:
            continue
        mod = importlib.import_module(f"studio.talkfx.fx_{b}")
        st = getattr(mod, "SELFTEST", None)
        ok(isinstance(st, list), f"fx_{b}.py has no SELFTEST list")
        names_in = {n for n, _ in st or []}
        for name, s in R.EFFECTS.items():
            if s.batch == b:
                ok(name in names_in, f"{name}: missing from fx_{b}.SELFTEST")
        tests += [(n, p) for n, p in st or []]
    for name, params in tests:
        s = R.EFFECTS.get(name)
        if not ok(s is not None, f"SELFTEST names an unknown effect {name}"):
            continue
        for look in [params.get("look")] + ([] if quick else [k for k in s.looks if k != params.get("look")]):
            pr = dict(params, look=look) if look else dict(params)
            for W, H in ((360, 640), (640, 360)):
                if s.aspect == "9:16" and W > H:
                    continue
                tag = f"{name}{':' + look if look else ''} {W}x{H}"
                d = float(pr.pop("dur", min(max(2.4, s.dur[0]), s.dur[1])))
                lts = [0.1, d / 2, d - 0.1]
                try:
                    outs, times = run_effect(s, pr, W, H, lts, d)
                    outs2, _ = run_effect(s, pr, W, H, lts, d)
                except C.Refuse as ex:
                    ok(False, f"{tag}: refused with its own SELFTEST params: {ex}"); continue
                except Exception as ex:                   # noqa: BLE001
                    import traceback
                    ok(False, f"{tag}: crashed: {type(ex).__name__}: {ex}\n{traceback.format_exc()[-600:]}"); continue
                kind = s.kind_of(pr); pol = s.face_of()
                for (base, m, face, c), (_, _, _, c2), lt in zip(outs, outs2, lts):
                    img = c.img
                    ok(img.shape == (H, W, 3) and img.dtype == np.float32, f"{tag} t={lt:.2f}: c.img {img.shape} {img.dtype}")
                    ok(np.isfinite(img).all(), f"{tag} t={lt:.2f}: NaN / inf in the frame")
                    ok(img.min() >= -1e-3 and img.max() <= 1 + 1e-3, f"{tag} t={lt:.2f}: values outside 0-1 ({img.min():.3f}..{img.max():.3f})")
                    ok(np.array_equal(img, c2.img), f"{tag} t={lt:.2f}: not deterministic (use rand(e), cached())")
                    moved = abs(c.fx - face[0]) > 0.5 or abs(c.fy - face[1]) > 0.5 or abs(c.fw - face[2]) > 0.5
                    yy, xx = np.mgrid[0:H, 0:W]
                    if pol != "rebuild":              # NOTHING drawn over the face: the flat synthetic face stays one colour, wherever the
                        fx, fy, fw = c.fx, c.fy, c.fw  # effect's camera moved it (grades shift that colour evenly; a layer leaves an edge)
                        core = (((xx - fx) / (fw * 0.5)) ** 2 + ((yy - fy) / (fw * 0.7)) ** 2 < 1)
                        px = img[core]
                        if px.size:
                            dev = float((np.abs(px - np.median(px, 0)).max(1) > 0.06).mean())
                            ok(dev < 0.12, f"{tag} t={lt:.2f}: FACE - {100 * dev:.0f} % of the face pixels differ from the face's own colour "
                                           f"(a layer over the face: use behind=True / guard=True)")
                    if kind == "graphic" and not moved and pol == "guard":
                        fx, fy, fw = face
                        core = (((xx - fx) / (fw * 0.5)) ** 2 + ((yy - fy) / (fw * 0.7)) ** 2 < 1)
                        ch = (np.abs(img - base).max(2) > 0.04)[core].mean()
                        ok(ch < 0.12, f"{tag} t={lt:.2f}: FACE GUARD - {100 * ch:.0f} % of the face pixels changed (use behind=True / guard=True; "
                                      f"an effect that regrades the WHOLE frame on purpose registers face=\"grade\")")
                ms = 1000 * sorted(times)[len(times) // 2] * (1080 * 1920) / (W * H)     # median: the first frame builds the cached layers
                cls = "high" if s.heavy else "medium"
                slow = ms > COST_MS[cls] * 2.5
                print(f"  {tag:34s} kind {kind:7s}{' face ' + pol if pol != 'guard' else ''} ~{ms:5.0f} ms a 1080x1920 frame (scaled from {W}x{H}; a busy PC reads slower)"
                      + (f"  SLOW for its class ({cls} <= {COST_MS[cls]} ms): mark heavy=True or speed it up" if slow else ""))


# ================================================================ 5 pipeline
class FakeK:
    def __init__(self, words):
        self.words = words; self.th = {"ac": "#22c55e"}

    def when(self, spec, default=None):
        from studio.clipper1 import word_time
        if isinstance(spec, (int, float)):
            return float(spec)
        t = word_time(spec, self.words)
        return default if t is None else t


def t_pipeline(batch):
    print("5 PIPELINE")
    from studio import talkfx as R
    from studio.talkfx import request as Q, render as RD, engine as E, core as C, track as T
    words = [{"w": "say", "s": 1.0, "e": 1.2}, {"w": "hi", "s": 1.3, "e": 1.5}, {"w": "Canada.", "s": 2.2, "e": 2.6}, {"w": "crazy", "s": 4.7, "e": 5.0},
             {"w": "Canada", "s": 11.1, "e": 11.4}]
    K = FakeK(words)
    when = lambda v: Q._num(v) if Q._num(v) is not None else K.when(v, None)
    b = Q.to_beat({"type": "talkfx", "fx": "backdrop", "at": "say", "text": "HI", "ticks": "hi|Canada#2|3.25"}, 1.0, 3.0, when)
    ok(b["fx"] == "backdrop-word" and b["ticks"] == [1.3, 11.1, 3.25], f"to_beat: {b}")
    try:
        Q.to_beat({"fx": "backdrop-word", "flip": "nowhere"}, 1, 2, when); ok(False, "a time param on an unspoken word is accepted")
    except C.Refuse:
        OKS[0] += 1
    ok(Q.windows([(1, 2, "a"), (1.5, 3, "b"), (3, 4, "c")]) == [[1, 3, ["a", "b"]], [3, 4, ["c"]]], "windows merge")
    cam = Q.facecam_cam([0.5, 2.0, 4.0], 1.12, 6.0)
    ok([x[2] for x in cam] == [1.0, 1.12, 1.0, 1.12], f"facecam_cam {cam}")
    ok(abs(RD.cam_at(cam, 1.0)[0] - 1.12) < 1e-9 and RD.cam_at(cam, 3.0)[0] == 1.0 and RD.cam_at(cam, 0.2)[1:] == (0.5, 0.36), "cam_at")
    cc = Q.clipper_cam([(10, 12), (14, 15), (20, 23)], 0.0, True, 6.0, punch_end=(4.0, 6.0, 1.12))
    ok(abs(RD.cam_at(cc, 2.5)[0] - 1.11) < 1e-9 and abs(RD.cam_at(cc, 5.0)[0] - 1.06) < 1e-6 and RD.cam_at(cc, 0.5)[0] == 1.0, f"clipper_cam {cc}")
    ok(E.minus([(0, 5), (6, 9)], [(1, 2), (4.5, 7)]) == [(0, 1), (2, 4.5), (7, 9)], "minus")
    # density: camera / grade kinds are footage, gap_full counts toward min_gap
    from studio import density as DG
    fake = {"camera_fx": "camera", "grade_fx": "grade"}
    g = [{"type": "talkfx", "fx": "x", "t": 1, "e": 3, "full": False, "_tfx": {"name": "x", "kind": "camera", "value": 1, "gap_full": False, "caps": "keep"}},
         {"type": "talkfx", "fx": "y", "t": 3.2, "e": 5, "full": False, "_tfx": {"name": "y", "kind": "graphic", "value": 2, "gap_full": True, "caps": "off"}}]
    m = DG.measure(g, 20)
    ok(m["n_graphics"] == 1 and abs(m["graphics_pct"] - 9.0) < 0.2, f"density counts talkfx graphics only: {m['n_graphics']} {m['graphics_pct']}")
    ok(DG.value(g[1]) == 2, "density value of a talkfx beat")
    g2 = g + [{"type": "talkfx", "fx": "z", "t": 7, "e": 9, "full": False, "_tfx": {"name": "z", "kind": "graphic", "value": 1, "gap_full": True, "caps": "keep"}}]
    m2 = DG.measure(g2, 30)
    ok(any(p[0] == "gap" for p in m2["problems"]) and m2["face_pct"] == 100.0, f"gap_full counts toward min_gap, face kept: {m2['problems']}")
    del fake
    # video_hash == facecam.face_hash (the shared matte cache)
    tmp = tempfile.mkdtemp(prefix="tfx_selftest_"); vhash = None
    try:
        vid = os.path.join(tmp, "synth.mp4")
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "testsrc2=size=360x640:rate=30:duration=2", "-pix_fmt", "yuv420p",
                        "-c:v", "libx264", "-crf", "12", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", vid], check=True)
        from studio import facecam as FC
        vhash = T.video_hash(vid)
        ok(T.video_hash(vid) == FC.face_hash(vid), "video_hash differs from facecam.face_hash (the shared matte cache)")
        # a real render: pass-through (no beats) round-trips the colours, exact frame count
        out = os.path.join(tmp, "pass.mp4")
        os.environ["YTA_TALKFX_MATTE"] = "fast"
        RD.render(Q.make_job(vid, 0.5, 1.5, [], out=out), log=lambda *a: None)
        info = RD.probe(out)
        n = int(subprocess.run(["ffprobe", "-v", "error", "-count_frames", "-select_streams", "v:0", "-show_entries", "stream=nb_read_frames",
                                "-of", "csv=p=0", out], capture_output=True, text=True).stdout.strip() or 0)
        ok(n == 30 and (info["w"], info["h"]) == (360, 640), f"pass-through render: {n} frames {info['w']}x{info['h']} (want 30, 360x640)")
        a = RD.decode(vid, 15, 30, 360, 640, 30.0, "bt709"); bb = RD.decode(out, 0, 30, 360, 640, 30.0, info["matrix"])
        diff = float(np.mean([np.abs(x.astype(np.float32) - y.astype(np.float32)).mean() for x, y in zip(a, bb)]))
        ok(diff < 3.0, f"colour round trip: mean |diff| {diff:.2f} / 255")
        # frame-exact decode: a window starting on frame 29 (29 / 30 = 0.96667, "0.9667" rounded UP) starts ON frame 29, not 30
        for f0_ in (28, 29, 30):
            ref = subprocess.run(["ffmpeg", "-v", "error", "-i", vid, "-vf", f"select='eq(n,{f0_})',scale=360:640:flags=bicubic:in_color_matrix=bt709:in_range=tv,format=rgb24",
                                  "-frames:v", "1", "-f", "rawvideo", "-"], capture_output=True).stdout
            got = RD.decode(vid, f0_, 1, 360, 640, 30.0, "bt709")[0]
            ok(len(ref) == 360 * 640 * 3 and float(np.abs(np.frombuffer(ref, np.uint8).astype(np.float32) - got.reshape(-1).astype(np.float32)).mean()) < 0.5,
               f"decode starts exactly on frame {f0_}")
        # an effect render through the whole path (faces fall back, matte from the selfie segmenter)
        if "backdrop-word" in R.EFFECTS:
            out2 = os.path.join(tmp, "fx.mp4")
            RD.render(Q.make_job(vid, 0.2, 1.8, [{"fx": "backdrop-word", "start": 0.4, "end": 1.6, "text": "TEST"}], out=out2,
                                 cam=[[0.2, 1.0, 1.1, 1.1, 0.5, 0.36, "none"]]), log=lambda *a: None)
            ok(os.path.getsize(out2) > 1000, "effect render wrote nothing")
            try:
                RD.render(Q.make_job(vid, 0.2, 1.0, [{"fx": "backdrop-word", "start": 0.3, "end": 0.9}], out=out2), log=lambda *a: None)
                ok(False, "a render with no text and no words did not refuse")
            except C.Refuse:
                OKS[0] += 1
        # engine hooks on a fake render
        real = RD.render_many
        RD.render_many = lambda jobs, workers=None, log=print: [vid for _ in jobs]
        try:
            hf = os.path.join(tmp, "hf"); os.makedirs(os.path.join(hf, "media"))
            beats = [{"type": "talkfx", "fx": "backdrop-word", "text": "HI", "t": 1.0, "e": 2.5, "k": 0, "full": False},
                     {"type": "talkfx", "fx": "locked-on", "t": 2.0, "e": 3.0, "k": 1, "full": False, "caps": "off"},
                     {"type": "talkfx", "fx": "no-such-fx", "t": 6.0, "e": 7.0, "k": 2, "full": False},
                     {"type": "talkfx", "fx": "backdrop-word", "text": "LATE", "t": 8.5, "e": 10.5, "k": 3, "full": False}]
            plan = E.facecam("talkfx_selftest_none", {"emph": []}, K, beats, 12.0, [(0, 9.0), (10.8, 12.0)], words, [0.5], 1.12, vid, hf)
            ok(plan and len(plan["wins"]) == 2 and abs(plan["wins"][0][0] - 1.0) < 1e-6 and abs(plan["wins"][0][1] - 3.0) < 1e-6,
               f"facecam windows {plan and plan['wins']}")
            ok(plan and abs(plan["wins"][1][1] - 9.0) < 1e-6, "facecam: a beat under b-roll is trimmed to the face")
            ok(plan and plan["html"].count("<video") == 2 and 'src="media/tfx_0.mp4"' in plan["html"] and os.path.exists(os.path.join(hf, "media", "tfx_0.mp4")),
               "facecam overlay html")
            ok(plan and plan["caps_off"] == [(2.0, 3.0)], f"caption policy: {plan and plan['caps_off']}")
            ok([b["k"] for b in beats if b.get("_tfx_ok")] == [0, 1, 3],   # the builds keep only these in short.json (brief / Premiere)
               f"only the rendered beats are flagged _tfx_ok: {[b['k'] for b in beats if b.get('_tfx_ok')]}")
            items = [(0, {"type": "talkfx", "fx": "backdrop-word", "text": "HI", "a": 100.0, "b": 102.0}, 1.0, 3.0),
                     (1, {"type": "talkfx", "fx": "locked-on", "a": 101.0, "b": 103.0}, 2.0, 4.0)]
            c = {"id": "t1", "emph": []}
            prep = E.clipper("talkfx_selftest_none", c, {"punch": True, "css": ".cw.em{color:#ff3355}"}, items, [(99.0, 110.0)], 0.0, 11.0, words,
                             vid, hf, splits=[], punch_end=None)
            ok(prep[0] and prep[1] is None and 'z-index:7' in prep[0]["html"] and prep[0]["oa"] == 1.0 and prep[0]["ob"] == 4.0,
               f"clipper overlay: {prep}")
            ok(prep[0] and prep[0].get("ks") == [0, 1], f"clipper: every fx index in the clip (clip.json talkfx): {prep[0] and prep[0].get('ks')}")
            # the sound brief of a podcast clip leaves out a talkfx fx the build skipped (clip.json "talkfx" = the rendered ones)
            from studio import sounddesign as SD
            keep_ = SD._clip, SD._clip_built, SD._clip_pieces
            fxs = [{"type": "talkfx", "fx": "backdrop-word", "text": "HI", "a": 100.0, "b": 102.0},
                   {"type": "talkfx", "fx": "reject-stamp", "text": "NO", "a": 104.0, "b": 105.5}]
            try:
                SD._clip = lambda s_: {"id": "t1", "fx": fxs}
                SD._clip_pieces = lambda s_: ([(99.0, 110.0)], 0.0)
                SD._clip_built = lambda s_: {"talkfx": [1]}
                e1 = str(SD._clip_items("talkfx_selftest_none:t1", words)[0])
                SD._clip_built = lambda s_: {}
                e2 = str(SD._clip_items("talkfx_selftest_none:t1", words)[0])
            finally:
                SD._clip, SD._clip_built, SD._clip_pieces = keep_
            ok("backdrop-word" not in e1 and "reject-stamp" in e1 and "backdrop-word" in e2 and "reject-stamp" in e2,
               f"sound brief: a skipped talkfx fx is left out (an older build without the list keeps every fx): {e1} | {e2}")
            ok(E.style_accent({"css": ".cw.em{color:#ff3355}"}) == "#ff3355", "style accent from css")
            prep2 = E.clipper("talkfx_selftest_none", c, {}, items, [(99.0, 110.0)], 0.0, 11.0, words, vid, hf, layout="window")
            ok(all(v is None for v in prep2.values()), "clipper: window layout skips talkfx")
            # Head Cast: its own #fz camera (headcast.face_ops) baked into the clip, the preset's grade on the clip, 16:9 + 9:16
            from studio import headcast as HC
            shots = [(0.0, 3.0, 1.0, 960.4, 500.0), (3.0, 7.0, 1.2, 900.0, 520.0), (7.0, 12.0, 1.0, 950.0, 510.0)]
            ops = HC.face_ops(shots, [(8.0, 0.45, 1.0, 1.14, "power3.inOut", "payoff")], True, 0.03, True)
            ok([o[0] for o in ops] == ["set", "creep", "set", "creep", "set", "settle", "push"] and ops[0][2] == 960, f"face_ops {ops}")
            hcam = Q.headcast_cam(ops, 1920, 1080)
            s_, ox_, oy_ = RD.cam_at(hcam, 0.35)              # the settle: 1.1 -> 1.0 power3.out over .7 s
            ok(abs(s_ - (1.1 + (1.0 - 1.1) * (1 - (1 - 0.35 / 0.7) ** 4))) < 1e-6 and abs(ox_ - 960 / 1920) < 1e-9, f"headcast_cam settle {s_}")
            cr = next(o for o in ops if o[0] == "creep")      # the first shot's creep starts at .62 and wins over the settle's tail
            p_ = (0.66 - cr[1]) / round(cr[2], 3)
            ok(abs(RD.cam_at(hcam, 0.66)[0] - (1.0 + (round(cr[4], 4) - 1.0) * (-(math.cos(math.pi * p_) - 1) / 2))) < 1e-6, "headcast_cam creep")
            ok(abs(RD.cam_at(hcam, 2.995)[0] - round(cr[4], 4)) < 2e-4, "headcast_cam creep end held to the next set")
            ok(RD.cam_at(hcam, 3.0)[0] == 1.2 and abs(RD.cam_at(hcam, 3.0)[1] - 900 / 1920) < 1e-9, "headcast_cam next shot: its scale + origin")
            ok(abs(RD.cam_at(hcam, 8.225)[0] - (1.0 + 0.14 * 0.5)) < 1e-6 and RD.cam_at(hcam, 9.0)[0] == 1.14, "headcast_cam push: power3.inOut, end held")
            ok(RD.cam_at(hcam, 7.5)[0] == 1.0, "a shot with a push has no creep")
            for W_, H_ in ((1920, 1080), (1080, 1920)):
                hb = [{"type": "talkfx", "fx": "backdrop-word", "text": "HI", "t": 1.0, "e": 2.5, "k": 0, "full": False},
                      {"type": "talkfx", "fx": "reject-stamp", "text": "NO", "t": 4.0, "e": 5.2, "k": 1, "full": False}]
                hp = E.headcast("talkfx_selftest_none", {"emph": []}, K, hb, [(0, 12.0)], words, ops, vid, hf, W_, H_, "#2B5BFF",
                                "contrast(1.12) saturate(1.14)")
                ok(hp and len(hp["wins"]) == 2 and hp["html"].count("<video") == 2 and "filter:contrast(1.12) saturate(1.14)" in hp["html"],
                   f"headcast {W_}x{H_} overlay html: {hp and hp['html'][:200]}")
                ok(hp and hp["caps_off"] == [(4.0, 5.2)] and any(abs(m - 4.16) < 1e-6 for m in hp["marks"]),
                   f"headcast caption policy + the stamp's slam mark: {hp and (hp['caps_off'], hp['marks'])}")
            ok(E.overlaps(2.0, 3.0, [(2.9, 4)]) and not E.overlaps(2.0, 3.0, [(3.0, 4)]), "overlaps")
            t_post_review(E, Q, RD, vid, beats, hcam, words, K, hf)
            # the clips' page times: HyperFrames shows a video from start to start + duration (both inclusive) and its frame
            # floor((t - start) * fps + 1e-9) -> every window shows exactly its own frames f0 .. f1 - 1, clip frame k - f0 on frame k
            for f0_, f1_ in ((29, 80), (139, 193), (194, 242), (0, 45), (30, 90), (398, 440)):
                st_, du_ = E.clip_times(round(f0_ / 30, 4), round(f1_ / 30, 4))
                S_, E_ = float(st_), float(st_) + float(du_)
                vis = [k for k in range(max(0, f0_ - 3), f1_ + 3) if S_ <= k / 30 <= E_]
                ok(vis == list(range(f0_, f1_)) and all(math.floor((k / 30 - S_) * 30 + 1e-9) == k - f0_ for k in vis),
                   f"clip_times {f0_}-{f1_}: shows frames {vis[:1]}..{vis[-1:]} ({st_}, {du_})")
            ok('data-start="0.9833" data-duration="2.0000"' in plan["html"], f"facecam clip times on the page: {plan['html'][:160]}")
            ok([E.snap_end(1.0, 2.8, [3.0]), E.snap_end(1.0, 3.1, [3.0]), E.snap_end(2.7, 3.1, [3.0]), E.snap_end(1.0, 2.0, [3.0])]
               == [3.0, 3.0, 3.1, 2.0], "snap_end: an effect ending near a cut ends ON it (no camera snap a few frames off the cut)")
        finally:
            RD.render_many = real
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
        os.environ.pop("YTA_TALKFX_MATTE", None)
        if vhash:                                     # the lavfi video's own matte / face cache folder
            shutil.rmtree(os.path.join(T.CACHE, vhash), ignore_errors=True)


def t_post_review(E, Q, RD, vid, beats, hcam, words, K, hf):
    """5b (inside the pipeline's fake render): the sound brief reads the BUILD's talkfx beats (no start-time matching), the cache key
    holds only the window's own camera / emph, Clipping Farm refuses profile cards on someone else's face, the density note"""
    import contextlib
    import io
    from studio import density as DG, sounddesign as SD
    print("  5b brief from the build / window cache key / no profile cards in clips / camera-grade note")
    br = beats[3].get("_tfx_brief") or {}
    ok(br.get("fx") == "backdrop-word" and br.get("text") == "LATE" and br.get("hits") and abs(br["hits"][0] - beats[3]["t"]) < 1e-6,
       f"a rendered facecam beat carries its effect as built (short.json -> brief): {br}")
    ok(not beats[2].get("_tfx_brief"), "a skipped beat carries no _tfx_brief")
    # a stamp on 'no' (10.0 s) trimmed past a b-roll cut-away to 11.3 s: 1.3 s off its config start, a backdrop-word 0.7 s away
    fc = {"beats": [{"type": "talkfx", "fx": "reject-stamp", "at": "no", "dur": 2.4},
                    {"type": "talkfx", "fx": "backdrop-word", "at": "yes", "dur": 2.0, "text": "YES"}]}
    built = {"beats": [{"type": "talkfx", "t": 11.3, "e": 12.4, "full": False, "label": "reject-stamp", "fx": "reject-stamp", "look": None,
                        "hits": [11.3, 11.46]}], "cuts": []}
    sw = [{"w": "no", "s": 10.0, "e": 10.2}, {"w": "yes", "s": 12.0, "e": 12.3}]
    keep = SD._j, SD._words
    try:
        SD._j = lambda p, d=None: {"facecam.json": fc, "short.json": built}.get(os.path.basename(p), d)
        SD._words = lambda s_: sw
        ev = str(SD.items("talkfx_selftest_none")[0])
        built["beats"][0].pop("fx")                    # an older short.json (no fx in it): the old start-time matching
        ev_old = str(SD.items("talkfx_selftest_none")[0])
    finally:
        SD._j, SD._words = keep
    ok("talking-head effect reject-stamp" in ev and "reject-stamp hit" in ev and "11.46" in ev and "backdrop-word" not in ev,
       f"brief of a talkfx beat trimmed 1.3 s past b-roll: its own name + hit, never the neighbour's: {ev}")
    ok("talking-head effect" in ev_old, f"an older short.json still briefs its talkfx beats: {ev_old}")
    # cache key: only the window's camera entries and the emph words said in it
    info = RD.probe(vid); t0, t1 = 3.5, 5.0
    j1 = Q.make_job(vid, t0, t1, [], cam=hcam, words=words, emph=["crazy"])
    j2 = Q.make_job(vid, t0, t1, [], cam=hcam + [[40.0, 41.0, 1.0, 1.3, 0.5, 0.4, "power3.inOut", 1.0]], words=words,
                    emph=["crazy", "elsewhere", "Canada"])
    ok(j1 == j2 and RD.job_key(j1, info, 360, 640) == RD.job_key(j2, info, 360, 640),
       f"an edit elsewhere (push-in at 40 s, emph words not said in the window) changes the job / key: {j1['cam']} {j2['cam']} {j2['emph']}")
    ok(len(j1["cam"]) < len(hcam) and j1["emph"] == ["crazy"], f"window cam / emph: {j1['cam']} {j1['emph']}")
    ok(all(RD.cam_at(hcam, f / 30) == RD.cam_at(j1["cam"], f / 30) for f in range(int(round(t0 * 30)) - 1, int(round(t1 * 30)) + 1)),
       "the window's camera renders every frame exactly like the whole schedule")
    j3 = Q.make_job(vid, t0, t1, [], cam=hcam + [[4.0, 4.6, 1.0, 1.3, 0.5, 0.4, "none"]], words=words, emph=[])
    ok(RD.job_key(j3, info, 360, 640) != RD.job_key(j1, info, 360, 640), "a camera move / emph change INSIDE the window keeps the old clip")
    # Clipping Farm: a profile card puts the on-screen speaker's (a guest's) face next to the member's name
    ok(E.identity_card({"fx": "pastel-word", "name": "Me"}) == ["name"] and E.identity_card({"fx": "pastel", "name": "Me", "speaker_is_member": True}) == []
       and E.identity_card({"fx": "pastel-word"}) == [] and E.identity_card({"fx": "comment-box", "reply": "hi"}) == ["reply"]
       and E.identity_card({"fx": "glass-widgets", "name": "me", "handle": "me", "text": "12"}) == ["name"]
       and E.identity_card({"fx": "comment-box", "handle": "me"}) == [] and E.identity_card({"fx": "backdrop-word", "name": "x"}) == []
       and E.identity_card({"fx": "profile-wall", "name": " "}) == [], "identity_card")
    items = [(0, {"type": "talkfx", "fx": "pastel-word", "name": "My Channel", "a": 100.0, "b": 102.0}, 1.0, 3.0),
             (1, {"type": "talkfx", "fx": "pastel-word", "text": "HI", "a": 105.0, "b": 107.0}, 6.0, 8.0),
             (2, {"type": "talkfx", "fx": "pastel-word", "text": "HI", "name": "My Channel", "speaker_is_member": True, "a": 108.0, "b": 109.5}, 9.0, 10.5)]
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        prep = E.clipper("talkfx_selftest_none", {"id": "t2", "emph": []}, {}, items, [(99.0, 112.0)], 0.0, 13.0, words, vid, hf)
    ok(prep[0] is None and prep[1] and prep[2] and "profile card" in buf.getvalue(),
       f"clips: a profile card on the guest's face is skipped, without a name / with speaker_is_member it renders: {prep} {buf.getvalue()[-300:]}")
    ok("speaker_is_member" not in Q.to_beat({"fx": "pastel-word", "speaker_is_member": True, "text": "HI"}, 1.0, 2.0, lambda v: None),
       "speaker_is_member never reaches the render (cache key, params)")
    # density: camera / grade effects are footage (never trimmed) - the guard notes them past ~30 % of the runtime
    for cover, want in ((8.0, True), (3.0, False)):
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            DG.guard("t", [{"type": "talkfx", "fx": "moody", "t": 0.0, "e": cover, "full": False}], 20.0, dict(DG.DEFAULTS))
        ok(("talking-head camera moves / grades" in buf.getvalue()) == want, f"density note at {100 * cover / 20:.0f}%: {buf.getvalue()}")


# ================================================================ 6 review fixes (rim, group shots, memory, styles, placement)
def edge_scene(W, H, wall=0.84, hair=0.24, ramp=6.0, fwk=0.42, fat=1.0):
    """a bright wall + a dark-haired head and shoulders (a close-up, the launch-video case) with a SOFT edge (ramp px) -> (img, alpha,
    m, face, d): m = the person matte as the pipeline gives it (track.py's contrast curve, `fat` px outside the true edge like the
    selfie segmenter + guided filter on real hair), d = signed distance to the true edge (px, > 0 inside)"""
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    D = min(W, 0.75 * H); fx, fy, fw = W * 0.5, H * (0.38 if H > W else 0.42), D * fwk          # a close-up (the launch-video case)
    head = np.sqrt(((xx - fx) / (fw * 0.62)) ** 2 + ((yy - fy) / (fw * 0.82)) ** 2)
    body = np.sqrt(((xx - fx) / (fw * 1.6)) ** 2 + ((yy - (fy + fw * 2.4)) / (fw * 1.6)) ** 2)
    d = np.maximum((1 - head) * fw * 0.7, (1 - body) * fw * 1.6)
    d = np.maximum(d, np.where(yy > fy + fw * 2.4, fw * 1.6 - np.abs(xx - fx), -1e9))
    alpha = np.clip(d / ramp + 0.5, 0, 1).astype(np.float32)
    skin = (((xx - fx) / (fw * 0.5)) ** 2 + ((yy - fy - fw * 0.12) / (fw * 0.62)) ** 2 < 1)
    fg = np.where(skin[..., None], np.float32([0.86, 0.66, 0.56]), np.float32([hair, hair * 0.92, hair * 0.85]))
    img = (alpha[..., None] * fg + (1 - alpha[..., None]) * wall).astype(np.float32)
    m = np.clip((np.clip((d + fat) / ramp + 0.5, 0, 1) - 0.5) * 1.6 + 0.5, 0, 1).astype(np.float32)
    return img, alpha, m, (fx, fy, fw), d


def t_review(batch):
    print("6 REVIEW FIXES")
    import cv2
    from studio import talkfx as R
    from studio.talkfx import core as C, track as T, render as RD, engine as E
    R.load()
    from studio.talkfx.fx_c import TEST_IMAGES
    lum = np.float32([0.299, 0.587, 0.114])
    # ---- RIM: the lights-off effects never leave a pale rim at the hair on a light wall (a cut-out sticker look)
    W, H = 720, 1280
    for name, prm in (("spotlight", {}), ("led-sign", {"text": "CANADA"}), ("carousel-spin", {"images": TEST_IMAGES}),
                      ("timeline", {"text": "ARRIVAL"}), ("red-collage", {"text": "CANADA", "lines": "SAY HI"})):
        s = R.EFFECTS.get(name)
        if s is None or (batch and s.batch != batch and batch != "core"):
            continue
        img, alpha, m, (fx, fy, fw), d = edge_scene(W, H)
        e = C.Fx(dict(prm, fx=name, start=10.0, end=12.4), s)
        if "images" in s.needs:
            e.cards = C.load_images(prm.get("images"), ROOT)
        c = C.Ctx(); c.W, c.H, c.D, c.fps = W, H, min(W, 0.75 * H), 30.0
        for lt in (0.0, 1.2):
            c.t, c.lt = 10.0 + lt, lt
            c.img, c.m, c.fx, c.fy, c.fw, c.accent = img.copy(), m.copy(), fx, fy, fw, (40, 200, 120)
            s.fn(c, e)
        out = np.clip(c.img, 0, 1) @ lum * 255
        z = c.fw / fw                                     # the effect's own push-in moved the picture: move the masks with it
        M = np.float32([[z, 0, c.fx - fx * z], [0, z, c.fy - fy * z]])
        alpha, d = cv2.warpAffine(alpha, M, (W, H), flags=cv2.INTER_LINEAR), cv2.warpAffine(d.astype(np.float32), M, (W, H)) * z
        yy, xx = np.mgrid[0:H, 0:W]
        side = (np.abs(yy - c.fy) < c.fw * 0.3) & (np.abs(xx - c.fx) > c.fw * 0.3)      # the head's sides (no sign / cards there)
        band, wall, hair = side & (alpha > 0.3) & (alpha < 0.7), side & (d < -10) & (d > -24), side & (d > 6) & (d < 14)
        if not (band.any() and wall.any() and hair.any()):
            ok(False, f"RIM {name}: no edge band to measure"); continue
        rim, wl, hr = float(np.median(out[band])), float(np.median(out[wall])), float(np.median(out[hair]))
        ok(rim <= max(wl, hr) + 10, f"RIM {name}: the head's edge reads {rim:.0f} against the wall {wl:.0f} and the hair {hr:.0f} "
                                    f"(a pale rim - light the room with core.light_matte, not the soft matte)")
    # ---- GROUP: other faces (co-occurring tracks only), their matte, the guard on them, the behind count, the report + engine skip
    spk = {"pts": {i: (100.0, 80.0, 60.0, 0.9) for i in range(20)}, "last": (19, None), "first": 0}
    guest = {"pts": {i: (230.0, 90.0, 40.0, 0.9) for i in range(4, 18)}, "last": (17, None), "first": 4}
    after_cut = {"pts": {i: (160.0, 80.0, 60.0, 0.9) for i in range(20, 30)}, "last": (29, None), "first": 20}
    spk2 = {"pts": dict(spk["pts"]), "last": (19, None), "first": 0}
    tracks = [spk2, guest, after_cut]
    pick = [0] * 20 + [0] * 10                       # the old speaker track still wins 1 s after the jump cut (its +-1 s extension)
    sp = np.tile([100.0, 80.0, 60.0], (30, 1))
    oth = T.other_faces(tracks, pick, 30, 30.0, sp)
    ok(all(len(oth[i]) == 1 and abs(oth[i][0][0] - 230) < 1e-6 for i in range(4, 18)) and not any(oth[i] for i in range(20, 30)),
       f"other_faces: the guest counted, the speaker's own face after a jump cut not: {[len(o) for o in oth]}")
    tiny = T.other_faces([spk2, {"pts": {i: (230.0, 90.0, 12.0, 0.9) for i in range(4, 18)}, "last": (17, None), "first": 4}], [0] * 20, 20, 30.0,
                         sp[:20])
    ok(not any(tiny), "other_faces: a face under 40 % of the speaker's width (far background) is not a group shot")
    chest = {"pts": {i: (104.0, 150.0, 40.0, 0.92) for i in range(20)}, "last": (19, None), "first": 0}
    weak = {"pts": {i: (230.0, 90.0, 40.0, 0.7) for i in range(20)}, "last": (19, None), "first": 0}
    ok(not any(T.other_faces([spk2, chest, weak], [0] * 20, 20, 30.0, sp[:20])),
       "other_faces: a 'face' on the speaker's chest (a patch / hands round the mic) or a weak detection is no second person")
    m8 = np.zeros((200, 300), np.uint8); m8[40:200, 60:140] = 255; m8[60:200, 200:280] = 255
    om = T.others_matte(m8, (100.0, 80.0, 60.0))
    ok(om is not None and om[100, 240] == 255 and om[100, 100] == 0, "others_matte: the blob that does not hold the speaker's face")
    ok(T.others_matte(np.where(np.arange(300)[None, :] < 150, 255, 0).astype(np.uint8).repeat(200, 0), (100.0, 80.0, 60.0)) is None,
       "others_matte: one person = no others")
    merged = np.zeros((200, 300), np.uint8); merged[40:200, 60:280] = 255       # two people touching: ONE blob for both
    om2 = T.others_matte(merged, (100.0, 80.0, 60.0), [(240.0, 90.0, 40.0)])
    ok(om2 is not None and om2[120, 245] == 255 and om2[120, 100] == 0 and om2[190, 110] == 0,
       "others_matte: one blob for two people is split at the faces (each face claims its head and the body below)")
    c = C.Ctx(); c.W, c.H, c.D = 300, 200, 200
    c.img = np.zeros((200, 300, 3), np.float32); c.m = m8.astype(np.float32) / 255; c.fx, c.fy, c.fw = 100.0, 80.0, 60.0
    c.others = [(240.0, 100.0, 40.0)]; c.hid = [0.0, 0.0]
    panel = np.ones((60, 80, 4), np.float32)
    C.comp(c, panel, 200, 70, guard=True)
    ok(c.img[100, 240].max() < 0.05 and c.img[129, 201].min() > 0.95, "face guard: a front panel is kept off ANOTHER person's face too")
    ok(c.hid[0] > 0 and 0.3 < c.hid[1] / c.hid[0] <= 1.0, f"what the guard keeps off another face counts as hidden: {c.hid}")
    c.hid = None
    c.img[:] = 0; c.mo = om.astype(np.float32) / 255; c.hid = [0.0, 0.0]
    C.comp(c, np.ones((40, 120, 4), np.float32), 170, 80, behind=True)
    ok(c.hid[0] > 0 and 0.4 < c.hid[1] / c.hid[0] < 0.7, f"behind_note: the share of a backdrop the other person hides {c.hid}")
    c.others = [(240.0, 100.0, 40.0)]; C.moved(c, np.float32([[1.5, 0, -50], [0, 1.5, -20]]))
    ok(abs(c.others[0][0] - 310) < 1e-6 and abs(c.others[0][2] - 60) < 1e-6 and c.mo.shape == (200, 300), "moved: other faces + matte follow a zoom")

    class _E:                                         # a fake effect for the report
        def __init__(self, n, hid):
            self.name, self.look, self.state = n, None, {"_hid": hid}
    lines = []
    rep = RD._group_report({"t0": 1, "t1": 3}, [_E("backdrop-word", [100.0, 55.0]), _E("locked-on", [0.0, 0.0])],
                           {"frames": 0.6, "area": 0.2}, lines.append)
    ok(rep["hidden"] == {"backdrop-word": 0.55} and len(rep["warn"]) == 2 and all("WARNING" in w for w in lines) and
       RD.hidden_fx(rep) == [("backdrop-word", 0.55)], f"group report: {rep}")
    rep2 = RD._group_report({"t0": 1, "t1": 3}, [_E("backdrop-word", [100.0, 5.0])], {"frames": 0.0, "area": 0.01}, lines.append)
    ok(not rep2["warn"] and not RD.hidden_fx(rep2), f"one speaker: no warning {rep2}")
    tmp = tempfile.mkdtemp(prefix="tfx_selftest6_")
    try:
        clip = os.path.join(tmp, "x.mp4"); open(clip, "wb").write(b"0" * 2000)
        json.dump(rep, open(clip + ".json", "w"))
        real = RD.render_many
        RD.render_many = lambda jobs, workers=None, log=print: [clip for _ in jobs]
        try:
            import contextlib
            import io
            buf = io.StringIO()
            with contextlib.redirect_stdout(buf):
                res = E._render([{}], ["beat 0 backdrop-word"])
            ok(res == [None] and "hidden by other people" in buf.getvalue(), f"engine skips a clip whose content hides behind a bystander: {res}")
        finally:
            RD.render_many = real
        # ---- MEMORY: a render streams its frames - the memory it needs does not grow with the window (tracemalloc: numpy buffers)
        vid = os.path.join(tmp, "mem.mp4")
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "testsrc2=size=360x640:rate=30:duration=5", "-pix_fmt", "yuv420p",
                        "-c:v", "libx264", "-crf", "18", vid], check=True)
        import tracemalloc
        os.environ["YTA_TALKFX_MATTE"] = "fast"
        peaks = []
        for t1 in (1.5, 4.5):
            tracemalloc.start()
            RD.render(Q_make_job(vid, 0.5, t1, [{"fx": "moody", "start": 0.5, "end": t1}], os.path.join(tmp, f"m{t1}.mp4")), log=lambda *a: None)
            peaks.append(tracemalloc.get_traced_memory()[1] / 1e6); tracemalloc.stop()
        per = (peaks[1] - peaks[0]) / 90
        ok(per < 1.2, f"MEMORY: {per:.2f} MB more per extra frame ({peaks[0]:.0f} -> {peaks[1]:.0f} MB for 30 -> 120 frames; the old "
                      f"render held every frame: ~4 MB a frame here, 11.5 MB at 1080x1920)")
        vh = T.video_hash(vid)
        shutil.rmtree(os.path.join(T.CACHE, vh), ignore_errors=True)
        big = os.path.join(tmp, "big.jpg")
        from PIL import Image as _I
        _I.new("RGB", (4000, 3000), (120, 80, 40)).save(big, quality=60)
        ims = C.load_images(big, tmp)
        ok(max(ims[0].size) <= C.CARD_MAX, f"the member's big photos are kept at <= {C.CARD_MAX} px ({ims[0].size})")
    finally:
        os.environ.pop("YTA_TALKFX_MATTE", None)
        shutil.rmtree(tmp, ignore_errors=True)
    # ---- STYLES: Clipper styles' #facev rules reach the talkfx clips; window / card layouts skip talkfx
    css = "#facev{filter:var(--grade)}\n#facev,#mz video{filter:sepia(.16)}\n#facev{object-position:50% 22%}\n.x{color:red}\n#facew #fz{a:b}"
    fc = E.face_css(css)
    ok("#facev,video.tfxv{filter:var(--grade)}" in fc and "#facev,#mz video,video.tfxv{filter:sepia(.16)}" in fc and
       "#facev,video.tfxv{object-position:50% 22%}" in fc and ".x{color:red}" in fc and "#facew #fz{a:b}" in fc, f"face_css: {fc}")
    import importlib as _il
    c11 = _il.import_module("studio.clipper11"); c2 = _il.import_module("studio.clipper2")

    class _K:
        els = []
    ok(E.face_windowed({}, _K(), c11) and not E.face_windowed({}, _K(), c2) and E.face_windowed({"show": {"layout": "showcase"}}, _K(), c2),
       "face_windowed: clipper11's card and every showcase layout skip talkfx, a plain full-frame style does not")
    k8 = _K(); k8.els = ['<style>#facew,#mattew{clip-path:inset(40px 34px 40px 34px round 72px)}</style>']
    ok(E.face_windowed({}, k8, c2), "face_windowed: a style that clips #facew in the page")
    # ---- PLACEMENT: comment bar off the face guard, carousel + stamp inside the frame, editorial ink on a dark top
    for Wd, Hd, big in ((640, 360, 1.0), (640, 360, 1.5), (360, 640, 1.0), (360, 640, 1.8)):
        s = R.EFFECTS.get("comment-box")
        if s is None:
            break
        outs = []
        for mm in (True, False):
            base, m, (fx, fy, fw) = synth(Wd, Hd)
            e = C.Fx({"fx": "comment-box", "start": 10.0, "end": 13.2, "look": "bar", "text": "CANADA"}, s)
            c = C.Ctx(); c.W, c.H, c.D, c.fps = Wd, Hd, min(Wd, 0.75 * Hd), 30.0
            for lt in (0.1, 2.6):
                c.t, c.lt = 10.0 + lt, lt
                c.img, c.m, c.fx, c.fy, c.fw, c.accent = base.copy(), (m if mm else np.zeros_like(m)).copy(), fx, fy, fw * big, (40, 200, 120)
                s.fn(c, e)
            outs.append((c.img.copy(), e.state.get("bar_spot")))
        diff = float(np.abs(outs[0][0] - outs[1][0]).max())
        ok(diff < 1e-5 or outs[0][1] is None, f"comment-box bar {Wd}x{Hd} face x{big}: the face guard bites the bar ({diff:.2f}) at {outs[0][1]}")
    s = R.EFFECTS.get("carousel-spin")
    if s:
        base, m, (fx, fy, fw) = synth(640, 360)
        e = C.Fx({"fx": "carousel-spin", "start": 10.0, "end": 12.4, "images": TEST_IMAGES}, s); e.cards = C.load_images(TEST_IMAGES, ROOT)
        c = C.Ctx(); c.W, c.H, c.D, c.fps = 640, 360, min(640, 0.75 * 360), 30.0
        c.t, c.lt = 11.0, 1.0; c.img, c.m, c.fx, c.fy, c.fw, c.accent = base.copy(), m.copy(), fx, fy, fw, (40, 200, 120)
        s.fn(c, e)
        dy, cw = e.state["fit"]
        ok(fy + dy + c.D * 0.124 + cw * 16 / 9 * 1.06 / 2 <= 360 * 0.97 + 1, f"carousel-spin 16:9: the front cards end inside the frame ({dy:.0f}, {cw})")
    s = R.EFFECTS.get("reject-stamp")
    if s:
        base, m, (fx, fy, fw) = synth(640, 360)
        outs, _ = run_effect(s, {"text": "CRAZY"}, 640, 360, [1.2], d=1.6)
        b0, _, _, c = outs[0]
        ok(float(np.abs(c.img[-4:] - b0[-4:]).max()) < 0.03, "reject-stamp 16:9: the tilted stamp stays off the frame's bottom edge")
    s = R.EFFECTS.get("cover-star")
    if s:
        for top, want_light in (((0.15, 0.3, 0.7), True), ((0.92, 0.9, 0.86), False)):     # a navy top / a white top
            base, m, (fx, fy, fw) = synth(360, 640)
            body = (np.abs(base - np.float32([0.15, 0.3, 0.7])).max(2) < 0.02)
            base[body] = np.float32(top)
            e = C.Fx({"fx": "cover-star", "start": 10.0, "end": 12.4, "look": "editorial", "text": "CANADA",
                      "lines": "a crazy day|a long day|it feels"}, s)
            c = C.Ctx(); c.W, c.H, c.D, c.fps = 360, 640, 360, 30.0
            for lt in (0.0, 1.5):
                c.t, c.lt = 10.0 + lt, lt
                c.img, c.m, c.fx, c.fy, c.fw, c.accent = base.copy(), m.copy(), fx, fy, fw, (40, 200, 120)
                s.fn(c, e)
            for j in (0, 2):                             # the italic line and the small tracked line (both in ink by default)
                im2 = np.asarray(e.state[("lc", j)][0], np.float32) / 255
                core_ = im2[..., 3] > 0.95
                lv = float((im2[..., :3][core_] @ lum).mean()) if core_.any() else 0.0
                ok((lv > 0.6) == want_light, f"cover-star editorial line {j} on a {'dark' if want_light else 'light'} top: ink lum {lv:.2f}")
    # ---- a stream clip style never renders talkfx: it says so (never a silent drop)
    from studio import clipper as CL
    import contextlib
    import io
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        lab = CL.engine_fx("x", {"id": "s1"}, {}, {"type": "talkfx", "fx": "backdrop-word", "a": 1, "b": 2}, 3, 1.0, 2.0, "hf_x", [], [], {})
    ok(lab is None and "not available in this clip style" in buf.getvalue(), f"stream style + talkfx: {buf.getvalue()!r}")
    # ---- CLI on a member's PC (no test clips shipped): a clear message, never a traceback
    for args in (["still", "backdrop-word", "0.5", "--clip", "no_such_clip_xyz.mp4"], ["demo", "backdrop-word", "--slug", "no_such_project_xyz"]):
        r = subprocess.run([sys.executable, "-m", "studio.talkfx"] + args, cwd=ROOT, capture_output=True, text=True)
        ok(r.returncode != 0 and "Traceback" not in r.stderr and "--clip" in (r.stdout + r.stderr), f"CLI {args[0]} without a clip: {r.stderr[-300:]}")
    print("  rim / group / memory / styles / placement / CLI checked")


def Q_make_job(video, t0, t1, beats, out):
    from studio.talkfx import request as Q
    return Q.make_job(video, t0, t1, beats, out=out)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--batch"); ap.add_argument("--quick", action="store_true")
    a = ap.parse_args()
    t = time.time()
    t_registry(a.batch); t_brand(a.batch); t_refusal(a.batch); t_synthetic(a.batch, a.quick)
    if not a.batch or a.batch == "core":
        t_pipeline(a.batch)
        t_review(a.batch)
    if FAILS:
        print(f"\n{len(FAILS)} FAILED ({OKS[0]} ok) in {time.time() - t:.0f}s")
        sys.exit(1)
    print(f"\nALL OK ({OKS[0]} checks) in {time.time() - t:.0f}s")


if __name__ == "__main__":
    main()
