"""The download libraries' order (studio/urlorder.py, V5.1 fix 2026-11-17) self-test - OFFLINE: nothing leaves this PC. Every case
is a FRESH interpreter (an import order is per process); its URLs are only parsed / prepared, and one case sends one GET to its
own little server on 127.0.0.1 (named "localhost": an IP address skips the host-name step that broke). Every child refuses any
connection / name lookup but this PC's own.

  .venv\\Scripts\\python.exe tools\\urlorder_selftest.py        -> "ALL OK (N checks)" or the failed checks (~20 s, ONE run)

THE BUG: yt-dlp's wrapper of urllib3.util.url._PERCENT_RE delegates with self.re.__getattribute__(item) - streamlink imported FIRST,
yt-dlp's networking SECOND = yt-dlp wraps streamlink's wrapper and _PERCENT_RE.sub raises AttributeError ("... no attribute 'sub'"):
every requests / urllib3 call of that process failed (urllib3 2.8.0 calls .sub for every host name label) until it restarted.

  0 static: urlorder loads nothing heavy at import; every streamlink import of studio/ + app/ sits in studio/livesrc.py behind its
    _streamlink() (urlorder.ensure() first); the page server, livewatch and livehunt start with urlorder.ensure(); What's new: one
    Fix entry at the head of the Fix block; the gta6-farm skill's line
  1 (d) the bug WITHOUT the fix: streamlink first, yt-dlp second -> parse_url / requests on a host name: "no attribute 'sub'"
  2 (a) the bad order on purpose -> check() False -> repair() -> parse_url + requests (+ streamlink's own session) prepare host
    names and %2f paths with the lower case kept, urllib3's own pattern object kept, one stderr line, a second repair() = nothing;
    a real GET through the repaired chain reaches the server with "%2f" as sent
  3 (b) prime() then streamlink (+ yt-dlp again) -> works with no repair: streamlink outside, yt-dlp inside
  4 (c) studio.livesrc / studio.livehunt first (ready, session, warm, the hook, the hunter's session), THEN import yt_dlp + its
    networking -> still works, no repair needed; the hunter's User-Agent = streamlink's DEFAULT
  5 stand-ins for both wrappers (any library versions): the bad order -> repaired through a 3-deep chain; our wrapper later wrapped
    by a __getattribute__ delegator (yt-dlp's way) still works; a chain that holds no pattern -> a new one; 8 threads at once -> one
    swap, all OK; another urllib3's pattern (other answers) -> never "repaired"; a check that keeps failing -> one swap + one
    line, never one per call; ensure() never raises"""
import os as _yo, sys as _ys; _ys.path.insert(0, _yo.path.dirname(_yo.path.dirname(_yo.path.abspath(__file__))))  # licence: also when run by path
from yta_license import require as _yta_require; _yta_require()
import ast, json, os, re, subprocess, sys, time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
N, FAILS = [0], []
NO_WINDOW = 0x08000000 if os.name == "nt" else 0

# every child: this repo first, no connection / name lookup but this PC's own, OUT printed as one "@@{json}" line at the end
PRE = r'''
import json, os, socket, sys
sys.path.insert(0, ROOT)
_L = ("127.0.0.1", "::1", "localhost", "", None)
NET = []
def _c(self, a, _r=socket.socket.connect):
    h = a[0] if isinstance(a, tuple) else a
    if h not in _L:
        NET.append(str(h)); raise OSError("urlorder_selftest: no network")
    return _r(self, a)
def _g(h, *a, _r=socket.getaddrinfo, **k):
    if h not in _L:
        NET.append(str(h)); raise socket.gaierror("urlorder_selftest: no network")
    return _r(h, *a, **k)
socket.socket.connect, socket.getaddrinfo = _c, _g
OUT = {}
def urls():
    """parse_url + requests' prepare on host names, %2f paths and queries -> {url: what came back | "ERR <type>: <words>"}"""
    from urllib3.util import url as U
    import requests
    got = {}
    for u in ("https://static-cdn.jtvnw.net/previews-ttv/live_user_a-320x180.jpg", "https://www.twitch.tv/a%2fb?q=%2f&r=%2F",
              "http://localhost:8/x%2fy%2Fz"):
        try:
            got["parse " + u] = str(U.parse_url(u))
        except Exception as e:
            got["parse " + u] = f"ERR {type(e).__name__}: {e}"
        try:
            got["prep " + u] = requests.Request("GET", u).prepare().url
        except Exception as e:
            got["prep " + u] = f"ERR {type(e).__name__}: {e}"
    return got
def done():
    print("@@" + json.dumps(dict(OUT, net=NET), default=str), flush=True)
'''.replace("ROOT", repr(ROOT))
WANT = {"parse https://static-cdn.jtvnw.net/previews-ttv/live_user_a-320x180.jpg": "https://static-cdn.jtvnw.net/previews-ttv/live_user_a-320x180.jpg",
        "prep https://static-cdn.jtvnw.net/previews-ttv/live_user_a-320x180.jpg": "https://static-cdn.jtvnw.net/previews-ttv/live_user_a-320x180.jpg",
        "parse https://www.twitch.tv/a%2fb?q=%2f&r=%2F": "https://www.twitch.tv/a%2fb?q=%2f&r=%2F",
        "prep https://www.twitch.tv/a%2fb?q=%2f&r=%2F": "https://www.twitch.tv/a%2fb?q=%2f&r=%2F",
        "parse http://localhost:8/x%2fy%2Fz": "http://localhost:8/x%2fy%2Fz", "prep http://localhost:8/x%2fy%2Fz": "http://localhost:8/x%2fy%2Fz"}


