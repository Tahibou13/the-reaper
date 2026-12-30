"""Anti-clone P0 (2026-12-03): yta_license.verify() accepts a licence signed with the current key (PUBLIC_KEY_B64) OR with a
second key, K2 (PUBLIC_KEY2_B64). K2 is EMPTY until the main PC pastes its public half: empty - or anything that is not exactly
a 43-letter key - accepts nothing extra. From the owner's switch date new licences and renewals are signed with K2: a copy that
never took this update cannot use them (that is the point), and every licence that verified before still verifies.

Checked here: an old-key licence verifies (K2 empty and K2 set); a K2 licence verifies once a K2 is set and is refused while it
is empty or half-pasted; unknown keys, changed letters, mixed bodies / signatures and malformed codes are refused as before -
the SAME answer as the yta_license.py from before this change (git blob BEFORE, loaded from git's history into a temp folder),
which also refuses every K2 licence; expired / revoked / another product read the same under K2; install and renew with K2.

Its own licences only: three throwaway Ed25519 keys made here (yta_license's two constants swapped while it runs), temp KEY_FILE /
ROOT_FILE / RENEWALS / REVOKED - never this PC's licence, device, check-in or update; no network (git is told never to fetch);
no licence code is printed.

  .venv\\Scripts\\python.exe tools\\anticlone_selftest.py [--need-before]   -> "ALL OK (N checks)" or every failed check
  (--need-before: a copy without git history - a ZIP, a shallow or partial clone - FAILS the old-file checks instead of skipping them)
"""
import base64, contextlib, datetime as dt, hashlib, importlib.util, io, json, os, re, shutil, socket, subprocess, sys, tempfile
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
N = {"ok": 0, "bad": 0}
BEFORE = "8bdab0e6692a506bd04cdcfe9ce8bb1505a889ee"      # git's id of yta_license.py before K2 (origin/main dfaaf031e96f)
NEED_BEFORE = "--need-before" in sys.argv[1:]


def ok(cond, what):
    N["ok" if cond else "bad"] += 1
    print(("  ok   " if cond else "  FAIL ") + what)


def sha(p):
    return hashlib.sha256(open(p, "rb").read()).hexdigest() if os.path.exists(p) else None


# this PC's own licence files: only their hash, before and after (never read as text, never changed)
REAL = [os.path.join(ROOT, n) for n in ("yta-license.key", "yta-license.root", ".yta-device.json")]
REAL_SHA = [sha(p) for p in REAL]

# ---------------------------------------------------------------- no network: stand-ins that refuse and count
NET = []


def _refuse(name):
    def f(*a, **k):
        NET.append(name)
        raise OSError(f"selftest: no {name} here")
    return f


_saved_net = (urllib.request.urlopen, socket.create_connection)
urllib.request.urlopen, socket.create_connection = _refuse("urlopen"), _refuse("socket")

import yta_license as L                                   # noqa: E402  (imported only: its require() never runs here)
from cryptography.exceptions import InvalidSignature      # noqa: E402
from cryptography.hazmat.primitives import serialization  # noqa: E402
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey, Ed25519PublicKey  # noqa: E402
from cryptography.hazmat.primitives.ciphers.aead import AESGCM  # noqa: E402

if not hasattr(L, "PUBLIC_KEY2_B64") or not hasattr(L, "_genuine"):
    urllib.request.urlopen, socket.create_connection = _saved_net
    print("  FAIL this yta_license.py has no PUBLIC_KEY2_B64 / _genuine: the K2 change is not in this copy\n\n0 ok, 1 failed")
    sys.exit(1)


def b64u(b):
    return base64.urlsafe_b64encode(b).decode().rstrip("=")


def pub(key):
    return b64u(key.public_key().public_bytes(serialization.Encoding.Raw, serialization.PublicFormat.Raw))


K1, K2, K3 = (Ed25519PrivateKey.generate() for _ in range(3))    # throwaway keys: this run only (K3: a key nobody knows)
PUB1, PUB2 = pub(K1), pub(K2)
TODAY = dt.date.today()
_n = [0]


def make(key, days=32, **over):
    """a licence the way the owner's tools/issue_license.py writes one (compact JSON, base64url without padding), signed here"""
    _n[0] += 1
    p = {"product": "auto-broll-studio", "id": f"anti{_n[0]:07d}", "name": "Jane Test", "member": "jane@example.com",
         "github": "janetest", "issued": TODAY.isoformat(), "expires": (TODAY + dt.timedelta(days=days)).isoformat(),
         "terms": "Griovo Community License v1.0 - personal use by this member only. (c) Papa Tahibou TALL"}
    p.update(over)
    body = b64u(json.dumps(p, separators=(",", ":")).encode())
    return body + "." + b64u(key.sign(body.encode()))


