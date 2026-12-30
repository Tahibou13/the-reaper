"""Livestream hunter ("Live now", studio/livehunt.py) self-test (V5.1, 2026-11-17) - OFFLINE: everything runs on 127.0.0.1, nothing
reaches Twitch (no picture CDN, no GQL, no chat server), no studio server.

  .venv\\Scripts\\python.exe tools\\livehunt_selftest.py        -> "ALL OK (N checks)" or the failed checks (~2 min, ONE run)

Fakes (tools/_livefakes.py, all closed in finally): FakeCDN - the public preview pictures per login (live 200 + ETag / 304, the
offline 302 + X-404-Redirect, odd, 5xx, 429, slow) with a record of every request; FakeIRC (the watcher's, plain port only here) -
an exact CAP ACK, untagged lines without twitch.tv/tags, PART echoed, the "rate" and "suspended" events, got_t; the titles through livesrc's own seam
YTA_LIVE_META_FILE (a JSON per login - {"id": null} = offline OR a failed request, streamlink answers both alike) and an in-process
patch of livesrc.meta_refresh for the counts and the {} case. Isolation: socket.connect / getaddrinfo refuse every host but this PC
in this process (and YTA_LIVE_NET_GUARD=1 in every child: the hunter's net_refused.txt, asserted missing); the hunter's folder and
the shared list in a temp folder (YTA_HUNT_DIR, YTA_HUNT_SEEDS); projects zz-hunt-* (removed at the end).

Sections: 1 static (routes in WORK / OPEN, the 7 dictionaries, the shipped seed list, .gitignore, What's new, skills, no GQL
or directory literal) - 2 the roster - 3 the live check against FakeCDN - 4 the titles - 5 the chat (units on a fake clock + FakeIRC: no tags,
the pacer, rates, RECONNECT, a closed room, PART) - 6 the score (the design's 4.7 table, the title term = the higher of the idea
and the angle match, the two GTA 6 clocks on a fake clock - the tools' gates + the release) - 7 the routes + Farm it (Flask's test
client) - 8 the lifecycle
(heartbeat, idle, resume, restore, the console; streamlink's / urllib3's log records masked in the page server's hunter thread and in
the console - their prints untouched) - 9 the console - 11 the download libraries' order (a hunter process in the bad order: its
first picture check repairs it, no failed round - studio/urlorder.py; tools/urlorder_selftest.py has the rest) + a round that could
not check (every check failed, or it raised): the view's fail flag, never "nobody is live", the rows' last known state; the console
reuses a failed round 1 minute, not 10 - 10 isolation (last)."""
import os as _yo, sys as _ys; _ys.path.insert(0, _yo.path.dirname(_yo.path.dirname(_yo.path.abspath(__file__))))  # licence: also when run by path
from yta_license import require as _yta_require; _yta_require()
import contextlib, glob, json, os, re, shutil, socket, subprocess, sys, tempfile, threading, time, traceback

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "tools"))
NET = []
_LOCAL = ("127.0.0.1", "::1", "localhost", "", None)


def _no_net(self, addr, _real=socket.socket.connect):
    host = addr[0] if isinstance(addr, tuple) else addr
    if host not in _LOCAL:
        NET.append(str(host))
        raise OSError(f"livehunt_selftest: no network ({host})")
    return _real(self, addr)


def _no_dns(host, *a, _real=socket.getaddrinfo, **k):
    if host not in _LOCAL:
        NET.append(str(host))
        raise socket.gaierror(f"livehunt_selftest: no network ({host})")
    return _real(host, *a, **k)


socket.socket.connect, socket.getaddrinfo = _no_net, _no_dns
TMP = tempfile.mkdtemp(prefix="lhtest_")
HUNT_D, SEEDS_F = os.path.join(TMP, "hunt"), os.path.join(TMP, "live_streamers.json")
os.environ.update(YTA_LIVE_NET_GUARD="1", HF_HUB_OFFLINE="1", YTA_LIVE_NO_BRAIN="1", PYTHONIOENCODING="utf-8", YTA_HUNT_DIR=HUNT_D,
                  YTA_HUNT_SEEDS=SEEDS_F, YTA_HUNT_GAP_S="0.05", YTA_HUNT_ROUND_S="0.5", YTA_HUNT_META_S="600", YTA_HUNT_IDLE_S="3",
                  YTA_GTA6_TODAY="2026-11-21", YTA_LIVE_META_FILE=os.path.join(TMP, "meta", "{login}.json"),
                  YTA_LIVE_MEMORY_DIR=os.path.join(TMP, "memory"))
for k in ("YTA_LIVE_FREE_GB_FAKE", "YTA_LIVE_NO_STREAMLINK", "YTA_LIVE_HLS_URL", "YTA_LIVE_OFFLINE_FILE", "YTA_HUNT_CDN", "YTA_LIVE_IRC",
          "YTA_HUNT_MIN_S", "YTA_GTA6_NOW"):                # (YTA_GTA6_NOW beats YTA_GTA6_TODAY in gtacue.now(): only a check's own block sets it)
    os.environ.pop(k, None)
import _livefakes as F                                    # noqa: E402
from studio import livehunt as LH, livesrc as S, livewatch as LW   # noqa: E402

N, FAILS = [0], []
SLUGS = set()
_MISSING = object()
HUNTERS = []                                              # every Hunter a section made (their chats stop after it)
_real_init = LH.Hunter.__init__


def _reg_init(self, *a, **k):
    _real_init(self, *a, **k)
    HUNTERS.append(self)


LH.Hunter.__init__ = _reg_init


def stop_hunters():
    for h in list(HUNTERS):
        h.stop_ev.set()
        with contextlib.suppress(Exception):
            h._stop_chat()
    HUNTERS.clear()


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


def wait_for(fn, timeout, step=0.1):
    end = time.time() + timeout
    while time.time() < end:
        try:
            v = fn()
        except Exception:                                 # noqa: BLE001
            v = None
        if v:
            return v
        time.sleep(step)
    return None


def jout(out):
    """the first JSON object in a command's output (stderr lines may follow it)"""
    try:
        return json.JSONDecoder().raw_decode(out[out.index("{"):])[0]
    except ValueError:
        return {}


def py(*args, timeout=120, env=None):
    r = subprocess.run([sys.executable, *args], cwd=ROOT, capture_output=True, text=True, encoding="utf-8", errors="replace",
                       timeout=timeout, env=env or os.environ.copy(), creationflags=0x08000000 if os.name == "nt" else 0)
    return r.returncode, (r.stdout or "") + (r.stderr or "")


@contextlib.contextmanager
def _env(**kv):
    old = {k: os.environ.get(k) for k in kv}
    for k, v in kv.items():
        if v is None:
            os.environ.pop(k, None)
        else:
            os.environ[k] = v
    try:
        yield
    finally:
        for k, v in old.items():
            if v is None:
                os.environ.pop(k, None)
            else:
                os.environ[k] = v


@contextlib.contextmanager
def _patched(obj, **attrs):
    old = {k: getattr(obj, k, _MISSING) for k in attrs}
    for k, v in attrs.items():
        setattr(obj, k, v)
    try:
        yield
    finally:
        for k, v in old.items():
            if v is _MISSING:
                with contextlib.suppress(AttributeError):
                    delattr(obj, k)
            else:
                setattr(obj, k, v)


def reset_hunt():
    """a clean hunter folder + an empty shared list"""
    shutil.rmtree(HUNT_D, ignore_errors=True)
    os.makedirs(HUNT_D, exist_ok=True)
    seeds_write([])


def seeds_write(rows):
    with open(SEEDS_F, "w", encoding="utf-8") as fh:
        json.dump({"v": 1, "about": "test", "updated": None, "streamers": rows}, fh)
    t = time.time() + len(rows) * 1e-3 + time.perf_counter() % 1       # (a new mtime every write: seeds() re-reads it)
    os.utime(SEEDS_F, (t, t))


def seed(login, lang="en", stance="unknown", src=None, checked=None, games=("gta6",), display=None):
    return {"login": login, "display": display or login.capitalize(), "lang": lang, "games": list(games), "why": "test",
            "added": "2026-11-17", "clip": {"stance": stance, "src": src, "checked": checked, "note": None}}


def meta_write(login, d):
    os.makedirs(os.path.join(TMP, "meta"), exist_ok=True)
    with open(os.path.join(TMP, "meta", f"{login}.json"), "w", encoding="utf-8") as fh:
        json.dump(d, fh)


def new_slug(tag):
    s = f"zz-hunt-{tag}-{os.getpid() % 10000:04d}"
    shutil.rmtree(os.path.join(LW.PROJ, s), ignore_errors=True)
    SLUGS.add(s)
    return s


def fake_watch(tag, login, want="on", state="recording", created=None, ended=0, chat_per_min=None, title=None, category=None,
               site="twitch"):
    slug = new_slug(tag)
    os.makedirs(LW.P(slug, "live"), exist_ok=True)
    w = {"v": 1, "slug": slug, "site": site, "login": login, "display": login.capitalize(), "context": "gta6", "want": want,
         "state": state, "created": created or time.time(), "ended": ended, "pid": 0}
    LW._wj(LW.P(slug, "live", "watch.json"), w)
    if chat_per_min is not None or title:
        LW._wj(LW.P(slug, "live", "beat.json"), {"t": time.time(), "chat": {"per_min": chat_per_min, "state": "ok"}, "title": title,
                                                 "category": category})
    return slug


# ============================================================================================ 1. static (+ the page's own Live now code in node)
HUNT_NODE_JS = r"""
"use strict";
const fs = require("fs"), vm = require("vm");
const src = fs.readFileSync(process.argv[2], "utf8"), out = [];
const res = (good, what, detail) => out.push([!!good, what, detail === undefined ? "" : JSON.stringify(detail)]);
function grab(name) {                          // the page's own `function name(...) {...}` (its braces counted)
  const i = src.indexOf("  function " + name + "(");
  if (i < 0) throw new Error("no function " + name);
  for (let k = src.indexOf("{", i), d = 0; k < src.length; k++) {
    if (src[k] === "{") d++;
    else if (src[k] === "}" && --d === 0) return src.slice(i, k + 1);
  }
  throw new Error("unbalanced " + name);
}
const T = (k, p) => k + (p ? JSON.stringify(p) : "");
const ctx = {t: T, th: T, tn: (k, n) => k + "#" + n, esc: s => String(s == null ? "" : s), loaded: 0, painted: 0, timers: 0,
             I18N: {time: v => "T" + v, ago: v => "A" + v, num: v => String(v), list: a => a.join(","), date: v => "D" + v,
                    bytes: v => "B" + v, langName: c => c, has: () => false, clock: v => "C" + v}, ytOn: false,
             document: {activeElement: null}, ideaCard: () => ""};
Object.assign(ctx, {hPaint: () => { ctx.painted++; }, hLoad: () => { ctx.loaded++; }, setTimeout: () => { ctx.timers++; }});
vm.createContext(ctx);
try {
  for (const n of ["errText", "langLabel", "huntErr", "hChip", "hStats", "stanceSel", "hAct", "hAsk", "hRow", "hStatus", "hEmpty", "hFold", "hOnAnswer", "hChan",
                   "stateLine"])
    vm.runInContext(grab(n), ctx);
  const X = {d: {running: true, status: {}, ready: {ok: true}, max: 6, live_watches: 0}, opts: {ctx: "gta6"}, ask: null};
  const row = o => Object.assign({login: "abc", url: "https://www.twitch.tv/abc", display: "Abc", lang: "en", chips: [],
                                  stance: "unknown", chat: "measuring", since: 1}, o);
  const grey = r => ctx.hRow(X, r).includes('class="lwh-row lwh-grey"');
  res(!grey(row({})) && grey(row({stale: true})) && grey(row({wait: true})),
      "hRow: a row from before this run (stale) and a row waiting for its stream id are greyed - a fresh confirmed row is not");
  const st = (d, refused) => ctx.hStatus({refused: refused || null}, d);
  const reopened = {running: true, first_round: true, list_n: 5, round_at: 2000, round_end: 1000, rows: [row({stale: true})]};
  res(st(reopened) === 'lw.hunt.st.paused{"time":"T1000"}', "hStatus: reopened after idle - 'Last checked <the last round> - checking " +
      "again now' while only the old rows are there", st(reopened));
  res(st(Object.assign({}, reopened, {rows: [row({stale: true}), row({login: "fresh"})]})) === "lw.hunt.st.checking#5",
      "hStatus: ...then 'Checking your list' once the first fresh result is in");
  const waiting = {running: true, first_round: false, list_n: 22, round_at: 3000, live_n: 22, wait_n: 21, rows: [row({}), row({login: "w", wait: true})]};
  res(st(waiting) === "lw.hunt.st.checking#22" && st(Object.assign({}, waiting, {wait_n: 0})).startsWith("lw.hunt.st.checked"),
      "hStatus: rows waiting for their stream id -> 'Checking your list' (never 'live now: 0 of N'); all confirmed -> 'Checked'", st(waiting));
  res(st(waiting, "REFUSED") === "REFUSED" && st({list_n: 0}, "REFUSED") === "REFUSED", "hStatus: a refused heartbeat -> the refusal's own words");
  const x = {d: null, refused: null};
  ctx.hOnAnswer(x, {error: "Updates first (the 48-hour rule)", state: {state: "error", error: "x", refused: true}});
  res(x.refused === "Updates first (the 48-hour rule)" && ctx.loaded === 1 && ctx.timers === 0,
      "hOnAnswer: POST /on refused (423) -> its words kept for the status line, painted once, no fast reload", x);
  ctx.hOnAnswer(x, {ok: true, running: true});
  res(x.refused === null && ctx.timers === 1, "hOnAnswer: the next heartbeat that goes through clears it");
  ctx.hOnAnswer(x, {error: "Failed to fetch"});
  res(x.refused === null, "hOnAnswer: a plain network error is no refusal (nothing to show)");
  const fold = ctx.hFold([{login: "rp", display: "Rp", gate: "game", game_by: "title", category: "Grand Theft Auto VI"},
                          {login: "jc", display: "Jc", gate: "game", game_by: "category", category: "Just Chatting"}], 1);
  res(fold.includes("Rp · gta6.live.title_no") && fold.includes('Jc · lw.hunt.row.other_game{"category":"Just Chatting"}')
      && !fold.includes("Grand Theft Auto VI"), "hFold: a GTA VI stream whose TITLE says RP / a mod -> what its title says, never " +
      "'Not GTA 6 right now: Grand Theft Auto VI'; another category -> its name", fold);
  // YouTube rows (2026-11-18, LOCKED until the real live test): the badge, the channel Farm it sends, still checking while they are read
  const yr = row({login: "@ytlive", site: "youtube", url: "https://www.youtube.com/watch?v=abcdefghijk", channel: "https://www.youtube.com/@ytlive/live"});
  res(ctx.hRow(X, yr).includes("lw.hunt.site.youtube") && !ctx.hRow(X, row({})).includes("lw.hunt.site.youtube"),
      "hRow: a YouTube row carries the YouTube badge - a Twitch row none");
  const XC = {d: {rows: [yr, row({})]}};
  res(ctx.hChan(XC, "@ytlive") === "https://www.youtube.com/@ytlive/live" && ctx.hChan(XC, "abc") === "abc" && ctx.hChan({d: null}, "x") === "x",
      "hChan: Farm it / Watch it live send a YouTube row's channel link (its /live page - the YouTube source), a Twitch row's login");
  res(st({running: true, first_round: false, list_n: 4, round_at: 3000, live_n: 1, rows: [row({})], yt: {on: true, pending: 2}}) === "lw.hunt.st.checking#4"
      && st({running: true, first_round: false, list_n: 4, round_at: 3000, live_n: 1, rows: [row({})], yt: {on: true, pending: 0}}).startsWith("lw.hunt.st.checked"),
      "hStatus: YouTube rows not read yet in this run -> 'Checking your list'; all read -> 'Checked'");
  // YouTube's own words (the real live test, 2026-11-18): a YouTube row / watch never says Twitch; the _yt words only while YouTube Live is on
  res(ctx.hRow(X, yr).includes('lw.hunt.row.open_yt{"name":"Abc"}') && ctx.hRow(X, row({})).includes('lw.hunt.row.open{"name":"Abc"}'),
      "hRow: a YouTube row's picture opens 'on YouTube' - a Twitch row's 'on Twitch'");
  const end = o => ctx.stateLine(Object.assign({code: "ended", why: "error:integrity", rec_s: 5}, o));
  res(end({site: "youtube"}) === 'live.st.ended_refused_yt{"rec":"C5"}' && end({site: "youtube", request: "r", slug: "s"}).startsWith("live.st.ended_refused_yt_req")
      && end({site: "twitch"}) === 'live.st.ended_refused{"rec":"C5"}' && end({}) === 'live.st.ended_refused{"rec":"C5"}',
      "stateLine: a YouTube watch that ended on an error -> 'YouTube did not let the watcher in' (a Twitch / older watch: Twitch's line)", end({site: "youtube"}));
  const has0 = ctx.I18N.has;
  ctx.I18N.has = k => ["live.err.bad_name", "live.err.bad_name_yt", "live.err.kick"].includes(k);
  ctx.ytOn = false;
  const off = ctx.errText({code: "bad_name"}), offK = ctx.errText({code: "kick"});
  ctx.ytOn = true;
  const on = ctx.errText({code: "bad_name"}), onK = ctx.errText({code: "kick"}), onE = ctx.hEmpty({list_n: 0}, [], []);
  ctx.ytOn = false; ctx.I18N.has = has0;
  res(off === "live.err.bad_name" && on === "live.err.bad_name_yt" && offK === "live.err.kick" && onK === "live.err.kick"
      && onE === "lw.hunt.empty.list_yt" && ctx.hEmpty({list_n: 0}, [], []) === "lw.hunt.empty.list",
      "errText / hEmpty: YouTube Live on -> the words that name YouTube (a code without a _yt twin keeps its own); off -> Twitch's", [off, on, onK, onE]);
  // a round that could not check (studio/livehunt.py "fail" - 2026-11-17: the download libraries' clash showed "Nobody on your list
  // is live right now"): the status says so + when it tries again, the empty list never says "nobody is live", every row greyed
  const future = Math.round(Date.now() / 1000) + 600;
  const failed = {running: true, first_round: false, list_n: 7, round_at: 3000, next_at: future, live_n: 0, rows: [], fail: {at: 2990, why: "AttributeError: x"}};
  res(st(failed) === 'lw.hunt.st.failed{"time":"T' + future + '"}' && st(Object.assign({}, failed, {next_at: 5})) === "lw.hunt.st.failed_now"
      && st(Object.assign({}, failed, {running: false})) === "lw.hunt.st.failed_now"
      && st(Object.assign({}, failed, {status: {cdn: "backoff", cdn_until: 9000}})) === 'lw.hunt.st.backoff{"time":"T9000"}'
      && st(Object.assign({}, failed, {fail: null})).startsWith("lw.hunt.st.checked"),
      "hStatus: the last round failed -> 'The last check did not work - the next try is at <the next round>' (none planned: " +
      "'checking again now'), never 'live now: 0 of N'; the host's pause keeps its own line", st(failed));
  res(ctx.hEmpty(failed, [], []) === "lw.hunt.empty.failed" && ctx.hEmpty(Object.assign({}, failed, {fail: null}), [], []) === "lw.hunt.empty.none"
      && ctx.hEmpty({list_n: 0}, [], []) === "lw.hunt.empty.list" && ctx.hEmpty(failed, [row({})], []) === ""
      && ctx.hEmpty(failed, [], [{gate: "lang"}]) === "lw.hunt.empty.filtered#1",
      "hEmpty: a failed round with no row shown -> 'the last check did not work ... does not mean nobody is live' - never " +
      "'Nobody on your list is live right now'", ctx.hEmpty(failed, [], []));
  const XF = {d: {running: true, status: {}, ready: {ok: true}, max: 6, live_watches: 0, fail: {why: "x"}}, opts: {ctx: "gta6"}, ask: null};
  res(ctx.hRow(XF, row({})).includes('class="lwh-row lwh-grey"'), "hRow: after a failed round every row is greyed (its last known state)");
  // the GTA card's launch state (2026-11-17 14:45 UTC: the tools' gates open before the game is out): launched = the gate, out = the
  // release - closed: GTA 6 greyed + the rehearsal line; open before the release: GTA 6 on + the open-now line; out: no line
  vm.runInContext(grab("paintGta"), ctx);
  const card = L => {
    const els = {}, el = {querySelectorAll: () => [], querySelector: s => (els[s] = els[s] || {textContent: "", title: "", value: "",
      innerHTML: "", hidden: false, disabled: false, dataset: {}, querySelectorAll: () => [], setAttribute() {}})};
    const g = {el, game: "gta6"};
    ctx.paintGta(g, {launch: L, memory: {ideas: [], usage: {}}});
    return [els[".lwg-launch"].textContent, els['[data-g="gta6"]'].disabled, g.game];
  };
  const cl = card({launched: false, out: false, date: "2026-11-19"}), op = card({launched: true, out: false, date: "2026-11-19"}),
        ou = card({launched: true, out: true, date: "2026-11-19"});
  res(cl[0].startsWith("gta6.live.rehearse") && cl[1] === true && cl[2] === "gta5" && op[0].startsWith("gta6.live.open_now")
      && op[1] === false && op[2] === "gta6" && ou[0] === "" && ou[1] === false && ou[2] === "gta6",
      "paintGta: gates closed = GTA 6 greyed + the GTA 5 rehearsal line; open before the release = GTA 6 on + 'open now, the game " +
      "comes out on <day>'; out = no line", [cl, op, ou]);
} catch (e) { res(false, "the page's Live now code ran in node", String(e && e.stack || e)); }
console.log(JSON.stringify(out));
"""


