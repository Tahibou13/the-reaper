"""Style zip install (POST /api/styles/install, the Script Reaper page's "Or install a style file Papa Tahibou TALL sent you") + the two caches
a style folder can carry - security report 1, H-01 step 1 (2026-11-22).

Before: the route unpacked ANY zip holding one user_styles/<id>/ folder and a request.json (z.extractall) - over a built-in style
pack (user_styles/teal_dossier/ wins every lookup of that id), a reserved id (clipper1), the member's own style, with any file in
it - and research/.frames/emb.npz was read with numpy's allow_pickle=True (unpickling runs code; library/sfx/.fingerprints.npz
too). Now the route unpacks only the files tools/share_style.py builds, into a new style folder or one an earlier shared zip
installed, and refuses the rest (400, the reason in English, nothing written); the caches load with allow_pickle=False and a
refused one is rebuilt. theme.py itself still runs once installed: signing it or removing the zip install is the owner's
decision (not tested here).

  .venv\\Scripts\\python.exe tools\\style_install_selftest.py [--zips <folder>]   -> "ALL OK (N checks)" or the first failed check
  STYLE_ALL=1 ... style_install_selftest.py                                     -> every failed check, then "FAILED: x of N"

1. as before (controls): no file, not a .zip, not a zip, two style folders, a file outside user_styles/, a '..' name, no
   request.json -> 400, nothing written
2. refused (400, nothing written; the built-in pack's files untouched): a style pack's id (teal_dossier), a reserved id (clipper1
   + another), every catalog look's id (user_styles.builtin_looks: documentary, report, auto, caprae, navalpower ... - review
   2026-11-23: user_styles/documentary/ installed and replaced the Documentary look of every video; studio.motion's THEMES stay
   the studio's own), an Add-ons market add-on's id, a folder name that is not ^[a-z0-9_]{1,40}$, a zip over an existing user style Papa Tahibou TALL
   did not share (its request.json without "shared": true, none, or a broken one - its files unchanged), a hidden name
   (research/.frames/emb.npz, assets/.x.png, .DS_Store), every code / cache type (.npz .npy .pkl .pyc .pth .dll .so .exe .bat
   .cmd .ps1 .sh), a file share_style never builds (research/*.md, _code/sub/*.py, maps/*.mp4, assets/*.svg, theme.json ...), a
   Windows device / stream name or a trailing dot, the same file twice, a request.json that is no request or names another style,
   a damaged zip (nothing written, not even its good files), 520 MB unpacked (zeros: refused before one byte is unpacked) and an
   upload far over the cap (refused before it is read)
3. installed (200): a zip shaped like share_style's output (every file byte for byte, nothing else; the install never runs
   theme.py), the same zip again, an updated one over it, one with folder entries, one with bytes before the zip; a write that
   fails half way (a full disk) -> 409 and no half style left (an update over a shared style keeps it), then 200 again; a 480 MB
   style passes the check (dry run, nothing unpacked)
4. the owner's shared style zips (licenses/issued/shared_styles/*.zip, or --zips <folder>): style_zip_check + testzip only, never
   unpacked - each must pass (none there: said, nothing checked)
5. the caches are never unpickled (each poisoned file holds an object whose unpickling would call back into this test):
   reapchannel's research/.frames/emb.npz holding an object array, and a raw pickle in its place -> refused, rebuilt (the model
   stand-in runs), no crash, the new cache reads with allow_pickle=False; a good cache is still used (no model); _route_from_cache:
   a poisoned cache -> None, a good one -> its numbers; soundreap's library/sfx/.fingerprints.npz the same (rebuilt from the
   sounds, a good one used)
No network, no studio server, never this PC's own data: a temp user_styles (YTA_USER_STYLES), a temp sound library, the real route
through Flask's test client; one request never unpacks more than 64 MB (a route that would unpack a huge zip stops there)."""
import os as _yo, sys as _ys; _ys.path.insert(0, _yo.path.dirname(_yo.path.dirname(_yo.path.abspath(__file__))))  # licence: also when run by path
from yta_license import require as _yta_require; _yta_require()
import glob, hashlib, io, json, os, pickle, re, shutil, socket, struct, sys, tempfile, warnings, zipfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
os.chdir(ROOT)
sys.dont_write_bytecode = True
TMP = tempfile.mkdtemp(prefix="style_install_selftest_")
US = os.path.join(TMP, "user_styles")
os.makedirs(US)
os.environ.update(YTA_USER_STYLES=US, YTA_NO_AUTOPILOT="1", YTA_AUTOPILOT_DIR=os.path.join(TMP, "autopilot"),
                  YTA_SCRIPT_LAB=os.path.join(TMP, "script_lab"), YTA_NO_GATE="1")
