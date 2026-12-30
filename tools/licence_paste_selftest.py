"""Licence paste (2026-11-23): a new member pasted the licence from the welcome email and got "LICENSE INVALID - the licence
signature is not genuine" again and again. The licence was genuine; the email / a phone copy had cut the long code with a line
break, and `yta_license.py install` took only the piece before it. install now finds the code inside ANY pasted text or file
(yta_license._codes_in / _licence_in): line breaks (LF, CRLF), spaces, tabs, no-break spaces, zero-width characters, soft hyphens,
direction marks, quoted-printable soft breaks, the whole welcome email, a .key file with a BOM. Nothing is ever "repaired": only
the exact signed code passes, and KEY_FILE / ROOT_FILE get the clean code. setup.ps1 / setup.sh give install the whole text too,
and stop at once on a text with no code (2026-11-23 judge: a payload start + a whole signature, not words glued by the gaps).

Its own licences only: signed with a throwaway Ed25519 key made here (yta_license.PUBLIC_KEY_B64 swapped while it runs), temp
KEY_FILE / ROOT_FILE / RENEWALS / REVOKED - never this PC's licence, device, check-in or update; no network; no email (stand-ins
for the owner's Mailer and smtplib refuse and count - checked at the end); no licence code is ever printed.

  .venv\\Scripts\\python.exe tools\\licence_paste_selftest.py [--sender <send_licenses.py>]   -> "ALL OK (N checks)" or every failed check
  (--sender: the owner's email tool to take the real email layout from; default tools/send_licenses.py when it is on this PC)
"""
import ast, base64, contextlib, datetime as dt, email.message, email.policy, io, json, os, re, shutil, smtplib, socket, subprocess
import sys, tempfile, types, urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
N = {"ok": 0, "bad": 0}
SENDER = sys.argv[sys.argv.index("--sender") + 1] if "--sender" in sys.argv[1:-1] else os.path.join(ROOT, "tools", "send_licenses.py")


def ok(cond, what):
    N["ok" if cond else "bad"] += 1
    print(("  ok   " if cond else "  FAIL ") + what)


# ---------------------------------------------------------------- no email, no network: stand-ins that refuse and count
SENT, NET = [], []


def _refuse(log, name):
    def f(*a, **k):
        log.append(name)
        raise OSError(f"selftest: no {name} here")
    return f


class _Mailer:                                            # the owner's tools/mailer.py Mailer: never a real one in this test
    def __init__(self, *a, **k):
        SENT.append("Mailer()")
        raise OSError("selftest: no email")

    def send(self, *a, **k):
        SENT.append("Mailer.send")
        raise OSError("selftest: no email")


_saved_mods = {k: sys.modules.get(k) for k in ("mailer",)}
_saved_net = (smtplib.SMTP, smtplib.SMTP_SSL, urllib.request.urlopen, socket.create_connection)
sys.modules["mailer"] = types.SimpleNamespace(Mailer=_Mailer, AllLimited=OSError)
smtplib.SMTP, smtplib.SMTP_SSL = _refuse(SENT, "smtplib.SMTP"), _refuse(SENT, "smtplib.SMTP_SSL")
urllib.request.urlopen, socket.create_connection = _refuse(NET, "urlopen"), _refuse(NET, "socket")

import yta_license as L                                   # noqa: E402  (imported only: its require() never runs here)
from cryptography.hazmat.primitives import serialization  # noqa: E402
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey  # noqa: E402
from cryptography.hazmat.primitives.ciphers.aead import AESGCM  # noqa: E402


def b64u(b):
    return base64.urlsafe_b64encode(b).decode().rstrip("=")


KEY, OTHER = Ed25519PrivateKey.generate(), Ed25519PrivateKey.generate()          # throwaway keys: this run only
PUB = b64u(KEY.public_key().public_bytes(serialization.Encoding.Raw, serialization.PublicFormat.Raw))
TODAY = dt.date.today()
_n = [0]


def make(key=None, days=32, **over):
    """a licence the way the owner's tools/issue_license.py writes one (compact JSON, base64url without padding), signed here"""
    _n[0] += 1
    p = {"product": "auto-broll-studio", "id": f"paste{_n[0]:07d}", "name": "Jane Test", "member": "jane@example.com",
         "github": "janetest", "issued": TODAY.isoformat(), "expires": (TODAY + dt.timedelta(days=days)).isoformat(),
         "terms": "Griovo Community License v1.0 - personal use by this member only. (c) Papa Tahibou TALL"}
    p.update(over)
    body = b64u(json.dumps(p, separators=(",", ":")).encode())
    return body + "." + b64u((key or KEY).sign(body.encode()))


