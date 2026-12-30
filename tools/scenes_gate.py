"""RI3 SC4 - THE RENDER GATE, measured on this PC (the design: "a part with scenes within 1.25x of the same part with shipped
animations, and Fast export capturing only the entrances + 2 frames a hold. Fail = lite everywhere, or no flip").

For each part named (a rendered part of a video whose plan holds Reaper scenes - e.g. the R1 samples' parts, <slug>_p<N>):
  B = the part as planned, its scenes drawn;  S = the same part with its scenes left out (each scene's shot shows its own footage:
      the cheapest page that part can have - a pass against S is a pass against any shipped animation; a fail against S is not yet
      a fail against them)
  N = B with its Text FX left out (RI3 R2g-5 - only when B's plan holds some, a scene form's "tfx": strip_tfx drops every one -
      the same scenes, their titles / rows / dates drawn plain; a third copy, counted on the disk first): Text FX measured
      against itself off, timed B S N, then N S B (N's first render may carry its cold cost too, as S's does); verdict_fx =
      verdict(B, N) under the same rule (the presets measured: forms' "tfx" tally), and the part passes only when both pass -
      only with N drawing B's scenes and B drawing Text FX (tfx_drawn, read off the pages - on since 2026-11-27: a plan frozen
      before then has none)
each built again from its plan (studio.hf_build + the HyperFrames scaffold, the engines' own sounds off for all; a place scene's map
made first: render_parts._scene_maps) in THROWAWAY projects (projects/_gate_<id>_B / _S / _N and their _p1 - copies, never links,
never the source), each rendered with ONE Chrome worker (render_parts._render): first ONE warm-up render of B, never counted - one
extra render of B a part (SC4f: in all 3 runs here a part's first render was its cold start, +27-53 % on this 5.8 GB PC, and B S S B
put it on B: B's two renders were 15 % apart by construction) -, then in the order B S S B (a slow phase of the PC hits both). S's
first timed render may still carry its own project's cold cost - the unsafe side (it lowers the ratio): the noise rule bounds it
(two S renders within 15 %), and the record keeps each variant's spread -> per part: the render seconds, ratio =
median(B) / median(S), PASS at 1.25 at most - only with every render done (2+ of each variant) and B drawing exactly the planned
scenes; two renders of one variant 15 % apart: NOISY, never a pass -, the free memory before and the least while each rendered, the
scenes' frozen profile / camera / backdrop (a pass "at lite" says nothing of "full"), and Fast export's reading of every page
(fastx.analyse: the reel's share, holds, identity). One line per render, then a JSON record; exit 0 only when every part passed.

Safety: ONE gate run at a time (projects/_gate.lock, its pid and start; a lock older than 6 h is stale) - it sweeps every leftover
projects/_gate_* folder first; a part must be projects/<name>_p<N> (no path), copies never carry job.json / *.lock /
scenes_drawn.json; the copies' size is checked against the disk before copying (MAX_COPY_MB a variant); a pool over POOL_MAX_MB is
left out and the record says the measurement is NOT representative; another HyperFrames render running on this PC stops the gate
(it would skew the times). The throwaway projects are removed at the end (--keep: kept, with their size printed).

  .venv\\Scripts\\python.exe tools\\scenes_gate.py <part> [<part> ...] [--reps N] [--keep]
  e.g. tools\\scenes_gate.py r1-quotes-sample-60-second-s-bfe3_p2 r1-places-sample-60-second-s-9ade_p4
"""
import os as _yo, sys as _ys; _ys.path.insert(0, _yo.path.dirname(_yo.path.dirname(_yo.path.abspath(__file__))))  # licence: also when run by path
from yta_license import require as _yta_require; _yta_require()
import argparse, copy, hashlib, json, os, re, shutil, statistics, subprocess, sys, time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PROJ = os.path.join(ROOT, "projects")
BAR, NOISE = 1.25, 0.15
PARENT_FILES = ("plan.json", "sources.json", "words.json")   # (hf_build reads a part's main project for media: / pool / cut paths -
#                                                             the parent plan is the same for B and S: both cut from the same shots)
NEVER_COPY = ("job.json", "scenes_drawn.json")               # (+ any *.lock: a member job list must never see a _gate_ project)
POOL_MAX_MB, MAX_COPY_MB = 400, 1500
LOCK = os.path.join(PROJ, "_gate.lock")
LOCK_STALE_S = 6 * 3600


def strip_scenes(plan):
    """the plan with every Reaper scene's template left out (its shot shows its own footage) -> (plan copy, how many)"""
    p = copy.deepcopy(plan)
    n = 0
    for s in p.get("shots") or []:
        if isinstance(s, dict) and isinstance(s.get("template"), dict) and s["template"].get("type") == "reaper_scene":
            s.pop("template")
            n += 1
    return p, n


