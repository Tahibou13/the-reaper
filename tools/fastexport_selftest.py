"""Fast export self-test (studio/fastexport.py + studio/fastx.py): the synthetic long-form test projects go through BOTH finishes and
the Premiere project of the fast one is rebuilt frame by frame and compared with the normal render of the same edit.

  .venv\\Scripts\\python.exe tools\\fastexport_selftest.py               -> "ALL OK (N checks)" or the first failed check
  FX_QUICK=1  the unit checks, refusals, page routes and the byte-for-byte render_parts check only (no render)
  default     _ppfix_lfplain (1 part, plain renderer: fades, a push, light leaks, money rain), _ppfix_lfmulti (14 parts, caprae),
              _ppfix_lfdoc (2 parts, documentary: a whip, a smash, a dip, count-up plates) and _ppfix_lfcaprae+cards (caprae = cuts
              only, with two shots turned into cards: a hard cut from footage into a V1 hole on a cut in the first half of a frame)
  FX_ALL=1    also _ppfix_lfcaprae itself and _rc_dutch
  FX_REAL=1   also _rc_dutch (a 3-minute edit on real downloaded footage, 3 parts) when it is on this computer: the realistic timing
  FX_ONLY=a,b only these test projects (e.g. FX_ONLY=_rc_dutch)
  FX_KEEP=1   keep the scratch projects and exports (the paths are printed);  FX_ALLFAIL=1 report every failed check

The test projects (projects/_ppfix_lfplain, _lfcaprae, _lfdoc, _lfmulti: 45 s of neutral test footage with count-ups, cards, web
cards, light leaks, money rain, templates, transitions) are only READ: each is copied to projects/_fxst_<name> (hard links), and
everything happens on the copy, which is deleted at the end. Missing test projects are skipped with a note.

Per project (rendered here, on this PC, timed):
  NORMAL  render_parts with the engine sounds off (CLAUDE.md's flow) -> sounddesign apply -> studio.premiere export = the old way to
          a Premiere project (its minutes);
  FAST    studio.fastexport -> the Premiere project without a finished video (its minutes, the graphics reel's share);
  XML     V1 clean clips, V2 light leaks with compositemode screen (+ opacity keyframes where they fade), V3 transparent graphics
          (alphatype straight) / whole frames / stills, A1 the mastered mix on and every stem off, the sequence = the video's frames,
          every file inside the export, READ_ME (Composite in Linear Color, File > Export > Media, H.264, Match Source - High
          bitrate, already mastered), captions.srt, CREDITS.txt;
  PICTURE V1 + V2 (Screen, opacity) + V3 (straight alpha) composited from timeline.xml the way Premiere draws it (frames decoded with
          ffmpeg), against the normal render at the same moment (a render in parts: where that moment really is in it); sampled every
          0.5 s, on graphics entrances, light leaks, BOTH SIDES of every V1 / V3 edge and every frame no layer covers:
          OPAQUE    a whole V3 frame (V1 hidden) only in a baked moment, a V1 hole or a template / card stage (no footage left in the
                    graphics page),
          COVERAGE  every frame has V1 or a whole V3 frame - or the render shows nothing more there (black, or only the graphics),
          GRAPHICS  where V3 is (nearly) opaque the picture is the render's (mean difference small),
          MISSING   no block of the frame that differs a lot from the render, whatever V3's alpha there (a graphic left out, V1 through
                    a transparent baked frame, a misplaced graphic) - unless the normal Premiere export is off the same way (V1's camera),
          OFFSET    on moving graphics the render's own frame fits better than the frame before or after it (no timing offset),
          WHOLE     the whole frame within tolerance (V1's camera is the Premiere export's own approximation);
          + a frame sheet (normal | fast composite | difference x4; hole edges and baked moments labelled) to LOOK at;
  JOB     the request's job.json (with stages, status 'review') is untouched by the Fast export (its progress lives in state.json);
  SOUND   the fast master (sound pass on the voice alone) = the normal sound pass on the rendered video: loudness within 0.5 LU and
          window by window (0.4 s, on the plan clock) within a few tenths of a dB.
  CAPCUT  (the first test project) Fast export to CapCut into tools/capcut_selftest.py's synthetic CapCut 9.6 projects folder: each
          video track = the Premiere export's (same clips at the same frames), V2 with CapCut's Screen blend + Opacity keyframes where
          Premiere fades, V3's transparent pieces ProRes 4444, A1 the mastered mix on and the stems muted, the kit, the page's state.
Then: render_parts' build is byte-for-byte the old one (the same part folders from the code before Fast export, its render /
join / QC code unchanged), refusals in plain words (edit not ready, line check, a style that grades the footage, sound design
missing, not enough disk, CapCut not found / --png with --capcut - before anything is built, a render running, another kind of
project), the page routes (status + estimate, the CapCut button starting `--capcut`, zip, the request card's buttons), the units
(page rules, timeline calls, media frames, the JS reel map against Python's, a Text FX page: its data-lib, queued calls and
markers)."""
import os as _yo, sys as _ys; _ys.path.insert(0, _yo.path.dirname(_yo.path.dirname(_yo.path.abspath(__file__))))  # licence: also when run by path
from yta_license import require as _yta_require; _yta_require()
import contextlib, glob, hashlib, importlib.util, inspect, io, json, math, os, re, shutil, subprocess, sys, tempfile, time, zipfile

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
os.chdir(ROOT)
from studio import fastexport as FE                # noqa: E402
from studio import fastx as FX                     # noqa: E402
from studio import premiere as PR                  # noqa: E402
import tools.premiere_rebuild as RB                # noqa: E402

N, FAILED = [0], []
KEEP_GOING = os.environ.get("FX_ALLFAIL") == "1"
QUICK = os.environ.get("FX_QUICK") == "1"
SRC = (["_ppfix_lfplain", "_ppfix_lfmulti", "_ppfix_lfdoc", "_ppfix_lfcaprae+cards"] + (["_ppfix_lfcaprae"] if os.environ.get("FX_ALL") == "1" else [])
       + (["_rc_dutch"] if os.environ.get("FX_REAL") == "1" or os.environ.get("FX_ALL") == "1" else []))
if os.environ.get("FX_ONLY"):                      # FX_ONLY=_rc_dutch (comma list): only these projects
    SRC = [s.strip() for s in os.environ["FX_ONLY"].split(",") if s.strip()]
W, H, FPS = 1920, 1080, 30
TMP = tempfile.mkdtemp(prefix="fastexport_selftest_")
FE.SPEED_FILE = os.path.join(TMP, "fastexport_speed.json")   # the test's Fast exports never teach this PC's estimate (and each test
                                                             # project gets its own file: run_project)
MADE = []                                          # scratch projects to delete at the end
SHEETS = []
# HyperFrames reads footage as JPEG frames, decoded with the SD matrix (BT.601): a studio render shows a clip's colours as that
# reading of it (measured on the synthetic footage: 1.6-2.5 of 255 from a BT.601 reading, 6.7-10.9 from the clip's own BT.709 one).
# The picture comparison with the normal render reads V1 / V2 the same way; the export itself plays everything in BT.709 (Premiere)
STUDIO_COLOURS = "bt601"


def ok(cond, what):
    N[0] += 1
    if not cond:
        if KEEP_GOING:
            FAILED.append(what); print(f"  FAIL {what}", flush=True); return False
        print(f"  FAIL {what}", flush=True)
        cleanup()
        sys.exit(f"FAILED: {what}")
    print(f"  ok  {what}", flush=True)
    return True


def _j(p, d=None):
    try:
        return json.load(open(p, encoding="utf-8-sig"))
    except (OSError, ValueError):
        return d


# ------------------------------------------------------------------ scratch copies of the test projects
def copy_project(src_slug, dst_slug):
    """a scratch copy (hard links); "<test project>+cards" = that project with shots 5 and 11 turned into cards (no footage: holes in V1
    after a hard cut - in caprae's cuts-only edit both cuts lie in the first half of a frame, 331.2 and 838.2)"""
    src_slug, _, variant = src_slug.partition("+")
    src, dst = os.path.join(PR.PROJ, src_slug), os.path.join(PR.PROJ, dst_slug)
    remove_project(dst_slug)
    os.makedirs(os.path.join(dst, "media"))
    MADE.append(dst_slug)
    for f in os.listdir(os.path.join(src, "media")):
        s = os.path.join(src, "media", f)
        if os.path.isfile(s):
            try:
                os.link(s, os.path.join(dst, "media", f))
            except OSError:
                shutil.copy2(s, os.path.join(dst, "media", f))
    for f in ("plan.json", "sources.json", "job.json"):
        if os.path.exists(os.path.join(src, f)):
            shutil.copy(os.path.join(src, f), os.path.join(dst, f))
    wd = _j(os.path.join(src, "words.json"))
    a = wd["audio"] if os.path.isabs(wd["audio"]) else os.path.join(ROOT, wd["audio"])
    try:
        os.link(a, os.path.join(dst, "voice.mp3"))
    except OSError:
        shutil.copy2(a, os.path.join(dst, "voice.mp3"))
    wd["audio"] = os.path.join(dst, "voice.mp3")
    json.dump(wd, open(os.path.join(dst, "words.json"), "w", encoding="utf-8"))
    j = _j(os.path.join(dst, "job.json"), {}) or {}
    j["slug"] = dst_slug
    json.dump(j, open(os.path.join(dst, "job.json"), "w", encoding="utf-8"))
    json.dump({"steps": {k: {"pct": 100, "detail": ""} for k in ("transcribe", "plan", "footage", "linecheck")}, "current": "linecheck"},
              open(os.path.join(dst, "progress.json"), "w", encoding="utf-8"))
    if variant == "cards":
        plan = _j(os.path.join(dst, "plan.json"))
        reg = _j(os.path.join(dst, "sources.json"), {}) or {}
        for i in (4, 10):
            sh = plan["shots"][i]
            sh["kind"] = "card"
            sh["card"] = {"type": "statement", "text": f"Card on shot {sh['id']}", "kicker": "Check"}
            sh.pop("template", None)
            reg.pop(str(sh["id"]), None)
        json.dump(plan, open(os.path.join(dst, "plan.json"), "w", encoding="utf-8"), indent=1)
        json.dump(reg, open(os.path.join(dst, "sources.json"), "w", encoding="utf-8"), indent=1)
    return dst


def remove_project(slug):
    from studio.slice import _remove_part
    for pd in glob.glob(os.path.join(PR.PROJ, glob.escape(slug) + "_p*")):   # every part folder (also what a cut-off run left half deleted)
        if not re.fullmatch(re.escape(slug) + r"_p\d+", os.path.basename(pd)):
            continue
        for i in range(8):                         # a file just written can be held a moment (antivirus / indexer scanning it)
            try:
                _remove_part(pd); break
            except PermissionError:
                if i == 7:
                    raise
                time.sleep(1 + i)
    p = os.path.join(PR.PROJ, slug)
    if os.path.isdir(p):
        shutil.rmtree(p, ignore_errors=True)


def cleanup():
    if os.environ.get("FX_KEEP") == "1":
        print("kept:", ", ".join(os.path.join(PR.PROJ, s) for s in MADE), TMP)
        return
    for s in MADE:
        remove_project(s)
    shutil.rmtree(TMP, ignore_errors=True)


# ------------------------------------------------------------------ decoding
def pick(path, want, rgba=False, size=None, matrix=None):
    """{frame n: picture} for the frames in want, one pass from the file's first frame (no frame added or dropped); matrix = the YUV
    colour matrix to read it with (None = the file's own)"""
    out = {}
    if not want:
        return out
    info = PR.probe(path) or {}
    v = info.get("v") or {}
    w, h = size or (v.get("w") or W, v.get("h") or H)
    ch = 4 if rgba else 3
    fsz = w * h * ch
    mx = f":in_color_matrix={matrix}:in_range=tv" if matrix else ""
    lo, last = min(want), max(want)                # frames before lo are decoded but never converted / piped (chunked checks)
    sel = f"select='between(n,{lo},{last})'," if lo > 0 else ""
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-i", path, "-fps_mode", "passthrough", "-vf", f"{sel}scale={w}:{h}:flags=area{mx}",
                          "-f", "rawvideo", "-pix_fmt", "rgba" if rgba else "rgb24", "-"], stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)
    n = lo
    try:
        while n <= last:
            b = p.stdout.read(fsz)
            if len(b) < fsz:
                break
            if n in want:
                out[n] = np.frombuffer(b, np.uint8).reshape(h, w, ch).copy()
            n += 1
    finally:
        p.stdout.close(); p.kill(); p.wait()
    return out


def png_rgba(path):
    import cv2
    a = cv2.imread(path, cv2.IMREAD_UNCHANGED)
    return cv2.cvtColor(a, cv2.COLOR_BGRA2RGBA) if a.shape[2] == 4 else np.dstack([cv2.cvtColor(a, cv2.COLOR_BGR2RGB), np.full(a.shape[:2], 255, np.uint8)])


def at(c, F):
    return c["start"] <= F < c["end"]


def interp(keys, when, default):
    return RB._interp(keys, when, default)


