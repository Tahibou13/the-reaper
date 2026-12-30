"""Checks for a tool folder whose path has non-English letters (bug, 2026-11-12) - synthetic files, no network:
    python tools/nonascii_paths_selftest.py [--root <another copy of the tool>]

A member keeps the tool under OneDrive\\<Arabic name for Documents>: the footage step crashed at shot 3 (cv2.CascadeClassifier loaded
the venv's face model EMPTY on that path - no exception - and detectMultiScale raised '!empty()'), and a Script Reaper voice-over
died on PermissionError [WinError 32] renaming voice.part.mp3 (OneDrive's sync holding the new file). Here a temp folder named
"مستندات Café" (Arabic "documents" + an accented letter + a space) holds the face models (cv2.data.haarcascades points there, as in
that member's venv), the talkfx models, the clips, the pictures and the Script Reaper lab, and every OpenCV file call of the tool
is run there: studio.cvsafe (the one helper), the fetch face / QR checks, rushes, clipper, Head Cast, thumbnails, Fast export,
talkfx, the Red Protocol / Parallax Archive style packs, studio.preflight - plus plain-letter paths unchanged, VideoCapture (no
bug on this OpenCV build: a guard), no face model at all (skipped, 'not measured', nothing cached), and the voice-over renames
(voice.part.mp3 -> voice.mp3, close_holes' .holes file) under a REAL Windows sharing lock (a handle held open like OneDrive's
upload) / a faked one.
--root runs the same checks on another tree (origin/main exported to a scratch folder): there every check of a bug FAILS (the
VideoCapture guard and the plain-letter checks of module behaviour pass on both)."""
import contextlib, glob, io, json, os, re, shutil, subprocess, sys, tempfile, threading, time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if "--root" in sys.argv:
    ROOT = os.path.abspath(sys.argv[sys.argv.index("--root") + 1])
sys.path.insert(0, ROOT)
os.chdir(ROOT)
try:
    sys.stdout.reconfigure(errors="backslashreplace")        # Arabic in a FAIL line never crashes a cp1252 pipe
except Exception:                                           # noqa: BLE001
    pass

import cv2                                                  # noqa: E402
import numpy as np                                          # noqa: E402

BASE = tempfile.mkdtemp(prefix="yta_nonascii_")
D = os.path.join(BASE, "مستندات Café")                      # the member's folder: Arabic + an accented letter + a space
A = os.path.join(BASE, "plain")                             # its plain-letter twin
for d in (D, A):
    os.makedirs(d)
os.environ["YTA_SCRIPT_LAB"] = os.path.join(D, "script_lab")  # (before studio.scripter loads) the Script Reaper's lab in it too
os.environ["YTA_TALKFX_MATTE"] = "fast"
os.environ["YTA_NO_CUT_CACHE"] = "1"                        # never put the test clips into %TEMP%/yta_cutscan (rushes' take scan of
                                                            # its temp clip left one entry a run, never read again - 2026-11-23 review)
REAL_HAAR = cv2.data.haarcascades
MODELS = ("haarcascade_frontalface_default.xml", "haarcascade_frontalface_alt2.xml", "haarcascade_profileface.xml")
DM, AM = os.path.join(D, "cv2", "data"), os.path.join(A, "cv2", "data")
for d in (DM, AM):
    os.makedirs(d)
    for m in MODELS:
        shutil.copy(os.path.join(REAL_HAAR, m), d)
CVDIR = os.path.join(A, "yta_cv2")                          # cvsafe's plain-letter copies go here (not the real ~/.yta_cv2)

ok_n = bad_n = 0


def check(name, fn):
    """fn() -> bool or (bool, detail); an exception (a crash on the old tree) is a FAIL with its first line"""
    global ok_n, bad_n
    try:
        r = fn()
        good, info = (bool(r[0]), r[1]) if isinstance(r, tuple) else (bool(r), "")
    except (Exception, SystemExit) as e:                    # noqa: BLE001
        good, info = False, f"{type(e).__name__}: {(str(e).strip().splitlines() or [''])[-1][:200]}"
    ok_n, bad_n = (ok_n + 1, bad_n) if good else (ok_n, bad_n + 1)
    print(("  ok   " if good else "  FAIL ") + name + (f"   [{info}]" if info and not good else ""), flush=True)


def ff(*args):
    subprocess.run(["ffmpeg", "-v", "error", "-y", *args], check=True)


def use_haar(d):
    """OpenCV's face models in folder d (as the member's venv has them), every fetch thread's face finder loaded afresh"""
    cv2.data.haarcascades = d + os.sep
    try:
        from studio import fetch as F
        F._FACE = threading.local()
    except Exception:                                       # noqa: BLE001
        pass


def cvs():
    from studio import cvsafe
    return cvsafe


def reset_cvsafe(dirs=(CVDIR,)):
    c = cvs()
    c._DIR[:] = list(dirs); c._COPY.clear(); c._BAD.clear(); c._WARNED.clear()
    return c


try:
    reset_cvsafe()
    os.makedirs(CVDIR, exist_ok=True)
except Exception:                                           # noqa: BLE001 - the old tree has no studio.cvsafe
    pass

# ---- fixtures: a 6 s test-card clip (no face), a QR card clip, pictures - in the folder and in its plain twin
CLIP_D, CLIP_A = os.path.join(D, "لقطة 3.mp4"), os.path.join(A, "shot3.mp4")
ff("-f", "lavfi", "-i", "testsrc=size=640x360:rate=25:duration=6", "-c:v", "libx264", "-preset", "veryfast", "-pix_fmt", "yuv420p", CLIP_A)
shutil.copy(CLIP_A, CLIP_D)
qr = cv2.QRCodeEncoder.create().encode("https://example.com/sponsor")
card = np.full((720, 1280, 3), 90, np.uint8)
card[200:500, 100:400] = cv2.cvtColor(cv2.resize(qr, (300, 300), interpolation=cv2.INTER_NEAREST), cv2.COLOR_GRAY2BGR)
cv2.imwrite(os.path.join(A, "qr.png"), card)
QR_D = os.path.join(D, "إعلان.mp4")
ff("-loop", "1", "-i", os.path.join(A, "qr.png"), "-t", "4", "-pix_fmt", "yuv420p", os.path.join(A, "qr.mp4"))
shutil.copy(os.path.join(A, "qr.mp4"), QR_D)
yy, xx = np.mgrid[0:120, 0:160]
IMG = np.dstack([(xx * 1.5).astype(np.uint8), (yy * 2).astype(np.uint8), ((xx + yy) % 256).astype(np.uint8)])
cv2.circle(IMG, (80, 60), 30, (20, 200, 240), -1)
RGBA = np.dstack([IMG, np.where(xx < 80, 255, 96).astype(np.uint8)])

