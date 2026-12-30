"""Premiere Pro export self-test (studio/premiere.py): exports real finished projects of every engine found in projects/ and checks each
timeline.xml strictly - nothing is rendered, nothing in the projects is changed (the exports go to a temp folder).

  .venv\\Scripts\\python.exe tools\\premiere_selftest.py              -> "ALL OK (N checks)" or the first failed check
  .venv\\Scripts\\python.exe tools\\premiere_selftest.py <slug> ...   only these projects (slug, slug:clip id or projects/<slug>/out/<video>.mp4)
  PT_ALL=1 ... report every failed check;  PT_KEEP=1 ... keep the exports (the path is printed);  PT_OTIO=<python.exe> with OpenTimelineIO

Per export: the XML parses (xmeml v4, one sequence, unique clip ids, every <file id/> defined before use, stereo links point at real clips),
every <pathurl> is a relative path to a file INSIDE the export (Windows and Mac forms checked too), each clip's in / out stays inside its
media, V1 runs from 0 to the end of the video without a hole or an overlap (within 1 frame), the sequence is the video's length, size and
frame rate, every usable cue of sound/cues.json sits on an effects track at its file start (peak alignment) with its level, the credits /
READ_ME / captions travel with it, nothing from a reference / private folder is inside, the zip (on disk and streamed) holds the same
files. Then a synthetic long-form that still has its source clips (normalised clips, a raw clip that is slowed down, a picture, a card, a
template, engine sounds in its build page) checks the real-clip path: in points 0.3 / 0.72 s, speed, scale, the engine's sounds on A3+,
the renderer's jump-cut zooms as Scale keyframes.
Against the finished video itself:
  CAMERA  frames of the finished video vs V1 as Premiere draws it (the clip's frame, scaled / moved by the XML's Scale / Center and their
          keyframes): the XML's framing must match better than 7 % bigger / smaller and better than the old static fill
  V2      every graphic element of the short's built page (labels, arrows, rings, cards) and every shorts.json device sits on V2
  FROZEN GRAPHICS  tools/premiere_rebuild.py rebuilds the picture from timeline.xml frame by frame and compares it with the finished
          video (a long-form video rendered in parts: where each moment really is in it): no frozen picture, no missing graphic, every
          piece of the finished video at the right moment and starting on a keyframe of its (editing) copy, every timed graphic of the
          build page on V2, and V2 never covering ~all of a clean-V1 timeline (> 90 %) - on every export above, plus the newest real
          long-form / facecam / short whose build page is still on this PC (skipped with a note when there is none; PT_NO_FRESH=1
          skips them). A planted fault (graphics track off, a clip held on one frame, a V2 piece starting up to 1 s late) must show
          in the pixels alone (FROZEN / MISSING, not only the page check)
  UNITS   small made-up inputs: a device that stays on screen is on V2 only while it moves (pop-in, a JS count-up inside it, exit)
          and is named for the READ_ME; a clip starting on a half frame keeps its camera move; a podcast clip's react cut-away is V1
  LEVELS  a scratch copy of a 3D video and a short with the sound pass is mixed AGAIN by sounddesign.apply (stems on, missing library
          sounds swapped for ones on this PC, a stand-in music file), exported, and every layer of timeline.xml - rendered the way
          Premiere plays it (levels + keyframes) - is compared with its stem of that mix: render layers, music bed, effects (+-1 dB;
          the effects follow the mix's own sidechain dip, re-run by ffmpeg on the same key)
Then the page's routes, refusals (a reference video, other drives, network shares), one folder per video, two builds at once, and
free_space.py on an export (hard links counted once, the export deleted).
OpenTimelineIO's FCP XML adapter re-reads every export when a Python with it is available (PT_OTIO, or the scratch venv below)."""
import os as _yo, sys as _ys; _ys.path.insert(0, _yo.path.dirname(_yo.path.dirname(_yo.path.abspath(__file__))))  # licence: also when run by path
from yta_license import require as _yta_require; _yta_require()
import io, json, math, os, re, shutil, subprocess, sys, tempfile, threading, time, zipfile
import xml.etree.ElementTree as ET
from urllib.parse import unquote

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from studio import premiere as PR                    # noqa: E402
from studio import sounddesign as S                  # noqa: E402

DEFAULT = ["test-45s-v2-786a", "shorts_demo_fact", "shorts_t_topn", "incredible-animal-rescues-6ae1_1", "threed_r5_showcase",
           "stick_long_demo_cozy", "why-most-people-never-save-m-e6b6_1", "facecam_demo", "hcprev_gadzhi", "Papa Tahibou TALL_bex:clipper4_1",
           "dbcooper_1971", "doc3d_clone_morris"]          # 3D documentaries (3D Doc Studio BETA, studio.doc3d)
OTIO_PY = os.environ.get("PT_OTIO") or os.path.join(os.environ.get("LOCALAPPDATA", ""), "Temp", "claude", "premiere_venv", "Scripts", "python.exe")
SYN = "_premiere_selftest_lf"
N, FAILED = [0], []
KEEP_GOING = os.environ.get("PT_ALL") == "1"


def ok(cond, what):
    N[0] += 1
    if not cond:
        if KEEP_GOING:
            FAILED.append(what); print(f"  FAIL {what}"); return False
        raise SystemExit(f"FAILED: {what}")
    print(f"  ok  {what}")
    return True


def frames(t, fps):
    return int(round(t * fps + 1e-6))