def composite(tl, frames_wanted, src_matrix=None, v2_matrix=True):
    """{timeline frame: (picture RGB float, V3 alpha 0..1)} the way Premiere draws V1 + V2 (Screen, opacity) + V3 (straight alpha).
    src_matrix: the YUV matrix V1 / V2's source clips are read with (None = their own, BT.709 = Premiere; "bt601" = the way the
    studio's renderer reads footage - the picture comparison with a normal render, see STUDIO_COLOURS); v2_matrix=False: V2 is read
    with its own (the normal Premiere export: its V2 = pieces of the finished video itself)"""
    tr = tl["tracks"]
    need = {}                                       # file -> {media frame}
    plan = {}
    for F in frames_wanted:
        rows = []
        for ti, t in enumerate(tr):
            for c in t["clips"]:
                if c["on"] and at(c, F):
                    info = PR.probe(c["file"]) or {}
                    still = c["file"].lower().endswith(RB.STILL)
                    m = None if still else int(math.floor((c["in"] + (F - c["start"]) * c["speed"]) / FPS * (info.get("v") or {}).get("fps", 30) + 1e-6))
                    rows.append((ti, c, m, still))
                    if m is not None:
                        need.setdefault((c["file"], ti == 2 and c["alpha"]), set()).add(m)
                    break
        plan[F] = rows
    v12 = {c["file"] for t in tr[:2 if v2_matrix else 1] for c in t["clips"]}
    got = {key: pick(key[0], ms, rgba=key[1], matrix=src_matrix if key[0] in v12 else None) for key, ms in need.items()}
    out = {}
    for F, rows in plan.items():
        img = np.zeros((H, W, 3), np.float32)
        alpha = np.zeros((H, W), np.float32)
        for ti, c, m, still in rows:
            when = c["in"] + (F - c["start"])
            if ti == 0:
                info = PR.probe(c["file"])
                sw, sh = info["v"]["w"], info["v"]["h"]
                src = RB._frames(c["file"], 0, 1, 1, (sw, sh))[0] if still else got[(c["file"], False)].get(m)
                if src is None:
                    continue
                img = RB._draw(src, sw, sh, W, H, W, H, interp(c["skeys"], when, c["scale"]), interp(c["ckeys"], when, c["center"])).astype(np.float32)
            elif ti == 1:
                src = got[(c["file"], False)].get(m)
                if src is None:
                    continue
                info = PR.probe(c["file"])
                lk = RB._draw(src, info["v"]["w"], info["v"]["h"], W, H, W, H, interp(c["skeys"], when, c["scale"]), (0.0, 0.0)).astype(np.float32)
                op = interp(c["okeys"], when, c["opacity"]) / 100.0
                scr = 255 - (255 - img) * (255 - lk) / 255 if c["blend"] == "screen" else lk
                img = img + (scr - img) * op
            else:                                      # V3 graphics, V4 the vignette: straight alpha over what is below
                if still:
                    px = png_rgba(c["file"]).astype(np.float32)
                elif c["alpha"]:
                    px = got[(c["file"], True)].get(m)
                    px = None if px is None else px.astype(np.float32)
                else:
                    px = got[(c["file"], False)].get(m)
                    px = None if px is None else np.dstack([px, np.full((H, W), 255, np.uint8)]).astype(np.float32)
                if px is None:
                    continue
                a = px[..., 3:4] / 255.0
                img = px[..., :3] * a + img * (1 - a)
                if ti == 2:
                    alpha = a[..., 0]
        out[F] = (img, alpha)
    return out


def normal_index(parts_rows, F):
    """the normal render's frame that shows timeline frame F (each part rendered as ceil(length x fps) frames, joined)"""
    acc = 0
    for i, (k, off, F0, nf) in enumerate(parts_rows):
        nxt = parts_rows[i + 1][2] if i + 1 < len(parts_rows) else F0 + nf
        if F < nxt or i + 1 == len(parts_rows):
            return acc + (F - F0)
        acc += nf
    return F


# ------------------------------------------------------------------ the checks on one project
def run_project(src):
    base = src.partition("+")[0]
    if not os.path.isdir(os.path.join(PR.PROJ, base)):
        print(f"== {src}: not on this computer - skipped")
        return None
    name = src.replace("_ppfix_", "").replace("+", "_")
    slug = f"_fxst_{name}"
    print(f"== {src} -> {slug}", flush=True)
    copy_project(src, slug)
    FE.SPEED_FILE = os.path.join(TMP, f"fastexport_speed_{name}.json")    # nothing learned from another test project's run
    parts = (_j(os.path.join(PR.PROJ, base, "parts.json")) or {}).get("parts") or 1
    from studio import render_parts as RP, sounddesign as S
    res = {"name": name, "parts": parts, "estimate": FE.estimate(slug, parts=parts)}   # what the card would have said (nothing learned yet)
    # the sound design: the rule-based draft (the agents' cues.json in real use) - the same cues for both finishes
    with contextlib.redirect_stdout(io.StringIO()):
        S.auto(slug, None, apply_=False)
    ok(os.path.isfile(S.SD(slug, "cues.json")), f"{name}: sound/cues.json (rule-based draft)")
    # ---- NORMAL: render (engine sounds off) -> sound pass -> Premiere project
    os.environ["YTA_NO_AUTO_SFX"] = "1"
    os.environ["YTA_NO_DOCTOR"] = "1"
    t0 = time.time()
    with contextlib.redirect_stdout(io.StringIO()) as lg:
        done = RP.run(slug, parts=parts, doctor=False)
    res["normal_render"] = time.time() - t0
    os.environ.pop("YTA_NO_AUTO_SFX", None)
    final = os.path.join(PR.PROJ, slug, "out", f"{slug}.mp4")
    ok(done and os.path.isfile(final), f"{name}: normal render in {res['normal_render'] / 60:.1f} min ({parts} part{'s' if parts > 1 else ''})")
    t0 = time.time()
    with contextlib.redirect_stdout(io.StringIO()):
        sd = S.apply(slug, final, stems=True)
    res["normal_sound"] = time.time() - t0
    nst = os.path.join(TMP, f"{name}_normal_stems")             # the normal pass's stems, kept aside (the fast pass writes its own there)
    os.makedirs(nst, exist_ok=True)
    for p in glob.glob(S.SD(slug, "stem_*.wav")):
        shutil.move(p, os.path.join(nst, os.path.basename(p)))
    t0 = time.time()
    with contextlib.redirect_stdout(io.StringIO()):
        PR.export(f"projects/{slug}/out/{os.path.basename(sd)}", quiet=True)
    res["normal_premiere"] = time.time() - t0
    res["normal_total"] = res["normal_render"] + res["normal_sound"] + res["normal_premiere"]
    print(f"     normal path: render {res['normal_render'] / 60:.1f} + sound {res['normal_sound'] / 60:.1f} + Premiere export "
          f"{res['normal_premiere'] / 60:.1f} = {res['normal_total'] / 60:.1f} min")
    nvid = os.path.join(PR.PROJ, slug, "out", "_normal.mp4")      # the render, kept aside (the fast export rebuilds the parts)
    os.replace(final, nvid)
    for k in range(1, parts + 1):                                  # a member's Fast export builds its parts from nothing: no normalised
        shutil.rmtree(os.path.join(PR.PROJ, f"{slug}_p{k}", "hf"), ignore_errors=True)   # clips left by the normal render (fair times)
    # the request as the page / console leave it when the edit is ready: job.json with its stages (status review), the normal render's
    # log from an hour ago (a render that wrote render.log in the last 5 minutes is refused as still running)
    from app import jobs as AJ
    job = dict(_j(os.path.join(PR.PROJ, slug, "job.json"), {}) or {}, status="review", stage="review",
               options={"runner": "claude", "style": "x"},
               stages={k: {"label": l, "status": "done" if i < 5 else "pending", "pct": 100 if i < 5 else 0, "detail": ""}
                       for i, (k, l) in enumerate(AJ.STAGES)})
    json.dump(job, open(os.path.join(PR.PROJ, slug, "job.json"), "w", encoding="utf-8"), indent=1)
    old = time.time() - 3600
    for f_ in ("render.log", "progress.json"):
        if os.path.exists(os.path.join(PR.PROJ, slug, f_)):
            os.utime(os.path.join(PR.PROJ, slug, f_), (old, old))
    prog0 = open(os.path.join(PR.PROJ, slug, "progress.json"), encoding="utf-8").read()
    # ---- FAST (the page's footage in the studio's own colours, so that the picture compares 1:1 with the normal render - see
    # STUDIO_COLOURS; the true-colour copies the shipped export plays are checked on their own in colour_checks)
    t0 = time.time()
    os.environ["YTA_FAST_TRUE_COLOUR"] = "0"
    try:
        with contextlib.redirect_stdout(io.StringIO()) as lg:
            man = FE.run(slug, parts=parts)
    finally:
        os.environ.pop("YTA_FAST_TRUE_COLOUR", None)
    res["fast_total"] = time.time() - t0
    st = man["stats"]
    res.update(fast=st)
    ok(os.path.isfile(os.path.join(FE.folder(slug), "timeline.xml")),
       f"{name}: fast export in {res['fast_total'] / 60:.1f} min (graphics {st['times'].get('graphics', 0) / 60:.1f} min, {st['reel']} of "
       f"{st['frames']} frames = {st['share']:.0%}, {st['holds']} stills, {st['baked']} moments drawn with their footage) vs "
       f"{res['normal_total'] / 60:.1f} min the normal way ({res['normal_total'] / max(res['fast_total'], 1):.1f}x)")
    j2 = _j(os.path.join(PR.PROJ, slug, "job.json"), {}) or {}
    ok(j2.get("status") == "review" and j2.get("stage") == "review" and j2.get("stages") == job["stages"]
       and open(os.path.join(PR.PROJ, slug, "progress.json"), encoding="utf-8").read() == prog0,
       f"{name}: JOB - the request's job.json (status review, its stages) and progress.json are untouched by the Fast export")
    e = res["estimate"]
    print(f"     the card's estimate: fast ~{e['fast_min']} min vs normal ~{e['normal_min']} min (reel ~{e['share']:.0%}, says "
          f"'{FE.verdict(e)}') - measured {res['fast_total'] / 60:.1f} vs {res['normal_total'] / 60:.1f} min (reel {st['share']:.0%})")
    # the minutes on a busy PC (another render running) are all slower by about the same factor: the ratio fast / normal is what the
    # card is about - within 1.6x of the measured one, each estimate within 3x, and never "faster" for a measured slower finish (or
    # the other way round)
    rf, rn = e["fast_min"] * 60 / res["fast_total"], e["normal_min"] * 60 / res["normal_total"]
    mr = res["fast_total"] / res["normal_total"]
    v = FE.verdict(e)
    ok(1 / 3 <= rf <= 3 and 1 / 3 <= rn <= 3 and 1 / 1.6 <= rf / rn <= 1.6 and not (v == "faster" and mr > 1.15) and not (v == "slower" and mr < 0.85),
       f"{name}: ESTIMATE - fast / normal estimated {e['fast_min'] / e['normal_min']:.2f} vs measured {mr:.2f} (each estimate x{rf:.2f} / x{rn:.2f} "
       f"of the measured minutes); the card says '{v}'")
    xml_checks(slug, name, man)
    plate_checks(slug, name, parts)
    picture_checks(slug, name, nvid, parts)
    colour_checks(slug, name, parts)
    sound_checks(slug, name, sd, parts)
    if not CAPCUT_DONE:                              # the first test project also goes to CapCut (a synthetic CapCut 9.6 projects folder)
        CAPCUT_DONE.append(name)
        capcut_checks(slug, name, parts)
    return res


CAPCUT_DONE = []