def strip_tfx(plan):
    """(RI3 R2g-5) the plan with every Reaper scene's Text FX left out - its form's "tfx" dropped (the same scenes, their titles /
    rows / dates drawn plain) -> a copy (the source plan untouched)"""
    p = copy.deepcopy(plan)
    for s in p.get("shots") or []:
        tp = s.get("template") if isinstance(s, dict) else None
        if isinstance(tp, dict) and tp.get("type") == "reaper_scene" and isinstance(tp.get("form"), dict):
            tp["form"].pop("tfx", None)
    return p


def verdict(b, s, bar=BAR, noise=NOISE):
    """render seconds of B and of S -> {"ratio", "pass", "noisy"}: ratio = median(B) / median(S); noisy = two renders of one variant
    more than `noise` apart (max / min - 1); a pass needs 2+ renders of each, ratio <= bar and nothing noisy"""
    nb = len(b) > 1 and max(b) / max(min(b), 1e-9) - 1 > noise
    ns = len(s) > 1 and max(s) / max(min(s), 1e-9) - 1 > noise
    r = statistics.median(b) / max(statistics.median(s), 1e-9)
    return {"ratio": round(r, 3), "pass": r <= bar and not (nb or ns) and len(b) >= 2 and len(s) >= 2, "noisy": bool(nb or ns)}


def forms(plan):
    """the plan's scenes as they will draw: their frozen profile / camera / backdrop -> {"profile": {lite: n}, ...}; (RI3 R2g-5)
    + "tfx": {preset: n}, only when a scene's form has one (its Text FX: the presets measured)"""
    out = {"profile": {}, "camera": {}, "backdrop": {}}
    for s in plan.get("shots") or []:
        tp = s.get("template") if isinstance(s, dict) else None
        if isinstance(tp, dict) and tp.get("type") == "reaper_scene":
            fm = tp.get("form") if isinstance(tp.get("form"), dict) else {}
            for k in ("profile", "camera", "backdrop"):
                v = str(fm.get(k, "?"))
                out[k][v] = out[k].get(v, 0) + 1
            if fm.get("tfx"):                            # (RI3 R2g-5) its Text FX preset - the key only when one has one
                fx = out.setdefault("tfx", {})
                fx[str(fm["tfx"])] = fx.get(str(fm["tfx"]), 0) + 1
    return out


def _gate_id(part):
    return hashlib.sha1(part.encode("utf-8")).hexdigest()[:8]


def _mb(d):
    n = 0
    for r, _, fs in os.walk(d):
        for f in fs:
            try:
                n += os.path.getsize(os.path.join(r, f))
            except OSError:
                pass
    return n / 2 ** 20


def _copy(src, dst, skip=()):
    """a real copy of src at dst (copy2 - never a link: nothing a build writes can reach the source); a junction inside src (a part's
    media/) is walked and its files copied"""
    for r, ds, fs in os.walk(src):
        rel = os.path.relpath(r, src)
        ds[:] = [d for d in ds if not (rel == "." and d in skip)]
        os.makedirs(os.path.join(dst, rel), exist_ok=True)
        for f in fs:
            if rel == "." and (f in NEVER_COPY or f.endswith(".lock")):
                continue
            shutil.copy2(os.path.join(r, f), os.path.join(dst, rel, f))


def _part_ok(part):
    """a part is projects/<name>_p<N>: one folder name, no path, its plan there"""
    return (isinstance(part, str) and re.fullmatch(r"[^\\/:*?\"<>|]+_p\d+", part) is not None and ".." not in part
            and os.path.isfile(os.path.join(PROJ, part, "plan.json")))


def _holds_tfx(part):
    """(RI3 R2g-5) the part's own plan holds Text FX (a scene form's "tfx") - then its N is a third copy, counted on the disk"""
    try:
        return bool(forms(json.load(open(os.path.join(PROJ, part, "plan.json"), encoding="utf-8"))).get("tfx"))
    except (OSError, ValueError, AttributeError):
        return False