def s1_node():
    node = shutil.which("node")
    if not node:
        print("  skip  node is not installed - the page's own Live now code is not run here", flush=True)
        return
    hf = os.path.join(TMP, "hunt_page_check.js")
    with open(hf, "w", encoding="utf-8") as fh:
        fh.write(HUNT_NODE_JS)
    try:
        r = subprocess.run([node, hf, os.path.join(ROOT, "app", "static", "livewatch.js")], capture_output=True, text=True,
                           encoding="utf-8", errors="replace", timeout=60, creationflags=0x08000000 if os.name == "nt" else 0)
        rows = json.loads((r.stdout.strip().splitlines() or ["[]"])[-1])
    except (subprocess.TimeoutExpired, ValueError) as e:
        rows = [[False, "the page's Live now code ran in node", repr(e)]]
    ok(len(rows) >= 8, f"the page's own Live now code ran in node ({len(rows)} checks)")
    for good, what, detail in rows:
        ok(good, what if good else f"{what} -> {detail}")


def s1_static():
    section("1. static: routes in WORK / OPEN, the 7 dictionaries, the shared list, .gitignore, What's new, skills, no GQL / directory")
    import ast
    src = open(os.path.join(ROOT, "app", "livehunt_api.py"), encoding="utf-8").read()
    eps = re.findall(r'@bp\.(?:post|delete)\("[^"]+"\)\s*\ndef (\w+)', src)
    srv = open(os.path.join(ROOT, "app", "server.py"), encoding="utf-8").read()
    sets = {}
    for node in ast.parse(srv).body:
        if isinstance(node, ast.Assign) and len(node.targets) == 1 and getattr(node.targets[0], "id", None) in ("WORK", "OPEN"):
            sets[node.targets[0].id] = {e.value for e in node.value.elts}
    work, opn = sets.get("WORK", set()), sets.get("OPEN", set())
    miss = [e for e in eps if f"hunt.{e}" not in work | opn]
    ok(len(eps) == 7 and not miss, f"every POST / DELETE of app/livehunt_api.py is in WORK or OPEN ({len(eps)} routes)" + (f" - missing {miss}" if miss else ""))
    ok({"hunt.hunt_on", "hunt.hunt_check"} <= work and {"hunt.hunt_add", "hunt.hunt_remove", "hunt.hunt_unhide", "hunt.hunt_mark",
                                                         "hunt.hunt_settings"} <= opn and "app.register_blueprint(_hunt_bp)" in srv,
       "the heartbeat + Check now are WORK (the 48-hour rule stops new work), the member's list + settings OPEN; the blueprint is registered")
    js = open(os.path.join(ROOT, "app", "static", "livewatch.js"), encoding="utf-8").read()
    used = set(re.findall(r"""(?<![\w$.])(?:I18N\.)?t[hn]?\(\s*["'`](lw\.hunt\.[a-z0-9_.]+)["'`]""", js))
    plural = set(re.findall(r"""(?<![\w$.])tn\(\s*["'`](lw\.hunt\.[a-z0-9_.]+)["'`]""", js))
    from app import i18n as I
    bad, unused = [], set()
    for code in I.CODES:
        d = json.load(open(I.path(code), encoding="utf-8"))
        forms = ("zero", "one", "two", "few", "many", "other") if code == "ar" else ("one", "other")
        for k in used:
            bad += [f"{code}:{k}.{f}" for f in forms if f"{k}.{f}" not in d] if k in plural else ([f"{code}:{k}"] if k not in d else [])
        unused |= {re.sub(r"\.(zero|one|two|few|many|other)$", "", k) for k in d if k.startswith("lw.hunt.")} - used
    ok(used and not bad and not unused, f"the 7 dictionaries hold every lw.hunt.* key the page uses with its plural forms (Arabic: 6), "
                                         f"and no unused one ({len(used)} keys)" + (f" - missing {bad[:5]}" if bad else "") + (f" - unused {sorted(unused)[:5]}" if unused else ""))
    hunt_js = js[js.index("Live now = the livestream hunter"):js.index("async function refresh()")]
    ok(not re.search(r"\b(?:confirm|alert|prompt)\(", hunt_js) and "data-r=" not in hunt_js and "data-g=" not in hunt_js
       and 'class="lw-w' not in hunt_js and "mountHunt(el.querySelector(\"section.lwh\")" in js,
       "the page: no browser dialog, only data-lwh-* / .lwh-* (never mountGta's data-r / data-g / .lw-w), mounted FIRST by mountGta")
    g6 = open(os.path.join(ROOT, "app", "static", "gta6.html"), encoding="utf-8").read()
    ix = open(os.path.join(ROOT, "app", "static", "index.html"), encoding="utf-8").read()
    ok("mountHunt" not in g6 and "lwh" not in g6 and ix.count('id="srHunt"') == 1 and ix.count('LiveWatch.mountHunt("#srHunt"') == 1,
       "gta6.html untouched (the card mounts Live now itself); index.html: the #srHunt block + its mount")
    with _env(YTA_HUNT_SEEDS=None):
        shipped = json.load(open(LH.seeds_path(), encoding="utf-8"))
        rows = shipped.get("streamers") if isinstance(shipped.get("streamers"), list) else []
        probs, kept, ab = LH.seeds_check(), LH.seeds(), str(shipped.get("about") or "")
        ok(not probs and shipped.get("v") == 1 and 0 < len(rows) <= LH.CAP_SEED and len(kept) == len(rows)
           and "never scraped" in ab and "names the owner gives" not in ab and shipped.get("updated"),
           f"the shared list library/gta6/live_streamers.json ships the main PC's seed list ({len(rows)} streamers, {len(kept)} kept by "
           f"seeds(): well-known GTA / GTA RP streamers from public knowledge, never scraped) and passes seeds check"
           + (f" - {probs[:3]}" if probs else ""))
    fx = os.path.join(TMP, "fixture.json")
    with open(fx, "w", encoding="utf-8") as fh:
        json.dump({"v": 1, "streamers": [seed("fixone", stance="allows")]}, fh)
    ok(any("src" in p for p in LH.seeds_check(fx)), "seeds check refuses a stance 'allows' without its src")
    gi = open(os.path.join(ROOT, ".gitignore"), encoding="utf-8").read().splitlines()
    ok("!library/gta6/live_streamers.json" in gi, ".gitignore ships the shared list (like live_ideas.json)")
    wn = json.load(open(os.path.join(ROOT, "library", "whatsnew.json"), encoding="utf-8"))
    ids = [e.get("id") for e in wn]
    e = next((x for x in wn if x.get("id") == "2026-11-17-live-hunter"), {})
    tx = json.dumps(e, ensure_ascii=False)
    ok("2026-11-17-live-watch" in ids and e and ids.index(e["id"]) == ids.index("2026-11-17-live-watch") + 1 and e["title"].startswith("V5.1")
       and e.get("try") and len(e.get("items") or []) >= 4 and not any(w in tx for w in (".py", "studio.", "/api/", "python -m"))
       and len(set(ids)) == len(ids), "What's new: ONE V5.1 entry right below the live-watch entry, in plain words")
    sk = open(os.path.join(ROOT, ".claude", "skills", "gta6-farm", "SKILL.md"), encoding="utf-8").read()
    cf = open(os.path.join(ROOT, ".claude", "skills", "clipping-farm", "SKILL.md"), encoding="utf-8").read()
    part = sk.split("## GTA 6 Stream Farm", 1)[-1]
    ok("### Live now (the livestream hunter)" in part and "python -m studio.livehunt check --json" in part and "never pick --rights yourself" in part
       and "seeds check" in part and "python -m studio.livehunt check --json --ctx clip" in cf,
       "the skills: gta6-farm's Stream Farm part ends with Live now (ask whose stream it is, the commands, the limits, the owner's list); "
       "clipping-farm's Live Clip Watcher one line")
    sig = "Cq0F" + "Wx4" * 12                              # (2026-11-17 live test audit, F: every hunt.log line scrubbed - its callers
    LH.log(f"round failed: OSError: Unable to open URL: https://usher.ttvnw.net/api/channel/hls/x.m3u8?sig=0a1b&token=%7B%22user_ip%22 "
           f"https://video-edge-1.fra05.abs.hls.ttvnw.net/v1/segment/{sig}.ts from 81.2.3.4 / 2a02:810d:4b40::1c2d " + "Q" * 44)
    line = open(LH.D("hunt.log"), encoding="utf-8").read().splitlines()[-1]   # scrubbed only the exceptions they passed)
    gone = ("/api/channel", "sig=", "user_ip", sig, "/v1/segment", "fra05", "81.2.3.4", "2a02:810d", "Q" * 44)
    one = LH.scrub(f"Reloading failed: https://video-weaver.fra05.hls.ttvnw.net/v1/playlist/{sig}.m3u8 fe80::1c2d:7f3:a1b2:c3d4")
    ok("round failed: OSError" in line and not [g for g in gone if g in line] and not [g for g in (sig, "/v1/playlist", "fe80::") if g in one],
       f"hunt.log: every line scrubbed - no URL path or query, no token, no IP (v4 / v6) ({[g for g in gone if g in line][:3]}, {one!r})")
    src = open(os.path.join(ROOT, "studio", "livehunt.py"), encoding="utf-8").read()
    ok("gql.twitch.tv" not in src and "twitch.tv/directory" not in src and src.count(".get(url") == 1 and "requests.post" not in src
       and "urlopen" not in src and "meta_refresh(" in src, "studio/livehunt.py names no GQL host and no directory page: its only own "
                                                          "HTTP call is the picture, titles come only through livesrc.meta_refresh")
    s1_node()


# ============================================================================================ 2. the roster
def s2_roster():
    section("2. the roster: add, refuse, caps, hide / show, remove, farmed, precedence, marks, settings, two writers")
    reset_hunt()
    good = {"shroud": "shroud", "@Summit1G": "summit1g", "www.twitch.tv/xqc": "xqc", "https://m.twitch.tv/pokimane/": "pokimane",
            "https://www.twitch.tv/lirik?sr=a": "lirik"}
    for txt, want in good.items():
        ok(LH.add(txt) == (want, None), f"add {txt!r} -> {want}")
    bad = {"": "empty", "https://www.twitch.tv/videos/2251234567": "vod_link", "https://clips.twitch.tv/Funny-abc": "vod_link",
           "https://kick.com/someone": "kick", "https://example.com/shroud": "not_twitch",
           "a b": "bad_name", "x!": "bad_name"}
    for txt, code in bad.items():
        ok(LH.add(txt) == (None, code), f"add {txt!r} refused: {code}")
    with _env(YTA_LIVE_YT_OFF="1", YTA_LIVE_YT_TEST=None):   # (YouTube Live is on since 2026-11-18 - its kill switch locks it)
        ok(LH.add("https://www.youtube.com/@x/live") == (None, "youtube_locked"),
           "add a YouTube link under the kill switch YTA_LIVE_YT_OFF=1 refused: youtube_locked")
    ok(LH.add("shroud") == (None, "already"), "a name already on the list: already")
    for k in range(LH.CAP_MINE - len(good)):
        LH.add(f"capname{k:03d}")
    ok(len(LH.mine()["add"]) == LH.CAP_MINE and LH.add("onetoomany") == (None, "full"),
       f"your own list holds {LH.CAP_MINE} at most (the next one: full)")
    ok(LH.remove("capname000") == "removed" and "capname000" not in [a["login"] for a in LH.mine()["add"]], "remove your own: removed")
    seeds_write([seed("seedone", lang="es", display="SeedOne"), seed("seedtwo", lang="fr", stance="allows", src="https://x.example/about",
                 checked="2026-11-17"), seed("seedbad", stance="allows"), seed("shroud", lang="de", display="SHROUD")])
    ros = {r["login"]: r for r in LH.roster()}
    ok(ros["seedone"]["source"] == "seed" and ros["seedone"]["lang"] == "es" and ros["seedone"]["display"] == "SeedOne",
       "a shared-list row: source seed, its language and display name")
    ok(ros["seedtwo"]["stance"] == "allows" and ros["seedtwo"]["stance_src"] == "https://x.example/about"
       and ros["seedbad"]["stance"] == "unknown", "a cited stance counts (src + checked); 'allows' without its src stays unknown")
    ok(ros["shroud"]["source"] == "mine" and ros["shroud"]["display"] == "shroud" and ros["shroud"]["lang"] == "en"
       and set(ros["shroud"]["sources"]) == {"mine", "seed"}, "precedence: your own row's display + language beat the shared list's")
    ok(LH.remove("seedone") == "hidden" and "seedone" not in {r["login"] for r in LH.roster()}
       and any(r["login"] == "seedone" and r["hidden"] for r in LH.roster(include_hidden=True)), "remove a shared row: hidden")
    ok(LH.add("seedone") == ("seedone", None) and "seedone" in {r["login"] for r in LH.roster()} and
       not any(a["login"] == "seedone" for a in LH.mine()["add"]), "adding a hidden shared row shows it again (not a copy in your list)")
    LH.remove("seedone")
    ok(LH.unhide("seedone") and "seedone" in {r["login"] for r in LH.roster()}, "show again (unhide)")
    LH.mark("seedtwo", stance="no")
    LH.mark("seedone", stance="allows", rights="program", lang="pt")
    ros = {r["login"]: r for r in LH.roster()}
    ok(ros["seedtwo"]["stance"] == "no" and ros["seedtwo"]["stance_src"] == "member" and ros["seedone"]["stance"] == "allows"
       and ros["seedone"]["rights"] == "program" and ros["seedone"]["lang"] == "pt",
       "the member's mark beats the cited stance; rights + language saved")
    LH.mark("seedone", stance="unknown")
    ok(LH.roster()[0] is not None and {r["login"]: r for r in LH.roster()}["seedone"]["stance"] == "unknown" and LH.stance_of("seedtwo") == "no",
       "stance unknown = no mark; stance_of() reads the mark")
    sl_old = fake_watch("old", "farmold", want="off", state="ended", created=time.time() - 9 * 3600, ended=time.time() - 8 * 3600)
    sl_on = fake_watch("on", "farmnow")
    ros = {r["login"]: r for r in LH.roster()}
    ok(ros.get("farmold", {}).get("source") == "farmed" and ros["farmold"]["farmed_last"] and not ros["farmold"]["farming"]
       and ros.get("farmnow", {}).get("farming") == sl_on, f"farmed rows from zz-hunt-* watch.json ({sl_old}, farming: {sl_on})")
    for s_ in (sl_old, sl_on):
        shutil.rmtree(os.path.join(LW.PROJ, s_), ignore_errors=True)
    s = LH.settings(lang="es", gta_only=False, my_lang_only=True)
    ok(s == {"lang": "es", "gta_only": False, "my_lang_only": True, "allows_only": False} and LH.settings()["lang"] == "es",
       "settings saved in mine.json")
    LH.settings(lang="en", gta_only=True, my_lang_only=False)
    ok(LH.seeds_check(SEEDS_F) and any("seedbad" in p or "row 3" in p for p in LH.seeds_check(SEEDS_F)),
       "seeds check refuses a stance without its src")
    # two writers through the lock: 3 threads here + 1 process, 8 names each
    for a in list(LH.mine()["add"]):
        LH.remove(a["login"])
    errs = []

    def writer(tag):
        for k in range(8):
            try:
                LH.add(f"w{tag}n{k}")
            except Exception as e:                        # noqa: BLE001
                errs.append(repr(e))
    ths = [threading.Thread(target=writer, args=(t,)) for t in "abc"]
    child = subprocess.Popen([sys.executable, "-c", "import sys; sys.path.insert(0, r'%s'); from studio import livehunt as L\n"
                              "for k in range(8): L.add(f'wdn{k}', src='console')" % ROOT], cwd=ROOT, env=os.environ.copy(),
                             creationflags=0x08000000 if os.name == "nt" else 0)
    for t in ths:
        t.start()
    for t in ths:
        t.join(60)
    child.wait(90)
    names = {a["login"] for a in LH.mine()["add"]}
    ok(not errs and child.returncode == 0 and all(f"w{t}n{k}" in names for t in "abcd" for k in range(8)),
       f"two writers at once (3 threads + 1 process, 32 names): none lost ({len(names)} on the list){' - ' + errs[0] if errs else ''}")