print("measured on this PC (OpenCV", cv2.__version__ + ") in a folder with non-English letters, no helper:")
print("  CascadeClassifier(path).empty() =", cv2.CascadeClassifier(os.path.join(DM, MODELS[0])).empty(),
      "| plain folder:", cv2.CascadeClassifier(os.path.join(AM, MODELS[0])).empty())
cv2.imencode(".png", IMG)[1].tofile(os.path.join(D, "m.png"))
print("  imread(path) is None =", cv2.imread(os.path.join(D, "m.png")) is None,
      "| imwrite(path) =", cv2.imwrite(os.path.join(D, "m2.png"), IMG), "(file there:", os.path.exists(os.path.join(D, "m2.png")), ")")
_cap = cv2.VideoCapture(CLIP_D)
print("  VideoCapture(path) opened =", _cap.isOpened(), "frames =", int(_cap.get(cv2.CAP_PROP_FRAME_COUNT))); _cap.release()
try:
    cv2.FaceDetectorYN.create(shutil.copy(os.path.join(ROOT, "library", "talkfx", "models", "yunet.onnx"), D), "", (320, 240))
    print("  FaceDetectorYN.create(path): loads")
except cv2.error as e:
    print("  FaceDetectorYN.create(path): cv2.error, Can't read ONNX file =", "Can't read ONNX file" in str(e))
print()

# ================================================================ 1. studio.cvsafe: the one helper
print("1. studio.cvsafe in the folder")


def t_cascade():
    c = reset_cvsafe()
    clf = c.cascade(os.path.join(DM, MODELS[0]))
    blank = np.full((360, 640), 128, np.uint8); blank[100:260, 200:440] = 60
    got = clf.detectMultiScale(blank, 1.1, 5, minSize=(30, 30))
    cp = c.model_path(os.path.join(DM, MODELS[0]))
    return (clf is not None and not clf.empty() and len(got) == 0 and cp.isascii() and os.path.dirname(cp) == CVDIR
            and open(cp, "rb").read() == open(os.path.join(DM, MODELS[0]), "rb").read()), cp


check("the face model in the folder loads (through a plain-letter copy, the same bytes) and detects on a face-less frame - no "
      "'!empty()'", t_cascade)


def t_once():
    c = cvs()
    # the copies cvsafe MAKES are counted: content-named files swapped in by os.replace leave ONE file per model even when every
    # call copies again, so the folder listing alone cannot see a lost memo. (<= len(MODELS): t_cascade already copied MODELS[0])
    made, real = [], shutil.copyfile
    shutil.copyfile = lambda s, d, **k: (made.append(s), real(s, d, **k))[1]
    try:
        for _ in range(3):
            for m in MODELS:
                assert c.cascade(os.path.join(DM, m)) is not None
    finally:
        shutil.copyfile = real
    names = sorted(os.listdir(CVDIR))
    return (len(made) == len(set(made)) <= len(MODELS) and all(sum(n.startswith(m[:-4] + "_") for n in names) == 1 for m in MODELS)
            and not any(n.endswith(".part") for n in names)), f"{len(made)} copies: {names}"


check("each model is copied ONCE (named after its content; a new classifier per call - one per fetch thread)", t_once)


def t_warn_once():
    c = reset_cvsafe([None])                                # no plain-letter folder can be written
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        r = [c.cascade(os.path.join(DM, m)) for m in MODELS + MODELS]
    out = buf.getvalue()
    reset_cvsafe()
    return (all(x is None for x in r) and out.count("[opencv]") == 1 and "English letters only" in out and "OneDrive" in out), out.strip()


check("no copy possible: None for every model + ONE plain warning (move the tool, outside OneDrive)", t_warn_once)


def t_dirs():
    c = cvs()
    keep = {k: os.environ.get(k) for k in ("USERPROFILE", "HOME", "LOCALAPPDATA", "PUBLIC")}
    gt, sh = tempfile.gettempdir, c._short
    try:
        H = os.path.join(A, "home"); os.makedirs(H, exist_ok=True)
        c._DIR.clear(); os.environ["USERPROFILE"] = os.environ["HOME"] = H
        d1 = c.ascii_dir()
        c._DIR.clear(); os.environ["USERPROFILE"] = os.environ["HOME"] = os.path.join(D, "home")
        os.environ["LOCALAPPDATA"] = os.path.join(A, "lad")
        d2 = c.ascii_dir()
        c._DIR.clear(); os.environ["LOCALAPPDATA"] = os.path.join(D, "lad")
        T = os.path.join(D, "Temp"); os.makedirs(T, exist_ok=True)
        tempfile.gettempdir = lambda: T                     # a temp folder with those letters too (a non-English account name)
        d3 = c.ascii_dir()
        # no 8.3 names either: None (the one warning, checks skipped) - NEVER the shared C:\Users\Public, where another account
        # could plant a same-size model that _copy would reuse and OpenCV parse
        c._DIR.clear(); c._short = lambda p: None; os.environ["PUBLIC"] = os.path.join(A, "Public")
        d4 = c.ascii_dir()
    finally:
        tempfile.gettempdir, c._short = gt, sh
        for k, v in keep.items():
            if v is None:
                os.environ.pop(k, None)
            else:
                os.environ[k] = v
        reset_cvsafe()
    return (d1 == os.path.join(H, ".yta_cv2") and d2 == os.path.join(A, "lad", "yta_cv2") and bool(d3) and d3.isascii()
            and os.path.isdir(d3) and d4 is None), f"{d1} | {d2} | {d3} | {d4}"


check("the copies' folder: ~/.yta_cv2, else %LOCALAPPDATA% (home with such letters), else the temp folder's short 8.3 name - "
      "always plain letters, the account's own (never the shared Public folder: none = None)", t_dirs)