ZIPS = sys.argv[sys.argv.index("--zips") + 1] if "--zips" in sys.argv[:-1] else os.path.join(ROOT, "licenses", "issued", "shared_styles")
ALL = os.environ.get("STYLE_ALL") == "1"
N, FAILED, TRIPPED = [0], [], []
SID_RX = re.compile(r"[a-z0-9_]{1,40}")


def _no_net(self, addr, _real=socket.socket.connect):
    host = addr[0] if isinstance(addr, tuple) else addr
    if host not in ("127.0.0.1", "::1", "localhost"):
        raise OSError(f"style_install_selftest: no network ({host})")
    return _real(self, addr)


socket.socket.connect = _no_net
_READ = zipfile.ZipExtFile.read
UNPACKED = [0]
UNPACK_MAX = 64_000_000


def _read_capped(self, n=-1):
    """every byte read out of a zip member is counted: one request never unpacks more than UNPACK_MAX here"""
    b = _READ(self, n)
    UNPACKED[0] += len(b)
    if UNPACKED[0] > UNPACK_MAX:
        raise OSError("style_install_selftest: over 64 MB unpacked in one request - a selftest never writes a huge zip on this PC")
    return b


zipfile.ZipExtFile.read = _read_capped


def _clean():
    os.chdir(ROOT)
    shutil.rmtree(TMP, ignore_errors=True)


def ok(cond, what):
    N[0] += 1
    if cond:
        print(f"  ok  {what}")
        return True
    if ALL:
        FAILED.append(what)
        print(f"  FAIL {what}")
        return False
    _clean()
    raise SystemExit(f"FAILED: {what}")


def check(fn, what):
    """ok() on a callable: one that raises is a failed check"""
    try:
        cond = fn()
    except Exception as e:                              # noqa: BLE001
        cond, what = False, f"{what}  [{type(e).__name__}: {str(e)[:200]}]"
    return ok(cond, what)


def wjson(p, obj):
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "w", encoding="utf-8") as fh:
        json.dump(obj, fh)


def tree(d):
    """{path under d: sha1} of every file under d"""
    out = {}
    for root, _ds, fs in os.walk(d):
        for f in fs:
            p = os.path.join(root, f)
            with open(p, "rb") as fh:
                out[os.path.relpath(p, d).replace("\\", "/")] = hashlib.sha1(fh.read()).hexdigest()
    return out


# ------------------------------------------------------------------ made-up style files (never a member's or Papa Tahibou TALL's own)
JPG = b"\xff\xd8\xff\xe0" + bytes(60) + b"\xff\xd9"
PNG = b"\x89PNG\r\n\x1a\n" + bytes(40)
MP4 = bytes(4) + b"ftypisom" + bytes(52)
WOFF2 = b"wOF2" + bytes(44)
THEME_PY = (b'"""a made-up shared style (style_install_selftest): installing it must never run it"""\n'
            b"import os\n"
            b'open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "THEME_RAN"), "w").close()\n'
            b'THEME = {"bg": "#101010"}\n')


def request_json(sid, **kw):
    r = {"id": sid, "name": "ZZ Shared (selftest)", "niche": "Shared style", "notes": "a made-up selftest style", "files": [],
         "status": "ready", "stage": "done", "pct": 100, "detail": "Ready", "created": 1.0, "shared": True}
    r.update(kw)
    return json.dumps(r, indent=1).encode()