def ok(cond, what):
    N[0] += 1
    if cond:
        print(f"  ok   {what}", flush=True)
    else:
        FAILS.append(what)
        print(f"  FAIL {what}", flush=True)
    return bool(cond)


def section(t):
    print(f"\n== {t}", flush=True)


def child(code, timeout=120):
    """one fresh interpreter (no window) -> (its OUT dict | {}, stdout + stderr)"""
    env = dict(os.environ, PYTHONIOENCODING="utf-8")
    for k in ("YTA_LIVE_NO_STREAMLINK", "YTA_HUNT_CDN"):
        env.pop(k, None)
    try:
        r = subprocess.run([sys.executable, "-c", PRE + code + "\ndone()\n"], cwd=ROOT, capture_output=True, text=True,
                           encoding="utf-8", errors="replace", timeout=timeout, env=env, stdin=subprocess.DEVNULL,
                           creationflags=NO_WINDOW)
        out = (r.stdout or "") + (r.stderr or "")
    except subprocess.TimeoutExpired as e:
        return {}, f"TIMEOUT {e}"
    line = next((x for x in (r.stdout or "").splitlines()[::-1] if x.startswith("@@")), None)
    try:
        return (json.loads(line[2:]) if line else {}), out
    except ValueError:
        return {}, out


def tail(out, n=6):
    return " | ".join([x for x in out.splitlines() if x.strip() and not x.startswith("@@")][-n:])


# ============================================================================================ 0. static
def _main_blocks(rel):
    tree = ast.parse(open(os.path.join(ROOT, rel), encoding="utf-8").read())
    return [n for n in tree.body if isinstance(n, ast.If) and ast.unparse(n.test).replace("'", '"') == '__name__ == "__main__"']


def _sl_imports(node):
    """the streamlink imports inside a node -> [line]"""
    out = []
    for n in ast.walk(node):
        if isinstance(n, ast.Import) and any(a.name == "streamlink" or a.name.startswith("streamlink.") for a in n.names):
            out.append(n.lineno)
        elif isinstance(n, ast.ImportFrom) and (n.module or "").split(".")[0] == "streamlink" and not n.level:
            out.append(n.lineno)
    return out