def t_rw():
    c = cvs()
    res = []
    for ext, prm in ((".png", ()), (".jpg", ()), (".jpg", ([cv2.IMWRITE_JPEG_QUALITY, 60],))):
        p, q = os.path.join(D, "صورة" + ext), os.path.join(A, "pic" + ext)
        w1, w2 = c.imwrite(p, IMG, *prm), cv2.imwrite(q, IMG, *prm)
        same = open(p, "rb").read() == open(q, "rb").read()
        r1, r2 = c.imread(p), cv2.imread(q)
        g1, g2 = c.imread(p, cv2.IMREAD_GRAYSCALE), cv2.imread(q, cv2.IMREAD_GRAYSCALE)
        res.append(w1 is True and w2 is True and same and np.array_equal(r1, r2) and np.array_equal(g1, g2)
                   and (ext == ".jpg" or np.array_equal(r1, IMG)))
    p = os.path.join(D, "alpha.png")
    res.append(c.imwrite(p, RGBA) and np.array_equal(c.imread(p, cv2.IMREAD_UNCHANGED), RGBA))
    return all(res), res


check("imwrite + imread round-trip a PNG / JPG (/ RGBA) in the folder: the very bytes and pixels cv2.imwrite / imread give in a "
      "plain one (same flags, same quality)", t_rw)


def t_rw_fail():
    c = cvs()
    open(os.path.join(D, "leer.png"), "wb").close()
    open(os.path.join(D, "kaputt.png"), "wb").write(b"not a picture")
    return (c.imread(os.path.join(D, "nicht da.png")) is None and c.imread(os.path.join(D, "leer.png")) is None
            and c.imread(os.path.join(D, "kaputt.png")) is None and c.imread(D) is None
            and c.imwrite(os.path.join(D, "no folder", "x.png"), IMG) is False)


check("...and the same answers as OpenCV's for a missing / empty / broken file (None) and a failed write (False)", t_rw_fail)

# ================================================================ 2. VideoCapture (no bug on this build: a guard)
print("2. VideoCapture in the folder (works on this OpenCV build without a helper - a guard)")


def t_vc():
    cap = cv2.VideoCapture(CLIP_D)
    n, ok_, fr = int(cap.get(cv2.CAP_PROP_FRAME_COUNT)), *cap.read()
    cap.release()
    from studio import shorts_reverse as SR
    got = SR.lens_frames(CLIP_D, D, n=2)
    return n == 150 and ok_ and fr.shape == (360, 640, 3) and len(got) >= 1 and all(os.path.isfile(f) for _, f in got), (n, ok_, got)


check("cv2.VideoCapture of an ffmpeg-made clip in the folder opens and reads (shorts_reverse.lens_frames too)", t_vc)

# ================================================================ 3. the fetch face checks (the crash)
print("3. the footage step's face checks with the face models in the folder")
from studio import fetch as F, gate as G                    # noqa: E402


def t_head():
    use_haar(DM)
    try:
        return F.has_talking_head(CLIP_D) is False
    finally:
        use_haar(REAL_HAAR.rstrip("\\/"))


check("fetch.has_talking_head on a clip in the folder runs - no '!empty()' crash (shot 3) - and finds no face on a test card", t_head)


def t_threads():
    use_haar(DM)
    got = []
    ths = [threading.Thread(target=lambda: got.append((F._face(), F._face(), F._profile()))) for _ in range(2)]
    try:
        for t in ths:
            t.start()
        for t in ths:
            t.join()
        return (len(got) == 2 and all(a is not None and a is b and not a.empty() and p is not None for a, b, p in got)
                and got[0][0] is not got[1][0])
    finally:
        use_haar(REAL_HAAR.rstrip("\\/"))


check("...each fetch thread still gets its OWN loaded face finder", t_threads)


class _Count:
    """a face finder (loaded from the plain folder) that counts the frames it is given"""
    def __init__(self, xml):
        self.c, self.n = cv2.CascadeClassifier(xml), 0

    def detectMultiScale(self, *a, **k):
        self.n += 1
        return self.c.detectMultiScale(*a, **k)


def t_grab1():
    fc, pc = _Count(os.path.join(AM, MODELS[0])), _Count(os.path.join(AM, MODELS[2]))
    keep = F._face, F._profile, F._grab_many
    F._face, F._profile, F._grab_many = (lambda: fc), (lambda: pc), (lambda *a, **k: {})
    try:
        r = F._head_at(CLIP_D, [0.6, 1.8, 3.0, 4.2, 5.4])
    finally:
        F._face, F._profile, F._grab_many = keep
    return r is False and fc.n >= 4 and not glob.glob(glob.escape(CLIP_D) + ".chk.jpg"), f"frames seen {fc.n}"


check("the one-by-one grab (no prefetch, no batch grab) READS its frames next to the clip in the folder (was cv2.imread -> None: "
      "the check saw no frame)", t_grab1)


def t_qr():
    return F.has_qr(QR_D) is True and not glob.glob(glob.escape(QR_D) + ".qr.jpg")


check("fetch.has_qr finds the sponsor QR code on a clip in the folder (its frames were read as None: never found)", t_qr)


def t_head_none():
    reset_cvsafe([None])
    use_haar(DM)
    buf = io.StringIO()
    try:
        with contextlib.redirect_stdout(buf):
            r = (F.has_talking_head(CLIP_D), F.has_talking_head(CLIP_D))
    finally:
        use_haar(REAL_HAAR.rstrip("\\/"))
        reset_cvsafe()
    return r == (False, False) and buf.getvalue().count("[opencv]") == 1, buf.getvalue().strip()


check("no plain-letter copy possible at all: the face check is SKIPPED (False, one warning) - never the crash", t_head_none)

# ================================================================ 4. the other face-model users
print("4. rushes, clipper, Head Cast, thumbnails with the face models in the folder")


def with_haar(fn):
    def run():
        use_haar(DM)
        try:
            return fn()
        finally:
            use_haar(REAL_HAAR.rstrip("\\/"))
    return run


def t_clipper():
    from studio import clipper as C
    return C._face_y(CLIP_D, 1.0) is None and C.look_dir(CLIP_D, {"w": 640, "h": 360}, 0.5, 3.0, (200, 100, 120, 120)) == 0


check("clipper._face_y (split screens) and look_dir (lead room) run on a clip in the folder", with_haar(t_clipper))


def t_headcast():
    from studio import headcast as HC, headcast_styles as HS
    fs, f = HC.face_share(CLIP_D), HS.features(CLIP_D)
    return fs == 0.0 and f["face"] == 0.0 and f["bright"] > 0, (fs, f)


check("headcast.face_share (Head Cast QC) and headcast_styles.features (Video Reaper's Head Cast numbers) run", with_haar(t_headcast))