def share_files(sid, readme=b"# ZZ Shared\n"):
    """the files tools/share_style.py builds: request.json, theme.py, README.md, preview.mp4, poster.jpg, _code/<name>.py,
    maps/<name>.jpg|png|json - plus a picture and a font under assets/"""
    b = f"user_styles/{sid}/"
    return [(b + "poster.jpg", JPG), (b + "preview.mp4", MP4), (b + "README.md", readme), (b + "request.json", request_json(sid)),
            (b + "theme.py", THEME_PY), (b + "maps/world.jpg", JPG), (b + "maps/world.json", b'{"lon": [0, 1]}'),
            (b + "maps/inset.png", PNG), (b + "_code/motion_zz.py", b"X = 1\n"), (b + "_code/motion_zz2.py", b"Y = 2\n"),
            (b + "assets/fonts/Inter-Bold.woff2", WOFF2), (b + "assets/plate.png", PNG)]


def want(sid, readme=b"# ZZ Shared\n"):
    return {n.split("/", 2)[2]: hashlib.sha1(d).hexdigest() for n, d in share_files(sid, readme)}


def zbytes(entries, dirs=(), how=zipfile.ZIP_DEFLATED):
    b = io.BytesIO()
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")                 # (the same name twice, on purpose)
        with zipfile.ZipFile(b, "w", how) as z:
            for d in dirs:
                z.mkdir(d)
            for name, data in entries:
                z.writestr(name, data)
    return b.getvalue()


def big(sid, total):
    """a share_style-shaped zip whose preview.mp4 is `total` bytes of zeros (the zip itself stays small)"""
    b = io.BytesIO()
    with zipfile.ZipFile(b, "w", zipfile.ZIP_DEFLATED, compresslevel=1) as z:
        for n, d in share_files(sid):
            if not n.endswith("preview.mp4"):
                z.writestr(n, d)
        chunk, left = bytes(1 << 20), total
        with z.open(f"user_styles/{sid}/preview.mp4", "w") as w:
            while left > 0:
                w.write(chunk[:min(left, len(chunk))])
                left -= len(chunk)
    return b.getvalue()


print("the route (Flask's test client)")
from studio import user_styles as U                    # noqa: E402
from app import server, jobs                           # noqa: E402
from studio import motion as M                         # noqa: E402  (loaded once here, as in the studio: the catalog looks' THEMES)
jobs.ROOT = TMP                                        # (an older route unpacked into jobs.ROOT/user_styles: the temp folder too)
C = server.app.test_client()
assert U.DIR == US, (U.DIR, US)


def post(data, name="style.zip"):
    UNPACKED[0] = 0
    try:
        r = C.post("/api/styles/install", data={} if data is None else {"zip": (io.BytesIO(data), name)},
                   content_type="multipart/form-data")
        return r.status_code, (r.get_json(silent=True) or {})
    except Exception as e:                              # noqa: BLE001 - (a route that raises: no answer)
        return 599, {"error": f"{type(e).__name__}: {e}"}


def refused(data, what, words=None, name="style.zip"):
    """POST -> 400 with a reason (holding `words`), and not one file written anywhere under the temp folder"""
    before = tree(TMP)
    code, j = post(data, name)
    msg = str(j.get("error") or "")
    good = code == 400 and bool(msg) and not j.get("ok") and tree(TMP) == before and (words is None or words.lower() in msg.lower())
    return ok(good, f"{what}: 400, nothing written" + ("" if good else f"  [got {code}: {msg[:160]}]"))


print("1. as before")
refused(None, "no file")
refused(zbytes(share_files("zz_a")), "a file not named .zip", name="style.txt")
refused(b"this is not a zip at all", "not a zip")
refused(zbytes(share_files("zz_a") + share_files("zz_b")), "two style folders")
refused(zbytes(share_files("zz_a") + [("evil.py", b"x = 1\n")]), "a file outside user_styles/")
refused(zbytes(share_files("zz_a") + [("user_styles/zz_a/../../evil.py", b"x = 1\n")]), "a '..' name")
refused(zbytes([e for e in share_files("zz_a") if not e[0].endswith("request.json")]), "no request.json")