def pid(code):
    return json.loads(L._b64d(code.split(".")[0]))["id"]


NAMES = ("PUBLIC_KEY_B64", "PUBLIC_KEY2_B64", "KEY_FILE", "ROOT_FILE", "RENEWALS", "REVOKED", "DEVICES", "DEVICE_STATE",
         "MACHINE_CACHE", "check", "device_check", "device_gate", "checkin", "_checkin_later", "_gate_safe", "update_gate", "_login")
SAVE = {k: getattr(L, k) for k in NAMES}
TMP = tempfile.mkdtemp(prefix="anticlone_selftest_")
DEV, GATE, REFUSED = [], [], []


def _never(name):
    def f(*a, **k):
        REFUSED.append(name)
        raise RuntimeError(f"selftest: {name} must not run here")
    return f


def gate(p, **kw):                                        # the update rule's stand-in (main's gate=): never a real update
    GATE.append(kw.get("by"))
    return {"state": "ok"}


L.PUBLIC_KEY_B64, L.PUBLIC_KEY2_B64 = PUB1, ""
L.KEY_FILE, L.ROOT_FILE = os.path.join(TMP, "yta-license.key"), os.path.join(TMP, "yta-license.root")
L.RENEWALS, L.REVOKED = os.path.join(TMP, "renewals"), os.path.join(TMP, "revoked.txt")
L.DEVICES, L.DEVICE_STATE, L.MACHINE_CACHE = (os.path.join(TMP, n) for n in ("devices.json", "state.json", "machine.json"))
L.check = lambda path=None: SAVE["check"](path or L.KEY_FILE)    # (check()'s own default is the real yta-license.key)
L.device_check = lambda p, **k: DEV.append(p.get("id"))
for _name in ("device_gate", "checkin", "_checkin_later", "_gate_safe", "update_gate", "_login"):
    setattr(L, _name, _never(_name))
os.makedirs(L.RENEWALS)


def k2(value):
    L.PUBLIC_KEY2_B64 = value


def in_tmp(p):
    """the path is inside this run's temp folder"""
    a, b = (os.path.normcase(os.path.realpath(x)) for x in (p, TMP))
    return a.startswith(b + os.sep)


def res(mod, code):
    """mod.verify(code) -> ("ok", the payload) / ("no", the LicenseError's words) / ("crash", the exception's name)"""
    try:
        return "ok", json.dumps(mod.verify(code), sort_keys=True)
    except mod.LicenseError as e:
        return "no", str(e)
    except Exception as e:                                # noqa: BLE001
        return "crash", type(e).__name__


def fresh(key=None, root=None):
    for f in (L.KEY_FILE, L.ROOT_FILE, L.REVOKED):
        if os.path.exists(f):
            os.remove(f)
    for f in os.listdir(L.RENEWALS):
        os.remove(os.path.join(L.RENEWALS, f))
    if key is not None:
        open(L.KEY_FILE, "w", encoding="utf-8").write(key)
    if root is not None:
        open(L.ROOT_FILE, "w", encoding="utf-8").write(root)


def read(f):
    return open(f, encoding="utf-8").read() if os.path.exists(f) else None


def exactly(f, code):
    """the file holds the code and one line end (written in text mode: CRLF on Windows), nothing else"""
    return os.path.exists(f) and open(f, "rb").read() in ((code + "\n").encode(), (code + "\r\n").encode())


def ship(root_code, new_code):
    """a renewal file the way an update carries one: licenses/renewals/<name of the root code>, AES-GCM with the root code's key"""
    nonce = os.urandom(12)
    with open(os.path.join(L.RENEWALS, L.renewal_name(root_code)), "wb") as f:
        f.write(nonce + AESGCM(L._h(root_code, "yta-renew")).encrypt(nonce, new_code.encode(), None))


def cli(*args):
    """yta_license.py <args> in this process -> (exit code, output); a crash = exit 99"""
    out = io.StringIO()
    try:
        with contextlib.redirect_stdout(out):
            rc = L.main(list(args), gate=gate)
    except Exception as e:                                # noqa: BLE001
        return 99, f"CRASH {type(e).__name__}: {e}"
    return rc, out.getvalue()


def wrap(s, width, nl="\n"):
    return nl.join(s[i:i + width] for i in range(0, len(s), width))