def t_thumbs():
    from PIL import Image
    from studio import apthumbs, thumbmaker
    im = Image.fromarray(cv2.cvtColor(np.ascontiguousarray(np.tile(IMG, (3, 4, 1))), cv2.COLOR_BGR2RGB))
    row = thumbmaker._measure(im)
    g = np.asarray(im.convert("RGB").resize((480, 270), Image.BILINEAR).convert("L"))
    m = apthumbs.measure(im, face_check=True)
    return (row["sharp"] == round(float(cv2.Laplacian(g, cv2.CV_64F).var()), 1) and row["faces"] == [] and m["face"] is False,
            (row["sharp"], round(float(cv2.Laplacian(g, cv2.CV_64F).var()), 1), m["face"]))


check("thumbmaker keeps OpenCV's sharpness (the '!empty()' error swapped in the plainer one) and apthumbs answers face = False "
      "(was unknown)", with_haar(t_thumbs))


def t_unmeasured():
    """no plain-letter copy possible: Head Cast's face share is NOT MEASURED (None) - never a fake 0 % that pulls nearest() to the
    low-face presets and writes 'less face on screen' notes into facecam.json / HEADCAST_NOTES.md"""
    from studio import clipper as C, headcast as HC, headcast_styles as HS, user_styles as U
    import app.reaper as AR
    keep = C.PROJ, U.path
    C.PROJ = os.path.join(D, "projects")
    U.path = lambda sid, *p: os.path.join(D, "user_styles", sid, *p)
    os.makedirs(C.P("hc"), exist_ok=True)
    os.makedirs(U.path("hcs", "ref"), exist_ok=True)
    shutil.copy(CLIP_A, U.path("hcs", "ref", "a.mp4"))
    buf = io.StringIO()
    try:
        reset_cvsafe([None])
        with contextlib.redirect_stdout(buf):
            f = HS.features(CLIP_D)
            near = HS.nearest(f)
            notes = HS.notes_for(f, near[0][1])
            HC.ref("hc", CLIP_D)
            AR.hcfeatures({"id": "hcs", "name": "Test", "files": ["ref/a.mp4"]})
        cfg = json.load(open(C.P("hc", "facecam.json"), encoding="utf-8"))
        hf = json.load(open(U.path("hcs", "research", "hcfeatures.json"), encoding="utf-8"))
        md = open(U.path("hcs", "research", "HEADCAST_NOTES.md"), encoding="utf-8").read()
    finally:
        C.PROJ, U.path = keep
        reset_cvsafe()
    sc = {"cuts": 6.0, "bright": 40.0, "sat": 40.0}           # nearest() without the face share: the other three numbers only
    exp = {}
    for n, c in HS.FEATS:
        exp[n] = min(round(sum(((f[k] - c[k]) / sc[k]) ** 2 for k in sc) ** .5, 2), exp.get(n, 1e9))
    return (f["face"] is None and f["bright"] > 0 and near == sorted((d, n) for n, d in exp.items())
            and any("not measured" in n for n in notes) and not any("less face" in n for n in notes)
            and cfg["ref_features"]["face"] is None and "face in ? (not measured) of frames" in buf.getvalue()
            and hf["features"]["face"] is None and "| not measured |" in md and "less face" not in md), (f, notes[:2])


check("no face model at all: Head Cast's face share is 'not measured' (features / nearest / notes, headcast ref, Video Reaper's "
      "hcfeatures) - never a fake 0 %", with_haar(t_unmeasured))


def t_no_cache():
    """no face model at all: clipper's faces.json and rushes' takes_<film>.json are NOT written (facecam / the catalog treat them as
    done: a skipped check cached as 'no face anywhere' stayed wrong after the member moved the tool) - a working model writes both"""
    from studio import clipper as C, rushes as R
    keep = C.PROJ, R.P
    C.PROJ = os.path.join(D, "projects")
    R.P = lambda slug, *a: os.path.join(D, "projects", slug, *a)
    os.makedirs(C.P("fc"), exist_ok=True)
    json.dump({"w": 640, "h": 360}, open(C.P("fc", "info.json"), "w", encoding="utf-8"))
    os.makedirs(R.P("rs", "pool"), exist_ok=True)
    shutil.copy(CLIP_A, R.P("rs", "pool", "film.mp4"))
    tp = R.P("rs", "pool", "cat", "takes_film.json")
    buf = io.StringIO()
    try:
        reset_cvsafe([None]); R._CASC.clear()
        with contextlib.redirect_stdout(buf):
            C.faces("fc", 1.0, src=CLIP_D)
            s1 = R._film_takes("rs", "film")
        none = (os.path.exists(C.P("fc", "faces.json")), os.path.exists(tp))
        reset_cvsafe(); R._CASC.clear()
        with contextlib.redirect_stdout(io.StringIO()):
            C.faces("fc", 1.0, src=CLIP_D)
            s2 = R._film_takes("rs", "film")
        fj = json.load(open(C.P("fc", "faces.json"), encoding="utf-8"))
        got = (len(fj["samples"]) >= 5, os.path.exists(tp))
    finally:
        C.PROJ, R.P = keep
        R._CASC.clear(); reset_cvsafe()
    return (none == (False, False) and got == (True, True) and "faces.json not written" in buf.getvalue() and s1 and s2
            and [x["face"] for x in s1] == [0] * len(s1)), (none, got, len(s1), len(s2))


check("no face model at all: faces.json (clipper / facecam) and takes_<film>.json (rushes) are not cached as 'no face' - a "
      "working model writes them", with_haar(t_no_cache))


def _theme(name):
    import importlib.util
    spec = importlib.util.spec_from_file_location(f"nonascii_selftest_{name}", os.path.join(ROOT, "library", "style_pack", name, "theme.py"))
    m = importlib.util.module_from_spec(spec)
    keep, sys.dont_write_bytecode = sys.dont_write_bytecode, True     # (no __pycache__ left in the style pack's folder)
    try:
        spec.loader.exec_module(m)
    finally:
        sys.dont_write_bytecode = keep
    return m


