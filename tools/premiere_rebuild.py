"""Rebuild the picture a Premiere Pro export shows, from its timeline.xml, and check it against the finished video: no frozen and no
missing graphics (studio/premiere.py; tools/premiere_selftest.py runs it on every export it makes).

  .venv\\Scripts\\python.exe tools\\premiere_rebuild.py <export folder> [--target <slug | slug:clip | projects/<slug>/out/<video>.mp4>]
                                                       [--sheet 5.2,10.4] [--out <dir>] [--step N]

Premiere's picture at every timeline frame (every --step-th frame, default: every frame up to 4 min, then fewer) = the top enabled
clip of V1..V3 (switched-off tracks / clips skipped) - its media frame at in + (frame - start) x speed, scaled and moved by its Basic
Motion Scale / Center keyframes - and the finished video at the same moment (a long-form video rendered in parts: where that moment
really is in it, the export's manifest "parts_timemap").
  FROZEN   the rebuilt picture holds (the median 8 x 8 block hardly moves) for >= 0.3 s while the finished video moves
  MISSING  the rebuilt picture differs from the finished video for >= 4 frames in a row: a title / card / transition / count-up /
           sticker the timeline does not show. Per block of a 16 x 16 grid, against that block's own level in the clip (a grade or a
           vignette the clean clip never has), the bands of rows that differ much more of the time than the rest left out (the
           captions - captions.srt brings them back - and labels that stay on screen, named in the READ_ME), the summed
           excess over 25 above 150; or the whole frame above max(14, 3 x the clip's median). Every such stretch is checked again
           against the finished frames 2 either side (a fast hand one frame apart is no missing graphic)
  OFFSET   a piece of the finished video (V2, a V1 shot cut from it) shows another moment than the finished video there
  STALL    a piece of the finished video (or of its editing copy) starts away from a keyframe of its file, or the file keeps keyframes
           more than 0.5 s apart: in real-time playback the editor decodes the hidden frames first and holds the picture meanwhile
  PAGE     a timed graphic of the video's build page(s) that neither V2 nor a V1 shot cut from the finished video covers
check(folder, target) -> dict(frozen=[...], missing=[...], offset=[...], stall=[...], page=[...], frames=n, ...)."""
import os as _yo, sys as _ys; _ys.path.insert(0, _yo.path.dirname(_yo.path.dirname(_yo.path.abspath(__file__))))  # licence: also when run by path
from yta_license import require as _yta_require; _yta_require()
import argparse, json, math, os, re, subprocess, sys
import xml.etree.ElementTree as ET
from urllib.parse import unquote

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from studio import premiere as PR                    # noqa: E402

STILL = (".jpg", ".jpeg", ".png", ".webp", ".bmp")


# ------------------------------------------------------------------ timeline.xml as Premiere reads it
def _keys(par):
    if par is None:
        return None, []

    def val(e):
        if e is None:
            return None
        if e.find("horiz") is not None:
            return (float(e.findtext("horiz")), float(e.findtext("vert")))
        return float(e.text)
    return val(par.find("value")), [(int(float(k.findtext("when"))), val(k.find("value"))) for k in par.findall("keyframe")]


def parse(folder):
    root = ET.parse(os.path.join(folder, "timeline.xml")).getroot()
    seq = root.find("sequence")
    fmt = seq.find("media/video/format/samplecharacteristics")
    files, tracks = {}, []
    for f in root.iter("file"):
        if len(f):
            files[f.get("id")] = os.path.normpath(os.path.join(folder, *unquote(f.findtext("pathurl")).split("/")))
    for ti, tr in enumerate(seq.findall("media/video/track")):
        clips = []
        for ci in tr.findall("clipitem"):
            c = {"id": ci.get("id"), "name": ci.findtext("name"), "on": (ci.findtext("enabled") or "TRUE").upper() == "TRUE",
                 "start": int(ci.findtext("start")), "end": int(ci.findtext("end")), "in": int(ci.findtext("in")),
                 "out": int(ci.findtext("out")), "file": files[ci.find("file").get("id")], "track": ti + 1, "speed": 1.0,
                 "scale": 100.0, "skeys": [], "center": (0.0, 0.0), "ckeys": [],
                 "alpha": (ci.findtext("alphatype") or "none") != "none", "blend": ci.findtext("compositemode") or None,
                 "opacity": 100.0, "okeys": []}                  # Fast export: transparent graphics, Screen light leaks, fades
            for eff in ci.findall("filter/effect"):
                for par in eff.findall("parameter"):
                    pid = par.findtext("parameterid")
                    if eff.findtext("effectid") == "basic" and pid in ("scale", "center"):
                        v, ks = _keys(par)
                        c[pid], c[pid[0] + "keys"] = v, ks
                    elif eff.findtext("effectid") == "opacity" and pid == "opacity":
                        c["opacity"], c["okeys"] = _keys(par)
                    elif eff.findtext("effectid") == "timeremap" and pid == "speed":
                        c["speed"] = float(par.findtext("value")) / 100.0
            clips.append(c)
        tracks.append({"on": (tr.findtext("enabled") or "TRUE").upper() == "TRUE", "clips": clips})
    return {"W": int(fmt.findtext("width")), "H": int(fmt.findtext("height")), "fps": int(seq.findtext("rate/timebase")),
            "dur": int(seq.findtext("duration")), "tracks": tracks}