def make(part, variant, made):
    """the throwaway project of `variant` ("B" / "S" / "N") for a source part -> (its slug, scenes in its plan, pool left out?).
    Its two folders are in `made` BEFORE anything is copied (a stop half-way still removes them)"""
    src = os.path.join(PROJ, part)
    main = os.path.join(PROJ, re.sub(r"_p\d+$", "", part))
    slug = f"_gate_{_gate_id(part)}_{variant}"
    made += [slug, slug + "_p1"]
    for d in (os.path.join(PROJ, slug), os.path.join(PROJ, slug + "_p1")):
        if os.path.exists(d):
            shutil.rmtree(d)
    pd = os.path.join(PROJ, slug)
    os.makedirs(pd)
    for f in PARENT_FILES:
        if os.path.isfile(os.path.join(main, f)):
            shutil.copy2(os.path.join(main, f), os.path.join(pd, f))
    pool_out = False
    if os.path.isdir(os.path.join(main, "pool")):
        if _mb(os.path.join(main, "pool")) <= POOL_MAX_MB:
            _copy(os.path.join(main, "pool"), os.path.join(pd, "pool"))
        else:
            pool_out = True
    _copy(src, os.path.join(PROJ, slug + "_p1"), skip=("hf", "out"))
    plan = json.load(open(os.path.join(src, "plan.json"), encoding="utf-8"))
    n = sum(1 for s in plan.get("shots") or [] if isinstance(s, dict) and (s.get("template") or {}).get("type") == "reaper_scene")
    if variant == "S":
        plan, _ = strip_scenes(plan)
    elif variant == "N":                                 # (RI3 R2g-5) B's plan with its Text FX left out
        plan = strip_tfx(plan)
    with open(os.path.join(PROJ, slug + "_p1", "plan.json"), "w", encoding="utf-8") as fh:
        json.dump(plan, fh, ensure_ascii=False, indent=1)
    return slug, n, pool_out


def build(slug):
    """the place maps (if any), hf_build + the HyperFrames scaffold (render_parts' own steps), the engines' own sounds off for both ->
    (seconds, scene layers on the page)"""
    import glob
    from studio import render_parts as RP
    env = dict(os.environ, YTA_NO_AUTO_SFX="1", PYTHONIOENCODING="utf-8")
    t0 = time.time()
    RP._scene_maps(slug)                                 # (a place scene's map before its page - nothing without one)
    r = subprocess.run([sys.executable, "-m", "studio.hf_build", f"{slug}_p1"], cwd=ROOT, env=env, capture_output=True, text=True,
                       errors="replace")
    if r.returncode:
        raise SystemExit(f"[gate] {slug}: the page build failed - {(r.stderr or r.stdout)[-300:]}")
    hf = os.path.join(PROJ, f"{slug}_p1", "hf")
    for f in glob.glob(os.path.join(ROOT, "studio", "hf_scaffold", "*")):
        shutil.copy(f, hf)
    html = open(os.path.join(hf, "index.html"), encoding="utf-8").read()
    return round(time.time() - t0, 1), html.count('class="rdz-tilt"')


def fx_read(slug):
    """Fast export's reading of the built page: the reel's share of the frames, its holds, identity"""
    try:
        from studio import fastx as FX
        pi = FX.PartInfo(slug, 1)
        a = FX.analyse(pi)
        return {"reel": round(len(a["reel"]) / max(pi.nf, 1), 3), "holds": len(a["holds"]), "identity": bool(a["identity"]),
                "why": a["why_identity"]}
    except Exception as e:                                # noqa: BLE001 - (the gate's other half still reported)
        return {"error": f"{type(e).__name__}: {str(e)[:120]}"}


def tfx_units(slug):
    """(RI3 R2g-5) the Text FX units on the built page: its .ksfx roots (textfx.split_html's <div class="ksfx" ...>; the CSS never
    counts) - B's minus N's = what its scenes' Text FX drew"""
    try:
        with open(os.path.join(PROJ, f"{slug}_p1", "hf", "index.html"), encoding="utf-8") as fh:
            return fh.read().count('<div class="ksfx"')
    except OSError:
        return 0


def _lock():
    """one gate run at a time: projects/_gate.lock (pid, start) - a live one refuses, a stale one (6 h+) is taken over"""
    if os.path.exists(LOCK):
        try:
            lk = json.load(open(LOCK, encoding="utf-8"))
        except (OSError, ValueError):
            lk = {}
        if time.time() - float(lk.get("at") or 0) < LOCK_STALE_S:
            raise SystemExit(f"[gate] another gate run holds projects/_gate.lock (pid {lk.get('pid')}) - one at a time; remove the "
                             f"file if no gate runs")
    with open(LOCK, "w", encoding="utf-8") as fh:
        json.dump({"pid": os.getpid(), "at": time.time()}, fh)


def _sweep(say):
    """every leftover projects/_gate_* folder (a gate run that was stopped) - only ever that prefix"""
    for d in sorted(os.listdir(PROJ)):
        p = os.path.join(PROJ, d)
        if d.startswith("_gate_") and os.path.isdir(p):
            shutil.rmtree(p, ignore_errors=True)
            say(f"[gate] removed a leftover throwaway project: {d}")