def capcut_checks(slug, name, parts):
    """Fast export to CapCut of the same edit (studio/capcut.py export_model) into tools/capcut_selftest.py's synthetic CapCut 9.6
    projects folder, against this edit's Premiere export: every video track with the same clips at the same frames, V2's Screen blend
    and fades, V3's ProRes 4444 pieces, the mastered mix on and every stem muted, the kit, the page's state"""
    from studio import capcut as CC
    from tools import capcut_selftest as CS
    root = CS.make_drafts(os.path.join(TMP, f"capcut_{name}"))
    tpl_hash = CS.tree_hash(os.path.join(root, "0717"))
    env0, real = os.environ.get(CC.ENV_DRAFTS), CC.capcut_running
    os.environ[CC.ENV_DRAFTS] = root
    CC.capcut_running = lambda: False
    t0 = time.time()
    try:
        with contextlib.redirect_stdout(io.StringIO()):
            man = FE.run(slug, parts=parts, editor="capcut")
    finally:
        CC.capcut_running = real
        os.environ.pop(CC.ENV_DRAFTS, None) if env0 is None else os.environ.__setitem__(CC.ENV_DRAFTS, env0)
    d = CC._read_json(os.path.join(man["draft_folder"], "draft_content.json"))
    by_id = {x["id"]: (k, x) for k, lst in d["materials"].items() if isinstance(lst, list) for x in lst if isinstance(x, dict) and "id" in x}
    ok(os.path.dirname(man["draft_folder"]) == root and man["name"].endswith("(fast)") and CS.tree_hash(os.path.join(root, "0717")) == tpl_hash,
       f"{name}: CAPCUT - Fast export to CapCut in {(time.time() - t0) / 60:.1f} min: Projects -> \"{man['name']}\", the template untouched")
    tl = RB.parse(FE.folder(slug))
    labels = list(FE.CAPCUT_LABELS)
    gap = lambda s: by_id[s["material_id"]][1]["path"].endswith("gap_black.png")
    v1 = sorted((s["target_timerange"] for t in d["tracks"] if t["type"] == "video" and t.get("name") == labels[0] for s in t["segments"]),
                key=lambda r: r["start"])
    ok(v1 and v1[0]["start"] == 0 and all(a["start"] + a["duration"] == b["start"] for a, b in zip(v1, v1[1:]))
       and abs(v1[-1]["start"] + v1[-1]["duration"] - d["duration"]) <= CC.US // 30,
       f"{name}: CAPCUT V1 runs from 0 to the end without a hole (black fillers under the whole graphics frames: CapCut's magnetic main "
       "track would close the gaps)")
    for k, ptr in enumerate(tl["tracks"]):
        segs = [s for t in d["tracks"] if t["type"] == "video" and str(t.get("name", "")).startswith(labels[k]) for s in t["segments"]
                if not gap(s)]
        fr = sorted(round(s["target_timerange"]["start"] * 30 / CC.US) for s in segs)
        ok(len(segs) == len(ptr["clips"]) and fr == sorted(c["start"] for c in ptr["clips"]),
           f"{name}: CAPCUT {labels[k]} = Premiere's V{k + 1}: {len(segs)} clips at the same frames")
        if k == 1:
            fx = [[by_id[r][1] for r in s["extra_material_refs"] if by_id.get(r, ("",))[0] == "effects"] for s in segs]
            fades = sum(1 for s in segs if any(x["property_type"] == "KFTypeAlpha" for x in s.get("common_keyframes") or []))
            ok(all(len(e) == 1 and e[0]["effect_id"] == CC.SCREEN_EFFECT_ID and e[0]["resource_id"] == CC.SCREEN_RESOURCE_ID for e in fx)
               and fades == sum(1 for c in ptr["clips"] if c["okeys"]),
               f"{name}: CAPCUT V2 - every light leak with CapCut's Screen blend, {fades} fading with Opacity keyframes (as Premiere's)")
        if k == 2:
            movs = [by_id[s["material_id"]][1]["path"] for s in segs if by_id[s["material_id"]][1]["path"].endswith(".mov")]
            pf = [subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=codec_name,pix_fmt", "-of",
                                  "csv=p=0", p], capture_output=True, text=True).stdout.strip() for p in movs[:6]]
            ok(all(x.startswith("prores,yuva") for x in pf), f"{name}: CAPCUT V3 - the transparent pieces are ProRes 4444 with alpha ({len(movs)})")
    at = [t for t in d["tracks"] if t["type"] == "audio" and t.get("segments")]
    ok(at and all(s["volume"] > 0 for s in at[0]["segments"]) and all(s["volume"] == 0 for t in at[1:] for s in t["segments"]),
       f"{name}: CAPCUT A1 = the mastered mix (on), the {len(at) - 1} stem tracks muted")
    paths = [x["path"] for k, x in by_id.values() if k in ("videos", "audios")]
    st = FE.state(slug)
    km = _j(os.path.join(man["kit"], "kit.json"), {}) or {}
    rd = open(os.path.join(man["kit"], "READ_ME.txt"), encoding="utf-8").read()
    kitn = os.path.normcase(os.path.abspath(man["kit"]))
    ok(paths and all(os.path.isfile(p) and os.path.normcase(os.path.abspath(p)).startswith(kitn) for p in paths)
       and km.get("kind") == "fast" and km.get("state") == "done" and st.get("state") == "ready" and st.get("editor") == "capcut"
       and st.get("name") == man["name"] and "Export (top right)" in rd and "ALREADY MASTERED" in rd,
       f"{name}: CAPCUT - every file in the kit ({len(paths)}), kit.json kind fast, the page's card shows the CapCut project ready")
    shutil.rmtree(man["kit"], ignore_errors=True)
    os.remove(FE.capcut_path(slug))


def xml_checks(slug, name, man):
    f = FE.folder(slug)
    tl = RB.parse(f)
    tr = tl["tracks"]
    xml = open(os.path.join(f, "timeline.xml"), encoding="utf-8").read()
    ok(len(tr) in (3, 4) and tl["fps"] == 30 and (tl["W"], tl["H"]) == (W, H), f"{name}: {len(tr)} video tracks, 1920x1080 at 30 fps")
    v1, v2, v3 = (t["clips"] for t in tr[:3])
    if len(tr) == 4:
        v4 = tr[3]["clips"]
        ok(len(v4) == 1 and v4[0]["alpha"] and v4[0]["file"].endswith(".png") and v4[0]["start"] == 0 and v4[0]["end"] >= tl["dur"] - 1,
           f"{name}: V4 = the vignette, one transparent picture over the whole video")
    ok(v1 and all(not c["alpha"] and not c["blend"] for c in v1) and all(os.path.basename(c["file"]).startswith("s") for c in v1),
       f"{name}: V1 = {len(v1)} clean clips (no alpha, no blend)")
    ok(all(c["blend"] == "screen" for c in v2), f"{name}: V2 = {len(v2)} light leaks / film burns, all with compositemode screen")
    ok(v3 and all((c["alpha"] or c["file"].endswith(".mp4")) for c in v3), f"{name}: V3 = {len(v3)} graphics pieces (alphatype straight; "
       f"{sum(1 for c in v3 if c['file'].endswith('.png'))} stills, {sum(1 for c in v3 if c['file'].endswith('.mov'))} with transparency, "
       f"{sum(1 for c in v3 if c['file'].endswith('.mp4'))} whole frames)")
    lap = [(a, b) for t in tr for a, b in zip(sorted(t["clips"], key=lambda c: c["start"]), sorted(t["clips"], key=lambda c: c["start"])[1:])
           if b["start"] < a["end"]]
    ok(not lap, f"{name}: no overlap on any video track")
    seq_end = max(c["end"] for t in tr for c in t["clips"])
    ok(abs(tl["dur"] - round(man["duration"] * 30)) <= 1 and seq_end <= tl["dur"], f"{name}: sequence {tl['dur']} frames, every clip inside it")
    au = re.findall(r"<track[^>]*premiereTrackType[^>]*>(.*?)</track>", xml, re.S)
    first_on = re.findall(r"<enabled>(TRUE|FALSE)</enabled>", au[0])[0] if au else None
    others = [e for blk in au[2:] for e in re.findall(r"<clipitem[^>]*>\s*<name>[^<]*</name>\s*<enabled>(TRUE|FALSE)</enabled>", blk)]
    ok(first_on == "TRUE" and "mastered mix" in au[0] and others and all(e == "FALSE" for e in others),
       f"{name}: A1 = the mastered mix (on), the {len(others)} stem clips under it switched off")
    files = set(re.findall(r"<pathurl>([^<]+)</pathurl>", xml))
    ok(files and all(os.path.isfile(os.path.join(f, *x.split("/"))) and not x.startswith(("file:", "/", "..")) for x in files),
       f"{name}: {len(files)} files, every path relative and inside the export")
    rd = open(os.path.join(f, "READ_ME.txt"), encoding="utf-8").read()
    ok(all(x in rd for x in ("Composite in Linear Color", "File > Export > Media", "H.264", "Match Source - High bitrate", "ALREADY MASTERED",
                              "File > Import", "timeline.xml", "CapCut")), f"{name}: READ_ME says how to open, export (H.264, Match Source - High bitrate) and that the sound is mastered")
    ok(os.path.isfile(os.path.join(f, "CREDITS.txt")) and os.path.isfile(os.path.join(f, "captions.srt")), f"{name}: CREDITS.txt + captions.srt travel with it")
    leaks_page = sum(len((_j(os.path.join(PR.PROJ, f"{slug}_p{k}", "hf", "gfx_map.json")) or {}).get("v2burns") or []) for k in range(1, 40))
    ok(len(v2) == leaks_page, f"{name}: every light leak outside the drawn moments is on V2 ({len(v2)})")
    fades = [c for c in v2 if c["okeys"]]
    if any("rain" in os.path.basename(c["file"]) for c in v2):
        ok(fades, f"{name}: the money rain fades in / out with opacity keyframes")


def plate_checks(slug, name, parts):
    """a count-up plate (motion.price_plate: a percentage-centred box whose width changes while GSAP moves it) is centred by GSAP's
    xPercent / yPercent before any tween reads it - else its position depended on the frames each capture worker saw first (the Fast
    export's PNG capture had it 7-15 px off the normal render's, then a jump)"""
    n, bad = 0, []
    for k in range(1, parts + 1):
        for page in ("index.html", "gfx.html"):
            try:
                html = open(os.path.join(PR.PROJ, f"{slug}_p{k}", "hf", page), encoding="utf-8").read()
            except OSError:
                continue
            for m in re.finditer(r'tl\.fromTo\("(#[\w-]+ \.plate)"', html):
                n += 1
                cs = html.find(f'gsap.set("{m.group(1)}",{{x:0,y:0,xPercent:')
                if cs < 0 or cs > m.start():
                    bad.append(f"p{k} {page} {m.group(1)}")
    if n:
        ok(not bad, f"{name}: PLATES - each of the {n} count-up plates is centred by GSAP (xPercent / yPercent) before its first tween"
           + (f": not {bad[:3]}" if bad else ""))


def layer_sets(slug, tl, parts):
    """from timeline.xml + the parts' gfx_map + the plan, frame by frame: V1 present, V3 whole (an .mp4 piece / an opaque still),
    the baked moments, the graphics shots' windows (template / card / inset web card stage) on the page grid"""
    tr = tl["tracks"]
    dur = tl["dur"]
    v1 = [False] * dur
    for c in tr[0]["clips"]:
        if c["on"]:
            for F in range(max(0, c["start"]), min(dur, c["end"])):
                v1[F] = True
    opq_still = {}

    def whole(c):
        fl = c["file"].lower()
        if fl.endswith(".mp4"):
            return True
        if fl.endswith(".png"):
            if c["file"] not in opq_still:
                opq_still[c["file"]] = bool(png_rgba(c["file"])[..., 3].min() == 255)
            return opq_still[c["file"]]
        return False
    v3w = [False] * dur
    for c in tr[2]["clips"]:
        if c["on"] and whole(c):
            for F in range(max(0, c["start"]), min(dur, c["end"])):
                v3w[F] = True
    prow = FX.part_offsets(slug, parts)
    baked = set()
    for i, (k, off, F0, nf) in enumerate(prow):
        end = prow[i + 1][2] if i + 1 < len(prow) else F0 + nf
        m = _j(os.path.join(PR.PROJ, f"{slug}_p{k}", "hf", "gfx_map.json")) or {}
        for a, b in m.get("baked") or []:
            baked.update(F for F in range(F0 + a, min(end, F0 + b)))
    plan = _j(os.path.join(PR.PROJ, slug, "plan.json")) or {}
    reg = _j(os.path.join(PR.PROJ, slug, "sources.json"), {}) or {}
    shots = plan.get("shots") or []
    grid = FE.page_grid(slug, prow)
    stage = set()
    for i, s in enumerate(shots):
        r = reg.get(str(s.get("id"))) or {}
        kind = "image" if s.get("kind") == "screenshot" else s.get("kind")
        layout = s.get("layout") or ("inset" if r.get("platform") == "web" else "full")
        img = kind in ("video", "image") and r.get("kind", "video") != "video"
        if s.get("template") or kind == "card" or not r.get("file") or (img and layout == "inset"):
            st = float(s.get("start", 0)) if i else 0.0
            en = float(shots[i + 1]["start"]) if i + 1 < len(shots) else 1e9
            a = grid(st) - (int(PR.T_IN * FPS) + 2 if i and not plan.get("cuts_only") else 1)
            stage.update(range(max(0, a), min(dur, grid(en) + 2)))
    return v1, v3w, baked, stage