# ============================================================================================ 3. the live check against FakeCDN
def s3_live(cdn):
    section("3. the live check against FakeCDN (pictures, states, back-off, stagger, caps)")
    reset_hunt()
    logins = ["alive", "aoff", "aodd", "a500", "a429"]
    seeds_write([seed(lg) for lg in logins])
    cdn.set(alive="live", aoff="offline", aodd="odd", a500="offline", a429="offline")
    h = LH.Hunter("page")
    t0 = time.time()
    h._round(first=True)
    rq = cdn.hits(since=t0)
    ok(len(rq) == 5 and {r[1] for r in rq} == set(logins), f"one GET per listed streamer ({len(rq)})")
    ok(rq and all("Mozilla" in (r[2].get("User-Agent") or "") for r in rq) and not any("404_preview" in r[3] for r in cdn.hits()),
       "a browser User-Agent is sent; the offline redirect is never followed")
    ok(h.rows["alive"]["live"] is True and h.rows["aoff"]["live"] is False and h.rows["aodd"]["live"] is None and h.rows["aodd"]["odd"] == 1,
       "200 image = live, 302 + X-404-Redirect = offline, a 200 text/html = unknown (odd)")
    pv = os.path.join(HUNT_D, "prev", "alive.jpg")
    ok(os.path.isfile(pv) and open(pv, "rb").read() == cdn.jpeg_for("alive") and not glob.glob(os.path.join(HUNT_D, "prev", "*.tmp"))
       and not os.path.exists(os.path.join(HUNT_D, "prev", "aoff.jpg")), "the picture is saved only for the live row, whole (no temp file left)")
    ok(h.rows["alive"]["since"] and not h.rows["alive"]["start_seen"], "live at the first look: since set, its start not seen")
    cdn.set(aoff="live")
    t1 = time.time()
    h._round(first=True)
    r_alive = [r for r in cdn.hits("alive", since=t1)]
    ok(r_alive and r_alive[0][2].get("If-None-Match") == '"alive-1"' and h.rows["alive"]["live"] is True,
       "If-None-Match = the last ETag; 304 = still live")
    ok(h.rows["aoff"]["live"] is True and h.rows["aoff"]["start_seen"], "offline -> live: the start is seen (start_seen)")
    cdn.set(alive="offline")
    h._round(first=True)
    ok(h.rows["alive"]["live"] is True and h.rows["alive"]["off_votes"] == 1, "offline once: still live (one vote)")
    h._round(first=True)
    ok(h.rows["alive"]["live"] is False and h.rows["alive"]["ended_at"], "the picture offline twice in a row: the stream ended")
    # the host backs off: 5xx -> no request during the pause; 429 -> >= Retry-After (and >= 10 min)
    cdn.set(a500="err500")
    t2 = time.time()
    h._round(first=True)
    st = h._status(time.time())
    ok(st["cdn"] == "backoff" and h.cdn["until"] - time.time() >= 0.8 * 60 - 1, f"a 5xx: every picture check pauses (~60 s, "
       f"until +{h.cdn['until'] - time.time():.0f} s)")
    n_before = len(cdn.hits(since=t2))
    h._round(first=True)
    ok(len(cdn.hits(since=t2)) == n_before, "no request during the pause (rows keep their last state)")
    ok(h.rows["aoff"]["live"] is True, "the rows keep their last state during the back-off")
    h.cdn["until"] = time.time() - 1
    cdn.set(a500="offline", a429="err429")
    h._round(first=True)
    ok(h.cdn["until"] - time.time() >= max(2, LH.CDN_429_S) - 5 and h.cdn["k"] >= 2, "429: the pause is >= Retry-After and >= 10 min")
    h.cdn["until"] = time.time() - 1
    cdn.set(a429="offline")
    h._round(first=True)
    ok(h.cdn == {"state": "ok", "until": 0.0, "k": 0}, "a clean round resets the back-off")
    # odd 3 times -> every 3rd round
    for _ in range(2):
        h._round(first=True)
    ok(h.rows["aodd"]["odd"] >= 3 and h.rows["aodd"]["skip_until"] > h.rounds - 1, "3 odd answers in a row: checked only every 3rd round")
    t3 = time.time()
    h._round(first=True)
    ok(not cdn.hits("aodd", since=t3), "...the next round skips it")
    # slow: the read timeout -> the host backs off
    h.cdn = {"state": "ok", "until": 0.0, "k": 0}
    cdn.set(alive="slow")
    with _patched(LH, TIMEOUT=(1, 1.0)):
        h2 = LH.Hunter("page")
        seeds_write([seed("alive")])
        h2._round(first=True)
    ok(h2.cdn["state"] == "backoff" and (h2.rows.get("alive") or {}).get("err") == "timeout", "a slow answer (past the timeout): the host backs off")
    cdn.set(alive="offline")
    # the stagger: a steady round spreads its GETs (gap = max(min gap, ROUND_S / n))
    seeds_write([seed(f"st{k}") for k in range(5)])
    h3 = LH.Hunter("page")
    with _env(YTA_HUNT_ROUND_S="1.5", YTA_HUNT_GAP_S="0.1"):
        t4 = time.time()
        h3._round(first=False)
    ts = sorted(r[0] for r in cdn.hits(since=t4))
    gp = [b - a for a, b in zip(ts, ts[1:])]
    ok(len(ts) == 5 and gp and min(gp) >= 0.9 * 0.3, f"the stagger: one GET every ROUND_S / n = 0.3 s (smallest gap {min(gp or [0]):.2f} s)")
    # 80 rows -> <= 60 a round, every row within 4 rounds; hidden + farming rows never
    rows80 = [f"r{k:02d}" for k in range(80)]
    seeds_write([seed(lg) for lg in rows80])
    LH.remove("r05")
    slug = fake_watch("farm", "r07")
    h4 = LH.Hunter("page")
    seen, per = set(), []
    t5 = time.time()
    for _ in range(4):
        t_r = time.time()
        h4._round(first=True)
        got = [r[1] for r in cdn.hits(since=t_r)]
        per.append(len(got))
        seen |= set(got)
    ok(max(per) <= LH.CHECK_MAX and seen == set(rows80) - {"r05", "r07"}, f"80 rows: <= {LH.CHECK_MAX} a round ({per}), every other row "
                                                                         f"within 4 rounds ({len(seen)})")
    ok(not cdn.hits("r05", since=t5) and not cdn.hits("r07", since=t5), "a hidden row and a row farmed now are never requested")
    shutil.rmtree(os.path.join(LW.PROJ, slug), ignore_errors=True)
    LH.unhide("r05")
    # risk 2: a round where > 90 % of >= 20 rows look live (launch week: a list filled from the live category) -> each needs a
    # stream id first: shown greyed ("wait", no chat room) - never hidden behind "nobody is live"; a row whose stream id came back
    # in that very round is confirmed; without streamlink nothing could confirm them: they count like the others
    sp = [f"sp{k:02d}" for k in range(22)]
    seeds_write([seed(lg) for lg in sp])
    cdn.set(**{lg: "live" for lg in sp})
    meta_write("sp00", {"id": "500", "title": "GTA 6 day one", "category": "Grand Theft Auto VI", "author": "Sp00"})
    h5 = LH.Hunter("page")
    h5._round(first=True)
    v = h5.view("gta6")
    rw = {r["login"]: r for r in v["rows"]}
    ok(len(rw) == 22 and not h5.rows["sp00"]["confirm"] and not rw["sp00"]["wait"] and v["rows"][0]["login"] == "sp00"
       and all(h5.rows[lg]["confirm"] and rw[lg]["wait"] for lg in sp[1:]) and v["wait_n"] == 21,
       f"a suspect round (22 of 22 look live): every row shows - the one whose stream id came back in that round confirmed (first), "
       f"the 21 others greyed, waiting for theirs (wait_n {v.get('wait_n')})")
    ok(h5.chat is not None and h5.chat.wanted == ["sp00"], "...the rows waiting for their stream id get no chat room, the confirmed one does")
    h5._stop_chat()
    with _env(YTA_LIVE_NO_STREAMLINK="1"):
        h5b = LH.Hunter("page")
        h5b._round(first=True)
        vb = h5b.view("gta6")
    ok(len(vb["rows"]) == 22 and not any(r["wait"] for r in vb["rows"]) and vb["status"]["meta"] == "setup",
       "...without streamlink (titles need the setup) nothing could confirm them: all 22 show like any live row")
    h5b._stop_chat()
    cdn.set(**{lg: "offline" for lg in sp})
    # ...the share is of the rows a round checked that were NOT live before - a list over CHECK_MAX checks its live rows first, so
    # all its live rows against one round's 60 checks called 70 of 120 live (launch week) "suspect" every round
    big = [f"bg{k:03d}" for k in range(120)]
    seeds_write([seed(lg) for lg in big])
    cdn.set(**{lg: "live" if k % 12 < 7 else "offline" for k, lg in enumerate(big)})
    hg, hq = LH.Hunter("oneshot"), LH.Hunter("oneshot")
    for _ in range(3):
        hg._round(first=True)
    nwait = lambda h_: sum(1 for r in h_.rows.values() if r.get("confirm"))   # noqa: E731
    ok(sum(1 for r in hg.rows.values() if r.get("live")) == 70 and nwait(hg) == 0,
       f"120 listed, 70 live (58 %): no round is suspect - no live row waits for its stream id ({nwait(hg)} waiting)")
    cdn.set(**{lg: "live" if k < 10 else "offline" for k, lg in enumerate(big)})
    for _ in range(2):
        hq._round(first=True)
    cdn.set(**{lg: "live" for lg in big})                # (each login its own bytes: only this rule can see it)
    hq._round(first=True)
    ok(nwait(hq) >= LH.SUSPECT_N, f"...120 listed, 10 live, then every row answers live at once: suspect ({nwait(hq)} waiting)")
    cdn.set(**{lg: "offline" for lg in big})
    # risk 2, the picture guard: the SAME picture for two different logins = a placeholder (a real preview is a frame of THAT
    # stream) -> offline, the first one it made live goes back; remembered in state.json (later one login is enough, a 304 too)
    seeds_write([seed(lg) for lg in ("pha", "phb", "phc", "phd")])
    cdn.set(pha="placeholder200", phb="placeholder200", phc="placeholder200", phd="live")
    h7 = LH.Hunter("page")
    h7._round(first=True)
    v7 = h7.view("gta6")
    ok(all(h7.rows[lg]["live"] is False for lg in ("pha", "phb", "phc")) and h7.rows["phd"]["live"] is True
       and [r["login"] for r in v7["rows"]] == ["phd"] and len(h7.ph) == 1,
       "a plain 200 with the same picture for 3 logins: a placeholder - all 3 offline, only the real live row shows")
    ok(not h7.rows["pha"]["since"] and not h7.rows["pha"]["seen"] and not h7.rows["pha"]["etag"]
       and (h7.chat is None or h7.chat.wanted == ["phd"]), "...the first one (live until the second answered the same) went back: "
                                                         "never seen live, no ETag kept, no chat room")
    h7._stop_chat()
    h7.write_state()
    seeds_write([seed("phe"), seed("phf")])
    cdn.set(phe="placeholder200", phf="placeholder200")
    h8 = LH.Hunter("page")
    h8.restore()
    ph = next(iter(h8.ph), None)
    with h8.lock:
        h8.rows["phf"] = dict(LH._new_row(), live=True, since=time.time() - 60, seen=time.time() - 60, etag='"404-preview"', pic_h=ph)
    h8._round(first=True)
    ok(ph and h8.rows["phe"]["live"] is False and h8.rows["phf"]["off_votes"] == 1,
       "remembered (state.json): ONE login answering the placeholder is offline at once; a 304 on it is an offline vote")
    h8._stop_chat()
    cdn.set(phd="offline", phe="offline", phf="offline")


# ============================================================================================ 4. the titles (streamlink's metadata call)
def s4_meta(cdn):
    section("4. the titles: only live rows, the caps, a stream id confirms, None is a miss (never offline), back-off, pause, setup")
    reset_hunt()
    seeds_write([seed(lg) for lg in ("mta", "mtb", "mtc", "moff")] + [seed(f"mx{k}") for k in range(8)])
    cdn.set(mta="live", mtb="live", mtc="live", moff="offline", **{f"mx{k}": "live" for k in range(8)})
    meta_write("mta", {"id": "111", "title": "GTA 6 DAY 1 - POLICE CHASES & 5 STARS", "category": "Grand Theft Auto VI", "author": "M1Real"})
    meta_write("mtb", {"id": None, "title": None, "category": None, "author": None})
    meta_write("moff", {"id": "999", "title": "never asked", "category": "x", "author": "x"})
    for k in range(8):
        meta_write(f"mx{k}", {"id": f"5{k}", "title": f"stream {k}", "category": "Grand Theft Auto VI", "author": f"Mx{k}"})
    calls = []
    real = S.meta_refresh

    def counting(sess, login):
        calls.append((time.time(), login))
        if login == "mtc":
            return {}
        return real(sess, login)
    h = LH.Hunter("page")
    with _patched(S, meta_refresh=counting):
        h._round(first=True)
        n1 = list(calls)
        ok(len(n1) <= LH.META_PER_MIN and "moff" not in [c[1] for c in n1], f"<= {LH.META_PER_MIN} title calls a minute ({len(n1)}), "
                                                                            f"never for an offline row")
        h.meta_t.clear()                                  # (a minute later)
        for _ in range(4):
            h._meta_step()
        got = {c[1] for c in calls}
        ok({"mta", "mtb", "mtc"} <= got, "every live row gets its title call")
        ok(h.rows["mta"]["title"].startswith("GTA 6 DAY 1") and h.rows["mta"]["stream_id"] == "111" and h.rows["mta"]["author"] == "M1Real",
           "a stream id back: title, game, display name stored (confirmed live)")
        ok(h.rows["mtb"]["live"] is True and h.rows["mtb"]["meta_k"] == 1 and h.rows["mtb"]["meta_until"] > time.time() + 9 * 60,
           "id None on a picture-live row: a MISS (still live, its back-off 10 min) - never an offline vote")
        ok(h.rows["mtc"]["live"] is True and h.rows["mtc"]["meta_k"] == 1, "{} (an error outside the plugin's call): a miss too")
        before = len(calls)
        h.meta_t.clear()
        for _ in range(3):
            h._meta_step()
        ok(not [c for c in calls[before:] if c[1] in ("mta", "mtb", "mtc")], "<= 1 call per row per META_S (none again so soon)")
        # 3 misses in a row across rows -> paused 15 min
        h.meta_st.update(state="ok", until=0.0, fails=0)
        for lg in ("mtb", "mtc", "mx0"):
            h._meta_apply(lg, {}, time.time())
        ok(h.meta_st["state"] == "paused" and h.meta_st["until"] - time.time() >= 14 * 60 and h._status(time.time())["meta"] == "paused",
           "3 misses in a row: the titles pause 15 min (status paused)")
        n_p = len(calls)
        h.meta_t.clear()
        h._meta_step()
        ok(len(calls) == n_p, "no title call while paused")
        # a miss never ends a stream: the picture alone decides
        h.meta_st.update(state="ok", until=0.0, fails=0)
        cdn.set(mtb="live")
        h._round(first=True)
        ok(h.rows["mtb"]["live"] is True and not h.rows["mtb"]["ended_at"], "rows with misses stay live while the picture says live")
    # no streamlink -> no titles, status setup, pictures still checked
    with _env(YTA_LIVE_NO_STREAMLINK="1"):
        h2 = LH.Hunter("page")
        t0 = time.time()
        with _patched(S, meta_refresh=counting):
            c0 = len(calls)
            h2._round(first=True)
            ok(len(calls) == c0 and h2._status(time.time())["meta"] == "setup" and len(cdn.hits(since=t0)) >= 4,
               "YTA_LIVE_NO_STREAMLINK=1: no title call, status setup - the pictures are still checked")
    v = h.view("gta6")
    r1 = next((r for r in v["rows"] if r["login"] == "mta"), {})
    ok(r1.get("display") == "M1Real" and r1.get("category") == "Grand Theft Auto VI" and "moff" not in {r["login"] for r in v["rows"]},
       "the view: the metadata's author replaces the display name; offline rows are not live rows")
    # a stream id with an EMPTY title (streamlink accepts ""): asked again after META_S - never after every picture (all 6 a minute)
    h3 = LH.Hunter("page")
    t_e = time.time()
    h3.rows["etitle"] = dict(LH._new_row(), live=True, since=t_e - 60)
    h3._meta_apply("etitle", {"id": "123", "title": "", "category": "Grand Theft Auto VI", "author": "E"}, t_e)
    ok("etitle" not in h3._meta_due(t_e + 5) and "etitle" not in h3._meta_due(t_e + 30) and "etitle" in h3._meta_due(t_e + LH.meta_s() + 1),
       "a stream id with an empty title: its next title call only after META_S (once per 10 minutes, as for any row)")
    cdn.set(mta="offline", mtb="offline", mtc="offline", **{f"mx{k}": "offline" for k in range(8)})


# ============================================================================================ 5. the chat (HuntChat) - units + FakeIRC
class _Sock:
    def __init__(self):
        self.out = []

    def sendall(self, b):
        self.out.append(b.decode("utf-8").rstrip("\r\n"))

    def close(self):
        pass


def _hc_join(c, lg, now):
    """a JOIN sent + its echo (the unit tests' fake server)"""
    with c.mlock:
        c.pending[lg] = now
    c._handle(f":{c.nick}!{c.nick}@{c.nick}.tmi.twitch.tv JOIN #{lg}", now)