# ------------------------------------------------------------------ the strict XML check
def check(folder, label, target):
    xmlp = os.path.join(folder, "timeline.xml")
    man = json.load(open(os.path.join(folder, "manifest.json"), encoding="utf-8"))
    raw = open(xmlp, encoding="utf-8").read()
    ok(raw.startswith('<?xml version="1.0" encoding="UTF-8"?>\n<!DOCTYPE xmeml>\n<xmeml version="4">'), f"{label}: xmeml v4 header")
    root = ET.fromstring(raw)
    seqs = root.findall("sequence")
    ok(root.tag == "xmeml" and len(seqs) == 1, f"{label}: one sequence")
    seq = seqs[0]
    fps = int(seq.find("rate/timebase").text)
    job = PR.Job(target)
    info = PR.probe(job.video)
    vdur = info["v"]["dur"] or info["dur"]
    sdur = int(seq.find("duration").text)
    tdur = man.get("timeline_duration") or vdur        # a long-form video rendered in parts: the voice-over's clock (lf_timemap)
    tm = man.get("parts_timemap") or []
    ok(abs(sdur - frames(tdur, fps)) <= 1 and (abs(tdur - vdur) < 1.0 / fps + 1e-3 if not tm else 0 <= vdur - tdur <= 0.03 * len(tm) + 0.05),
       f"{label}: sequence = video length ({sdur} frames, {vdur:.2f} s at {fps} fps" + (f"; {len(tm)} render parts: the voice-over's clock, "
                                                                                       f"{vdur - tdur:.2f} s shorter)" if tm else ")"))
    sc = seq.find("media/video/format/samplecharacteristics")
    ok((int(sc.find("width").text), int(sc.find("height").text)) == (info["v"]["w"], info["v"]["h"]), f"{label}: sequence size {info['v']['w']}x{info['v']['h']}")
    ok(fps == (60 if info["v"]["fps"] > 45 else 30), f"{label}: sequence frame rate {fps}")
    ids = [c.get("id") for c in root.iter("clipitem")]
    ok(len(ids) == len(set(ids)), f"{label}: {len(ids)} clip ids, all unique")
    defined, bad_ref = {}, []
    for f in root.iter("file"):                       # document order: a <file id/> must come after its full definition
        if len(f):
            defined[f.get("id")] = f
        elif f.get("id") not in defined:
            bad_ref.append(f.get("id"))
    ok(not bad_ref, f"{label}: every <file id/> reuse refers to a file defined before it")
    links = [lk.text for lk in root.iter("linkclipref")]
    ok(all(x in ids for x in links), f"{label}: {len(links)} stereo links point at real clips")
    # files: relative, inside the export, present, never from a blocked folder
    paths, missing, outside, absu = {}, [], [], []
    for fid, f in defined.items():
        u = f.find("pathurl").text
        if u.startswith("file:"):
            absu.append(u)
        p = os.path.normpath(os.path.join(folder, unquote(u)))
        paths[fid] = p
        if not os.path.isfile(p):
            missing.append(u)
        if not p.startswith(os.path.normpath(folder) + os.sep):
            outside.append(u)
    ok(not absu and not missing and not outside, f"{label}: {len(paths)} media files, every path relative to timeline.xml and present"
       + (f" (missing {missing[:3]} outside {outside[:3]})" if missing or outside else ""))
    ok(not any(PR.blocked(p) for p in man.get("files", [])) and not any(PR.blocked(os.path.join(folder, p)) for p in man.get("files", [])),
       f"{label}: nothing from a reference / private folder")
    # in / out inside the media, V1 contiguous
    over = []
    vtracks = seq.findall("media/video/track")
    ok(len(vtracks) == 3, f"{label}: 3 video tracks (footage, graphics, finished video)")

    def fid_of(c):
        return c.find("file").get("id")
    for tr in seq.findall("media/video/track") + seq.findall("media/audio/track"):
        for c in tr.findall("clipitem"):
            i, o = int(c.find("in").text), int(c.find("out").text)
            st, en = int(c.find("start").text), int(c.find("end").text)
            p = paths[fid_of(c)]
            pi = PR.probe(p)
            if pi["still"]:
                mf = 10 ** 9
            else:
                mf = int(((pi.get("v") or {}).get("dur") or pi["dur"]) * fps + 0.01)
                if not pi.get("v"):
                    mf = max(1, mf)                    # a click shorter than one frame keeps one frame (Premiere plays it whole)
            sp = 1.0
            for par in c.iter("parameter"):
                if par.findtext("parameterid") == "speed":
                    sp = float(par.findtext("value")) / 100
            if i < 0 or o > mf or o <= i or en <= st or abs((o - i) - (en - st) * sp) > 1.01:
                over.append((c.findtext("name"), i, o, mf, st, en))
    ok(not over, f"{label}: every clip's in / out inside its media (and out - in = length x speed)" + (f" {over[:3]}" if over else ""))
    v1 = [(int(c.find("start").text), int(c.find("end").text)) for c in vtracks[0].findall("clipitem")]
    holes = [(a[1], b[0]) for a, b in zip(v1, v1[1:]) if b[0] != a[1]]
    ok(v1 and v1[0][0] == 0 and abs(v1[-1][1] - sdur) <= 1 and not holes,
       f"{label}: V1 = {len(v1)} clips from 0 to {v1[-1][1] if v1 else '?'} (video {sdur}), no hole / overlap" + (f" {holes[:3]}" if holes else ""))
    v3 = vtracks[2].findall("clipitem")
    v3r = [(int(c.find("start").text), int(c.find("end").text)) for c in v3]
    ok(v3 and all(c.findtext("enabled") == "FALSE" for c in v3) and len({fid_of(c) for c in v3}) == 1 and v3r[0][0] == 0
       and v3r[-1][1] == sdur and all(a[1] == b[0] for a, b in zip(v3r, v3r[1:])) and len(v3) == max(1, len(tm)),
       f"{label}: V3 = the finished video, switched off" + (f" (one piece per render part: {len(v3)})" if tm else ""))
    if man.get("edit_copy"):                           # every piece of the finished video comes from its editing copy
        fin_ids = {fid_of(c) for c in v3}
        v2f = {fid_of(c) for c in vtracks[1].findall("clipitem")}
        en = PR._ascii(os.path.splitext(os.path.basename(job.video))[0] + "_edit.mp4")
        ok(v2f <= fin_ids and os.path.basename(paths[next(iter(fin_ids))]).lower() == en.lower(),
           f"{label}: V2 and V3 play the editing copy of the finished video (media/{en})")
    for k, tr in enumerate(vtracks[1].findall("clipitem")):
        if k == 0:
            prev = int(tr.find("end").text); continue
        ok(int(tr.find("start").text) >= prev, f"{label}: V2 graphics never overlap")
        prev = int(tr.find("end").text)
    # audio: stereo pairs, cue placement
    a_tracks = seq.findall("media/audio/track")
    ok(all(t.get("premiereTrackType") == "Stereo" for t in a_tracks), f"{label}: {len(a_tracks)} audio tracks in Premiere's stereo layout")
    lanes = man["tracks"]["audio"]
    ok(lanes and lanes[0]["clips"] >= 1, f"{label}: A1 has the voice / soundtrack ({lanes[0]['name']})")
    if man.get("sound_pass"):
        d = S._j(S.SD(job.sslug, "cues.json"), {}) or {}
        legacy = S._legacy(d)
        want = []
        for c in d.get("cues") or []:
            f = S.sfx_path(c.get("file", ""))
            if f and PR.probe(f) and PR.probe(f)["a"]:
                st = S.cue_start(c, legacy)
                if max(0.0, st) < vdur - 0.02:
                    want.append((os.path.basename(f), frames(max(0.0, st), fps), round(-st if st < 0 else 0.0, 3), c))
        got = []
        for tr in a_tracks:
            for c in tr.findall("clipitem"):
                if c.findtext("sourcetrack/trackindex") == "1":
                    got.append((c.findtext("name"), int(c.find("start").text), int(c.find("in").text), c))
        miss, lvl = [], []
        for name, f0, skip, cue in want:
            hit = [g for g in got if g[0] == name and abs(g[1] - f0) <= 1 and abs(g[2] - frames(skip, fps)) <= 1]
            if not hit:
                miss.append((name, f0)); continue
            val = float(next(p for p in hit[0][3].iter("parameter") if p.findtext("parameterid") == "level").findtext("value"))
            exp = 20 * math.log10(max(float(cue.get("vol", 0.3)) * S._gain(S.sfx_path(cue["file"])), 1e-5)) + float(man.get("sfx_gain_db") or 0)
            got_db = 20 * math.log10(max(val, 1e-6))
            # the start level may already be ducked: sidechaincompress threshold .04 (-28 dB), ratio 4 dips up to .75 x 28 = 21 dB under a
            # full-scale voice (a calm 3D documentary narrator over a pop: 12.9 dB, the LEVELS check against its real stems agrees)
            if not (got_db <= min(exp, 12) + 0.05 and got_db >= min(exp, 12) - 21.5):
                lvl.append((name, round(exp, 1), round(got_db, 1)))
        ok(not miss, f"{label}: all {len(want)} cues of sound/cues.json at their file start (peak-aligned)" + (f" missing {miss[:3]}" if miss else ""))
        ok(not lvl, f"{label}: cue levels = vol x level-match {man.get('sfx_gain_db', 0):+g} dB (the master step, minus the duck)" + (f" {lvl[:3]}" if lvl else ""))
        ok(not man.get("missing_sfx") or ("not on this computer any more" in open(os.path.join(folder, "READ_ME.txt"), encoding="utf-8").read()
                                            and man.get("plain")), f"{label}: {len(man.get('missing_sfx') or [])} missing sound files are named "
                                                                   "in READ_ME and on the page")
    # markers on the timeline, sidecars
    ms = seq.findall("marker")
    ok(all(0 <= int(m.find("in").text) <= sdur for m in ms), f"{label}: {len(ms)} markers inside the video")
    for f in ("READ_ME.txt", "CREDITS.txt"):
        ok(os.path.getsize(os.path.join(folder, f)) > 80, f"{label}: {f} travels with the export")
    rd = open(os.path.join(folder, "READ_ME.txt"), encoding="utf-8").read()
    ok("File > Import" in rd and "Link Media" in rd and "Tested with Premiere Pro 2022 on Windows" in rd and "2020 or newer" not in rd
       and ("DaVinci Resolve" not in rd or "not tested" in rd), f"{label}: READ_ME says how to open it, what was tested, Resolve not tested")
    if man.get("v1") == "rendered" and man["engine"] == "doc3d":
        ok("Do NOT add captions.srt" not in rd and "had no captions" in rd and "titles, dates, clippings" in rd,
           f"{label}: a 3D documentary (no word captions): READ_ME says its 2D layer is in V1 and captions.srt is optional")
    elif man.get("v1") == "rendered":
        ok("Do NOT add captions.srt" in rd or "Your video had no captions" in rd,
           f"{label}: V1 is the finished video - READ_ME says not to add captions.srt (double captions), or that it had none")
    else:
        ok("captions.srt" in rd and "Do NOT add captions.srt" not in rd and "(V2)" not in rd, f"{label}: V1 is clean footage - READ_ME says how captions come back")
    if os.path.exists(os.path.join(folder, "captions.srt")):
        srt = open(os.path.join(folder, "captions.srt"), encoding="utf-8-sig").read()
        ok(re.match(r"1\r?\n\d\d:\d\d:\d\d,\d{3} --> \d\d:\d\d:\d\d,\d{3}\r?\n\S", srt) is not None, f"{label}: captions.srt is a valid SRT")
    return {"label": label, "engine": man["engine"], "seconds": man["seconds"], "MB": round(man["bytes"] / 2**20, 1), "v1": len(v1),
            "v2": len(vtracks[1].findall("clipitem")), "audio_tracks": len(lanes), "markers": len(ms), "notes": man["notes"],
            "tracks": man["tracks"]}


def doc3d_check(folder, label, target):
    """a 3D documentary: V1 = the finished video cut exactly at every shot of its build (hf/doc.json: cuts AND where a dissolve / dip
    begins), nothing on V2 (its 2D layer is in that picture), the voice + the ambient bed of the render on their own tracks"""
    man = json.load(open(os.path.join(folder, "manifest.json"), encoding="utf-8"))
    if man["engine"] != "doc3d":
        return
    seq = ET.parse(os.path.join(folder, "timeline.xml")).getroot().find("sequence")
    fps = int(seq.find("rate/timebase").text)
    job = PR.Job(target)
    d = json.load(open(job.P("hf", "doc.json"), encoding="utf-8"))
    dur = man["duration"]
    want = sorted({frames(float(x["t"]), fps) for x in d["shots"] if 0.05 < float(x["t"]) < dur - 0.05})
    vt = seq.findall("media/video/track")
    got = [int(c.find("start").text) for c in vt[0].findall("clipitem")][1:]
    ok(man["v1"] == "rendered" and len(got) == len(want) and all(abs(a - b) <= 1 for a, b in zip(got, want)),
       f"{label}: V1 = the finished video cut at all {len(want)} shot starts of hf/doc.json (cuts + dissolves / dips)")
    ok(not vt[1].findall("clipitem"), f"{label}: V2 empty (the 2D layer is in the V1 picture)")
    names = [ln["name"] for ln in man["tracks"]["audio"]]
    mix = {m["file"].rsplit("/", 1)[-1] for m in man["mix"]}
    ok(names[0] == "Voice" and any("bed" in f for f in mix), f"{label}: the voice on A1 and the render's ambient bed on its own track ({names[:3]})")
    ok(any(re.search(r"shot changes \(the build's own shot times\)", n) for n in man["notes"]), f"{label}: the notes say V1 follows the build's shots")