def flip(code, i):
    """the code with one letter changed at i"""
    return code[:i] + ("A" if code[i] != "A" else "B") + code[i + 1:]


def forge_passes(key_b64, tries=256):
    """a key that accepts a signature nobody signed (a small-order point: the 'identity' signature passes for some texts)"""
    key, sig = Ed25519PublicKey.from_public_bytes(L._b64d(key_b64)), b"\x01" + b"\x00" * 63
    for i in range(tries):
        try:
            key.verify(sig, b"anticlone %d" % i)
            return True
        except InvalidSignature:
            pass
    return False


def load_before():
    """the yta_license.py from before K2, out of git's history into the temp folder -> (the module, None) or (None, why not).
    Local objects only: git is told never to fetch (GIT_NO_LAZY_FETCH), and a partial copy - where a git older than 2.45 would
    still go to the internet for a missing file - is not asked at all"""
    git = shutil.which("git")
    if not git:
        return None, "no git on this PC"
    env = dict(os.environ, GIT_NO_LAZY_FETCH="1", GIT_TERMINAL_PROMPT="0")

    def run(*a):
        return subprocess.run([git, "-C", ROOT, *a], capture_output=True, stdin=subprocess.DEVNULL, timeout=60, env=env)
    try:
        part = run("config", "--get-regexp", r"^(extensions\.partialclone|remote\..*\.(promisor|partialclonefilter))$")
        if part.returncode == 0 and part.stdout.strip():
            return None, "a partial git copy: git could fetch the file from the internet, never here"
        r = run("cat-file", "blob", BEFORE)
    except (OSError, subprocess.SubprocessError) as e:
        return None, f"git could not run ({type(e).__name__})"
    data = r.stdout
    if r.returncode != 0 or not data:
        return None, "this copy has no git history with that file (a ZIP or a shallow copy)"
    if hashlib.sha1(b"blob %d\0" % len(data) + data).hexdigest() != BEFORE:
        return None, "git gave another file"
    d = os.path.join(TMP, "before")
    os.makedirs(d)
    f = os.path.join(d, "yta_license_before_p0.py")
    with open(f, "wb") as fh:
        fh.write(data)
    spec = importlib.util.spec_from_file_location("yta_license_before_p0", f)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = mod
    spec.loader.exec_module(mod)                          # (its ROOT is the temp folder: its key / root / revoked files are there)
    return mod, None