def t_red_face():
    """Red Protocol's name tag frames the person's face: its picture and the face model in the folder (was imread None / the
    model EMPTY - '!empty()' swallowed - so the tag sat at the frame centre). The picture: a repo poster the face model finds"""
    th = _theme("red_protocol")
    pic = os.path.join(ROOT, "library", "style_pack", "ig_archive_talk", "poster.jpg")
    pd, pa = shutil.copy(pic, os.path.join(D, "وجه.jpg")), shutil.copy(pic, os.path.join(A, "face.jpg"))
    buf = io.StringIO()
    try:
        use_haar(DM); reset_cvsafe()
        bd = th._face_box(pd)
        use_haar(AM)
        ba = th._face_box(pa)                               # the plain folder: what it always found
        use_haar(DM); reset_cvsafe([None])
        with contextlib.redirect_stdout(buf):
            bn = th._face_box(pd)                           # no face model at all: None (the frame centre), one warning
    finally:
        use_haar(REAL_HAAR.rstrip("\\/")); reset_cvsafe()
    return ba is not None and bd == ba and bn is None and buf.getvalue().count("[opencv]") == 1, (bd, ba, bn)


check("Red Protocol's name tag finds the face in a picture in the folder (the same box as in a plain one)", t_red_face)


def t_parallax_plate():
    """Parallax Archive's split: the background plate is WRITTEN into its cache in the folder (was cv2.imwrite False - a missing
    background in the scene, rembg + the inpaint again every build) - the very bytes of a plain folder's plate"""
    from PIL import Image
    th = _theme("parallax_archive")

    def cutout(im):                                         # (never rembg here: a model download) the subject = a centre box
        a = Image.new("L", im.size, 0)
        a.paste(255, (800, 300, 1120, 900))
        c = im.convert("RGBA")
        c.putalpha(a)
        return c
    th._rembg = cutout
    big = cv2.resize(IMG, (1920, 1080))
    sd, sa = os.path.join(D, "ساحة.jpg"), os.path.join(A, "square.jpg")
    cv2.imencode(".jpg", big)[1].tofile(sd)
    cv2.imwrite(sa, big)
    th.HERE = os.path.join(D, "parallax_archive")
    pd, cd = th._split(sd)
    if not os.path.isfile(pd):
        return False, f"no plate written: {pd}"
    th.HERE = os.path.join(A, "parallax_archive")
    pa, ca = th._split(sa)
    th.HERE, th._rembg = os.path.join(D, "parallax_archive"), None      # the next build: from the cache (no cut-out asked for)
    again = th._split(sd)
    return (os.path.isfile(pd) and os.path.isfile(cd) and open(pd, "rb").read() == open(pa, "rb").read()
            and again == (pd, cd)), pd


check("Parallax Archive writes its background plate into its cache in the folder (the same JPEG as in a plain one)", t_parallax_plate)


def t_src():
    """every OpenCV call of the tool that takes a file path goes through studio.cvsafe (studio/, app/, tools/, library/ - the style
    packs' themes too - not the selftests)"""
    left = []
    for f in glob.glob(os.path.join(ROOT, "studio", "**", "*.py"), recursive=True) + glob.glob(os.path.join(ROOT, "app", "**", "*.py"),
                                                                                                recursive=True) \
            + glob.glob(os.path.join(ROOT, "tools", "*.py")) + glob.glob(os.path.join(ROOT, "library", "**", "*.py"), recursive=True):
        if f.endswith("_selftest.py") or os.path.basename(f) == "cvsafe.py":
            continue
        for i, line in enumerate(open(f, encoding="utf-8", errors="replace"), 1):
            code = line.split("#")[0]
            if re.search(r"cv2\.(CascadeClassifier|imread|imwrite)\(", code) or re.search(
                    r"(FaceDetectorYN\.create|readNetFromTFLite|readNetFromONNX|readNet)\((?!CV\.model_path|cvsafe\.model_path)", code):
                left.append(f"{os.path.relpath(f, ROOT)}:{i}")
    rs = open(os.path.join(ROOT, "studio", "rushes.py"), encoding="utf-8").read()
    return (not left and "cvsafe.cascade(cv2.data.haarcascades" in rs and "cvsafe.imread(pth)" in rs
            and "if casc is not None:" in rs), left


check("no raw cv2.CascadeClassifier / imread / imwrite / model loader with a path is left in the tool, style packs included "
      "(rushes' takes: cvsafe)", t_src)

# ================================================================ 5. Fast export + talkfx
print("5. Fast export and talkfx in the folder")


def t_fastx():
    from studio import fastx as FX
    p = os.path.join(D, "gfx", "رسم_00001.png")
    os.makedirs(os.path.dirname(p))
    cv2.imencode(".png", RGBA)[1].tofile(p)
    a = FX._png(p)
    FX._flatten(p, (10, 20, 30))
    b = cv2.imdecode(np.fromfile(p, np.uint8), cv2.IMREAD_UNCHANGED)
    return np.array_equal(a, RGBA) and b.shape == RGBA.shape and int(b[..., 3].min()) == 255


check("fastx reads a graphics frame in the folder and writes its flattened copy (was 'a graphics frame could not be read')", t_fastx)


def t_talkfx_models():
    from studio.talkfx import track as T
    keep = T.YUNET, T.SELFIE
    md = os.path.join(D, "talkfx models")
    os.makedirs(md, exist_ok=True)
    T.YUNET, T.SELFIE = (shutil.copy(os.path.join(ROOT, "library", "talkfx", "models", n), md)
                         for n in ("yunet.onnx", "selfie_segmenter.tflite"))
    T._NET.clear()
    try:
        ff_ = T.FaceFinder(320, 240)
        dets = ff_.detect(np.zeros((240, 320, 3), np.uint8))
        net = T._selfie()
        return ff_.engine == "yunet" and dets == [] and net is not None, (ff_.engine, net is not None)
    finally:
        T.YUNET, T.SELFIE = keep
        T._NET.clear()


check("talkfx: YuNet and the selfie segmenter load from the folder (were cv2.error -> Haar / rembg)", with_haar(t_talkfx_models))


def t_talkfx_haar():
    from studio.talkfx import track as T
    keep = T.YUNET
    T.YUNET = os.path.join(D, "nicht da.onnx")
    try:
        ff_ = T.FaceFinder(320, 240)
        return ff_.engine == "haar" and ff_.detect(np.zeros((240, 320, 3), np.uint8)) == [], ff_.engine
    finally:
        T.YUNET = keep


check("talkfx: its Haar fallback loads from the folder and detects (was EMPTY -> '!empty()')", with_haar(t_talkfx_haar))