def s0_static():
    section("0. static: nothing heavy at import, every streamlink import behind livesrc._streamlink(), the entry points, What's new, docs")
    o, out = child("import sys\nfrom studio import urlorder\n"
                   "OUT['heavy'] = [m for m in ('yt_dlp', 'streamlink', 'urllib3', 'requests') if m in sys.modules]")
    ok(o.get("heavy") == [], f"import studio.urlorder loads none of yt-dlp / streamlink / urllib3 / requests ({o.get('heavy')}) {tail(out) if not o else ''}")
    bad, files = [], []
    for base in ("studio", "app"):
        for dp, _, fns in os.walk(os.path.join(ROOT, base)):
            files += [os.path.join(dp, f) for f in fns if f.endswith(".py")]
    for p in files:
        rel = os.path.relpath(p, ROOT).replace("\\", "/")
        try:
            tree = ast.parse(open(p, encoding="utf-8").read())
        except (SyntaxError, UnicodeDecodeError):
            continue
        lines = _sl_imports(tree)
        if not lines:
            continue
        if rel != "studio/livesrc.py":
            bad.append(f"{rel}:{lines[0]} imports streamlink (only studio/livesrc.py may, behind _streamlink())")
            continue
        top = [n for n in tree.body if not isinstance(n, (ast.FunctionDef, ast.ClassDef))]
        bad += [f"{rel}:{ln} imports streamlink at module level" for t in top for ln in _sl_imports(t)]
        for fn in [n for n in ast.walk(tree) if isinstance(n, ast.FunctionDef)]:
            imps = _sl_imports(fn)
            if not imps or fn.name == "_streamlink":
                continue
            calls = [c.lineno for c in ast.walk(fn) if isinstance(c, ast.Call) and isinstance(c.func, ast.Name) and c.func.id == "_streamlink"]
            if not calls or min(calls) > min(imps):
                bad.append(f"{rel}:{min(imps)} {fn.name}() imports streamlink before calling _streamlink()")
    src = open(os.path.join(ROOT, "studio", "livesrc.py"), encoding="utf-8").read()
    ok(not bad and "urlorder.ensure()" in src.split("def _streamlink", 1)[-1].split("\ndef ", 1)[0],
       f"every streamlink import of studio/ + app/ ({len(files)} files) is in studio/livesrc.py, each function's behind its "
       f"_streamlink() (urlorder.ensure() first)" + (f" - {bad[:4]}" if bad else ""))
    miss = []
    for rel in ("app/server.py", "studio/livewatch.py", "studio/livehunt.py"):
        bs = _main_blocks(rel)
        txt = ast.unparse(bs[-1]) if bs else ""
        if not ("urlorder" in txt and ".ensure()" in txt):
            miss.append(rel)
    ok(not miss, "the page server, the watch / brain process (livewatch) and the hunter's console (livehunt) call urlorder.ensure() "
                 "at their start" + (f" - missing in {miss}" if miss else ""))
    srv = ast.unparse(_main_blocks("app/server.py")[-1])
    ok(srv.find(".ensure()") < srv.find("_handover(") and srv.find(".ensure()") < srv.find("serve_forever"),
       "the page server: ensure() before the restart's handover and before serving")
    wn = json.load(open(os.path.join(ROOT, "library", "whatsnew.json"), encoding="utf-8"))
    ids = [e.get("id") for e in wn]
    e = next((x for x in wn if x.get("id") == "2026-11-17-live-now-no-attribute-sub"), {})
    i = ids.index(e["id"]) if e else -1
    ff = next((j for j, x in enumerate(wn) if str(x.get("title", "")).startswith(("Fix:", "Fixes:"))), -1)
    tx = json.dumps(e, ensure_ascii=False)
    v5 = ids.index("2026-11-16-v5") if "2026-11-16-v5" in ids else -1
    ok(e and 0 <= ff <= i and all(str(x.get("title", "")).startswith(("Fix:", "Fixes:")) for x in wn[ff:i + 1]) and ff > 0
       and not str(wn[ff - 1].get("title", "")).startswith(("Fix:", "Fixes:")) and e["title"].startswith("Fix:") and len(e.get("items") or []) == 1
       and e.get("try") and "GTA 6 Farm" in tx and not any(w in tx for w in (".py", "studio.", "/api/", "--", "urllib3", "streamlink"))
       and v5 >= 0 and all(not str(x.get("title", "")).startswith(("Fix:", "Fixes:", "V5.1")) for x in wn[:v5]) and len(set(ids)) == len(ids),
       f"What's new: ONE Fix entry in the Fix block's head run (at {i}, the block at {ff}; the majors above it untouched), one item "
       f"in plain words")
    sk = open(os.path.join(ROOT, ".claude", "skills", "gta6-farm", "SKILL.md"), encoding="utf-8").read()
    part = sk.split("### Live now (the livestream hunter)", 1)[-1]
    ok("no attribute 'sub'" in part and "never \"nobody is live\"" in part, "the gta6-farm skill's Live now limits: a failed check "
                                                                             "says so, 'no attribute sub' = the clash (it repairs itself)")