print("2. refused")
PACK_TD = os.path.join(U.PACK, "teal_dossier")
pack0 = tree(PACK_TD)
refused(zbytes(share_files("teal_dossier")), "a built-in style pack's id (teal_dossier)", "built-in")
ok(pack0 and tree(PACK_TD) == pack0, "...library/style_pack/teal_dossier is unchanged")
refused(zbytes(share_files("clipper1")), "a reserved id (clipper1)", "built-in")
other = next((s for s in sorted(U._reserved()) if SID_RX.fullmatch(s) and not s.startswith("clipper")), None)
if other:
    refused(zbytes(share_files(other)), f"another reserved id ({other}: a Head Cast preset / clip style)", "built-in")
LOOKS = sorted(x for x in U.builtin_looks() if SID_RX.fullmatch(x))
THEMES0 = {k: M.THEMES.get(k) for k in LOOKS}
ok(len(LOOKS) >= 16 and {"documentary", "report", "auto", "caprae", "flightred", "navalpower", "movie"} <= set(LOOKS)
   and {x for x in getattr(M, "BUILTIN_THEMES", ()) if SID_RX.fullmatch(x)} <= set(LOOKS) and len(M.BUILTIN_THEMES) >= 15,
   f"user_styles.builtin_looks(): every theme studio.motion registers itself + every catalog style's id and theme ({len(LOOKS)})")
for sid in LOOKS:
    refused(zbytes(share_files(sid)), f"a catalog look's id ({sid})", "built-in")
ok(all(M.THEMES.get(k) is THEMES0[k] for k in LOOKS), "...no catalog look's THEME was replaced (studio.motion.THEMES unchanged)")
U.register(M)                                          # (the studio registers the user styles again on every style list)
ok(all(M.THEMES.get(k) is THEMES0[k] for k in LOOKS), "...not even after user_styles.register() ran again (GET /api/styles)")
MK = os.path.join(ROOT, "library", "addons")
addon = next((a for a in sorted(os.listdir(MK)) if os.path.isfile(os.path.join(MK, a, "manifest.json")) and SID_RX.fullmatch(a)),
             None) if os.path.isdir(MK) else None
if addon:
    refused(zbytes(share_files(addon)), f"an Add-ons market add-on's id ({addon})", "add-on")
else:
    print("  (no add-on in library/addons: that check is skipped)")
for bad in ("Teal_Dossier", "my-style", "my style", "x" * 41, "café"):
    refused(zbytes(share_files(bad)), f"the folder name {bad[:14]!r}", "folder name")
for sid, req in (("mine", {"id": "mine", "name": "Mine", "status": "ready", "created": 1.0}),
                 ("mine_false", {"id": "mine_false", "name": "Mine", "status": "ready", "shared": False}),
                 ("mine_text", {"id": "mine_text", "name": "Mine", "status": "ready", "shared": "true"}),
                 ("mine_none", None), ("mine_broken", "{not json")):
    d = os.path.join(US, sid)
    os.makedirs(os.path.join(d, "research"))
    with open(os.path.join(d, "theme.py"), "w", encoding="utf-8") as fh:
        fh.write('THEME = {"bg": "#000"}\n')
    with open(os.path.join(d, "research", "BREAKDOWN.md"), "w", encoding="utf-8") as fh:
        fh.write("# the member's own study\n")
    if isinstance(req, dict):
        wjson(os.path.join(d, "request.json"), req)
    elif req:
        with open(os.path.join(d, "request.json"), "w", encoding="utf-8") as fh:
            fh.write(req)
    mine0 = tree(d)
    refused(zbytes(share_files(sid)), f"over an existing user style Papa Tahibou TALL did not share ({sid}: request.json "
            + ("without \"shared\": true" if isinstance(req, dict) else "missing" if req is None else "broken") + ")",
            "your style is unchanged")
    ok(tree(d) == mine0, f"...{sid}'s own files are unchanged")
