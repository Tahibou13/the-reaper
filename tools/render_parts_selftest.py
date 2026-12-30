"""Render fixes of 2026-11-10 (a member's 17-minute video in a reaped style that adds its own clips to every shot: 6 of 14 render
parts failed in HyperFrames every time, one more failed at 28 parts, then the sound pass crashed on a PC whose Windows blocks numba):
  1. PART SIZING (studio/render_parts.py build_parts): a built part whose page holds more <video> clips than part_videos() is cut
     again at its shots' starts and built again - the real studio.slice, with a stand-in for hf_build that writes each part's page
     with the clips such a style puts on a shot (its own clip, a light leak on every 3rd cut, the template's copies - half of them
     nested in its clip); a plain style keeps its split and one build; a single shot over the limit stays a part of its own and the
     build says so; the render workers never above HyperFrames' own memory rule.
  1b. A PC WITH LITTLE RAM (2026-11-18, bug mwlc0gxd - a 25-min GTA video never finished on a 7.5 GB PC): the sizing on a faked
     7.5 / 16 / 32 GB PC (the RAM reader replaced): under 12 GB parts of 12 / 8 / 6 clips on 4 / 8 / 12 threads and 1 Chrome worker,
     said in one plain [render] line, the big PCs' numbers unchanged; the real render_parts._run (fake HyperFrames) - a part that dies
     of memory is cut in two and rendered again, the parts after it keep their renders; a part that fails for another reason gets the
     plain retry as before.
  2. TEMPLATE COPIES (studio/hf_build.py, the real build on ffmpeg test clips, no render): a 10 s last shot whose clip is 5 s (slowed
     to fit) under a template that draws the shot's own footage and comes in on a late word -> every <video> starts inside its file,
     the template's copy is slowed like the shot's own clip and shows the same frame; a long clip's copy as before; the guard on a
     clip that starts past its file; an encode cut off half-way never leaves a broken file under the real name.
  3. SOUND PASS (studio/sounddesign.py apply -> _music_bed): numba / llvmlite blocked the way Windows Smart App Control blocks them
     -> no crash, the music ends on the plain cut (2.2 s before the end); numba working -> it ends on a beat as before.
  4. FINAL QC (render_parts.join_and_qc + qc, 2026-11-14 - a cloud render's 4 calm still moves read "issues found"): a 3 s static
     picture inside a shot hf_build draws (a photo that replaced a clip, a plan card) is the design -> clean, no render doctor;
     the same static picture inside a clip's shot is still reported (frozen + frozen footage) and the doctor runs.
  5. THE JOIN'S CLOCK (studio/slice.py part_duration + join_parts, 2026-11-15 - a member's 9-part video ran +163 ms late by its
     end): the real studio.slice cuts a voice-over with clicks at shot starts 90.3 frames apart; each part is "rendered" the way
     HyperFrames does (ceil of its page's length x 30 frames, measured on 12 real parts) and joined by the real join_parts -> every
     part has exactly its frames on the video's clock and every click stays within half a frame of the voice-over (it was +23 /
     +47 / +70 ms after the 1st / 2nd / 3rd join).
  6. THE BT709 COLOUR TAGS (2026-11-23, the Cloud render test's finding 4 - NVENC renders had primaries + transfer "unspecified"):
     parts encoded the way HyperFrames does (its own libx264 / NVENC args; on a PC without NVENC a stand-in with NVENC's tags, said
     in a plain line) -> the real join_parts writes bt709 into EVERY SPS + the mp4's colr box without a re-encode (the picture
     decodes the same), a join of libx264 parts stays byte for byte as before, the render doctor's re-encode and tag_colour too
     (its file stays faststart: 'moov' before 'mdat'); each path's last step (render_parts / Cloud render join, shorts, stickman -
     render_long a real run of its join + final mux -, textfx) and HyperFrames' quality flags (-q standard, never --crf).
   .venv\\Scripts\\python.exe tools\\render_parts_selftest.py     -> "ALL OK (N checks)", else the failed checks (exit 1)
   RP_SELFTEST_CODE=<folder>   the same checks on render_parts.py / hf_build.py / sounddesign.py from that folder (copies of the code
                               before the fix: the checks fail there)
Everything happens in a temp folder (never projects/, user_styles/ or library/): synthetic clips and sounds made with ffmpeg."""
import os as _yo, sys as _ys; _ys.path.insert(0, _yo.path.dirname(_yo.path.dirname(_yo.path.abspath(__file__))))  # licence: also when run by path
from yta_license import require as _yta_require; _yta_require()
import contextlib, importlib, importlib.util, io, json, os, re, shutil, subprocess, sys, tempfile, time

sys.dont_write_bytecode = True                                     # (loading the motion styles must not write into user_styles/)
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
os.chdir(ROOT)
import studio                                                      # noqa: E402
CODE = os.environ.get("RP_SELFTEST_CODE", "").strip()
TMP = tempfile.mkdtemp(prefix="render_parts_selftest_")
PJ = os.path.join(TMP, "projects")
os.makedirs(PJ)
N = {"ok": 0, "bad": 0}
real_run = subprocess.run


def ok(cond, what):
    N["ok" if cond else "bad"] += 1
    print(("  ok   " if cond else "  FAIL ") + what, flush=True)


def load(name):
    """studio.<name>: the tool's own, or its copy in RP_SELFTEST_CODE (the paths a module takes from its own file: the tool's)"""
    if not CODE:
        return importlib.import_module(f"studio.{name}")
    spec = importlib.util.spec_from_file_location(f"studio.{name}", os.path.join(CODE, f"{name}.py"))
    mod = importlib.util.module_from_spec(spec)
    sys.modules[f"studio.{name}"] = mod
    setattr(studio, name, mod)
    spec.loader.exec_module(mod)
    lib = os.path.join(ROOT, "library")
    for k, v in (("ROOT", ROOT), ("REPO", ROOT), ("_LIB", lib), ("SFX_DIR", os.path.join(lib, "sfx")), ("BG_DIR", os.path.join(lib, "bg")),
                 ("ICON_DIR", os.path.join(lib, "icons")), ("FX_DIR", os.path.join(lib, "fx"))):
        if hasattr(mod, k):
            setattr(mod, k, v)
    return mod


def ff(*a):
    real_run(["ffmpeg", "-y", "-v", "error", *a], check=True)


def dur(p):
    try:
        return float(real_run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", p],
                              capture_output=True, text=True).stdout.strip() or 0)
    except ValueError:
        return 0.0


def clip(path, secs, pat="testsrc2", size="640x360"):
    ff("-f", "lavfi", "-i", f"{pat}=size={size}:rate=30:duration={secs}", "-pix_fmt", "yuv420p", "-c:v", "libx264", "-preset", "ultrafast", path)


def jl(*p):
    with open(os.path.join(*p), encoding="utf-8") as f:
        return json.load(f)


def jw(path, obj):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(obj, f)


# ====================================================================================== 1. part sizing
print("1. render parts are sized by the video clips their built pages hold (render_parts.build_parts):", flush=True)
RP = load("render_parts")
from studio import slice as SL, aibroll as AB                      # noqa: E402
PER, BUILDS, D, LIMIT = {}, [], 4.0, 40                            # shot id -> template clips on it, hf_build runs, shot length, limit


def project(slug, n):
    pr = os.path.join(PJ, slug)
    os.makedirs(os.path.join(pr, "media"), exist_ok=True)
    voice = os.path.join(pr, "voice.mp3")
    ff("-f", "lavfi", "-i", f"sine=f=220:d={n * D}", "-c:a", "libmp3lame", voice)
    jw(os.path.join(pr, "plan.json"), {"shots": [{"id": i + 1, "kind": "video", "start": i * D} for i in range(n)]})
    jw(os.path.join(pr, "words.json"), {"audio": voice, "duration": n * D, "words": [
        {"w": f"w{i}", "s": round(i * 0.5 + 0.1, 2), "e": round(i * 0.5 + 0.4, 2)} for i in range(int(n * D * 2))]})
    jw(os.path.join(pr, "sources.json"), {str(i + 1): {"file": f"media/shot_{i + 1}.mp4", "kind": "video"} for i in range(n)})
    return jl(pr, "plan.json")