# ============================================================================================ 1. (d) the bug without the fix
def s1_bug():
    section("1. (d) the bug WITHOUT the fix: streamlink first, yt-dlp's networking second")
    o, out = child("from importlib.metadata import version as V\n"
                   "OUT['v'] = [V('streamlink'), V('yt-dlp'), V('urllib3'), V('requests')]\n"
                   "import streamlink.session.http\nimport yt_dlp.networking._requests\n"
                   "OUT['urls'] = urls()\n"
                   "from urllib3.util import url as U\nOUT['chain'] = [type(U._PERCENT_RE).__name__, type(U._PERCENT_RE.re).__name__]")
    u = o.get("urls") or {}
    hosts = [k for k in u if "static-cdn" in k or "twitch.tv" in k or "localhost" in k]
    ok(o and hosts and all("no attribute 'sub'" in str(u[k]) for k in hosts),
       f"streamlink {(o.get('v') or ['?'])[0]} first + yt-dlp {(o.get('v') or ['?', '?'])[1]} second (urllib3 {(o.get('v') or ['?'] * 3)[2]}): "
       f"every host-name URL fails with \"no attribute 'sub'\" in parse_url AND requests' prepare ({len(hosts)} calls) - the bug this "
       f"fix is for" + ("" if o else f" {tail(out)}"))
    ok(o.get("chain") == ["Urllib3PercentREOverride", "Urllib3UtilUrlPercentReOverride"],
       f"...the stack: yt-dlp's wrapper OUTSIDE streamlink's ({o.get('chain')})")
    return bool(o and hosts and all("no attribute 'sub'" in str(u[k]) for k in hosts))


# ============================================================================================ 2. (a) the bad order -> repair
SERVE = r'''
import http.server, threading, urllib3.util.connection as UC
UC.HAS_IPV6 = False                                      # ("localhost" = 127.0.0.1: the server below listens there only)
SEEN = []
class H(http.server.BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass
    def do_GET(self):
        SEEN.append(self.path)
        self.send_response(200); self.send_header("Content-Length", "2"); self.end_headers(); self.wfile.write(b"ok")
srv = http.server.HTTPServer(("127.0.0.1", 0), H)
threading.Thread(target=srv.serve_forever, daemon=True).start()
'''


def s2_repair():
    section("2. (a) the bad order on purpose -> check() False -> repair() -> every host name, %2f kept, a real GET")
    o, out = child(SERVE + "from urllib3.util import url as U\norig = U._PERCENT_RE\n"
                   "import streamlink.session.http\nimport yt_dlp.networking._requests\n"
                   "from studio import urlorder as UO\n"
                   "OUT['before'] = UO.check()\nOUT['urls_before'] = urls()\n"
                   "OUT['repair'] = UO.repair()\nOUT['after'] = UO.check()\nOUT['urls'] = urls()\n"
                   "OUT['type'] = type(U._PERCENT_RE).__name__\nOUT['same_pattern'] = UO.inner(U._PERCENT_RE) is orig\n"
                   "up = lambda m: m.group(0).upper()\n"
                   "OUT['ops'] = [U._PERCENT_RE.sub(up, 'a%2fb'), list(U._PERCENT_RE.subn(up, 'a%2fb')), U._PERCENT_RE.findall('a%2fb%2F')]\n"
                   "import requests, streamlink\n"
                   "s = streamlink.Streamlink(plugins_lazy=True)\n"
                   "OUT['sl_prep'] = s.http.prepare_request(requests.Request('GET', 'https://usher.ttvnw.net/a%2fb?x=%2f')).url\n"
                   "rs = requests.Session()\nrs.trust_env = False\n"     # (never a proxy from this PC's settings)
                   "r = rs.get(f'http://localhost:{srv.server_address[1]}/live%2fpic.jpg?q=%2f', timeout=10)\n"
                   "OUT['get'] = [r.status_code, r.text, SEEN]\n"
                   "OUT['again'] = UO.repair()\nOUT['ensure'] = UO.ensure()\nOUT['state'] = UO.state()\nsrv.shutdown()")
    ub = o.get("urls_before") or {}
    ok(o.get("before") is False and ub and all("no attribute 'sub'" in str(v) for k, v in ub.items() if "localhost" in k or "twitch" in k),
       "the bad order: check() False and the URLs fail before the repair" + ("" if o else f" {tail(out)}"))
    ok(o.get("repair") is True and o.get("after") is True and o.get("type") == "PercentRe", f"repair() -> True, check() True, ONE "
       f"wrapper in place ({o.get('type')})")
    ok(o.get("urls") == WANT, "parse_url + requests' prepare on static-cdn.jtvnw.net, www.twitch.tv and localhost: every URL as "
                              "sent - \"%2f\" stays lower case, \"%2F\" stays upper case" + ("" if o.get("urls") == WANT else f" {o.get('urls')}"))
    ok(o.get("same_pattern") is True and o.get("ops") == ["a%2Fb", ["a%2fb", 1], ["%2f", "%2F"]],
       f"...around urllib3's OWN pattern object; sub = the real one, subn = the string unchanged + the count, findall ({o.get('ops')})")
    ok(o.get("sl_prep") == "https://usher.ttvnw.net/a%2fb?x=%2f", f"streamlink's own session prepares its requests again, lower "
                                                                 f"case kept ({o.get('sl_prep')})")
    ok(o.get("get") == [200, "ok", ["/live%2fpic.jpg?q=%2f"]], f"a real GET through the repaired chain (localhost): 200, the server "
                                                             f"got the path exactly as sent ({o.get('get')})")
    st = o.get("state") or {}
    ok(o.get("again") is False and o.get("ensure") is True and st.get("repairs") == 1 and "works" in str(st.get("last")),
       f"a second repair() = nothing to do; ensure() True; ONE repair in this process ({st})")
    lines = [x for x in out.splitlines() if x.startswith("[net]")]
    ok(len(lines) == 1 and "repaired" in lines[0] and "no attribute 'sub'" in lines[0], f"one plain line on stderr ({lines})")
    ok(o and not o.get("net"), f"no connection out of this PC ({o.get('net')})")