SH = [("research/.frames/emb.npz", b"PK\x03\x04 a numpy cache"), ("assets/.x.png", PNG), (".DS_Store", b"\x00\x00\x00\x01Bud1")]
for rel, data in SH:
    refused(zbytes(share_files("zz_h") + [(f"user_styles/zz_h/{rel}", data)]), f"a hidden name ({rel})", "hidden")
for ext in (".npz", ".npy", ".pkl", ".pyc", ".pth", ".dll", ".so", ".exe", ".bat", ".cmd", ".ps1", ".sh"):
    refused(zbytes(share_files("zz_t") + [(f"user_styles/zz_t/assets/helper{ext}", b"MZ\x90\x00")]), f"a {ext} file", ext)
refused(zbytes(share_files("zz_t") + [("user_styles/zz_t/_code/__pycache__/motion_zz.cpython-312.pyc", b"\xcb\r\r\n")]),
        "_code/__pycache__/motion_zz.cpython-312.pyc", ".pyc")
refused(zbytes(share_files("zz_t") + [("user_styles/zz_t/theme.pth", b"import os\n")]), "a theme.pth next to theme.py", ".pth")
for rel in ("research/BREAKDOWN.md", "research/sheet_1.jpg", "_code/sub/evil.py", "_code/evil.txt", "maps/clip.mp4", "maps/sub/x.jpg",
            "assets/logo.svg", "assets/page.html", "notes.txt", "THEME.PY", "theme.json", "ref/ref.mp4", "demo_src/clip.mp4"):
    refused(zbytes(share_files("zz_s") + [(f"user_styles/zz_s/{rel}", b"x")]), f"a file share_style never builds ({rel})", "never has")
for rel, label in (("assets/con.png", "a Windows device name"), ("assets/LPT1.woff2", "a Windows device name"),
                   ("assets/a:b.png", "a ':' stream name"), ("assets/x.png.", "a trailing dot"), ("assets/a<b>.png", "a '<' name")):
    refused(zbytes(share_files("zz_n") + [(f"user_styles/zz_n/{rel}", PNG)]), f"{label} ({rel})", "never has")
refused(zbytes(share_files("zz_d") + [("user_styles/zz_d/maps/world.jpg", JPG)]), "the same file twice (maps/world.jpg)", "twice")
refused(zbytes([(n, b"{not json" if n.endswith("request.json") else d) for n, d in share_files("zz_r")]),
        "a request.json that is no style request", "request.json")
refused(zbytes([(n, request_json("zz_r", id="teal_dossier") if n.endswith("request.json") else d) for n, d in share_files("zz_r")]),
        "a request.json naming another style (teal_dossier)", "another style")
zb = bytearray(zbytes(share_files("zz_dmg"), how=zipfile.ZIP_STORED))
with zipfile.ZipFile(io.BytesIO(bytes(zb))) as _z:
    _zi = _z.getinfo("user_styles/zz_dmg/README.md")
_n, _m = struct.unpack("<HH", zb[_zi.header_offset + 26:_zi.header_offset + 30])
zb[_zi.header_offset + 30 + _n + _m] ^= 0x20            # one byte of README.md: its CRC no longer matches
refused(bytes(zb), "a damaged zip (README.md's CRC does not match - the files before it are good)", "damaged")
refused(big("zz_big", 520_000_000), "a style of 520 MB unpacked (zeros: the zip is small)", "too big")
ok(UNPACKED[0] == 0, f"...refused before one byte was unpacked ({UNPACKED[0]} bytes)")
cap0 = getattr(server, "STYLE_ZIP_MAX", None)
server.STYLE_ZIP_MAX = 20_000                          # (the upload check alone: 1.5 MB of bytes before a 2 KB style)
JUNK = os.urandom(1_500_000) + zbytes(share_files("zz_up"))
refused(JUNK, "an upload far over the cap (1.5 MB under a 20 KB cap; its files 2 KB): refused before it is read", "too big")
if cap0 is None:
    del server.STYLE_ZIP_MAX