def otio_check(folder, label):
    if not os.path.exists(OTIO_PY):
        return None
    code = r'''
import os, sys, urllib.parse
import opentimelineio as otio
xmlp = sys.argv[1]; d = os.path.dirname(xmlp)
def read(p):
    t = otio.adapters.read_from_file(p, adapter_name="fcp_xml")
    if isinstance(t, otio.schema.SerializableCollection):
        t = next(iter(t.find_children(descended_from_type=otio.schema.Timeline) or t))
    return t
def rows(t):
    out = []
    for tr in t.tracks:
        for c in tr.find_clips():
            r = c.trimmed_range_in_parent(); s = c.source_range
            out.append((tr.kind, round(r.start_time.to_seconds(), 3), round(r.end_time_exclusive().to_seconds(), 3), round(s.start_time.to_seconds(), 3)))
    return out
a = read(xmlp)
miss = 0
for tr in a.tracks:
    for c in tr.find_clips():
        u = getattr(c.media_reference, "target_url", "") or ""
        if not os.path.exists(os.path.join(d, urllib.parse.unquote(u))):
            miss += 1
out = xmlp + ".otio.xml"
otio.adapters.write_to_file(a, out, adapter_name="fcp_xml")
b = read(out); os.remove(out)
print("CLIPS", len(rows(a)), "SAME", rows(a) == rows(b), "MISSING", miss, "DUR", round(a.duration().to_seconds(), 3))
'''
    r = subprocess.run([OTIO_PY, "-c", code, os.path.join(folder, "timeline.xml")], capture_output=True, text=True, timeout=600)
    m = re.search(r"CLIPS (\d+) SAME (\w+) MISSING (\d+) DUR ([\d.]+)", r.stdout)
    ok(m is not None and m.group(2) == "True" and m.group(3) == "0",
       f"{label}: OpenTimelineIO re-reads it ({m.group(1) if m else '?'} clips, round trip identical, every file found)" + ("" if m else f" {r.stderr[-300:]}"))
    return m and int(m.group(1))


def zip_check(folder, label):
    """small exports: the zip on disk and the streamed one are opened and tested. Big ones (a 20-min video): only the streamed zip,
    never held in memory or written to disk - its size and its central directory (entry count) are checked from the stream's tail"""
    files = sorted(os.path.relpath(os.path.join(dp, f), folder).replace("\\", "/") for dp, _, fs in os.walk(folder) for f in fs)
    total = sum(os.path.getsize(os.path.join(folder, *f.split("/"))) for f in files)
    t0 = time.time()
    if total < 300 * 2**20 and shutil.disk_usage(os.path.dirname(folder)).free > 2 * total + 400 * 2**20:
        z = PR.make_zip(folder, folder + ".zip")
        zt = time.time() - t0
        with zipfile.ZipFile(z) as zf:
            names = sorted(n.split("/", 1)[1] for n in zf.namelist())
            ok(zf.testzip() is None and names == files, f"{label}: zip on disk holds the {len(files)} files ({os.path.getsize(z) / 2**20:.0f} MB, {zt:.1f} s)")
        os.remove(z)
        b = io.BytesIO()
        for chunk in PR.stream_zip(folder, chunk=2**20):
            b.write(chunk)
        with zipfile.ZipFile(b) as zf:
            ok(zf.testzip() is None and sorted(n.split("/", 1)[1] for n in zf.namelist()) == files, f"{label}: the streamed zip (page download) is valid too")
        return round(zt, 1)
    n, tail = 0, b""
    for chunk in PR.stream_zip(folder):
        n += len(chunk); tail = (tail + chunk)[-2**20:]
    zt = time.time() - t0
    e = tail.rfind(b"PK\x05\x06")
    entries = int.from_bytes(tail[e + 10:e + 12], "little") if e >= 0 else -1
    if entries == 0xFFFF:                              # zip64: the count lives in the zip64 end record
        z64 = tail.rfind(b"PK\x06\x06")
        entries = int.from_bytes(tail[z64 + 32:z64 + 40], "little") if z64 >= 0 else -1
    ok(entries == len(files) and total <= n < total + len(files) * 400 + 2**16,
       f"{label}: the streamed zip (page download) holds the {len(files)} files ({n / 2**30:.2f} GB streamed in {zt:.1f} s, nothing written to disk)")
    return round(zt, 1)


# ------------------------------------------------------------------ reading timeline.xml the way Premiere plays it
def _xml(folder):
    root = ET.parse(os.path.join(folder, "timeline.xml")).getroot()
    seq = root.find("sequence")
    files = {f.get("id"): os.path.normpath(os.path.join(folder, unquote(f.findtext("pathurl")))) for f in root.iter("file") if len(f)}
    return seq, files, int(seq.find("rate/timebase").text)


def _param(c, pid):
    p = next((p for p in c.iter("parameter") if p.findtext("parameterid") == pid), None)
    if p is None:
        return None, []
    if pid == "center":
        v = p.find("value")
        val = (float(v.findtext("horiz")), float(v.findtext("vert")))
        keys = [(int(k.findtext("when")), (float(k.find("value").findtext("horiz")), float(k.find("value").findtext("vert"))))
                for k in p.findall("keyframe")]
    else:
        val = float(p.findtext("value"))
        keys = [(int(k.findtext("when")), float(k.findtext("value"))) for k in p.findall("keyframe")]
    return val, keys


def _at(val, keys, when):
    """a parameter at a source frame: linear between keyframes (Premiere's default), the end keys outside them"""
    if not keys:
        return val
    if when <= keys[0][0]:
        return keys[0][1]
    for (a, va), (b, vb) in zip(keys, keys[1:]):
        if a <= when <= b:
            u = (when - a) / (b - a) if b > a else 1.0
            return tuple(x + (y - x) * u for x, y in zip(va, vb)) if isinstance(va, tuple) else va + (vb - va) * u
    return keys[-1][1]


def _gray(path, t, w, h):
    import numpy as np
    r = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{max(0.0, t):.4f}", "-i", path, "-frames:v", "1", "-vf", f"scale={w}:{h}:flags=area",
                        "-f", "rawvideo", "-pix_fmt", "gray", "-"], capture_output=True)
    a = np.frombuffer(r.stdout, np.uint8)
    return a.reshape(h, w).astype(np.float32) if len(a) == w * h else None


def _ncc(a, b):
    import numpy as np
    a = a - a.mean(); b = b - b.mean()
    return float((a * b).sum() / (np.sqrt((a * a).sum() * (b * b).sum()) + 1e-6))


def _crop(c, when=None):
    """a clip's Crop (left, right, top, bottom %) at a source frame, None = no Crop (a V2 piece cut to a bar of a box layout, a V1
    clip cut to its box)"""
    vals = [_param(c, k) for k in ("left", "right", "top", "bottom")]
    if any(v is None for v, _ in vals):
        return None
    out = tuple(_at(v, ks, when) if when is not None else v for v, ks in vals)
    return out if when is not None or any(x > 0.01 for x in out) or any(ks for _, ks in vals) else None