def t_talkfx_mattes():
    from studio.talkfx import track as T
    keep = T.CACHE, T.SELFIE
    T.CACHE = os.path.join(D, "projects", ".matte_cache")
    md = os.path.join(D, "talkfx models")
    os.makedirs(md, exist_ok=True)
    T.SELFIE = shutil.copy(os.path.join(ROOT, "library", "talkfx", "models", "selfie_segmenter.tflite"), md)
    T._NET.clear()
    try:
        m = T._Mattes(CLIP_D, 0, 2, 320, 180)
        if m.eng != "fast":                                 # (never rembg here: a model download)
            return False, f"matte engine {m.eng}"
        m.raw(0, np.zeros((180, 320, 3), np.uint8))
        p = m.own[0]
        back = T._load(p, 320, 180)
        return os.path.isfile(p) and back is not None and back.shape == (180, 320), p
    finally:
        T.CACHE, T.SELFIE = keep
        T._NET.clear()


check("talkfx: a new person matte is written to the cache in the folder and read back (was never written / read None)", t_talkfx_mattes)

# ================================================================ 6. studio.preflight
print("6. studio.preflight")


def t_preflight():
    from studio import preflight as PF
    keep = PF.python_problem, PF.torch_problem, PF.gpu_problem, PF.gpu_leftovers
    PF.python_problem, PF.torch_problem = (lambda *a, **k: ([], [])), (lambda *a, **k: None)
    PF.gpu_problem, PF.gpu_leftovers = (lambda *a, **k: None), (lambda *a, **k: None)
    bad = os.path.join(A, "kaputt")
    os.makedirs(bad)
    # (a storage file without a cascade loads EMPTY; a cut-off one makes OpenCV raise - and can crash Python at exit - so not here)
    open(os.path.join(bad, MODELS[0]), "w").write('<?xml version="1.0"?>\n<opencv_storage>\n</opencv_storage>\n')
    try:
        use_haar(DM); reset_cvsafe()
        w_ok = PF.run()[1]                                  # the folder, a copy works: nothing for the member to do
        reset_cvsafe([None])
        w_no = PF.run()[1]                                  # the folder, no copy possible
        use_haar(bad); reset_cvsafe()
        w_bad = PF.run()[1]                                 # a plain folder, a damaged model
    finally:
        PF.python_problem, PF.torch_problem, PF.gpu_problem, PF.gpu_leftovers = keep
        use_haar(REAL_HAAR.rstrip("\\/")); reset_cvsafe()
    fl = lambda ws: [w for w in ws if "FACE FINDER" in w]
    return (not fl(w_ok) and len(fl(w_no)) == 1 and "English letters only" in fl(w_no)[0] and "outside OneDrive" in fl(w_no)[0]
            # (--no-deps: --force-reinstall alone also reinstalls numpy at its newest - past requirements.txt's numpy<2.3)
            and len(fl(w_bad)) == 1 and "damaged" in fl(w_bad)[0] and "--no-deps --force-reinstall opencv-python-headless" in fl(w_bad)[0]
            and fl(w_no)[0].isascii()), (fl(w_ok), fl(w_no), fl(w_bad))


check("preflight tests the face model's .empty(): quiet when the copy works, else says plainly what to do (move the tool / "
      "reinstall OpenCV)", t_preflight)

# ================================================================ 7. plain-letter paths: unchanged
print("7. plain-letter paths: the very same OpenCV calls")


def t_ascii_spy():
    c = reset_cvsafe()
    before = sorted(os.listdir(CVDIR))
    calls = []
    real = cv2.imread, cv2.imwrite, cv2.CascadeClassifier
    sentinel = object()
    cv2.imread = lambda *a: calls.append(("imread", a)) or sentinel
    cv2.imwrite = lambda *a: calls.append(("imwrite", a)) or True
    try:
        p = os.path.join(A, "x.png")
        r = (c.imread(p), c.imread(p, cv2.IMREAD_UNCHANGED), c.imwrite(p, IMG), c.imwrite(p, IMG, [cv2.IMWRITE_PNG_COMPRESSION, 1]))
    finally:
        cv2.imread, cv2.imwrite = real[0], real[1]
    xml = os.path.join(AM, MODELS[0])
    seen, made = [], []

    def spy(*a):
        seen.append(a)
        made.append(real[2](*a))
        return made[-1]
    cv2.CascadeClassifier = spy
    try:
        clf = c.cascade(xml)
    finally:
        cv2.CascadeClassifier = real[2]
    return (r[0] is sentinel and r[1] is sentinel and r[2] is True and r[3] is True and seen == [(xml,)]
            and isinstance(clf, c.Cascade) and clf.c is made[0]                      # (2026-11-21: in its thin OpenCL-off wrapper)
            and [x[1][1:] if x[0] == "imread" else len(x[1]) for x in calls] == [(), (cv2.IMREAD_UNCHANGED,), 2, 3]
            and calls[0][1][0] == p and c.model_path(xml) == xml and not c._COPY
            and sorted(os.listdir(CVDIR)) == before), (calls, seen)


check("cvsafe on a plain path IS cv2.imread / imwrite / CascadeClassifier with the same arguments (no copy, no decode)", t_ascii_spy)


def t_ascii_modules():
    from studio import fastx as FX
    p = os.path.join(A, "frame.png")
    cv2.imwrite(p, RGBA)
    F._FACE = threading.local()
    return F.has_talking_head(CLIP_A) is False and np.array_equal(FX._png(p), cv2.imread(p, cv2.IMREAD_UNCHANGED))


check("a clip / frame in a plain folder with the real face models: the same answers as before (no face, the same pixels)", t_ascii_modules)