# ============================================================================================ 3. (b) prime() first
def s3_prime():
    section("3. (b) prime() then streamlink (+ yt-dlp again): the order that works, no repair")
    o, out = child("from studio import urlorder as UO\nimport sys\n"
                   "OUT['prime'] = [UO.prime(), 'yt_dlp.networking._requests' in sys.modules, 'streamlink' in sys.modules]\n"
                   "import streamlink, streamlink.session.http, streamlink.plugins.twitch\nimport yt_dlp, yt_dlp.networking._requests\n"
                   "from urllib3.util import url as U\n"
                   "OUT['chain'] = [type(U._PERCENT_RE).__name__, type(U._PERCENT_RE._re_percent_encoding).__name__]\n"
                   "OUT['check'] = UO.check()\nOUT['urls'] = urls()\nOUT['ensure'] = UO.ensure()\nOUT['prime2'] = UO.prime()\n"
                   "OUT['state'] = UO.state()")
    ok(o.get("prime") == [True, True, False], f"prime(): yt-dlp's networking loaded, streamlink not yet ({o.get('prime')})" + ("" if o else f" {tail(out)}"))
    ok(o.get("chain") == ["Urllib3UtilUrlPercentReOverride", "Urllib3PercentREOverride"], f"the stack: streamlink OUTSIDE, yt-dlp "
                                                                                         f"inside ({o.get('chain')})")
    ok(o.get("check") is True and o.get("urls") == WANT and o.get("ensure") is True and o.get("prime2") is True
       and (o.get("state") or {}).get("repairs") == 0, f"check() True, every URL as sent, ensure() True with NO repair "
                                                       f"({o.get('state')})")


