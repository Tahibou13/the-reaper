"""A clip is never drawn as a picture (2026-11-18, bug mwlagw5z, from a member's report): Archive Desk+ - 6 of 13 render parts failed
twice, every part with an ad_date on a VIDEO shot: "1 composition asset(s) do not match their authored media element type (expected:
image)". ad_date draws its bg as an <img>; a plan with no bg gets the shot's own footage there (hf_build fills bg / src with it - an
.mp4), and HyperFrames stops the whole part on a clip in a picture element. Now a picture a template draws (an <img>, a CSS url()) with
a clip in it gets a still frame of that clip instead - the frame its shot shows when the template comes on (another shot's clip: the
first frame that shot shows), cut once into the page's media; a template that draws its clip as a <video> keeps the clip.
  1. ad_date on a video shot (no bg = its own clip; bg "media:1" = another shot's clip): every picture of the page is a picture file in
     its media - the right frame - and the build log says so
  2. the same rule on other templates of the pattern: Dispatch's dp_kinetic (its bg as an <img>), Game Hype's gh_pip (its img as a CSS
     url() and an <img>); highlight_box draws its bg as a <video>: it keeps the clip; a picture outside any shot's template (the
     watermark's img) gets a still too
  3. a tiny real HyperFrames render of that page (10 fps, 1 worker): it passes HyperFrames' own compile check and renders (skipped when
     node, HyperFrames or its Chrome are not on this PC)
No network (HyperFrames' telemetry and update check off), a temp project under projects/ (removed after).
  .venv\\Scripts\\python.exe tools\\picture_still_selftest.py   -> "ALL OK (N checks)" or the failed checks (exit 1)
"""
import os as _yo, sys as _ys; _ys.path.insert(0, _yo.path.dirname(_yo.path.dirname(_yo.path.abspath(__file__))))  # licence: also when run by path
from yta_license import require as _yta_require; _yta_require()
import contextlib, glob, io, json, os, re, shutil, subprocess, sys, tempfile, time, wave  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
os.chdir(ROOT)
from PIL import Image                                                 # noqa: E402
from studio import hf_build as HB                                     # noqa: E402

N = {"ok": 0, "bad": 0}


def ok(cond, what):
    N["ok" if cond else "bad"] += 1
    print(("  ok   " if cond else "  FAIL ") + what)


SLUG = "zz_picture_still_test"
PD = os.path.join("projects", SLUG)
HF = os.path.join(PD, "hf")
COLS = [(255, 0, 0), (0, 255, 0), (0, 0, 255), (255, 255, 0), (255, 0, 255), (0, 255, 255)]   # a test clip: one colour a second
CLIP = r"[^\"')\s]+\.(?:mp4|mov|webm|m4v|mkv)"


def clip(path, rot):
    """a 6 s clip, one solid colour a second (COLS turned by rot): a still's colour tells the moment it was cut at -> its colours"""
    cols = COLS[rot:] + COLS[:rot]
    args = ["ffmpeg", "-v", "error", "-y"]
    for c in cols:
        args += ["-f", "lavfi", "-i", "color=c=0x%02X%02X%02X:s=640x360:r=30:d=1" % c]
    args += ["-filter_complex", "".join(f"[{i}:v]" for i in range(len(cols))) + f"concat=n={len(cols)}:v=1:a=0,format=yuv420p",
             "-c:v", "libx264", "-preset", "ultrafast", path]
    subprocess.run(args, check=True)
    return cols


def mean(rel):
    """the average colour of a picture of the page (media/...) - None when it is no picture file there"""
    p = os.path.join(HF, rel)
    try:
        with Image.open(p) as im:
            return im.convert("RGB").resize((1, 1), Image.BOX).getpixel((0, 0))
    except OSError:
        return None


def near(c, want, tol=60):
    return c is not None and all(abs(a - b) <= tol for a, b in zip(c, want))


def hf_cmd():
    js = os.path.join(ROOT, "node_modules", "hyperframes", "bin", "hyperframes.mjs")
    return ["node", js] if os.path.exists(js) and shutil.which("node") else None


def chrome_ok():
    ch = os.path.join(os.path.expanduser("~"), ".cache", "hyperframes", "chrome")
    return bool(glob.glob(os.path.join(ch, "**", "chrome-headless-shell*"), recursive=True))