def t_thread_exit():
    """(2026-11-21) a detector whose OpenCL started on a worker thread left the process unable to exit on Windows (the builder PC's
    GPU driver: `python -m studio.thumbnail make` never returned): in a child process that must end by itself, cvsafe's face finder
    on worker threads, then on NEW threads that never ran it a people detector (cpu_only() first) and subjtrack's own _hog.
    2026-11-22 (review G1): the people detector ran on the face finder's own threads, whose cpu_only() had already switched OpenCL
    off there, so _hog's cpu_only() after setSVMDetector (which already starts OpenCL) went unseen - and a GPU driver that lets the
    process exit anyway (the GPU builder's) hides it too: on Windows the child also says whether OpenCL's runtime (OpenCL.dll) got
    loaded, after each pool - it never may (unless it was in before any detector ran: no witness then)"""
    code = ("import sys, os, ctypes, json; sys.path.insert(0, %r)\n"
            "import numpy as np, cv2\n"
            "from concurrent.futures import ThreadPoolExecutor\n"
            "from studio import cvsafe, subjtrack\n"
            "g = np.zeros((270, 480), np.uint8); g[50:200, 100:300] = 200\n"
            "rgb = np.repeat(g[:, :, None], 3, axis=2)\n"
            "def ocl():\n"
            "    if os.name != 'nt':\n"
            "        return None\n"
            "    k = ctypes.windll.kernel32; k.GetModuleHandleW.restype = ctypes.c_void_p\n"
            "    return bool(k.GetModuleHandleW('OpenCL.dll'))\n"
            "def face(i):\n"
            "    return len(cvsafe.cascade(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml').detectMultiScale(g, 1.1, 5))\n"
            "def people(i):\n"
            "    cvsafe.cpu_only(); h = cv2.HOGDescriptor(); h.setSVMDetector(cv2.HOGDescriptor_getDefaultPeopleDetector())\n"
            "    return len(h.detectMultiScale(g, winStride=(8, 8), padding=(8, 8), scale=1.05)[0])\n"
            "def hog(i):\n"
            "    return subjtrack._hog(rgb, None)\n"
            "res = {'start': [None, ocl()]}\n"
            "for fn in (face, people, hog):\n"
            "    with ThreadPoolExecutor(4) as ex:\n"          # (a new pool each time: threads that never ran the one before)
            "        res[fn.__name__] = [list(ex.map(fn, range(4))), ocl()]\n"
            "print('DONE', json.dumps(res), flush=True)\n") % ROOT
    t0 = time.time()
    pr = subprocess.Popen([sys.executable, "-c", code], cwd=ROOT, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    try:
        out = pr.communicate(timeout=120)[0].decode("utf-8", "replace")
    except subprocess.TimeoutExpired:                  # (the venv's python.exe starts the real one: the whole tree goes)
        if os.name == "nt":
            subprocess.run(["taskkill", "/T", "/F", "/PID", str(pr.pid)], capture_output=True)
        else:
            pr.kill()
        out = pr.communicate()[0].decode("utf-8", "replace")
        return False, f"it never exited (120 s; it said {out.strip()[-120:]!r})"
    m = re.search(r"^DONE (\{.*\})\s*$", out, re.M)
    r = json.loads(m.group(1)) if m else {}
    lit = [k for k in ("face", "people", "hog") if (r.get(k) or [0, 0])[1]]    # the pools after which OpenCL.dll was in the child
    witness = (r.get("start") or [0, 0])[1] is False                          # Windows, and not in before any detector ran
    return (pr.returncode == 0 and [(r.get(k) or [0])[0] for k in ("face", "people", "hog")] == [[0] * 4, [0] * 4, [None] * 4]
            and not (witness and lit)), (round(time.time() - t0, 1), lit, out.strip()[-300:])


check("a face finder (cvsafe.cascade), then on new threads a people detector (cpu_only first) and subjtrack's _hog: the process "
      "still exits and OpenCL never starts (OpenCL first started on a worker thread kept it alive on Windows)", t_thread_exit)

# ================================================================ 8. the voice-over rename and OneDrive's lock
print("8. the Script Reaper voice-over under OneDrive's sync lock (WinError 32)")
from studio import scripter as SC, voices as V              # noqa: E402

SID = "onedrive-test"
os.makedirs(SC.D("scripts", SID), exist_ok=True)
open(SC.D("scripts", SID, "script.md"), "w", encoding="utf-8").write("# Test\n\n## SCRIPT\nOne short line for the voice.\n")
_real_speak = V.speak


def hold(path, secs):
    """a REAL sharing lock: another handle on the file for `secs` (Python's open shares read / write but not delete - like
    OneDrive opening each new file to upload it, a rename or delete fails with WinError 32 until it lets go)"""
    got = threading.Event()

    def run():
        with open(path, "rb"):
            got.set()
            time.sleep(secs)
    threading.Thread(target=run, daemon=True).start()
    got.wait(5)


def voice_with_lock(secs):
    for f in ("voice.mp3", "voice.part.mp3"):
        if os.path.exists(SC.D("scripts", SID, f)):
            os.remove(SC.D("scripts", SID, f))
    open(SC.D("scripts", SID, "meta.json"), "w").write("{}")

    def speak(text, v, out, **k):                           # the free voice wrote voice.part.mp3; OneDrive grabs it at once
        open(out, "wb").write(b"ID3 fake voice")
        hold(out, secs)
        return {"engine": "edge-tts (test)", "label": "AI voice: test"}
    V.speak = speak
    try:
        return SC.voice(SID)
    finally:
        V.speak = _real_speak


def t_lock_short():
    t0 = time.time()
    r = voice_with_lock(1.2)
    meta = json.load(open(SC.D("scripts", SID, "meta.json"), encoding="utf-8"))
    return (r == SC.D("scripts", SID, "voice.mp3") and os.path.isfile(r) and not os.path.exists(SC.D("scripts", SID, "voice.part.mp3"))
            and meta.get("voice") == "edge-tts (test)" and "voice_error" not in meta), f"{time.time() - t0:.1f} s"


check("voice.part.mp3 held ~1 s after it is written: the rename to voice.mp3 is retried and the voice-over is made", t_lock_short)


def t_lock_long():
    buf = io.StringIO()
    t0 = time.time()
    try:
        with contextlib.redirect_stdout(buf):
            voice_with_lock(6.5)
        return False, "no error"
    except SystemExit as e:
        msg = str(e)
    took = time.time() - t0
    time.sleep(1.0)                                         # (the holder lets go)
    meta = json.load(open(SC.D("scripts", SID, "meta.json"), encoding="utf-8"))
    return (msg.startswith("voice-over not made:") and "OneDrive" in msg and "Pause syncing" in msg and "outside OneDrive" in msg
            and "WinError 32" in msg and "OneDrive" in meta.get("voice_error", "") and took < 8), f"{msg} ({took:.1f} s)"


check("held for good: a plain 'voice-over not made' naming OneDrive and the fix (pause sync / keep the tool outside), also on "
      "the page (meta voice_error)", t_lock_long)


def t_retry_unit():
    n = {"k": 0}

    def flaky(*a):
        n["k"] += 1
        if n["k"] <= 2:
            raise PermissionError(13, "in use", None, 32)   # = [WinError 32] on Windows
        return "done"
    r1 = (V.sync_retry(flaky, "a.part.mp3"), n["k"])
    n["k"] = 0

    def gone(*a):
        n["k"] += 1
        raise FileNotFoundError(2, "gone")
    try:
        V.sync_retry(gone, "a.part.mp3")
        r2 = None
    except FileNotFoundError:
        r2 = n["k"]
    def locked(*a):
        n["k"] += 1
        raise PermissionError(13, "in use", None, 32)
    n["k"] = 0
    t0 = time.time()
    try:
        V.sync_retry(locked, "voice.part.mp3")
        r3 = None
    except V.VoiceError as e:
        r3 = (str(e), round(time.time() - t0, 1), n["k"])
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        r4 = V.sync_retry(locked, "voice.part.mp3.edge.mp3", fatal=False)
    sp = open(V.__file__, encoding="utf-8").read()
    speak_src = sp[sp.index("def speak("):sp.index("def _edge_words(")]
    return (r1 == ("done", 3) and r2 == 1 and r3 and "OneDrive" in r3[0] and 2.0 <= r3[1] <= 3.5 and r3[2] == V.SYNC_TRIES and r4 is None
            and "[voice]" in buf.getvalue() and "sync_retry(os.remove, tmp, fatal=False)" in speak_src), (r1, r2, r3)


check("sync_retry: a few tries over ~2.5 s on a sharing lock only (a missing file fails at once, as before); speak's temp "
      "file is removed with it and never fails a finished voice-over", t_retry_unit)


def t_retry_scope():
    """only Windows' locks are waited on and worded as OneDrive: a POSIX EACCES (no winerror - OneDrive never locks there) or
    another WinError is raised at once as before; WinError 5 (OneDrive holding the DESTINATION / a read-only voice.mp3) is
    retried and names BOTH files - never only 'voice.part.mp3 stayed locked'"""
    n = {"k": 0}

    def deny(code, w):
        def op(*a):
            n["k"] += 1
            raise PermissionError(code, "denied", None, w) if w else PermissionError(code, "denied")
        return op
    got = []
    for code, w in ((13, None), (13, 1224)):
        n["k"] = 0
        t0 = time.time()
        try:
            V.sync_retry(deny(code, w), "voice.part.mp3", "voice.mp3")
            got.append(None)
        except V.VoiceError:
            got.append("VoiceError")
        except PermissionError:
            got.append((n["k"], round(time.time() - t0, 1)))
    n["k"] = 0
    try:
        V.sync_retry(deny(13, 5), "voice.part.mp3", "voice.mp3")
        r5 = None
    except V.VoiceError as e:
        r5 = (str(e), n["k"])
    return (got == [(1, 0.0), (1, 0.0)] and r5 and r5[1] == V.SYNC_TRIES and "voice.part.mp3 -> voice.mp3" in r5[0]
            and "WinError 5" in r5[0] and "read-only" in r5[0] and "OneDrive" in r5[0]), (got, r5)


check("sync_retry waits only on Windows' sharing / access locks (a POSIX access error at once, as before) and names both files",
      t_retry_scope)


def t_holes():
    """a cloned voice's glitch hole closed in a voice.part.mp3 under OneDrive: close_holes' rename of the new .holes file onto
    it is retried (was a raw PermissionError [WinError 32] in the PC's language, past every VoiceError handler), and a lasting
    lock is the plain OneDrive VoiceError the page shows"""
    au = os.path.join(SC.D("scripts", SID), "voice.part.mp3")
    words = [{"w": "one", "s": 0.4, "e": 1.6}, {"w": "two", "s": 5.4, "e": 6.6}]
    real, n = os.replace, {"k": 0, "lock": 0}

    def held(src, dst, *a, **k):                            # OneDrive holds the just-closed .holes file for `lock` tries
        if str(src).endswith(".holes.mp3"):
            n["k"] += 1
            if n["k"] <= n["lock"]:
                raise PermissionError(13, "in use", None, 32)
        return real(src, dst, *a, **k)
    def holed(path):                                        # 2 s of tone, a 3 s hole, 2 s of tone (a long voice-over's glitch)
        ff("-f", "lavfi", "-i", "aevalsrc='if(between(t,2,5),0,0.4*sin(2*PI*440*t))':s=44100:d=7", "-c:a", "libmp3lame", "-q:a", "4", path)
    res = []
    for lock in (2, 99):
        holed(au)
        n.update(k=0, lock=lock)
        os.replace = held
        try:
            with contextlib.redirect_stdout(io.StringIO()):
                w2, _, cuts = V.close_holes(au, words)
            res.append((len(cuts), round(V._dur(au), 1), w2[1]["s"] < 5.4, n["k"]))
        except V.VoiceError as e:
            res.append(("VoiceError", "OneDrive" in str(e) and "WinError 32" in str(e), n["k"]))
        finally:
            os.replace = real
    for p in glob.glob(glob.escape(au) + "*"):
        os.remove(p)

    # the page: a voice-over whose engine closes a hole under a lasting lock -> "voice-over not made: ... OneDrive ..." in meta
    # (was the raw Windows text), and no voice.part.mp3 / its .holes temp file left behind
    def speak(text, v, out, **k):
        holed(out)
        with contextlib.redirect_stdout(io.StringIO()):
            V.close_holes(out, words)
        return {"engine": "edge-tts (test)", "label": "AI voice: test"}
    open(SC.D("scripts", SID, "meta.json"), "w").write("{}")
    n.update(k=0, lock=99)
    V.speak, os.replace = speak, held
    try:
        SC.voice(SID)
        page = "no error"
    except SystemExit as e:
        page = str(e)
    finally:
        V.speak, os.replace = _real_speak, real
    meta = json.load(open(SC.D("scripts", SID, "meta.json"), encoding="utf-8"))
    left = glob.glob(os.path.join(glob.escape(SC.D("scripts", SID)), "voice.part*"))
    for p in left:
        os.remove(p)
    return (res[0][0] == 1 and res[0][1] < 5.5 and res[0][2] and res[0][3] == 3 and res[1] == ("VoiceError", True, V.SYNC_TRIES)
            and page.startswith("voice-over not made:") and "OneDrive" in meta.get("voice_error", "") and not left), (res, page, left)


check("close_holes (a cloned voice-over's glitch hole) retries its rename onto voice.part.mp3 under OneDrive's lock; held for "
      "good: the plain OneDrive message on the page, no temp file left", t_holes)

# ---- clean up
shutil.rmtree(BASE, ignore_errors=True)
print(f"\n{ok_n} ok, {bad_n} failed")
sys.exit(1 if bad_n else 0)