try:
    print("the K2 constant as shipped")
    shipped, shipped1 = SAVE["PUBLIC_KEY2_B64"], SAVE["PUBLIC_KEY_B64"]
    whole = isinstance(shipped, str) and bool(re.fullmatch(r"[A-Za-z0-9_-]{43}", shipped))
    ok(shipped == "" or (whole and len(L._b64d(shipped)) == 32 and b64u(L._b64d(shipped)) == shipped),
       "PUBLIC_KEY2_B64 is empty (" + ("it is" if shipped == "" else "it holds a key") + ") or exactly one 43-letter key of 32 bytes")
    ok(shipped != shipped1, "K2 is not the current key")
    ok(not whole or not forge_passes(shipped), "K2 is not a weak key (a signature nobody signed never passes)")
    src = open(L.__file__, encoding="utf-8").read()
    ok(len(re.findall(r"(?m)^[ \t]*PUBLIC_KEY2_B64[ \t]*=(?!=)", src)) == 1 and "global PUBLIC_KEY2_B64" not in src,
       "K2 is set in ONE place of yta_license.py")
    ok(len(re.findall(r"(?m)^[ \t]*PUBLIC_KEY_B64[ \t]*=(?!=)", src)) == 1, "the current key is set in one place, as before")

    print("the yta_license.py from before K2 (git's history)")
    O, why_not = load_before()
    if O is None:
        if NEED_BEFORE:
            ok(False, f"the file from before K2 could be loaded ({why_not})")
        else:
            print(f"  (skipped: {why_not} - the old-file checks run on a full git copy)")
    else:
        inside = all(in_tmp(getattr(O, n)) for n in ("KEY_FILE", "ROOT_FILE", "REVOKED", "RENEWALS"))
        ok(inside and not hasattr(O, "PUBLIC_KEY2_B64"), "loaded into the temp folder: it knows no K2, its files are temp files")
        ok(O.PUBLIC_KEY_B64 == shipped1, "the current key is the same as before K2: every licence signed with it still verifies")
        O.PUBLIC_KEY_B64 = PUB1
        O.KEY_FILE, O.ROOT_FILE = os.path.join(TMP, "before", "k.key"), os.path.join(TMP, "before", "k.root")
        O.RENEWALS, O.REVOKED = L.RENEWALS, L.REVOKED

    def same(code, want=None, kind="no"):
        """the same answer with K2 empty, with K2 set and from the file before K2 (kind, and `want` in its words)"""
        k2("")
        r0 = res(L, code)
        k2(PUB2)
        r2 = res(L, code)
        k2("")
        return r0 == r2 and r0[0] == kind and (want is None or want in r0[1]) and (O is None or res(O, code) == r0)

    print("a licence signed with the current key: as before")
    c1, c1b = make(K1), make(K1)
    ok(same(c1, kind="ok") and json.loads(res(L, c1)[1])["id"] == pid(c1),
       "it verifies with K2 empty and with K2 set" + ("" if O is None else ", the same payload as before K2"))
    ok(same(make(K1, days=1), kind="ok"), "a licence with one day left too")
    k2(PUB2)
    undated = make(K1, expires=None, issued="2026-12-01")
    r_set = res(L, undated)
    k2("")
    ok(r_set[0] != "crash" and r_set == res(L, undated) and (O is None or res(O, undated) == r_set),
       "an undated licence: the same answer with K2 empty, K2 set and before K2")

    print("a licence signed with K2")
    c2 = make(K2)
    k2(PUB2)
    r = res(L, c2)
    ok(r[0] == "ok" and json.loads(r[1])["id"] == pid(c2), "it verifies once K2 is set")
    k2("")
    ok(res(L, c2) == ("no", L._NOT_GENUINE), "K2 empty: refused - the signature is not genuine (an empty K2 accepts nothing extra)")
    if O is not None:
        ok(res(O, c2) == ("no", O._NOT_GENUINE) and res(O, c1)[0] == "ok",
           "the file from before K2 refuses it (and takes the current key's licence): a copy that never updated cannot use K2")
        O.PUBLIC_KEY2_B64 = PUB2
        ok(res(O, c2) == ("no", O._NOT_GENUINE), "... also when somebody adds the constant to the old file")
        del O.PUBLIC_KEY2_B64
    L.PUBLIC_KEY_B64 = PUB2
    k2(PUB1)
    ok(res(L, c1)[0] == "ok" and res(L, c2)[0] == "ok", "either key in either place: both verify")
    L.PUBLIC_KEY_B64 = PUB1
    k2("")

    print("an empty, half-pasted or broken K2 adds nothing (and never breaks a check)")
    halves = {"empty": "", "a space": " ", "None": None, "a number": 0, "bytes": PUB2.encode(), "a list": [PUB2],
              "a space after it": PUB2 + " ", "a space before it": " " + PUB2, "a line end after it": PUB2 + "\n",
              "a CRLF after it": PUB2 + "\r\n", "its last letter missing": PUB2[:-1], "one letter too many": PUB2 + "A",
              "with padding": PUB2 + "=", "in quotes": '"' + PUB2 + '"', "31 bytes": b64u(os.urandom(31)),
              "33 bytes": b64u(os.urandom(33)), "not base64": "!" * 43, "43 letters that are no key": "_" * 43,
              "the key twice": PUB2 + PUB2}
    for what, v in halves.items():
        k2(v)
        ok(res(L, c2) == ("no", L._NOT_GENUINE) and res(L, c1)[0] == "ok",
           f"K2 = {what}: a K2 licence is refused, the current key's licence verifies")
    k2("")

    print("refused as before: unknown keys, changed letters, mixed codes, malformed codes")
    b1, s1 = c1.split(".")
    b2, s2 = c2.split(".")
    gone, gone2 = make(K1, days=-1), make(K2, days=-1)
    for what, code, want in (
            ("a code signed with a key nobody knows", make(K3), L._NOT_GENUINE),
            ("one licence's body with another one's signature (current key)", b1 + "." + c1b.split(".")[1], L._NOT_GENUINE),
            ("a current-key body with a K2 licence's signature", b1 + "." + s2, L._NOT_GENUINE),
            ("a K2 body with a current-key licence's signature", b2 + "." + s1, L._NOT_GENUINE),
            ("one letter changed in the signature (current key)", flip(c1, len(c1) - 3), L._NOT_GENUINE),
            ("one letter changed in the signature (K2)", flip(c2, len(c2) - 3), L._NOT_GENUINE),
            ("one letter changed in the body (current key)", flip(c1, 40), None),
            ("one letter changed in the body (K2)", flip(c2, 40), None),
            ("the code without its last 10 letters", c1[:-10], L._NOT_GENUINE),
            ("a signature of 64 zero bytes", b1 + "." + b64u(b"\x00" * 64), L._NOT_GENUINE),
            ("the 'identity' signature nobody signed", b1 + "." + b64u(b"\x01" + b"\x00" * 63), L._NOT_GENUINE),
            ("an empty signature", b1 + ".", None),
            ("a signature that is not base64", b1 + ".A", None),
            ("no '.' (the body alone)", b1, L._DAMAGED),
            ("two '.'", c1 + ".AAAA", L._DAMAGED),
            ("a body that is not JSON", b64u(b"not json") + "." + s1, L._DAMAGED),
            ("a body that is not base64", "e!J" + "." + s1, L._DAMAGED),
            ("plain words", "hello, here is my licence", L._DAMAGED),
            ("an empty text", "", L._DAMAGED),
            ("an expired licence (current key)", gone, "the licence expired on"),
            ("a licence for another product (current key)", make(K1, product="another-tool"), "this licence is for another product")):
        ok(same(code, want), f"{what}: refused, the same words with K2 empty and K2 set" + ("" if O is None else " and before K2"))
    k2(PUB2)
    taken = []
    for code in (c1, c2):
        for i in range(len(code)):
            if code[i] == ".":
                continue
            try:
                L._licence_in(flip(code, i))
                taken.append(i)
            except L.LicenseError:
                pass
    ok(not taken, f"K2 set, one letter changed at each place of a current-key and of a K2 code: never accepted ({len(taken)} accepted)")
    twins = [c2[:-1] + ch for ch in "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789-_" if ch != c2[-1]]
    taken = []
    for t in twins:
        try:
            L._licence_in(t)
            taken.append(t)
        except L.LicenseError:
            pass
    ok(not taken, "a K2 code's last signature letter changed: never installed - only the code as it was issued")

    print("a genuine K2 code's own words: expired, revoked, another product (K2 set) - and 'not genuine' while K2 is empty")
    other2 = make(K2, product="another-tool")
    ok(res(L, gone2)[0] == "no" and "the licence expired on" in res(L, gone2)[1], "an expired K2 licence: expired")
    ok(res(L, other2) == ("no", "this licence is for another product"), "a K2 licence for another product")
    rv = make(K2)
    for line, what in ((pid(rv) + "  # refund", "its id"), (L.member_hash({"member": "jane@example.com"}), "the member")):
        open(L.REVOKED, "w", encoding="utf-8").write(line + "\n")
        k2(PUB2)
        r = res(L, rv)
        ok(r[0] == "no" and "this licence has been revoked" in r[1], f"a revoked K2 licence ({what} in revoked.txt): revoked")
        if what == "the member":
            ok(same(c1, "this licence has been revoked"), "a revoked member's current-key licence: revoked, the same words everywhere")
        os.remove(L.REVOKED)
    k2("")
    ok(all(res(L, c) == ("no", L._NOT_GENUINE) for c in (gone2, other2, rv)), "K2 empty: all three are just 'not genuine'")

    print("install: a pasted K2 code")
    k2(PUB2)
    for text, what in ((c2, "the clean code"), ("YTA-LICENSE: " + wrap(c2, 64, "\r\n"), "the YTA-LICENSE line cut over lines (CRLF)")):
        fresh()
        rc, out = cli("install", text)
        ok(rc == 0 and out.startswith("LICENSE OK") and exactly(L.KEY_FILE, c2) and exactly(L.ROOT_FILE, c2),
           f"K2 set, {what}: LICENSE OK, the key + root files hold exactly the clean code (exit {rc})")
    kf = os.path.join(TMP, "my licence folder")
    os.makedirs(kf)
    kf = os.path.join(kf, "yta-license (1).key")
    open(kf, "wb").write(b"\xef\xbb\xbf" + c2.encode() + b"\r\n")
    fresh()
    rc, out = cli("install", kf)
    ok(rc == 0 and exactly(L.KEY_FILE, c2), f"K2 set, a .key file with a BOM, CRLF and spaces in its path: installed (exit {rc})")
    old1, new2 = make(K1, days=10), make(K2, days=40)
    fresh()
    rc, out = cli("install", old1 + "\n" + new2)
    ok(rc == 0 and exactly(L.KEY_FILE, new2), "K2 set, a current-key and a later K2 licence in one paste: the later one")
    k2("")
    fresh()
    rc, out = cli("install", old1 + "\n" + new2)
    ok(rc == 0 and exactly(L.KEY_FILE, old1), "K2 empty, the same paste: the current-key licence installs (the K2 one never blocks it)")
    fresh(key="the key before\n", root="the root before\n")
    rc, out = cli("install", c2)
    ok(rc == 1 and out.startswith("LICENSE INVALID - ") and L._NOT_GENUINE in out and read(L.KEY_FILE) == "the key before\n"
       and read(L.ROOT_FILE) == "the root before\n", f"K2 empty, a K2 code: LICENSE INVALID - not genuine, the files left as they were (exit {rc})")

    print("renew: a K2 renewal that ships with an update")
    base, later = make(K1, days=10), make(K2, days=40)
    fresh(key=base + "\n", root=base + "\n")
    ship(base, later)
    p = L.renew()
    ok(p is None and exactly(L.KEY_FILE, base) and L.check()["id"] == pid(base),
       "K2 empty: the K2 renewal is left alone, the member's current licence stays and still verifies")
    k2(PUB2)
    p = L.renew()
    ok(bool(p) and p.get("id") == pid(later) and exactly(L.KEY_FILE, later) and exactly(L.ROOT_FILE, base) and L.check()["id"] == pid(later),
       "K2 set: the K2 renewal installs over the current-key licence, the root line stays")
    ok(L.renew() is None and exactly(L.KEY_FILE, later), "a second renew: nothing newer, the K2 licence stays")
    later2 = make(K2, days=45)
    fresh(key=gone + "\n", root=gone + "\n")
    ship(gone, later2)
    rc, out = cli("renew")
    ok(rc == 0 and "LICENSE OK" in out and exactly(L.KEY_FILE, later2),
       f"K2 set, an EXPIRED current-key licence + a K2 renewal (the pull came first): `renew` installs it - LICENSE OK (exit {rc})")
    k2("")
    fresh(key=gone + "\n", root=gone + "\n")
    ship(gone, later2)
    rc, out = cli("renew")
    ok(rc == 1 and "the licence expired on" in out and "git pull" in out and exactly(L.KEY_FILE, gone),
       f"K2 empty, the same: still 'expired - first update the tool', the key file untouched (exit {rc})")
    k2(PUB2)
    root2, next2, next1 = make(K2, days=5), make(K2, days=36), make(K1, days=20)
    fresh(key=root2 + "\n", root=root2 + "\n")
    ship(root2, next2)
    p = L.renew()
    ok(bool(p) and p.get("id") == pid(next2) and exactly(L.KEY_FILE, next2), "a K2 licence's own K2 renewal (a member who joined after the switch)")
    fresh(key=base + "\n", root=base + "\n")
    ship(base, next1)
    p = L.renew()
    ok(bool(p) and p.get("id") == pid(next1) and exactly(L.KEY_FILE, next1), "K2 set: a current-key renewal installs as before")
    k2("")
    if O is not None:
        fresh()
        ship(base, later)
        for f in (O.KEY_FILE, O.ROOT_FILE):
            open(f, "w", encoding="utf-8").write(base + "\n")
        p = O.renew()
        ok(p is None and exactly(O.KEY_FILE, base) and O.check(O.KEY_FILE)["id"] == pid(base),
           "the file from before K2: the K2 renewal is skipped - it keeps its licence until its own end date (no stop by surprise)")
        os.remove(os.path.join(L.RENEWALS, L.renewal_name(base)))
        ship(base, next1)
        p = O.renew()
        ok(bool(p) and p.get("id") == pid(next1), "... and a current-key renewal still installs on it")

    print("nothing reached out, nothing of this PC was touched")
    ok(not NET and not REFUSED, f"no network, no check-in, no real update rule ({NET + REFUSED or 'none'})")
    ok(DEV and GATE and set(GATE) == {"check"}, f"install still runs the device check + the update rule after it (stand-ins: {len(DEV)} / {len(GATE)})")
    ok([sha(p) for p in REAL] == REAL_SHA, "this PC's own licence, root and check-in files are byte for byte as they were")
finally:
    for _k, _v in SAVE.items():
        setattr(L, _k, _v)
    urllib.request.urlopen, socket.create_connection = _saved_net
    sys.modules.pop("yta_license_before_p0", None)
    shutil.rmtree(TMP, ignore_errors=True)

print("\nALL OK (%d checks)" % N["ok"] if not N["bad"] else f"\n{N['ok']} ok, {N['bad']} failed")
sys.exit(1 if N["bad"] else 0)