def s5_units():
    section("5a. the chat's counting + rates + pacer (units, a fake clock)")
    with _env(YTA_HUNT_MIN_S="60"):
        c = LH.HuntChat()
    T = 1_800_000_000.0                                   # (a whole minute: 30,000,000 x 60)
    _hc_join(c, "rate", T - 30)
    for m in range(16):                                   # 10 minutes of 30 a minute from 10 chatters, then 6 minutes of 90
        n = 30 if m < 10 else 90
        for k in range(n):
            u = f"chatter{k % 10}"
            tag = "@badge-info=;color=#FF0000;display-name=X " if k % 7 == 0 else ""
            c._handle(f"{tag}:{u}!{u}@{u}.tmi.twitch.tv PRIVMSG #rate :hello there {k}", T + m * 60 + 1 + k * 0.5)
        for b in ("nightbot", "streamelements"):
            c._handle(f":{b}!{b}@{b}.tmi.twitch.tv PRIVMSG #rate :a bot line", T + m * 60 + 2)
        c._handle(":chatter1!chatter1@chatter1.tmi.twitch.tv PRIVMSG #rate :!points", T + m * 60 + 3)
        c._handle(":someone!someone@someone.tmi.twitch.tv PRIVMSG #notjoined :hi", T + m * 60 + 3)
    r = c.rates("rate", T + 16 * 60 + 1)
    ok(r["cpm"] == 90.0 and r["chatters"] == 10, f"cpm = the mean of the last 5 whole minutes (90), 10 distinct chatters - bots, "
                                               f"!commands and a room never joined not counted ({r})")
    ok(r["minutes"] == 16 and r["g"] == round(92 / 32, 2) and r["trend"] == "up",
       f"growth = (cpm + 2) / (the mean of [-15, -10) + 2) = 2.88 after 16 minutes, trend up ({r['g']})")
    r5 = c.rates("rate", T + 5 * 60 + 1)
    ok(r5["cpm"] == 30.0 and r5["g"] is None and r5["trend"] == "new", "under 15 minutes: no growth yet, trend new (measuring)")
    for m in range(16, 21):
        for k in range(90):
            c._handle(f":chatter{k % 10}!x@x PRIVMSG #rate :x", T + m * 60 + 1 + k * 0.5)
    r21 = c.rates("rate", T + 21 * 60 + 1)
    ok(r21["minutes"] == 21 and r21["g"] == round(92 / (2 + (30 * 9 + 90) / 10), 2),
       f"after 20 minutes the growth compares [-20, -10) ({r21['g']})")
    dump = json.dumps({k: (v if not isinstance(v, set) else sorted(v)) for k, v in c.ch["rate"].items() if k != "sets"}, default=str)
    ok("hello" not in dump and "chatter" not in dump and all(isinstance(h_, int) for s_ in c.ch["rate"]["sets"].values() for h_ in s_),
       "nothing of a message is kept: counts + 64-bit hashes of the senders (memory only)")
    ex = c.export("rate", T + 21 * 60 + 1)
    ok(ex and len(ex["ring"]) == LH.RING and "chatter" not in json.dumps(ex), "the ring for state.json: 30 counts only")
    with _env(YTA_HUNT_MIN_S="60"):
        c2 = LH.HuntChat()
    c2.load("rate", ex)
    _hc_join(c2, "rate", T + 21 * 60 + 5)
    for k in range(90):
        c2._handle(f":chatter{k % 10}!x@x PRIVMSG #rate :x", T + 22 * 60 + 1 + k * 0.5)
    rr = c2.rates("rate", T + 23 * 60 + 1)
    ok(rr["minutes"] >= 20 and rr["g"] is not None, f"a ring loaded back (a studio restart): the growth goes on ({rr['minutes']} min)")
    # the console's --chat N with the page's ring loaded (state.json): only the minutes from its own JOIN on count
    with _env(YTA_HUNT_MIN_S="60"):
        cr = LH.HuntChat()
    T2 = T + 3600
    cr.load("busy", {"ring": [100] * LH.RING, "ring_t0": int(T2 // 60) - LH.RING, "min_s": 60.0})
    _hc_join(cr, "busy", T2)
    for k in range(10):
        cr._handle(f":u{k}!u{k}@u{k}.tmi.twitch.tv PRIVMSG #busy :hi", T2 + 1 + k)
    rw = cr.raw("busy", T2 + 60)
    ok(rw == {"cpm": 10.0, "chatters": 10}, f"--chat N after a ring of 100 a minute was loaded: 10 messages in the minute since its "
                                            f"JOIN = 10 a minute ({rw})")
    # NOTICE: a closed room by its TEXT (no tags = no msg-id); the connection goes on
    _hc_join(c, "closed", T)
    ret = c._handle(":tmi.twitch.tv NOTICE #closed :This channel does not exist or has been suspended.", T + 1)
    ret2 = c._handle(":tmi.twitch.tv NOTICE #other :Some other notice.", T + 1)
    ok(ret is None and ret2 is None and "closed" in c.gone and "closed" not in c.rooms() and "rate" in c.rooms() and "other" not in c.gone,
       "an untagged 'suspended' NOTICE: that room is gone (left, never joined again) - the others and the connection go on")
    # the pacer on a fake clock: 30 wanted -> <= 25 rooms, >= 1.5 s apart, <= 5 in any 10 s
    with _env(YTA_HUNT_MIN_S="60"):
        p = LH.HuntChat()
    p.sock, p.state = _Sock(), "ok"
    p.want([f"room{k:02d}" for k in range(30)])
    sent, t = [], 0.0
    while t < 120:
        t += 0.25
        n0 = len(p.sock.out)
        p._tick(T + t)
        for ln in p.sock.out[n0:]:
            sent.append((t, ln))
            if ln.startswith("JOIN #"):
                p._handle(f":{p.nick}!{p.nick}@{p.nick}.tmi.twitch.tv JOIN {ln[5:]}", T + t)
    ts = [x[0] for x in sent]
    win = max((sum(1 for y in ts if x <= y < x + 10) for x in ts), default=0)
    ok(len(p.rooms()) == LH.MAX_JOINED and all(ln.startswith("JOIN #room") for _, ln in sent) and len(sent) == LH.MAX_JOINED,
       f"30 live rows wanted: {LH.MAX_JOINED} rooms joined, one channel per JOIN")
    ok(all(b - a >= 1.5 for a, b in zip(ts, ts[1:])) and win <= 5, f"JOINs >= 1.5 s apart, <= 5 in any 10 s (most in 10 s: {win})")
    p.want([f"room{k:02d}" for k in range(3)])
    n0 = len(p.sock.out)
    for k in range(200):
        p._tick(T + 130 + k * 0.5)
    parts = [ln for ln in p.sock.out[n0:] if ln.startswith("PART #")]
    ok(len(parts) == 22 and len(p.rooms()) == 3, "rooms no longer wanted are left (PART), through the same pacer")
    try:
        p.send("PRIVMSG #room00 :hi")
        posted = True
    except PermissionError:
        posted = False
    ok(not posted, "HuntChat cannot post: send() refuses PRIVMSG (the watcher's whitelist)")


def s5_chat(cdn, irc):
    section("5b. the chat against FakeIRC (one anonymous connection, tags off, pacing, rates, RECONNECT, a closed room, PART)")
    reset_hunt()
    rooms = ["crate", "cbee", "ccee", "cdee", "ceee", "cgone"]
    seeds_write([seed(lg) for lg in rooms + ["coff"]])
    fslug = fake_watch("cfarm", "cfarm", chat_per_min=55)
    cdn.set(coff="offline", cfarm="live", **{lg: "live" for lg in rooms})
    meta_write("crate", {"id": "77", "title": "GTA 6 police chases - 5 stars", "category": "Grand Theft Auto VI", "author": "Crate"})
    with _env(YTA_LIVE_IRC=f"127.0.0.1:0,{irc.ports['plain']}", YTA_HUNT_MIN_S="1"):
        h = LH.Hunter("page")
        h.ctxs["gta6"] = time.time()
        t_start = time.time()
        try:
            h._round(first=True)
            c = h.chat
            ok(c is not None and h._chat_on() and wait_for(lambda: c.state == "ok" or None, 15), "a live row on the list: the chat connects")
            ok(wait_for(lambda: "crate" in c.rooms() or None, 10), "the best pre-score (a title that fits an idea) is joined first")
            t0 = int(time.time()) + 1.5
            irc.add("crate", t0, t0, [(0.5, "rate", {"per_min": 30, "minutes": 10, "users": 10, "min_s": 1, "bots": 3, "cmds": 2}),
                                      (10.5, "rate", {"per_min": 90, "minutes": 6, "users": 10, "min_s": 1, "bots": 3, "cmds": 2})])
            ok(wait_for(lambda: len(c.rooms()) == len(rooms) or None, 25), f"every live row not farmed is joined ({len(c.rooms())})")
            conn = next((x for x in irc.conns if x.t_open >= t_start and x.nick and x.got and "CAP" in x.got[0]), None)
            got = list(conn.got) if conn else []
            jt = [t for t, ln in zip(conn.got_t, conn.got) if ln.startswith(("JOIN", "PART"))] if conn else []
            win = max((sum(1 for y in jt if x <= y < x + 10) for x in jt), default=0)
            ok(got[:3] == ["CAP REQ :twitch.tv/commands", "PASS SCHMOOPIIE", f"NICK {conn.nick}"] and conn.caps == ["twitch.tv/commands"],
               "the login: CAP REQ :twitch.tv/commands only (no tags), PASS SCHMOOPIIE, NICK justinfan<digits>")
            ok(all(b - a >= 1.45 for a, b in zip(jt, jt[1:])) and win <= 5, f"JOINs >= 1.5 s apart and <= 5 in any 10 s (got_t; most in 10 s: {win})")
            ok(not any(ln in ("JOIN #cfarm", "JOIN #coff") for ln in got), "never a JOIN for a farmed row or an offline one")
            fj = next((ln for ln in got if ln.startswith("JOIN #")), None)
            ok(fj == "JOIN #crate", f"...and the best pre-score's JOIN went out first ({fj})")
            end = t0 + 0.5 + 16 + 1.2
            while time.time() < end:
                time.sleep(0.2)
            r = c.rates("crate")
            ok(r["cpm"] is not None and 84 <= r["cpm"] <= 92 and r["chatters"] == 10 and r["trend"] == "up" and r["g"] and 2.3 <= r["g"] <= 3.3,
               f"30 a minute for 10 minutes, then 90: cpm ~90, 10 chatters, growth ~2.9, trend up ({r})")
            v = h.view("gta6")
            row = next((x for x in v["rows"] if x["login"] == "crate"), {})
            ok(row.get("chat") == "ok" and row.get("trend") == "up" and row.get("score") and
               any(ch["k"] == "rising" for ch in row.get("chips") or []), f"the view: the row's chat speed, its trend and a 'rising' chip "
                                                                          f"(score {row.get('score')})")
            fr = next((x for x in v["rows"] if x["login"] == "cfarm"), {})
            ok(fr.get("chat") == "farming" and fr.get("cpm") == 55 and fr.get("score") is None and v["rows"][0]["login"] == "cfarm",
               "a farmed row: pinned on top, no score, its chat speed from its watch's beat.json")
            # the console's view of the page's last round (check --json: no chat of its own) = the page's chat numbers, chips, score
            h.write_state()
            sr = ((jout(open(os.path.join(HUNT_D, "state.json"), encoding="utf-8").read()).get("rows") or {}).get("crate") or {}).get("rates") or {}
            hc = LH.Hunter("oneshot")
            hc.restore()
            hc.writes = False
            vc = hc.view("gta6")
            rc_ = next((x for x in vc["rows"] if x["login"] == "crate"), {})
            ro_c = next((x for x in LH.roster() if x["login"] == "crate"), {})
            pre_c = LH.pre_score(hc._score_in(ro_c, hc.rows["crate"]), "gta6", LH.settings(), time.time())
            ok(sr.get("chat") == "ok" and sr.get("cpm") and rc_.get("chat") == "ok" and rc_.get("cpm") == sr["cpm"]
               and rc_.get("chatters") == sr.get("chatters") and rc_.get("growth") == sr.get("g") and rc_.get("trend") == "up"
               and any(ch["k"] == "rising" for ch in rc_.get("chips") or []) and (rc_.get("score") or 0) >= pre_c + 20
               and vc["status"]["chat"] == "ok", f"the console's view of the page's state: the page's chat speed, chatters, growth, trend, "
                                                 f"'rising' chip and score (state.json keeps the numbers - {rc_.get('cpm')}/min, score "
                                                 f"{rc_.get('score')} vs {pre_c} without the chat)")
            # a row live since the last ranking is not in the chat's set yet: "measuring" - "too many live at once" only when ranked out
            with h.lock:
                h.rows["coff"].update(live=True, since=time.time(), checked=time.time())
            r_new = next((x for x in h.view("gta6")["rows"] if x["login"] == "coff"), {})
            h.ranked_out = {"coff"}
            r_out = next((x for x in h.view("gta6")["rows"] if x["login"] == "coff"), {})
            h.ranked_out = set()
            with h.lock:
                h.rows["coff"].update(live=False, since=None)
            ok(r_new.get("chat") == "measuring" and r_out.get("chat") == "off",
               "a row that went live mid-round: 'measuring the chat' - 'chat not read (too many live at once)' only when the rooms were full")
            ok(conn.tags() is False and conn.tx > 20 and conn.tx_tagged == 0, f"no tags asked for: every line arrived untagged "
                                                                               f"({conn.tx} lines)")
            # RECONNECT -> the rooms again, paced
            n_conns = len(irc.conns)
            t_rc = time.time()
            for x in irc.conns:
                if x.alive:
                    x.send(":tmi.twitch.tv RECONNECT")
            ok(wait_for(lambda: len(irc.conns) > n_conns and len(c.rooms()) == len(rooms) or None, 30),
               "RECONNECT: a new connection, every room joined again")
            nc = irc.conns[-1]
            jt2 = [t for t, ln in zip(nc.got_t, nc.got) if ln.startswith("JOIN")]
            win2 = max((sum(1 for y in jt2 if x <= y < x + 10) for x in jt2), default=0)
            ok(len(jt2) == len(rooms) and all(b - a >= 1.45 for a, b in zip(jt2, jt2[1:])) and win2 <= 5,
               f"...through the pacer (>= 1.5 s apart, <= 5 in 10 s; {time.time() - t_rc:.0f} s)")
            # a closed room (Twitch's untagged NOTICE text) -> gone for that room only
            irc.add("cgone", time.time(), time.time(), [(0.1, "suspended", {})])
            ok(wait_for(lambda: "cgone" in c.gone or None, 10) and c.state == "ok" and "crate" in c.rooms(),
               "a 'does not exist or has been suspended' NOTICE: that room is gone, the connection and the other rooms stay")
            ok(next((x for x in h.view("gta6")["rows"] if x["login"] == "cgone"), {}).get("chat") == "gone", "the row says its chat is gone")
            # PART when a row ends (the picture offline twice) or is farmed
            cdn.set(cbee="offline")
            h._round(first=True)
            h._round(first=True)
            sl2 = fake_watch("ccee", "ccee")
            h._round(first=True)
            ok(wait_for(lambda: {"cbee", "ccee"}.isdisjoint(c.rooms()) or None, 15)
               and {"PART #cbee", "PART #ccee"} <= set(irc.conns[-1].got), "PART when a row ends or is farmed")
            shutil.rmtree(os.path.join(LW.PROJ, sl2), ignore_errors=True)
            allowed = ("CAP ", "PASS ", "NICK ", "JOIN #", "PART #", "PONG ", "PING ")
            lines = [ln for x in irc.conns for ln in x.got]
            ok(lines and all(ln.startswith(allowed) for ln in lines), f"the fake got nothing but CAP / PASS / NICK / JOIN / PART / PONG / PING "
                                                                   f"({len(lines)} lines)")
            h.write_state()
            blob = ""
            for dp, _, fs in os.walk(HUNT_D):
                for f in fs:
                    with contextlib.suppress(OSError):
                        blob += open(os.path.join(dp, f), "rb").read().decode("utf-8", "replace")
            ok("rate line" not in blob and not re.search(r"chatter\d", blob) and "nightbot" not in blob and "a bot line" not in blob
               and "!points" not in blob and '"chatters"' in blob, "no scripted message text and no chatter name (chatter0-9, nightbot) "
                                                                 "anywhere under the hunter's folder - only the counts (state.json 'chatters')")
        finally:
            h.stop_ev.set()
            h._stop_chat()
            shutil.rmtree(os.path.join(LW.PROJ, fslug), ignore_errors=True)
    ok(wait_for(lambda: all(not x.alive or x.t_close for x in irc.conns[-1:]) or None, 10) or not irc.conns,
       f"the chat closes when the hunter stops ({time.time() - t_start:.0f} s for this section)")
    cdn.set(**{lg: "offline" for lg in rooms + ["cfarm"]})


# ============================================================================================ 6. the score (the design's 4.7 table)
def s6_score():
    section("6. the score: the 4.7 table to the point, the gates, the clip formula, the pre-score, before / after launch")
    from studio import livememory as LM
    seeds_only = [i for i in LM.ideas("gta6") if i["source"] == "seed"]
    now = 1_800_000_000.0
    st = {"lang": "en", "gta_only": True, "my_lang_only": False, "allows_only": False}
    base = {"lang": "en", "stance": "unknown", "farmed_last": None, "farming": None}
    A = dict(base, cpm=420, chatters=310, growth=2.1, title="GTA 6 DAY 1 - POLICE CHASES & 5 STARS", category="Grand Theft Auto VI",
             since=now - 40 * 60, start_seen=True)
    C = dict(base, cpm=40, chatters=35, growth=1.5, title="first time playing GTA 6 - hunting easter eggs", category="Grand Theft Auto VI",
             since=now - 20 * 60, start_seen=True)
    B = dict(base, cpm=1500, chatters=1200, growth=1.0, title="chill", category="Grand Theft Auto VI", since=now - 300 * 60, start_seen=False)
    Dd = dict(B, category="Just Chatting")
    E = dict(C, lang="es")
    sc = {k: LH.score(r, "gta6", st, now, seeds_only, [], True) for k, r in (("A", A), ("B", B), ("C", C), ("D", Dd), ("E", E))}
    ok((sc["A"][0], sc["C"][0], sc["B"][0], sc["E"][0]) == (91, 65, 63, 60), f"scores A 91, C 65, B 63, E 60 "
                                                                             f"({[sc[k][0] for k in 'ACBE']})")
    pa = sc["A"][3]
    ok(abs(pa["C"] - 0.944) < 0.001 and abs(pa["U"] - 0.785) < 0.001 and pa["R"] == 1 and pa["I"] == 0.75 and pa["M"] == 1 and pa["F"] == 1
       and pa["L"] == 1, "row A's parts: C 0.944, U 0.785, R 1, I 0.75, M 1, F 1, L 1")
    ok(sc["A"][1] == [{"k": "idea", "idea": "The best GTA 6 police chases from launch week"}, {"k": "rising", "x": 2.1},
                      {"k": "fresh", "since": now - 2400}], "row A's chips: fits your idea (police chases) · chat x2.1 · started")
    ok([x["k"] for x in sc["C"][1]] == ["idea", "rising", "fresh"] and sc["C"][1][0]["idea"] == "Every hidden easter egg in GTA 6 so far",
       "row C: the easter-egg idea wins the tie with 'first time' (the ideas' order)")
    ok([x["k"] for x in sc["B"][1]] == ["chat", "crowd"], "row B: very busy chat · a big crowd in the chat")
    ok(sc["D"][2] == "game" and sc["D"][3]["M"] == 0 and sc["E"][2] is None, "row D (Just Chatting): folded as another game; E is shown")
    ok(LH.score(dict(B, title=None, category=None), "gta6", st, now, seeds_only, [], True)[2] is None,
       "a row whose title and game are not read yet is never folded as another game (unknown)")
    h = LH.Hunter("oneshot")
    rows = [{"login": k.lower(), "display": k, "farming": None, "cpm": r["cpm"], "since": r["since"], "category": r["category"],
             "title": r["title"], "lang": r["lang"], "stance": "unknown", "_in": r} for k, r in (("B", B), ("E", E), ("D", Dd), ("C", C), ("A", A))]
    other = []
    with _patched(LH, _ideas=lambda: seeds_only, _pins=lambda: []):
        h._rank(rows, other, "gta6", st, now)
    ok([r["login"] for r in rows] == ["a", "c", "b", "e"] and [(o["login"], o["gate"]) for o in other] == [("d", "game")],
       "the order: A, C, B, E - D folded (another game)")
    rp = dict(base, cpm=0, chatters=0, growth=None, title="GTA 6 RP server - day 1", category="Grand Theft Auto VI", since=now - 600,
              start_seen=True)
    rows2 = [{"login": k, "display": k.upper(), "farming": None, "cpm": 0, "since": r["since"], "category": r["category"], "title": r["title"],
              "lang": "en", "stance": "unknown", "_in": r} for k, r in (("rp", rp), ("jc", Dd))]
    other2 = []
    with _patched(LH, _ideas=lambda: seeds_only, _pins=lambda: []):
        h._rank(rows2, other2, "gta6", st, now)
    g2 = {o["login"]: o for o in other2}
    ok(not rows2 and g2.get("rp", {}).get("game_by") == "title" and g2["rp"].get("game_why") and not g2["rp"]["game_why"].startswith("category")
       and g2.get("jc", {}).get("game_by") == "category" and g2["jc"].get("game_why") == "category: Just Chatting",
       f"folded as another game: a GTA VI stream whose TITLE says RP carries why (game_by title: {g2.get('rp', {}).get('game_why')!r}) - "
       f"the page says what its title says, never 'Not GTA 6 right now: Grand Theft Auto VI'")
    ok(LH.score(E, "gta6", dict(st, my_lang_only=True), now, seeds_only, [], True)[2] == "lang"
       and LH.score(A, "gta6", dict(st, allows_only=True), now, seeds_only, [], True)[2] == "allows"
       and LH.score(dict(A, stance="allows"), "gta6", dict(st, allows_only=True), now, seeds_only, [], True)[2] is None
       and LH.score(dict(A, stance="no"), "gta6", st, now, seeds_only, [], True)[2] == "stance",
       "the gates: Only this language, Only streamers who allow clipping, not allowing clipping")
    ok(LH.score(Dd, "gta6", dict(st, gta_only=False), now, seeds_only, [], True)[2] is None and LH.score(Dd, "clip", st, now)[2] is None,
       "GTA 6 only off (and the Stream tab): another game is shown")
    ok(LH.score(A, "clip", st, now)[0] == 93 and LH.score(dict(A, stance="allows"), "gta6", st, now, seeds_only, [], True)[0] == 96,
       "the Stream tab: 40 C + 20 U + 20 R + 10 F + 10 L = 93; allows clipping +5")
    ok(LH.score(dict(A, farmed_last=now - 4 * 3600), "gta6", st, now, seeds_only, [], True)[0] == 96
       and LH.score(dict(A, farmed_last=now - 3600), "gta6", st, now, seeds_only, [], True)[0] == 81
       and LH.score(dict(A, farming="x-live-1"), "gta6", st, now, seeds_only, [], True)[0] is None,
       "farmed before: +5 (>= 3 h ago), -10 (< 3 h ago), farming now: no score")
    ok(LH.pre_score(A, "gta6", st, now, seeds_only, [], True) == 36 and LH.pre_score(B, "gta6", st, now, seeds_only, [], True) == 18,
       "the pre-score (who gets a chat room): the same formula without the chat parts (A 36, B 18)")
    ok(LH.game_fit("GTA 6 day 1", "", True) == (0.5, None) and LH.game_fit("GTA 6 RP server", "Grand Theft Auto VI", True)[0] == 0
       and LH.game_fit("chill", "Grand Theft Auto V", True)[0] == 0, "after launch: no category = half; RP refused; GTA V = another game")
    ok(LH.game_fit("rehearsal", "Grand Theft Auto V", False) == (1.0, None) and LH.game_fit("talk", "Grand Theft Auto VI", False) == (0.5, None)
       and LH.game_fit("GTA 6 leaks", "Grand Theft Auto V", False)[0] == 0 and LH.game_fit("x", "Just Chatting", False)[0] == 0,
       "before launch: GTA V 1 (the rehearsal), GTA VI 0.5 (talk), a leak 0")
    with _env(YTA_GTA6_TODAY="2026-11-17"):
        ok(LH.score(dict(B, category="Grand Theft Auto V"), "gta6", st, now, seeds_only, [])[3]["M"] == 1,
           "a test day before the unlock (11-17): M counts GTA 5")
    ok(LH.fit("GTA 6 heist gone wrong", seeds_only, [])[1] == "idea" and LH.fit("blind playthrough", seeds_only, [])[:2] == (0.5, "angle")
       and LH.fit("blind playthrough", seeds_only, [])[2] == ["blind", "playthrough"], "an angle only: I 0.5 + the matched words")
    own = [dict(i, source="lab") if i["id"] == "first_reactions" else i for i in seeds_only]
    ok(LH.fit(C["title"], own, [])[2] == "Streamers' first reactions to GTA 6" and LH.fit(C["title"], own, [])[0] == 0.75,
       "a tie goes to the member's own idea (+0.25)")
    # the title term = the HIGHER of the idea match and the angle match (the hunter verifier, 2026-11-17: a weak idea match - one
    # word of an idea, I 0.25 - scored below an angle-only title and hid its chip: "GTA 6 story mode playthrough" got no title chip)
    sm = "GTA 6 story mode playthrough"
    f_sm = LH.fit(sm, seeds_only, [])
    ok(f_sm == (0.5, "angle", ["story mode", "playthrough"]),
       f"'{sm}': one word of an idea (Lucia + Jason's 'story' = 0.25) loses to its angle words (0.5) ({f_sm})")
    rs = dict(base, cpm=0, chatters=0, growth=None, title=sm, category="Grand Theft Auto VI", since=None, start_seen=False)
    s_sm = LH.score(rs, "gta6", st, now, seeds_only, [], True)
    ok(s_sm[3]["I"] == 0.5 and s_sm[0] == 26 and s_sm[1] == [{"k": "angle", "words": ["story mode", "playthrough"]}],
       f"...its score takes I 0.5 (26 - with the weak idea it was 22) and shows the title chip 'title: story mode, playthrough' "
       f"({s_sm[0]}, {s_sm[1]})")
    lj = [dict(i, source="lab") if i["id"] == "lucia_jason" else i for i in seeds_only]
    ok(LH.fit(sm, lj, []) == (0.5, "idea", "Lucia and Jason's best moments")
       and LH.score(rs, "gta6", st, now, lj, [], True)[1] == [{"k": "idea", "idea": "Lucia and Jason's best moments"}],
       "a tie (the member's own idea: 0.25 + 0.25 = the angle's 0.5) goes to the idea - its chip shows")
    wk = "GTA 6 together tonight"
    ok(LH.fit(wk, seeds_only, []) == (0.25, "idea", "Lucia and Jason's best moments")
       and LH.score(dict(rs, title=wk), "gta6", st, now, seeds_only, [], True)[1] == [],
       f"'{wk}': a weak idea match with no angle word still counts (I 0.25), with no chip")
    # the two GTA 6 clocks (never the member's local date, gtacue.launched() >= 11-19): the TOOLS' gates (gtacue.gates_open():
    # 2026-11-17 14:45 UTC - the owner: "unlock it now that way we can catch bugs instead of waiting the next day") switch Live now's
    # GTA 6 mode with the watcher's Start and the clip memory, before the game is out; "out" = the release (gtacue.unlocked():
    # 2026-11-18 10:00 UTC) - the page's "comes out" line only
    from studio import gtacue as GC
    U, GT = GC.unlock_ts(), GC.GATES_TS
    g5 = dict(base, cpm=0, chatters=0, growth=None, title="GTA 5 heists tonight", category="Grand Theft Auto V", since=None, start_seen=False)
    g6 = dict(g5, title="GTA 6 day 1", category="Grand Theft Auto VI")

    def at(t, day):
        rows_ = [{"login": k, "display": k, "farming": None, "cpm": 0, "since": None, "category": r["category"], "title": r["title"],
                  "lang": "en", "stance": "unknown", "_in": r} for k, r in (("gfive", g5), ("gsix", g6))]
        other_ = []
        with _env(YTA_GTA6_NOW=str(t), YTA_GTA6_TODAY=day), _patched(LH, _ideas=lambda: seeds_only, _pins=lambda: []):
            h._rank(rows_, other_, "gta6", st, now)
            return (GC.launched(), LH._launch(), LH.game_fit(g5["title"], g5["category"]), LH.game_fit(g6["title"], g6["category"]),
                    [r["login"] for r in rows_], [(o["login"], o["gate"]) for o in other_])
    closed, opened, post = at(GT - 2.75 * 3600, "2026-11-17"), at(GT + 900, "2026-11-17"), at(U + 2 * 3600, "2026-11-18")
    ok(time.gmtime(U)[:5] == (2026, 11, 18, 10, 0) and time.gmtime(GT)[:5] == (2026, 11, 17, 14, 45),
       f"the two clocks: gtacue.unlock_ts() = 2026-11-18 10:00 UTC, gtacue.GATES_TS = 2026-11-17 14:45 UTC ({time.gmtime(U)[:5]}, "
       f"{time.gmtime(GT)[:5]})")
    ok(closed == (False, {"launched": False, "out": False, "date": "2026-11-19"}, (1.0, None), (0.5, None), ["gfive", "gsix"], []),
       f"11-17 12:00 UTC (before the gates): Live now's rehearsal - GTA 5 = 1, GTA VI = 0.5 (talk), both shown - as before ({closed})")
    ok(opened == (False, {"launched": True, "out": False, "date": "2026-11-19"}, (0.0, "category: Grand Theft Auto V"), (1.0, None),
                  ["gsix"], [("gfive", "game")]),
       f"11-17 15:00 UTC (the gates open, the game not out): Live now's GTA 6 mode - GTA VI = 1, GTA 5 folded as another game; "
       f"launched (the gate) but not out (the 'comes out' line) ({opened})")
    ok(post == (False, {"launched": True, "out": True, "date": "2026-11-19"}, (0.0, "category: Grand Theft Auto V"), (1.0, None), ["gsix"],
                [("gfive", "game")]),
       f"11-18 12:00 UTC = 04:00 for a member in UTC-8 (their local date: launched() still False): the GTA 6 mode, launched + out ({post})")


# ============================================================================================ 7. the routes + Farm it (Flask test client)
def s7_api(cdn):
    section("7. the routes + Farm it (Flask's test client, LW.start patched - no watch starts)")
    reset_hunt()
    from app import server as SV
    c = SV.app.test_client()
    seeds_write([seed("fone"), seed("ftwo", stance="forbids", src="https://x.example/rules", checked="2026-11-17")])
    r = c.post("/api/livehunt/add", json={"channel": "https://www.twitch.tv/fthree", "lang": "es"})
    ok(r.status_code == 200 and (r.get_json() or {}).get("login") == "fthree", "POST /api/livehunt/add: on the list")
    for chan, code in (("", "empty"), ("https://kick.com/x", "kick"), ("https://www.twitch.tv/videos/123456789", "vod_link"),
                       ("fthree", "already")):
        r = c.post("/api/livehunt/add", json={"channel": chan})
        ok(r.status_code == 400 and (r.get_json() or {}).get("code") == code, f"add {chan!r}: 400 {code}")
    ok((c.post("/api/livehunt/add", json={"channel": "fthree"}).get_json() or {}).get("name") == "fthree", "already: the name for the page")
    r = c.post("/api/livehunt/s/fthree/mark", json={"stance": "allows", "rights": "client"})
    ok(r.status_code == 200 and LH.mine()["marks"]["fthree"]["stance"] == "allows", "POST .../mark: the member's own mark")
    ok(c.post("/api/livehunt/s/fthree/mark", json={"stance": "maybe"}).status_code == 400, "a mark that is no stance: 400")
    r = c.post("/api/livehunt/settings", json={"lang": "es", "my_lang_only": True})
    ok(r.status_code == 200 and LH.settings()["lang"] == "es" and LH.settings()["my_lang_only"] is True, "POST /api/livehunt/settings")
    ok(c.post("/api/livehunt/settings", json={"lang": "xx"}).status_code == 400, "a language outside the list: 400")
    c.post("/api/livehunt/settings", json={"lang": "en", "my_lang_only": False})
    ok(c.delete("/api/livehunt/s/fone").status_code == 200 and "fone" not in {x["login"] for x in LH.roster()}
       and c.post("/api/livehunt/s/fone/show").status_code == 200 and "fone" in {x["login"] for x in LH.roster()},
       "DELETE (a shared row: hidden) + show again")
    ok(c.delete("/api/livehunt/s/NOPE!").status_code == 404 and c.delete("/api/livehunt/s/nobodyhere").status_code == 404,
       "DELETE of a bad name / a name not on the list: 404")
    os.makedirs(os.path.join(HUNT_D, "prev"), exist_ok=True)
    with open(os.path.join(HUNT_D, "prev", "fone.jpg"), "wb") as fh:
        fh.write(cdn.jpeg)
    r = c.get("/api/livehunt/prev/fone.jpg")
    ok(r.status_code == 200 and r.data == cdn.jpeg and r.mimetype == "image/jpeg", "GET /api/livehunt/prev/<login>.jpg: the saved picture")
    r.close()
    ok(c.get("/api/livehunt/prev/..%2fmine.json").status_code == 404 and c.get("/api/livehunt/prev/zz.jpg").status_code == 404
       and c.get("/api/livehunt/prev/nobody.jpg").status_code == 404, "no path traversal, no picture that was never saved (404)")
    cdn.set(fone="live", fthree="live", ftwo="live")
    h = LH.hunter()
    h._round(first=True)
    d = c.get("/api/livehunt?ctx=gta6&list=1").get_json() or {}
    ok({"max", "live_watches", "free_gb", "floor_gb", "list", "rows", "other", "status", "limits"} <= set(d) and d["max"] == LW.MAX_WATCHES,
       "GET /api/livehunt: the view carries max / live_watches / free_gb / floor_gb + the list (list=1)")
    ok(any(o["login"] == "ftwo" and o["gate"] == "stance" for o in d.get("other") or []) and
       not any(x["login"] == "ftwo" for x in d.get("rows") or []), "a cited 'forbids' stance: folded (never a Farm it)")
    ok(h.chat is not None and "ftwo" not in h.chat.wanted and {"fone", "fthree"} <= set(h.chat.wanted),
       "...and it takes no chat room (only streamers who may be farmed are measured)")
    lst = {x["login"]: x for x in d.get("list") or []}
    ok(lst.get("fthree", {}).get("source") == "mine" and lst.get("fone", {}).get("seen_live") is True, "the list: sources, seen live")
    ok(c.get("/api/livehunt?ctx=clip").status_code == 200, "GET ?ctx=clip")
    # Farm it = POST /api/live/start, via "hunt"
    calls = []
    with _patched(LW, start=lambda slug, say=print: calls.append(slug) or 4242):
        r = c.post("/api/live/start", json={"channel": "fone", "rights": "program", "game": "gta6", "via": "hunt"})
        j = r.get_json() or {}
        if j.get("slug"):
            SLUGS.add(j["slug"])
        ok(r.status_code == 200 and j.get("slug") and LW.wjson(j["slug"]).get("via") == "hunt" and calls == [j.get("slug")],
           f"Farm it: POST /api/live/start {{via: hunt}} -> watch.json via hunt ({j.get('slug')})")
        r = c.post("/api/live/start", json={"channel": "fone", "rights": "program", "game": "gta6"})
        if (r.get_json() or {}).get("slug"):
            SLUGS.add(r.get_json()["slug"])
        ok(r.status_code == 200 and "via" not in LW.wjson(r.get_json()["slug"]), "the card's own Start: no via")
        c.post("/api/livehunt/s/fthree/mark", json={"stance": "no"})
        r = c.post("/api/live/start", json={"channel": "fthree", "rights": "own", "game": "gta6", "via": "hunt"})
        ok(r.status_code == 400 and (r.get_json() or {}).get("code") == "hunt_no", "the member marked it 'not allowed': 400 hunt_no")
        r = c.post("/api/live/start", json={"channel": "ftwo", "rights": "program", "game": "gta6", "via": "hunt"})
        ok(r.status_code == 400 and (r.get_json() or {}).get("code") == "hunt_no", "the shared list cites 'forbids' (no own mark): hunt_no")
        with _env(YTA_LIVE_FREE_GB_FAKE="5"):
            r = c.post("/api/live/start", json={"channel": "fone", "rights": "program", "game": "gta6", "via": "hunt"})
            ok(r.status_code == 400 and (r.get_json() or {}).get("code") == "disk", "under the disk floor + 4 GB: disk")
            d = c.get("/api/livehunt?ctx=gta6").get_json() or {}
            ok(d.get("free_gb") == 5.0 and d.get("floor_gb") == LW.FLOOR_GB, "the view says the free disk + the floor")
        fakes = [fake_watch(f"max{k}", f"maxlive{k}") for k in range(LW.MAX_WATCHES)]
        r = c.post("/api/live/start", json={"channel": "fone", "rights": "program", "game": "gta6", "via": "hunt"})
        ok(r.status_code == 409 and (r.get_json() or {}).get("code") == "max_watches", "6 live watches: 409 max_watches")
        d = c.get("/api/livehunt?ctx=gta6").get_json() or {}
        ok(d.get("live_watches", 0) >= LW.MAX_WATCHES, f"the view counts the live watches ({d.get('live_watches')})")
        for s_ in fakes:
            shutil.rmtree(os.path.join(LW.PROJ, s_), ignore_errors=True)
    d = c.get("/api/livehunt?ctx=gta6").get_json() or {}
    fr = next((x for x in d.get("rows") or [] if x["login"] == "fone"), {})
    ok(fr.get("farming") and fr.get("chat") == "farming" and d["rows"][0]["login"] == "fone",
       "the farmed row shows Farming, pinned on top (its watch is on)")
    r = c.post("/api/livehunt/check", json={"ctx": "gta6"})
    r2 = c.post("/api/livehunt/check", json={"ctx": "gta6"})
    ok(r.status_code == 200 and r2.status_code == 429 and (r2.get_json() or {}).get("code") == "too_soon", "Check now; again at once: 429 too_soon")
    h.stop()
    for s_ in [x for x in SLUGS if x.startswith("fone-live-")]:
        shutil.rmtree(os.path.join(LW.PROJ, s_), ignore_errors=True)   # (this section's Farm it watches: never farmed rows later)
    cdn.set(fone="offline", fthree="offline", ftwo="offline")


# ============================================================================================ 8. the lifecycle
def s8_life(cdn, irc):
    section("8. the lifecycle: a heartbeat starts both threads, idle = no request at all, a heartbeat resumes, restore, the console, "
            "the log records of the page server")
    with _env(YTA_HUNT_MIN_S="1"):
        _s8_life(cdn, irc)
    _s8_logs()


LOG_CHILD = r'''
import logging, sys
sys.path.insert(0, %(root)r)
from studio import livehunt as LH
if sys.argv[1] == "beat":                                 # (the page server: a Live now heartbeat starts the hunter's round thread)
    LH.Hunter._loop = lambda self: None                   # (a round that does nothing here: nothing is fetched)
    LH.Hunter("page").beat("gta6")
else:                                                     # (the console: python -m studio.livehunt list)
    LH.main(["list"])
PL = "https://video-weaver.fra05.hls.ttvnw.net/v1/playlist/%(sig)s.m3u8"
HOST = "HTTPSConnectionPool(host='video-edge-c2a4d8.fra05.abs.hls.ttvnw.net', port=443) from 81.2.3.4"
logging.getLogger("streamlink.stream.hls").warning("Reloading failed: Unable to open URL: %%s", PL)   # (no handler: lastResort)
logging.basicConfig(level=logging.WARNING, format="%%(name)s: %%(message)s", stream=sys.stderr)
logging.getLogger("urllib3.connectionpool").warning("Retrying (Retry(total=2)) after connection broken by '%%r': %%s", HOST,
                                                     "/v1/segment/%(sig)s.ts")   # (a root handler made later: urllib3's NullHandler
print("STDOUT", type(sys.stdout).__name__, "https://example.com/keep?this=1", flush=True)   # alone would eat this line)
'''


def _s8_logs():
    """the hunter runs as a THREAD of the page server, whose studio_server.log tail goes into every bug report - that process never
    called livescrub.install(): a streamlink or urllib3 log line there (a title call's future error, a resolve) went in unmasked
    (2026-11-17 review of the fixes, finding 4). The hunter's thread start and `livehunt main` mask every log record of their
    process - without touching its stdout (the server's own prints, check --json)"""
    sig = "CpkF" + "Hj4" * 14 + "QZ"
    script = os.path.join(TMP, "hunt_logs_child.py")
    with open(script, "w", encoding="utf-8") as fh:
        fh.write(LOG_CHILD % {"root": ROOT, "sig": sig})
    secrets = (sig, sig[:24], "/v1/playlist", "/v1/segment", "fra05", "81.2.3.4")
    for how, what in (("beat", "the page server's hunter thread"), ("main", "python -m studio.livehunt")):
        rc, out = py(script, how, timeout=90)
        leaks = [s for s in secrets if s in out]
        ok(rc == 0 and "Reloading failed" in out and "Retrying" in out and not leaks
           and "STDOUT TextIOWrapper https://example.com/keep?this=1" in out,
           f"{what}: streamlink's / urllib3's log records masked (no signed path, no IP: {leaks[:3]}) - its prints untouched "
           f"({[x for x in out.splitlines() if x.startswith('STDOUT')][:1] or out[-200:]})")


@contextlib.contextmanager
def beating(h, ctx="gta6", every=0.5):
    """the page's heartbeat while the block runs (the hunter idles IDLE_S after the last one)"""
    stop = threading.Event()

    def run():
        while not stop.is_set():
            h.beat(ctx)
            stop.wait(every)
    th = threading.Thread(target=run, daemon=True)
    th.start()
    try:
        yield
    finally:
        stop.set()
        th.join(5)


def _s8_life(cdn, irc):
    reset_hunt()
    seeds_write([seed(lg) for lg in ("lone", "ltwo", "lthree")])
    cdn.set(lone="live", ltwo="live", lthree="offline")
    idle = float(os.environ["YTA_HUNT_IDLE_S"])
    h = LH.Hunter("page")
    t0 = time.time()
    names = lambda: {t.name for t in threading.enumerate() if t.is_alive()}          # noqa: E731
    with beating(h):
        ok(wait_for(lambda: {"livehunt-round", "livehunt-chat"} <= names() or None, 15), "a heartbeat starts the round thread and the chat thread")
        ok(wait_for(lambda: h.chat is not None and set(h.chat.rooms()) == {"lone", "ltwo"} or None, 15), "the chat joined the 2 live rows")
        run_seen = h.run_at
        bp = os.path.join(HUNT_D, "beat.json")
        b = wait_for(lambda: jout(open(bp, encoding="utf-8").read()) if os.path.exists(bp) else None, 5) or {}
        ok(b.get("pid") == os.getpid() and b.get("on") and b.get("ctx") == "gta6", "beat.json: pid, on, ctx")
        rc, out = py("-m", "studio.livehunt", "check", "--fresh", "--json")     # (the console never writes while the page's hunter runs)
        dd = jout(out)
        ok(rc == 0 and dd.get("running") is True and dd.get("reused") is True, "the console sees the page's hunter (beat.json fresh): "
                                                                              "its view, no check of its own")
        st = jout(open(os.path.join(HUNT_D, "state.json"), encoding="utf-8").read())
        ok(st.get("mode") == "page", "...and state.json stays the page's (the console wrote nothing)")
    # no heartbeat: idle after IDLE_S - then no request at all, the chat closes
    conns = [x for x in irc.conns if x.t_open >= t0]
    ok(wait_for(lambda: not h.running() or None, idle + 10), f"no heartbeat for {idle:.0f} s: the hunter idles")
    t2 = time.time()
    time.sleep(3 * idle)
    ok(not cdn.hits(since=t2), f"no picture request during 3 x IDLE_S ({3 * idle:.0f} s)")
    ok(conns and all(x.t_close for x in conns), "the fake saw the chat connection close")
    ok("livehunt-chat" not in names() and "livehunt-round" not in names(), "both threads ended")
    ok(jout(open(os.path.join(HUNT_D, "beat.json"), encoding="utf-8").read()).get("on") is False, "beat.json says off")
    # a new heartbeat resumes
    t3 = time.time()
    with beating(h):
        ok(wait_for(lambda: len(cdn.hits(since=t3)) >= 3 or None, 10) and h.running(), "a new heartbeat: the hunter checks again")
        since = dict((lg, h.rows[lg]["since"]) for lg in ("lone", "ltwo"))
        ok(wait_for(lambda: h.chat is not None and set(h.chat.rooms()) == {"lone", "ltwo"} or None, 15), "...and joins the chats again")
        irc.add("lone", time.time(), time.time(), [(k * 0.05, "msg", {"user": f"v{k % 3}", "text": "hi"}) for k in range(60)])
        time.sleep(3.5)
        h.write_state()
    h.stop()
    # a new Hunter restores since / start_seen / the rings
    h2 = LH.Hunter("page")
    h2.restore()
    ok(all(h2.rows[lg]["since"] == since[lg] and h2.rows[lg]["live"] for lg in since) and h2.rows["lthree"]["live"] is False,
       "a new Hunter restores the rows (since, start_seen, live) from state.json")
    ok(isinstance(h2.rings.get("lone"), dict) and any(isinstance(v, int) and v > 0 for v in h2.rings["lone"]["ring"]),
       "...and the chat's count rings (a studio restart keeps the growth)")
    # reopened (the block shown again / a studio restart): the rows from before this run are "stale" - the page greys them and says
    # "Last checked <round_end>" until the first fresh result; checked again in this run -> current
    h2.run_at = time.time()                               # (what beat() sets when it starts a run)
    v2 = h2.view("gta6")
    ok(run_seen >= t0 and v2["rows"] and all(r["stale"] for r in v2["rows"]) and v2.get("round_end"),
       "a heartbeat starts a run (run_at); the restored rows are stale (greyed) and the view says when the last round ended")
    h2._round(first=True)
    v2b = h2.view("gta6")
    ok(v2b["rows"] and not any(r["stale"] for r in v2b["rows"]), "...checked again in this run: current")
    h2._stop_chat()
    with _env(YTA_HUNT_MIN_S="60"):
        h3 = LH.Hunter("page")
        h3.restore()
        c3 = LH.HuntChat()
    ok(c3.load("lone", h3.rings.get("lone")) is False, "a ring made with another 'minute' length is not loaded")
    stp = os.path.join(HUNT_D, "state.json")              # an old state: no live state is kept
    sj = jout(open(stp, encoding="utf-8").read())
    sj["round_at"] = time.time() - 3 * 3600
    with open(stp, "w", encoding="utf-8") as fh:
        json.dump(sj, fh)
    h4 = LH.Hunter("page")
    h4.restore()
    ok(all(h4.rows[lg]["live"] is None and h4.rows[lg]["since"] is None for lg in ("lone", "ltwo")),
       "a state 3 h old keeps no live state (a stream may have ended and started again)")
    cdn.set(lone="offline", ltwo="offline")
    # a state older than FRESH_S (the next morning) on a list over 60: the round counter comes back, so the rotation goes on - every
    # row within 4 rounds - and an odd row gets a fresh start (counter reset alone: rows 61-100 waited as many rounds as the last
    # session ran, ~12 an hour of page time)
    seeds_write([seed(f"rs{k:03d}") for k in range(100)])
    rows_ = {f"rs{k:03d}": dict(LH._new_row(), checked_round=150 + (k % 4), live=False) for k in range(100)}
    rows_["rs001"].update(skip_until=160, odd=3)
    with open(stp, "w", encoding="utf-8") as fh:
        json.dump({"v": 1, "round_at": time.time() - 3 * 3600, "round_end": time.time() - 3 * 3600 + 200, "rounds": 153, "rows": rows_}, fh)
    h6 = LH.Hunter("page")
    h6.restore()
    ros6, picked, first = LH.roster(), set(), set()
    for _ in range(4):
        p = h6._pick(ros6)
        first = first or set(p)
        for lg in p:
            h6.rows.setdefault(lg, LH._new_row())["checked_round"] = h6.rounds
        picked |= set(p)
        h6.rounds += 1
    ok(h6.rounds == 157 and picked == {r["login"] for r in ros6} and "rs001" in first and h6.rows["rs001"]["odd"] == 0,
       f"a state 3 h old, 100 rows: the round counter comes back (153), every row checked within 4 rounds ({len(picked)} of "
       f"{len(ros6)}), the odd row gets a fresh start")
    # beat.json stays fresh through a long gap between two picture checks (2 rows: ROUND_S / 2 apart) - else the console takes the
    # page's hunter for a stopped one and checks (and opens a chat) a second time
    seeds_write([seed("bga"), seed("bgb")])
    cdn.set(bga="offline", bgb="offline")
    hb = LH.Hunter("page")
    bp = os.path.join(HUNT_D, "beat.json")
    with contextlib.suppress(OSError):
        os.remove(bp)                                     # (only this hunter's beat counts)
    ages = []
    with _patched(LH, BEAT_S=0.2), _env(YTA_HUNT_ROUND_S="8", YTA_HUNT_GAP_S="0.1"):
        th = threading.Thread(target=hb._round, kwargs={"first": False}, daemon=True)
        t_hb = time.time()
        th.start()
        end = time.time() + 3.5
        while time.time() < end:
            time.sleep(0.25)
            try:
                b = jout(open(bp, encoding="utf-8").read())
            except OSError:
                continue
            if b.get("pid") == os.getpid() and b.get("on") and float(b.get("t") or 0) >= t_hb - 0.2:   # (this hunter's beat only)
                ages.append(time.time() - float(b.get("t") or 0))
        hb.stop_ev.set()
        th.join(15)
    ok(len(ages) >= 8 and max(ages) < 1.5, f"beat.json stays fresh between two picture checks 4 s apart (the oldest it got: "
                                           f"{max(ages or [99]):.1f} s, {len(ages)} looks)")
    # a round cut short by idle opens no chat afterwards (the round thread past the idle point: no request at all)
    seeds_write([seed("idla"), seed("idlb")])
    cdn.set(idla="live", idlb="live")
    hi = LH.Hunter("page")
    n_c = len(irc.conns)
    hi.th, hi.seen_at = threading.current_thread(), time.time() - 10 * idle     # (as the round thread, no heartbeat for a while)
    try:
        hi._round(first=True)
    finally:
        hi.th = None
    time.sleep(1.0)
    ok(hi.rows["idla"]["live"] is True and "idlb" not in hi.rows and hi.chat is None and len(irc.conns) == n_c,
       "a round cut short by idle (after its first picture): no chat connection opened after that point")
    cdn.set(idla="offline", idlb="offline")


# ============================================================================================ 9. the console
VIEW_KEYS = {"ok", "running", "mode", "first_round", "round_at", "next_at", "list_n", "checked_n", "live_n", "settings", "launch", "max",
             "live_watches", "free_gb", "floor_gb", "ready", "status", "rows", "other", "limits"}
ROW_KEYS = {"login", "display", "url", "preview", "title", "category", "game", "game_why", "lang", "since", "start_seen", "cpm", "chatters",
            "growth", "trend", "chat", "score", "chips", "stance", "stance_src", "rights", "farming", "farmed_before", "source"}


def s9_cli(cdn, irc):
    section("9. the console: list / add / remove / show / mark / settings / check --json / reuse / --fresh / seeds check")
    reset_hunt()
    seeds_write([seed("cseed", lang="fr")])
    cdn.set(cone="live", ctwo="offline", cseed="live")
    meta_write("cone", {"id": "1", "title": "GTA 6 first look", "category": "Grand Theft Auto VI", "author": "Cone"})
    rc, out = py("-m", "studio.livehunt", "add", "cone", "twitch.tv/ctwo", "https://kick.com/x", "--lang", "es")
    ok(rc == 1 and "cone is on your list now" in out and "ctwo is on your list now" in out and "Kick" in out, "add: two names + a refused Kick link")
    rc, out = py("-m", "studio.livehunt", "list", "--json")
    lst = {r["login"]: r for r in jout(out).get("list") or []}
    ok(rc == 0 and lst.get("cone", {}).get("lang") == "es" and lst.get("cseed", {}).get("source") == "seed", "list --json: sources + languages")
    rc, out = py("-m", "studio.livehunt", "mark", "cone", "--stance", "allows", "--rights", "program")
    ok(rc == 0 and LH.mine()["marks"].get("cone", {}).get("stance") == "allows", "mark --stance allows --rights program")
    rc, out = py("-m", "studio.livehunt", "settings", "--lang", "fr", "--allows-only", "no", "--json")
    ok(rc == 0 and jout(out).get("lang") == "fr", "settings --lang fr")
    py("-m", "studio.livehunt", "settings", "--lang", "en")
    rc, out = py("-m", "studio.livehunt", "remove", "cseed")
    rc2, out2 = py("-m", "studio.livehunt", "show", "cseed")
    ok(rc == 0 and "hidden" in out and rc2 == 0 and "shown again" in out2, "remove a shared row (hidden) + show it again")
    t0 = time.time()
    rc, out = py("-m", "studio.livehunt", "check", "--json")
    d = jout(out)
    n1 = len(cdn.hits(since=t0))
    ok(rc == 0 and VIEW_KEYS <= set(d) and d.get("rows") and ROW_KEYS <= set(d["rows"][0]), f"check --json: the view's shape (5.5), "
                                                                                          f"{len(d.get('rows') or [])} live rows")
    ok(n1 == 3 and {r["login"] for r in d.get("rows") or []} == {"cone", "cseed"}, f"one check now: 3 pictures ({n1}), the 2 live rows")
    t1 = time.time()
    rc, out = py("-m", "studio.livehunt", "check")
    ok(rc == 0 and not cdn.hits(since=t1) and "cone" in out and (LH.LIMITS_YT if LH.yt_on() else LH.LIMITS) in out,   # (YouTube Live
       "a state < 10 min old is reused: no new request "                                     # on: its limits line, 2026-11-18)
                                                                                 "(plain text: the rows + the limits line)")
    t2 = time.time()
    rc, out = py("-m", "studio.livehunt", "check", "--fresh", "--json")
    ok(rc == 0 and len(cdn.hits(since=t2)) == 3, "--fresh: a check now")
    irc.add("cone", time.time(), time.time(), [(k * 0.25, "msg", {"user": f"viewer{k % 4}", "text": "hello"}) for k in range(160)])
    with _env(YTA_LIVE_IRC=f"127.0.0.1:0,{irc.ports['plain']}"):
        rc, out = py("-m", "studio.livehunt", "check", "--chat", "3", "--json", timeout=90)
    d = jout(out)
    r1 = next((r for r in d.get("rows") or [] if r["login"] == "cone"), {})
    ok(rc == 0 and r1.get("chat") == "ok" and (r1.get("cpm") or 0) > 0 and (r1.get("chatters") or 0) >= 1 and r1.get("growth") is None,
       f"--chat 3: the top live rows' chat speed + chatters, no growth (cone: {r1.get('cpm')}/min, {r1.get('chatters')} chatters)")
    rc, out = py("-m", "studio.livehunt", "seeds", "check")
    ok(rc == 0 and "SEEDS OK" in out, "seeds check on the test list: OK")
    with open(os.path.join(TMP, "bad_seeds.json"), "w", encoding="utf-8") as fh:
        json.dump({"v": 1, "streamers": [seed("goodone"), seed("Bad Name"), seed("allowsnosrc", stance="allows"), seed("goodone")]}, fh)
    with _env(YTA_HUNT_SEEDS=os.path.join(TMP, "bad_seeds.json")):
        rc, out = py("-m", "studio.livehunt", "seeds", "check")
    ok(rc == 1 and "row 2" in out and "row 3" in out and "row 4" in out, "seeds check refuses a bad login, a stance without src, a repeat")
    with _env(YTA_HUNT_SEEDS=None):
        rc, out = py("-m", "studio.livehunt", "seeds", "check")
        n_ship = len(json.load(open(LH.seeds_path(), encoding="utf-8")).get("streamers") or [])
    ok(rc == 0 and n_ship > 0 and f"SEEDS OK: {n_ship} streamers" in out,
       f"python -m studio.livehunt seeds check on the shipped library/gta6/live_streamers.json: SEEDS OK ({n_ship} streamers)")
    cdn.set(cone="offline", cseed="offline")


# ============================================================================================ 11. the download libraries' order + a failed round
ORDER_CHILD = r'''
import json, sys
sys.path.insert(0, %(root)r)
import urllib3.util.connection as UC
UC.HAS_IPV6 = False                                       # ("localhost" = 127.0.0.1: the fake CDN listens there only)
import streamlink.session.http                            # the order that breaks urllib3: streamlink FIRST ...
import yt_dlp.networking._requests                        # ... yt-dlp's networking SECOND - an import nobody guarded
from urllib3.util import url as U
try:
    U.parse_url("http://localhost/x")
    broken = False
except AttributeError:
    broken = True
from studio import livehunt as LH, livesrc as S, urlorder as UO
S.net_guard(LH.D("net_refused.txt"))
h = LH.Hunter("oneshot")
h._round(first=True)
print("@@" + json.dumps({"broken": broken, "rows": {lg: r.get("live") for lg, r in h.rows.items()}, "fail": h.fail,
                         "repairs": UO.state()["repairs"]}), flush=True)
'''


def s11_order(cdn):
    section("11. the download libraries' order (studio/urlorder.py: streamlink first + yt-dlp second broke every request) + a round "
            "that could not check never says 'nobody is live'")
    reset_hunt()
    seeds_write([seed("ordlive"), seed("ordoff")])
    cdn.set(ordlive="live", ordoff="offline")
    script = os.path.join(TMP, "hunt_order_child.py")
    with open(script, "w", encoding="utf-8") as fh:
        fh.write(ORDER_CHILD % {"root": ROOT})
    with _env(YTA_HUNT_CDN=f"http://localhost:{cdn.port}"):    # (a host NAME: an IP address skips the step that broke)
        rc, out = py(script, timeout=120)
    line = next((x for x in out.splitlines() if x.startswith("@@")), "")
    d = json.loads(line[2:]) if line else {}
    hl = open(LH.D("hunt.log"), encoding="utf-8").read() if os.path.exists(LH.D("hunt.log")) else ""
    ok(rc == 0 and d.get("broken") is True, "a hunter process in the bad order (streamlink first, yt-dlp's networking second): urllib3 "
                                            "is broken before its round (\"no attribute 'sub'\" on a host name)" + ("" if d else f" {out[-300:]}"))
    ok(d.get("rows") == {"ordlive": True, "ordoff": False} and d.get("fail") is None and d.get("repairs") == 1,
       f"...its round against the fake CDN (as localhost): the first picture check repaired it ONCE and asked again - live / offline "
       f"right, no failed round ({d.get('rows')}, fail {d.get('fail')}, repairs {d.get('repairs')})")
    ok("round failed" not in hl and hl.count("the download libraries clashed") == 1 and "repaired, asked again" in hl
       and out.count("[net] repaired") == 1 and not os.path.exists(LH.D("net_refused.txt")),
       "hunt.log: one 'clashed ... repaired, asked again' line and no 'round failed'; the process's one [net] line; no connection "
       "out of this PC")
    # every picture check of a round failed (odd answers, then the host down): the view's fail flag + its reason - never "nobody is
    # live" (the console's lines too); every row keeps its last known state; one real answer clears it
    reset_hunt()
    seeds_write([seed("fla"), seed("flb")])
    cdn.set(fla="live", flb="offline")
    h = LH.Hunter("page")
    h._round(first=True)
    v0 = h.view("gta6")
    ok(v0.get("fail") is None and [r["login"] for r in v0["rows"]] == ["fla"], "a good round: no fail flag, the live row shows")
    cdn.set(fla="odd", flb="odd")
    h._round(first=True)
    v1 = h.view("gta6")
    f1 = v1.get("fail") or {}
    ok(f1.get("why") == "every picture check failed (odd)" and f1.get("at") and [r["login"] for r in v1["rows"]] == ["fla"],
       f"every check of a round answered oddly: the view's fail flag + its reason ({f1.get('why')}); the live row keeps its last "
       f"known state")
    lines = LH.check_lines(dict(v1, rows=[], running=False))
    ok(any("The last check failed" in x for x in lines) and not any("Nobody on the list is live" in x for x in lines)
       and any("THE LAST CHECK FAILED (every picture check failed (odd))" in x for x in lines),
       "the console: 'The last check failed ... it is NOT nobody is live' + the status line's reason - never 'Nobody on the list is "
       "live right now'")
    st = jout(open(os.path.join(HUNT_D, "state.json"), encoding="utf-8").read())
    h2 = LH.Hunter("oneshot")
    h2.restore()
    h2.writes = False
    ok((st.get("fail") or {}).get("why") == f1.get("why") and (h2.view("gta6").get("fail") or {}).get("why") == f1.get("why"),
       "state.json keeps it: the console's view of the page's last round says the same")
    cdn.set(fla="err500", flb="err500")
    h._round(first=True)
    v2 = h.view("gta6")
    ok((v2.get("fail") or {}).get("why") == "every picture check failed (5xx)" and v2["status"]["cdn"] == "backoff"
       and [r["login"] for r in v2["rows"]] == ["fla"], "the host down at the round's first check: fail (5xx) + the host's pause "
                                                        "(its own line on the page), the row kept")
    h.cdn = {"state": "ok", "until": 0.0, "k": 0}
    cdn.set(fla="live", flb="offline")
    h._round(first=True)
    ok(h.view("gta6").get("fail") is None, "one round with real answers clears the flag")
    # a round that RAISED in the page's round thread (the 11-17 bug before this fix): the flag says why, when it tries again
    def raiser(*a, **k):
        raise AttributeError("'Urllib3UtilUrlPercentReOverride' object has no attribute 'sub'")
    h3 = LH.Hunter("page")
    with h3.lock:
        h3.rows["fla"] = dict(LH._new_row(), live=True, since=time.time() - 60, seen=time.time() - 60, checked=time.time() - 30)
    with _patched(LH, picture=raiser):
        with beating(h3):
            got = wait_for(lambda: h3.fail, 15)
        h3.stop()
    v3 = h3.view("gta6")
    f3 = v3.get("fail") or {}
    hl = open(LH.D("hunt.log"), encoding="utf-8").read()
    ok(got and f3.get("why", "").startswith("AttributeError") and "no attribute 'sub'" in f3.get("why", "")
       and [r["login"] for r in v3["rows"]] == ["fla"] and (v3.get("next_at") or 0) > f3.get("at", 0)
       and "round failed: AttributeError" in hl, f"a round that raised (the page's round thread): 'round failed' in hunt.log, the "
                                                  f"view's fail flag says why ({f3.get('why', '')[:60]}) and next_at when it tries "
                                                  f"again; the row live before keeps its state")
    h3._stop_chat()
    for x in (h, h2):
        x._stop_chat()
    # the console after a failed round (review 2026-11-17): its line says "check again in a minute" - so a saved round that FAILED
    # is reused REUSE_FAIL_S (1 min), not REUSE_S (10 min: the same failed round answered every check of those 10 minutes)
    reset_hunt()
    seeds_write([seed("fla"), seed("flb")])
    cdn.set(fla="odd", flb="odd")
    h4 = LH.Hunter("page")
    h4._round(first=True)
    h4._stop_chat()
    t0 = time.time()
    d1 = LH.check("gta6")
    ok(d1.get("reused") is True and (d1.get("fail") or {}).get("why") == "every picture check failed (odd)" and not cdn.hits(since=t0),
       f"the console right after a failed round: that round, reused (no request) - its line says check again in a minute "
       f"({(d1.get('fail') or {}).get('why')})")
    sp = os.path.join(HUNT_D, "state.json")
    sj = json.load(open(sp, encoding="utf-8"))
    sj["round_end"] = round(time.time() - LH.REUSE_FAIL_S - 5, 1)
    with open(sp, "w", encoding="utf-8") as fh:
        json.dump(sj, fh)
    cdn.set(fla="live", flb="offline")
    t1 = time.time()
    d2 = LH.check("gta6")
    n2 = len(cdn.hits(since=t1))
    ok(not d2.get("reused") and n2 == 2 and d2.get("fail") is None and [r["login"] for r in d2.get("rows") or []] == ["fla"],
       f"a minute later (not {LH.REUSE_S:.0f} s): check checks again - {n2} pictures, the flag cleared, the live row")


# ============================================================================================ 12. YouTube rows (locked until the real test)
def _yt_prev(key):
    return os.path.join(HUNT_D, "prev", LH.prev_name(key) + ".jpg")


def _yt_seed(channel, **kw):
    r = {"platform": "youtube", "channel": channel, "display": "YT " + channel, "lang": "en", "games": ["gta6"], "why": "test",
         "added": "2026-11-18", "clip": {"stance": "unknown", "src": None, "checked": None, "note": None}}
    r.update(kw)
    return r


def _yt_steps(h, n=12, **kw):
    """the YouTube thread's steps by hand (gap 0): until nothing is due / YouTube pauses -> the rows read"""
    out = []
    for _ in range(n):
        k = h._yt_step(gap=0, **kw)[0]
        if k is None:
            break
        out.append(k)
    return out


class _RecLock:
    """studio.ytlock.YtLock stand-in: records the wait it was given, locks nothing"""
    seen = []

    def __init__(self, what=None, wait=None):
        _RecLock.seen.append(wait)

    def __enter__(self):
        return self

    def __exit__(self, *a):
        return False


class _BusyLock(_RecLock):
    def __enter__(self):
        from studio.ytlock import Busy
        raise Busy("another YouTube job holds this PC's YouTube queue")


def s12_youtube(cdn):
    section("12. YouTube rows: locked = nothing listed, checked or added; the tester switch = the channel's own /live page (FakeYT), "
            "the real start, the game chip, the chat batch, ranked with Twitch, Farm it -> the YouTube source, YouTube's errors pause "
            "YouTube only")
    yt = F.FakeYT()
    try:
        common = dict(YTA_LIVE_YT_BASE=yt.seam(), YTA_HUNT_YT_GAP_S="0.05", YTA_NO_YT_LOCK="1")
        with _env(YTA_LIVE_YT_TEST=None, YTA_LIVE_YT_OFF="1", **common):
            _s12_locked(cdn, yt)
        with _env(YTA_LIVE_YT_TEST="1", YTA_HUNT_ROUND_S="30", **common):
            _s12_keys()
            _s12_rows(cdn, yt)
            _s12_api(yt)
            _s12_cli(yt)
        with _env(YTA_LIVE_YT_TEST=None, YTA_LIVE_YT_OFF="1", **common):
            ros = LH.roster(include_hidden=True)
            h = LH.Hunter("oneshot")
            h.writes = False
            v = h.view("gta6", with_list=True)
            ok(LH.mine()["add"] and not any(r["site"] == "youtube" for r in ros) and not any(x.get("site") == "youtube" for x in v["list"])
               and v["yt"]["on"] is False, "locked again: the YouTube rows stay in mine.json, never listed or checked")
    finally:
        yt.close()


def _s12_locked(cdn, yt):
    reset_hunt()
    ok(S.YT_LIVE_UNLOCKED is True and not S.yt_unlocked() and not LH.yt_on(),
       "YouTube Live is ON for every member (2026-11-18, livesrc.YT_LIVE_UNLOCKED True) - the kill switch YTA_LIVE_YT_OFF=1 locks it "
       "again on a PC")
    ok(LH.add("https://www.youtube.com/@gtafan/live") == (None, "youtube_locked") and LH.add("@gtafan", site="youtube") ==
       (None, "youtube_locked") and LH.add("https://youtu.be/abcdefghijk") == (None, "youtube_locked") and not LH.mine()["add"],
       "locked: a YouTube link or @handle is refused - youtube_locked (the page: YouTube - coming soon), nothing saved")
    with LH._edit() as d:
        d["add"].append({"login": "@lockedyt", "display": "@lockedyt", "lang": "en", "added": "2026-11-18", "from": "page"})
    seeds_write([seed("lockedtw"), _yt_seed("@lockedseed")])
    ok({r["login"] for r in LH.roster(include_hidden=True)} == {"lockedtw"} and "@lockedyt" in [a["login"] for a in LH.mine()["add"]],
       "locked: YouTube rows stay in mine.json / the shared list, but the roster lists only the Twitch row")
    yt.set_live("@lockedyt", "lockedvid01", "GTA 6 live", start=time.time() - 60)
    cdn.set(lockedtw="live")
    h = LH.Hunter("page")
    t0 = time.time()
    with beating(h):
        wait_for(lambda: h.rounds >= 2, 15)
        time.sleep(0.3)
        th = h.yt_th
    v = h.view("gta6")
    ok(not yt.hits(since=t0) and th is None and v["yt"] == {"on": False, "pending": 0} and v["limits"] == LH.LIMITS
       and {r["login"] for r in v["rows"]} == {"lockedtw"},
       f"locked: the page's hunter starts no YouTube thread and reads no YouTube page ({len(yt.hits(since=t0))} requests); view yt.on false")
    h.stop()
    cdn.set(lockedtw="offline")


def _s12_keys():
    uc = "UC" + "Ab1_-" * 4 + "Cd"
    cases = {"https://www.youtube.com/@GtaFan/live": ("@gtafan", None), "youtube.com/@GtaFan": ("@gtafan", None),
             f"https://www.youtube.com/channel/{uc}/live": (uc, None), "https://youtu.be/abcdefghijk": (None, "yt_video"),
             "https://www.youtube.com/watch?v=abcdefghijk": (None, "yt_video"), "https://www.youtube.com/clip/Ugkx12345": (None, "clip"),
             "https://www.youtube.com/playlist?list=PL1": (None, "bad_name"), "@Summit1G": ("summit1g", None)}
    for txt, want in cases.items():
        ok(LH.add_key(txt) == want, f"add_key {txt!r} -> {want} (got {LH.add_key(txt)})")
    ok(LH.add_key("@GtaFan", site="youtube") == ("@gtafan", None) and LH.add_key("gtafan", site="youtube") == ("@gtafan", None)
       and LH.add_key("john.doe", site="youtube") == ("@john.doe", None) and LH.add_key("a b", site="youtube") == (None, "bad_name")
       and LH.add_key("https://www.twitch.tv/xqc", site="youtube") == ("xqc", None),
       "YouTube picked: a bare @handle / name is YouTube's (a handle with a dot too); a link still says its own site")
    ok(LH.norm_key("@GtaFan") == "@gtafan" and LH.norm_key(uc) == uc and LH.norm_key("XQC") == "xqc"
       and LH.norm_key("v:abcdefghijk") is None and LH.norm_key("@x") is None,
       "norm_key: an @handle lower-cased, a channel id kept as it is (case-sensitive), a Twitch login lower-cased, never a video")
    ok(re.fullmatch(r"y-[0-9a-f]{20}", LH.prev_name("@gtafan")) and LH.prev_name("xqc") == "xqc" and LH.prev_name(uc) != LH.prev_name(uc.lower()),
       "prev_name: a YouTube row's picture file is y-<20 hex> (no @, no capitals in a file name)")
    reset_hunt()
    good = _yt_seed("@ytseed")
    seeds_write([seed("twseed"), good])
    ros = {r["login"]: r for r in LH.roster()}
    ok(ros.get("@ytseed", {}).get("site") == "youtube" and ros["@ytseed"]["source"] == "seed" and ros["twseed"]["site"] == "twitch"
       and not LH.seeds_check(SEEDS_F), "the shared list: {platform: youtube, channel: @handle} = a YouTube row; the rules hold")
    p = os.path.join(TMP, "bad_yt_seeds.json")
    with open(p, "w", encoding="utf-8") as fh:
        json.dump({"v": 1, "streamers": [good, _yt_seed("@BadCase"), dict(good, login="x"), dict(good, platform="kick"),
                                         _yt_seed("https://www.youtube.com/@x"), good]}, fh)
    probs = LH.seeds_check(p)
    ok(all(any(p_.startswith(f"row {k}:") for p_ in probs) for k in (2, 3, 4, 5, 6)) and not any(p_.startswith("row 1:") for p_ in probs),
       f"seeds check: a channel in capitals, a 'login' on a YouTube row, another platform, a link, a repeat - refused ({probs})")


def _s12_rows(cdn, yt):
    reset_hunt()
    now = time.time()
    seeds_write([seed("twlive")])
    cdn.set(twlive="live")
    meta_write("twlive", {"id": "9", "title": "GTA 6 day one", "category": "Grand Theft Auto VI", "author": "TwLive"})
    uc = "UC" + "z" * 22
    keys = ["@ytlive", "@ytoff", "@ytodd", "@ytsign", uc]
    added = [LH.add(f"https://www.youtube.com/{k if k.startswith('@') else 'channel/' + k}/live") for k in keys]
    ok(added == [(k, None) for k in keys], f"YouTube channel links on the list ({added})")
    start, vid = now - 25 * 60, "ytlivevid01"
    yt.set_live("@ytlive", vid, "GTA 6 - first hour in Vice City", game="Grand Theft Auto VI", start=start, author="YT Live")
    yt.set_live("@ytsign", "ytsignvid01", "members only GTA 6")
    yt.set_live(uc, "ytucvid0001", "GTA 6 talk", start=now - 300)
    yt.set(**{"@ytsign": "signin", "@ytodd": "odd", "@ytoff": "offline"})
    yt.chat_batch(vid, [F.yt_msg(f"m{k}", now - 120 + k * 6, name=f"v{k % 7}") for k in range(21)])   # 21 over 2 min = 10.5 a minute
    h = LH.Hunter("page")
    t0 = time.time()
    with beating(h):
        got = wait_for(lambda: all(float((h.rows.get(k) or {}).get("checked") or 0) >= t0 for k in keys)
                       and (h.rows.get("@ytlive") or {}).get("yt_cpm") is not None, 20)
        # (2026-11-21) the pass's line in hunt.log comes on the YouTube thread's next tick after its last read / chat batch: wait for
        # it while the hunter still runs (read straight after, it was missing on a slow PC - "hunt.log: one 'youtube pass' line" FAIL)
        wait_for(lambda: "youtube pass (page)" in open(LH.D("hunt.log"), encoding="utf-8").read(), 20)
        v = h.view("gta6")
        wanted = set(h.chat.wanted) if h.chat is not None else set()
    ok(got, "the page's hunter: its YouTube thread reads every YouTube row once + the live row's chat batch")
    r = h.rows.get("@ytlive") or {}
    ok(r.get("live") is True and r.get("stream_id") == vid and abs(float(r.get("since") or 0) - start) < 2 and r.get("start_seen") is True
       and r.get("title") == "GTA 6 - first hour in Vice City" and r.get("category") == "Grand Theft Auto VI" and r.get("author") == "YT Live",
       "a live channel: live, its video id, its REAL start (YouTube's startTimestamp), title, author, the game chip as its category")
    ok(os.path.isfile(_yt_prev("@ytlive")) and (r.get("prev_at") or 0) > 0, "its live picture: prev/y-<hash>.jpg")
    ok((h.rows.get("@ytoff") or {}).get("live") is False and (h.rows.get("@ytsign") or {}).get("live") is False
       and (h.rows.get("@ytodd") or {}).get("live") is None and (h.rows.get("@ytodd") or {}).get("err") == "odd"
       and (h.rows.get(uc) or {}).get("live") is True,
       "its channel page -> offline; a live behind a sign-in -> not live (never watched); a consent page -> odd, never offline; a "
       "channel id works like an @handle")
    ok(abs((r.get("yt_cpm") or 0) - 10.5) < 0.6 and r.get("yt_g") is None, f"its chat batch: {r.get('yt_cpm')} a minute (21 over 2 min), no growth yet")
    row = next((x for x in v["rows"] if x["login"] == "@ytlive"), {})
    ok(row.get("site") == "youtube" and row.get("url") == f"https://www.youtube.com/watch?v={vid}"
       and row.get("channel") == "https://www.youtube.com/@ytlive/live"
       and str(row.get("preview") or "").startswith(f"/api/livehunt/prev/{LH.prev_name('@ytlive')}.jpg") and row.get("chat") == "ok"
       and row.get("chatters") is None and row.get("score") is not None and row.get("game") == "ok" and v["yt"]["on"] is True,
       f"the view: site, the live video's link, its channel (Farm it), its picture, chat ok, no chatter count, a score ({row.get('score')}), game ok")
    ok({"@ytlive", uc, "twlive"} <= {x["login"] for x in v["rows"]} and v["limits"] == LH.LIMITS_YT,
       "ranked with the Twitch rows in ONE list; the limits line names YouTube")
    ok(not any(LH.is_yt(k) for k in wanted), f"no Twitch chat room for a YouTube row ({sorted(wanted)})")
    pages = yt.hits(r"^/(@|channel/)", since=t0)
    other = sorted({x[2] for x in yt.hits(since=t0)} - {x[2] for x in pages})
    ok(len(pages) == len(keys) and all(re.fullmatch(r"/vi/[A-Za-z0-9_-]{11}/mqdefault_live\.jpg|/live_chat", p_) for p_ in other),
       f"one page read per YouTube row ({len(pages)}), + live pictures and one chat page - nothing else of YouTube's ({other})")
    log = open(LH.D("hunt.log"), encoding="utf-8").read()
    ok("youtube pass (page)" in log and "?v=" not in log and "watch" not in log, "hunt.log: one 'youtube pass' line, no video link "
       + str([x[:120] for x in log.splitlines() if "?v=" in x or "watch" in x][:3]))
    h.stop()
    # the growth: a second batch, the ratio to the first
    yt.chat_batch(vid, [F.yt_msg(f"n{k}", time.time() - 60 + k * 1.5, name=f"w{k % 9}") for k in range(41)])   # 41 a minute
    h._yt_chat("@ytlive", time.time())
    r = h.rows["@ytlive"]
    v = h.view("gta6")
    row = next((x for x in v["rows"] if x["login"] == "@ytlive"), {})
    ok(abs(r["yt_cpm0"] - 10.5) < 0.6 and abs(r["yt_cpm"] - 41) < 1.5 and abs(r["yt_g"] - 41 / 10.5) < 0.3 and row.get("trend") == "up"
       and any(c.get("k") == "rising" for c in row.get("chips") or []),
       f"the next batch: 41 a minute vs 10.5 -> growth x{r['yt_g']}, trend up, the 'rising' chip")
    st_ = {"lang": "en", "gta_only": True, "my_lang_only": False, "allows_only": False}
    b = {"title": "GTA 6 live", "category": "Grand Theft Auto VI", "since": now - 600, "start_seen": True, "lang": "en", "stance": "unknown",
         "cpm": 600}
    s_tw = LH.score(dict(b, chatters=1500, site="twitch"), "gta6", st_, now, [], [], True)[0]
    s_yt = LH.score(dict(b, chatters=None, site="youtube"), "gta6", st_, now, [], [], True)[0]
    s_tw0 = LH.score(dict(b, chatters=None, site="twitch"), "gta6", st_, now, [], [], True)[0]
    ok(s_yt == s_tw and s_tw0 == s_tw - 15, f"score: no chatter count on YouTube - its chat speed carries that weight (600/min on YouTube "
                                           f"= 600/min + 1,500 chatters on Twitch: {s_yt} = {s_tw}; Twitch without chatters {s_tw0})")
    # the stream ends / a new broadcast / Check now
    yt.set(**{"@ytlive": "offline"})
    h.yt_due_at = time.time() + 0.001
    _yt_steps(h, chat=False)
    r = h.rows["@ytlive"]
    ok(r["live"] is False and r.get("ended_at"), "the stream ended (its channel page again): ended at once - YouTube's own page says it")
    yt.set_live("@ytlive", "ytlivevid02", "GTA 6 part 2", game="Grand Theft Auto VI", start=time.time() - 60)
    h.yt_due_at = time.time() + 0.001
    _yt_steps(h, chat=False)
    r = h.rows["@ytlive"]
    ok(r["live"] is True and r["stream_id"] == "ytlivevid02" and r["yt_cpm"] is None and r["yt_g"] is None
       and abs(float(r["since"]) - (time.time() - 60)) < 5, "a new broadcast (a new video id): its own start, the old chat numbers gone")
    # YouTube's errors pause YouTube only
    t1 = time.time()
    yt.set(**{"@ytlive": "err429"})
    h.ytb = {"state": "ok", "until": 0.0, "k": 0}
    h.yt_due_at = time.time() + 0.001
    _yt_steps(h, chat=False)
    n1 = len(yt.hits(since=t1))
    ok(h.ytb["state"] == "backoff" and h.ytb["until"] - time.time() > LH.YT_429_S - 60, "a 429 from YouTube: every YouTube read pauses 30 min")
    ok(h._yt_step(gap=0)[0] is None and len(yt.hits(since=t1)) == n1, "...no YouTube request during the pause")
    t2 = time.time()
    h._round()
    ok(cdn.hits("twlive", since=t2), "...the Twitch rows keep their picture checks (the pause is YouTube's only)")
    yt.set(**{"@ytlive": "err500"})
    h.ytb = {"state": "ok", "until": 0.0, "k": 0}
    h.yt_due_at = time.time() + 0.001
    _yt_steps(h, chat=False)
    ok(h.ytb["state"] == "backoff" and 40 <= h.ytb["until"] - time.time() <= 75, "a 5xx: YouTube rows pause 1 min (+-20 %), longer each time")
    yt.set_live("@ytlive", "ytlivevid02", "GTA 6 part 2", game="Grand Theft Auto VI", start=time.time() - 60)
    from studio import ytlock as YL
    h.ytb = {"state": "ok", "until": 0.0, "k": 0}
    h.yt_due_at = time.time() + 0.001
    with _patched(YL, YtLock=_BusyLock):
        _yt_steps(h, chat=False)
    ok(h.ytb["state"] == "busy" and abs(h.ytb["until"] - time.time() - LH.YT_BUSY_S) < 5 and h.view("gta6")["status"]["yt"] == "busy",
       "another YouTube job keeps this PC's YouTube queue: YouTube rows wait 5 min (busy) - never a second YouTube session")
    _RecLock.seen = []
    h.ytb = {"state": "ok", "until": 0.0, "k": 0}
    h.yt_due_at = time.time() + 0.001
    with _patched(YL, YtLock=_RecLock):
        read = _yt_steps(h, n=1, chat=False)
        h.rows["@ytlive"]["yt_chat_at"] = 0
        h._yt_chat("@ytlive", time.time())
    ok(read and _RecLock.seen == [LH.YT_LOCK_WAIT_S, LH.YT_LOCK_WAIT_S],
       f"every page read and chat batch takes this PC's YouTube lock, giving up after {LH.YT_LOCK_WAIT_S:.0f} s ({_RecLock.seen})")
    # farmed YouTube watches
    sl = fake_watch("ytfarm", "@ytfarm", site="youtube")
    sv = fake_watch("ytvid", "v:abcdefghijk", site="youtube")
    ros = {x["login"]: x for x in LH.roster()}
    t3 = time.time()
    h.yt_due_at = time.time() + 0.001
    _yt_steps(h, chat=False)
    ok(ros.get("@ytfarm", {}).get("farming") == sl and ros["@ytfarm"]["site"] == "youtube" and "v:abcdefghijk" not in ros
       and not yt.hits(r"^/@ytfarm/", since=t3),
       "a YouTube watch on: its row says Farming (never read - its watch knows); a watch of one video is no row of the list")
    for s_ in (sl, sv):
        shutil.rmtree(os.path.join(LW.PROJ, s_), ignore_errors=True)
    cdn.set(twlive="offline")


def _s12_api(yt):
    from urllib.parse import quote
    reset_hunt()
    from app import server as SV
    c = SV.app.test_client()
    r = c.post("/api/livehunt/add", json={"channel": "apiyt", "site": "youtube"})
    ok(r.status_code == 200 and (r.get_json() or {}).get("login") == "@apiyt", "POST /api/livehunt/add {site: youtube}: a bare name = the @handle")
    for chan, code in (("https://youtu.be/abcdefghijk", "yt_video"), ("https://www.youtube.com/clip/Ugkx12345", "clip"),
                       ("https://www.youtube.com/@apiyt/live", "already")):
        r = c.post("/api/livehunt/add", json={"channel": chan})
        ok(r.status_code == 400 and (r.get_json() or {}).get("code") == code, f"add {chan!r}: 400 {code}")
    r = c.post(f"/api/livehunt/s/{quote('@apiyt')}/mark", json={"stance": "allows", "rights": "program"})
    ok(r.status_code == 200 and LH.mine()["marks"].get("@apiyt", {}).get("stance") == "allows", "POST /api/livehunt/s/@handle/mark")
    uc = "UC" + "Qq" * 11
    LH.add(f"https://www.youtube.com/channel/{uc}/live")
    r = c.delete(f"/api/livehunt/s/{uc}")
    ok(r.status_code == 200 and uc not in [a["login"] for a in LH.mine()["add"]], "DELETE /api/livehunt/s/UC...: a channel id keeps its capitals")
    os.makedirs(os.path.join(HUNT_D, "prev"), exist_ok=True)
    with open(_yt_prev("@apiyt"), "wb") as fh:
        fh.write(yt.jpeg)
    r = c.get(f"/api/livehunt/prev/{LH.prev_name('@apiyt')}.jpg")
    ok(r.status_code == 200 and r.data == yt.jpeg, "GET /api/livehunt/prev/y-<hash>.jpg: a YouTube row's picture")
    r.close()
    calls = []
    with _patched(LW, start=lambda slug, say=print: calls.append(slug) or 4242):
        r = c.post("/api/live/start", json={"channel": "https://www.youtube.com/@apiyt/live", "rights": "program", "game": "gta6",
                                            "via": "hunt"})
        j = r.get_json() or {}
        if j.get("slug"):
            SLUGS.add(j["slug"])
        w = LW.wjson(j["slug"]) if j.get("slug") else {}
        ok(r.status_code == 200 and w.get("site") == "youtube" and w.get("login") == "@apiyt" and w.get("via") == "hunt"
           and calls == [j.get("slug")], f"Farm it on a YouTube row (its channel link): a YouTube watch - site youtube, the @handle ({w.get('url')})")
        c.post(f"/api/livehunt/s/{quote('@apiyt')}/mark", json={"stance": "no"})
        r = c.post("/api/live/start", json={"channel": "https://www.youtube.com/@apiyt/live", "rights": "own", "game": "gta6", "via": "hunt"})
        ok(r.status_code == 400 and (r.get_json() or {}).get("code") == "hunt_no", "a YouTube row marked 'not allowed': 400 hunt_no")
    for s_ in [x for x in SLUGS if "apiyt" in x]:
        shutil.rmtree(os.path.join(LW.PROJ, s_), ignore_errors=True)
    d = c.get("/api/livehunt?ctx=gta6&list=1").get_json() or {}
    ok(d.get("yt", {}).get("on") is True and any(x.get("site") == "youtube" for x in d.get("list") or []),
       "GET /api/livehunt: yt.on + the list's YouTube rows (site)")


def _s12_cli(yt):
    reset_hunt()
    yt.set_live("@cliyt", "cliytvid001", "GTA 6 stream", game="Grand Theft Auto VI", start=time.time() - 900)
    rc, out = py("-m", "studio.livehunt", "add", "cliyt", "--site", "youtube")
    ok(rc == 0 and "@cliyt is on your list now" in out, "add <name> --site youtube")
    rc, out = py("-m", "studio.livehunt", "check", "--fresh", "--json")
    d = jout(out)
    row = next((x for x in d.get("rows") or [] if x["login"] == "@cliyt"), {})
    ok(rc == 0 and row.get("site") == "youtube" and row.get("category") == "Grand Theft Auto VI",
       f"check --fresh: the console reads the YouTube rows too ({row.get('title')})")
    rc, out = py("-m", "studio.livehunt", "check")
    ok(rc == 0 and "@cliyt (YouTube)" in out and LH.LIMITS_YT in out, "check (plain): a YouTube row is marked (YouTube)")
    rc, out = py("-m", "studio.livehunt", "remove", "@cliyt")
    ok(rc == 0 and "removed" in out, "remove @handle")
    py("-m", "studio.livehunt", "add", *[f"https://www.youtube.com/@capyt{k}" for k in range(10)])
    t = time.time()
    rc, out = py("-m", "studio.livehunt", "check", "--fresh", "--json")
    n = len(yt.hits(r"^/@capyt", since=t))
    ok(rc == 0 and n == LH.YT_ONESHOT_MAX, f"the console reads at most {LH.YT_ONESHOT_MAX} YouTube pages a check ({n} of 10)")


# ============================================================================================ 10. isolation
def s10_isolation():
    section("10. isolation")
    refused = os.path.join(HUNT_D, "net_refused.txt")
    ok(not NET and not os.path.exists(refused), f"no connection out of this PC - in this test and in every child (refused: {NET})")


def cleanup():
    for s in list(SLUGS):
        shutil.rmtree(os.path.join(LW.PROJ, s), ignore_errors=True)
    shutil.rmtree(TMP, ignore_errors=True)


def main():
    t_all = time.time()
    only = set(sys.argv[sys.argv.index("--only") + 1].split(",")) if "--only" in sys.argv else None   # (development: --only 2,3)
    want = lambda n: only is None or str(n) in only                                                     # noqa: E731
    cdn = irc = None
    try:
        cdn = F.FakeCDN()
        os.environ["YTA_HUNT_CDN"] = cdn.seam()
        os.makedirs(os.path.join(TMP, "irc"), exist_ok=True)
        irc = F.FakeIRC(os.path.join(TMP, "irc"))
        os.environ.update(YTA_LIVE_IRC_CA=irc.ca, YTA_LIVE_IRC=f"127.0.0.1:0,{irc.ports['plain']}")   # (every chat: the fake)
        steps = ((1, lambda: s1_static()), (2, lambda: s2_roster()), (3, lambda: s3_live(cdn)), (4, lambda: s4_meta(cdn)), (5, lambda: (s5_units(), s5_chat(cdn, irc))),
                 (6, lambda: s6_score()), (7, lambda: s7_api(cdn)), (8, lambda: s8_life(cdn, irc)), (9, lambda: s9_cli(cdn, irc)),
                 (11, lambda: s11_order(cdn)), (12, lambda: s12_youtube(cdn)))
        for n, fn in steps:
            if want(n):
                try:
                    fn()
                except (Exception, SystemExit):           # noqa: BLE001 - one section that crashes is one failed check
                    traceback.print_exc()
                    FAILS.append(f"section {n} crashed")
                finally:
                    stop_hunters()
        s10_isolation()
    except Exception:                                     # noqa: BLE001
        traceback.print_exc()
        FAILS.append("the test itself crashed")
    finally:
        stop_hunters()
        if cdn:
            cdn.close()
        if irc:
            irc.close()
        cleanup()
    section("cleanup")
    ok(not any(os.path.isdir(os.path.join(LW.PROJ, s)) for s in SLUGS) and not os.path.isdir(TMP), "zz-hunt-* projects and the temp folder removed")
    print(f"\n{time.time() - t_all:.0f} s")
    if FAILS:
        print(f"FAILED {len(FAILS)} of {N[0]} checks:")
        for f in FAILS:
            print("  - " + f)
        sys.exit(1)
    print(f"ALL OK ({N[0]} checks)")


if __name__ == "__main__":
    main()