NAMES = ("PUBLIC_KEY_B64", "KEY_FILE", "ROOT_FILE", "RENEWALS", "REVOKED", "DEVICES", "DEVICE_STATE", "MACHINE_CACHE", "check",
         "device_check", "device_gate", "checkin", "_checkin_later", "_gate_safe", "update_gate", "_login")
SAVE = {k: getattr(L, k) for k in NAMES}
TMP = tempfile.mkdtemp(prefix="licpaste_selftest_")
DEV, GATE, REFUSED = [], [], []


def _never(name):
    def f(*a, **k):
        REFUSED.append(name)
        raise RuntimeError(f"selftest: {name} must not run here")
    return f


def gate(p, **kw):                                        # the update rule's stand-in (main's gate=): never a real update
    GATE.append(kw.get("by"))
    return {"state": "ok"}


L.PUBLIC_KEY_B64 = PUB
L.KEY_FILE, L.ROOT_FILE = os.path.join(TMP, "yta-license.key"), os.path.join(TMP, "yta-license.root")
L.RENEWALS, L.REVOKED = os.path.join(TMP, "renewals"), os.path.join(TMP, "revoked.txt")
L.DEVICES, L.DEVICE_STATE, L.MACHINE_CACHE = (os.path.join(TMP, n) for n in ("devices.json", "state.json", "machine.json"))
L.check = lambda path=None: SAVE["check"](path or L.KEY_FILE)    # (check()'s own default is the real yta-license.key)
L.device_check = lambda p, **k: DEV.append(p.get("id"))
for _name in ("device_gate", "checkin", "_checkin_later", "_gate_safe", "update_gate", "_login"):
    setattr(L, _name, _never(_name))
os.makedirs(L.RENEWALS)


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
    """the file holds the code and one line end (install writes it in text mode: CRLF on Windows), nothing else"""
    return os.path.exists(f) and open(f, "rb").read() in ((code + "\n").encode(), (code + "\r\n").encode())


def cli(*args):
    """yta_license.py install <args> in this process -> (exit code, output); a crash = exit 99"""
    out = io.StringIO()
    try:
        with contextlib.redirect_stdout(out):
            rc = L.main(["install", *args], gate=gate)
    except Exception as e:                                # noqa: BLE001
        return 99, f"CRASH {type(e).__name__}: {e}"
    return rc, out.getvalue()


def installs(args, code, what):
    """install <args> must pass with exactly `code`: LICENSE OK, KEY_FILE = the clean code, ROOT_FILE = the clean code"""
    fresh()
    rc, out = cli(*([args] if isinstance(args, str) else args))
    k, r = exactly(L.KEY_FILE, code), exactly(L.ROOT_FILE, code)
    good = rc == 0 and out.startswith("LICENSE OK") and k and r
    ok(good, f"{what}: LICENSE OK, the key + root files hold exactly the clean code"
             + ("" if good else f" (exit {rc}, {out.strip()[:120]!r}, key file {'clean' if k else 'NOT clean'}, "
                                f"root file {'clean' if r else 'NOT clean'})"))
    return good


def refused(args, what, has, cut):
    """install <args> must fail: LICENSE INVALID with `has` in its line, the cut line or not, the files left as they were"""
    fresh(key="the key before\n", root="the root before\n")
    rc, out = cli(*([args] if isinstance(args, str) else args))
    line = out.strip()
    good = (rc == 1 and line.startswith("LICENSE INVALID - ") and has in line and (L._CUT in line) == cut
            and (not cut or line.startswith("LICENSE INVALID - " + L._CUT))      # (the way out first, the reason after it)
            and read(L.KEY_FILE) == "the key before\n" and read(L.ROOT_FILE) == "the root before\n")
    ok(good, f"{what}: LICENSE INVALID ({line[18:150] if line.startswith('LICENSE INVALID') else line[:150]!r})"
             + ("" if good else f" - exit {rc}, wanted {has!r}, cut line {'wanted' if cut else 'not wanted'}"))


def wrap(s, width, nl="\n"):
    return nl.join(s[i:i + width] for i in range(0, len(s), width))


def mail_wrap(text, width=76, nl="\n"):
    """a mail client / a phone that breaks every line longer than `width` (also inside the long code)"""
    return nl.join(wrap(line, width, nl) if len(line) > width else line for line in text.split("\n"))


def subseq(c, text):
    """c is made of text's own characters, in their order (nothing added, nothing changed)"""
    it = iter(text)
    return all(ch in it for ch in c)


CODE = make()
BODY, SIG = CODE.split(".")
NBSP, SHY, ZW = chr(0xA0), chr(0xAD), {"U+200B": chr(0x200B), "U+200C": chr(0x200C), "U+200D": chr(0x200D),
                                       "U+FEFF": chr(0xFEFF), "U+2060": chr(0x2060)}
TEXTS = []                                                # every pasted text of this test: _codes_in's properties at the end


