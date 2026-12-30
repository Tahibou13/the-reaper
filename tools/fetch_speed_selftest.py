"""Faster footage on PCs without an NVIDIA card (2026-11-09) - offline, a temp folder, the real ffmpeg / x264 / cut detector.

    .venv\\Scripts\\python.exe tools\\fetch_speed_selftest.py           -> "ALL OK (N checks)" or the failed checks
    FETCH_SPEED_NO_MODEL=1 ...                                          skip the picture-model check (the SigLIP load takes ~30-60 s)

Why: members' footage ran at ~2 min a shot on PCs without an NVIDIA card (8 h for a 400-shot video). Measured on the owner's PC with
the GPU hidden, one shot cost 60-110 s of CPU: the clip re-encode 35-55 %, storyboard picture scores 20-30 %, frame grabs 20-35 %,
and more proxy lanes only overlap the 30-55 s of network. What changed, and what this checks:
 1. the cut of a fetched clip uses x264 veryfast crf 20 when there is no NVENC (was enc's 'fast' crf 18: 14.4 s -> 6.4 s for a
    9.5 s 1080p window) - and the cut detector (studio.clean_cuts, the rule that keeps stray frames out) gives the SAME verdicts on
    such clips: windows of Rockstar's real trailers (a cut every ~1 s) encoded both ways, bad times and clean starts compared
 2. a raw window's face-check frames come from ONE ffmpeg process (_grab_many) - byte for byte the frames of five single grabs
 3. a stream that is not landscape 720p+ is refused at the lookup (no download, no cut, no try; never again this run on any lane);
    3b (footage round 3, gap 13): so is a re-upload by the description the lookup already fetched ("I do not own", "Section 107",
    "all rights belong to ...", "credit: BBC ...") - an owner's own description, a cutaway outside the shot loop: downloaded as before;
    a lookup that failed (a timeout): the slower way's own info is read right after its download, before the cut
 4. one lane: the 4 s search gap counts from the last search (it slept 4 s before every search, minutes after the last one too)
 5. a film's storyboard tiles are embedded once per film (gate.score_pics_cached): the same scores as score_pics
 6. the slide / still checks (no model) run outside the picture-check lock; the storyboard sheets download outside it too
 7. commentary (GTA / movie trailers): the trailer's own cut rule runs on the raw window BEFORE the re-encode (_precheck_edge) - the
    same verdict as clean_offset + edge_offset on the re-encoded clip, on windows of Rockstar's real trailers
"""
import os as _yo, sys as _ys; _ys.path.insert(0, _yo.path.dirname(_yo.path.dirname(_yo.path.abspath(__file__))))  # licence: also when run by path
from yta_license import require as _yta_require; _yta_require()
import os, re, shutil, socket, subprocess, sys, tempfile, time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)
TMP = tempfile.mkdtemp(prefix="fetch_speed_selftest_")
os.environ.setdefault("HF_HUB_OFFLINE", "1")                       # the picture model from this PC's cache (no network here)
N, FAILED = [0], []


def ok(cond, what):
    N[0] += 1
    print(("  ok   " if cond else "  FAIL ") + what)
    if not cond:
        FAILED.append(what)
    return bool(cond)


def no_net(*a, **k):
    raise OSError("network is off in this selftest")


socket.socket.connect = socket.socket.connect_ex = no_net
socket.create_connection = no_net


def ff(*a):
    subprocess.run(["ffmpeg", "-y", "-v", "error", *a], check=True)