# ============================================================================================ 4. (c) the studio's own import paths first
def s4_paths():
    section("4. (c) studio.livesrc / studio.livehunt first, THEN import yt_dlp + its networking: still works")
    o, out = child("import sys\nfrom studio import livesrc as S, livehunt as LH, urlorder as UO\n"
                   "OUT['plain'] = [m for m in ('yt_dlp', 'streamlink') if m in sys.modules]\n"
                   "OUT['ready'] = list(S.ready())\nOUT['primed'] = 'yt_dlp.networking._requests' in sys.modules\n"
                   "sess = S.warm(S.session(), 'twitch')\nS.hook_classes()\nhs = LH.http_session()\n"
                   "import streamlink.session.http_useragents as UA\nOUT['ua'] = [LH._ua(), UA.DEFAULT, hs.headers.get('User-Agent')]\n"
                   "import yt_dlp\nimport yt_dlp.networking._requests\n"
                   "OUT['check'] = UO.check()\nOUT['urls'] = urls()\nOUT['state'] = UO.state()\n"
                   "import requests\nOUT['sl_prep'] = sess.http.prepare_request(requests.Request('GET', 'https://www.twitch.tv/a%2fb')).url")
    ok(o.get("plain") == [] and o.get("ready") == [True, ""] and o.get("primed") is True,
       f"importing livesrc / livehunt loads neither library; livesrc.ready() loads yt-dlp's networking BEFORE streamlink "
       f"({o.get('plain')}, ready {o.get('ready')})" + ("" if o else f" {tail(out)}"))
    ua = o.get("ua") or ["", "?", ""]
    ok(ua[0] == ua[1] == ua[2] and "Firefox" in ua[0], f"the hunter's User-Agent (no streamlink import for it) = streamlink "
                                                       f"{'8.6.3'}'s DEFAULT, on its picture session ({ua[0]!r})")
    ok(o.get("check") is True and o.get("urls") == WANT and (o.get("state") or {}).get("repairs") == 0
       and o.get("sl_prep") == "https://www.twitch.tv/a%2fb", f"after the session, warm, the hook and the hunter's session, a later "
                                                             f"import yt_dlp breaks nothing - no repair needed ({o.get('state')})")
    ok(o and not o.get("net"), f"no connection out of this PC ({o.get('net')})")


# ============================================================================================ 5. stand-ins (any versions)
STANDINS = r'''
import re, threading
from studio import urlorder as UO
UO.prime()                                               # (yt-dlp's real patch first - the stand-ins go on top of it)
from urllib3.util import url as U
real = UO.inner(U._PERCENT_RE)

class YtLike:                                            # yt-dlp's way: __getattribute__ of the wrapped object
    def __init__(self, r):
        self.re = r
    def __getattr__(self, item):
        return self.re.__getattribute__(item)
    def subn(self, repl, string, *args, **kwargs):
        return string, self.re.subn(repl, string, *args, **kwargs)[1]

def sl_like():                                           # streamlink's way: the pattern of that moment as a CLASS attribute
    class SlLike:
        _re_percent_encoding = U._PERCENT_RE
        def __getattr__(self, item):
            return getattr(self._re_percent_encoding, item)
        def subn(self, repl, string, count=None):
            return string, len(self._re_percent_encoding.findall(string))
    return SlLike()

def bad():
    U._PERCENT_RE = YtLike(sl_like())                    # streamlink first, yt-dlp second
before = []
bad()
before.append(UO.check())
OUT['repair'] = UO.repair()
OUT['deep'] = UO.inner(U._PERCENT_RE) is real
OUT['after'] = [UO.check(), type(U._PERCENT_RE).__name__]
U._PERCENT_RE = YtLike(U._PERCENT_RE)                    # our wrapper wrapped later the yt-dlp way: its methods are real methods
OUT['wrapped_ours'] = [UO.check(), UO.repair()]

class Opaque:                                            # a wrapper that holds no pattern anybody can find
    def __getattribute__(self, item):
        if item == "subn":
            return lambda repl, s, *a, **k: (s, 0)
        raise AttributeError(item)
U._PERCENT_RE = YtLike(Opaque())
before.append(UO.check())
OUT['opaque'] = [UO.repair(), UO.check(), UO.state()['last']]

bad()
before.append(UO.check())
n0 = UO.state()['repairs']
bar, res = threading.Barrier(8), []
def go():
    bar.wait()
    res.append(UO.ensure())
ths = [threading.Thread(target=go) for _ in range(8)]
[t.start() for t in ths]
[t.join(30) for t in ths]
OUT['threads'] = [res, UO.state()['repairs'] - n0, UO.check()]
OUT['before'] = before
OUT['urls'] = urls()
alt = re.compile(r"%[0-9]{2}")                           # a pattern that answers SAMPLE unlike today's urllib3 (another version)
n1 = UO.state()['repairs']
U._PERCENT_RE = alt
OUT['alt'] = [UO.check(), UO.ensure(), U._PERCENT_RE is alt]
U._PERCENT_RE = YtLike(alt)
OUT['alt'] += [UO.check(), UO.ensure(), UO.inner(U._PERCENT_RE) is alt, UO.state()['repairs'] - n1]
U._PERCENT_RE = YtLike(YtLike(real))                     # the bad order + a check that keeps failing (whatever the reason)
orig_check = UO.check
UO.check = lambda: False
try:
    OUT['stuck'] = [[UO.ensure() for _ in range(4)], UO.repair(), UO.state()['repairs'] - n1, type(U._PERCENT_RE).__name__]
finally:
    UO.check = orig_check
OUT['stuck'].append(UO.check())
import builtins
orig_imp, orig_check = builtins.__import__, UO.check
def boom(name, *a, **k):                                 # a yt-dlp that explodes on import (not an ImportError)
    if name.startswith("yt_dlp"):
        raise RuntimeError("a yt-dlp that explodes")
    return orig_imp(name, *a, **k)
UO._ST["primed"] = None
builtins.__import__ = boom
try:
    OUT['broken_ytdlp'] = [UO.prime(), UO.state()['primed'], UO.check()]
finally:
    builtins.__import__ = orig_imp
UO.check = lambda: 1 / 0                                 # (a check that raises: ensure() still answers)
try:
    OUT['never_raises'] = UO.ensure()
except Exception as e:
    OUT['never_raises'] = f"raised {type(e).__name__}"
finally:
    UO.check = orig_check
'''