else:
    server.STYLE_ZIP_MAX = cap0

print("3. installed")
Z1 = zbytes(share_files("zz_shared"))
code, j = post(Z1)
ok(code == 200 and j.get("ok") is True and j.get("id") == "zz_shared" and j.get("name") == "ZZ Shared (selftest)",
   f"a zip shaped like share_style's output: 200 ({code} {str(j)[:120]})")
ok(tree(os.path.join(US, "zz_shared")) == want("zz_shared"), "...every file installed byte for byte, nothing else")
ok(not os.path.exists(os.path.join(US, "zz_shared", "THEME_RAN")), "...the install never ran its theme.py")
code, j = post(Z1)
ok(code == 200 and j.get("ok") is True and tree(os.path.join(US, "zz_shared")) == want("zz_shared"),
   f"the same zip again: 200, the same files ({code} {str(j)[:120]})")
code, j = post(zbytes(share_files("zz_shared", readme=b"# ZZ Shared v2\n")))
ok(code == 200 and tree(os.path.join(US, "zz_shared")) == want("zz_shared", readme=b"# ZZ Shared v2\n"),
   f"an updated zip over it: 200, README.md updated ({code} {str(j)[:120]})")
code, j = post(zbytes(share_files("zz_dirs"), dirs=("user_styles/", "user_styles/zz_dirs/", "user_styles/zz_dirs/maps/")))
ok(code == 200 and tree(os.path.join(US, "zz_dirs")) == want("zz_dirs"), f"a zip with folder entries: 200 ({code} {str(j)[:120]})")
code, j = post(JUNK)
ok(code == 200 and tree(os.path.join(US, "zz_up")) == want("zz_up"),
   f"the 1.5 MB upload of section 2 under the real cap: 200 (bytes before a zip are fine) ({code} {str(j)[:120]})")
_copy, _cnt = shutil.copyfileobj, [0]


def _full_disk(src, dst, length=0):
    _cnt[0] += 1
    if _cnt[0] == 3:
        raise OSError(28, "No space left on device")
    return _copy(src, dst, length)


shutil.copyfileobj = _full_disk
code, j = post(zbytes(share_files("zz_full")))
shutil.copyfileobj = _copy
ok(code == 409 and "disk" in str(j.get("error")) and not os.path.exists(os.path.join(US, "zz_full")),
   f"a write that fails half way (a full disk): 409 with the reason, no half style left ({code} {str(j)[:120]})")
code, j = post(zbytes(share_files("zz_full")))
ok(code == 200 and tree(os.path.join(US, "zz_full")) == want("zz_full"), f"...installed again: 200 ({code} {str(j)[:120]})")
_cnt[0] = 0
shutil.copyfileobj = _full_disk
code, j = post(zbytes(share_files("zz_full", readme=b"# ZZ Shared v2\n")))
shutil.copyfileobj = _copy
ok(code == 409 and json.loads(open(os.path.join(US, "zz_full", "request.json"), encoding="utf-8").read()).get("shared") is True,
   f"...an update over it failing half way: 409, the shared style stays (its request.json kept) ({code} {str(j)[:120]})")
code, j = post(zbytes(share_files("zz_full", readme=b"# ZZ Shared v2\n")))
ok(code == 200 and tree(os.path.join(US, "zz_full")) == want("zz_full", readme=b"# ZZ Shared v2\n"),
   f"...and installs again: 200 ({code} {str(j)[:120]})")


def _dry(data, sid):
    UNPACKED[0] = 0
    with zipfile.ZipFile(io.BytesIO(data)) as z:
        got = server.style_zip_check(z)
    return got[0] == sid and UNPACKED[0] < 100_000 and not os.path.exists(os.path.join(US, sid))


check(lambda: _dry(big("zz_480", 480_000_000), "zz_480"), "a style of 480 MB unpacked passes the check (dry run, nothing unpacked)")