try:
    from studio import fetch as F, enc as ENC, clean_cuts as CC

    # ------------------------------------------------------------------ 1. the cut's encoder + the cut detector's verdicts
    print("1. the clip cut without NVENC: x264 veryfast crf 20 - and the cut detector judges it the same")
    os.environ["YTA_NO_NVENC"] = "1"
    ENC._ok = None
    ok(F._clip_v() == ["-c:v", "libx264", "-crf", "18", "-preset", "veryfast"], f"no NVENC -> {F._clip_v()} (enc's quality target)")
    ok(not hasattr(F, "X264_QUICKEST"), "no lower-quality tier for a slow PC (a slow cut runs to its end, never re-encoded worse)")
    os.environ.pop("YTA_NO_NVENC", None)
    ENC._ok = None
    src_txt = open(os.path.join(ROOT, "studio", "fetch.py"), encoding="utf-8").read()
    ok("res = ENC.run(base + _clip_v() + tail, capture_output=True, timeout=LOCAL_CUT_MAX)" in src_txt and "quick = _clip_v()" in src_txt
       and "*_clip_v(), tmp]" in src_txt, "_local_cut_ (the CPU: one encode to LOCAL_CUT_MAX; NVENC as before) and trim() use it")
    pack = os.path.join(ROOT, "library", "gta6", "pack", "media")
    srcs = [os.path.join(pack, f) for f in ("trailer1.mp4", "trailer2.mp4", "launch.mp4") if os.path.exists(os.path.join(pack, f))]
    if not srcs:      # no pack on this PC: a synthetic trailer of 40.6 s - flash cuts every 1.3 s around two calm 6 s takes, so the
        #               windows below (5 / 10.15 / 15.3 / 20.45 s, 9.5 s each) hold both trailer verdicts (2 refused, 2 kept) and the
        #               timing window at 20 s is inside it (2026-11-11: the old 10.4 s film ended before them - 2-3 false FAILs on a PC
        #               without the GTA 6 pack); each take another pattern + hue, so every cut is a hard one
        syn = os.path.join(TMP, "syn.mp4")
        parts, pats = [], ("testsrc2", "smptehdbars", "rgbtestsrc", "testsrc")
        for i, ln in enumerate([1.3] * 6 + [6.0] + [1.3] * 8 + [6.0] + [1.3] * 8):
            p = os.path.join(TMP, f"p{i}.mp4")
            ff("-f", "lavfi", "-i", f"{pats[i % 4]}=size=1920x1080:rate=30,hue=h={(i * 45) % 360}", "-t", f"{ln}", "-pix_fmt", "yuv420p", p)
            parts.append(p)
        with open(os.path.join(TMP, "list.txt"), "w") as fh:
            fh.write("".join(f"file '{p}'\n" for p in parts))
        ff("-f", "concat", "-safe", "0", "-i", os.path.join(TMP, "list.txt"), "-c", "copy", syn)
        srcs = [syn]
    wins = []
    for s in srcs:
        d = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", s],
                                 capture_output=True, text=True).stdout.strip() or 0)
        for k in range(4):
            wins.append((s, round(5 + k * max(1.0, (d - 20) / 4), 2)))
    same_bad, same_clean, n, n_uf = 0, 0, 0, 0
    worst = 0.0
    for i, (s, t) in enumerate(wins):
        a, b = os.path.join(TMP, f"w{i}_fast.mp4"), os.path.join(TMP, f"w{i}_quick.mp4")
        base = ["-ss", f"{t:.3f}", "-t", "9.5", "-i", s, "-an"]
        ff(*base, *ENC.X264, "-pix_fmt", "yuv420p", a)
        ff(*base, *F.X264_QUICK, "-pix_fmt", "yuv420p", b)
        ba, bb = CC.bad_times(CC.scores(a)), CC.bad_times(CC.scores(b))
        # the same cuts: every bad time of one within a frame of the other's
        match = all(any(abs(x - y) <= 0.035 for y in bb) for x in ba) and all(any(abs(x - y) <= 0.035 for y in ba) for x in bb)
        ca = CC.clean_window(ba, 0.0, 4.0, 0.0, 9.45)
        cb = CC.clean_window(bb, 0.0, 4.0, 0.0, 9.45)
        n += 1
        same_bad += match
        same_clean += (ca is None) == (cb is None) and (ca is None or abs(ca - cb) <= 0.05)
        if not match:
            worst = max(worst, len(set(round(x, 2) for x in ba) ^ set(round(y, 2) for y in bb)))
    print(f"       {n} windows of {', '.join(os.path.basename(s) for s in srcs)}: the same cut times on {same_bad}, the same clean "
          f"4 s start on {same_clean}")
    ok(n >= 4 and same_clean == n, "the clean start fetch picks (clean_window over the detector's bad times) is the same on every window")
    ok(same_bad >= n - 1, f"the detector's cut times match on all windows but at most one (a differing frame: {worst})")
    def _enc_s(args, out):
        t0 = time.time(); ff("-ss", "20", "-t", "9.5", "-i", srcs[0], "-an", *args, "-pix_fmt", "yuv420p", os.path.join(TMP, out))
        return time.time() - t0
    ta = tb = 1e9
    for _ in range(2):          # interleaved, the best of 2 each: a laptop's turbo / heat moves a single run by a second or more
        ta, tb = min(ta, _enc_s(ENC.X264, "t1.mp4")), min(tb, _enc_s(F.X264_QUICK, "t2.mp4"))
    print(f"       one 9.5 s window on this PC: 'fast' crf 18 {ta:.1f} s, veryfast crf 20 {tb:.1f} s")
    ok(tb < ta, "veryfast is quicker on this PC")

    # ------------------------------------------------------------------ 2. one process for a raw window's face-check frames
    print("2. a raw window's face-check frames from one ffmpeg process")
    clip = os.path.join(TMP, "frames.mp4")
    ff("-f", "lavfi", "-i", "testsrc2=size=1920x1080:rate=30", "-t", "6", "-pix_fmt", "yuv420p", "-c:v", "libx264", clip)
    times = [0.3, 1.234567, 2.5, 3.9, 5.1]
    got = F._grab_many(clip, times, F.HEAD_VF)
    single = {}
    for t in times:
        o = os.path.join(TMP, f"s_{t}.jpg")
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-ss", f"{t:.6f}", "-i", clip, "-frames:v", "1", "-vf", F.HEAD_VF, o],
                       capture_output=True)
        single[t] = open(o, "rb").read()
    ok(sorted(got) == sorted(times), f"all {len(times)} frames came back")
    ok(all(got.get(t) == single[t] for t in times), "byte for byte the frames of five single grabs")
    ok(F._grab_many(clip, [1.0], F.HEAD_VF) == {} and F._grab_many(os.path.join(TMP, "missing.mp4"), [1.0, 2.0], F.HEAD_VF) == {},
       "one frame / a missing file: {} (the old single grabs)")
    seen = []
    real = F._grab_many
    F._grab_many = lambda p, ts, vf: (seen.append(list(ts)), real(p, ts, vf))[1]
    try:
        v = F._head_at(clip, [0.5, 1.5, 2.5, 3.5, 4.5])
    finally:
        F._grab_many = real
    ok(seen and seen[0] == [0.5, 1.5, 2.5, 3.5, 4.5] and v is False, "_head_at grabs a raw window's 5 frames at once (a test card: no face)")

    # ------------------------------------------------------------------ 3. not landscape 720p+: refused at the lookup
    print("3. a stream that is not landscape 720p+: refused at the lookup")
    calls = []
    real_lookup, real_range = F._lookup, F._range_cut

    def fake_range(info, dest, start, dur, tell=None):
        calls.append(info["id"])
        with open(dest, "wb") as fh:
            fh.write(b"\0" * 6000)
        return True
    try:
        F._range_cut = fake_range
        F._lookup = lambda v: {"id": v, "width": 1440, "height": 1080}
        F._PRE.need = F._PRE.edge = None                         # a Clipping Farm / Facecam cutaway: not the shot loop
        ok(F._fast_cut("clipcutAAAA", os.path.join(TMP, "cc.mp4"), 10, 4) and "clipcutAAAA" in calls and "clipcutAAAA" not in F._NOHD,
           "a cutaway outside the shot loop (Clipping Farm / Facecam): a 4:3 clip is still downloaded (their own rules)")
        F._PRE.need = 4.0                                        # the footage shot loop (_do_shot sets it for every try)
        for vid, (w, h) in (("sq4x3AAAAAA", (1440, 1080)), ("vertAAAAAAA", (1080, 1920)), ("smallAAAAAA", (1280, 640))):
            F._lookup = lambda v, w=w, h=h: {"id": v, "width": w, "height": h}
            try:
                F._fast_cut(vid, os.path.join(TMP, f"{vid}.mp4"), 10, 4)
                ok(False, f"{w}x{h} refused")
            except RuntimeError as e:
                ok("not a landscape 720p+ video" in str(e) and F._doomed(e, vid) and vid in F._NOHD and vid not in calls,
                   f"{w}x{h}: refused before the download, no try (_doomed), remembered for the run")
        F._lookup = lambda v: {"id": v, "width": 1920, "height": 1080}
        info = F._fast_cut("hdAAAAAAAAA", os.path.join(TMP, "hd.mp4"), 10, 4)
        ok(info and calls[-1] == "hdAAAAAAAAA" and "hdAAAAAAAAA" not in F._NOHD, "1920x1080 goes on to the download as before")
        F._lookup = lambda v: {"id": v}
        ok(F._fast_cut("nosizeAAAAA", os.path.join(TMP, "ns.mp4"), 10, 4) and "nosizeAAAAA" in calls,
           "a lookup without a size: the download as before (the clip check after the cut decides)")
        # footage round 3, gap 13: the description the lookup ALREADY fetched says the uploader does not own the video - refused
        # before any byte, no try, remembered for the run (no new request: read at the call site, never inside _lookup)
        print("3b. a re-upload by its description: refused at the lookup")
        for k, (desc, ch) in enumerate((("Copyright Disclaimer Under Section 107 of the Copyright Act 1976 ...", "Shark Clips HD"),
                                        ("I don't own this video, all rights go to the owners", "Shark Clips HD"),
                                        ("I do not own anything", "Shark Clips HD"), ("All rights belong to BBC", "Shark Clips HD"),
                                        ("Credit: BBC Earth", "Shark Clips HD"))):
            vid = f"reup{k}AAAAAA"
            F._lookup = lambda v, d=desc, c=ch: {"id": v, "width": 1920, "height": 1080, "description": d, "channel": c}
            try:
                F._fast_cut(vid, os.path.join(TMP, f"{vid}.mp4"), 10, 4)
                ok(False, f"refused: {desc[:40]!r} on '{ch}'")
            except RuntimeError as e:
                ok("a re-upload (" in str(e) and F._doomed(e, vid) and vid in F._NOHD and vid not in calls,
                   f"{desc[:40]!r} on '{ch}': refused before the download ({e}), no try (_doomed), remembered for the run")
        for k, (desc, ch) in enumerate((("I do not own the music. Filmed by me", "Drone Joe"),
                                        ("(c) 2024 Ocean Films. All rights reserved.", "Ocean Films"),
                                        ("All rights belong to Ocean Films", "Ocean Films"), ("Credit: BBC Earth", "BBC Earth"),
                                        ("Music credit: Epidemic Sound", "Drone Joe"), (None, "Drone Joe"),
                                        ("I do not own the music in this video.", "Drone Joe"),
                                        ("I don't own a drone so this was filmed from the boat", "Drone Joe"),
                                        ("Video by me - as seen on BBC Click", "Drone Joe"))):
            vid = f"own{k}AAAAAAA"
            F._lookup = lambda v, d=desc, c=ch: {"id": v, "width": 1920, "height": 1080, "description": d, "channel": c}
            ok(F._fast_cut(vid, os.path.join(TMP, f"{vid}.mp4"), 10, 4) and calls[-1] == vid and vid not in F._NOHD,
               f"...an owner's own description is downloaded as before: {desc!r} on '{ch}'")
        F._PRE.need = None                                       # a cutaway (Clipping Farm / Facecam): their own rules
        F._lookup = lambda v: {"id": v, "width": 1920, "height": 1080, "description": "Copyright Disclaimer Under Section 107"}
        ok(F._fast_cut("cutreupAAAA", os.path.join(TMP, "cr.mp4"), 10, 4) and calls[-1] == "cutreupAAAA" and "cutreupAAAA" not in F._NOHD,
           "...a cutaway outside the shot loop: not judged by its description (its own rules)")
        F._PRE.need = 4.0
        import contextlib as _cl, io as _io
        buf = _io.StringIO()
        try:
            with _cl.redirect_stdout(buf):
                F.yt_download("dlreupAAAAA", os.path.join(TMP, "dr.mp4"), 10, 4)
            raised = None
        except RuntimeError as e:
            raised = str(e)
        ok(raised and "a re-upload (" in raised and "slower way" not in buf.getvalue() and "dlreupAAAAA" not in calls,
           f"through yt_download: the re-upload is raised at once - never 'the slower way' (one more YouTube request) ({raised})")
        # the lookup failed (a timeout - not doomed): the slower way downloads the window with its own info - its description is
        # read right after that download, before the cut (a fake yt-dlp: no network)
        import yt_dlp as _YD

        class _FakeYDL:
            desc = ""

            def __init__(self, o):
                self.o = o

            def __enter__(self):
                return self

            def __exit__(self, *a):
                return False

            def extract_info(self, url, download=True, process=True):
                with open(self.o["outtmpl"], "wb") as fh:
                    fh.write(b"\0" * 6000)
                return {"id": url[-11:], "width": 1920, "height": 1080, "description": _FakeYDL.desc, "channel": "Shark Clips HD"}

        def _timeout(v):
            raise RuntimeError("Read timed out. (read timeout=15)")
        real_ydl, real_base = _YD.YoutubeDL, F._yt_base
        _YD.YoutubeDL, F._yt_base, F._lookup = _FakeYDL, (lambda own_login=None: {"quiet": True}), _timeout
        try:
            for vid, desc, reup in (("slowreupAAA", "Copyright Disclaimer Under Section 107 of the Copyright Act 1976", True),
                                    ("slowownAAAA", "I do not own the music in this video.", False)):
                _FakeYDL.desc = desc
                dest, buf = os.path.join(TMP, f"{vid}.mp4"), _io.StringIO()
                try:
                    with _cl.redirect_stdout(buf):
                        F.yt_download(vid, dest, 10, 4)
                    raised = ""
                except Exception as e:                       # noqa: BLE001 - (the owner's junk window: the cut fails after)
                    raised = str(e)
                if reup:
                    ok("slower way" in buf.getvalue() and "a re-upload (" in raised and F._doomed(RuntimeError(raised), vid)
                       and not os.path.exists(dest) and vid in F._NOHD,
                       f"a lookup that timed out: the slower way's own info is read after its download - a 'Section 107' "
                       f"re-upload is refused before the cut, its window removed, no try (_doomed), remembered for the run ({raised})")
                else:
                    ok("slower way" in buf.getvalue() and "a re-upload" not in raised and vid not in F._NOHD,
                       f"...an owner's music-only description goes on to the cut as before ({raised[:60]!r})")
        finally:
            _YD.YoutubeDL, F._yt_base = real_ydl, real_base
    finally:
        F._lookup, F._range_cut = real_lookup, real_range
        F._PRE.need = F._PRE.edge = None
        F._NOHD.clear()

    # ------------------------------------------------------------------ 4. one lane: the search gap from the last search
    print("4. one lane: the search gap counts from the last search")
    g0 = F.SEARCH_GAP_S
    try:
        F.SEARCH_GAP_S = 0.4
        F._SEARCH_T.clear()
        rt = F._Rt()
        t0 = time.time(); rt.gap(); a = time.time() - t0               # the first search waits the gap (as before)
        t0 = time.time(); rt.gap(); b = time.time() - t0               # right after: the gap
        time.sleep(0.5)
        t0 = time.time(); rt.gap(); c = time.time() - t0               # long after the last one: no wait
        ok(0.35 <= a <= 0.7 and 0.35 <= b <= 0.7 and c < 0.1, f"waits {a:.2f} s, {b:.2f} s, then {c:.2f} s after a pause")
    finally:
        F.SEARCH_GAP_S = g0
        F._SEARCH_T.clear()
    ok("_search_gap()                                  # SEARCH_GAP_S since the last search" in src_txt
       and "time.sleep(SEARCH_GAP_S)" not in src_txt, "the one-lane run uses the lanes' spacing (no flat sleep left)")

    # ------------------------------------------------------------------ 5. storyboard tiles embedded once per film
    print("5. a film's storyboard tiles: embedded once")
    from studio import gate as G, moments as MO
    msrc = open(os.path.join(ROOT, "studio", "moments.py"), encoding="utf-8").read()
    ok("G.score_pics_cached(key, ims, texts)" in msrc and "key = (vid, tuple(round(t, 2) for t, _ in tl))" in msrc,
       "moments.scan scores through score_pics_cached (the film's id + its tiles' times)")
    if os.environ.get("FETCH_SPEED_NO_MODEL") == "1":
        print("  ..   the picture model check skipped (FETCH_SPEED_NO_MODEL=1)")
    else:
        from PIL import Image
        ims = []
        for i in range(40):
            im = Image.new("RGB", (160, 90), ((i * 37) % 255, (i * 91) % 255, (i * 53) % 255))
            ims.append(im)
        texts = ["a red car on a road", "a ship at sea"]
        a = G.score_pics(ims, texts)
        if a is None:
            print("  ..   the picture model is not on this PC - the score check skipped")
        else:
            G._PICS.clear()
            t0 = time.time(); b = G.score_pics_cached("filmAAAAAAA", ims, texts); tb = time.time() - t0
            t0 = time.time(); c = G.score_pics_cached("filmAAAAAAA", ims, ["a ship at sea"]); tc = time.time() - t0
            c0 = G.score_pics(ims, ["a ship at sea"])
            ok(b == a, "the same scores as score_pics (40 tiles, 2 wordings)")
            ok(c == c0 and len(G._PICS) == 1, "another shot's words on the same film: its embeddings again, the same scores")
            print(f"       first scan {tb:.2f} s, the same film again {tc:.2f} s")
            ok(tc < tb, "the second scan is quicker")
            ok(G.score_pics_cached(None, ims, texts) == a, "no film id -> score_pics")

    # ------------------------------------------------------------------ 6. checks without a model: outside the lock
    print("6. outside the picture-check lock")
    ok("why = G.slide_reason(dest, line_words) or G.file_reason(dest)" in src_txt and "_gate(G.slide_reason" not in src_txt,
       "the slide / still checks (no model) run outside it")
    ok(re.search(r"MO\.tiles\(sb_info, total\)\s+# the sheets: read here, outside the lock", src_txt) is not None
       and "_gate(MO.scan, sb_info," in src_txt, "the storyboard sheets download before the lock (the scan inside finds them)")

    # ------------------------------------------------------------------ 7. commentary: the trailer's cut rule on the raw window
    print("7. commentary windows: the trailer's cut rule on the raw window, before the re-encode")
    agree, refused, total_w = 0, 0, 0
    for i, (s_, t) in enumerate(wins):
        d_src = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", s_],
                                     capture_output=True, text=True).stdout.strip() or 0)
        try:
            F._precheck_edge(s_, t, 9.5, 4.0, 4.45, d_src)
            raw_refused = False
        except F.Refused as e:
            raw_refused = e.kind == "cut"
        clip_ = os.path.join(TMP, f"w{i}_quick.mp4")                 # the re-encoded clip of the same window (section 1)
        d = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", clip_],
                                 capture_output=True, text=True).stdout.strip() or 0)
        off_ = F.clean_offset(clip_, 4.0, d)                          # the clip checks as before: clean take, else clean edges
        if off_ is None:
            off_ = F.edge_offset(clip_, 4.0, d, 4.45)
        old_refused = off_ is None
        total_w += 1
        refused += raw_refused
        agree += raw_refused == old_refused
    print(f"       {total_w} trailer windows: refused on the raw window {refused}, the same verdict as on the clip {agree}")
    ok(total_w >= 4 and agree == total_w, "the raw window's verdict = the re-encoded clip's (clean_offset, then edge_offset)")
    ok(refused >= 1, "trailer windows are refused before any re-encode (the encode it saves)")
    fsrc = open(os.path.join(ROOT, "studio", "fetch.py"), encoding="utf-8").read()
    ok('_PRE.edge = (dur, shot["end"] - shot["start"] + 0.45) if qwork else None' in fsrc
       and "_precheck_edge(tmp, off, dur, *_PRE.edge, t1 - t0)" in fsrc
       and re.search(r"_PRE\.need = _PRE\.edge = (?:_PRE\.two = )?None", fsrc) is not None,   # (+ _PRE.two since 33ae2848, two takes)
       "a commentary try sets it (edge_offset's own arguments), _range_cut runs it, the try resets it")
    calm = os.path.join(TMP, "calm.mp4")
    ff("-f", "lavfi", "-i", "testsrc2=size=1920x1080:rate=30", "-t", "12", "-pix_fmt", "yuv420p", calm)
    try:
        r = F._precheck_edge(calm, 1.0, 9.5, 4.0, 4.45, 12.0)
        ok(r is None, "a window with a clean take: no verdict (cut as always)")
    except F.Refused:
        ok(False, "a window with a clean take: no verdict (cut as always)")
finally:
    shutil.rmtree(TMP, ignore_errors=True)

print(("ALL OK" if not FAILED else f"FAILED {len(FAILED)} of") + f" ({N[0]} checks)")
for f in FAILED:
    print("  -", f)
sys.exit(1 if FAILED else 0)