def run(parts, reps=2, keep=False, say=print):
    from studio import render_parts as RP
    bad = [p for p in parts if not _part_ok(p)]
    if bad:
        raise SystemExit(f"[gate] not a part folder projects/<name>_p<N> with its plan: {bad}")
    if RP._hf_running():
        raise SystemExit("[gate] a HyperFrames render is running on this PC - the gate measures alone (it would skew the times)")
    need = sum((3 if _holds_tfx(p) else 2)                # (RI3 R2g-5: a Text FX part's N is a third copy)
               * (_mb(os.path.join(PROJ, p)) + min(_mb(os.path.join(PROJ, re.sub(r"_p\d+$", "", p), "pool")), POOL_MAX_MB))
               for p in parts)
    free = shutil.disk_usage(PROJ).free / 2 ** 20
    big = [p for p in parts if _mb(os.path.join(PROJ, p)) > MAX_COPY_MB]
    if big or need * 1.5 > free:
        raise SystemExit(f"[gate] the copies would not fit: {need:.0f} MB for {len(parts)} part(s), {free:.0f} MB free on the disk"
                         + (f"; over {MAX_COPY_MB} MB a variant: {big}" if big else ""))
    _lock()
    out, made = [], []
    try:
        _sweep(say)
        for part in parts:
            rec = {"part": part, "renders": [], "build_s": {}, "scenes": {}, "drawn": {}, "fx": {}, "pool_left_out": False}
            sl = {}
            for v in ("B", "S", "N"):                    # (RI3 R2g-5) N: B without its Text FX, only for a plan with some
                if v == "N" and not rec["forms"].get("tfx"):
                    break
                sl[v], rec["scenes"][v], po = make(part, v, made)
                rec["pool_left_out"] = rec["pool_left_out"] or po
                rec["build_s"][v], rec["drawn"][v] = build(sl[v])
                rec["fx"][v] = fx_read(sl[v])
                if v == "B":
                    rec["forms"] = forms(json.load(open(os.path.join(PROJ, sl["B"] + "_p1", "plan.json"), encoding="utf-8")))
            drew = rec["drawn"]["B"] - rec["drawn"]["S"]
            say(f"[gate] {part}: B draws {drew} of its {rec['scenes']['B']} planned scenes ({rec['forms']['profile']}) - Fast export "
                f"reads B {rec['fx']['B']}, S {rec['fx']['S']}" + (" - ITS POOL WAS LEFT OUT (over the cap): not representative"
                                                                   if rec["pool_left_out"] else ""))
            if drew != rec["scenes"]["B"] or not drew:
                rec["verdict"] = {"ratio": None, "pass": False, "noisy": None,
                                  "why": f"B draws {drew} of its {rec['scenes']['B']} planned scenes - nothing valid to measure"}
                out.append(rec)
                continue
            if "N" in sl:                                # (RI3 R2g-5) N must draw B's scenes and B its Text FX
                dn, rec["tfx_drawn"] = rec["drawn"]["N"] - rec["drawn"]["S"], tfx_units(sl["B"]) - tfx_units(sl["N"])
                say(f"[gate] {part}: N (its Text FX left out) draws {dn} of B's {drew} scenes; B draws {rec['tfx_drawn']} Text FX "
                    f"unit(s) ({rec['forms']['tfx']}) - Fast export reads N {rec['fx']['N']}")
                if dn != drew or rec["tfx_drawn"] < 1:
                    why = (f"N draws {dn} of B's {drew} scenes" if dn != drew else
                           "B draws no Text FX unit (a plan frozen before Text FX shipped, Text FX off here, or no text could "
                           "take one)")
                    rec["verdict"] = {"ratio": None, "pass": False, "noisy": None, "why": why + " - nothing valid to compare"}
                    say(f"[gate] {part}: {rec['verdict']}")
                    out.append(rec)
                    continue
            fr = RP.mem_avail()[0]
            k, ok, s = RP._render(sl["B"], 1, workers=1)   # (SC4f) the cold start: one render of B first - never counted
            fl = (RP._FLOOR.get((sl["B"], 1)) or (None,))[0]
            rec["warmup"] = {"variant": "B", "ok": ok, "seconds": round(s, 1), "free_gb_before": fr and round(fr, 2),
                             "free_gb_floor": fl and round(fl, 2)}
            say(f"[gate] {part} warm-up B (not counted): {'ok' if ok else 'FAILED'} in {s:.1f} s (free {fr and round(fr, 2)} GB "
                f"before, {fl and round(fl, 2)} GB at least)")
            if not ok:
                rec["verdict"] = {"ratio": None, "pass": False, "noisy": None,
                                  "why": "the warm-up render failed (memory?) - nothing valid to measure"}
                say(f"[gate] {part}: {rec['verdict']}")
                out.append(rec)
                continue
            vs = ("B", "S", "N") if "N" in sl else ("B", "S")
            secs, failed = {v: [] for v in vs}, []
            for i in range(reps):
                for v in (vs if i % 2 == 0 else vs[::-1]):   # (RI3 R2g-5: B S N, then N S B - a slow phase of the PC hits each)
                    fr = RP.mem_avail()[0]
                    k, ok, s = RP._render(sl[v], 1, workers=1)
                    fl = (RP._FLOOR.get((sl[v], 1)) or (None,))[0]
                    rec["renders"].append({"variant": v, "ok": ok, "seconds": round(s, 1), "free_gb_before": fr and round(fr, 2),
                                           "free_gb_floor": fl and round(fl, 2)})
                    say(f"[gate] {part} {v} render {i + 1}: {'ok' if ok else 'FAILED'} in {s:.1f} s (free {fr and round(fr, 2)} GB "
                        f"before, {fl and round(fl, 2)} GB at least)")
                    (secs[v] if ok else failed).append(s if ok else v)
            rec["spread"] = {v: round(max(secs[v]) / max(min(secs[v]), 1e-9) - 1, 3) if secs[v] else None for v in vs}
            if failed or any(len(secs[v]) < reps for v in vs):
                rec["verdict"] = {"ratio": None, "pass": False, "noisy": None,
                                  "why": f"{len(failed)} render(s) failed ({failed}) - a variant that dies is no pass (memory?)"}
            else:
                rec["verdict"] = dict(verdict(secs["B"], secs["S"]), at=sorted(rec["forms"]["profile"]))
                if "N" in sl:                            # (RI3 R2g-5) B / N under the same rule: the part passes only with both
                    rec["verdict_fx"] = dict(verdict(secs["B"], secs["N"]), presets=sorted(rec["forms"]["tfx"]))
                    if rec["verdict"]["pass"] and not rec["verdict_fx"]["pass"]:
                        rec["verdict"]["pass"] = False
                        rec["verdict"]["why"] = (f"Text FX against itself off did not pass: B / N {rec['verdict_fx']['ratio']}"
                                                 + (" (noisy)" if rec["verdict_fx"]["noisy"] else ""))
                if rec["pool_left_out"]:
                    rec["verdict"]["pass"] = False
                    rec["verdict"]["why"] = "its pool was left out (over the cap) - not representative"
            say(f"[gate] {part}: {rec['verdict']}" + (f" - Text FX: {rec['verdict_fx']}" if "verdict_fx" in rec else ""))
            out.append(rec)
    finally:
        if keep:
            say("[gate] kept: " + ", ".join(f"{d} ({_mb(os.path.join(PROJ, d)):.0f} MB)" for d in made
                                             if os.path.isdir(os.path.join(PROJ, d))))
        else:
            for d in made:
                p = os.path.join(PROJ, d)
                if d.startswith("_gate_") and os.path.isdir(p):
                    shutil.rmtree(p, ignore_errors=True)
        try:
            os.remove(LOCK)
        except OSError:
            pass
    return out


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description="RI3 SC4: the render gate (scenes vs no scenes, Text FX vs none, one worker, this PC)")
    ap.add_argument("parts", nargs="+", help="rendered part folders under projects/ (<name>_p<N>) whose plan holds Reaper scenes "
                                             "(Text FX too - on since 2026-11-27: then also against itself without it)")
    ap.add_argument("--reps", type=int, default=2, help="renders of each variant (2+ for a pass)")
    ap.add_argument("--keep", action="store_true", help="keep the throwaway projects")
    ar = ap.parse_args()
    if ar.reps < 1:
        ap.error("--reps must be 1 or more")
    res = run(ar.parts, reps=ar.reps, keep=ar.keep)
    print(json.dumps(res, indent=1))
    ok = [r["verdict"].get("pass") for r in res]
    sm = [(r["part"], r["verdict"].get("ratio"), r["verdict"].get("at") or r["verdict"].get("why"))
          + (("text fx", r["verdict_fx"].get("ratio")) if r.get("verdict_fx") else ()) for r in res]   # (RI3 R2g-5: B / N too)
    print(f"[gate] {'PASS' if ok and all(ok) else 'NOT PASSED'}: {sm}")
    sys.exit(0 if ok and all(ok) else 1)