def _interp(keys, when, default):
    if not keys:
        return default
    if when <= keys[0][0]:
        return keys[0][1]
    for (w0, v0), (w1, v1) in zip(keys, keys[1:]):
        if w0 <= when <= w1:
            u = (when - w0) / (w1 - w0) if w1 != w0 else 0.0
            return tuple(a + (b - a) * u for a, b in zip(v0, v1)) if isinstance(v0, tuple) else v0 + (v1 - v0) * u
    return keys[-1][1]


def _top(tl, F):
    for t in reversed(tl["tracks"]):
        if t["on"]:
            for c in t["clips"]:
                if c["on"] and c["start"] <= F < c["end"]:
                    return c
    return None


# ------------------------------------------------------------------ frames
_ST = {}


def _ss(path, n, fps):
    """-ss that makes frame n the first frame out: ffmpeg seeks from the file's start, a render's video can start 0.02 s after it"""
    if path not in _ST:
        r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=start_time:stream=codec_type,start_time", "-of", "json", path],
                           capture_output=True, text=True, errors="replace")
        try:
            j = json.loads(r.stdout or "{}")
            fs = float((j.get("format") or {}).get("start_time") or 0)
            vs = float(next((x.get("start_time") for x in j.get("streams") or [] if x.get("codec_type") == "video"), 0) or 0)
        except (ValueError, TypeError):
            fs = vs = 0.0
        _ST[path] = vs - fs
    return f"{max(0.0, _ST[path] + (n - 0.5) / fps):.5f}"