def camera_check(folder, label, n_samples=16):
    """frames of the finished video vs V1 as Premiere draws it: the clip's own frame, scaled and moved by the XML's Scale / Center (and
    their keyframes) - the XML's framing must beat 7 % bigger / smaller and the old static fill. A V2 piece cut to a bar (Crop) leaves
    V1 visible in the box: those frames are compared too, inside what V1's own Crop shows"""
    import numpy as np, cv2
    seq, files, fps = _xml(folder)
    sc_ = seq.find("media/video/format/samplecharacteristics")
    W, H = int(sc_.find("width").text), int(sc_.find("height").text)
    vt = seq.findall("media/video/track")
    final = files[vt[2].find("clipitem/file").get("id")]
    v2 = [(int(c.find("start").text), int(c.find("end").text)) for c in vt[1].findall("clipitem") if _crop(c) is None]
    clips = [c for c in vt[0].findall("clipitem") if files[c.find("file").get("id")] != final
             and not (PR.probe(files[c.find("file").get("id")]) or {}).get("still")]
    moving = [c for c in clips if _param(c, "scale")[1] or abs((_param(c, "scale")[0] or 100) - 100) > 0.5 or _param(c, "center")[0]]
    if not moving:
        return None
    cand = []
    for c in clips:
        st, en = int(c.find("start").text), int(c.find("end").text)
        for u in (0.3, 0.8):
            F = st + int((en - st) * u)
            if en - st >= 4 and not any(a - 2 <= F < b + 2 for a, b in v2):
                cand.append((F, c))
    if not cand:
        return None
    pick = [cand[int(i * len(cand) / min(n_samples, len(cand)))] for i in range(min(n_samples, len(cand)))]
    q = 180.0 / W
    tm = json.load(open(os.path.join(folder, "manifest.json"), encoding="utf-8")).get("parts_timemap") or []
    at_fin = lambda t: t if not tm else t - max((s for s, _ in tm if s <= t + 1e-6), default=0.0) + dict(map(tuple, tm)).get(
        max((s for s, _ in tm if s <= t + 1e-6), default=0.0), 0.0)        # a video rendered in parts: where that moment is in it
    Wq, Hq = int(W * q), int(H * q)
    res, beat_static, n_static = [], 0, 0
    for F, c in pick:
        src = files[c.find("file").get("id")]
        inf = PR.probe(src)["v"]
        sw, sh = inf["w"], inf["h"]
        st, i0 = int(c.find("start").text), int(c.find("in").text)
        when = i0 + (F - st)
        sv, sk = _param(c, "scale"); cv, ck = _param(c, "center")
        s = _at(sv if sv is not None else 100.0, sk, when)
        hz, vv = _at(cv or (0.0, 0.0), ck, when)
        fin = _gray(final, at_fin(F / fps), Wq, Hq)
        big = _gray(src, when / fps, int(sw * q * 1.6) // 2 * 2, int(sh * q * 1.6) // 2 * 2)
        if fin is None or big is None:
            continue

        def draw(sc, h_, v_):
            w_, hh = max(2, int(round(sw * sc / 100 * q))), max(2, int(round(sh * sc / 100 * q)))
            img = cv2.resize(big, (w_, hh), interpolation=cv2.INTER_AREA)
            cx, cy = (W / 2 + h_ * sw) * q, (H / 2 + v_ * sh) * q
            x0, y0 = int(round(cx - w_ / 2)), int(round(cy - hh / 2))
            out = np.zeros((Hq, Wq), np.float32)
            ax, ay, bx, by = max(0, x0), max(0, y0), min(Wq, x0 + w_), min(Hq, y0 + hh)
            if bx > ax and by > ay:
                out[ay:by, ax:bx] = img[ay - y0:by - y0, ax - x0:bx - x0]
            return out
        cr = _crop(c, when)
        m = None                                       # a clip cut to its box: compared where Premiere shows it (its own Crop)
        if cr is not None:
            w_, hh = sw * s / 100 * q, sh * s / 100 * q
            cx, cy = (W / 2 + hz * sw) * q, (H / 2 + vv * sh) * q
            mx0, mx1 = int(round(cx - w_ / 2 + cr[0] / 100 * w_)), int(round(cx + w_ / 2 - cr[1] / 100 * w_))
            my0, my1 = int(round(cy - hh / 2 + cr[2] / 100 * hh)), int(round(cy + hh / 2 - cr[3] / 100 * hh))
            m = (slice(max(0, my0 + 1), min(Hq, my1 - 1)), slice(max(0, mx0 + 1), min(Wq, mx1 - 1)))
            if m[0].stop - m[0].start < 8 or m[1].stop - m[1].start < 8:
                continue
        nc = (lambda a, b: _ncc(a[m], b[m])) if m else _ncc
        fill = max(W / sw, H / sh) * 100
        e = nc(fin, draw(s, hz, vv))
        alt = max(nc(fin, draw(s * 1.07, hz * 1.07, vv * 1.07)), nc(fin, draw(s / 1.07, hz / 1.07, vv / 1.07)))
        res.append(e >= alt - 0.004)
        if abs(s - fill) / fill > 0.02 or abs(hz) > 0.004 or abs(vv) > 0.004:
            n_static += 1
            beat_static += e > nc(fin, draw(fill, 0.0, 0.0))
    good = sum(res)
    ok(res and good >= 0.8 * len(res), f"{label}: CAMERA - V1's Scale / Center match the finished frame in {good} of {len(res)} frames "
                                       "(better than 7 % bigger or smaller)")
    if n_static:
        ok(beat_static >= 0.8 * n_static, f"{label}: CAMERA - on the {n_static} zoomed / moved frames the XML beats a static fill in {beat_static}")
    return good, len(res)


def frozen_graphics_check(folder, label, target):
    """FROZEN GRAPHICS (a member's report: count-ups looked stuck in Premiere): tools/premiere_rebuild.py rebuilds the picture Premiere
    shows from timeline.xml - the top enabled clip at every frame, its media frame, its Scale / Center keyframes - and compares it with
    the finished video at the same moment (a long-form video rendered in parts: where that moment really is in it, measured on the
    parts' own renders). Fails on a frozen picture, a missing graphic, a piece of the finished video showing another moment, a piece
    that does not start on a keyframe (real-time playback holds the picture while the hidden frames decode) or a timed graphic of the
    build page that V2 leaves out."""
    import premiere_rebuild as RB
    t0 = time.time()
    r = RB.check(folder, target, say=lambda *a: None)
    sec = time.time() - t0
    ok(not r["frozen"], f"{label}: FROZEN GRAPHICS - the rebuilt picture never holds while the finished video moves ({r['frames']} frames "
                        f"compared, every {r['step']}, {sec:.0f} s)" + (f" FROZEN {r['frozen'][:3]}" if r["frozen"] else ""))
    ok(not r["missing"], f"{label}: FROZEN GRAPHICS - no title / card / count-up / transition missing (rebuilt = finished video)"
       + (f" MISSING {r['missing'][:3]}" if r["missing"] else ""))
    ok(not r["offset"], f"{label}: FROZEN GRAPHICS - every piece of the finished video shows the moment the voice and V1 are at"
       + (f" OFFSET {len(r['offset'])} frames, first {r['offset'][0]}" if r["offset"] else ""))
    ok(not r["stall"], f"{label}: FROZEN GRAPHICS - every piece of the finished video starts on a keyframe, keyframes <= 0.5 s apart"
       + (f" STALL {r['stall'][:3]}" if r["stall"] else ""))
    ok(not r["page"], f"{label}: FROZEN GRAPHICS - every timed graphic of the build page lies on V2 for its whole time on screen"
       + (f" PAGE {r['page'][:3]}" if r["page"] else ""))
    lf = json.load(open(os.path.join(folder, "manifest.json"), encoding="utf-8")).get("engine") == "long-form"
    # a V2 piece cut to a bar of a box layout (Crop) leaves V1 visible in the box: only full-frame pieces hide it (the rebuild counts
    # every piece)
    seq, _, fps = _xml(folder)
    v2c = seq.findall("media/video/track")[1].findall("clipitem")
    if any(_crop(c) is not None for c in v2c):
        sdur = int(seq.findtext("duration"))
        fw = sorted((int(c.find("start").text), int(c.find("end").text)) for c in v2c if c.findtext("enabled") != "FALSE" and _crop(c) is None)
        got, t_ = 0, 0
        for x, y in fw:
            x = max(x, t_)
            if y > x:
                got += y - x; t_ = y
        r = dict(r, v2_share=round(got / max(1, sdur), 3), v2_longest=round(max([y - x for x, y in fw] or [0]) / max(1, sdur), 3),
                 v2_note=f" - full frame; {len(v2c) - len(fw)} more pieces cut to a bar (Crop, V1 visible in the box), all pieces "
                         f"{r['v2_share'] * 100:.0f} %")
    ok(r.get("v1_kind") == "rendered" or r["v2_longest"] <= 0.6 and (r["v2_share"] <= 0.9 or lf),
       f"{label}: V2 covers {r['v2_share'] * 100:.0f} % of the timeline{r.get('v2_note', '')}, its longest piece {r['v2_longest'] * 100:.0f} % (V1 "
       f"{r.get('v1_kind')}) - never ~all of it over clean footage (a device that stays on screen is on V2 only while it moves; a "
       "long-form video with a template on every shot may cover more, in pieces)")
    return r


def planted_check(folder, label, target, tmp):
    """the FROZEN GRAPHICS check catches what it is for: a copy of a good export's timeline with its graphics track switched off and
    one clean clip held on a single frame (speed 0: what a stuck decoder shows) must report the graphics as missing and the clip as
    frozen (the copy reads the export's own media, nothing is re-encoded)"""
    import premiere_rebuild as RB
    seq_xml = open(os.path.join(folder, "timeline.xml"), encoding="utf-8").read()
    root = ET.fromstring(seq_xml)
    seq = root.find("sequence")
    vt = seq.findall("media/video/track")
    files = {f.get("id"): f for f in root.iter("file") if len(f)}
    v2 = vt[1].findall("clipitem")
    fps = int(seq.find("rate/timebase").text)
    clean = [c for c in vt[0].findall("clipitem") if not files[c.find("file").get("id")].findtext("name").lower().endswith((".jpg", ".jpeg", ".png", ".webp", ".bmp"))
             and files[c.find("file").get("id")].findtext("pathurl") != files[vt[2].find("clipitem/file").get("id")].findtext("pathurl")
             and int(c.find("end").text) - int(c.find("start").text) >= 2 * fps]
    if not v2 or not clean:
        return None
    import numpy as np, cv2

    def moving(c):                                    # how much the clip's own footage moves (median 8 x 8 block, 0.3 s apart)
        p = os.path.normpath(os.path.join(folder, unquote(files[c.find("file").get("id")].findtext("pathurl"))))
        m = (int(c.find("in").text) + (int(c.find("end").text) - int(c.find("start").text)) / 2) / fps
        a, b = _gray(p, m, 96, 54), _gray(p, m + 0.3, 96, 54)
        return 0.0 if a is None or b is None else float(np.median(cv2.resize(np.abs(a - b), (8, 8), interpolation=cv2.INTER_AREA)))
    win = [(int(c.find("start").text), int(c.find("end").text)) for c in v2]

    def bare(c):                                      # the part of the clip no graphic covers (the finished video shows this footage)
        a, b = int(c.find("start").text), int(c.find("end").text)
        return (b - a) - sum(max(0, min(b, y) - max(a, x)) for x, y in win)
    clean = [c for c in clean if bare(c) >= 0.8 * (int(c.find("end").text) - int(c.find("start").text))]
    scored = sorted(((moving(c), c) for c in sorted(clean, key=lambda c: int(c.find("start").text) - int(c.find("end").text))[:12]),
                    key=lambda x: -x[0])
    if not scored or scored[0][0] < 2.0:
        return None                                   # nothing moves enough here for a held frame to show: another export
    for c in v2:
        c.find("enabled").text = "FALSE"
    hold = scored[0][1]
    for par in hold.iter("parameter"):                # held: no camera move on it either - the picture stands still
        for k in par.findall("keyframe"):
            par.remove(k)
    hold.append(ET.fromstring("<filter><effect><name>Time Remap</name><effectid>timeremap</effectid><effectcategory>motion</effectcategory>"
                              "<effecttype>motion</effecttype><mediatype>video</mediatype><parameter><parameterid>speed</parameterid>"
                              "<name>speed</name><value>0</value></parameter></effect></filter>"))
    cp = os.path.join(tmp, "planted_" + re.sub(r"[^\w-]+", "_", label))
    os.makedirs(cp, exist_ok=True)
    rel = os.path.relpath(folder, cp).replace("\\", "/")
    for f in files.values():                          # the copy points at the export's own media
        f.find("pathurl").text = rel + "/" + f.findtext("pathurl")
    open(os.path.join(cp, "timeline.xml"), "w", encoding="utf-8").write('<?xml version="1.0" encoding="UTF-8"?>\n<!DOCTYPE xmeml>\n' + ET.tostring(root, encoding="unicode"))
    shutil.copy(os.path.join(folder, "manifest.json"), cp)
    r = RB.check(cp, target, say=lambda *a: None)
    t0, t1 = int(hold.find("start").text) / fps, int(hold.find("end").text) / fps
    ok(any(x["t0"] < t1 and x["t1"] > t0 for x in r["frozen"]) and r["missing"],
       f"{label}: FROZEN GRAPHICS check catches a planted fault - graphics track off -> {len(r['missing'])} stretches MISSING in the "
       f"pixels alone ({len(r['page'])} page graphics); '{hold.findtext('name')[:30]}' held on one frame -> FROZEN "
       f"{[(x['t0'], x['t1']) for x in r['frozen']][:2]}")
    # one graphic late: its V2 piece starts up to 1 s after it (a count-up whose first second is missing) - the pixels alone must see it
    root2 = ET.fromstring(seq_xml)
    v2b = root2.find("sequence").findall("media/video/track")[1].findall("clipitem")
    seen = [c for c in v2b if any(x["t0"] < int(c.find("end").text) / fps and x["t1"] > int(c.find("start").text) / fps for x in r["missing"])]
    big = max(seen or v2b, key=lambda c: int(c.find("end").text) - int(c.find("start").text))   # one the pixels saw missing above (a
    #                                                                                               thin ring may be too faint for them)
    a, b = int(big.find("start").text), int(big.find("end").text)
    late = min(fps, (b - a) // 2)
    ok(late >= 0.4 * fps, f"{label}: a V2 piece long enough to plant a late start in ({(b - a) / fps:.2f} s)")
    if late >= 0.4 * fps:
        for k_ in ("start", "in"):
            big.find(k_).text = str(int(big.find(k_).text) + late)
        for f in {f.get("id"): f for f in root2.iter("file") if len(f)}.values():
            f.find("pathurl").text = rel + "/" + f.findtext("pathurl")
        cp2 = cp + "_late"
        os.makedirs(cp2, exist_ok=True)
        open(os.path.join(cp2, "timeline.xml"), "w", encoding="utf-8").write('<?xml version="1.0" encoding="UTF-8"?>\n<!DOCTYPE xmeml>\n' + ET.tostring(root2, encoding="unicode"))
        shutil.copy(os.path.join(folder, "manifest.json"), cp2)
        r2 = RB.check(cp2, target, say=lambda *a: None, pages=False)
        ok(any(x["t0"] < (a + late) / fps and x["t1"] > a / fps for x in r2["missing"]),
           f"{label}: FROZEN GRAPHICS check catches a graphic whose V2 piece starts {late / fps:.2f} s late ('{big.findtext('name')[:30]}' "
           f"at {a / fps:.2f} s) in the pixels alone -> MISSING {[(x['t0'], x['t1']) for x in r2['missing']][:3]}")
    return r


def fresh_targets(skip):
    """real projects of this PC whose build pages and clean clips are still there (V1 = the clean clips, V2 read from the page - the
    case a member exports right after making a video): the newest long-form, facecam / Head Cast and short. ({group: target}, notes)"""
    best, notes = {}, []
    for d in sorted(os.listdir(PR.PROJ)) if os.path.isdir(PR.PROJ) else []:
        if d in skip or d.startswith(("_pt_", SYN)) or re.search(r"_p\d+$", d) or not os.path.isdir(os.path.join(PR.PROJ, d)):
            continue
        try:
            job = PR.Job(d)
            eng = job.engine()
        except (PR.ExportError, Exception):             # noqa: BLE001 - no finished video, an unreadable project
            continue
        if eng == "long-form":
            builds = [b[0] for b in PR._lf_builds(job, 1e9)]
            fresh = builds and all(os.path.isfile(os.path.join(b, "hf", "index.html")) for b in builds) and any(
                f.startswith("s") and f.endswith(".mp4") for b in builds for f in (os.listdir(os.path.join(b, "hf", "media"))
                                                                                   if os.path.isdir(os.path.join(b, "hf", "media")) else []))
            grp = "long-form"
        elif eng in ("facecam", "headcast"):
            fresh, grp = os.path.isfile(job.P("face.mp4")) and os.path.isfile(job.P("hf_short", "index.html")), "facecam / Head Cast"
        elif eng == "shorts":
            fresh, grp = os.path.isfile(job.P("hf_short", "index.html")) and os.path.isfile(job.P("hf_short", "media", "s00.mp4")), "short"
        else:
            continue
        if fresh:
            m = os.path.getmtime(job.video)
            if grp not in best or m > best[grp][0]:
                best[grp] = (m, d)
    for g in ("long-form", "facecam / Head Cast", "short"):
        if g not in best:
            notes.append(f"FROZEN GRAPHICS on a real {g} with its build page: skipped - no such project on this PC (its clips / build were cleaned)")
    return {g: d for g, (m, d) in best.items()}, notes


def v2_devices_check(folder, label, target):
    """a short with its build page: every graphic element of the page and every shorts.json device lies on V2"""
    job = PR.Job(target)
    pg = job.P("hf_short", "index.html")
    if job.engine() != "shorts" or not os.path.isfile(pg):
        return
    seq, files, fps = _xml(folder)
    v2 = [(int(c.find("start").text) / fps, int(c.find("end").text) / fps) for c in seq.findall("media/video/track")[1].findall("clipitem")]
    info = PR.probe(job.video)
    ctx = type("C", (), {"w": info["v"]["w"], "h": info["v"]["h"]})()
    page = PR.Page.load(pg, ctx)
    els = [e for e in page.els if "clip" in e.cls and e.tag != "audio" and e.win() and 0.04 < e.win()[1] < 0.85 * info["dur"]
           and not re.fullmatch(r"w\d+[iv]?", e.id or "")]
    miss = [(e.id, e.win()) for e in els if not any(a - 0.05 <= e.win()[0] < b for a, b in v2)]
    ok(not miss, f"{label}: V2 - all {len(els)} graphic elements of the short's page are on V2" + (f" missing {miss[:4]}" if miss else ""))
    sj = PR._j(job.P("shorts.json")) or {}
    W = S._words(job.sslug)
    from studio.shorts import when
    devs, out = [d for d in sj.get("devices") or [] if d.get("type") not in ("punch", "blurbox", "freeze")], []
    for d in devs:
        try:
            t = d["t"] if isinstance(d.get("t"), (int, float)) else when(d.get("at"), W)
        except SystemExit:
            continue
        if not any(a - 0.05 <= t < b for a, b in v2):
            out.append((d["type"], round(t, 2)))
    ok(not out, f"{label}: V2 - every shorts.json device ({len(devs)}) has its picture on V2" + (f" missing {out[:4]}" if out else ""))


def _render_lanes(folder, man, total):
    """every enabled audio clip of timeline.xml rendered (16 kHz mono) with its level and keyframes, summed per mix group"""
    import numpy as np
    seq, files, fps = _xml(folder)
    grp = [(m["file"].replace("\\", "/"), round(m["t0"] * fps), m["grp"]) for m in man["mix"]]
    sr, n = 16000, int(total * 16000) + 1
    out = {}
    for tr in seq.findall("media/audio/track"):
        for c in tr.findall("clipitem"):
            if c.findtext("sourcetrack/trackindex") != "1" or c.findtext("enabled") == "FALSE":
                continue
            path = files[c.find("file").get("id")]
            rel = os.path.relpath(path, folder).replace("\\", "/")
            st, en, i0 = int(c.find("start").text), int(c.find("end").text), int(c.find("in").text)
            g = next((v for f, t0, v in grp if f == rel and abs(t0 - st) <= 1), "other")
            y = S._decode(path, sr, ss=i0 / fps, t=(en - st) / fps)
            if not len(y):
                continue
            val, keys = _param(c, "level")
            tt = np.arange(len(y)) / sr
            if keys:
                env = np.interp(tt, np.array([(w - i0) / fps for w, _ in keys]), np.array([v for _, v in keys]))
            else:
                env = np.full(len(y), val, np.float32)
            a = int(st / fps * sr)
            b = min(n, a + len(y))
            buf = out.setdefault(g, np.zeros(n, np.float32))
            buf[a:b] += (y * env)[:b - a]
    return out


def mix_check(src_slug, tmp):
    """the sound levels against a real mix (see the module docstring)"""
    import numpy as np
    try:
        j0 = PR.Job(src_slug)
    except PR.ExportError:
        return
    if not j0.pre or not os.path.isfile(S.SD(j0.sslug, "cues.json")):
        print(f"== LEVELS {src_slug}: skipped (no sound pass here)"); return
    print(f"== LEVELS against a real mix of a copy of {src_slug}")
    slug = "_pt_mix_" + re.sub(r"[^\w-]+", "_", src_slug)[:30]
    d = os.path.join(PR.PROJ, slug)
    shutil.rmtree(d, ignore_errors=True)
    heavy = ("pool", "src", "rushes", "clips", "premiere", "media", "matte", "broll", "cutaways", "out", "check", "preview", "hf_parts", "parts")

    def ign(dp, names):
        return [x for x in names if x in heavy or x.lower().endswith((".mp4", ".mov", ".webm", ".m4v", ".glb", ".gltf", ".hdr", ".exr", ".png",
                                                                           ".jpg", ".jpeg", ".bin", ".ktx2", ".webp")) or x.startswith("stem_")
                or x in ("music_bed.wav", "duck_gate.wav")]
    shutil.copytree(j0.P(), d, ignore=ign)
    os.makedirs(os.path.join(d, "out"))
    pre = os.path.join(d, "out", os.path.basename(j0.pre))
    PR._link(j0.pre, pre)
    cj = os.path.join(d, "sound", "cues.json")
    dd = json.load(open(cj, encoding="utf-8"))
    lib = sorted(f for f in os.listdir(S.SFX) if f.endswith(".wav"))
    swapped = 0
    for c in dd.get("cues") or []:
        if not S.sfx_path(c.get("file", "")):
            kind = str(c.get("file", "")).split("-")[0]
            c["file"] = next((f for f in lib if f.startswith(kind + "-")), lib[0]); swapped += 1
    json.dump(dd, open(cj, "w", encoding="utf-8"), indent=1)
    mdir = os.path.join(tmp, "music_standin")
    os.makedirs(mdir, exist_ok=True)
    if dd.get("music"):                              # a stand-in bed with the file name the cues ask for (the real one may not be on this PC)
        _ff("-f", "lavfi", "-i", "sine=frequency=220:duration=40", "-f", "lavfi", "-i", "anoisesrc=color=pink:amplitude=0.25:duration=40",
            "-filter_complex", "[0][1]amix=inputs=2,volume=0.6,aformat=channel_layouts=stereo", "-b:a", "192k", os.path.join(mdir, dd["music"]["file"]))
    old = (S.MUSIC, S._save_peaks)
    S.MUSIC, S._save_peaks = mdir, (lambda: None)
    try:
        stem = re.sub(r"\.mp4$", "", os.path.basename(pre))
        final = S.apply(slug, pre, out=os.path.join(d, "out", stem + "_sd.mp4"), stems=True)
        out = os.path.join(tmp, slug + "_export")
        man = PR.export(slug, out=out, force=True, quiet=True)
        total = PR.probe(final)["dur"]
        lanes = _render_lanes(out, man, total)
        sr = 16000
        stems = {g: S._decode(S.SD(slug, f"stem_{nm}.wav"), sr) for g, nm in (("render", "voice"), ("cues", "fx"), ("bed", "music"))
                 if os.path.isfile(S.SD(slug, f"stem_{nm}.wav"))}
        yf = S._decode(final, sr)
        n = min([len(yf)] + [len(v) for v in stems.values()])
        mixsum = sum(v[:n] for v in stems.values())

        def db(y, a, b):
            return 20 * np.log10(np.sqrt(np.mean(np.square(y[a:b], dtype=np.float64))) + 1e-9)

        def wins(ref, floor):
            step = int(0.4 * sr)
            return [(a, a + step, db(ref, a, a + step)) for a in range(0, n - step, step) if db(ref, a, a + step) > floor]
        master = float(np.median([db(yf, a, b) - r for a, b, r in wins(mixsum, -45)]))
        print(f"  the mix's own master step (finished vs the sum of its stems): {master:+.1f} dB; the export measured "
              f"{man.get('master_db')} dB ({swapped} library sounds swapped for ones on this PC)")
        for g, y in stems.items():
            x = lanes.get(g)
            if x is None:
                ok(not [m for m in man["mix"] if m["grp"] == g and m["on"]], f"{src_slug}: LEVELS - no '{g}' layer on the timeline, none expected")
                continue
            diffs = [db(x, a, b) - r - master for a, b, r in wins(y, -50)]
            if len(diffs) < 3:
                continue
            md = float(np.median(diffs))
            ok(abs(md) <= 1.0, f"{src_slug}: LEVELS - {dict(render='voice / render layers', cues='sound effects', bed='music bed')[g]} in Premiere "
                               f"{md:+.1f} dB from the finished mix (median of {len(diffs)} windows)")
    finally:
        S.MUSIC, S._save_peaks = old
        shutil.rmtree(d, ignore_errors=True)


def refusal_checks(tmp):
    """a competitor's reference / a source is never exported; one export folder per video; two builds at once do not clobber"""
    print("== refusals, one folder per video, two builds at once")
    d = os.path.join(PR.PROJ, "_pt_ref")
    shutil.rmtree(d, ignore_errors=True)
    for sub in ("ref", "out", "src"):
        os.makedirs(os.path.join(d, sub))
    for p in (os.path.join(d, "ref", "ref.mp4"), os.path.join(d, "out", "short.mp4"), os.path.join(d, "src", "c1.mp4")):
        _ff("-f", "lavfi", "-i", "testsrc=size=320x568:rate=30:duration=3", "-f", "lavfi", "-i", "sine=duration=3", "-shortest",
            "-c:v", "libx264", "-preset", "ultrafast", "-pix_fmt", "yuv420p", "-c:a", "aac", p)
    shutil.copy(os.path.join(d, "out", "short.mp4"), os.path.join(d, "out", "short_sd.mp4"))
    try:
        for bad in ("_pt_ref/ref/ref.mp4", "projects/_pt_ref/src/c1.mp4", os.path.join(d, "ref", "ref.mp4")):
            try:
                PR.export(bad, out=os.path.join(tmp, "refx"), force=True, quiet=True)
                refused = False
            except PR.ExportError:
                refused = True
            ok(refused and not os.path.exists(os.path.join(tmp, "refx")), f"refused: {bad} (a reference / source is never exported)")
        a, b = PR.Job("_pt_ref/out/short.mp4"), PR.Job("_pt_ref/out/short_sd.mp4")
        ok(PR._folder(a) != PR._folder(b), f"one export folder per video ({os.path.basename(PR._folder(a))} / {os.path.basename(PR._folder(b))})")
        errs, mans = [], []

        def run():
            try:
                mans.append(PR.export("_pt_ref/out/short_sd.mp4", force=True, quiet=True))
            except Exception as e:                    # noqa: BLE001
                errs.append(repr(e))
        th = [threading.Thread(target=run) for _ in range(2)]
        for t in th:
            t.start()
        for t in th:
            t.join()
        f = PR._folder(b)
        ok(not errs and len(mans) == 2 and os.path.isfile(os.path.join(f, "timeline.xml")) and not os.path.exists(f + ".lock")
           and not [e for e in os.listdir(os.path.dirname(f)) if ".building-" in e],
           "two builds of one video at once: both finish, one waits for the other (no clobbered temp folder)" + (f" {errs}" if errs else ""))
    finally:
        shutil.rmtree(d, ignore_errors=True)


def free_space_check(tmp):
    """tools/free_space.py on an export: the Premiere folder goes (rebuildable), a hard-linked clip is counted once and only when all its
    links go"""
    print("== free_space.py and the exports")
    sys.path.insert(0, os.path.join(ROOT, "tools"))
    import free_space as FS
    d = os.path.join(tmp, "fs_proj")
    os.makedirs(os.path.join(d, "pool")); os.makedirs(os.path.join(d, "out", "premiere", "x_premiere", "media"))
    blob = os.urandom(3 * 2**20)
    open(os.path.join(d, "pool", "clip.mp4"), "wb").write(blob)
    PR._link(os.path.join(d, "pool", "clip.mp4"), os.path.join(d, "out", "premiere", "x_premiere", "media", "clip.mp4"))
    open(os.path.join(d, "out", "final.mp4"), "wb").write(b"x" * 1000)
    open(os.path.join(d, "pool", "shared.mp4"), "wb").write(blob)
    PR._link(os.path.join(d, "pool", "shared.mp4"), os.path.join(tmp, "elsewhere.mp4"))   # linked from outside: deleting it frees nothing
    paths = FS.plan(d, time.time())
    ok(os.path.join(d, "out", "premiere") in paths and os.path.join(d, "out", "final.mp4") not in paths,
       "free_space deletes out/premiere (rebuildable) and keeps the final video")
    got = FS.freed(paths)
    ok(got == len(blob), f"free_space counts a clip linked into an export once ({got / 2**20:.1f} MB, not 6 or 9 MB) and not one still linked elsewhere")
    open(os.path.join(d, "out", "premiere", "y.lock"), "w").write("1")
    ok(os.path.join(d, "out", "premiere") not in FS.plan(d, time.time()), "free_space leaves an export alone while it is being built")


# ------------------------------------------------------------------ synthetic long-form that still has its source clips
def _ff(*a):
    subprocess.run(["ffmpeg", "-v", "error", "-y", *a], check=True)


def make_synthetic():
    src = os.path.join(PR.PROJ, "test-45s-v2-786a")
    if not os.path.exists(os.path.join(src, "plan.json")):
        return None
    d = os.path.join(PR.PROJ, SYN)
    shutil.rmtree(d, ignore_errors=True)
    os.makedirs(os.path.join(d, "out")); os.makedirs(os.path.join(d, "media")); os.makedirs(os.path.join(d, "hf", "media")); os.makedirs(os.path.join(d, "hf", "audio"))
    plan = json.load(open(os.path.join(src, "plan.json"), encoding="utf-8"))
    reg = json.load(open(os.path.join(src, "sources.json"), encoding="utf-8"))
    words = json.load(open(os.path.join(src, "words.json"), encoding="utf-8"))
    PR._link(os.path.join(src, "voice.mp3"), os.path.join(d, "voice.mp3"))
    words["audio"] = os.path.join(d, "voice.mp3")
    json.dump(words, open(os.path.join(d, "words.json"), "w", encoding="utf-8"))
    PR._link(os.path.join(src, "out", "test-45s-v2-786a.mp4"), os.path.join(d, "out", SYN + ".mp4"))   # read only: a hard link, no copy
    shots = plan["shots"]
    plan["motion"] = True
    reg["5"].update(kind="image", file="media/shot_5.jpg")
    reg.pop("6", None)                                 # shot 6: no file = a card (graphic)
    shots[6]["template"] = {"type": "kinetic_tag", "text": "SELFTEST"}
    json.dump(plan, open(os.path.join(d, "plan.json"), "w", encoding="utf-8"), indent=1)
    json.dump(reg, open(os.path.join(d, "sources.json"), "w", encoding="utf-8"), indent=1)
    total = words["duration"] + 0.4
    for k, s in enumerate(shots):
        sid = s["id"]; en = shots[k + 1]["start"] if k + 1 < len(shots) else total
        need = 0.3 + (en - s["start"] + (0.42 if k else 0)) + 0.6
        if sid in (1, 2, 3, 7, 8):                     # normalised clips (hf/media/s<id>.mp4, 1080p30)
            _ff("-f", "lavfi", "-i", f"testsrc=size=1920x1080:rate=30:duration={need:.2f}", "-vf", f"hue=h={sid * 40}", "-c:v", "libx264", "-preset", "ultrafast",
                "-pix_fmt", "yuv420p", os.path.join(d, "hf", "media", f"s{sid}.mp4"))
        elif sid == 4:                                 # raw 720p25 source, much shorter than the shot: slowed (max 2.5x)
            _ff("-f", "lavfi", "-i", "testsrc=size=1280x720:rate=25:duration=3", "-c:v", "libx264", "-preset", "ultrafast", "-pix_fmt", "yuv420p",
                os.path.join(d, "media", "shot_4.mp4"))
        elif sid == 5:
            _ff("-f", "lavfi", "-i", "testsrc=size=1600x1200:rate=1", "-frames:v", "1", os.path.join(d, "media", "shot_5.jpg"))
    for f in ("whoosh-short-13.wav", "pop-cc0-cartoon-01.wav"):
        p = S.sfx_path(f) or next((os.path.join(S.SFX, x) for x in sorted(os.listdir(S.SFX)) if x.endswith(".wav")), None)
        shutil.copy(p, os.path.join(d, "hf", "audio", os.path.basename(p)))
    tags = [f'<audio id="vo" class="clip" data-start="0" data-duration="{total:.3f}" data-track-index="20" src="audio/voice.mp3" data-volume="1"></audio>']
    for n, (t, f) in enumerate([(6.15, sorted(os.listdir(os.path.join(d, "hf", "audio")))[0]), (16.7, sorted(os.listdir(os.path.join(d, "hf", "audio")))[-1])], 1):
        tags.append(f'<audio id="fx{n}" class="clip" data-start="{t:.3f}" data-duration="1.00" data-track-index="{21 + n}" src="audio/{f}" data-volume="0.3"></audio>')
    shutil.copy(os.path.join(d, "voice.mp3"), os.path.join(d, "hf", "audio", "voice.mp3"))
    open(os.path.join(d, "hf", "index.html"), "w", encoding="utf-8").write("<html><body>\n" + "\n".join(tags) + "\n</body></html>\n")
    return SYN


def check_synthetic(folder):
    root = ET.parse(os.path.join(folder, "timeline.xml")).getroot()
    seq = root.find("sequence")
    v1 = seq.findall("media/video/track")[0].findall("clipitem")
    files = {f.get("id"): f.findtext("pathurl") for f in root.iter("file") if len(f)}

    def row(c):
        sp = next((float(p.findtext("value")) for p in c.iter("parameter") if p.findtext("parameterid") == "speed"), 100.0)
        sc = next((float(p.findtext("value")) for p in c.iter("parameter") if p.findtext("parameterid") == "scale"), 100.0)
        return files[c.find("file").get("id")], int(c.find("start").text), int(c.find("in").text), sp, sc
    rows = [row(c) for c in v1]
    plan = json.load(open(os.path.join(PR.PROJ, SYN, "plan.json"), encoding="utf-8"))["shots"]
    by_start = {r[1]: r for r in rows}
    r1 = by_start.get(0)
    ok(r1 and r1[0].endswith("s1.mp4") and r1[2] == 9, f"synthetic: shot 1 = its normalised clip from 0.3 s (in {r1 and r1[2]} = 9 frames)")
    r2 = by_start.get(frames(plan[1]["start"], 30))
    ok(r2 and r2[0].endswith("s2.mp4") and r2[2] == frames(0.72, 30), f"synthetic: shot 2 = its normalised clip from 0.72 s (0.3 + the 0.42 s overlap)")
    r4 = by_start.get(frames(plan[3]["start"], 30))
    ok(r4 and r4[0].endswith("shot_4.mp4") and abs(r4[3] - 40.0) < 0.01 and 150 * 1.04 - 0.5 <= r4[4] <= 150 * 1.40 + 0.5,
       f"synthetic: shot 4 = the raw 720p clip slowed 2.5x (speed {r4 and r4[3]} %, scale {r4 and r4[4]} % = fill 150 % x the renderer's zoom)")
    r5 = by_start.get(frames(plan[4]["start"], 30))
    ok(r5 and r5[0].endswith("shot_5.jpg") and 120.0 - 0.01 <= r5[4] <= 120.0 * 1.18, f"synthetic: shot 5 = the picture, scaled to fill "
       f"(120 %) x its slow zoom-in, already 0.42 s in at the cut ({r5 and r5[4]} %)")
    r6 = by_start.get(frames(plan[5]["start"], 30))
    ok(r6 and r6[0].endswith((SYN + ".mp4", SYN + "_edit.mp4")) and r6[2] == r6[1],
       "synthetic: shot 6 (a card, no source) = cut from the finished video (its editing copy) at its own time")
    v2 = [(int(c.find("start").text), int(c.find("end").text), c.findtext("name")) for c in seq.findall("media/video/track")[1].findall("clipitem")]
    ok(any(a <= frames(plan[5]["start"], 30) < b for a, b, _ in v2) and any(a <= frames(plan[6]["start"], 30) + 1 < b for a, b, _ in v2),
       f"synthetic: the card and the template are on V2 ({len(v2)} graphics incl. the overlays)")
    names = [c.findtext("name") for tr in seq.findall("media/audio/track") for c in tr.findall("clipitem") if c.findtext("sourcetrack/trackindex") == "1"]
    ok(names.count("voice") == 1, "synthetic: one voice-over on A1 (the build page's voice tag is not doubled)")
    fx = [c for tr in seq.findall("media/audio/track")[2:] for c in tr.findall("clipitem") if c.findtext("sourcetrack/trackindex") == "1"
          and int(c.find("start").text) in (frames(6.15, 30), frames(16.7, 30))]
    ok(len(fx) == 2, "synthetic: the build page's two engine sounds at 6.15 s and 16.7 s on the effects tracks")
    c1 = next(c for c in v1 if int(c.find("start").text) == 0)
    sv, sk = _param(c1, "scale")
    ok(sk and abs(sk[0][1] - 104.0) < 0.6 and all(103.5 < v < 141 for _, v in sk),
       f"synthetic: shot 1 carries the renderer's jump-cut zoom as Scale keyframes ({len(sk)} keys, {sk[0][1] if sk else None} % at its start)")
    man = json.load(open(os.path.join(folder, "manifest.json"), encoding="utf-8"))
    ok(man["tracks"]["audio"][-1]["name"].startswith("Finished sound (reference"), "synthetic: the finished soundtrack is the last track, switched off")


def trim_check(tmp):
    """a huge source (a podcast episode, a long download) is cut to the stretches the timeline uses (+ 2 s handles), and every clip's in
    point moves with it - tested on a 40 s clip with the size limit lowered"""
    src = os.path.join(tmp, "long source.mp4")
    _ff("-f", "lavfi", "-i", "testsrc=size=640x360:rate=30:duration=40", "-c:v", "libx264", "-preset", "ultrafast", "-pix_fmt", "yuv420p", src)
    big = PR.BIG
    PR.BIG = 1000
    try:
        out = os.path.join(tmp, "trim_export"); os.makedirs(os.path.join(out, "media"))
        M = PR.Media(out)
        a = PR.vclip(src, 0.0, 3.0, 20.0)                # source 20-23 s
        b = PR.vclip(src, 3.0, 5.0, 24.0)                # source 24-26 s: the same stretch (gap < 10 s)
        M.want(a); M.want(b)
        M.collect(lambda s: "media")
        pa, pb = M.place(a), M.place(b)
        d = PR.probe(os.path.join(out, *pa["file"].split("/")))["dur"]
        ok(pa["file"] == pb["file"] and abs(pa["a"] - 2.0) < 1e-6 and abs(pb["a"] - 6.0) < 1e-6 and abs(d - 10.0) < 0.1,
           f"a huge source is cut to what is used + handles ({pa['file']}, {d:.1f} s, in points 20 s -> {pa['a']:.1f} s, 24 s -> {pb['a']:.1f} s)")
    finally:
        PR.BIG = big


def paths_check():
    w = PR.path_url(r"C:\Users\Me\My Videos\é clip.mp4")
    ok(w == "file://localhost/C:/Users/Me/My%20Videos/%C3%A9%20clip.mp4", f"Windows path URL: {w}")
    m = PR.path_url("/Users/me/Movies/My Video/clip 1.mp4")
    ok(m == "file://localhost/Users/me/Movies/My%20Video/clip%201.mp4", f"Mac path URL: {m}")
    v = PR.path_url("/Volumes/Drive 2/a&b.mp4")
    ok(v == "file://localhost/Volumes/Drive%202/a%26b.mp4", f"Mac external drive URL: {v}")
    r = PR.path_url(os.path.join("X:", os.sep, "exp", "media", "clip 1.mp4"), os.path.join("X:", os.sep, "exp"))
    ok(r == "media/clip%201.mp4", f"relative path URL: {r}")
    ok(not PR.path_url(r"D:\a.mp4").startswith("file:///"), "never file:///C:/ (Premiere 2022 reads it as a network path)")


def unit_checks(tmp):
    """the review of 2026-10-27 on small made-up inputs: a device that stays on screen (V2 only while it moves, named for the READ_ME,
    a count-up written from JS inside it), a graphic that does not stay (its whole window), a clip that starts on a half frame keeps
    its camera move, a podcast clip's react cut-away is footage on V1"""
    import types
    page_html = """<!doctype html><html><body><div id="root">
<div class="clip" data-start="0" data-duration="20" style="inset:0"><div id="cta1" style="opacity:0"><span>comment</span> <span>SPACE</span></div></div>
<div id="pl2" class="clip" data-start="1" data-duration="19"><div class="pli">Topic</div><div id="pl2v">0</div></div>
<div id="st3" class="clip" data-start="5" data-duration="2"><div id="st3v">0</div></div>
</div><script>
var tl = gsap.timeline({paused: true});
tl.fromTo("#cta1",{"opacity": 0, "y": 40},{"opacity": 1, "y": 0, "duration": 0.45},0.6);
tl.fromTo("#pl2 .pli",{y:-12,opacity:0},{y:0,opacity:1,duration:0.2},1.0);
(function(){const o={v:0};tl.to(o,{v:100,duration:1.5,ease:"power2.out",onUpdate:function(){document.querySelector("#pl2v").textContent=o.v.toFixed(0);}},9.0);})();
tl.to("#pl2 .pli",{opacity:0,duration:0.2},19.6);
</script></body></html>"""
    p = os.path.join(tmp, "unit_page.html")
    open(p, "w", encoding="utf-8").write(page_html)
    page = PR.Page(p, 1080, 1920)
    got = sorted((round(a, 2), round(b, 2)) for a, b, _ in page.graphics(20.0, []))
    ok(got == [(0.6, 1.05), (1.0, 1.2), (5.0, 7.0), (9.0, 10.5), (19.6, 19.8)],
       f"a device that stays on screen is on V2 only while it moves (its pop-in, a JS count-up inside it, its exit); a 2 s graphic for its "
       f"whole window: {got}")
    ok(sorted(t for _, t, *_ in page.persist_seen) == ["Topic 0", "comment SPACE"],
       f"the devices that stay are named for the READ_ME by their text: {[t for _, t, *_ in page.persist_seen]}")
    ok(PR._persist_words([("div", "comment SPACE", 0.6, 20.0, 0.45)]) == 'the "comment SPACE" label (0:00.6-0:20.0)', "READ_ME words for it")
    # a clip starting on a half frame (136.15 s at 30 fps) with a push-in: every keyframe survives in the XML
    img = os.path.join(tmp, "unit_still.png")
    _ff("-f", "lavfi", "-i", "color=c=gray:s=1600x1200", "-frames:v", "1", img)
    ctx = types.SimpleNamespace(fps=30, w=1920, h=1080)
    c = {"src": img, "file": "x.png", "t0": 136.15, "t1": 139.15, "a": 0.0, "name": "shot", "still": True, "cam_still": True,
         "cam": lambda t: (1.2 + 0.05 * (t - 136.15), 960.0, 540.0), "cam_steps": []}
    cl = PR._camera([c], ctx)
    X = PR.XML(ctx, tmp)
    st, en = X.f(cl[0]["t0"]), X.f(cl[0]["t1"])
    sk = X._vkeys(cl[0].get("skeys"), st, en, X.f(cl[0]["a"]))
    ok(len(sk) >= 2 and sk[0][0] == 0 and abs(sk[0][1] - cl[0]["skeys"][0][1]) < 1e-6 and sk[-1][1] > sk[0][1] + 10,
       f"a clip starting on a half frame (136.15 s) keeps its push-in as Scale keyframes: {sk[:3]}")
    # a podcast clip whose react cut-away runs the whole clip: on V1, not a V2 piece over everything
    t = next((x for x in ("prev_pod:clipper8_p", "pod_up:rc_1") if os.path.isfile(os.path.join(PR.PROJ, x.split(":")[0], f"hf_{x.split(':')[1]}", "index.html"))), None)
    if not t:
        print("  (react cut-away on V1: skipped - no podcast clip with a react cut-away on this PC)")
        return
    job = PR.Job(t)
    ctx = PR.Ctx(job); ctx.engine = job.engine()
    v1, v2 = PR.PICTURE[ctx.engine](ctx)
    rx = [c for c in v1 if c["name"].startswith("reaction")]
    ok(rx and all(os.path.basename(c["src"]).startswith("rx") for c in rx) and not any(b - a > 0.85 * ctx.dur for a, b, _ in v2)
       and abs(sum(c["t1"] - c["t0"] for c in v1) - ctx.dur) < 0.05,
       f"{t}: the react cut-aways are footage on V1 ({len(rx)} reaction clips, V1 still covers the clip once), no V2 window over the whole clip")


def api_check(tmp):
    """the page's routes on a copy of a small finished short: POST starts it, GET follows it, the zip downloads, bad paths are refused"""
    slug = next((s for s in ("incredible-animal-rescues-6ae1_1", "threed_r5_showcase", "shorts_demo_fact") if PR._pick_video(s)), None)
    if not slug:
        print("== API: skipped (no small finished short in projects/)"); return
    print(f"== API (My videos button) on a copy of {slug}")
    os.environ["YTA_NO_AUTOPILOT"] = "1"
    from flask import Flask
    from app import premiere_api
    real = PR.PROJ
    PR.PROJ = os.path.join(tmp, "api_projects")
    try:
        os.makedirs(PR.PROJ)
        src = os.path.join(real, slug)
        shutil.copytree(src, os.path.join(PR.PROJ, slug), ignore=lambda d, fs: [f for f in fs if f in ("premiere", "hf_short", "pool", "src", "hf")])
        app = Flask(__name__)
        app.register_blueprint(premiere_api.bp)
        c = app.test_client()
        video = os.path.relpath(PR._pick_video(slug), PR.PROJ).replace("\\", "/")
        r = c.get("/api/premiere", query_string={"video": video})
        ok(r.status_code == 200 and r.json["state"] == "none", f"API: GET before = nothing built yet ({r.json})")
        r = c.post("/api/premiere", json={"video": video})
        ok(r.status_code == 200 and r.json["state"] in ("building", "ready"), f"API: POST starts the build ({r.json.get('state')})")
        t0, seen = time.time(), set()
        while time.time() - t0 < 300:
            st = c.get("/api/premiere", query_string={"video": video}).json
            seen.add(st.get("detail") or st["state"])
            if st["state"] in ("ready", "error"):
                break
            time.sleep(0.3)
        ok(st["state"] == "ready", f"API: ready in {time.time() - t0:.1f} s ({len(seen)} progress steps, {st.get('mb')} MB)" + ("" if st["state"] == "ready" else f" {st}"))
        r = c.get("/api/premiere/zip", query_string={"video": video})
        body = b"".join(r.response) if r.is_streamed else r.data
        with zipfile.ZipFile(io.BytesIO(body)) as zf:
            names = zf.namelist()
            ok(r.status_code == 200 and "attachment" in r.headers.get("Content-Disposition", "") and zf.testzip() is None
               and any(n.endswith("/timeline.xml") for n in names) and any(n.endswith("/CREDITS.txt") for n in names),
               f"API: the zip downloads ({len(body) / 2**20:.1f} MB, {len(names)} files, {r.headers.get('Content-Disposition')[:60]}...)")
        os.makedirs(os.path.join(PR.PROJ, slug, "ref"), exist_ok=True)
        shutil.copy(os.path.join(PR.PROJ, video), os.path.join(PR.PROJ, slug, "ref", "ref.mp4"))
        for bad in ("../../yta-license.key", "../x.mp4", slug + "/out/nothere.mp4", "C:/Windows/notepad.mp4", "D:/whatever/x.mp4", "Z:/whatever/x.mp4",
                    "//evil-host/share/x.mp4", "\\\\evil-host\\share\\x.mp4", slug + "/ref/ref.mp4"):
            r = c.get("/api/premiere", query_string={"video": bad})
            r2 = c.post("/api/premiere", json={"video": bad})
            r3 = c.get("/api/premiere/zip", query_string={"video": bad})
            ok(r.status_code == 400 and r2.status_code == 400 and r3.status_code == 400 and r.is_json,
               f"API: refused {bad!r} (plain 400 on every route)")
        r = c.post("/api/premiere", json={"video": video})
        ok(r.json["state"] == "ready", "API: a second click on an up-to-date export downloads at once (no rebuild)")
    finally:
        PR.PROJ = real


def main():
    targets = sys.argv[1:] or DEFAULT
    tmp = tempfile.mkdtemp(prefix="premiere_selftest_")
    print(f"exports go to {tmp}")
    results = []
    try:
        print("== path forms"); paths_check()
        print("== devices that stay on screen, half-frame camera keys, react cut-aways"); unit_checks(tmp)
        print("== cutting a huge source"); trim_check(tmp)
        syn = None if sys.argv[1:] else make_synthetic()
        fresh, fnotes = ({}, []) if sys.argv[1:] or os.environ.get("PT_NO_FRESH") == "1" else fresh_targets({t.split(":")[0] for t in targets})
        for g, d in fresh.items():
            print(f"== FROZEN GRAPHICS also on the newest real {g} with its build page: {d}")
        for x in fnotes:
            print(f"== {x}")
        todo = ([syn] if syn else []) + targets + [d for d in fresh.values() if d not in targets]
        planted = [False]
        for t in todo:
            try:
                PR.Job(t)
            except PR.ExportError as e:
                print(f"== {t}: skipped ({e})"); continue
            print(f"== {t}")
            out = os.path.join(tmp, re.sub(r"[^\w-]+", "_", t))
            man = PR.export(t, out=out, force=True, quiet=True)
            r = check(out, t, t)
            if t == syn:
                check_synthetic(out)
            r["otio_clips"] = otio_check(out, t)
            r["camera"] = camera_check(out, t) if t != syn else None     # the synthetic's "finished video" is another video
            if t != syn:
                r["rebuild"] = {k: len(v) for k, v in frozen_graphics_check(out, t, t).items() if isinstance(v, list)}
                if not planted[0]:
                    planted[0] = planted_check(out, t, t, tmp) is not None
            v2_devices_check(out, t, t)
            doc3d_check(out, t, t)
            r["zip_s"] = zip_check(out, t)
            results.append(r)
        if not planted[0]:
            print("== FROZEN GRAPHICS planted fault: skipped (no export here with graphics and moving clean footage to hold)")
        if not sys.argv[1:]:
            api_check(tmp)
            refusal_checks(tmp)
            free_space_check(tmp)
            for s_ in ("threed_r5_showcase", "incredible-animal-rescues-6ae1_1"):
                if os.path.isdir(os.path.join(PR.PROJ, s_)):
                    mix_check(s_, tmp)
        print("\n== summary")
        for r in results:
            print(f"  {r['label'][:42]:42s} {r['engine']:12s} {r['seconds']:6.1f} s {r['MB']:8.1f} MB  V1 {r['v1']:4d}  V2 {r['v2']:3d}  "
                  f"audio tracks {r['audio_tracks']}  markers {r['markers']}" + (f"  zip {r['zip_s']} s" if r.get("zip_s") is not None else "")
                  + ("  rebuild: " + " ".join(f"{k} {v}" for k, v in r["rebuild"].items() if k != "notes") if r.get("rebuild") else ""))
        json.dump(results, open(os.path.join(tmp, "results.json"), "w"), indent=1)
    finally:
        for d_ in (SYN, "_pt_ref") + tuple(x for x in os.listdir(PR.PROJ) if x.startswith("_pt_mix_")):
            shutil.rmtree(os.path.join(PR.PROJ, d_), ignore_errors=True)
        if os.environ.get("PT_KEEP") != "1":
            shutil.rmtree(tmp, ignore_errors=True)
    if FAILED:
        raise SystemExit(f"{len(FAILED)} FAILED: " + "; ".join(FAILED[:10]))
    print(f"\nALL OK ({N[0]} checks)")


if __name__ == "__main__":
    main()