def paste(text):
    TEXTS.append(text)
    return text


def welcome(code, width=None, nl="\n"):
    """a welcome email the way members get it (the owner's sender's layout, shortened): the greeting, GETTING STARTED, the block
    for Claude (the setup prompt, with its quotes, backticks, <id>, %USERPROFILE% and "->") and the licence line"""
    text = ("Hi Jane,\n\nYour personal licence for Auto B-Roll Studio (Griovo) is below. Keep it private: it's tied to your "
            "name, and a shared licence gets revoked.\n\nGETTING STARTED (Mac or Windows, about 15 minutes):\n"
            "1. Create a free GitHub account at github.com/signup.   Video: https://youtu.be/HCqIdfNfjWk\n"
            "3. Within a few hours GitHub emails you an invitation to the tool: click View invitation -> Accept invitation.\n"
            "4. Then copy the WHOLE block below marked \"WHAT TO SEND TO CLAUDE\" (from \"Set up Auto B-Roll Studio\" down to your "
            "YTA-LICENSE line) and paste it into Claude as your first message.\n\n"
            "========== WHAT TO SEND TO CLAUDE - COPY FROM HERE ==========\n"
            "Set up Auto B-Roll Studio for me. Do every step yourself and tell me in plain words what you are doing.\n"
            "0. Create a new empty folder \"AutoBRoll\" in my Documents folder (Windows: %USERPROFILE%/Documents/AutoBRoll, Mac: "
            "~/Documents/AutoBRoll) and do everything below inside it.\n"
            "1. Git + GitHub CLI: run `git --version` and `gh --version` and install what is missing. Start each later PowerShell "
            "command with `$env:Path = [Environment]::GetEnvironmentVariable('Path','Machine');`.\n"
            "4. Accept my invitation: `gh api -X PATCH user/repository_invitations/<id>`.\n"
            "6. Run the setup: Windows `powershell -ExecutionPolicy Bypass -File setup.ps1 -License \"<the licence line below>\"`, "
            "Mac `bash setup.sh --license \"<the licence line below>\"`.\n"
            "8. Put my key after GEMINI_API_KEY= (in place of your_gemini_api_key_here) and save it myself.\n\n"
            "My licence:\nYTA-LICENSE: " + code + "\n========== COPY TO HERE ==========\n\n"
            "Already set up? Just tell Claude: update Problem with the licence? Reply and ask for your yta-license.key file.\n\n"
            "Reminder: the tool is licensed for your own personal use as a Griovo member only.\n\nPapa Tahibou TALL")
    return mail_wrap(text, width, nl) if width else text.replace("\n", nl)


def owner_bodies():
    """the owner's own email bodies (tools/send_licenses.py: only on Papa Tahibou TALL's PC, git-ignored) - its SETUP_PROMPT, KEY_NOTE (the
    attachment's note, since the 2026-11-23 mail patch - body() uses it) and body() taken out with ast and run alone, never its
    imports, its main() or its Mailer; None where it is not on this PC"""
    p = SENDER
    if not os.path.exists(p):
        return None
    tree = ast.parse(open(p, encoding="utf-8").read(), p)
    texts = ("SETUP_PROMPT", "KEY_NOTE")
    keep = [n for n in tree.body if (isinstance(n, ast.Assign) and any(isinstance(t, ast.Name) and t.id in texts
                                                                         for t in n.targets))
            or (isinstance(n, ast.FunctionDef) and n.name == "body")]
    got = [t.id for n in keep if isinstance(n, ast.Assign) for t in n.targets if isinstance(t, ast.Name)]
    if got.count("SETUP_PROMPT") != 1 or got.count("KEY_NOTE") > 1 or sum(isinstance(n, ast.FunctionDef) for n in keep) != 1:
        return {}

    def one(argv):
        ns = {"sys": types.SimpleNamespace(argv=argv)}
        exec(compile(ast.Module(body=keep, type_ignores=[]), p, "exec"), ns)       # noqa: S102 - the owner's own two blocks
        return ns["body"]
    return {"welcome": one(["send_licenses.py", "--welcome"]), "plain": one(["send_licenses.py"])}