def _frames(path, n0, n, fps, size):
    """n frames from frame n0 of a video (or its only frame: a still), RGB, size (w, h) - numpy uint8 (k, h, w, 3)"""
    import numpy as np
    w, h = size
    still = path.lower().endswith(STILL)
    cmd = ["ffmpeg", "-v", "error"] + ([] if still else ["-ss", _ss(path, n0, fps)]) + ["-i", path]
    cmd += ["-frames:v", "1" if still else str(max(1, n)), "-vf", f"scale={w}:{h}:flags=area", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"]
    r = subprocess.run(cmd, capture_output=True)
    a = np.frombuffer(r.stdout, np.uint8)
    k = a.size // (w * h * 3)
    return a[:k * w * h * 3].reshape(k, h, w, 3)


def _pick_frames(path, want, size, start=0, fps=30.0):
    """{frame number: RGB frame} for the frames in want, read in one pass from frame start on (only those are kept)"""
    import numpy as np
    w, h = size
    out, n, fsz = {}, start, w * h * 3
    if not want:
        return out
    last = max(want)
    seek = ["-ss", _ss(path, start, fps)] if start > 0 else []
    p = subprocess.Popen(["ffmpeg", "-v", "error", *seek, "-i", path, "-vf", f"scale={w}:{h}:flags=area", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
                         stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)
    try:
        while n <= last:
            buf = p.stdout.read(fsz)
            if len(buf) < fsz:
                break
            if n in want:
                out[n] = np.frombuffer(buf, np.uint8).reshape(h, w, 3)
            n += 1
    finally:
        p.stdout.close(); p.kill(); p.wait()
    return out


def _draw(src, sw, sh, W, H, cw, ch, scale, center):
    """the source frame (already at sw*r x sh*r, r = cw / W) scaled by Scale % and placed at Center on a black cw x ch frame"""
    import numpy as np, cv2
    r = cw / W
    nw, nh = sw * r * scale / 100, sh * r * scale / 100
    cx, cy = cw / 2 + center[0] * sw * r, ch / 2 + center[1] * sh * r
    if nw < 0.7 * src.shape[1]:                       # a strong zoom out: shrink with area averaging first (no aliasing)
        src = cv2.resize(src, (max(1, round(nw)), max(1, round(nh))), interpolation=cv2.INTER_AREA)
    sx, sy = nw / src.shape[1], nh / src.shape[0]
    # placed with sub-pixel precision: a slow pan moves the picture by a fraction of a pixel per frame at this size (rounded to whole
    # pixels it stood still, then jumped - read as FROZEN)
    m = np.float32([[sx, 0, cx - nw / 2 + 0.5 * sx - 0.5], [0, sy, cy - nh / 2 + 0.5 * sy - 0.5]])
    return cv2.warpAffine(src, m, (cw, ch), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=0)


def _d(a, b):
    import numpy as np
    return float(np.abs(a.astype(np.int16) - b.astype(np.int16)).mean())


MISS_FLOOR, MISS_MASS, MISS_GLOBAL, MISS_RECHECK = 25.0, 150.0, 25.0, 60


def _bd(a, b):
    """mean |difference| per block of a 16 x 16 grid over the frame (float32 16 x 16)"""
    import numpy as np, cv2
    return cv2.resize(np.abs(a.astype(np.int16) - b.astype(np.int16)).mean(axis=2).astype(np.float32), (16, 16), interpolation=cv2.INTER_AREA)


_KF = {}


def _kf(path):
    if path not in _KF:
        k = PR._keyframes(path)
        _KF[path] = k if k else ([], 30.0, 0)
    return _KF[path]


def parts_map(job):
    """a long-form video rendered in parts: [(plan start, start in the finished video)] measured on the parts' own renders
    (projects/<slug>_pK/out/part.mp4 frame counts, independent of the export); None when it was one render or a part is gone"""
    n = (PR._j(job.P("parts.json")) or {}).get("parts")
    if not n or int(n) < 2 or job.engine() != "long-form":
        return None
    gstart = {s.get("id"): float(s.get("start", 0)) for s in (PR._j(job.P("plan.json")) or {}).get("shots") or []}
    fps = PR.probe(job.video)["v"]["fps"]
    out, p = [], 0
    for k in range(1, int(n) + 1):
        pd = os.path.join(PR.PROJ, f"{job.slug}_p{k}")
        ps = (PR._j(os.path.join(pd, "plan.json")) or {}).get("shots") or []
        pm = os.path.join(pd, "out", "part.mp4")
        if not ps or not os.path.isfile(pm):
            return None
        out.append((0.0 if k == 1 else gstart[ps[0]["id"]], p / fps))
        p += PR._nframes(pm)
    return out


# ------------------------------------------------------------------ the check
def check(folder, target=None, step=None, say=print, pages=True):
    import numpy as np
    man = json.load(open(os.path.join(folder, "manifest.json"), encoding="utf-8"))
    job = PR.Job(target) if target else PR.Job("projects/" + man["video"])
    final = job.video
    tl = parse(folder)
    fps, W, H = tl["fps"], tl["W"], tl["H"]
    tmap = parts_map(job) or [tuple(x) for x in man.get("parts_timemap") or []]

    def fin(t):
        if not tmap:
            return t
        s, p = next(((s, p) for s, p in reversed(tmap) if s <= t + 1e-6), tmap[0])
        return t - s + p
    fi = PR.probe(final)
    nf = fi["v"]["fps"]
    v3 = [c for c in tl["tracks"][2]["clips"]] if len(tl["tracks"]) > 2 else []
    copies = {os.path.normcase(c["file"]) for c in v3}           # the finished video as the export ships it (or its editing copy)
    same_final = lambda p: os.path.normcase(p) in copies or os.path.normcase(os.path.abspath(p)) == os.path.normcase(final)
    out = {"frozen": [], "missing": [], "offset": [], "stall": [], "page": [], "notes": []}
    v2on = sorted((c["start"], c["end"]) for c in tl["tracks"][1]["clips"] if c["on"]) if len(tl["tracks"]) > 1 and tl["tracks"][1]["on"] else []
    got, t_ = 0, 0
    for x, y in v2on:
        x = max(x, t_)
        if y > x:
            got += y - x; t_ = y
    out["v2_share"] = round(got / max(1, tl["dur"]), 3)         # how much of the timeline V2 covers (V1 hidden there)
    out["v2_longest"] = round(max([y - x for x, y in v2on] or [0]) / max(1, tl["dur"]), 3)
    out["v1_kind"] = man.get("v1")
    # ---- STALL: pieces of the finished video must start on a keyframe, keyframes <= 0.5 s apart
    for t in tl["tracks"][:2]:
        for c in t["clips"]:
            if not c["on"] or not same_final(c["file"]):
                continue
            kf, kfps, _ = _kf(c["file"])
            n = int(math.floor(c["in"] / fps * kfps + 1e-6))
            prev = max([k for k in kf if k <= n] or [0])
            gap = max([b - a for a, b in zip(kf, kf[1:])] or [0])
            if n - prev > 0 or gap > max(1, round(kfps / 2)):
                out["stall"].append({"clip": c["id"], "track": c["track"], "t": round(c["start"] / fps, 3), "preroll": n - prev, "max_gap": gap})
    # ---- the picture, frame by frame (every step-th frame on long videos)
    step = step or (1 if tl["dur"] <= 4 * 60 * fps else 3 if tl["dur"] <= 15 * 60 * fps else 5)
    cw = 192 if W >= H else 108
    ch = int(round(cw * H / W)) // 2 * 2
    lag = max(step, int(round(0.25 * fps / step)) * step)
    nfin = PR._nframes(final) or int(fi["v"]["dur"] * nf)
    kof = lambda F: min(nfin - 1, int(math.floor(fin(F / fps) * nf + 1e-6)))
    tops = {F: _top(tl, F) for F in range(0, tl["dur"], step)}
    clean = {F for F, c in tops.items() if c is None or not same_final(c["file"])}
    fin_frames = _pick_frames(final, {kof(F) for F in clean} | {kof(F - lag) for F in clean if F - lag >= 0}, (cw, ch))
    rows = {}
    want = {}                                          # clean clip -> the media frames the samples show
    for F, c in tops.items():
        if c is not None and not same_final(c["file"]):
            pi = PR.probe(c["file"]) or {}
            if pi.get("v") and not pi.get("still"):
                want.setdefault(c["id"], set()).add(int(math.floor((c["in"] + (F - c["start"]) * c["speed"]) / fps * pi["v"]["fps"] + 1e-6)))
    cache = {}

    def media(c):
        """the clip's sampled media frames (decoded once, only those kept); dropped when the timeline has passed the clip"""
        if c["id"] not in cache:
            pi = PR.probe(c["file"]) or {}
            size = (max(2, round(pi["v"]["w"] * cw / W)), max(2, round(pi["v"]["h"] * cw / W)))
            if pi.get("still"):
                fr = {-1: _frames(c["file"], 0, 1, 1, size)[0]}
            else:
                ws = want.get(c["id"]) or set()
                fr = _pick_frames(c["file"], ws, size, start=min(ws) if ws else 0, fps=pi["v"]["fps"])
            cache.clear()
            cache[c["id"]] = (fr, pi)
        return cache[c["id"]]
    import cv2

    def blocks(a, b):
        return cv2.resize(np.abs(a.astype(np.int16) - b.astype(np.int16)).mean(axis=2).astype(np.float32), (8, 8), interpolation=cv2.INTER_AREA)
    blank = np.zeros((ch, cw, 3), np.uint8)
    imgs = {}                                          # the last lag of rebuilt pictures (for the motion check)
    for F in sorted(tops):
        c = tops[F]
        k = kof(F)
        row = {"F": F, "t": round(F / fps, 3), "clip": c["id"] if c else None, "track": c["track"] if c else 0, "name": c["name"] if c else "-",
               "fin": k, "media": None, "diff": None, "piece": False}
        rows[F] = row
        if c is None:
            row["diff"] = _d(blank, fin_frames.get(k, blank)); imgs[F] = blank; continue
        if same_final(c["file"]):                     # a piece of the finished video: it must show the same moment
            kf_, kfps, _ = _kf(c["file"])
            m = int(math.floor((c["in"] + (F - c["start"]) * c["speed"]) / fps * kfps + 1e-6))
            row.update(media=m, piece=True)
            if abs(m - k) > 1:
                out["offset"].append({"t": row["t"], "clip": c["id"], "track": c["track"], "shows": m, "should": k})
            continue
        pi = PR.probe(c["file"]) or {}
        if not pi.get("v"):
            continue
        fr, pi = media(c)
        if pi.get("still"):
            src, m = fr[-1], -1
        else:
            m = int(math.floor((c["in"] + (F - c["start"]) * c["speed"]) / fps * pi["v"]["fps"] + 1e-6))
            src = fr.get(m)
            if src is None:
                src = fr[min(fr, key=lambda x: abs(x - m))] if fr else blank
        when = c["in"] + (F - c["start"])
        img = _draw(src, pi["v"]["w"], pi["v"]["h"], W, H, cw, ch, _interp(c["skeys"], when, c["scale"]), _interp(c["ckeys"], when, c["center"]))
        row.update(media=m, diff=_d(img, fin_frames.get(k, blank)), bd=_bd(img, fin_frames.get(k, blank)))
        imgs[F] = img
        # motion, lag apart, as the median of 8 x 8 blocks (the captions - never on a clean V1 - change only a few blocks): the finished
        # picture moves and the rebuilt one does not = frozen
        p = rows.get(F - lag)
        if p is not None and p["clip"] == row["clip"] and not p["piece"] and (F - lag) in imgs:
            fm = float(np.median(blocks(fin_frames.get(k, blank), fin_frames.get(p["fin"], blank))))
            rm = float(np.median(blocks(img, imgs[F - lag])))
            row["frozen"] = fm > 1.5 and rm < 0.25 * fm
        for x in [x for x in imgs if x < F - lag]:
            del imgs[x]
    # ---- MISSING: a graphic the finished video shows and the rebuilt picture does not, found per 16 x 16 block of the frame (a
    # whole-frame mean hides a count-up or a sticker on a captioned video): each block against its own level in that clip (the
    # clip's quiet frames: a look / grade / vignette the clean clip never has), the captions' band of rows left out, then every
    # stretch re-checked against the finished frames 2 either side (fast motion one frame apart is no missing graphic)
    n_miss = max(2, int(math.ceil(4 / step)))
    clean_rows = [r for r in rows.values() if r.get("bd") is not None]
    for r in rows.values():
        r["miss"] = r["clip"] is None and r["diff"] is not None and r["diff"] > 14.0      # a hole in the timeline where the video shows something
    if clean_rows:
        bd = np.stack([r["bd"] for r in clean_rows])
        cid = np.array([r["clip"] for r in clean_rows])
        gb = np.percentile(bd, 25, axis=0) + MISS_GLOBAL
        base = np.zeros_like(bd)
        for c_ in np.unique(cid):
            m_ = cid == c_
            base[m_] = np.minimum(np.percentile(bd[m_], 10, axis=0), gb)
        ex = bd - base
        keep = np.ones(bd.shape[1:], bool)
        busy = (ex.max(axis=2) > MISS_FLOOR).mean(axis=0)            # per row of blocks: how often something differs there
        for y_ in range(len(busy)):     # bands of rows busy much more of the time than the rest: the captions, a label the READ_ME names
            if busy[y_] > 0.2 and busy[y_] > 2.5 * float(np.median(busy)):  # (a device that stays on screen, a source credit) over a look
                keep[max(0, y_ - 1):y_ + 2, :] = False                   # (a glow, a vignette) - a missing graphic comes and goes
        out["caption_rows"] = tuple(int(x) for x in np.where(~keep.all(axis=1))[0])     # (a tuple: not a fault list)
        mass = (np.clip(ex - MISS_FLOOR, 0, None) * keep).sum(axis=(1, 2))
        med = {}
        for r in clean_rows:
            med.setdefault(r["clip"], []).append(r["diff"])
        med = {k_: float(np.median(v)) for k_, v in med.items()}
        for i, r in enumerate(clean_rows):
            r["mass"] = float(mass[i])
            r["miss"] = mass[i] > MISS_MASS or r["diff"] > max(14.0, 3 * med[r["clip"]])
            r["_base"] = base[i]
        # re-check every candidate stretch with the finished frames 2 either side (decoded again: only these stretches)
        cand, cur = [], None
        for F in sorted(rows):
            r = rows[F]
            if r.get("miss") and r.get("bd") is not None:
                if cur and F <= cur[-1] + step and r["clip"] == rows[cur[-1]]["clip"]:
                    cur.append(F)
                else:
                    if cur:
                        cand.append(cur)
                    cur = [F]
        if cur:
            cand.append(cur)
        cand = [s for s in cand if len(s) >= n_miss]
        for s in cand[:MISS_RECHECK]:
            c = tops[s[0]]
            pi = PR.probe(c["file"]) or {}
            size = (max(2, round(pi["v"]["w"] * cw / W)), max(2, round(pi["v"]["h"] * cw / W)))
            ks = [rows[F]["fin"] for F in s]
            k0 = max(0, min(ks) - 2)
            fins = _frames(final, k0, max(ks) + 3 - k0, nf, (cw, ch))
            if pi.get("still"):
                still = _frames(c["file"], 0, 1, 1, size)[0]
                src_of = lambda F: still
            else:
                ms = [rows[F]["media"] for F in s]
                m0 = min(ms)
                mfr = _frames(c["file"], m0, max(ms) - m0 + 1, pi["v"]["fps"], size)
                src_of = lambda F: mfr[min(len(mfr) - 1, rows[F]["media"] - m0)] if len(mfr) else blank
            for F in s:
                r = rows[F]
                when = c["in"] + (F - c["start"])
                img = _draw(src_of(F), pi["v"]["w"], pi["v"]["h"], W, H, cw, ch, _interp(c["skeys"], when, c["scale"]),
                            _interp(c["ckeys"], when, c["center"]))
                near = [fins[j] for j in range(r["fin"] - 2 - k0, r["fin"] + 3 - k0) if 0 <= j < len(fins)]
                if not near:
                    continue
                b_ = np.min(np.stack([_bd(img, f) for f in near]), axis=0)
                d_ = min(_d(img, f) for f in near)
                r["mass"] = float((np.clip(b_ - r["_base"] - MISS_FLOOR, 0, None) * keep).sum())
                r["miss"] = r["mass"] > MISS_MASS or d_ > max(14.0, 3 * med[r["clip"]])
        for r in clean_rows:
            r.pop("_base", None)

    def spans(key, n_min):
        res, cur = [], None
        for F in sorted(rows):
            r = rows[F]
            if r.get(key):
                if cur and F <= cur[1] + step and r["clip"] == cur[2]:
                    cur[1] = F
                else:
                    if cur:
                        res.append(cur)
                    cur = [F, F, r["clip"]]
        if cur:
            res.append(cur)
        return [{"t0": round(a / fps, 3), "t1": round((b + step) / fps, 3), "clip": cid, "name": rows[a]["name"],
                 "diff": round(float(np.mean([rows[F]["diff"] for F in range(a, b + 1, step) if F in rows])), 1)}
                for a, b, cid in res if (b - a) // step + 1 >= n_min]
    out["frozen"] = spans("frozen", max(2, int(math.ceil(0.3 * fps / step))))     # held for 0.3 s or more
    out["missing"] = spans("miss", n_miss)
    out["frames"] = len(rows)
    out["step"] = step
    if pages:
        out["page"] = page_coverage(job, tl, man, fin)
    return out


# ------------------------------------------------------------------ the build page(s): every timed graphic lies on V2
_CAP = re.compile(r"(^|\b)(caps?|c\dcap|ghword)\b|^caps", re.I)


def _pages(job, man):
    """[(page path, timeline offset, page length)] of the video's build"""
    eng = man.get("engine")
    if eng == "long-form":
        return [(os.path.join(pd, "hf", "index.html"), off, ln) for pd, off, ps, ln in PR._lf_builds(job, man.get("timeline_duration") or 1e9)]
    if eng in ("shorts", "facecam", "headcast"):
        return [(job.P("hf_short", "index.html"), 0.0, None)]
    if eng == "podcast clip":
        return [(job.P(f"hf_{job.clip}", "index.html"), 0.0, None)]
    return []


def page_coverage(job, tl, man, fin):
    """every timed element of the build page(s) that draws a graphic - not the footage V1 shows, not an audio track, not the captions,
    not a full-frame background / matte / vignette, not a small static label - must lie under V2 (or a V1 shot cut from the finished
    video) for its whole window (2 frames of slack)"""
    fps = tl["fps"]
    v1files = {os.path.basename(c["file"]).lower() for c in tl["tracks"][0]["clips"]}
    fin_files = {os.path.normcase(x["file"]) for x in tl["tracks"][2]["clips"]} if len(tl["tracks"]) > 2 else set()
    cov = sorted((c["start"] / fps, c["end"] / fps) for t in tl["tracks"][:2] for c in t["clips"]
                 if c["on"] and (t is tl["tracks"][1] or os.path.normcase(c["file"]) in fin_files))
    miss = []
    for path, off, ln in _pages(job, man):
        if not os.path.isfile(path):
            continue
        page = PR.Page(path, tl["W"], tl["H"])
        whole = man.get("timeline_duration") or tl["dur"] / fps
        total = ln or whole
        foot = set()
        for e in page.els:                            # the footage V1 shows: a <video> / <img> playing one of V1's files (a long-form
            if e.tag in ("video", "img") and (os.path.basename(e.a.get("src") or "").lower() in v1files    # page: every shot's .media)
                                              or (man.get("engine") == "long-form" and "media" in e.cls and "bgvid" not in e.cls)):
                foot |= {id(x) for x in page.chain(e)}
                st = list(e.kids)
                while st:
                    k = st.pop(); foot.add(id(k)); st += k.kids
        for e in page.els:
            w = e.win()
            if "clip" not in e.cls or not w or e.tag in ("audio", "script", "style") or id(e) in foot or w[1] <= 0.04:
                continue
            chain = page.chain(e)
            names = " ".join(" ".join(sorted(x.cls)) + " " + (x.id or "") for x in chain + e.kids)
            if _CAP.search(names) or re.search(r"\b(vig2?|grain|noise|bgblur|matte\w*|isrc|ghsrc|cwm)\b", names) or (e.id or "").startswith(("matte", "bg")):
                continue
            # full-frame looks (a background, a tint, scanlines - nothing that could show a graphic) and a handle / signature that sits
            # still the whole video are not graphics; neither is anything inside such a layer
            if page.layer(e, total) or page.static_label(e, total) or page._ruled_out(e, foot, total):
                continue
            # a device that stays on screen (a topic pill, a call to action): only its animations must be on V2 (the READ_ME names it)
            need = ([(off + x, off + y) for x, y in page.anim_windows(e, w[0], min(w[0] + w[1], total))]
                    if page.persists(min(w[1], total - w[0]), total, whole) else [(off + w[0], off + w[0] + w[1])])
            for a, b in need:
                a, b = max(0.0, a), min(b, tl["dur"] / fps)
                got, t = 0.0, a
                for x, y in cov:
                    x, y = max(x, t), min(y, b)
                    if y > x:
                        got += y - x; t = y
                if (b - a) - got > 2.0 / fps:
                    miss.append({"t0": round(a, 3), "t1": round(b, 3), "uncovered": round((b - a) - got, 3),
                                 "el": f"{e.tag}#{e.id or ''}.{'.'.join(sorted(e.cls - {'clip'}))}", "page": os.path.relpath(path, PR.PROJ)})
    return miss


def report(res, label, say=print):
    say(f"  {label}: {res['frames']} frames compared (every {res['step']}): FROZEN {len(res['frozen'])}, MISSING {len(res['missing'])}, "
        f"OFFSET {len(res['offset'])}, STALL {len(res['stall'])}, PAGE {len(res['page'])}; V2 covers {res.get('v2_share', 0) * 100:.0f} % "
        f"(V1 {res.get('v1_kind')})")
    for k in ("frozen", "missing", "page"):
        for x in res[k][:8]:
            say(f"    {k.upper():8s} {x}")
    if res["offset"]:
        say(f"    OFFSET   {res['offset'][0]} ... ({len(res['offset'])} frames)")
    for x in res["stall"][:5]:
        say(f"    STALL    {x}")


def sheet(folder, target, times, outdir, width=320):
    """strips at t-0.5 .. t+0.5: REBUILT (top) / FINISHED (bottom)"""
    import numpy as np
    from PIL import Image, ImageDraw
    man = json.load(open(os.path.join(folder, "manifest.json"), encoding="utf-8"))
    job = PR.Job(target or ("projects/" + man["video"]))
    tl = parse(folder)
    fps, W, H = tl["fps"], tl["W"], tl["H"]
    tmap = parts_map(job) or [tuple(x) for x in man.get("parts_timemap") or []]

    def fin(t):
        if not tmap:
            return t
        s, p = next(((s, p) for s, p in reversed(tmap) if s <= t + 1e-6), tmap[0])
        return t - s + p
    cw = width; ch = int(round(cw * H / W)) // 2 * 2
    os.makedirs(outdir, exist_ok=True)

    def rgb(path, t, size):
        r = subprocess.run(["ffmpeg", "-v", "error"] + ([] if path.lower().endswith(STILL) else ["-ss", f"{max(0, t):.5f}"]) + ["-i", path, "-frames:v", "1", "-vf",
                            f"scale={size[0]}:{size[1]}", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True)
        a = np.frombuffer(r.stdout, np.uint8)
        return a.reshape(size[1], size[0], 3) if a.size == size[0] * size[1] * 3 else np.zeros((size[1], size[0], 3), np.uint8)
    paths = []
    for t in times:
        tiles = []
        for o in (-0.5, -0.25, 0.0, 0.25, 0.5):
            F = max(0, min(tl["dur"] - 1, int(round((t + o) * fps))))
            c = _top(tl, F)
            if c is None:
                img = np.zeros((ch, cw, 3), np.uint8)
            else:
                pi = PR.probe(c["file"])
                src_t = (c["in"] + (F - c["start"]) * c["speed"]) / fps
                size = (max(2, round(pi["v"]["w"] * cw / W)), max(2, round(pi["v"]["h"] * cw / W)))
                s_img = rgb(c["file"], src_t + 0.25 / max(pi["v"]["fps"], 1), size)
                when = c["in"] + (F - c["start"])
                img = _draw(s_img, pi["v"]["w"], pi["v"]["h"], W, H, cw, ch, _interp(c["skeys"], when, c["scale"]), _interp(c["ckeys"], when, c["center"]))
            nf = PR.probe(job.video)["v"]["fps"]
            fimg = rgb(job.video, (math.floor(fin(F / fps) * nf + 1e-6) + 0.25) / nf, (cw, ch))
            tiles.append((img, fimg, f"{F / fps:.2f}s V{c['track'] if c else 0} {c['id'] if c else ''}"))
        pad = 16
        S = Image.new("RGB", (5 * (cw + 6), 2 * ch + 2 * pad), (40, 40, 40))
        d = ImageDraw.Draw(S)
        for k, (a, b, lab) in enumerate(tiles):
            x = k * (cw + 6)
            d.text((x + 2, 2), "PREMIERE " + lab, fill=(255, 255, 0)); S.paste(Image.fromarray(a), (x, pad))
            d.text((x + 2, pad + ch + 2), "FINISHED", fill=(0, 255, 255)); S.paste(Image.fromarray(b), (x, 2 * pad + ch))
        p = os.path.join(outdir, f"sheet_{t:07.2f}.jpg")
        S.save(p, quality=88); paths.append(p)
    return paths


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description="Rebuild a Premiere export's picture from timeline.xml and check it against the finished video.")
    ap.add_argument("folder"); ap.add_argument("--target"); ap.add_argument("--sheet"); ap.add_argument("--out"); ap.add_argument("--step", type=int)
    a = ap.parse_args()
    if a.sheet:
        for p in sheet(a.folder, a.target, [float(x) for x in a.sheet.split(",")], a.out or os.path.join(a.folder, "_sheets")):
            print(p)
    else:
        r = check(a.folder, a.target, a.step)
        report(r, os.path.basename(a.folder.rstrip("\\/")))
        if a.out:
            os.makedirs(a.out, exist_ok=True)
            json.dump({k: v for k, v in r.items()}, open(os.path.join(a.out, "rebuild.json"), "w"), indent=1)
        bad = r["frozen"] or r["missing"] or r["offset"] or r["stall"] or r["page"]
        sys.exit(1 if bad else 0)