def s5_standins():
    section("5. stand-ins for both wrappers (any library versions): repair through a deep chain, our wrapper wrapped, no pattern, threads")
    o, out = child(STANDINS)
    ok(o.get("before") == [False, False, False], f"the stand-in bad order (yt-dlp's way around streamlink's way) breaks check() "
                                                 f"every time it is set ({o.get('before')})" + ("" if o else f" {tail(out)}"))
    ok(o.get("repair") is True and o.get("deep") is True and o.get("after") == [True, "PercentRe"],
       "repair() walks yt-dlp-like -> streamlink-like (class attribute) -> yt-dlp's real wrapper -> urllib3's own pattern")
    ok(o.get("wrapped_ours") == [True, False], "our wrapper wrapped later by a __getattribute__ delegator (yt-dlp's way) still "
                                               "works - nothing to repair")
    op = o.get("opaque") or [None, None, ""]
    ok(op[0] is True and op[1] is True and "a new pattern" in str(op[2]), f"a chain that holds no pattern: repaired with urllib3's "
                                                                          f"own expression ({op[2]})")
    th = o.get("threads") or [[], -1, False]
    ok(th[0] == [True] * 8 and th[1] == 1 and th[2] is True, f"8 threads call ensure() at once on the bad order: ONE swap, all "
                                                             f"True ({th})")
    ok(o.get("urls") == WANT, "every URL as sent afterwards")
    al = o.get("alt") or []
    ok(al == [True, True, True, True, True, True, 0], f"a pattern that answers unlike today's urllib3 (another version): urllib3's "
       f"own pattern is never 'repaired', a wrapper around it is checked against ITS answers - no repair ({al})")
    sk = o.get("stuck") or []
    ok(sk == [[False] * 4, False, 1, "PercentRe", True] and out.count("[net] tried to repair") == 1,
       f"a check that keeps failing: ONE swap and ONE stderr line, never one per call - our wrapper is never swapped for itself ({sk})")
    ok(o.get("broken_ytdlp") == [False, False, True] and "[net] yt-dlp's networking did not load (RuntimeError)" in out,
       f"a yt-dlp that explodes on import: prime() says so in one line and goes on (False), urllib3 still works ({o.get('broken_ytdlp')})")
    ok(o.get("never_raises") is False, f"ensure() never raises - a check that raises: False ({o.get('never_raises')})")
    ok(o and not o.get("net"), f"no connection out of this PC ({o.get('net')})")


def main():
    t0 = time.time()
    print("download libraries' order self-test (studio/urlorder.py) - every case a fresh interpreter, nothing leaves this PC")
    for fn in (s0_static, s1_bug, s2_repair, s3_prime, s4_paths, s5_standins):
        try:
            fn()
        except Exception as e:                            # noqa: BLE001 - one section that crashes is one failed check
            import traceback
            traceback.print_exc()
            FAILS.append(f"{fn.__name__} crashed: {e}")
    print(f"\n{time.time() - t0:.0f} s")
    if FAILS:
        print(f"FAILED {len(FAILS)} of {N[0]} checks:")
        for f in FAILS:
            print("  - " + f)
        sys.exit(1)
    print(f"ALL OK ({N[0]} checks)")


if __name__ == "__main__":
    main()