try:
    print("the clean code, the YTA-LICENSE: line")
    ok(BODY.startswith("eyJ") and len(SIG) == L.SIG_LEN == 86, "a licence = base64url(JSON) starting eyJ + '.' + an 86-letter signature")
    installs(paste(CODE), CODE, "the clean code")
    installs(paste("YTA-LICENSE: " + CODE), CODE, "YTA-LICENSE: <code>")
    installs(paste("yta-license:" + CODE + "\n"), CODE, "yta-license:<code> (lower case, no space)")
    installs(paste("  \"YTA-LICENSE: " + CODE + "\"  "), CODE, "the line in quotes, with spaces around")

    print("wrapped: line breaks inside the body AND inside the signature")
    for width in (64, 76):
        for nl, nln in (("\n", "LF"), ("\r\n", "CRLF")):
            w = wrap(CODE, width, nl)
            b, s = w.split(".")
            ok(nl in b and nl in s, f"(wrapped at {width} with {nln}: a break inside the body and inside the signature)")
            installs(paste(w), CODE, f"the code wrapped at {width} ({nln})")
            installs(paste(wrap("YTA-LICENSE: " + CODE, width, nl)), CODE, f"the YTA-LICENSE line wrapped at {width} ({nln})")
    d = CODE.index(".")
    for t, what in ((CODE[:d] + "\n" + CODE[d:], "a break right before the '.'"),
                    (CODE[:d + 1] + "\r\n" + CODE[d + 1:], "a break right after the '.'"),
                    (CODE[:1] + "\n" + CODE[1:], "a break inside 'eyJ' (e|yJ)"),
                    (CODE[:2] + "\r\n" + CODE[2:], "a break inside 'eyJ' (ey|J)"),
                    (CODE[:-1] + "\n" + CODE[-1:], "a break before the signature's last letter"),
                    ("YTA-LICENSE:\n" + wrap(CODE, 20, "\n\n"), "a narrow phone screen: 20 letters a line, blank lines between")):
        installs(paste(t), CODE, what)

    print("spaces, tabs, no-break / zero-width characters, soft hyphens, quoted-printable soft breaks")
    gaps = {"a space": " ", "a tab": "\t", "a no-break space (U+00A0)": NBSP, "a soft hyphen (U+00AD)": SHY,
            "a quoted-printable '=' LF break": "=\n", "a quoted-printable '=' CRLF break": "=\r\n",
            "a mix (spaces, CRLF, tab, NBSP, zero-width)": "  \r\n\t" + NBSP + ZW["U+200B"]}
    gaps.update({f"a zero-width character ({k})": v for k, v in ZW.items()})
    gaps.update({f"a direction mark (U+{c:04X}: a right-to-left app's copy)": chr(c) for c in (0x200E, 0x200F, 0x061C, 0x202B, 0x2067)})
    for what, g in gaps.items():
        t = CODE[:37] + g + CODE[37:d - 5] + g + CODE[d - 5:d + 30] + g + CODE[d + 30:]
        installs(paste(t), CODE, f"{what} in the body and the signature")
    installs(paste(" ".join(CODE[i:i + 10] for i in range(0, len(CODE), 10))), CODE, "a phone copy: a space every 10 letters")
    installs(paste(SHY.join(CODE[i:i + 7] for i in range(0, len(CODE), 7))), CODE, "a soft hyphen every 7 letters")

    print("the whole welcome email")
    for width, nl, what in ((None, "\n", "as sent"), (76, "\n", "wrapped at 76 by the mail client"), (64, "\r\n", "wrapped at 64, CRLF"),
                            (40, "\n", "a phone's 40 columns")):
        t = paste(welcome(CODE, width, nl))
        ok(width is None or CODE not in t, f"(the email {what}: the code is cut in it)" if width else "(the email as sent)")
        installs(t, CODE, f"the welcome email, {what}")
    m = email.message.EmailMessage()
    m["To"], m["Subject"] = "jane@example.com", "Your Auto B-Roll Studio licence (Griovo)"
    m.set_content(welcome(CODE))
    raw = m.as_string()
    ok("quoted-printable" in raw and CODE not in raw and "=\n" in raw, "(the email's raw source: quoted-printable, the code cut by '=' line ends)")
    installs(paste(raw), CODE, "the email's raw source (quoted-printable '=' LF breaks)")
    raw = m.as_bytes(policy=email.policy.SMTP).decode("ascii")
    installs(paste(raw), CODE, "the email's raw source as sent (quoted-printable '=' CRLF breaks)")
    own = owner_bodies()
    if own is None:
        print("  (the owner's tools/send_licenses.py is not on this PC: its own layout is checked on Papa Tahibou TALL's PC)")
    elif not own:
        ok(False, "tools/send_licenses.py has a SETUP_PROMPT and a body() to check the real emails with")
    else:
        for kind, fn in own.items():
            t = fn("Jane", CODE)
            ok("YTA-LICENSE: " + CODE in t, f"(the owner's real {kind} email holds the YTA-LICENSE line)")
            installs(paste(t), CODE, f"the owner's real {kind} email, as sent")
            installs(paste(mail_wrap(t, 76)), CODE, f"the owner's real {kind} email, wrapped at 76")
            installs(paste(mail_wrap(t, 64, "\r\n")), CODE, f"the owner's real {kind} email, wrapped at 64 (CRLF)")

    print("files: a .key with a BOM + CRLF, the email saved as a file, a path with spaces")
    d1 = os.path.join(TMP, "my licence folder")
    os.makedirs(d1)
    kf = os.path.join(d1, "yta-license (1).key")
    open(kf, "wb").write(b"\xef\xbb\xbf" + CODE.encode() + b"\r\n")
    installs(kf, CODE, "a .key file with a BOM and CRLF")
    open(kf, "wb").write(b"\xef\xbb\xbf" + wrap(CODE, 64, "\r\n").encode() + b"\r\n")
    installs(kf, CODE, "a .key file with a BOM, the code cut at 64 (CRLF)")
    installs(kf.split(" "), CODE, "the path with spaces given unquoted (install <a> <b> <c>)")
    installs('"' + kf + '"', CODE, "the path in quotes")
    ef = os.path.join(d1, "licence email.txt")
    open(ef, "w", encoding="utf-8", newline="").write(welcome(CODE, 76, "\r\n"))
    installs(ef, CODE, "the welcome email saved as a .txt file (wrapped, CRLF)")

    print("two licences in one paste (an old and a new one): the later expiry")
    old, new = make(days=10), make(days=20)
    installs(paste(old + "\n" + new), new, "old line, then new line")
    installs(paste(new + "\n" + old), new, "new line, then old line")
    installs(paste(wrap(old, 64) + "\n\n" + wrap("YTA-LICENSE: " + new, 76)), new, "both cut over lines")
    installs(paste(welcome(new, 76) + "\n\n> On Monday Papa Tahibou TALL wrote:\n> YTA-LICENSE: " + old), new, "a reply that quotes the old one")
    same1, same2 = make(days=15), make(days=15)
    installs(paste(same1 + "\n" + same2), same1, "the same expiry: the first one")
    expired = make(days=-1)
    installs(paste(expired + "\n" + wrap(old, 70)), old, "an expired one + a valid one cut over lines: the valid one")
    friend = make(days=40, member="friend@example.com", name="A Friend")
    installs(paste(welcome(new) + "\n\nPS from a friend: try mine " + friend), new,
             "another member's LATER licence after the member's own: still the member's own (the first one's member)")
    installs(paste(wrap(welcome(new), 76) + "\n\n" + wrap(friend, 64)), new, "the same, both cut over lines")
    installs(paste("my friend's: " + friend + "\n\nmine:\n" + wrap("YTA-LICENSE: " + new, 64)), friend,
             "another member's licence first: the first one (what install always took)")

    print("never accepted: a cut code, one letter changed, another key, a mix of two licences")
    refused(paste(CODE[:-10]), "the code without its last 10 letters", L._NOT_GENUINE, True)
    refused(paste(CODE[:d - 30]), "only the start of the code (no '.')", L._DAMAGED, True)
    refused(paste(CODE[d - 60:]), "only the end of the code (its start missing)", "", True)
    refused(paste(wrap("YTA-LICENSE: " + CODE, 76).split("\n")[0]), "only the first line of the wrapped YTA-LICENSE line", "", True)
    refused(paste("YTA-LICENSE: " + CODE[:-20] + "\n\nTo activate it: open Claude in the tool's folder and paste this whole message"),
            "a cut code with the email's next lines after it", L._NOT_GENUINE, True)
    refused(paste(welcome(CODE[:-25], 76)), "the welcome email with a cut code", "", True)
    one = [i for i in range(len(CODE)) if CODE[i] != "."]
    taken = []
    for i in one:
        ch = "A" if CODE[i] != "A" else "B"
        try:
            L._licence_in(CODE[:i] + ch + CODE[i + 1:])
            taken.append(i)
        except L.LicenseError:
            pass
    ok(not taken, f"one letter changed, at each of the {len(one)} places: never accepted" + (f" - ACCEPTED at {taken[:8]}" if taken else ""))
    abc = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789-_"
    twins = [CODE[:-1] + c for c in abc if c != CODE[-1]]
    lenient, taken = 0, []
    for t in twins:
        try:
            L.verify(t)
            lenient += 1
        except L.LicenseError:
            pass
        try:
            L._licence_in(t)
            taken.append(t)
        except L.LicenseError:
            pass
    ok(not taken, f"the signature's last letter changed ({len(twins)} ways; {lenient} decode to the same 64 bytes): never "
                  "installed - only the code as it was issued")
    refused(paste(CODE[:40] + ("B" if CODE[40] != "B" else "C") + CODE[41:]), "one letter changed in the body", "", False)
    refused(paste(CODE[:-3] + ("x" if CODE[-3] != "x" else "y") + CODE[-2:]), "one letter changed in the signature",
            L._NOT_GENUINE, False)
    refused(paste(wrap(CODE[:-3] + ("x" if CODE[-3] != "x" else "y") + CODE[-2:], 64)), "one letter changed, the code cut over lines",
            L._NOT_GENUINE, True)
    forged = make(key=OTHER)
    refused(paste(forged), "a code signed by another key", L._NOT_GENUINE, False)
    refused(paste("YTA-LICENSE: " + wrap(forged, 76)), "a code signed by another key, cut over lines", L._NOT_GENUINE, True)
    other = make()
    refused(paste(BODY + "." + other.split(".")[1]), "one licence's body with another one's signature", L._NOT_GENUINE, False)
    refused(paste("hello, here is my licence"), "no code at all", L._DAMAGED, False)
    refused(paste(""), "an empty paste", L._DAMAGED, False)

    print("a genuine code's own words: expired, revoked, another product")
    refused(paste(expired), "an expired licence", "the licence expired on", False)
    refused(paste("YTA-LICENSE: " + wrap(expired, 76, "\r\n")), "an expired licence cut over lines", "the licence expired on", False)
    rv = make()
    rid = json.loads(L._b64d(rv.split(".")[0]))["id"]
    for line, what in ((rid + "  # refund", "its id"), (L.member_hash({"member": "jane@example.com"}), "the member")):
        for t in (rv, wrap(rv, 64)):
            fresh(key="the key before\n", root="the root before\n")
            open(L.REVOKED, "w", encoding="utf-8").write(line + "\n")
            rc, out = cli(paste(t))
            good = rc == 1 and "this licence has been revoked" in out and L._CUT not in out and read(L.KEY_FILE) == "the key before\n"
            ok(good, f"a revoked licence ({what} in revoked.txt){', cut over lines' if t != rv else ''}: its own words"
                     + ("" if good else f" ({out.strip()[:120]!r})"))
    refused(paste(make(product="another-tool")), "a licence for another product", "this licence is for another product", False)

    print("ROOT_FILE: the clean code (renewals are found by it)")
    fresh()
    cli(wrap(old, 64))
    cli("YTA-LICENSE: " + wrap(old, 76, "\r\n"))
    ok(exactly(L.ROOT_FILE, old), "the same licence installed twice (cut differently): one clean root line")
    cli(paste(welcome(new, 76)))
    ok(read(L.ROOT_FILE) == old + "\n" + new + "\n" and exactly(L.KEY_FILE, new), "a second licence: its clean root line added")
    fresh()
    base, later = make(days=10), make(days=40)
    nonce = os.urandom(12)
    open(os.path.join(L.RENEWALS, L.renewal_name(base)), "wb").write(nonce + AESGCM(L._h(base, "yta-renew")).encrypt(nonce, later.encode(), None))
    rc, out = cli(paste(welcome(base, 64, "\r\n")))
    ok(rc == 0 and exactly(L.KEY_FILE, later) and exactly(L.ROOT_FILE, base) and json.loads(L._b64d(later.split(".")[0]))["expires"] in out,
       "a cut code whose renewal ships with the update: the renewal is found by the clean root code and installed")

    print("_codes_in: the one-line search first, only the text's own letters")
    piece = CODE[:d - 50] + "\n" + CODE[d - 50:]
    for t, what in ((CODE, "a clean code"), ("YTA-LICENSE: " + piece, "a code cut 50 letters before its '.': the piece after the break")):
        first = next(L._codes_in(t), None)
        m0 = re.search(r"[A-Za-z0-9_-]{40,}\.[A-Za-z0-9_-]{40,}", t)
        ok(m0 is not None and first == m0.group(0), f"the exact old one-line match comes first ({what})")
    installs(paste("YTA-LICENSE: " + piece), CODE, "that cut code: the piece is tried first, the whole code installed")
    ok(re.search(r"[A-Za-z0-9_-]{40,}\.[A-Za-z0-9_-]{40,}", wrap("YTA-LICENSE: " + CODE, 76)) is None,
       "(wrapped at 76 the old search finds no code at all: it checked the text with its line breaks - 'not genuine')")
    bad_c = [i for i, t in enumerate(TEXTS) for c in L._codes_in(t)
             if not re.fullmatch(r"[A-Za-z0-9_-]+(?:\.[A-Za-z0-9_-]*)?", c) or not subseq(c, t)]
    ok(not bad_c, f"every code it finds in the {len(TEXTS)} pasted texts is made of their own letters, in their order (one '.' at most)")
    OLD = r"[A-Za-z0-9_-]{40,}\.[A-Za-z0-9_-]{40,}"                # the search install did before 2026-11-23
    same = [i for i, t in enumerate(TEXTS) if L._CODE.findall(t) != re.findall(OLD, t)]
    ok(not same, f"its one-line search finds exactly what the old one found, in all {len(TEXTS)} texts" + (f" - NOT in {same}" if same else ""))
    t = "e" * 3000 + " eyJ" * 400 + " " + wrap(CODE, 64)
    big = list(L._codes_in(t))
    ok(len(big) <= 258, f"a text full of 'eyJ' starts: at most 256 tries ({len(big)} codes)")
    installs("eyJ" + "A" * 300000 + "\n" + "B" * 200000 + ".x\n" + wrap("YTA-LICENSE: " + CODE, 76), CODE,
             "a file with 500,000-letter runs before the cut code (each try reads a bounded stretch)")

    print("setup.ps1 / setup.sh give install the whole text")
    ps = open(os.path.join(ROOT, "setup.ps1"), encoding="utf-8").read().replace("\r\n", "\n")
    sh = open(os.path.join(ROOT, "setup.sh"), encoding="utf-8").read().replace("\r\n", "\n")
    a = ps.index("$code = $null\n")
    PSB = ps[a:ps.index("\n}\n", a) + 3]
    a = sh.index('code=""\n')
    SHB = sh[a:sh.index("\nfi\n", a) + 4]
    ok("$Matches[0]" not in PSB and "install $code" in ps and "grep -oE" not in SHB and 'LIC=(install "$code"' in sh,
       "neither script keeps only the one-line match: install gets the text (or the file)")
    SIGRX = r"eyJ[A-Za-z0-9_-]{37,}\.[A-Za-z0-9_-]{86}"
    ok(("-cmatch '" + SIGRX + "'") in PSB and r"[\s\p{Cf}\xAD]" in PSB and ("grep -qE '" + SIGRX + "'") in SHB,
       "both early checks want a payload start + a whole 86-letter signature once the gaps are out (words glued by the gaps are "
       "no code), and setup.ps1 drops the soft hyphen itself (Windows PowerShell 5.1: not \\p{Cf})")
    DM = ("Hi Papa Tahibou TALL, the setup says LICENSE INVALID the licence signature is not genuine again and again. What should I do now "
          "because I really want to start making videos this week. Thanks a lot, Jane")
    NO_CODE = ((DM, "a member's message (no code: its words glue into long runs once the spaces are out)"),
               (welcome("(see the attached file)", 76), "the welcome email without its code"),
               ("YTA-LICENSE: " + CODE[:d + 30], "a code cut 30 letters after its '.'"))
    win = os.name == "nt"
    if win:
        r = subprocess.run(["powershell", "-NoProfile", "-NonInteractive", "-Command",
                            "$e=$null;[void][System.Management.Automation.Language.Parser]::ParseFile('%s',[ref]$null,[ref]$e);$e.Count"
                            % os.path.join(ROOT, "setup.ps1")], capture_output=True, text=True, timeout=120,
                           stdin=subprocess.DEVNULL, creationflags=0x08000000)
        ok(r.stdout.strip() == "0", "setup.ps1 parses")

        def run_ps(text):
            dd = tempfile.mkdtemp(dir=TMP)
            f = os.path.join(dd, "t.ps1")
            open(f, "w", encoding="utf-8-sig").write("$ErrorActionPreference = 'Stop'\n$License = $env:YTA_LICTEST\n"
                                                     "Set-Location -LiteralPath $env:YTA_LICDIR\n" + PSB +
                                                     "\n[IO.File]::WriteAllText((Join-Path $env:YTA_LICDIR 'code.out'), [string]$code)\n")
            r = subprocess.run(["powershell", "-NoProfile", "-NonInteractive", "-ExecutionPolicy", "Bypass", "-File", f],
                               env={**os.environ, "YTA_LICTEST": text, "YTA_LICDIR": dd}, capture_output=True, text=True,
                               timeout=120, stdin=subprocess.DEVNULL, creationflags=0x08000000)
            return r.returncode, read(os.path.join(dd, "code.out")), (r.stdout or "") + (r.stderr or "")

        for t, what in ((wrap("YTA-LICENSE: " + CODE, 76, "\r\n"), "the line cut over lines"),
                        (CODE[:30] + NBSP + CODE[30:d] + ZW["U+200B"] + CODE[d:], "a no-break + a zero-width space"),
                        (SHY.join(CODE[i:i + 7] for i in range(0, len(CODE), 7)), "a soft hyphen every 7 letters"),
                        (chr(0x200F) + "YTA-LICENSE: " + CODE[:40] + chr(0x200E) + CODE[40:], "direction marks"),
                        (welcome(CODE, 76, "\r\n"), "the whole welcome email (its < > \" ` $)")):
            rc, code, _ = run_ps(t)
            fresh()
            r2 = cli(code) if code else (1, "")
            ok(rc == 0 and code and r2[0] == 0 and exactly(L.KEY_FILE, CODE),
               f"setup.ps1, {what}: install gets the text and finds the code (exit {rc}, install exit {r2[0]})")
        rc, code, out = run_ps(kf)
        ok(rc == 0 and code and os.path.samefile(code, kf), f"setup.ps1, a .key path with spaces: install gets the file (exit {rc})")
        rc, code, out = run_ps("hello, no licence here <b> | x")
        ok(rc == 1 and "No licence found" in out and not code, f"setup.ps1, no licence in the text: it stops at once (exit {rc})")
        for t, what in NO_CODE:
            rc, code, out = run_ps(t)
            ok(rc == 1 and "No licence found" in out and not code, f"setup.ps1, {what}: it stops at once (exit {rc})")
    else:
        print("  (setup.ps1: Windows only)")

    def _bash():
        """Git Bash on Windows (never WSL's bash.exe), else bash"""
        if not win:
            return shutil.which("bash")
        c = [os.path.join(os.environ.get("ProgramFiles", "C:/Program Files"), "Git", "bin", "bash.exe")]
        g = shutil.which("git")
        if g:
            c.append(os.path.join(os.path.dirname(os.path.dirname(g)), "bin", "bash.exe"))
        return next((x for x in c if os.path.exists(x)), None)

    BASH = _bash()
    if BASH:
        posix = (lambda p: "/" + p[0].lower() + p[2:].replace(os.sep, "/") if win and p[1:2] == ":" else p)
        f = os.path.join(TMP, "setup_lf.sh")
        open(f, "w", encoding="utf-8", newline="\n").write(sh)
        ok(subprocess.run([BASH, "-n", posix(f)], capture_output=True).returncode == 0, "setup.sh parses")

        def run_sh(text):
            dd = tempfile.mkdtemp(dir=TMP)
            f = os.path.join(dd, "t.sh")
            open(f, "w", encoding="utf-8", newline="\n").write('set -e\nLICENSE_ARG="$YTA_LICTEST"\ncd "$YTA_LICDIR"\n' + SHB +
                                                               '\nprintf "%s" "$code" > code.out\n')
            r = subprocess.run([BASH, posix(f)], env={**os.environ, "YTA_LICTEST": text, "YTA_LICDIR": posix(dd)},
                               capture_output=True, timeout=120, stdin=subprocess.DEVNULL)
            out = os.path.join(dd, "code.out")
            return r.returncode, (open(out, "rb").read().decode("utf-8") if os.path.exists(out) else None), \
                (r.stdout + r.stderr).decode("utf-8", "replace")

        for t, what in ((wrap("YTA-LICENSE: " + CODE, 76, "\n"), "the line cut over lines"),
                        (CODE[:30] + NBSP + CODE[30:d] + ZW["U+FEFF"] + SHY + CODE[d:], "a no-break space, a BOM, a soft hyphen"),
                        (chr(0x200F) + "YTA-LICENSE: " + CODE[:40] + chr(0x200E) + CODE[40:], "direction marks"),
                        (welcome(CODE, 64, "\n"), "the whole welcome email")):
            rc, code, _ = run_sh(t)
            fresh()
            r2 = cli(code) if code else (1, "")
            ok(rc == 0 and code and r2[0] == 0 and exactly(L.KEY_FILE, CODE),
               f"setup.sh, {what}: install gets the text and finds the code (exit {rc}, install exit {r2[0]})")
        rc, code, out = run_sh(posix(kf))
        ok(rc == 0 and code == posix(kf), f"setup.sh, a .key path with spaces: install gets the file (exit {rc})")
        rc, code, out = run_sh("hello, no licence here")
        ok(rc == 1 and "No licence found" in out and not code, f"setup.sh, no licence in the text: it stops at once (exit {rc})")
        for t, what in NO_CODE:
            rc, code, out = run_sh(t)
            ok(rc == 1 and "No licence found" in out and not code, f"setup.sh, {what}: it stops at once (exit {rc})")
    else:
        print("  (setup.sh: no bash on this PC - Git for Windows brings one)")

    print("nothing reached out")
    ok(not SENT, f"no email: the Mailer / smtplib stand-ins were never called ({SENT or 'none'})")
    ok(not NET and not REFUSED, f"no network, no check-in, no real update rule ({NET + REFUSED or 'none'})")
    ok(DEV and GATE and set(GATE) == {"check"}, f"install still runs the device check + the update rule after it (stand-ins: {len(DEV)} / {len(GATE)})")
finally:
    for k, v in SAVE.items():
        setattr(L, k, v)
    smtplib.SMTP, smtplib.SMTP_SSL, urllib.request.urlopen, socket.create_connection = _saved_net
    for k, v in _saved_mods.items():
        if v is None:
            sys.modules.pop(k, None)
        else:
            sys.modules[k] = v
    shutil.rmtree(TMP, ignore_errors=True)

print("\nALL OK (%d checks)" % N["ok"] if not N["bad"] else f"\n{N['ok']} ok, {N['bad']} failed")
sys.exit(1 if N["bad"] else 0)