def picture_checks(slug, name, nvid, parts):
    import cv2
    f = FE.folder(slug)
    tl = RB.parse(f)
    prow = FX.part_offsets(slug, parts)
    nn = PR._nframes(nvid)
    ok(abs(nn - sum(r[3] for r in prow)) <= 1, f"{name}: the normal render has the parts' frames ({nn})")
    dur = tl["dur"]
    tr = tl["tracks"]
    v3 = tr[2]["clips"]
    moving = [c for c in v3 if not c["file"].endswith(".png")]
    v1h, v3w, baked, stage = layer_sets(slug, tl, parts)
    holes = {F for F in range(dur) if not v1h[F]}
    # OPAQUE: V3 hides V1 only where it has to - a baked moment (drawn with its footage), a hole in V1 (a card, a web card, footage
    # never found) or a template / card stage; anywhere else a whole V3 frame means the graphics page kept the footage
    stray = [F for F in range(dur) if v3w[F] and F not in baked and F not in holes and F not in stage]
    ok(not stray, f"{name}: OPAQUE - whole V3 frames only in the {len(baked)} baked frames, the {len(holes)} frames of V1 holes and the "
       f"template / card stages ({sum(v3w)} whole frames)" + (f": stray at {_runs_txt(stray)}" if stray else ""))
    thin = [F for F in sorted(baked) if not v3w[F]]
    ok(not thin, f"{name}: BAKED - every frame drawn with its footage ({len(baked)}: fades / pushes / whips into a shot ...) is a whole frame on "
       "V3 (where nothing covered a pixel - a whip's gap - the render's black, never V1 through a transparent piece)"
       + (f": not at {_runs_txt(thin)}" if thin else ""))
    uncovered = [F for F in range(dur) if not v1h[F] and not v3w[F]]
    ok(len(uncovered) <= 400, f"{name}: COVERAGE - {len(uncovered)} frames with neither V1 nor a whole V3 frame (checked against the render below)")
    # samples: every ~0.5 s, the first frames of graphics pieces, the light leaks, BOTH SIDES OF EVERY EDGE of V1 and V3 (the frame
    # before a clip / hole starts and its first frame; its last frame and the one after), every frame no layer covers
    want = set(range(3, dur - 1, 15))
    want |= {c["start"] + 1 for c in moving[::2]} | {c["start"] + (c["end"] - c["start"]) // 2 for c in tr[1]["clips"]}
    for c in tr[0]["clips"] + v3:
        want |= {c["start"] - 1, c["start"], c["end"] - 1, c["end"]}
    want |= set(uncovered)
    want = sorted(F for F in want if 1 <= F < dur - 1)
    nexp = sorted(glob.glob(os.path.join(PR.PROJ, slug, "out", "premiere", "*_premiere")))
    ntl = RB.parse(nexp[0]) if nexp else None
    whole, gfx, missing, offs, rows, uncov_bad = [], [], [], [], [], []
    same = 0
    unc = set(uncovered)
    CH = 24
    for i0 in range(0, len(want), CH):
        chunk = want[i0:i0 + CH]
        comp = composite(tl, set(chunk) | {F - 1 for F in chunk}, src_matrix=STUDIO_COLOURS)
        nidx = {F: normal_index(prow, F) for F in comp}
        ref = pick(nvid, {nidx[F] + d for F in chunk for d in (-1, 0, 1) if 0 <= nidx[F] + d < nn})
        cand = {}
        for F in chunk:
            img, al = comp[F]
            r = ref.get(nidx[F])
            if r is None:
                continue
            d = np.abs(img - r.astype(np.float32)).mean(axis=2)
            whole.append(float(d.mean()))
            m = al > 0.9
            if m.mean() > 0.002:
                gfx.append(float(d[m].mean()))
            # a block counts as wrong only when it differs from the render's frame AND from its neighbours (V1's footage can sit one
            # frame off where a render part starts between two frames of the plan's clock - the same in every Premiere export) -
            # wherever V3 is: transparent (a graphic left out), partly transparent (over the wrong footage / black) or whole
            blk = np.min([cv2.resize(np.abs(img - ref[nidx[F] + dd].astype(np.float32)).mean(axis=2), (16, 16), interpolation=cv2.INTER_AREA)
                          for dd in (-1, 0, 1) if nidx[F] + dd in ref], axis=0)
            bad = blk > 60
            if F in unc and bad.any():                             # no layer there: the render must be black (or show only V3 / V2)
                uncov_bad.append((F, int(bad.sum()), round(float(blk[bad].max()), 1), round(float(r.mean()), 1)))
            elif bad.any():
                cand[F] = (int(bad.sum()), round(float(blk[bad].max()), 1), bad)
            prev = comp.get(F - 1)
            if prev is not None and m.mean() > 0.01:
                mv = np.abs(img - prev[0]).mean(axis=2)[m].mean()
                if mv > 3.0:                                       # the graphic moves here: which render frame fits it best?
                    sc = {dd: float(np.abs(img - ref[nidx[F] + dd].astype(np.float32)).mean(axis=2)[m].mean())
                          for dd in (-1, 0, 1) if nidx[F] + dd in ref}
                    best = min(sc.values())                        # a tie (the render's neighbour frame shows the same) = 0
                    offs.append((F, 0 if sc.get(0, 1e9) <= best + max(0.5, 0.05 * best) else min(sc, key=sc.get), sc))
            rows.append((F, float(d.mean()), float(m.mean())))
        # a wrong block only counts when the normal Premiere export of the same video gets that block right: where both differ from
        # the render the same way, it is V1's camera / framing (premiere.py's approximation, the same code in both exports)
        if cand and ntl is not None:
            ncomp = composite(ntl, set(cand), src_matrix=STUDIO_COLOURS, v2_matrix=False)
            for F, (nb, mx, bad) in cand.items():
                r = ref[nidx[F]].astype(np.float32)
                fb = cv2.resize(np.abs(comp[F][0] - r).mean(axis=2), (16, 16), interpolation=cv2.INTER_AREA)
                nbk = cv2.resize(np.abs(ncomp[F][0] - r).mean(axis=2), (16, 16), interpolation=cv2.INTER_AREA)
                if (nbk[bad] > 0.6 * fb[bad]).all():
                    same += 1
                else:
                    missing.append((F, nb, mx))
            del ncomp
        else:
            missing += [(F, nb, mx) for F, (nb, mx, _) in cand.items()]
        del comp, ref
    gm = float(np.median(gfx)) if gfx else 0.0
    ok(gfx and gm < 6.0 and np.percentile(gfx, 90) < 12.0,
       f"{name}: GRAPHICS - where V3 is opaque the picture is the render's (difference median {gm:.2f}, p90 {np.percentile(gfx, 90):.2f} of 255, {len(gfx)} frames)")
    ok(not uncov_bad, f"{name}: COVERAGE - every frame with neither V1 nor a whole V3 frame is the render's ({len(uncovered)} frames: black in the "
       "render, or only the graphics / light leaks over black)" + (f": {uncov_bad[:5]} (frame, blocks, worst, render mean)" if uncov_bad else ""))
    ok(not missing, f"{name}: MISSING - no part of the frame differs a lot from the render, wherever V3 is transparent, partly transparent or "
       f"whole ({len(want)} frames, both sides of every V1 / V3 edge"
       + (f"; {same} with V1's framing off the same way in the normal Premiere export" if same else "") + ")" + (f": {missing[:5]}" if missing else ""))
    good = sum(1 for _, b, _ in offs if b == 0)
    ok(offs and good >= 0.9 * len(offs), f"{name}: OFFSET - on {good} of {len(offs)} moving moments the render's own frame fits best"
       + (f" (worst: {[o for o in offs if o[1] != 0][:3]})" if good < len(offs) else ""))
    wm = float(np.median(whole))
    ok(wm < 10.0 and np.percentile(whole, 95) < 25.0,
       f"{name}: WHOLE - frame difference median {wm:.2f}, p95 {np.percentile(whole, 95):.2f} of 255 (V1's camera is Premiere's own approximation)")
    # the sheet to look at: the worst frames, frames with graphics, the frame before + the first frame of the first V1 holes (a card
    # after a hard cut) and the middle of baked moments (a whip / push drawn with its footage)
    edge = []
    for F in sorted(holes):
        if F - 1 not in holes and len(edge) < 4:
            edge += [F - 1, F]
    runs, cuts1 = [], {c["start"] for c in tr[0]["clips"]}       # baked moments around a cut into a shot (a whip / push / fade):
    for F in sorted(baked):                                         # the 2nd and the middle two frames of each, up to 6 moments
        if runs and F == runs[-1][1] + 1:
            runs[-1][1] = F
        else:
            runs.append([F, F])
    trans = [r for r in runs if any(r[0] <= x <= r[1] + 1 for x in cuts1)] or runs
    mids = sorted({F for a, b in trans[::max(1, len(trans) // 6)][:6] for F in (a + 1, (a + b) // 2 - 1, (a + b) // 2) if a <= F <= b})
    worst = [F for F, _, _ in sorted(rows, key=lambda x: -x[1])[:3]]
    gfxf = [F for F, _, g in rows if g > 0.05]
    pickf = sorted(set(worst) | set(gfxf[::max(1, len(gfxf) // 4)][:4]) | {F for F in edge + mids if 1 <= F < dur - 1})
    comp = composite(tl, set(pickf), src_matrix=STUDIO_COLOURS)
    nidx = {F: normal_index(prow, F) for F in pickf}
    ref = pick(nvid, {nidx[F] for F in pickf if 0 <= nidx[F] < nn})
    strips = []
    sm = lambda x: cv2.resize(np.clip(x, 0, 255).astype(np.uint8), (640, 360), interpolation=cv2.INTER_AREA)
    for F in pickf:
        if nidx[F] not in ref:
            continue
        img = comp[F][0]
        r = ref[nidx[F]].astype(np.float32)
        row = np.concatenate([sm(r), sm(img), sm(np.abs(img - r) * 4)], axis=1)
        tag = "hole edge" if F in edge else "baked" if F in mids else ""
        cv2.putText(row, f"F{F} {tag}", (8, 26), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255, 255, 0), 2, cv2.LINE_AA)
        strips.append(row)
    if strips:
        p = os.path.join(TMP if os.environ.get("FX_SHEETS") is None else os.environ["FX_SHEETS"], f"sheet_{name}.jpg")
        os.makedirs(os.path.dirname(p), exist_ok=True)
        cv2.imwrite(p, cv2.cvtColor(np.concatenate(strips, axis=0), cv2.COLOR_RGB2BGR), [cv2.IMWRITE_JPEG_QUALITY, 85])
        SHEETS.append(p)
        print(f"     frame sheet (normal | fast composite | difference x4; hole edges + baked moments labelled): {p}")


def _runs_txt(fs):
    out = []
    for F in sorted(fs):
        if out and F == out[-1][1] + 1:
            out[-1][1] = F
        else:
            out.append([F, F])
    return ", ".join(f"{a}-{b}" if b > a else f"{a}" for a, b in out[:12]) + (" ..." if len(out) > 12 else "")


def colour_checks(slug, name, parts):
    """the shipped page plays its footage from true-colour copies (fastx.true_colour): every H.264 clip of hf/media/ the graphics page
    plays has one, with the same frames, whose BT.601 reading (the renderer's) is the clip's own BT.709 picture (Premiere's V1)"""
    for k in range(1, parts + 1):                  # the first part whose page plays footage
        hf = os.path.join(PR.PROJ, f"{slug}_p{k}", "hf")
        html = open(os.path.join(hf, "gfx.html"), encoding="utf-8").read()
        if re.search(r'<video\b[^>]*\ssrc="media/[^"]+\.mp4"', html):
            break
    t0 = time.time()
    new = FX.true_colour(hf, html)
    left = re.findall(r'<video\b[^>]*\ssrc="(media/[^"]+\.mp4)"', new)
    conv = sorted(set(re.findall(r'<video\b[^>]*\ssrc="media709/([^"]+\.mp4)"', new)))
    ok(conv and not left, f"{name}: the graphics page plays its {len(conv)} footage clips from true-colour copies ({time.time() - t0:.1f} s)")

    def dec(p, m):
        b = subprocess.run(["ffmpeg", "-v", "error", "-i", p, "-vf", f"scale=480:270:flags=area:in_color_matrix={m}:in_range=tv", "-f", "rawvideo",
                            "-pix_fmt", "rgb24", "-"], capture_output=True).stdout
        return np.frombuffer(b, np.uint8).reshape(-1, 270, 480, 3).astype(np.float32)
    rows = []
    for f in conv[:4]:
        o709, o601 = dec(os.path.join(hf, "media", f), "bt709"), dec(os.path.join(hf, "media", f), "bt601")
        c601 = dec(os.path.join(hf, "media709", f), "bt601")
        rows.append((f, len(o709), len(c601), float(np.abs(c601 - o709).mean()) if len(c601) == len(o709) else 99.0,
                     float(np.abs(o601 - o709).mean())))
    ok(rows and all(a == b and d < 1.5 for _, a, b, d, _ in rows),
       f"{name}: TRUE COLOUR - each copy has the clip's frames and, read the renderer's way, the clip's own colours (difference "
       f"{max(r[3] for r in rows):.2f} of 255; the renderer's reading of the clip itself: {max(r[4] for r in rows):.2f})")


def sound_checks(slug, name, sd, parts):
    from studio import sounddesign as S
    master = os.path.join(PR.PROJ, slug, "sound", "fast_master.wav")
    ok(os.path.isfile(master) and (PR.probe(master) or {}).get("v") is None and (PR.probe(master) or {}).get("a"),
       f"{name}: the fast master is sound only ({os.path.basename(master)})")
    lf, ln = S._lufs(master), S._lufs(sd)
    ok(lf is not None and ln is not None and abs(lf - ln) <= 0.5, f"{name}: SOUND - fast master {lf:.2f} LUFS vs the normal sound pass {ln:.2f} LUFS (<= 0.5 LU)")
    prow = FX.part_offsets(slug, parts)
    a, b = S._decode(master, 16000), S._decode(sd, 16000)
    # a render in parts runs late (each part rounded up to whole frames: its voice-over drifts, while the sound pass places its cues,
    # music and ducking on the plan clock - in the normal master the effects sit up to that much off the late voice); the fast master
    # keeps the plan clock for everything. So: the masters window by window where the normal render is on time (late <= 1 frame), and
    # the stems everywhere - effects and music on the plan clock in both, the voice where it really is in the render
    rms = lambda x: float(np.sqrt(np.mean(x ** 2))) if len(x) else 0.0
    db = lambda x, y: abs(20 * np.log10(max(1e-9, rms(x)) / max(1e-9, rms(y))))
    nst = os.path.join(TMP, f"{name}_normal_stems")
    # where the voice really is in the normal render: with its picture, late by the parts' whole-frame rounding (before join_parts its
    # audio also drifted at every part join: each part's AAC priming) - measured block by block (2 s, envelope cross-correlation,
    # +-0.8 s) on the two voice stems
    fv, nv = S.SD(slug, "stem_voice.wav"), os.path.join(nst, "stem_voice.wav")
    lags = []
    if os.path.isfile(fv) and os.path.isfile(nv):
        ev = lambda x: np.abs(x[:len(x) // 16 * 16]).reshape(-1, 16).mean(axis=1)      # 1 ms envelope
        ea, eb = ev(S._decode(fv, 16000)), ev(S._decode(nv, 16000))
        for b0 in range(0, len(ea) - 2000, 2000):
            u = ea[b0:b0 + 2000]
            if u.max() < 0.01:
                continue
            u = u - u.mean()
            best, bl = None, 0
            for L in range(-800, 801, 2):
                if b0 + L < 0 or b0 + L + 2000 > len(eb):
                    continue
                v = eb[b0 + L:b0 + L + 2000]
                c = float(np.dot(u, v - v.mean()))
                if best is None or c > best:
                    best, bl = c, L
            lags.append((b0 / 1000 + 1.0, bl / 1000))
    lag_at = (lambda t: float(np.interp(t, [a for a, _ in lags], [b for _, b in lags]))) if lags else (lambda t: 0.0)
    lat_at = lambda t: normal_index(prow, int(t * 30)) - int(t * 30)

    def windows(x, y, shift=lambda t: 0.0, when=lambda t: True, floor=0.01):
        out, t = [], 0.2
        while t < min(len(x), len(y)) / 16000 - 0.5:
            if when(t):
                u = x[int(t * 16000):int((t + 0.4) * 16000)]
                tn = t + shift(t)
                v = y[int(tn * 16000):int((tn + 0.4) * 16000)]
                if len(u) == len(v) and rms(u) > floor:
                    out.append(db(u, v))
            t += 0.4
        return out
    late = max(lat_at(t / 10) for t in range(0, int(len(a) / 1600)))
    drift = max([abs(x) for _, x in lags] or [0.0])
    # "on time" = within 20 ms. The joined render's sound follows its picture now (render_parts.join_parts: no AAC priming drift), so
    # its voice is late by the picture's whole-frame rounding only: 0 ms in part 1, then 30-44 ms - and a 0.4 s window over a word's
    # onset 30-44 ms off differs by up to 6 dB (measured on lfmulti). The old 45 ms limit only ever let in part 1 (then ~21 ms late)
    diffs = windows(a, b, when=lambda t: abs(lag_at(t)) <= 0.02 and abs(lag_at(t + 0.4)) <= 0.02)
    md = float(np.median(diffs)) if diffs else 99
    ok(len(diffs) >= 3 and md < 0.5 and np.percentile(diffs, 90) < 1.5,
       f"{name}: SOUND - window by window the same master where the normal render's voice is on time (|difference| median {md:.2f} dB, "
       f"p90 {np.percentile(diffs, 90) if diffs else 99:.2f} dB, {len(diffs)} windows"
       + (f"; its picture runs up to {late} frames late, its voice up to {drift * 1000:.0f} ms)" if late > 1 or drift > 0.045 else ")"))
    rows = []
    for stem in ("voice", "fx", "music"):
        fp, np_ = S.SD(slug, f"stem_{stem}.wav"), os.path.join(nst, f"stem_{stem}.wav")
        if not (os.path.isfile(fp) and os.path.isfile(np_)):
            continue
        x, y = S._decode(fp, 16000), S._decode(np_, 16000)
        d = windows(x, y, shift=lag_at if stem == "voice" else (lambda t: 0.0), floor=0.003)
        rows.append((stem, len(d), float(np.median(d)) if d else 99, float(np.percentile(d, 90)) if d else 99))
    ok(rows and any(r[0] == "voice" for r in rows) and all(n >= 5 and m < 0.3 and p < 1.0 for _, n, m, p in rows),
       f"{name}: SOUND - every stem the same as the normal sound pass's, window by window (" + ", ".join(
           f"{s} median {m:.2f} dB / p90 {p:.2f} dB, {n} windows" for s, n, m, p in rows)
       + ("; the voice where the render has it)" if drift > 0.045 else ")"))
    # the voice-over sits exactly on the plan clock in the master (envelope cross-correlation with the voice file, 1 ms steps)
    wd = _j(os.path.join(PR.PROJ, slug, "words.json")) or {}
    v = S._decode(wd["audio"] if os.path.isabs(wd["audio"]) else os.path.join(ROOT, wd["audio"]), 16000)
    env = lambda x: np.abs(x[:len(x) // 16 * 16]).reshape(-1, 16).mean(axis=1)
    n = min(len(a), len(v), 16000 * 40) // 16
    ea, ev = env(a)[:n], env(v)[:n]
    ea, ev = ea - ea.mean(), ev - ev.mean()
    lags = range(-200, 201)
    cc = [float(np.dot(ea[max(0, L):n + min(0, L)], ev[max(0, -L):n - max(0, L)])) for L in lags]
    lag = list(lags)[int(np.argmax(cc))]
    ok(abs(lag) <= 10, f"{name}: SOUND - the voice-over lies on the plan clock in the master (offset {lag} ms)")


# ------------------------------------------------------------------ no render needed
def unit_checks():
    print("== units", flush=True)
    # CapCut's magnetic main track: V1's holes filled with a black still so every clip keeps its time (fastexport.gap_fill)
    gslug = "_fxst_gapunit"
    os.makedirs(os.path.join(PR.PROJ, gslug), exist_ok=True)
    MADE.append(gslug)
    cl = [PR.vclip("a.mp4", 0.5, 2.0, 0.0), PR.vclip("b.mp4", 2.0, 3.0, 0.0), PR.vclip("c.mp4", 3.01, 4.0, 0.0), PR.vclip("d.mp4", 6.0, 8.0, 0.0)]
    g = FE.gap_fill(gslug, cl, 10.0)
    span = [(round(c["t0"], 3), round(c["t1"], 3), c["name"] == FE.GAP_NAME) for c in g]
    ok(span == [(0.0, 0.5, True), (0.5, 2.0, False), (2.0, 3.0, False), (3.01, 4.0, False), (4.0, 6.0, True), (6.0, 8.0, False), (8.0, 10.0, True)]
       and all(c.get("still") for c in g if c["name"] == FE.GAP_NAME) and os.path.isfile(g[0]["src"]),
       "CapCut V1: every hole of half a frame or more gets a black still (start, middle, end), a 0.3-frame seam does not")
    r = FX.footage_rules("<style>.media{position:absolute}.burn{mix-blend-mode:screen}.hl{mix-blend-mode:multiply}"
                         ".glass{background:rgba(0,0,0,.5);backdrop-filter:blur(20px)}.lt .tx{background:rgba(8,14,26,.82);backdrop-filter:blur(6px)}"
                         ".clip.media{filter:sepia(.4)}.card video{filter:blur(3px)}</style>")
    ok(r["blend"] == {"hl"} and r["backdrop"] == {"glass"} and r["grade"] and ".card" not in r["grade"][0] and not r["moving"],
       "page rules: a blend mode / a see-through frosted panel need the footage; a light leak's screen goes to V2; a nearly solid label "
       "is left alone; a grade on the footage is found, a video inside a template is not")
    ok(FX.footage_rules("<style>.x{animation:spin 1s}</style>")["moving"] and FX.footage_rules("<svg><animate/></svg>")["moving"],
       "page rules: CSS animations / SVG animations = no still stretches on that page")
    calls = FX._tl_calls('tl.from("#a .b",{y:5,duration:0.4,stagger:0.1},2.0);tl.fromTo("#c",{x:0},{x:5,duration:1,repeat:2},3);'
                         'tl.set("#d",{opacity:0},4.5);(function(){const o={v:0};tl.to(o,{v:9,duration:0.9,onUpdate:function(){}},5);})();'
                         'tl.to("#e",{x:1,duration:1,repeat:-1},6);tl.to("#f",{x:1,duration:q},7);')
    ok(calls[0][2:4] == (2.0, 2.4 + 4.0) and calls[1][2:4] == (3.0, 6.0) and calls[2][2:4] == (4.5, 4.5) and calls[3][1] is None
       and calls[3][2:4] == (5.0, 5.9) and calls[4][3] > 1e6 and not calls[5][4],
       "timeline calls: stagger (up to 4 s more), repeats, a set, a JS count-up, an endless repeat, an unreadable duration")
    from studio import diagram as DG_                   # (RI3 SC4: the scenes' own count-up, with a suffix that looks like a call)

    class _D:
        def __init__(self):
            self.js = []

        def q(self, s):
            return "#r " + s

    def _cu(suf):
        d_ = _D()
        DG_._count_js(d_, ".s", ("$", 45000, 0, True, suf), 2.0, 1.05)
        return "".join(d_.js)
    c1_, c2_ = FX._tl_calls(_cu(" fans")), FX._tl_calls(_cu("tl.to("))
    ok(c1_ == c2_ and len(c1_) == 1 and c1_[0][2:5] == (2.0, 3.05, True) and len(FX._masked(_cu("tl.to("))) == len(_cu("tl.to("))
       and not FX._tl_calls('tl.to("#x",{x:1,duration:1,delay:q},2);')[0][4]
       and FX._tl_calls('tl.to("#x",{x:1,duration:1,delay:0.5},2);')[0][2:5] == (2.5, 3.5, True)
       and FX._tl_calls("tl.to('#y',{x:1,duration:1},3);")[0][2:5] == (3.0, 4.0, True),
       "(RI3 SC4) timeline calls: a text inside a string that only looks like a call (a count-up's suffix 'tl.to(') is none - the "
       "call list the same as with a plain suffix; an unreadable delay is unreadable; a readable one moves the start")
    h1_ = FX._tl_calls('var r=/"/g; tl.to(\'#a\',{x:1,duration:1},2); var q="x";')
    h2_ = FX._tl_calls('// use ` here\ntl.to("#b",{x:1,duration:1},2);var t=`x`;')
    ok(len(h1_) == 1 and not h1_[0][4] and len(h2_) == 1 and not h2_[0][4]
       and FX._tl_calls('tl.to("#x",{x:1,duration:1,delay:false},2);')[0][2:5] == (2.0, 3.0, True),
       "(RI3 SC4d) a real call the string mask hid (a quote in a JS regex, a backtick in a comment) is UNREADABLE - the whole part "
       "captured, never a tween silently missed; delay false is none")
    ok(FX.media_frame(0.3, 2.95, 89) == 9 and FX.media_frame(0.3, 2.95, 100) == 20 and FX.media_frame(0.0, 3.0, 90) == 0
       and FX.media_frame(1.0, 6.59, 198) == 30 + 0 and all(FX.media_frame(float(FX.ms_attr(f)), 0.0, 0) == f for f in range(0, 3000))
       and FX.media_frame(0.166667, 0.0, 0) == 6,
       "media frames: the source frame HyperFrames shows (extracted from the media start, floor); every media start the page gets is "
       "written a hair before its frame (5/30 written as 0.166667 started on frame 6)")
    ok(FX.first_frame(2.95) == 89 and FX.first_frame(3.0) == 90 and FX.first_frame(0) == 0 and FX.nframes(45.39) == 1362,
       "frames: an element shows from the first frame at or after its start; a 45.39 s page = 1362 frames")
    # the JS reel map = Python's, frame for frame (node runs the page's own function)
    segs = [{"kind": "run", "f0": 0, "f1": 20, "r": 0, "n": 20}, {"kind": "hold", "f0": 20, "f1": 80, "r": 20, "n": 2},
            {"kind": "run", "f0": 80, "f1": 95, "r": 22, "n": 15}, {"kind": "hold", "f0": 95, "f1": 130, "r": 37, "n": 2},
            {"kind": "run", "f0": 130, "f1": 140, "r": 39, "n": 10}]
    reel = []
    for s in segs:
        reel += [s["f0"], s["f1"] - 1] if s["kind"] == "hold" else list(range(s["f0"], s["f1"]))
    html = ('<html><body><div id="root" data-composition-id="main" data-start="0" data-duration="4.667"></div><script>const tl={totalTime(){}};'
            'window.__timelines["main"] = tl;</script></body></html>')
    hf = os.path.join(TMP, "unit", "hf")
    os.makedirs(hf, exist_ok=True)
    open(os.path.join(hf, "index.html"), "w").write(html)
    part = FX.PartInfo.__new__(FX.PartInfo)
    part.k, part.hf, part.nf = 1, hf, 140
    A = {"html": html, "reel": reel, "segs": segs, "holds": [(20, 80), (95, 130)], "identity": False, "why_identity": None, "bwins": [],
         "foot": [], "burns": [], "audio": [], "v2burns": [], "blend": []}
    FX.write_gfx(part, A)
    js = re.search(r"const __M=.*?return \(s\[1\]\+k\)/30;\}", open(os.path.join(hf, "gfx.html"), encoding="utf-8").read()).group(0)
    node = subprocess.run(["node", "-e", js + ";console.log(JSON.stringify(Array.from({length:%d},(_,n)=>Math.round(__map(n/30+(n%%3?0.001:0))*30))))" % len(reel)],
                          capture_output=True, text=True)
    got = json.loads(node.stdout or "[]")
    ok(got == reel, f"the page's reel map (JavaScript) = the Python map on all {len(reel)} reel frames (runs + 2 frames per still stretch)")
    # what lies above what: the page draws later elements on top. A light leak after a card (it flashes OVER the card) cannot go to
    # V2 (under the graphics track): those frames are drawn with their footage; a leak with only footage under it goes to V2
    d2 = os.path.join(TMP, "unit2")
    os.makedirs(os.path.join(d2, "hf"), exist_ok=True)
    open(os.path.join(d2, "hf", "index.html"), "w", encoding="utf-8").write(
        '<html><head><style>.burn{mix-blend-mode:screen}</style></head><body>\n'
        '<div id="root" data-composition-id="main" data-start="0" data-duration="4.400">\n'
        '<video id="s1" class="clip media" data-start="0" data-duration="2.000" data-media-start="0.3" src="media/s1.mp4"></video>\n'
        '<div id="s2" class="clip card" data-start="2.000" data-duration="2.400"></div>\n'
        '<video id="bn2" class="clip burn" data-start="1.800" data-duration="0.600" src="fx/b.mp4"></video>\n'
        '<video id="bn1" class="clip burn" data-start="0.500" data-duration="0.320" src="fx/b.mp4"></video>\n'
        '<div id="ov1" class="clip ovl" data-start="0.400" data-duration="1.000"></div>\n'
        '</div><script>const tl = gsap.timeline({ paused: true });window.__timelines["main"] = tl;</script></body></html>')
    json.dump({"duration": 4.0}, open(os.path.join(d2, "words.json"), "w"))
    json.dump({"shots": [{"id": 1, "start": 0}, {"id": 2, "start": 2.0}]}, open(os.path.join(d2, "plan.json"), "w"))
    p2 = FX.PartInfo.__new__(FX.PartInfo)
    p2.slug, p2.k, p2.dir, p2.hf, p2.dur, p2.nf, p2.plan = "unit2", 1, d2, os.path.join(d2, "hf"), 4.4, 132, _j(os.path.join(d2, "plan.json"))
    A2 = FX.analyse(p2)
    inb = lambda f: any(a <= f < b for a, b in A2["bwins"])
    v2b = {b["id"]: b for b in A2["v2burns"]}
    ok(sorted(v2b) == ["bn1", "bn2"] and v2b["bn2"]["f0"] == FX.first_frame(1.8) and inb(v2b["bn2"]["f1"])
       and all(inb(f) for f in range(FX.first_frame(2.0), FX.first_frame(2.4))) and not any(inb(f) for f in range(FX.first_frame(0.5), FX.first_frame(0.82))),
       "layers: a light leak over the footage goes to V2; from the moment it flashes over a card it is drawn with its footage (on V2 the "
       "card would hide it)")
    # V1 on the page's grid: a cut at 331.2 frames shows on frame 332 (the page's first frame at or after it - the clip before
    # keeps frame 331, no frame in between); a later part starts on its own first frame
    g = FE.page_grid("x", [(1, 0.0, 0, 600), (2, 20.0, 600, 400)])
    ok(g(331.2 / 30) == 332 and g(330.9 / 30) == 331 and g(11.0) == 330 and g(20.0) == 600 and g(27.94) == 839
       and g(1e9) == 1000, "V1's cuts on the pages' frame grid (ceil inside a part, the part's own first frame at a part start)")
    ok(FX.page_bg("<style>html,body{width:1px;background:#000}body{color:#fff}</style>") == (0, 0, 0)
       and FX.page_bg("<style>html,body{background:#0B0C0D}</style>") == (0x0D, 0x0C, 0x0B), "the page's own background colour (BGR)")
    os.environ["YTA_FAST_TRUE_COLOUR"] = "0"
    try:
        FX.write_gfx(p2, A2)
    finally:
        os.environ.pop("YTA_FAST_TRUE_COLOUR", None)
    g2 = open(os.path.join(d2, "hf", "gfx.html"), encoding="utf-8").read()
    tg = re.search(r'<video id="bn2__0"[^>]*>', g2)
    want = FX.media_frame(0.0, 1.8, v2b["bn2"]["f1"])             # the copy takes over where its V2 piece ends (frame 5 of the leak)
    ok(tg and FX._attr(tg.group(0), "data-media-start") is not None and not re.search(r"</\w+\s+data-", g2)
       and FX.media_frame(float(FX._attr(tg.group(0), "data-media-start")), 0.0, 0) == want == 5,
       f"layers: the copy of a light leak in a drawn moment starts on its own frame {want} (data-media-start in the opening tag, never "
       "in a closing tag)")
    textfx_checks()
    held_checks()


def textfx_checks():
    """(RI3 R2f-1) Text FX on a page that registers its timeline at once (hf_build): the presets + the font hook ride in a
    <script data-lib> Fast export never reads; each preset call is queued (it runs on the page's own tl once the fonts loaded - never
    on the registered value, which gfx.html makes the reel map R) and a literal marker tween over its IN keeps those frames captured"""
    from studio import textfx as TF
    if not ok(all(callable(getattr(TF, n, None)) for n in ("marker_js", "queue_js", "page_lib"))
              and isinstance(getattr(TF, "PAGE_HOOK", None), str), "(RI3 R2f-1) textfx's page hook API"):
        return
    reg = 'window.__timelines["main"] = tl;'
    mk = [(k, s, round(a, 6), round(b, 6), r) for k, s, a, b, r in FX._tl_calls(TF.marker_js(1.0, 0.967))]
    ok(mk == [("fromTo", None, 1.0, 1.967, True)] and abs(TF.MARK_PAD - 2 / 30) < 1e-12
       and [c[4] for c in FX._tl_calls("tl.fromTo({a:0},{a:1,duration:0.967},1.000);")] == [False],
       "(RI3 R2f-1) the Text FX marker: one readable tween from 1.0 to 1.967 s; the 3-argument tl.fromTo({a:0},{a:1,duration:D},T) is "
       "unreadable (GSAP and Fast export take T as the toVars: the whole part captured) - hence the 4-argument form")
    q = TF.queue_js("t1x", "ks34", 1.0, 2.0, {})
    ok(FX._tl_calls(q) == [] and FX._tl_calls(TF.PAGE_HOOK) == [] and "function(tl)" not in q
       and TF.call_js("t1x", "ks34", 1.0, 2.0, {}) in q and "<" not in TF.PAGE_HOOK and reg not in TF.PAGE_HOOK,
       "(RI3 R2f-1) a queued Text FX call and the font hook hold no timeline call Fast export reads; the queued function takes no "
       "argument (a closure over the page's own tl)")
    lib = TF.page_lib(["ks34"])

    def refused(hook):
        was = TF.PAGE_HOOK
        TF.PAGE_HOOK = hook
        try:
            TF.page_lib(["ks34"])
            return False
        except ValueError:
            return True
        finally:
            TF.PAGE_HOOK = was
    ok("function ks_34" in lib and lib.count("function ksfxPlay") == 1 and lib.count("function ksfxReady") == 1
       and lib.endswith(TF.PAGE_HOOK) and "</script" not in lib.lower() and reg not in lib and TF.page_lib([]) == ""
       and refused(TF.PAGE_HOOK + "/* </script> */") and refused(TF.PAGE_HOOK + reg) and not refused(TF.PAGE_HOOK),
       "(RI3 R2f-1) the Text FX page library: the preset, the runtime once, the hook last; a script end or the registration line in "
       "it is refused; no ids = no library")
    # a hand page shaped like hf_build's: a title's markup in a timed clip, the library in a <script data-lib> before the bare script
    d3 = os.path.join(TMP, "unit3")
    os.makedirs(os.path.join(d3, "hf"), exist_ok=True)
    dlib = "<script data-lib>\n" + lib + "\n</script>"
    title = TF.split_html("THE PRICE|DROP", eid="t1x")
    mark = TF.marker_js(1.0, 0.967)

    def part(js):
        open(os.path.join(d3, "hf", "index.html"), "w", encoding="utf-8").write(
            "<html><head><style>" + TF.css() + "</style></head><body>\n"
            '<div id="root" data-composition-id="main" data-start="0" data-duration="6.400">\n'
            '<div id="t1" class="clip ttl" data-start="0.500" data-duration="5.000">' + title + "</div>\n</div>\n" + dlib
            + "\n<script>\nwindow.__timelines = window.__timelines || {};\nconst tl = gsap.timeline({ paused: true });\n"
            'tl.fromTo("#t1",{opacity:0},{opacity:1,duration:0.3},0.5);\n' + js + "\n" + reg + "\n</script>\n</body></html>")
        p = FX.PartInfo.__new__(FX.PartInfo)
        p.slug, p.k, p.dir, p.hf, p.dur, p.nf, p.plan = "unit3", 1, d3, os.path.join(d3, "hf"), 6.4, FX.nframes(6.4), {"shots": []}
        return p
    p3 = part(q + mark)
    A3 = FX.analyse(p3)
    bare = FX._tl_calls("\n".join(re.findall(r"<script>(.*?)</script>", A3["html"], re.S)))
    f0, f1 = FX.first_frame(1.0), FX.first_frame(1.967)
    in_run = lambda A, f: any(s["kind"] == "run" and s["f0"] <= f < s["f1"] for s in A["segs"])
    in_hold = lambda A, f: any(h0 <= f < h1 for h0, h1 in A["holds"])
    ok(len(bare) == 2 and all(c[4] for c in bare) and not all(c[4] for c in FX._tl_calls(lib)) and A3["holds"]
       and A3["why_identity"] is None and not A3["identity"] and all(in_run(A3, f) and not in_hold(A3, f) for f in range(f0, f1)),
       "(RI3 R2f-1) a Text FX page in Fast export's analysis: every timeline call it reads is readable (the data-lib's own calls, "
       f"unreadable, are never read), still stretches held, no identity; the marker's frames {f0}-{f1 - 1} captured in a run")
    os.environ["YTA_FAST_TRUE_COLOUR"] = "0"
    try:
        FX.write_gfx(p3, A3)
    finally:
        os.environ.pop("YTA_FAST_TRUE_COLOUR", None)
    g3 = open(os.path.join(d3, "hf", "gfx.html"), encoding="utf-8").read()
    ok(g3.count(dlib) == 1 and g3.count('window.__timelines["main"] = R;') == 1 and reg not in g3 and q in g3 and mark in g3,
       "(RI3 R2f-1) gfx.html of a Text FX page: the data-lib byte for byte, the registration swapped for the reel map R exactly once "
       "(the hook holds R until the fonts loaded and the queued calls ran on tl), the queued call and the marker kept")
    A4 = FX.analyse(part(q))
    ok(all(in_hold(A4, f) for f in range(f0, f1)),
       "(RI3 R2f-1) the same page without its marker holds those frames as one still (the half-built title frozen in the export): "
       "the marker is what keeps them captured")


def held_checks():
    """(2026-11-23) a shot with no footage holds the picture next to it (hf_build._no_empty_cards): the page's element runs on over it
    (a holder) or plays the shot after's picture from its own cut (a shot with no file) - V1 plays that page picture over the whole
    stretch (fastexport.held_pieces / with_held): never a black hole where a card used to be drawn"""
    hs = "_fxst_holdunit"
    MADE.append(hs)
    remove_project(hs)
    vid = lambda sid, a, d, src=None: (f'<video id="s{sid}" class="clip media" data-start="{a:.3f}" data-duration="{d:.3f}" data-track-index="0" '
                                       f'data-media-start="0.3" data-volume="0" muted playsinline src="{src or f"media/s{sid}.mp4"}"></video>')
    yt = lambda sid: {"platform": "youtube", "kind": "video", "file": f"media/shot_{sid}.mp4", "from": 0, "to": 8}
    none = {"platform": "none", "kind": "card", "file": None}

    def part(k, shots, reg, els, dur):
        pd = os.path.join(PR.PROJ, f"{hs}_p{k}")
        os.makedirs(os.path.join(pd, "hf", "media"), exist_ok=True)
        json.dump({"shots": shots}, open(os.path.join(pd, "plan.json"), "w"))
        json.dump(reg, open(os.path.join(pd, "sources.json"), "w"))
        json.dump({"duration": dur, "words": []}, open(os.path.join(pd, "words.json"), "w"))
        open(os.path.join(pd, "hf", "index.html"), "w", encoding="utf-8").write(
            f'<html><body><div id="root" data-composition-id="main" data-start="0" data-duration="{dur + 0.4:.3f}">\n' + "\n".join(els)
            + "\n</div></body></html>")
        for m in re.finditer(r'src="(media/[^"]+)"', "\n".join(els)):
            open(os.path.join(pd, "hf", *m.group(1).split("/")), "wb").write(b"x")
        return pd
    os.makedirs(os.path.join(PR.PROJ, hs), exist_ok=True)
    json.dump({"parts": 2}, open(os.path.join(PR.PROJ, hs, "parts.json"), "w"))
    p1 = part(1, [{"id": 1, "start": 0.0}, {"id": 2, "start": 4.0}, {"id": 3, "start": 8.0}, {"id": 4, "start": 12.0}],
              {"1": yt(1), "2": yt(2), "3": none, "4": yt(4)},
              [vid(1, 0.0, 4.0), vid(2, 3.58, 8.42), vid(4, 11.58, 4.42)], 16.0)          # shot 2's clip runs on over shot 3 (no file)
    p2 = part(2, [{"id": 5, "start": 0.0}, {"id": 6, "start": 4.0}], {"5": none, "6": yt(6)},
              [vid(5, 0.0, 8.4)], 8.0)                                                     # shot 5 (no file) plays shot 6's picture
    offs = [(1, 0.0, 0, 492), (2, 16.0, 480, 252)]
    clean = [PR.vclip(os.path.join(p1, "hf", "media", "s1.mp4"), 0.0, 4.0, 0.3, "shot 1"),
             PR.vclip(os.path.join(p1, "hf", "media", "s2.mp4"), 4.0, 8.0, 0.7, "shot 2", cam=[(0, 1.04)]),
             PR.vclip(os.path.join(p1, "hf", "media", "s4.mp4"), 12.0, 16.0, 0.72, "shot 4"),
             PR.vclip(os.path.join(PR.PROJ, hs, "media", "shot_6.mp4"), 20.0, 24.0, 0.3, "shot 6 (the raw clip)")]
    pcs = FE.held_pieces(hs, offs)
    v1 = sorted(FE.with_held(clean, pcs), key=lambda c: c["t0"])
    span = [(round(c["t0"], 3), round(c["t1"], 3), os.path.basename(c["src"]), round(c["a"], 3)) for c in v1]
    cover = lambda a, b: any(c["t0"] <= a + 1e-6 and c["t1"] >= b - 1e-6 for c in v1)
    ok(span == [(0.0, 4.0, "s1.mp4", 0.3), (4.0, 12.0, "s2.mp4", FX.media_frame(0.3, 3.58, 120) / FX.FPS), (12.0, 16.0, "s4.mp4", 0.72),
                (16.0, 24.4, "s5.mp4", 0.3)]
       and cover(8.0, 12.0) and cover(16.0, 20.0) and cover(20.0, 24.0),
       f"Fast export V1 follows the holds: no hole over shots 3, 5 and 6 - the page's own s2.mp4 runs on over shot 3 (from shot 2's cut, "
       f"at the frame the page shows), s5.mp4 plays shot 6's picture from shot 5's cut ({span})")
    ok(next(c for c in v1 if os.path.basename(c["src"]) == "s2.mp4").get("cam") == [(0, 1.04)],
       "  ...the holder's own camera goes with its picture")
    part(3, [{"id": 7, "start": 0.0}, {"id": 8, "start": 3.0}], {"7": {"platform": "wikimedia", "kind": "image", "file": "media/shot_7.jpg"},
                                                                 "8": none},
         ['<img id="s7" class="clip media" data-start="0.000" data-duration="6.400" data-track-index="0" src="media/s7.jpg" />'], 6.0)
    pc3 = FE.held_pieces(hs, [(3, 0.0, 0, 192)])
    ok(len(pc3) == 1 and pc3[0].get("still") and os.path.basename(pc3[0]["src"]) == "s7.jpg" and abs(pc3[0]["t1"] - 6.4) < 1e-6,
       f"a photo holder: a still on V1 over its whole stretch ({[(c['t0'], c['t1'], c.get('still')) for c in pc3]})")
    part(4, [{"id": 9, "start": 0.0}, {"id": 10, "start": 4.0}], {"9": yt(9), "10": yt(10)},
         [vid(9, 0.0, 4.0), vid(10, 3.58, 4.82)], 8.0)
    plain = [PR.vclip("a.mp4", 0.0, 4.0, 0.3), PR.vclip("b.mp4", 4.0, 8.4, 0.72)]
    pc4 = FE.held_pieces(hs, [(4, 0.0, 0, 252)])
    ok(pc4 == [] and FE.with_held(plain, pc4) is plain, "a page with no hold: no piece, V1 untouched (the same list)")


def byte_check():
    """render_parts' build half is the code before Fast export, byte for byte"""
    print("== render_parts unchanged", flush=True)
    src = "_ppfix_lfmulti" if os.path.isdir(os.path.join(PR.PROJ, "_ppfix_lfmulti")) else next((s for s in SRC if os.path.isdir(os.path.join(PR.PROJ, s))), None)
    if not src:
        print("  (no test project on this computer - skipped)"); return
    old_src = subprocess.run(["git", "show", "bbf09ca:studio/render_parts.py"], cwd=ROOT, capture_output=True, text=True, encoding="utf-8").stdout
    if not old_src:
        print("  (the old render_parts is not in this repository's history - skipped)"); return
    spec = importlib.util.spec_from_loader("old_render_parts", loader=None)
    old = importlib.util.module_from_spec(spec)
    old.__file__ = os.path.join(ROOT, "studio", "render_parts.py")
    exec(compile(old_src, "old_render_parts.py", "exec"), old.__dict__)
    from studio import render_parts as RP
    old_def = lambda fn: "".join(re.findall(r"(?ms)^def " + fn + r"\(.*?(?=^\S)", old_src.replace("\r\n", "\n"))).strip()
    # (_gpu_flag and _render left this list on 2026-11-11 on purpose: --gpu for AMD AMF / Intel Quick Sync too - HyperFrames picks the
    # card itself -, and a failed --gpu part is rendered again on the processor only when its log shows the card's encoder failing)
    same = [fn for fn in ("qc", "_refresh_parts", "auto_jobs", "_workers", "_watch", "_part_pct", "_ram_gb", "_log")
            if inspect.getsource(getattr(RP, fn)).strip() == old_def(fn)]
    ok(len(same) == 8, f"render_parts: its join, QC, sizing and --only code is the same code as before ({len(same)} of 8 functions)")
    run_new, run_old = inspect.getsource(RP._run), old_def("run")                # run() = the render lock around _run()
    tail = lambda s: s[s.index("    failed, done, stop"):]
    join_old = 'subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", final], check=True)'
    ok("join_parts(lst, final)" in run_new and tail(run_new).replace("join_parts(lst, final)", join_old).strip() == tail(run_old).strip(),
       "render_parts.run renders, joins and checks exactly as before (everything after the build; the join = join_parts: the picture "
       "copied as before, the sound sample-accurate - no drift at the part joins)")
    parts = (_j(os.path.join(PR.PROJ, src, "parts.json")) or {}).get("parts") or 1

    def snap(slug):
        out = {}
        for k in range(1, parts + 1):
            d = os.path.join(PR.PROJ, f"{slug}_p{k}")
            for dp, dn, fs in os.walk(d):
                if os.path.basename(dp) == "media" and os.path.normcase(dp) == os.path.normcase(os.path.join(d, "media")):
                    dn[:] = []; continue
                for f in fs:
                    p = os.path.join(dp, f)
                    out[os.path.relpath(p, d)] = hashlib.sha1(open(p, "rb").read()).hexdigest()
        return out
    shots = {}
    for label, mod in (("old", old), ("new", RP)):
        slug = "_fxst_bytes"
        copy_project(src, slug)
        stub = lambda s, k, workers=None: (k, False, 0.0)
        keep = mod._render
        mod._render = stub
        try:
            with contextlib.redirect_stdout(io.StringIO()):
                mod.run(slug, parts=parts, jobs=1, doctor=False)
        finally:
            mod._render = keep
        shots[label] = snap(slug)
        remove_project(slug)
    ok(shots["old"] and shots["old"] == shots["new"], f"render_parts builds the same {len(shots['new'])} files in its {parts} part folders "
       "as before Fast export (pages, plans, words, voice slices, normalised clips: byte for byte)")


def refusal_checks():
    print("== refusals", flush=True)
    src = next((s for s in SRC if os.path.isdir(os.path.join(PR.PROJ, s))), None)
    ok(not FE.readiness("_no_such_project_")[0] and "no project" in FE.readiness("_no_such_project_")[1][0], "an unknown project is refused")
    if not src:
        print("  (no test project on this computer - the other refusals skipped)"); return
    slug = "_fxst_refuse"
    copy_project(src, slug)
    from studio import sounddesign as S
    with contextlib.redirect_stdout(io.StringIO()):
        S.auto(slug, None, apply_=False)
    okk, why, facts = FE.readiness(slug)
    ok(okk and facts["estimate"]["fast_min"] > 0 and facts["estimate"]["normal_min"] > 0 and 0 < facts["estimate"]["share"] <= 1,
       f"a ready edit is ready (estimate: fast ~{facts['estimate']['fast_min']} min vs normal ~{facts['estimate']['normal_min']} min, "
       f"{facts['estimate']['share']:.0%} of the frames to render)")
    os.remove(os.path.join(PR.PROJ, slug, "progress.json"))
    okk, why, _ = FE.readiness(slug)
    ok(not okk and any("line check" in w for w in why) and FE.readiness(slug, force=True)[0], "line check not done: refused (--force when Claude did it by hand)")
    json.dump({"steps": {"linecheck": {"pct": 100}}}, open(os.path.join(PR.PROJ, slug, "progress.json"), "w"))
    cues = S.SD(slug, "cues.json")
    os.replace(cues, cues + ".off")
    okk, why, _ = FE.readiness(slug)
    ok(not okk and any("sound design" in w for w in why) and FE.readiness(slug, auto_sound=True)[0], "no sound design yet: refused (--auto-sound = the rule-based draft)")
    os.replace(cues + ".off", cues)
    plan = _j(os.path.join(PR.PROJ, slug, "plan.json"))
    json.dump(dict(plan, motion=True, theme="flighttest"), open(os.path.join(PR.PROJ, slug, "plan.json"), "w", encoding="utf-8"))
    okk, why, _ = FE.readiness(slug)
    ok(not okk and any("colours the footage" in w for w in why), "Flight Test (its grade is drawn on the footage): refused - render it normally")
    json.dump(plan, open(os.path.join(PR.PROJ, slug, "plan.json"), "w", encoding="utf-8"))
    real = shutil.disk_usage
    FE.shutil.disk_usage = lambda p: real(p)._replace(free=100 * 2**20)
    try:
        okk, why, _ = FE.readiness(slug)
    finally:
        FE.shutil.disk_usage = real
    ok(not okk and any("disk space" in w for w in why), "not enough free disk: refused with the GB needed and free")
    # CapCut: every CapCut check runs BEFORE anything is built (studio/capcut.py preflight) - here CapCut's projects folder is missing
    from studio import capcut as CC
    pdirs = glob.glob(os.path.join(PR.PROJ, glob.escape(slug) + "_p*"))
    env0 = os.environ.get(CC.ENV_DRAFTS)
    os.environ[CC.ENV_DRAFTS] = os.path.join(TMP, "no_capcut_here")
    try:
        for kw, want, what in (({}, "CapCut", "CapCut not found on this computer"), ({"prores": False}, FE.CAPCUT_PNG, "--png with --capcut")):
            try:
                FE.run(slug, editor="capcut", quiet=True, **kw)
                ok(False, f"{what}: refused")
            except PR.ExportError as e:
                ok(want in str(e) and glob.glob(os.path.join(PR.PROJ, glob.escape(slug) + "_p*")) == pdirs
                   and FE.state(slug).get("editor") in (None, "capcut"),
                   f"Fast export to CapCut, {what}: refused in plain words before anything is built ({str(e)[:70]})")
    finally:
        os.environ.pop(CC.ENV_DRAFTS, None) if env0 is None else os.environ.__setitem__(CC.ENV_DRAFTS, env0)
    FE.set_state(slug, state="none", pid=None, error=None, editor=None)
    pr = {"steps": {"linecheck": {"pct": 100}, "render": {"pct": 40}}, "current": "render"}
    json.dump(pr, open(os.path.join(PR.PROJ, slug, "progress.json"), "w"))
    okk, why, _ = FE.readiness(slug)
    ok(not okk and any("render of this video is running" in w for w in why), "a render running right now: refused")
    json.dump({"steps": {"linecheck": {"pct": 100}}}, open(os.path.join(PR.PROJ, slug, "progress.json"), "w"))
    more_refusals(slug)
    os.makedirs(os.path.join(PR.PROJ, "_fxst_short"), exist_ok=True)
    MADE.append("_fxst_short")
    json.dump({"shots": [{"src": "x"}]}, open(os.path.join(PR.PROJ, "_fxst_short", "shorts.json"), "w"))
    okk, why, _ = FE.readiness("_fxst_short")
    ok(not okk and "long-form catalog" in why[0], "another kind of project (a short): refused - Fast export is for long-form catalog videos")
    # the page routes
    c = page_client()
    r = c.get(f"/api/fastexport?slug={slug}").get_json()
    ok(r.get("ready") and r.get("estimate", {}).get("fast_min") and r.get("state") == "none",
       "page: the request card gets ready + the time estimate")
    from app import fastexport_api as FA
    started, real_popen = [], FA.subprocess.Popen

    class FakeProc:                                  # the export process the button starts (never run here)
        pid = os.getpid()
    FA.subprocess.Popen = lambda args, **kw: (started.append(args) or FakeProc()) if "studio.fastexport" in args else real_popen(args, **kw)  # the readiness check's own commands (this PC's RAM) run for real
    try:
        r = c.post("/api/fastexport", json={"slug": slug, "editor": "capcut"}).get_json()
    finally:
        FA.subprocess.Popen = real_popen
    ok(started and started[0][-2:] == [slug, "--capcut"] and r.get("state") == "building" and r.get("editor") == "capcut",
       "page: Fast export to CapCut starts `python -m studio.fastexport <slug> --capcut` and the card shows it building (editor capcut)")
    FE.set_state(slug, state="none", pid=None, error=None, editor=None)
    ok(c.get("/api/fastexport?slug=../etc").status_code == 400 and c.get(f"/api/fastexport/zip?slug={slug}").status_code == 404,
       "page: a bad name is refused, no zip before the export")
    page = open(os.path.join(ROOT, "app", "static", "index.html"), encoding="utf-8").read()
    i18n = os.path.join(ROOT, "app", "static", "i18n")
    en = json.load(open(os.path.join(i18n, "en.json"), encoding="utf-8"))
    used = set(re.findall(r'\bth?\("(idx\.fx\.[a-z0-9_]+)"', page))
    langs = {f[:-5]: json.load(open(os.path.join(i18n, f), encoding="utf-8")) for f in os.listdir(i18n) if f.endswith(".json")}
    ok(all(x in page for x in ("/api/fastexport", "fxBox(j.slug)", 'th("idx.fx.button")', 'th("idx.fx.capcut_button")', '"idx.fx.estimate_same_html"',
                               '"idx.fx.estimate_slower_html"', "dataset.fxbox,'capcut')", 'th("idx.fx.done_title_capcut")', '"idx.fx.capcut_how_html"'))
       and en.get("idx.fx.button") == "Fast export to Premiere Pro (skip the render)" and en.get("idx.fx.capcut_button") == "Fast export to CapCut (skip the render)"
       and "File &gt; Export &gt; Media" in en.get("idx.fx.how_html", "") and used and all(k in en for k in used)
       and len(langs) == 7 and all(k in d for d in langs.values() for k in used),
       f"page: the buttons on a request whose edit is ready (Premiere Pro, CapCut), its estimate, progress, the download, CapCut's ready card - {len(used)} texts, "
       f"in all {len(langs)} interface languages")


def more_refusals(slug):
    """the other finish running or done, a clip gone, the page's state when the process stops, render_parts while a Fast export runs"""
    from studio import render_parts as RP
    d = os.path.join(PR.PROJ, slug)
    for n, (busy, what) in enumerate((("render", "its build / render / final check"), ("qc", "its join + QC"), ("build", "its build"))):
        json.dump({"steps": {"linecheck": {"pct": 100}, busy: {"pct": 50}}, "current": busy}, open(os.path.join(d, "progress.json"), "w"))
        okk, why, _ = FE.readiness(slug)
        ok(not okk and any("render of this video is running" in w for w in why), f"a normal render in {what} (progress.json, minutes ago): refused")
    json.dump({"steps": {"linecheck": {"pct": 100}}}, open(os.path.join(d, "progress.json"), "w"))
    lk = os.path.join(d, ".render.99999.lock")
    open(lk, "w").write("99999")
    okk, why, _ = FE.readiness(slug)
    ok(not okk and any("render of this video is running" in w for w in why), "a render holding its lock (render_parts, from its build to its "
       "last QC step - the minutes without a progress line too): refused")
    old = time.time() - 300
    os.utime(lk, (old, old))
    ok(FE.readiness(slug)[0], "a render lock without a heartbeat for 5 minutes (a crashed render) does not block")
    os.remove(lk)
    open(os.path.join(d, "render.log"), "w").write("12:00 rendering\n")
    okk, why, _ = FE.readiness(slug)
    ok(not okk and any("render.log" in w for w in why), "render.log written a moment ago: refused")
    os.utime(os.path.join(d, "render.log"), (old - 600, old - 600))
    j0 = _j(os.path.join(d, "job.json"), {}) or {}
    json.dump(dict(j0, status="running", options={"runner": "page"}), open(os.path.join(d, "job.json"), "w"))
    okk, why, _ = FE.readiness(slug)
    ok(not okk and any("own pipeline" in w for w in why), "the studio's own pipeline making this request: refused")
    json.dump(dict(j0, status="running", options={"runner": "claude"}), open(os.path.join(d, "job.json"), "w"))
    ok(FE.readiness(slug)[0], "a console request (runner claude) whose status is running - Claude works on it: ready")
    json.dump(j0, open(os.path.join(d, "job.json"), "w"))
    os.makedirs(os.path.join(d, "out"), exist_ok=True)
    fin = os.path.join(d, "out", f"{slug}.mp4")
    open(fin, "wb").write(b"\0" * 64)
    okk, why, _ = FE.readiness(slug)
    ok(not okk and any("already rendered" in w for w in why), "a finished render newer than the edit: refused (finish it the normal way)")
    os.utime(fin, (old - 7200, old - 7200))
    ok(FE.render_busy(slug) is None, "a finished render OLDER than the edit (the edit changed since): not in the way")
    os.remove(fin)
    reg = _j(os.path.join(d, "sources.json"), {}) or {}
    sid = next(k for k, v in reg.items() if v.get("file") and v.get("kind", "video") == "video")
    keep = reg[sid]["file"]
    reg[sid]["file"] = "media/gone_clip.mp4"
    json.dump(reg, open(os.path.join(d, "sources.json"), "w", encoding="utf-8"))
    okk, why, facts = FE.readiness(slug)
    ok(not okk and facts.get("gone") and any(f"shot {sid}" in w and "not on this computer" in w for w in why),
       f"one shot whose registered clip is gone (shot {sid}): refused, naming the shot (the build would stop on it)")
    reg[sid]["file"] = keep
    json.dump(reg, open(os.path.join(d, "sources.json"), "w", encoding="utf-8"))
    # render_parts while a Fast export holds its lock: refused before it builds anything
    os.makedirs(os.path.join(d, "out", "fast"), exist_ok=True)
    fl = os.path.join(d, "out", "fast", "export.lock")
    open(fl, "w").write("1 1")
    pdirs = glob.glob(os.path.join(PR.PROJ, glob.escape(slug) + "_p*"))
    with contextlib.redirect_stdout(io.StringIO()) as lg:
        r = RP.run(slug, parts=1, doctor=False)
    ok(r is False and "Fast export of this video is running" in lg.getvalue() and glob.glob(os.path.join(PR.PROJ, glob.escape(slug) + "_p*")) == pdirs
       and FE._age(os.path.join(d, "render.log")) > 60,
       "render_parts refuses while a Fast export of this video holds its lock (nothing built, the reason printed; render.log untouched)")
    os.remove(fl)
    # the page's state when the export process stops: a refusal (raised before the export starts) and a process that is gone
    FE.set_state(slug, state="building", pct=1, detail="starting", pid=os.getpid())
    os.remove(os.path.join(d, "progress.json"))
    with contextlib.redirect_stdout(io.StringIO()):
        rc = FE.main([slug])
    st = FE.state(slug)
    ok(rc == 2 and st.get("state") == "error" and "line check" in st.get("error", ""), "a refusal reaches the page at once (state error + the reason)")
    json.dump({"steps": {"linecheck": {"pct": 100}}}, open(os.path.join(d, "progress.json"), "w"))
    dead = subprocess.run([sys.executable, "-c", "import os;print(os.getpid())"], capture_output=True, text=True).stdout.strip()
    FE.set_state(slug, state="building", pct=1, detail="starting", pid=int(dead))
    ok(FE.state(slug).get("state") == "building", "a fresh 'building' (the process just started) shows building")
    sp = FE._state_path(slug)
    st_ = _j(sp); st_["at"] = time.time() - FE.STATE_GRACE - 2; json.dump(st_, open(sp, "w"))
    ok(FE.state(slug).get("state") == "error", f"a 'building' export whose process is gone shows as stopped after {FE.STATE_GRACE} s (was 10 min)")
    other = subprocess.Popen([sys.executable, "-c", "import time;time.sleep(60)"])
    try:
        FE.set_state(slug, state="building", pct=40, detail="rendering", pid=other.pid)
        FE.fail_state(slug, "another export is running")
        ok(FE.state(slug).get("state") == "building", "a 2nd run refused at the lock never hides the 1st one's progress")
    finally:
        other.kill(); other.wait()
    FE.set_state(slug, state="none", pid=None, error=None)
    # the card's three estimate texts (faster / about as long / longer) and the console's verdict
    ok(FE.verdict({"fast_min": 3, "normal_min": 6}) == "faster" and FE.verdict({"fast_min": 6, "normal_min": 6.3}) == "same"
       and FE.verdict({"fast_min": 7.7, "normal_min": 3.3}) == "slower", "the estimate's verdict: faster / about as long / longer (> 1.15x)")


def page_client():
    """the page's routes (app/fastexport_api.py) on a bare Flask app - the studio's own server loads every request of projects/"""
    os.environ["YTA_NO_AUTOPILOT"] = "1"
    from flask import Flask
    from app import fastexport_api
    app = Flask(__name__)
    app.register_blueprint(fastexport_api.bp)
    return app.test_client()


def route_zip(slug):
    c = page_client()
    st = c.get(f"/api/fastexport?slug={slug}").get_json()
    r = c.get(f"/api/fastexport/zip?slug={slug}")
    data = b"".join(r.response) if r.status_code == 200 else b""
    z = zipfile.ZipFile(io.BytesIO(data)) if data else None
    names = z.namelist() if z else []
    ok(st.get("state") == "ready" and any(n.endswith("timeline.xml") for n in names) and any(n.endswith("READ_ME.txt") for n in names),
       f"page: the export shows ready and its zip streams ({len(names)} files)")


def docs_check():
    print("== What's new, CLAUDE.md", flush=True)
    wn = json.load(open(os.path.join(ROOT, "library", "whatsnew.json"), encoding="utf-8"))
    ids = [e["id"] for e in wn]
    e = wn[ids.index("2026-10-27-fast-export")] if "2026-10-27-fast-export" in ids else {}
    fix = min([i for i, x in enumerate(wn) if str(x.get("title", "")).startswith(("Fix:", "Fixes:"))] or [len(wn)])
    ok(e and ids.index(e["id"]) < fix and e["items"] and e["try"] and len(set(ids)) == len(ids)     # newer features may sit above it
       and not any(x in json.dumps(e) for x in (".py", "HyperFrames", "ProRes", "LUFS", "XML", "GSAP")),
       "What's new: the Fast export entry among the features on top (above every Fix), in plain words")
    e2 = wn[ids.index("2026-10-27-fast-export-capcut")] if "2026-10-27-fast-export-capcut" in ids else {}
    ok(e2 and ids.index(e2["id"]) < fix and e2["items"] and e2["try"] and "CapCut" in e2["title"]
       and not any(x in json.dumps(e2) for x in (".py", "ProRes", "LUFS", "mix_mode", "JSON", "kit")),
       "What's new: the Fast export to CapCut entry among the features, in plain words")
    from tools._docs import docs_section            # CLAUDE.md + the .claude/skills (these three sections: the editor-export skill)
    sec = docs_section("## Fast export")
    ok(bool(sec) and all(x in sec for x in ("python -m studio.fastexport", "long-form", "Premiere", "CapCut", "line check",
                                            "Composite in Linear Color", "fastexport_selftest", "--capcut", "Screen",
                                            "ProRes 4444", "9.6.0", "CapCut for Mac is not tested"))
       and "CapCut: not yet" not in sec
       and "studio.fastexport" in docs_section("## Premiere Pro project")
       and "Fast export" in docs_section("## CapCut project"), "the docs: the Fast export section + a line in the Premiere and CapCut sections")


def main():
    t_all = time.time()
    try:
        unit_checks()
        refusal_checks()
        byte_check()
        docs_check()
        results = []
        if not QUICK:
            for src in SRC:
                r = run_project(src)
                if r:
                    results.append(r)
                    route_zip(f"_fxst_{r['name']}")
        if results:
            print("\n== times on this PC (Fast export vs the normal render + sound pass + Premiere export)")
            for r in results:
                print(f"  {r['name']:8s} {r['parts']:2d} part(s): fast {r['fast_total'] / 60:5.1f} min  normal {r['normal_total'] / 60:5.1f} min "
                      f"(render {r['normal_render'] / 60:.1f})  = {r['normal_total'] / max(r['fast_total'], 1):.1f}x faster; graphics reel "
                      f"{r['fast']['share']:.0%} of the frames, graphics render {r['fast']['times'].get('graphics', 0) / 60:.1f} min")
            json.dump(results, open(os.path.join(TMP if os.environ.get("FX_SHEETS") is None else os.environ["FX_SHEETS"], "times.json"), "w"), indent=1, default=str)
    finally:
        cleanup()
    if FAILED:
        sys.exit(f"{len(FAILED)} FAILED: " + "; ".join(FAILED))
    print(f"\nALL OK ({N[0]} checks, {(time.time() - t_all) / 60:.1f} min)")


if __name__ == "__main__":
    main()