print("4. the owner's shared style zips (dry run)")
zs = sorted(glob.glob(os.path.join(ZIPS, "*.zip")))
if not zs:
    print(f"  (no shared style zip in {ZIPS}: nothing to check)")
us0 = tree(US)


def _owner(p):
    UNPACKED[0] = 0
    with zipfile.ZipFile(p) as z:
        sid, files, r = server.style_zip_check(z)
        UNPACKED[0] = 0                                 # (testzip reads every file once: its own budget)
        return bool(sid) and bool(files) and r.get("id", sid) == sid and z.testzip() is None


for k, p in enumerate(zs, 1):
    check(lambda p=p: _owner(p), f"shared zip {k} of {len(zs)} passes the check (style_zip_check + testzip, never unpacked)")
if zs:
    ok(tree(US) == us0, "...the dry run wrote nothing")

print("5. the caches are never unpickled")
import numpy as np                                     # noqa: E402
from studio import reapchannel as RC, soundreap as SR  # noqa: E402


def _tripped(tag):
    """what a planted cache would make run: unpickling one of the objects below calls this"""
    TRIPPED.append(tag)
    return "x"


class _Trip:
    def __init__(self, tag):
        self.tag = tag

    def __reduce__(self):
        return (_tripped, (self.tag,))


def poisoned_npz(path, n, **arrays):
    """an .npz whose "names" is an object array (np.savez pickles it)"""
    os.makedirs(os.path.dirname(path), exist_ok=True)
    np.savez(path, names=np.array([_Trip(os.path.basename(path)) for _ in range(n)], dtype=object), **arrays)


def raw_pickle(path):
    with open(path, "wb") as fh:
        pickle.dump(_Trip(os.path.basename(path)), fh)


PROMPTS = [p for _, p in RC.GRAPHIC_P] + [p for _, p in RC.FOOTAGE_P] + [p for _, p in RC.DRAWN_P]
CALLS = {"model": 0}


class _Ten:                                            # a torch tensor stand-in: .cpu().numpy(), .detach().exp()
    def __init__(self, a=None):
        self.a = a

    def cpu(self):
        return self

    def numpy(self):
        return self.a

    def detach(self):
        return self

    def exp(self):
        return 10.0


class _Gate:
    @staticmethod
    def _text_emb(M, prompts):
        return _Ten(np.random.default_rng(1).standard_normal((len(prompts), 8)).astype("float32"))


def _fake_siglip():
    CALLS["model"] += 1
    return {"dev": "cpu", "m": type("FakeSigLIP", (), {"logit_scale": _Ten()})()}, _Gate


RC._siglip = _fake_siglip
RC._embed = lambda M, paths, bs=32: np.random.default_rng(len(paths)).standard_normal((len(paths), 8)).astype("float32")
RES = os.path.join(TMP, "res")
os.makedirs(os.path.join(RES, "frames"))
F = []
for k in range(3):
    p = os.path.join(RES, "frames", f"v1_w1_{k:04d}.jpg")
    with open(p, "wb") as fh:
        fh.write(JPG + bytes(k))
    F.append({"f": p})
NAMES = [os.path.basename(r["f"]) + f"@{os.path.getsize(r['f'])}" for r in F]
CACHE = os.path.join(RES, ".frames", "emb.npz")


def _probs():
    E, pa, _drawn, _route = RC._siglip_probs(RES, F)
    return E is not None and E.shape == (3, 8) and len(pa) == 3


def _cache_ok():
    with np.load(CACHE, allow_pickle=False) as z:
        return [str(x) for x in z["names"]] == NAMES and z["E"].shape == (3, 8)


poisoned_npz(CACHE, 3, E=np.zeros((3, 8), "float32"), T=np.zeros((len(PROMPTS), 8), "float32"), prompts=np.array(PROMPTS), scale=10.0)
TRIPPED.clear()
m0 = CALLS["model"]
check(lambda: _probs() and not TRIPPED and CALLS["model"] == m0 + 1 and _cache_ok(),
      "reapchannel research/.frames/emb.npz holding an object array: never unpickled, rebuilt by the model, no crash")