try:
    shutil.rmtree(PD, ignore_errors=True)
    os.makedirs(os.path.join(PD, "media"))
    cols = {i: clip(os.path.join(PD, "media", f"shot_{i}.mp4"), i - 1) for i in range(1, 6)}
    with wave.open(os.path.join(PD, "voice.wav"), "w") as w_:
        w_.setnchannels(1); w_.setsampwidth(2); w_.setframerate(16000); w_.writeframes(b"\0\0" * 16000 * 21)
    TPL = {1: {"type": "ad_date", "text": "June 6, 1944", "at_word": "june"},                          # no bg: its own clip
           2: {"type": "ad_date", "text": "December 7, 1941", "bg": "media:1", "at_word": "december"},   # another shot's clip
           3: {"type": "dp_kinetic", "words": [["THE", 0.2], ["END", 0.5]], "kicker": "THE END", "at_word": "end"},
           4: {"type": "highlight_box", "text": "THE PACIFIC", "at_word": "pacific"},                 # its bg as a <video>
           5: {"type": "gh_pip", "img": "media:3", "bed": "", "label": "ARCHIVE", "at_word": "archive"}}
    json.dump({"subject": "Picture stills", "motion": True, "theme": "archive_desk_plus", "style": "archive_desk_plus", "cuts_only": True,
               "burns": 0, "wipes": 0, "glitch": False, "icons": False, "money_rain": False, "captions": False,
               "watermark": {"text": "ARCHIVE", "img": "media/shot_5.mp4"},          # (a picture of the page outside any shot's template)
               "shots": [{"id": i, "start": 4.0 * (i - 1), "kind": "video", "queries": ["x"], "must_show": "x", "overlays": [],
                          "template": TPL[i]} for i in range(1, 6)]},
              open(os.path.join(PD, "plan.json"), "w", encoding="utf-8"))
    json.dump({str(i): {"platform": "youtube", "file": f"media/shot_{i}.mp4", "kind": "video", "from": 0, "to": 6} for i in range(1, 6)},
              open(os.path.join(PD, "sources.json"), "w", encoding="utf-8"))
    # each template's word 1.25 s into its shot (the first one's 1.45 s: its clip has no lead-in) - its still is cut ~1.5 s into the
    # clip, the middle of the clip's 2nd colour
    json.dump({"duration": 20.0, "audio": os.path.join(PD, "voice.wav"),
               "words": [{"w": w, "s": s, "e": s + 0.4} for w, s in (("june", 1.45), ("december", 5.25), ("end", 9.25),
                                                                    ("pacific", 13.25), ("archive", 17.25))]},
              open(os.path.join(PD, "words.json"), "w", encoding="utf-8"))

    print("1. ad_date on a video shot: its bg is a picture - a still of the clip at the moment it comes on")
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        try:
            HB.build(SLUG)
        except Exception as e:                                     # noqa: BLE001
            print(f"BUILD STOPPED {type(e).__name__}: {e}")
    log = out.getvalue()
    page = open(os.path.join(HF, "index.html"), encoding="utf-8").read() if os.path.exists(os.path.join(HF, "index.html")) else ""
    imgs = re.findall(r"<img\b[^>]*?(?<![\w-])src=\"([^\"]+)\"", page)
    urls = [x for x in re.findall(r"url\(\s*['\"]?([^'\")]+?)['\"]?\s*\)", page) if x.startswith("media/")]   # (not a font / a mask)
    bad = [x for x in imgs + urls if re.fullmatch(CLIP, x, re.I) or mean(x) is None]
    ok("BUILD STOPPED" not in log and imgs and urls and not bad,
       f"the page builds, and every <img> / url() picture of it is a picture file in its media - never a clip "
       f"({(re.findall(r'BUILD STOPPED.*', log) or ['built'])[0][:120]}; {bad[:4]})")
    cs = {i: float((re.findall(rf'<video id="s{i}" class="clip media" data-start="([\d.]+)"', page) or ["nan"])[0]) for i in range(1, 6)}
    ad = re.findall(r'data-start="([\d.]+)"[^>]*><div class="addate"><img class="adbg" src="([^"]+)"', page)
    m1 = 0.3 + float(ad[0][0]) - cs[1] if ad else None             # the frame shot 1 shows when its date comes on (its clip plays
    #                                                                  from 0.3 s at its clip start)
    ok(len(ad) == 2 and m1 is not None and 1.1 < m1 < 1.9 and near(mean(ad[0][1]), cols[1][int(m1)]),
       f"shot 1's date (no bg): a still of its OWN clip at {m1 if m1 is None else round(m1, 2)} s - the frame the shot shows when the date "
       f"comes on ({ad[:1]}, {mean(ad[0][1]) if ad else None} vs {cols[1][int(m1)] if m1 else None})")
    ok(len(ad) == 2 and near(mean(ad[1][1]), cols[1][0]) and not near(mean(ad[1][1]), cols[2][0]),
       f"shot 2's date (bg \"media:1\"): a still of shot 1's clip - the first frame that shot shows, not its own clip "
       f"({ad[1:]}, {mean(ad[1][1]) if len(ad) > 1 else None})")
    ok(re.search(r"shot 1: ad_date [^\n]*still", log) and re.search(r"shot 2: ad_date [^\n]*still", log),
       "the build log says which template's picture became a still: "
       + (re.findall(r"shot 1: ad_date [^\n]*still[^\n]*", log) or ["(no line)"])[0][:200])

    print("2. the same rule on other templates of that pattern - and a <video> keeps its clip")
    dk = re.findall(r'data-start="([\d.]+)"[^>]*><div class="dpkin"><img class="doc" src="([^"]+)"', page)
    m3 = 0.3 + float(dk[0][0]) - cs[3] if dk else None
    pb = re.findall(r'<div class="ghpipb" style="background-image:url\(([^)]+)\)">', page)
    pc = re.findall(r'<div class="ghpip" style="[^"]*"><img src="([^"]+)"', page)
    hv = re.findall(r'<video id="bg\d+" class="clip full"[^>]*\bsrc="([^"]+)"', page)
    stills4 = [f for f in os.listdir(os.path.join(HF, "media")) if "shot_4" in f and not f.endswith(".mp4")] if os.path.isdir(HF) else []
    ok(dk and m3 is not None and 1.1 < m3 < 1.9 and near(mean(dk[0][1]), cols[3][int(m3)])
       and len(pb) == 1 and len(pc) == 1 and near(mean(pb[0]), cols[3][0]) and near(mean(pc[0]), cols[3][0])
       and len(hv) == 1 and re.fullmatch(r"media/mm\d+_shot_4\.mp4", hv[0]) and os.path.isfile(os.path.join(HF, hv[0])) and not stills4,
       f"Dispatch's dp_kinetic (its bg as an <img>): a still of its own clip at {m3 if m3 is None else round(m3, 2)} s; Game Hype's gh_pip "
       f"(img \"media:3\" as a CSS url() and an <img>): stills of shot 3's clip; highlight_box (its bg as a <video>) keeps its clip "
       f"({dk}, {pb}, {pc}, {hv}, {stills4})")
    wm = re.findall(r'<div class="cwm"><img src="([^"]+)"', page)
    ok(len(wm) == 1 and near(mean(wm[0]), cols[5][0]) and "[hf_build] a clip drawn as a picture" in log,
       f"a picture of the page outside any shot's template (the watermark's img = a clip): a still of it too, said in the build log "
       f"({wm}, {mean(wm[0]) if wm else None})")

    print("3. a tiny real render of that page: HyperFrames' own compile check passes")
    cmd = hf_cmd()
    if not cmd or not chrome_ok() or not page:
        print("  skip  node / node_modules/hyperframes / its Chrome is not on this PC, or no page")
    else:
        from studio import ffmix as FM, vendor
        FM.hf_premix(HF, tag="[selftest]", quiet=True)               # (as studio/render_parts.py _render does before every part)
        vendor.localize(HF)                                           # (GSAP from this PC: no network)
        os.makedirs(os.path.join(PD, "out"), exist_ok=True)
        tmp = tempfile.mkdtemp(prefix="yta_pstill_")
        env = dict(os.environ, TEMP=tmp, TMP=tmp, TMPDIR=tmp, HYPERFRAMES_EXTRACT_CACHE_DIR="off", HYPERFRAMES_NO_TELEMETRY="1",
                   DO_NOT_TRACK="1", HYPERFRAMES_NO_UPDATE_CHECK="1", HYPERFRAMES_NO_AUTO_INSTALL="1")
        t0 = time.time()
        try:
            r = subprocess.run(cmd + ["render", "-o", "../out/part.mp4", "-q", "standard", "--sdr", "--fps", "10", "--workers", "1"],
                               cwd=HF, env=env, capture_output=True, text=True, errors="replace", timeout=900)
            said = (r.stdout or "") + (r.stderr or "")
            rc = r.returncode
        except subprocess.TimeoutExpired:
            said, rc = "timed out after 900 s", -1
        finally:
            shutil.rmtree(tmp, ignore_errors=True)
        part = os.path.join(PD, "out", "part.mp4")
        why = [ln.strip() for ln in said.splitlines() if re.search(r"do not match|failed|error", ln, re.I)][-2:]
        ok(rc == 0 and os.path.isfile(part) and HB._vdur(part) > 15.0,
           f"the render passes HyperFrames' compile check and renders the page (rc {rc}, {time.time() - t0:.0f} s"
           + (f", {HB._vdur(part):.1f} s of video" if os.path.isfile(part) else "") + (f"; {why}" if why and rc else "") + ")")
finally:
    for _ in range(6):                                                # (the render's Chrome may hold its folder a moment after it ends)
        shutil.rmtree(PD, ignore_errors=True)
        if not os.path.exists(PD):
            break
        time.sleep(1)

print(f"\n{'ALL OK' if not N['bad'] else 'FAILED ' + str(N['bad']) + ' of'} ({N['ok'] + N['bad']} checks)")
sys.exit(1 if N["bad"] else 0)