def write_page(name):
    """the stand-in for `python -m studio.hf_build <part>`: the part's page with the <video> clips a style puts on each shot - its own
    clip (from 0.42 s before its cut), a light leak on every 3rd cut of THIS page (they move when the cuts move), the template's
    copies (half nested in its clip with no data-start of their own, half timed) - and a caption"""
    p = os.path.join(PJ, name)
    sh = jl(p, "plan.json")["shots"]
    total = jl(p, "words.json")["duration"] + 0.4
    out = []
    for i, s in enumerate(sh):
        st = 0.0 if i == 0 else float(s["start"])
        en = float(sh[i + 1]["start"]) if i + 1 < len(sh) else total
        cs = max(st - 0.42, 0.0) if i else 0.0
        out.append(f'<video id="s{s["id"]}" class="clip media" data-start="{cs:.3f}" data-duration="{en - cs:.3f}" data-media-start="0.3" '
                   f'src="media/s{s["id"]}.mp4"></video>')
        if i and i % 3 == 0:
            out.append(f'<video id="bn{i}" class="clip burn" data-start="{st - 0.37:.3f}" data-duration="0.320" src="media/bn{i}.mp4"></video>')
        n = PER.get(s["id"], 0)
        if n:
            out.append(f'<div id="t{s["id"]}" class="clip tpl" data-start="{st + 0.6:.3f}" data-duration="{en - st - 0.6:.3f}">'
                       + "".join(f'<div class="w"><video src="media/mm{j}_shot_{s["id"]}.mp4" muted></video></div>' for j in range(n // 2))
                       + "</div>")
            out += [f'<video id="v{s["id"]}_{j}" class="clip" data-start="{st + 1.0:.3f}" data-duration="1.000" src="media/lk{j}.mp4"></video>'
                    for j in range(n - n // 2)]
        out.append(f'<div id="c{s["id"]}" class="clip cap" data-start="{st + 0.2:.3f}" data-duration="0.800">WORDS</div>')
    os.makedirs(os.path.join(p, "hf"), exist_ok=True)
    with open(os.path.join(p, "hf", "index.html"), "w", encoding="utf-8") as f:
        f.write(f'<html><body><div id="root" data-composition-id="main" data-start="0" data-duration="{total:.3f}">\n'
                + "\n".join(out) + "\n</div></body></html>")


def fake_run(args, **kw):
    if list(args[1:3]) == ["-m", "studio.hf_build"]:
        BUILDS.append(args[3])
        write_page(args[3])
        return subprocess.CompletedProcess(args, 0)
    return real_run(args, **kw)


def build(slug, parts):
    BUILDS.clear()
    out = io.StringIO()
    subprocess.run = fake_run
    try:
        with contextlib.redirect_stdout(out):
            got = RP.build_parts(slug, parts, report=False)
    except Exception as e:                                         # noqa: BLE001
        got = f"{type(e).__name__}: {e}"
    finally:
        subprocess.run = real_run
    return got, out.getvalue()


def split(slug):
    """-> (parts.json's count, [each part's shots]) after a build"""
    n = jl(PJ, slug, "parts.json")["parts"]
    return n, [jl(PJ, f"{slug}_p{k}", "plan.json")["shots"] for k in range(1, n + 1)]


def videos(slug, k):
    with open(os.path.join(PJ, f"{slug}_p{k}", "hf", "index.html"), encoding="utf-8") as f:
        return len(re.findall(r"<video\b", f.read()))


saved = {"root": RP.ROOT, "ab": AB.PROJ, "env": os.environ.get("YTA_PART_VIDEOS"), "ram": getattr(RP, "_ram_gb", None)}
RP.ROOT, AB.PROJ = TMP, PJ                                         # (aibroll.apply: studio.slice runs it first - the temp projects)
os.environ["YTA_PART_VIDEOS"] = str(LIMIT)
# part 1 sizes parts on a 32 GB PC (the limit = YTA_PART_VIDEOS): under 12 GB the limit can only go down (1b, 2026-11-18) - with
# the real RAM reader these checks failed on every PC under 12 GB (its parts split again at 8 clips)
RP._ram_gb = lambda: 34.4
getattr(RP, "_RAM", {}).clear()
os.chdir(TMP)                                                      # studio.slice works in projects/ (relative paths)
try:
    # ---- a heavy style: shots 19-60 carry 4 template clips each (+ their own clip, a light leak on every 3rd cut)
    plan = project("_rpst_heavy", 60)
    PER.clear(); PER.update({i: 4 for i in range(19, 61)})
    asked = RP.default_parts(plan)
    got, log = build("_rpst_heavy", asked)
    ok(isinstance(got, int) and got > asked, f"a heavy style: build_parts returns the parts it built - {got} (the shot rule asked {asked})")
    if isinstance(got, int):
        n, plans = split("_rpst_heavy")
        vc = [videos("_rpst_heavy", k) for k in range(1, n + 1)]
        ok(n == got and not os.path.isdir(os.path.join(PJ, f"_rpst_heavy_p{n + 1}")),
           f"  parts.json says {n}, no part folder left over beyond it")
        ok(max(vc) <= LIMIT, f"  every part page holds at most {LIMIT} video clips: {vc}")
        ok([s["id"] for p in plans for s in p] == list(range(1, 61)), "  every shot in exactly one part, in order")
        ok(all(p and float(p[0]["start"]) == 0.0 for p in plans), "  every part starts on a shot's start (the cuts are shot starts)")
        ok([s["id"] for s in plans[0]] == list(range(1, 16)), "  the light first part keeps its cut (shots 1-15, as the shot rule cut it)")
        nw = sum(len(jl(PJ, f"_rpst_heavy_p{k}", "words.json")["words"]) for k in range(1, n + 1))
        ok(nw == len(jl(PJ, "_rpst_heavy", "words.json")["words"]), f"  no word lost or doubled at the new cuts ({nw})")
        vd = sum(dur(os.path.join(PJ, f"_rpst_heavy_p{k}", "voice_part.mp3")) for k in range(1, n + 1))
        ok(abs(vd - 60 * D) < 0.06 * n, f"  the voice slices cover the whole voice-over ({vd:.2f} s of {60 * D:.0f} s)")
    ok("split again into" in log and len(BUILDS) > (got if isinstance(got, int) else 0),
       f"  the build says it split again ({len(BUILDS)} part builds in all): "
       + next((x for x in log.splitlines() if "split again" in x), "(no line)")[:160])

    # ---- a plain style: each shot's own clip + a light leak on every 3rd cut (the built-in styles: up to ~20 a part)
    plan = project("_rpst_light", 56)
    PER.clear()
    asked = RP.default_parts(plan)
    got, log = build("_rpst_light", asked)
    n, plans = split("_rpst_light")
    ok(n == asked and len(BUILDS) == asked and "split again" not in log and [len(p) for p in plans] == [14] * 4,
       f"a plain style: the shot rule's {asked} parts of 14 shots, built once ({len(BUILDS)} part builds), nothing split again")
    ok(got == asked, f"  and build_parts says so ({got})")

    # ---- one shot that holds more than the limit by itself: a part of its own, and the build says so
    plan = project("_rpst_one", 30)
    PER.clear(); PER[10] = 50
    got, log = build("_rpst_one", RP.default_parts(plan))
    alone = isinstance(got, int) and any([s["id"] for s in p] == [10] for p in split("_rpst_one")[1])
    others = isinstance(got, int) and all(videos("_rpst_one", k) <= LIMIT for k, p in enumerate(split("_rpst_one")[1], 1)
                                          if [s["id"] for s in p] != [10])
    ok(alone and others, f"a single shot with 51 clips: a part of its own ({got} parts), every other part at most {LIMIT}")
    ok("WARNING" in log and "shot 10: " in log, "  and the build warns about it: "
       + next((x for x in log.splitlines() if "WARNING" in x), "(no line)")[:200])

    # ---- the pieces
    sv = getattr(RP, "shot_videos", None)
    page = ('<video data-start="0.000" src="a.mp4"></video><video class="burn" data-start="3.630" src="b.mp4"></video>'
            '<div class="clip" data-start="4.600" data-duration="2"><video src="c.mp4"></video><video src="d.mp4"></video></div>'
            '<video data-start="7.900" src="e.mp4"></video><div class="clip cap" data-start="8.2"></div><video data-start="11.5" src="f.mp4">')
    ok(sv is not None and sv(page, [0.0, 4.0, 8.0]) == [1, 3, 2],
       f"clips per shot: a light leak 0.37 s before its cut and the nested copies go to the shot they play in "
       f"({sv(page, [0.0, 4.0, 8.0]) if sv else 'no shot_videos'})")
    runs = getattr(RP, "_runs", None)
    if runs:
        r1, r2, r3 = runs([10] * 7, 40), runs([3, 4] * 7 + [3], 40), runs([1, 1, 45, 1, 1], 40)
        sums = lambda c, r: [sum(c[a:b]) for a, b in zip(r, r[1:] + [len(c)])]
        ok(r1 == [0, 4] and len(r2) == 2 and max(sums([3, 4] * 7 + [3], r2)) <= 28 and r3 == [0, 2, 3],
           f"the cuts: the fewest runs, as even as they can be ({sums([10] * 7, r1)}, {sums([3, 4] * 7 + [3], r2)}); "
           f"a shot over the limit alone ({sums([1, 1, 45, 1, 1], r3)})")
    else:
        ok(False, "the cuts: no render_parts._runs")
    pw = getattr(RP, "page_weight", None)
    ok(pw is not None and pw("_rpst_light", 1) == (14 + 4, 1 + 14 + 4 + 14),
       f"render.log's numbers for a page: its video clips and its timed elements ({pw('_rpst_light', 1) if pw else 'no page_weight'})")
finally:
    subprocess.run = real_run
    os.chdir(ROOT)
    RP.ROOT, AB.PROJ = saved["root"], saved["ab"]
    if saved["ram"] is not None:
        RP._ram_gb = saved["ram"]
    else:                                                          # (RP_SELFTEST_CODE before 1b: no RAM reader to put back)
        del RP._ram_gb
    getattr(RP, "_RAM", {}).clear()
    os.environ.pop("YTA_PART_VIDEOS", None)
    if saved["env"] is not None:
        os.environ["YTA_PART_VIDEOS"] = saved["env"]

# ---- the limit and the render workers on a 16 GB / a 32 GB PC
saved = {"ram": RP._ram_gb, "cpu": os.cpu_count, "w": os.environ.pop("YTA_RENDER_WORKERS", None), "pv": os.environ.pop("YTA_PART_VIDEOS", None)}
try:
    os.cpu_count = lambda: 12
    got = {}
    for gb in (17.2, 34.4):                                        # (16 / 32 GB of RAM as Windows reports them, in GB of 10^9 bytes)
        RP._ram_gb = lambda gb=gb: gb
        getattr(RP, "_RAM", {}).clear()
        got[gb] = (RP._workers(1), RP._workers(2), getattr(RP, "part_videos", lambda: None)())
    ok(got[17.2][:2] == (5, 2) and got[34.4][:2] == (8, 4),
       f"render workers never above HyperFrames' own memory rule (half the RAM, 1.5 GB a worker), 12 threads: 16 GB -> "
       f"{got[17.2][0]} (2 parts at once: {got[17.2][1]} each), 32 GB -> {got[34.4][0]} ({got[34.4][1]})")
    os.environ["YTA_PART_VIDEOS"] = "25"
    ok(got[17.2][2] == 30 and got[34.4][2] == 40 and getattr(RP, "part_videos", lambda: None)() == 25,
       f"the most video clips a part: 30 on a 16 GB PC, 40 from 24 GB, YTA_PART_VIDEOS sets it ({got[17.2][2]}, {got[34.4][2]})")
finally:
    RP._ram_gb, os.cpu_count = saved["ram"], saved["cpu"]
    getattr(RP, "_RAM", {}).clear()
    os.environ.pop("YTA_PART_VIDEOS", None)
    for k, v in (("YTA_RENDER_WORKERS", saved["w"]), ("YTA_PART_VIDEOS", saved["pv"])):
        if v is not None:
            os.environ[k] = v

# ---- 2026-11-18 (bug mwlc0gxd: a 25-min GTA video never finished on a PC with 7.5 GB of RAM - its parts held up to 30 video clips,
# HyperFrames extracts the frames of every clip of a part at once and renders with the Chrome workers render_parts forced): the part
# sizing follows the PC's RAM (big PCs keep their numbers), a low-RAM PC says so in one plain line, and a part that still dies of
# memory is cut in two and rendered again by itself - never "failed twice"
print("1b. a PC with little RAM (bug mwlc0gxd): smaller parts, one plain line, a part that dies of memory cut in two:", flush=True)
GIB = 2 ** 30 / 1e9                                                # (Windows' "7.5 GB" = 7.5 x 2^30 bytes; _ram_gb counts 10^9)
# a 7.5 GB PC: (video clips a part, Chrome workers a part, parts at once) by its CPU threads - one clip's frame extraction (ffmpeg)
# measured 0.21 / 0.34 / 0.47 GB on 4 / 8 / 12 threads, ~3 GB a part's clips at once
LOW = {4: (12, 1, 1), 8: (8, 1, 1), 12: (6, 1, 1)}
from studio import progress as PRG                                 # noqa: E402
saved = {"ram": RP._ram_gb, "cpu": os.cpu_count, "w": os.environ.pop("YTA_RENDER_WORKERS", None), "pv": os.environ.pop("YTA_PART_VIDEOS", None),
         "root": RP.ROOT, "ab": AB.PROJ, "render": RP._render, "join": RP.join_and_qc, "sweep": RP.sweep_tmp, "set": PRG.set}
CALLS, JOINED, PLAIN = [], [], set()                               # (part, its clips) rendered, the joins' part counts, parts failing plainly


def fake_render(slug, k, workers=None, low=None, say=None):
    """HyperFrames on a PC that runs out of memory: a part over DIE_OVER clips - or holding one of MEM_SHOT's shots with more than
    4 clips (a PC with less free memory than its RAM promises) - dies of memory (its log says what HyperFrames says when its clips'
    ffmpeg die of memory); a part in PLAIN fails for another reason; any other part renders (its out/part.mp4 names its shots)"""
    pk = os.path.join(PJ, f"{slug}_p{k}")
    n = videos(slug, k)
    ids = {s["id"] for s in jl(pk, "plan.json")["shots"]}
    CALLS.append((slug, k, n, workers))
    os.makedirs(os.path.join(pk, "out"), exist_ok=True)
    mem = n > DIE_OVER[0] or (n > MEM_MIN[0] and ids & MEM_SHOT)
    if mem or (slug, k) in PLAIN:
        with open(os.path.join(pk, "hf", "render.log"), "w", encoding="utf-8") as f:
            f.write(f"Extracting frames from video 1/{n}\n" + ("[ERROR] Composition has zero duration (Runtime ready: true)\n" if not mem else
                    f"[ERROR] Video extraction failed for 9 source(s) [VIDEO_EXTRACT_FAILED; ffmpeg_failed=9]: FFmpeg exited with code "
                    f"3221225495\n"))
        return k, False, 1.0
    with open(os.path.join(pk, "out", "part.mp4"), "w", encoding="utf-8") as f:
        f.write(f"render of {[s['id'] for s in jl(pk, 'plan.json')['shots']]}")
    return k, True, 1.0


DIE_OVER, MEM_SHOT, MEM_MIN = [24], set(), [4]


def run_case(slug, only=None):
    """the real render_parts._run (one part at a time) on a 56-shot project: the fake build, the fake HyperFrames, the join recorded
    -> (what _run returned, the project's render.log, its parts.json count)"""
    CALLS.clear(); JOINED.clear()
    subprocess.run = fake_run
    try:
        with contextlib.redirect_stdout(io.StringIO()):
            res = RP._run(slug, None, 1, only)
    except Exception as e:                                         # noqa: BLE001
        res = f"{type(e).__name__}: {e}"
    finally:
        subprocess.run = real_run
    with open(os.path.join(PJ, slug, "render.log"), encoding="utf-8") as f:
        log = f.read()
    return res, log, jl(PJ, slug, "parts.json")["parts"]


try:
    size, line = {}, {}
    for t in (4, 8, 12):
        os.cpu_count = lambda t=t: t
        RP._ram_gb = lambda: 7.5 * GIB
        RP._RAM.clear()
        size[t] = (RP.part_videos(), RP._workers(1), RP.auto_jobs())
        line[t] = getattr(RP, "memory_line", lambda: None)()
    ok(all(size[t] == LOW[t] for t in LOW), "a 7.5 GB PC: at most 12 / 8 / 6 video clips a part on 4 / 8 / 12 threads, 1 Chrome worker, "
       f"1 part at a time - {size[4]}, {size[8]}, {size[12]}")
    l7 = line[8] or ""
    ok(l7.startswith("[render] ") and "7.5 GB" in l7 and "8 video clips" in l7 and "\n" not in l7,
       f"  the 7.5 GB PC says it in one plain [render] line: {l7 or line[8]}")
    os.cpu_count = lambda: 12
    for gb in (16, 32):
        RP._ram_gb = lambda gb=gb: gb * GIB
        RP._RAM.clear()
        size[gb] = (RP.part_videos(), RP._workers(1), RP.auto_jobs())
        line[gb] = getattr(RP, "memory_line", lambda: None)()
    ok(size[16] == (30, 5, 2) and size[32] == (40, 8, 2) and line[16] == "" and line[32] == "",
       f"  16 GB / 32 GB PCs (12 threads) keep their numbers - 30 / 5 / 2 and 40 / 8 / 2: {size[16]}, {size[32]} - and say nothing "
       f"new ({line[16]!r}, {line[32]!r})")

    RP.ROOT, AB.PROJ = TMP, PJ
    os.chdir(TMP)
    PER.clear()
    os.cpu_count = lambda: 8
    for gb, slug in ((7.5, "_rpst_ram7"), (16, "_rpst_ram16")):     # a plain style: 4 parts of 14 shots, 18 video clips each
        RP._ram_gb = lambda gb=gb: gb * GIB
        RP._RAM.clear()
        plan = project(slug, 56)
        size[gb] = build(slug, RP.default_parts(plan))[0]
    vc = [videos("_rpst_ram7", k) for k in range(1, size[7.5] + 1)] if isinstance(size[7.5], int) else []
    ok(isinstance(size[7.5], int) and size[7.5] > 4 and vc and max(vc) <= LOW[8][0] and size[16] == 4,
       f"  the 7.5 GB PC's build (8 threads) cuts a plain style's 4 parts of 18 clips again ({size[7.5]} parts of {vc} clips), the "
       f"16 GB PC's keeps them ({size[16]} parts)")

    # ---- the render on a 7.5 GB PC (8 threads): the part holding shot 20 dies of memory although it is under the PC's limit (less
    # free memory than the RAM promises)
    RP._ram_gb = lambda: 7.5 * GIB
    RP._RAM.clear()
    RP._render, RP.sweep_tmp = fake_render, lambda shared=False, part=None: (0.0, [])
    RP.join_and_qc = lambda slug, parts, plan=None, doctor=True: JOINED.append(parts) or True
    PRG.set = lambda *a, **kw: None
    project("_rpst_oom", 56)
    n0 = build("_rpst_oom", 4)[0]
    MEM_SHOT.add(20)
    res, log, n = run_case("_rpst_oom")
    plans = [jl(PJ, f"_rpst_oom_p{k}", "plan.json")["shots"] for k in range(1, n + 1)]
    died = [c for c in CALLS if c[2] > 4 and any(s["id"] == 20 for s in jl(PJ, f"_rpst_oom_p{c[1]}", "plan.json")["shots"])]
    ok(res is True and JOINED == [n] and n == n0 + 1,
       f"a part that dies of memory: cut in two and rendered again, the video joined from {JOINED} parts ({res!r}, {n0} -> {n} parts)")
    ok(len(CALLS) == n0 + 2,
       f"  rendered once, then its two halves once each - never the same heavy part twice: {[c[1:3] for c in CALLS]}")
    ok(all(c[3] == RP.LOW_RAM_WORKERS for c in CALLS[n0:]) and len(CALLS) > n0,
       f"  the halves keep 1 Chrome worker on a PC with little RAM (review finding 1): {[c[3] for c in CALLS[n0:]]}")
    outs = [open(os.path.join(PJ, f"_rpst_oom_p{k}", "out", "part.mp4"), encoding="utf-8").read() if os.path.isfile(
        os.path.join(PJ, f"_rpst_oom_p{k}", "out", "part.mp4")) else "" for k in range(1, n + 1)]
    ok(all(o == f"render of {[s['id'] for s in p]}" for o, p in zip(outs, plans)) and [s["id"] for p in plans for s in p] == list(range(1, 57)),
       "  the parts after it moved up one with their renders (never rendered again), every shot in exactly one part, in order")
    ok("ran out of memory" in log and "cut in two" in log and "STOPPED" not in log and "retry" not in log,
       "  render.log says it in plain words: " + next((x for x in log.splitlines() if "memory" in x), "(no line)")[:220])

    # ---- review finding 3: an --only re-render (the render doctor's too) never renumbers the parts - the memory death gets the
    # plain retry with 1 worker, parts.json unchanged
    for k in range(1, n + 1):
        pt = os.path.join(PJ, f"_rpst_oom_p{k}", "out", "part.mp4")
        if os.path.isfile(pt):
            os.remove(pt)
    k20 = next(k for k in range(1, n + 1) if any(s["id"] == 20 for s in jl(PJ, f"_rpst_oom_p{k}", "plan.json")["shots"]))
    MEM_MIN[0] = 2                                                # (the PC has even less free memory now: its half dies too)
    rs = RP._refresh_parts
    RP._refresh_parts = lambda slug, todo, parts: True
    try:
        res2, log2, n2 = run_case("_rpst_oom", only=[k20])
    finally:
        RP._refresh_parts = rs
        MEM_MIN[0] = 4
    ok(n2 == n and res2 is False and "cut in two" not in log2.split("re-rendering parts")[-1] and [c[1] for c in CALLS] == [k20, k20]
       and all(c[3] == RP.LOW_RAM_WORKERS for c in CALLS[1:]),
       f"  an --only run keeps its part numbers (review finding 3): parts {n} -> {n2}, renders {[c[1:] for c in CALLS]}")
    MEM_SHOT.clear()

    # ---- review finding 5: a 16 GB PC whose part's log reads like a memory death gets the plain retry as before - never a split
    RP._ram_gb = lambda: 16 * GIB
    RP._RAM.clear()
    project("_rpst_big", 56)
    MEM_SHOT.add(20)                                              # (part 2 holds shot 20: its log reads like a memory death)
    try:
        res3, log3, n3 = run_case("_rpst_big")
    finally:
        MEM_SHOT.clear()
    ok(n3 == 4 and "cut in two" not in log3 and "retry" in log3 and all(c[3] is None for c in CALLS[4:]),
       f"  a 16 GB PC: a part whose log reads like a memory death is retried as it is, never cut ({n3} parts, retries "
       f"{[c[1:] for c in CALLS[4:]]})")
    RP._ram_gb = lambda: 7.5 * GIB
    RP._RAM.clear()

    # ---- review finding 2: YTA_PART_VIDEOS can only LOWER the low-RAM cap; on a 16 GB PC it still sets it
    os.cpu_count = lambda: 8
    pv = {}
    for gb, val in ((7.5, "40"), (7.5, "5"), (16, "20")):
        RP._ram_gb = lambda gb=gb: gb * GIB
        RP._RAM.clear()
        os.environ["YTA_PART_VIDEOS"] = val
        pv[(gb, val)] = RP.part_videos()
    os.environ.pop("YTA_PART_VIDEOS", None)
    ok(pv == {(7.5, "40"): 8, (7.5, "5"): 5, (16, "20"): 20},
       f"YTA_PART_VIDEOS on a 7.5 GB PC only lowers its limit (40 -> 8, 5 -> 5), a 16 GB PC still sets it (20) (review finding 2): {pv}")

    # ---- review finding 4: Cloud render's local build sizes the parts for the RENTED box, never this PC's low RAM
    RP._ram_gb = lambda: 7.5 * GIB
    RP._RAM.clear()
    project("_rpst_cloud", 56)
    got = []
    real_bp = RP.build_parts
    try:
        cb = build("_rpst_cloud", 4)
        RP.build_parts = lambda slug, parts, env=None, report=True, videos=None: got.append(videos) or parts
        from studio import cloud as CL, ffmix as FMX, vendor as VND
        hp, lz, cpj = FMX.hf_premix, VND.localize, CL.PROJ
        FMX.hf_premix, VND.localize, CL.PROJ = (lambda *a, **kw: None), (lambda *a, **kw: None), PJ
        try:
            CL._build("_rpst_cloud", 4)
        finally:
            FMX.hf_premix, VND.localize, CL.PROJ = hp, lz, cpj
    finally:
        RP.build_parts = real_bp
    subprocess.run = fake_run
    try:
        with contextlib.redirect_stdout(io.StringIO()):
            box = RP.build_parts("_rpst_cloud", 4, report=False, videos=RP.PART_VIDEOS)
    finally:
        subprocess.run = real_run
    ok(got == [RP.PART_VIDEOS] and box == 4 and isinstance(cb[0], int) and cb[0] > 4,
       f"Cloud render builds the box's parts (30 clips: {box} parts) where this 7.5 GB PC cuts them for itself ({cb[0]}) - "
       f"cloud._build passes videos={got} (review finding 4)")

    # ---- a part that fails for another reason: not a memory death - the plain retry as before (no split), then STOPPED
    RP._ram_gb = lambda: 16 * GIB                                  # (a 16 GB PC: the plain style's 4 parts of 18 clips stay 4)
    RP._RAM.clear()
    project("_rpst_plain", 56)
    PLAIN.add(("_rpst_plain", 2))
    res, log, n = run_case("_rpst_plain")
    PLAIN.clear()
    dm, fl = getattr(RP, "died_of_memory", None), getattr(RP, "_FLOOR", None)
    ok(dm is not None and not dm("_rpst_plain", 2) and res is False and n == 4 and [c[1] for c in CALLS][-1] == 2
       and "cut in two" not in log and "STOPPED" in log,
       f"a part that fails for another reason is no memory death: retried once as it is, never cut ({[c[1] for c in CALLS]}, {n} "
       f"parts, {res!r})")

    # ---- the PC's own memory: a part whose render saw the PC's free memory run out died of memory, whatever its log says
    if dm and fl is not None:
        fl[("_rpst_plain", 2)] = (0.2, 6.0)
        low_mem = dm("_rpst_plain", 2)
        fl[("_rpst_plain", 2)] = (3.1, 6.0)
        ok(low_mem and not dm("_rpst_plain", 2),
           "  a failed part whose render saw the PC's free memory fall to 0.2 GB died of memory, at 3.1 GB it did not")
    else:
        ok(False, "  a failed part whose render saw the PC's free memory run out: no render_parts.died_of_memory / _FLOOR")
finally:
    subprocess.run = real_run
    os.chdir(ROOT)
    RP._ram_gb, os.cpu_count, RP.ROOT, AB.PROJ = saved["ram"], saved["cpu"], saved["root"], saved["ab"]
    RP._render, RP.join_and_qc, RP.sweep_tmp, PRG.set = saved["render"], saved["join"], saved["sweep"], saved["set"]
    RP._RAM.clear()
    os.environ.pop("YTA_PART_VIDEOS", None)
    for k, v in (("YTA_RENDER_WORKERS", saved["w"]), ("YTA_PART_VIDEOS", saved["pv"])):
        if v is not None:
            os.environ[k] = v

# ====================================================================================== 2. template copies
print("2. a template's copy of the shot's own clip is slowed like that clip (hf_build):", flush=True)
with contextlib.redirect_stdout(io.StringIO()):
    HB = load("hf_build")
WORK = os.path.join(TMP, "hfwork")
WORDS = [("the", 0.5), ("first", 1.0), ("shot", 1.5), ("then", 4.5), ("a", 6.0), ("very", 8.0), ("late", 11.0), ("word", 11.5)]


def hf_case(slug, secs):
    """two shots, the 2nd = 4.0-14.0 s (the part's last shot) with a clip of `secs` s and a highlight box pinned to 'late' (11 s)
    over its own footage -> (page, build log, hf folder)"""
    pr = os.path.join(WORK, "projects", slug)
    os.makedirs(os.path.join(pr, "media"), exist_ok=True)
    clip(os.path.join(pr, "media", "shot_1.mp4"), 6.0)
    clip(os.path.join(pr, "media", "shot_2.mp4"), secs, "smptebars")
    voice = os.path.join(pr, "voice.mp3")
    ff("-f", "lavfi", "-i", "sine=f=200:d=13.6", "-c:a", "libmp3lame", voice)
    jw(os.path.join(pr, "words.json"), {"audio": voice, "duration": 13.6, "words": [{"w": w, "s": s, "e": s + 0.3} for w, s in WORDS]})
    jw(os.path.join(pr, "plan.json"), {"motion": True, "captions": False, "icons": False, "burns": 0, "wipes": 0, "glitch": False,
                                       "money_rain": False, "shots": [
                                           {"id": 1, "kind": "video", "start": 0.0},
                                           {"id": 2, "kind": "video", "start": 4.0,
                                            "template": {"type": "highlight_box", "text": "LATE WORD", "at_word": "late"}}]})
    jw(os.path.join(pr, "sources.json"), {"1": {"file": "media/shot_1.mp4", "kind": "video"}, "2": {"file": "media/shot_2.mp4", "kind": "video"}})
    out = io.StringIO()
    os.chdir(WORK)                                                 # hf_build reads projects/<slug> from here
    try:
        with contextlib.redirect_stdout(out):
            HB.build(slug)
    finally:
        os.chdir(ROOT)
    hf = os.path.join(pr, "hf")
    with open(os.path.join(hf, "index.html"), encoding="utf-8") as f:
        return f.read(), out.getvalue(), hf


def tags(page):
    """every <video> of a page -> [(src, data-start, data-duration, data-media-start)]"""
    g = lambda t, a: (re.search(r'(?<![\w-])' + a + r'="([^"]*)"', t) or [None, None])[1]
    return [(g(t, "src"), float(g(t, "data-start") or 0), float(g(t, "data-duration") or 0), float(g(t, "data-media-start") or 0))
            for t in re.findall(r"<video\b[^>]*>", page)]


def frame(p, t):
    return real_run(["ffmpeg", "-v", "error", "-ss", f"{t:.3f}", "-i", p, "-frames:v", "1", "-s", "64x36", "-f", "rawvideo", "-pix_fmt",
                     "rgb24", "-"], capture_output=True).stdout


saved = {"repo": HB.REPO, "sfx": os.environ.get("YTA_NO_AUTO_SFX")}
HB.REPO = WORK                                                     # (the template's footage path is read against it: the temp project)
os.environ["YTA_NO_AUTO_SFX"] = "1"
try:
    page, log, hf = hf_case("_rpst_short", 5.0)
    vs = tags(page)
    lens = {src: dur(os.path.join(hf, src)) for src, *_ in vs}
    copy = next((v for v in vs if re.fullmatch(r"media/mm\d+_shot_2\.mp4", v[0] or "")), None)
    ok(copy is not None and copy[3] > 5.0, f"the highlight box comes in on 'late' and carries the shot's footage on: its copy starts "
       f"{copy[3] if copy else '?'} s into the clip (the shot's 5 s clip was slowed to fit its 10.4 s)")
    bad = [f"{s} starts {ms:.2f} s into a {lens[s]:.2f} s file" for s, st, d, ms in vs if ms >= lens[s] - 1 / 30]
    ok(not bad, "every <video> of the page starts inside its own file - HyperFrames stops the whole part on one that does not"
       + (f": {bad}" if bad else ""))
    if copy:
        ok(abs(lens[copy[0]] - lens["media/s2.mp4"]) < 0.05 and copy[3] + copy[2] <= lens[copy[0]] + 0.05,
           f"  the copy is slowed like the shot's own clip ({lens[copy[0]]:.2f} s, the shot's {lens['media/s2.mp4']:.2f} s) and plays to "
           f"its end without running out ({copy[3]:.2f} + {copy[2]:.2f} s)")
        a, b = frame(os.path.join(hf, copy[0]), copy[3] + 0.5), frame(os.path.join(hf, "media", "s2.mp4"), copy[3] + 0.5)
        ok(bool(a) and a == b, "  and shows the shot's own frame at that moment (no jump when the template comes in)")
    ok("WARNING" not in log, "  the build needs no guard for it (no WARNING)")

    page, log, hf = hf_case("_rpst_long", 12.0)
    vs = tags(page)
    copy = next((v for v in vs if re.fullmatch(r"media/mm\d+_shot_2\.mp4", v[0] or "")), None)
    ok(copy is not None and abs(dur(os.path.join(hf, copy[0])) - 12.0) < 0.1 and abs(copy[3] - 7.47) < 0.01 and "slowed" not in log,
       "a long clip: its copy as before (its own 12 s, not slowed, on the same frame 7.47 s in)")
except Exception as e:                                             # noqa: BLE001
    ok(False, f"the page build: {type(e).__name__}: {e}")
finally:
    os.chdir(ROOT)
    HB.REPO = saved["repo"]
    os.environ.pop("YTA_NO_AUTO_SFX", None)
    if saved["sfx"] is not None:
        os.environ["YTA_NO_AUTO_SFX"] = saved["sfx"]

g = os.path.join(TMP, "guard")
os.makedirs(os.path.join(g, "media"))
clip(os.path.join(g, "media", "g.mp4"), 2.0, size="320x180")
gl = dur(os.path.join(g, "media", "g.mp4"))
guard = getattr(HB, "_guard_media_starts", None)
if guard:
    els = ['<video id="a" class="clip" data-start="1.000" data-duration="1.500" data-media-start="6.000" src="media/g.mp4"></video>',
           '<div id="b" class="clip tpl" data-start="2.000" data-duration="0.500"><video data-media-start="2.500" src="media/g.mp4" muted></video></div>',
           '<video id="c" class="clip" data-start="0.000" data-duration="1.000" data-media-start="0.500" src="media/g.mp4"></video>',
           '<video id="d" class="clip media" data-start="0.000" data-duration="4.000" data-media-start="0.3" src="media/g.mp4"></video>']
    before = list(els)
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        n1 = guard(els, g)
        n2 = guard(list(els), g)
    ms = [float(re.search(r'data-media-start="([\d.]+)"', e).group(1)) for e in els]
    ok(n1 == 2 and n2 == 0 and abs(ms[0] - (gl - 1.5 - 1 / 30)) < 0.002 and abs(ms[1] - (gl - 0.5 - 1 / 30)) < 0.002
       and els[2:] == before[2:] and out.getvalue().count("WARNING") == 2,
       f"the guard: a clip that starts past its {gl:.2f} s file plays its last stretch instead ({ms[0]:.2f} s; a nested one by the "
       f"clip around it: {ms[1]:.2f} s), with a WARNING; a clip inside its file and the shot clips untouched; a 2nd pass moves nothing")
else:
    ok(False, "the guard: no hf_build._guard_media_starts")

src = os.path.join(g, "src.mp4")
clip(src, 2.0, size="320x180")
dst = os.path.join(g, "media", "n1.mp4")


def cut_off(args, **kw):                                           # ffmpeg stops half-way (a closed console, a killed build)
    if args and args[0] == "ffmpeg" and "libx264" in args:
        with open(args[-1], "wb") as f:
            f.write(b"half an mp4")
        return subprocess.CompletedProcess(args, 1)
    return real_run(args, **kw)


subprocess.run = cut_off
try:
    try:
        HB.norm_video(src, dst)
        raised = False
    except RuntimeError:
        raised = True
finally:
    subprocess.run = real_run
left = sorted(os.listdir(os.path.join(g, "media")))
ok(raised and not os.path.exists(dst) and not any(f.endswith(".tmp") for f in left),
   f"an encode cut off half-way: an error, and no broken file under the clip's name (nor a .tmp): {left}")
try:
    HB.norm_video(src, dst)                                        # the next build / retry
except Exception as e:                                             # noqa: BLE001
    print("   ", type(e).__name__, e)
ok(abs(dur(dst) - 2.0) < 0.1, f"  the next build makes it again: a whole clip ({dur(dst):.2f} s), never the broken one reused")

# ====================================================================================== 3. the sound pass
print("3. the sound pass on a PC whose Windows blocks numba (sounddesign apply):", flush=True)
SOUND = r'''
import importlib.abc, importlib.util, json, os, sys
root, code, work, mode = sys.argv[1:5]
class _Blocked(importlib.abc.MetaPathFinder):                       # Smart App Control / an antivirus: numba's DLL does not load
    def find_spec(self, name, path=None, target=None):
        if name.split(".")[0] in ("numba", "llvmlite"):
            raise ImportError("DLL load failed while importing _helperlib: An Application Control policy has blocked this file.")
        return None
if mode == "blocked":
    sys.meta_path.insert(0, _Blocked())
sys.dont_write_bytecode = True
sys.path.insert(0, root)
import studio
if code:
    spec = importlib.util.spec_from_file_location("studio.sounddesign", os.path.join(code, "sounddesign.py"))
    SD = importlib.util.module_from_spec(spec); sys.modules["studio.sounddesign"] = SD; studio.sounddesign = SD; spec.loader.exec_module(SD)
else:
    from studio import sounddesign as SD
SD.ROOT, SD.MUSIC = work, os.path.join(work, "music")
try:
    out = SD.apply("snd", os.path.join(work, "projects", "snd", "out", "video.mp4"), no_sfx=True)
    st = json.load(open(SD.SD("snd", "music_stats.json"), encoding="utf-8"))
    print("RESULT " + json.dumps({"ok": bool(out) and os.path.isfile(out), "tail_at": st.get("tail_at")}))
except BaseException as e:
    print("RESULT " + json.dumps({"ok": False, "error": f"{type(e).__name__}: {str(e)[:300]}"}))
'''
SW = os.path.join(TMP, "snd")
sp = os.path.join(SW, "projects", "snd")
for d in ("music", os.path.join("projects", "snd", "sound"), os.path.join("projects", "snd", "out")):
    os.makedirs(os.path.join(SW, d), exist_ok=True)
ff("-f", "lavfi", "-i", "sine=f=220:d=30:sample_rate=48000", "-f", "lavfi", "-i",   # a tone + a click every 0.5 s (120 bpm), 30 s
   "aevalsrc='if(lt(mod(t,0.5),0.03),0.9*sin(2*PI*1500*t),0)':d=30:s=48000", "-filter_complex",
   "[0][1]amix=inputs=2:normalize=0,aformat=channel_layouts=stereo", os.path.join(SW, "music", "beat120.wav"))
ff("-f", "lavfi", "-i", "sine=f=300:d=20:sample_rate=48000", "-c:a", "libmp3lame", os.path.join(sp, "voice.mp3"))
ff("-f", "lavfi", "-i", "color=c=black:s=320x180:r=30:d=20", "-i", os.path.join(sp, "voice.mp3"), "-c:v", "libx264", "-preset", "ultrafast",
   "-pix_fmt", "yuv420p", "-c:a", "aac", "-shortest", os.path.join(sp, "out", "video.mp4"))
jw(os.path.join(sp, "words.json"), {"audio": os.path.join(sp, "voice.mp3"), "duration": 19.6,
                                    "words": [{"w": f"w{i}", "s": round(1.0 + i * 0.4, 2), "e": round(1.3 + i * 0.4, 2)} for i in range(40)]})
jw(os.path.join(sp, "plan.json"), {"shots": [{"id": 1, "start": 0.0, "kind": "video"}, {"id": 2, "start": 10.0, "kind": "video"}]})
jw(os.path.join(sp, "sound", "cues.json"), {"v": 2, "cues": [], "music": {"file": "beat120.wav", "db": -22}})
jw(os.path.join(sp, "sound", "cuts.json"), [10.0])
total = dur(os.path.join(sp, "out", "video.mp4"))
res = {}
for mode in ("blocked", "normal"):
    t0 = time.time()
    r = real_run([sys.executable, "-B", "-c", SOUND, ROOT, CODE, SW, mode], capture_output=True, text=True, errors="replace", timeout=900,
                 env=dict(os.environ, PYTHONDONTWRITEBYTECODE="1"))
    line = next((x for x in reversed(r.stdout.splitlines()) if x.startswith("RESULT ")), None)
    res[mode] = json.loads(line[7:]) if line else {"ok": False, "error": (r.stderr or r.stdout)[-300:]}
    res[mode]["s"] = round(time.time() - t0)
b, n = res["blocked"], res["normal"]
ok(b.get("ok") and b.get("tail_at") is not None and abs(b["tail_at"] - round(total - 2.2, 2)) < 0.02,
   f"numba blocked: the sound pass finishes, the music ends on the plain cut 2.2 s before the end ({b.get('tail_at')} of a "
   f"{total:.2f} s video{', ' + b['error'] if b.get('error') else ''})")
ok(n.get("ok") and n.get("tail_at") is not None and total - 2.2 - 2.5 - 0.02 <= n["tail_at"] <= total - 2.2 + 0.02,
   f"numba working: as before, it ends on a beat in the last seconds ({n.get('tail_at')}{', ' + n['error'] if n.get('error') else ''})")

# ====================================================================================== 4. the final QC: a still holding is design
print("4. the final QC (join_and_qc - every render: local, assembly line, cloud): a still / card holding in its own shot is design, "
      "a frozen clip is not:", flush=True)
RD = load("renderdoctor")
from studio import progress as PRG                                 # noqa: E402


def qc_video(path, pieces):
    """pieces = [(seconds moving, seconds frozen)] one after another: testsrc2 scrolls, tpad clones its last frame (a static picture)"""
    fl, lab = [], []
    for k, (mv, hold) in enumerate(pieces):
        fl.append(f"testsrc2=size=320x180:rate=30:duration={mv}" + (f",tpad=stop_mode=clone:stop_duration={hold}" if hold else "")
                  + f",format=yuv420p,setsar=1[v{k}]")
        lab.append(f"[v{k}]")
    fl.append("".join(lab) + f"concat=n={len(pieces)}:v=1:a=0[o]")
    total = sum(a + b for a, b in pieces)
    ff("-f", "lavfi", "-i", f"sine=f=220:d={total}:sample_rate=48000", "-filter_complex", ";".join(fl), "-map", "[o]", "-map", "0:a",
       "-c:v", "libx264", "-preset", "ultrafast", "-pix_fmt", "yuv420p", "-r", "30", "-c:a", "aac", "-shortest", path)


def qc_case(slug, shots, reg, pieces):
    """a 1-part render of that plan joined + QC'd by the real join_and_qc (progress and the render doctor recorded, not run)
    -> (its progress lines, the doctor's calls, render.log's JOINED line)"""
    pr = os.path.join(PJ, slug)
    os.makedirs(os.path.join(PJ, f"{slug}_p1", "out"), exist_ok=True)
    os.makedirs(pr, exist_ok=True)
    jw(os.path.join(pr, "plan.json"), {"shots": shots})
    jw(os.path.join(pr, "sources.json"), reg)
    qc_video(os.path.join(PJ, f"{slug}_p1", "out", "part.mp4"), pieces)
    calls, doc = [], []
    real = (PRG.set, RD.fix, RD.summary, RP.ROOT, os.environ.pop("YTA_NO_DOCTOR", None))
    PRG.set = lambda s, step, pct, detail="", quiet=False: calls.append((step, int(pct), detail))
    RD.fix = lambda s, rounds=2: doc.append(s) or {"issues": [{"kind": "frozen"}], "counts": {}}
    RD.summary = lambda rep: "[doctor] (stand-in)"
    RP.ROOT = TMP
    try:
        RP.join_and_qc(slug, 1, None)
    except Exception as e:                                         # noqa: BLE001
        calls.append(("crash", 0, f"{type(e).__name__}: {e}"))
    finally:
        PRG.set, RD.fix, RD.summary, RP.ROOT = real[:4]
        if real[4] is not None:
            os.environ["YTA_NO_DOCTOR"] = real[4]
    try:
        joined = next((x for x in open(os.path.join(pr, "render.log"), encoding="utf-8").read().splitlines() if " JOINED " in x), "")
    except OSError:
        joined = ""
    return calls, doc, joined


V = {"kind": "video", "file": "media/clip.mp4"}
# 16 s: a clip (0-4), a shot the plan calls "video" whose clip was replaced by a PHOTO (4-8, sources.json kind image: hf_build plays
# it as a still - shot 35 of the 2026-11-14 cloud render) holding 3 s still (its still_hold), a clip (8-12), a plan card holding its
# words for 3 s (12-16, to the end)
calls, doc, joined = qc_case("_rpst_qc_held", [{"id": 1, "start": 0, "kind": "video"}, {"id": 2, "start": 4, "kind": "video"},
                                               {"id": 3, "start": 8, "kind": "video"}, {"id": 4, "start": 12, "kind": "card"}],
                             {"1": V, "2": {"kind": "image", "file": "media/photo.jpg"}, "3": V, "4": {"kind": "card"}},
                             [(4, 0), (1, 3), (4, 0), (1, 3)])
end = [c for c in calls if c[0] in ("qc", "crash")][-1:] or [("-", 0, "no progress line")]
ok(end[0][:2] == ("qc", 100) and end[0][2].startswith("clean"),
   f"a photo and a card holding still for 3 s inside their own shots: the QC is clean (progress {end[0]})")
ok(not doc, f"  ... and the render doctor is not started for them ({len(doc)} call(s))")
m = re.search(r"holding in their own shot .*\[([\d., ]+)\]", joined)
ok("frozen at none" in joined and m is not None and [round(float(x)) for x in m.group(1).split(",")] == [5, 13],
   f"  ... render.log names them as the design, never as frozen: {joined[joined.find('frozen at'):][:200]}")
# the same 3 s static picture inside a CLIP's shot (a clip that stopped moving) is still reported - and the doctor runs
calls, doc, joined = qc_case("_rpst_qc_clip", [{"id": 1, "start": 0, "kind": "video"}, {"id": 2, "start": 4, "kind": "image"},
                                               {"id": 3, "start": 8, "kind": "video"}],
                             {"1": V, "2": {"kind": "image", "file": "media/photo.jpg"}, "3": V},
                             [(4, 0), (4, 0), (1, 3)])
end = [c for c in calls if c[0] in ("qc", "crash")][-1:] or [("-", 0, "no progress line")]
m = re.search(r"frozen at \[([\d., ]+)\]", joined)
ok(m is not None and [round(float(x)) for x in m.group(1).split(",")] == [9] and "(9." in joined.split("frozen footage")[-1],
   f"a 3 s static picture inside a CLIP's shot is still reported (frozen + frozen footage): {joined[joined.find('frozen at'):][:160]}")
ok(doc == ["_rpst_qc_clip"] and end[0][:2] == ("qc", 90), f"  ... the render doctor runs for it and the card says issues ({end[0]})")
src = open(os.path.join(ROOT, "studio", "cloud.py"), encoding="utf-8").read()
ok("RP.join_and_qc(self.slug, n, plan, doctor=False)" in src,
   "the cloud run's join (studio/cloud.py Run.join) is this same join_and_qc - its QC follows the same rule")

# ====================================================================================== 5. the joined video keeps the voice's clock
print("5. the joined parts stay on the voice-over's clock (studio/slice.py + join_parts - 2026-11-15, bug mwdmfoyt: each part rendered "
      "up to a frame long and the join padded its sound to it, so every part after a join came late: +163 ms over a 9-part video):",
      flush=True)
import array, math, wave                                           # noqa: E402
SR, DR = 48000, "_rpst_drift"
CUTS = [0.0, 3.01, 6.02, 9.03, 12.4]                               # shot starts 90.3 / 180.6 / 270.9 frames in: each part 90.3 frames
CLICKS = [0.5, 1.6, 2.6, 3.6, 4.7, 5.6, 6.6, 7.7, 8.6, 9.7, 10.6, 11.6]


def voice_wav(path, secs, clicks):
    """a silent voice-over with a 4 ms click at each of `clicks` (s)"""
    n = int(secs * SR)
    a = array.array("h", bytes(2 * n))
    for c in clicks:
        i0 = int(round(c * SR))
        for i in range(i0, min(n, i0 + int(0.004 * SR))):
            a[i] = int(26000 * math.sin(2 * math.pi * 2000 * (i - i0) / SR))
    with wave.open(path, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(a.tobytes())


def hf_frames(d):
    """the frames HyperFrames renders for a page of d s (its durationToFrameCount: the nearest frame within 1e-3 of one, else ceil -
    measured on 12 rendered parts: always ceil(root data-duration x 30))"""
    raw = d * 30
    return int(round(raw)) if abs(raw - round(raw)) <= 1e-3 else int(math.ceil(raw))


def onsets(path):
    """the clicks in a file's sound (s)"""
    raw = real_run(["ffmpeg", "-v", "error", "-i", path, "-map", "0:a:0", "-ac", "1", "-ar", str(SR), "-f", "s16le", "-"],
                   capture_output=True).stdout
    a = array.array("h")
    a.frombytes(raw[:len(raw) // 2 * 2])
    out, last = [], -1.0
    for i, x in enumerate(a):
        if abs(x) > 9000 and i / SR - last > 0.2:
            out.append(i / SR); last = i / SR
    return out


saved = {"root": RP.ROOT, "ab": AB.PROJ}
RP.ROOT, AB.PROJ = TMP, PJ
os.chdir(TMP)                                                      # studio.slice works in projects/ (relative paths)
try:
    pr = os.path.join(PJ, DR)
    os.makedirs(os.path.join(pr, "media"), exist_ok=True)
    voice = os.path.join(pr, "voice.wav")
    voice_wav(voice, CUTS[-1], CLICKS)
    starts = [0.0, 1.03, 2.07, 3.01, 4.13, 5.17, 6.02, 7.24, 8.29, 9.03, 10.36, 11.4]
    jw(os.path.join(pr, "plan.json"), {"shots": [{"id": i + 1, "kind": "video", "start": s} for i, s in enumerate(starts)]})
    jw(os.path.join(pr, "words.json"), {"audio": voice, "duration": CUTS[-1] - 0.4,
                                        "words": [{"w": f"w{i}", "s": round(c - 0.05, 2), "e": round(c + 0.1, 2)} for i, c in enumerate(CLICKS)]})
    jw(os.path.join(pr, "sources.json"), {str(i + 1): {"file": f"media/shot_{i + 1}.mp4", "kind": "video"} for i in range(len(starts))})
    with contextlib.redirect_stdout(io.StringIO()):
        SL.slice_project(DR, 4, list(CUTS))
    nfs, rows = [], []
    for k in range(1, 5):                                          # each part as HyperFrames renders it: the page's frames, its voice
        pk = os.path.join(PJ, f"{DR}_p{k}")                       # slice played for the page's length (hf_build: duration + 0.4 s,
        wd = jl(pk, "words.json")                                  # written with 3 decimals)
        d = float(f"{float(wd['duration']) + 0.4:.3f}")
        nfs.append(hf_frames(d))
        os.makedirs(os.path.join(pk, "out"), exist_ok=True)
        mp4 = os.path.join(pk, "out", "part.mp4")
        ff("-f", "lavfi", "-i", "testsrc=size=64x36:rate=30", "-i", wd["audio"], "-filter_complex", f"[1:a]atrim=0:{d},asetpts=N/SR/TB[a]",
           "-map", "0:v", "-map", "[a]", "-frames:v", str(nfs[-1]), "-c:v", "libx264", "-preset", "ultrafast", "-pix_fmt", "yuv420p",
           "-c:a", "aac", "-b:a", "192k", mp4)
        rows.append(f"file '{mp4}'")
    lst = os.path.join(pr, "parts.txt")
    with open(lst, "w", encoding="utf-8") as f:
        f.write("\n".join(rows) + "\n")
    clock = [round(b * 30) - round(a * 30) for a, b in zip(CUTS, CUTS[1:])]
    ok(nfs == clock, f"each part renders exactly its frames on the video's own clock {clock} (the renderer's ceil: {nfs})")
    final = os.path.join(pr, "final.mp4")
    RP.join_parts(lst, final)
    got = onsets(final)
    off = [round((g - c) * 1000, 1) for g, c in zip(got, CLICKS)]
    ok(len(got) == len(CLICKS) and max(abs(x) for x in off) <= 1000 / 60 + 3,
       f"every click of the joined video within half a frame of its place in the voice-over - never more late after each join (ms: {off})")
except Exception as e:                                             # noqa: BLE001
    ok(False, f"the synthetic join: {type(e).__name__}: {e}")
finally:
    os.chdir(ROOT)
    RP.ROOT, AB.PROJ = saved["root"], saved["ab"]

# ====================================================================================== 6. the bt709 colour tags
print("6. a delivered render carries the bt709 colour tags of a libx264 render (2026-11-23, the Cloud render test's finding 4: "
      "NVENC renders had primaries + transfer 'unspecified'):", flush=True)
import collections, hashlib, struct, types                         # noqa: E402
CT = os.path.join(TMP, "colour")
os.makedirs(CT, exist_ok=True)
# HyperFrames 0.7.111's own encodes of a part (node_modules/hyperframes/dist/cli.js buildStreamingArgs, quality "standard" = preset
# medium, 18), after its JPEG screenshots: libx264 (no --gpu) and NVENC (--gpu, an NVIDIA card)
HF_TAGS = ["-colorspace:v", "bt709", "-color_primaries:v", "bt709", "-color_trc:v", "bt709", "-color_range", "tv",
           "-video_track_timescale", "90000", "-pix_fmt", "yuv420p"]
HF_X264 = ["-c:v", "libx264", "-preset", "medium", "-crf", "18", "-bf", "0", "-x264-params",
           "aq-mode=3:aq-strength=0.8:deblock=1,1:colorprim=bt709:transfer=bt709:colormatrix=bt709", *HF_TAGS,
           "-vf", "scale=in_range=pc:out_range=tv"]
HF_NVENC = ["-c:v", "h264_nvenc", "-preset", "p4", "-cq", "18", "-bf", "0", *HF_TAGS]
STANDIN = ["-c:v", "libx264", "-preset", "ultrafast", "-bf", "0", *HF_TAGS]     # (no x264 colour params: an NVENC render's tags)


def hf_part(path, venc, secs, hz):
    """a 'rendered part' as HyperFrames makes one: JPEG frames piped to ffmpeg with `venc`, + AAC sound -> True when it was made"""
    jpg = os.path.join(CT, f"frames_{secs}.mjpeg")
    if not os.path.exists(jpg):
        ff("-f", "lavfi", "-i", f"testsrc2=size=320x180:rate=30:duration={secs}", "-c:v", "mjpeg", "-q:v", "3", "-f", "image2pipe", jpg)
    r = real_run(["ffmpeg", "-y", "-v", "error", "-f", "image2pipe", "-c:v", "mjpeg", "-framerate", "30", "-i", jpg, "-f", "lavfi", "-i",
                  f"sine=frequency={hz}:sample_rate=48000:duration={secs}", "-map", "0:v", "-map", "1:a", "-r", "30", *venc,
                  "-c:a", "aac", "-b:a", "192k", "-shortest", path], capture_output=True, text=True)
    return r.returncode == 0 and os.path.exists(path)


def sps(path):
    """every SPS of a file's H.264 stream (the mp4's own + the in-band ones a join carries) -> Counter of 'primaries/transfer/matrix'"""
    e = real_run(["ffmpeg", "-hide_banner", "-v", "trace", "-i", path, "-map", "0:v:0", "-c", "copy", "-bsf:v", "trace_headers", "-f", "null",
                  "-"], capture_output=True, text=True, errors="replace").stderr
    c = collections.Counter()
    for blk in e.split("Sequence Parameter Set")[1:]:
        g = [re.search(rf"\b{k}\s+[01]*\s*=\s*(\d+)", blk) for k in ("colour_primaries", "transfer_characteristics", "matrix_coefficients")]
        c["/".join(m.group(1) if m else "-" for m in g)] += 1
    return c


def colr(path):
    """the mp4 video track's 'colr' boxes -> [("nclx", primaries, transfer, matrix, full range) | ("prof",) ...]"""
    out = []
    with open(path, "rb") as f:
        data = f.read()

    def walk(a, b, skip):
        a += skip
        while a + 8 <= b:
            size, typ = struct.unpack(">I4s", data[a:a + 8])
            hdr = 8
            if size == 1:
                size, hdr = struct.unpack(">Q", data[a + 8:a + 16])[0], 16
            size = size or b - a
            t = typ.decode("latin-1")
            if t in ("moov", "trak", "mdia", "minf", "stbl"):
                walk(a + hdr, a + size, 0)
            elif t == "stsd":
                walk(a + hdr, a + size, 8)
            elif t in ("avc1", "avc3"):
                walk(a + hdr, a + size, 78)
            elif t == "colr":
                k = data[a + hdr:a + hdr + 4].decode("latin-1")
                out.append((k, *struct.unpack(">HHH", data[a + hdr + 4:a + hdr + 10]), data[a + hdr + 10] >> 7) if k == "nclx" else (k,))
            a += size
    walk(0, len(data), 0)
    return out


def moov_first(path):
    """the mp4's top-level boxes in file order -> True when its index ('moov') comes before the picture + sound ('mdat'): the
    faststart layout HyperFrames writes (a player / an upload starts at once)"""
    order = []
    with open(path, "rb") as f:
        while True:
            h = f.read(8)
            if len(h) < 8:
                break
            size, typ = struct.unpack(">I4s", h)
            if size == 1:                                          # a 64-bit size follows the type
                size = struct.unpack(">Q", f.read(8))[0] - 8
            order.append(typ.decode("latin-1"))
            if size < 8:                                           # 0: the box runs to the end of the file
                break
            f.seek(size - 8, 1)
    return "moov" in order and "mdat" in order and order.index("moov") < order.index("mdat")


def probe3(path):
    s = RP.video_stream(path) if hasattr(RP, "video_stream") else {}
    return tuple(s.get(k) for k in ("color_primaries", "color_transfer", "color_space"))


def md5s(path, sel):
    o = real_run(["ffmpeg", "-v", "error", "-i", path, "-map", sel, "-f", "framemd5", "-"], capture_output=True, text=True).stdout
    return hashlib.md5("\n".join(l.split(",")[-1].strip() for l in o.splitlines() if l and not l.startswith("#")).encode()).hexdigest()


def sha(path):
    with open(path, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


def lst(name, files):
    p = os.path.join(CT, name + ".txt")
    with open(p, "w", encoding="utf-8") as f:
        f.write("".join(f"file '{x.replace(os.sep, '/')}'\n" for x in files))
    return p


def joined(name, files, video=("-c:v", "copy"), tags=True):
    """render_parts.join_parts of `files` -> its output; tags=False = the join as it was before 2026-11-23 (no colour step)"""
    o = os.path.join(CT, f"{name}_{'new' if tags else 'old'}.mp4")
    saved = RP.colour_args
    if not tags:
        RP.colour_args = lambda *a, **k: []
    try:
        RP.join_parts(lst(name, files), o, video=video)
    finally:
        RP.colour_args = saved
    return o


TAGGED, NCLX = {"1/1/1": 1}, [("nclx", 1, 1, 1, 0)]
if not hasattr(RP, "colour_args"):
    ok(False, "render_parts has no colour step (colour_args / video_stream / tag_colour): the code before 2026-11-23")
else:
    try:
        X1, X2, S1, S2 = (os.path.join(CT, f"{n}.mp4") for n in ("x264_a", "x264_b", "standin_a", "standin_b"))
        made = hf_part(X1, HF_X264, 2, 440) and hf_part(X2, HF_X264, 2, 660) and hf_part(S1, STANDIN, 2, 550) and hf_part(S2, STANDIN, 1, 770)
        ok(made, "parts encoded the way HyperFrames does (JPEG frames piped to ffmpeg, its own args, AAC sound)")
        ok(sps(X1) == TAGGED and probe3(X1) == ("bt709",) * 3,
           f"HyperFrames' libx264 part: bt709 primaries / transfer / matrix in its SPS ({dict(sps(X1))}) - the tags to match")
        ok(sps(S1) == {"2/2/1": 1} and probe3(S1)[2] == "bt709" and not any(probe3(S1)[:2]),
           f"the stand-in part has exactly an NVENC render's tags: the matrix only, primaries + transfer unspecified ({dict(sps(S1))})")
        NV1, NV2 = os.path.join(CT, "nvenc_a.mp4"), os.path.join(CT, "nvenc_b.mp4")
        nv = (os.environ.get("YTA_NO_NVENC", "") not in ("1", "true") and hf_part(NV1, HF_NVENC, 2, 330)
              and hf_part(NV2, HF_NVENC, 1, 880))                  # (a PC without NVENC: ffmpeg refuses the encode)
        if nv:
            ok(sps(NV1) == {"2/2/1": 1} and not any(probe3(NV1)[:2]),
               f"a REAL NVENC part (HyperFrames' --gpu args on this PC's card): primaries + transfer unspecified ({dict(sps(NV1))}) - "
               "the finding")
        else:
            print("  skip the real NVENC part: this PC has no working NVIDIA NVENC (the stand-in carries the same tags)", flush=True)
        G1, G2 = (NV1, NV2) if nv else (S1, S2)                    # the "GPU" parts: real NVENC, else the stand-in
        vs = RP.video_stream
        ok(RP.colour_args([vs(G1)]) == RP.BT709 and RP.colour_args([vs(G1), vs(X1)]) == RP.BT709
           and RP.colour_args([vs(G1)], encode=True) == RP.BT709_ENCODE and RP.colour_args([vs(X1), vs(X2)]) == [],
           "colour_args: a part missing a tag -> the copy step (h264_metadata + the mp4 tags), a re-encode -> setparams; every part "
           "tagged -> nothing")
        ok(RP.colour_args([{"codec_name": "h264", "color_space": "bt470bg"}]) == []
           and RP.colour_args([{"codec_name": "h264", "color_space": "bt709", "color_primaries": "bt2020"}]) == []
           and RP.colour_args([{"codec_name": "h264"}]) == [] and RP.colour_args([vs(G1), {"codec_name": "h264"}]) == []
           and RP.colour_args([{"codec_name": "hevc", "color_space": "bt709"}]) == [] and RP.colour_args([]) == []
           and RP.colour_args([{}]) == [],
           "...never relabels: a BT.601 video (the 3D engine's segments), another colour (HDR), a video with no matrix at all (its "
           "pixels may be BT.601), no H.264, nothing read")
        U0 = os.path.join(CT, "untagged.mp4")                      # (the Cloud render selftest's fake box parts: no colour at all)
        ff("-f", "lavfi", "-i", "testsrc2=size=160x90:rate=30:duration=1", "-c:v", "libx264", "-preset", "ultrafast", "-pix_fmt",
           "yuv420p", U0)
        ok(RP.colour_args([vs(U0)]) == [] and sha(joined("join_untagged", [U0, U0])) == sha(joined("join_untagged", [U0, U0], tags=False)),
           "...a real video with no colour tags at all is joined byte for byte as before (never guessed bt709)")
        for name, files in (("join_gpu_x264_gpu", [G1, X1, G2]), ("join_gpu", [G1, G2]), ("one_gpu_part", [G1])):
            new, old = joined(name, files), joined(name, files, tags=False)
            ok(set(sps(new)) == {"1/1/1"} and colr(new) == NCLX and probe3(new) == ("bt709",) * 3,
               f"join_parts {name.replace('_', ' ')}: EVERY SPS bt709 ({dict(sps(new))}, before {dict(sps(old))}), the mp4 'colr' box "
               f"nclx 1/1/1 limited ({colr(new)}, before {colr(old)}) - a libx264 render's tags")
            ok(md5s(new, "0:v:0") == md5s(old, "0:v:0") and md5s(new, "0:a:0") == md5s(old, "0:a:0"),
               "...no re-encode: the picture decodes frame for frame as before, the sound is the same")
        for name, files in (("join_x264", [X1, X2]), ("one_x264_part", [X1])):
            ok(sha(joined(name, files)) == sha(joined(name, files, tags=False)),
               f"join_parts {name.replace('_', ' ')} (libx264 parts carry the tags): the file byte for byte as before")
        DOC = ["-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p", "-r", "30"]     # renderdoctor.rejoin
        d = joined("doctor_reencode", [G1, X1], video=DOC)
        ok(sps(d) == TAGGED and colr(d) == NCLX and probe3(d) == ("bt709",) * 3,
           f"the render doctor's re-encoded re-join of a GPU + a libx264 part: bt709 in the stream and the mp4 ({dict(sps(d))}, {colr(d)})")
        T, U = os.path.join(CT, "tag_gpu.mp4"), os.path.join(CT, "tag_x264.mp4")
        shutil.copy(G1, T); shutil.copy(X1, U)
        before = (md5s(T, "0:v:0"), md5s(T, "0:a:0"), sha(U))
        ok(RP.tag_colour(T) is True and sps(T) == TAGGED and colr(T) == NCLX and (md5s(T, "0:v:0"), md5s(T, "0:a:0")) == before[:2]
           and moov_first(T) and RP.tag_colour(U) is False and sha(U) == before[2],
           "tag_colour (stickman / textfx: HyperFrames writes their file): a GPU render tagged in place (the same picture + sound, "
           "'moov' before 'mdat': the faststart layout HyperFrames writes), a libx264 one left byte for byte")

        print(" each render path (the tags at its own last step; HyperFrames' quality unchanged: -q standard, no --crf)", flush=True)
        from studio import procprio, ffmix as FM, vendor, shorts as SH, stickman as STK, textfx as TFX, cloudpack as CP
        hfq = lambda cmd: "-q" in cmd and cmd[cmd.index("-q") + 1] == "standard" and "--sdr" in cmd and not {"--crf", "--video-bitrate"} & set(cmd)
        seen = []
        saved = (procprio.run, FM.hf_premix, vendor.localize, RP.ROOT, RP._gpu_flag, SH.hf_enc_args)
        procprio.run = lambda cmd, **kw: (seen.append(list(cmd)), 1)[1]
        FM.hf_premix, vendor.localize = (lambda *a, **k: None), (lambda *a, **k: None)
        RP.ROOT = CT
        try:
            os.makedirs(os.path.join(CT, "projects", "ctag_p1", "hf"), exist_ok=True)
            for g in (["--gpu"], []):
                RP._gpu_flag = lambda g=g: list(g)
                with contextlib.redirect_stdout(io.StringIO()):
                    RP._render("ctag", 1, workers=2)
            ok(len(seen) == 2 and all(hfq(c) for c in seen) and "--gpu" in seen[0] and "--gpu" not in seen[1],
               "render_parts._render: HyperFrames gets -q standard --sdr (+ --gpu on a card), never --crf - its --crf would also set "
               "the libx264 CRF HyperFrames falls back to when its own 2-s card test misses")
            spec = importlib.util.spec_from_file_location("ytabox_ct", os.path.join(ROOT, "cloudbox", "ytabox.py"))
            YB = importlib.util.module_from_spec(spec); spec.loader.exec_module(YB)
            ok(hfq(YB._render_cmd(True, 4)) and YB._render_cmd(True, 4)[-1] == "--gpu" and hfq(YB._render_cmd(False, 4))
               and CP.FLAGS == "-q standard --sdr",
               "the Cloud render box (cloudbox/ytabox.py) and its part signature (cloudpack.FLAGS): the same -q standard --sdr, no --crf; "
               "its parts get the tags at the PC's join (join_and_qc -> join_parts)")
            SH.hf_enc_args = lambda: ["--gpu"]
            for src, want in ((G1, RP.BT709), (X1, [])):
                muxes, runs, base = [], [], os.path.join(CT, "shorts")

                def sh_run(cmd, **kw):
                    runs.append(list(cmd))
                    shutil.copy(src, cmd[cmd.index("-o") + 1])
                    return subprocess.CompletedProcess(cmd, 0, "", "")
                s2 = (SH.P, SH.jl, SH.run, SH.progress, SH.subprocess, SH._dur)
                SH.P = lambda slug, *a: os.path.join(base, slug, *a)
                SH.jl = lambda p: {"fps": 30, "total": 2.0}
                SH.run = lambda cmd, **k: muxes.append(list(cmd))
                SH.progress = types.SimpleNamespace(set=lambda *a, **k: None)
                SH.subprocess = types.SimpleNamespace(run=sh_run, CompletedProcess=subprocess.CompletedProcess)
                SH._dur = lambda p: 2.0
                try:
                    with contextlib.redirect_stdout(io.StringIO()):
                        SH.render("ctag_short", workers=2)
                finally:
                    SH.P, SH.jl, SH.run, SH.progress, SH.subprocess, SH._dur = s2
                m = muxes[0] if muxes else []
                has = any(m[i:i + len(RP.BT709)] == RP.BT709 for i in range(len(m)))
                ok(len(runs) == 1 and hfq(runs[0]) and (has if want else not any(x in m for x in RP.BT709[:2])) and "copy" in m,
                   f"shorts.render: HyperFrames -q standard --sdr --gpu, the final mux (a stream copy) "
                   + ("WITH the colour step for a GPU render" if want else "unchanged for a libx264 render"))
            stk_runs = []

            def stk_run(cmd, **kw):
                stk_runs.append(list(cmd))
                shutil.copy(G1, cmd[cmd.index("-o") + 1])
                return subprocess.CompletedProcess(cmd, 0, "", "")
            s3 = (STK.subprocess, STK.build)
            pdir = os.path.join(CT, "stick")
            os.makedirs(os.path.join(pdir, "hf"), exist_ok=True)
            jw(os.path.join(pdir, "scene.json"), {"beats": []})
            STK.subprocess = types.SimpleNamespace(run=stk_run, CompletedProcess=subprocess.CompletedProcess)
            STK.build = lambda p: (os.path.join(pdir, "hf"), 2.0)
            try:
                with contextlib.redirect_stdout(io.StringIO()):
                    r = STK.render(pdir)
            finally:
                STK.subprocess, STK.build = s3
            sm = os.path.join(pdir, "out", "short.mp4")
            ok(r and len(stk_runs) == 1 and hfq(stk_runs[0]) and sps(sm) == TAGGED and colr(sm) == NCLX and moov_first(sm),
               "stickman.render: HyperFrames -q standard --sdr --gpu, then out/short.mp4 tagged in place (still faststart: 'moov' "
               "before 'mdat')")
            lp = os.path.join(CT, "stick_long")                    # 16:9 long-form, a REAL render_long run: build + HyperFrames
            lhf = os.path.join(lp, "hf")                           # stubbed (part 1 "rendered" = the GPU part), its own concat
            os.makedirs(lhf, exist_ok=True)                        # join, sound mix and final mux
            for f in ("hyperframes.json", "meta.json", "package.json", "engine.js"):     # (copied into each part's page folder)
                with open(os.path.join(lhf, f), "w", encoding="utf-8") as fh:
                    fh.write("{}\n" if f.endswith(".json") else "\n")
            jw(os.path.join(lhf, "built.json"), {"scene": {"aspect": "16:9", "beats": []}, "W": 320, "H": 180, "fonts": [], "aud": []})
            long_runs = []

            def long_hf(hf, out_mp4, workers=None):
                long_runs.append(os.path.abspath(out_mp4))
                shutil.copy(G1, out_mp4)
                return True
            s5 = (STK.build, STK._hf_render)
            STK.build, STK._hf_render = (lambda p: (lhf, 2.0)), long_hf
            try:
                with contextlib.redirect_stdout(io.StringIO()):
                    rl = STK.render_long(lp)
            finally:
                STK.build, STK._hf_render = s5
            vm = os.path.join(lp, "out", "video.mp4")
            got = (dict(sps(vm)), colr(vm)) if os.path.isfile(vm) else ({}, [])
            ok(rl is True and long_runs == [os.path.abspath(os.path.join(lp, "out", "parts", "part_01.mp4"))]
               and set(got[0]) == {"1/1/1"} and got[1] == NCLX,
               f"stickman.render_long, a real run (build + HyperFrames stubbed, part 1 = the GPU part -> out/parts/part_01.mp4): "
               f"out/video.mp4 after its join + final mux has EVERY SPS bt709 ({got[0] or 'no out/video.mp4'}), the mp4 'colr' box "
               f"nclx 1/1/1 limited ({got[1]})")
            tfx_runs = []

            def tfx_run(cmd, **kw):
                tfx_runs.append(list(cmd))
                shutil.copy(G1, cmd[cmd.index("-o") + 1])
                return subprocess.CompletedProcess(cmd, 0, "", "")
            s4 = TFX.subprocess
            TFX.subprocess = types.SimpleNamespace(run=tfx_run, CompletedProcess=subprocess.CompletedProcess)
            to = os.path.join(CT, "tfx", "reel.mp4")
            try:
                with contextlib.redirect_stdout(io.StringIO()):
                    TFX.render(os.path.join(pdir, "hf"), to)
            finally:
                TFX.subprocess = s4
            ok(len(tfx_runs) == 1 and hfq(tfx_runs[0]) and sps(to) == TAGGED and colr(to) == NCLX and moov_first(to),
               "textfx.render: HyperFrames -q standard --sdr --gpu, the reel tagged before it takes its name (still faststart: 'moov' "
               "before 'mdat')")
        finally:
            procprio.run, FM.hf_premix, vendor.localize, RP.ROOT, RP._gpu_flag, SH.hf_enc_args = saved
    except Exception as e:                                         # noqa: BLE001
        import traceback
        traceback.print_exc()
        ok(False, f"the colour tags: {type(e).__name__}: {e}")

shutil.rmtree(TMP, ignore_errors=True)
print(f"\n{'ALL OK' if not N['bad'] else str(N['bad']) + ' FAILED'} ({N['ok'] + N['bad']} checks)")
sys.exit(1 if N["bad"] else 0)