m1 = CALLS["model"]
check(lambda: _probs() and CALLS["model"] == m1, "...a good emb.npz (strings + floats) is still read with allow_pickle=False: no model")
raw_pickle(CACHE)
TRIPPED.clear()
m2 = CALLS["model"]
check(lambda: _probs() and not TRIPPED and CALLS["model"] == m2 + 1 and _cache_ok(),
      "a raw pickle in emb.npz's place: never unpickled, rebuilt, no crash")
OLD = os.path.join(US, "zz_old", "research", ".frames")
wjson(os.path.join(OLD, "frames.json"), {"units": [{"frames": [0, 1], "ok": True, "v": 1}],
                                         "frames": [{"f": "v1_w1_0000.jpg"}, {"f": "v1_w1_0001.jpg"}]})
_rng = np.random.default_rng(2)
GOOD = {"E": _rng.standard_normal((2, 8)).astype("float32"), "T": _rng.standard_normal((len(PROMPTS), 8)).astype("float32"),
        "prompts": np.array(PROMPTS), "scale": 10.0}
poisoned_npz(os.path.join(OLD, "emb.npz"), 2, **GOOD)
TRIPPED.clear()
check(lambda: RC._route_from_cache("zz_old") is None and not TRIPPED,
      "_route_from_cache (an older analysis): a poisoned emb.npz is never unpickled - nothing read")
np.savez(os.path.join(OLD, "emb.npz"), names=np.array(["v1_w1_0000.jpg@1000", "v1_w1_0001.jpg@1001"]), **GOOD)
check(lambda: (lambda us: bool(us) and us[0].get("cartoon") is not None and us[0].get("p3d") is not None)(RC._route_from_cache("zz_old")),
      "...a good emb.npz still gives its routing numbers")

SFX = os.path.join(TMP, "sfx")
wjson(os.path.join(SFX, "INDEX.json"), {"whoosh": ["w1.wav", "w2.wav"], "hit": ["h1.wav"]})
LOADS = []
_sr0 = (SR.LIB, SR._load, SR._fp, SR._LIBFP)
SR.LIB = SFX
SR._load = lambda p: (LOADS.append(os.path.basename(p)), np.ones(4096, "float32"))[1]
SR._fp = lambda y, sr=SR.SR: np.ones(72) / np.sqrt(72)
FP = os.path.join(SFX, ".fingerprints.npz")


def _lib():
    names, fps = SR._library()
    return [f for _, f in names] == ["w1.wav", "w2.wav", "h1.wav"] and fps.shape == (3, 72)


def _fp_ok():
    with np.load(FP, allow_pickle=False) as z:
        return [str(x) for x in z["names"]] == ["w1.wav", "w2.wav", "h1.wav"] and z["fp"].shape == (3, 72)


poisoned_npz(FP, 3, fp=np.ones((3, 72)))
SR._LIBFP = None
TRIPPED.clear()
LOADS.clear()
check(lambda: _lib() and not TRIPPED and sorted(LOADS) == ["h1.wav", "w1.wav", "w2.wav"] and _fp_ok(),
      "soundreap library/sfx/.fingerprints.npz holding an object array: never unpickled, rebuilt from the sounds, no crash")
SR._LIBFP = None
LOADS.clear()
check(lambda: _lib() and not LOADS, "...a good .fingerprints.npz is still used (no sound decoded)")
raw_pickle(FP)
SR._LIBFP = None
TRIPPED.clear()
LOADS.clear()
check(lambda: _lib() and not TRIPPED and len(LOADS) == 3 and _fp_ok(), "a raw pickle in .fingerprints.npz's place: never unpickled, rebuilt, no crash")
SR.LIB, SR._load, SR._fp, SR._LIBFP = _sr0

_clean()
if FAILED:
    print(f"\nFAILED: {len(FAILED)} of {N[0]}")
    for f in FAILED:
        print(f"  - {f}")
    sys.exit(1)
print(f"\nALL OK ({N[0]} checks)")
