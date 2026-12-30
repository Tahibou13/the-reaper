"""The Niche window's research board (app/static/nicheboard.js, 2026-12-01 - the owner: "all the features related to niche, search
and the algorithm feeds in a different app, like the Editor app"), run in node against sample answers of the window's file-only
routes (app/nicheapp_api.py): no studio, no network (every socket is refused), no browser, no window.

    .venv\\Scripts\\python.exe tools\\nicheboard_selftest.py      -> "ALL OK (N checks)" or every failed check, then "FAILED: x of N"

What it proves (the plan's critic, Builder C):
 1. the files: line 1 = the licence line of tabs.js; this checkout's line ends (CRLF on Windows, LF on a Mac / Linux clone), never
    mixed, and the language files read the same with either; no browser confirm / alert / prompt, no clipboard, no text field; never
    GET /api/alerts or /api/autopilot (both hide feed items); GET /api/feeds only with ?auto=0 (the plain GET starts the daily
    refresh); every key it uses is in en.json; its five groups (na.board / na.saved / na.ch / na.tx / na.sim) are ONE block right
    after "nav.editor_title" in all 7 language files, with the same keys and every plural form; Ideation's "Open in its own window"
    sits beside #hint, never inside it (mark() rewrites #hint on every step change): POST /api/nicheapp/open {step}, else
    /nicheapp#<step> in a tab; the suggest answer niche_window and its check on projects/.nicheapp_seen; the ideation skill's one
    pointer line (60 characters at most)
 2. node (app/static/i18n.js + nicheboard.js, a fake page and a fake studio that answers like app/nicheapp_api.py):
    - Long / Shorts tabs, never one list, each read on its own (?type=long|shorts|unknown, the second one when it is opened); a
      61-180 s video with nothing else that says Short = its own "type not known" tab; a video hidden in a feed never shows, and
      never counts in a tab's label; a tab of hidden videos opens the next one with some, each read once (never back and forth)
    - the window stays open for days: Saved is read again each time it shows, a tab when shown again over a minute after its read
      (or when the window comes back to the front showing it) - its cards up while it reads, its tab, sort, filters and Show more
      kept; within the minute nothing is read (no polling); a read that fails keeps the cards, a failed Saved route its group
    - every filter says "N of M have this number" for the tab, and a video without the number drops out of it (never guessed);
      hide far is on by default; "this niche" only with a niche picked; Clear filters
    - the sorts and the ages they rank: views per hour up to 30 days, small channel - big views up to 90 days, x never on a
      fallback row; the rest follow after a divider, not ranked; each sort says how many it ranks
    - "about" on a bucket age, an exact age plain, "date not read"; the read time on the views and the subscribers, "up to N d
      older" when a source keeps older numbers; x its usual says how many uploads its median holds, and "so far" when growing
    - 60 cards at a time + Show more, back to 60 on a new sort; a capped tab says so
    - the buttons only where allowed: Save / Not for me on feed rows only (a search, run or breakout row never), Channel only with
      a real channel id, Transcript / Similar only when kept; the requests they send; a 423 shows the studio's words, once, and is
      never retried; the window's error codes are worded; nothing is sent before a click
    - the channel card: a full read (numbers, read time, ranges marked estimate, the Partner bar as an estimate, newest uploads /
      Shorts, top outliers), a thin one (no x, its opportunity not scored), a light one (age not read, no estimates, "at least" on a
      weekly rate its list cut short), a Shorts channel (its Shorts' own numbers first; no long median or ratio without a settled
      long upload), one never read; the long-video numbers and the Shorts' own under their own headings; "so far" on a growing
      upload's x; its buttons = the Niche Finder's own jobs
    - the transcript panel is read-only (chapters, timed lines, replay peaks; no Copy, no field), other people's words stay text
    - the similar videos (no Save there), the New outliers strip, Saved (a 404 hides its group, nothing at all hides the place)
    - the board in Arabic, and no network at all
 3. Builder A's own sample answers (tools/fixtures/nicheapp_sample.json, written by tools/nicheapp_selftest.py; or the file named
    by NICHEBOARD_SAMPLE): every answer draws, with no "undefined" / "NaN" / "[object" on the page (skipped without the file)
"""
import json, os, re, shutil, subprocess, sys, tempfile
from html.parser import HTMLParser

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
os.chdir(ROOT)
TMP = tempfile.mkdtemp(prefix="nicheboard_selftest_")
STATIC = os.path.join(ROOT, "app", "static")
SAMPLE = os.environ.get("NICHEBOARD_SAMPLE") or os.path.join(ROOT, "tools", "fixtures", "nicheapp_sample.json")
LANGS = ("en", "de", "es", "pt-BR", "fr", "nl", "ar")
FORMS = {"en": ("one", "other"), "de": ("one", "other"), "nl": ("one", "other"), "es": ("one", "many", "other"),
         "fr": ("one", "many", "other"), "pt-BR": ("one", "many", "other"), "ar": ("zero", "one", "two", "few", "many", "other")}
GROUPS = ("na.board.", "na.saved.", "na.ch.", "na.tx.", "na.sim.")
N, FAILED = [0], []


def ok(cond, what):
    N[0] += 1
    if not cond:
        FAILED.append(what); print(f"  FAIL {what}"); return False
    print(f"  ok  {what}")
    return True


def read(*p, raw=False):
    with open(os.path.join(ROOT, *p), encoding="utf-8", newline="" if raw else None) as f:
        return f.read()


def code_only(src):
    """the script without its // and /* */ comments (strings kept as they are)"""
    out, i, n = [], 0, len(src)
    while i < n:
        c = src[i]
        if c == "/" and i + 1 < n and src[i + 1] == "/":
            j = src.find("\n", i); i = n if j < 0 else j; continue
        if c == "/" and i + 1 < n and src[i + 1] == "*":
            j = src.find("*/", i + 2); i = n if j < 0 else j + 2; out.append(" "); continue
        if c in "'\"`":
            j = i + 1
            while j < n and src[j] != c and (c == "`" or src[j] != "\n"):
                j += 2 if src[j] == "\\" else 1
            out.append(src[i:j + 1]); i = j + 1; continue
        out.append(c); i += 1
    return "".join(out)


class Tree(HTMLParser):
    """the page as a small element tree: {tag, a (attrs), kids, up}"""
    VOID = {"area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta", "param", "source", "track", "wbr"}

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.root = {"tag": "#doc", "a": {}, "kids": [], "up": None}
        self.cur, self.all = self.root, []

    def handle_starttag(self, tag, attrs, void=False):
        el = {"tag": tag, "a": dict(attrs), "kids": [], "up": self.cur}
        self.cur["kids"].append(el); self.all.append(el)
        if not (void or tag in self.VOID):
            self.cur = el

    def handle_startendtag(self, tag, attrs):
        self.handle_starttag(tag, attrs, void=True)

    def handle_endtag(self, tag):
        el = self.cur
        while el is not self.root and el["tag"] != tag:
            el = el["up"]
        if el is not self.root:
            self.cur = el["up"]


# ---------------------------------------------------------------------------------------- 2. the board in node
HARNESS = r"""
"use strict";
const [, , I18N_JS, BOARD_JS, EN_JSON, AR_JSON, SAMPLE] = process.argv, out = [];
const res = (good, what, detail) => out.push([!!good, what, detail === undefined ? "" : String(JSON.stringify(detail)).slice(0, 700)]);
const finish = () => { console.log(JSON.stringify(out)); process.exit(0); };
setTimeout(() => { res(false, "the node checks finished within 90 s"); finish(); }, 90000).unref();
const fs = require("fs"), net = require("net");
let netUsed = 0;                                       // no network: a socket or a real fetch is counted and refused
net.Socket.prototype.connect = function () { netUsed++; throw new Error("the self-test refuses every network connection"); };
globalThis.fetch = async () => { netUsed++; throw new Error("the self-test refuses a real fetch"); };
const en = JSON.parse(fs.readFileSync(EN_JSON, "utf8")), ar = JSON.parse(fs.readFileSync(AR_JSON, "utf8"));
const IJ = require(I18N_JS);
const NOW = 1800000000, D = 86400;
function lang(code) {
  const L = IJ.create(code, en, code === "en" ? null : ar, () => NOW * 1000);
  Object.assign(globalThis, { I18N: L, t: L.t, th: L.th, tn: L.tn });
  return L;
}
let L = lang("en");
const NB = require(BOARD_JS);
const C1 = "UC" + "a".repeat(22), C2 = "UC" + "b".repeat(22), C3 = "UC" + "c".repeat(22), C4 = "UC" + "d".repeat(22), C5 = "UC" + "e".repeat(22);
const ROWS = [
  { id: "LONG0000001", title: "Rome fell in one night", channel: "Small History", cid: C1, short: false, secs: 600, views: 24000, views_at: NOW - 2 * 3600, views_late: 0,
    age_days: 2, age_lo: 2, age_hi: 3, age_exact: false, vph: 500, xn: 4.1, xc: 3.2, xc_n: 30, xc_how: "growing", xc_at: NOW - 3 * D, subs: 8000, subs_at: NOW - 3 * D, subs_late: 0,
    vps: 3, ch_age_m: 5, faceless: true, prox: "near", niches: ["s1"], src: [{ kind: "feed", at: NOW - 2 * 3600, label: "History", sid: "s1" }],
    fallback: false, saved: false, hidden: false, tx: true, sim: true },
  { id: "LONG0000002", title: "The <b>bold</b> empire <img src=x onerror=x()>", channel: "Mid Channel", cid: C2, short: false, secs: 1500, views: 28800,
    views_at: NOW - 3600, age_days: 10, age_lo: 10, age_hi: 10, age_exact: true, vph: 120, xn: null, xc: 1.5, xc_n: 12, xc_how: "long", xc_at: NOW - 10 * D,
    subs: 45000, subs_at: NOW - 10 * D, vps: 0.64, ch_age_m: 30, faceless: false, prox: null, niches: [], src: [{ kind: "search", label: "roman empire", key: "q1" }], tx: false, sim: false },
  { id: "LONG0000003", title: "Far video", channel: "Big Far", cid: C3, short: false, secs: 480, views: 864000, views_at: NOW - 3600, views_late: 7, age_days: 40, age_lo: 30,
    age_hi: 60, age_exact: false, vph: 900, xn: 6, xc: null, xc_how: "not_read", subs: null, prox: "far", niches: ["s1"], src: [{ kind: "feed", label: "History", sid: "s1", late: 7 }] },
  { id: "LONG0000004", title: "No date", channel: "Run Channel", cid: C4, short: false, secs: null, views: 1200000, views_at: NOW - 5 * D, views_late: 3, age_days: null,
    vph: null, xc: null, xc_how: "thin", subs: 200000, subs_at: NOW - 40 * D, src: [{ kind: "run", label: "roman empire", rid: "r1", late: 3 }] },
  { id: "LONG0000005", title: "Breakout", channel: "Breaker", cid: C1, short: false, secs: 900, views: 60000, views_at: NOW - 3600, age_days: 5, age_lo: 5,
    age_hi: 5, age_exact: true, vph: 300, xc: 8, xc_n: 25, xc_how: "long", subs: 120000, subs_at: NOW - D, src: [{ kind: "start", label: "History", rid: "x1", late: 1 }] },
  { id: "LONG0000006", title: "Other niche", channel: "Space Now", cid: "not-a-channel-id", short: false, secs: 1300, views: 48000, views_at: NOW - 3600,
    age_days: 1, age_lo: 1, age_hi: 2, age_exact: false, vph: 2000, xn: 2, subs: 600000, subs_at: NOW - D, ch_age_m: 11, niches: ["s2"], prox: "close",
    src: [{ kind: "feed", label: "Space", sid: "s2" }, { kind: "video" }, { kind: "script" }] },
  { id: "LONG0000007", title: "Hidden by the member", channel: "Hidden", cid: C2, short: false, secs: 700, views: 999999, views_at: NOW - 3600, age_days: 1, age_hi: 1,
    age_exact: true, vph: 99999, hidden: true, src: [{ kind: "search", label: "roman empire" }] },
  { id: "SHRT0000001", title: "Short one", channel: "Small History", cid: C1, short: true, secs: 45, views: 240000, views_at: NOW - 3600, age_days: 1,
    age_lo: 1, age_hi: 2, vph: 10000, xn: 3.5, subs: 8000, subs_at: NOW - 3 * D, prox: "near", niches: ["s1"], src: [{ kind: "feed", label: "History", sid: "s1" }] },
  { id: "SHRT0000002", title: "Fallback short", channel: "Rival", cid: C2, short: true, secs: 30, views: 48000, views_at: NOW - D, age_days: 20, age_lo: 20,
    age_hi: 20, age_exact: true, vph: 100, xc: 1.2, xc_n: 30, fallback: true, subs: 50000, subs_at: NOW - D, src: [{ kind: "shorts", label: "Rival", late: 3 }] },
  { id: "SHRT0000003", title: "Old short", channel: "Old", cid: C3, short: true, secs: 50, views: 5000000, views_at: NOW - D, age_days: 100, age_lo: 90,
    age_hi: 120, vph: 10, vps: 5, subs: 1000000, subs_at: NOW - D, src: [{ kind: "search", label: "facts" }] },
  { id: "UNKN0000001", title: "Two minutes", channel: "Mixed", cid: C4, short: null, secs: 120, views: 1000, views_at: NOW - D, age_days: 3, age_exact: true,
    src: [{ kind: "search", label: "facts" }] },
];
const UPL = (p, n, x) => Array.from({ length: n }, (_, i) => ({ id: p + String(i).padStart(11 - p.length, "0"), title: `${p} upload ${i}`, views: 9000 - i, secs: 600,
  short: p === "SHUP", xc: x, xc_how: "long", age_days: 2 + i, age_lo: 1 + i, age_hi: 3 + i }));
const FULL = { id: C1, read: "full", at: NOW - 3 * D, name: "Chan Full", subs: 8000, subs_at: NOW - 3 * D, age_months: 5.2, age_read: true, kind: "long", per_week: 2.5,
  median_views: 7000, median_short_views: 1000, n: 30, n_shorts: 12, thin: false, views_per_sub: 0.9, hit_rate: 0.25, best_x: 6.3, last_upload_days: 2,
  flags: ["one hit: a single video holds most views"], checks: { stopped: null, slow_cadence: { reading: "slow cadence (one video every ~9 days)" }, ceiling: { revenue: [300, 900], under_10k: true } },
  estimate: { monthly_views: [200000, 400000], revenue: [300, 900], ypp: "meets_bar", basis: "uploads_90d" }, opportunity: { score: 72, why: ["small channel getting big views"] },
  uploads: UPL("NEWV", 14, 1.1).map((u, i) => (i === 0 ? Object.assign(u, { xc_how: "growing" }) : u)),   // (the newest: under 4 days old at the read)
  shorts: UPL("SHUP", 3, 1), outliers: [{ id: "OUTV0000001", title: "Top outlier title", views: 44000, xc: 6.3, age_days: 30, age_lo: 28, age_hi: 35 }], short_outliers: [] };
const THIN = Object.assign({}, FULL, { id: C3, name: "Chan Thin", thin: true, n: 5, n_shorts: 4, best_short_x: 3, best_x: 4, hit_rate: 0.4, last_upload_days: 0, outliers: [], uploads: UPL("THIN", 3, null), shorts: [],
  opportunity: { score: 40, why: ["40 % of recent uploads beat 2x its median", "only 5 months old"] } });   // (NF's own sentences, on 5 uploads)
const LIGHT = { id: C2, read: "light", at: NOW - D, name: "Chan Light", subs: 45000, subs_at: NOW - D, age_months: null, age_read: false, median_views: 9000, n: 30,
  per_week: 3.89, per_week_floor: true, uploads_90d: 50, last_upload_days: 15, uploads: UPL("LITE", 3, null), shorts: [] };   // (50 listed, all in 25 days)
const SHCH = { id: C5, read: "full", at: NOW - D, name: "Chan Shorts", subs: 20000, subs_at: NOW - D, age_months: 4, age_read: true, kind: "shorts", per_week: 0,
  uploads_90d: 0, median_views: 0, median_short_views: 50000, n: 0, n_shorts: 30, thin: true, views_per_sub: 0, short_views_per_sub: 2.5, hit_rate: 0, best_x: null,
  best_short_x: 9, last_upload_days: null, flags: [], checks: {}, estimate: { monthly_views: [900000, 2000000], revenue: [100, 400], ypp: "meets_bar" },
  opportunity: { score: 55, why: ["median views 2.5x its subscribers (pushed to new viewers)"] }, uploads: [], shorts: UPL("SHUP", 5, 2), outliers: [],
  short_outliers: [{ id: "SHOU0000001", title: "Short outlier", views: 450000, xc: 9, xc_how: "shorts", short: true }] };   // (a Shorts channel, as A answers it)
const TX = { id: "LONG0000001", read: true, at: NOW - D, title: "Rome fell in one night", lines: [{ t: 1.5, text: "Hello <script>x()</script> there" }, { t: 4, text: "Second line" }],
  text: null, cut: false, chapters: [{ t: 0, title: "Intro" }, { t: 65, title: "The fall" }], heat: { step: 9, v: [0.2, 0.9, 0.4] }, peaks: [{ t: 65, v: 1 }, { t: 120, v: 0.6 }] };
const SIM = { id: "LONG0000001", kept: true, at: NOW - D, items: [
  { id: "SIMV000000A", title: "Similar one", channel: "Other", cid: C3, views: 50000, secs: 700, short: false, age_days: 24, age_lo: 21, age_hi: 28, vph: 20 },
  { id: "SIMV000000B", title: "Similar two", channel: "Other", cid: null, views: 800, secs: 480, short: false, age_days: null }] };
const ALL_CALLS = [];
let SRC = null;                                        // what GET /api/nicheapp/videos holds: {rows, strip, total} (or {status, body})
function videos(url) {
  if (SRC && SRC.status) return SRC;
  const tp = (url.match(/[?&]type=([a-z]+)/) || [])[1] || "all";
  if (!["all", "long", "shorts", "unknown"].includes(tp)) return { status: 400, body: { error: "type" } };
  const all = SRC.rows, of = r => (r.short === true ? "shorts" : r.short === false ? "long" : "unknown");
  const mine = tp === "all" ? all : all.filter(r => of(r) === tp), cap = SRC.cap || 1500;
  const counts = { all: SRC.total || all.length, shown: Math.min(mine.length, cap), cap, type: tp, long: all.filter(r => of(r) === "long").length,
    shorts: all.filter(r => of(r) === "shorts").length, type_unknown: all.filter(r => of(r) === "unknown").length };
  if (SRC.total) counts[tp === "all" ? "all" : tp === "unknown" ? "type_unknown" : tp] = SRC.total;
  return { status: 200, body: { rows: mine.slice(0, cap), strip: SRC.strip, counts, read_at: NOW } };
}
function studio(over) {
  const calls = [], saved = new Set(["LONG0000005"]);
  const view = () => ({ sections: [{ id: "s1", name: "History" }, { id: "s2", name: "Space" }], max: 5,
    saved: [...saved].map(v => ({ id: v, title: "Saved " + v, channel: "Chan", sid: "s1", saved: NOW - D })) });
  const R = Object.assign({
    "GET /api/feeds?auto=0": () => ({ status: 200, body: view() }),
    "GET /api/start": { status: 200, body: { box: [{ cid: C3, name: "Box Channel", niche: "history", subs: 5000 }] } },
    "GET /api/niche": { status: 200, body: { runs: [{ id: "20261130-run1", seed: "roman empire", verdict: "OPEN", n: 15, created: NOW - D }],
      analyses: [{ id: C1, name: "Analysed One", created: NOW - D, verdict: "Strong small channel" }],
      saturations: [{ key: "k1-long", title: "Roman", input: "https://youtu.be/x", verdict: "SATURATED", score: 72, created: NOW - D }],
      comments: [{ cid: C1, channel: "Commented One", commenters: 1, created: NOW - D }] } },
    "GET /api/niche/boards": { status: 200, body: { boards: [{ name: "roman", title: "Roman ideas", ideas: 12, updated: NOW - D }] } },
    "GET /api/niche/blueprint": { status: 404, body: null },
    "POST /api/feeds/s1/save": b => { saved.add(b.vid); return { status: 200, body: view() }; },
    "POST /api/feeds/s2/save": b => { saved.add(b.vid); return { status: 200, body: view() }; },
    "POST /api/feeds/s1/hide": () => ({ status: 200, body: view() }),
    "POST /api/feeds/s2/hide": () => ({ status: 200, body: view() }),
    "POST /api/scripts/request": { status: 200, body: { id: "req1", status: "waiting" } },
    "POST /api/niche/saturation": { status: 200, body: { id: "job1", status: "queued" } },
    "POST /api/niche/search": { status: 200, body: { id: "job2", status: "queued" } },
    "POST /api/niche/analyze": { status: 200, body: { id: "job3", status: "queued" } },
    ["GET /api/nicheapp/channel/" + C1]: { status: 200, body: FULL },
    ["GET /api/nicheapp/channel/" + C2]: { status: 200, body: LIGHT },
    ["GET /api/nicheapp/channel/" + C3]: { status: 200, body: THIN },
    ["GET /api/nicheapp/channel/" + C4]: { status: 200, body: { id: C4, read: false } },
    ["GET /api/nicheapp/channel/" + C5]: { status: 200, body: SHCH },
    "GET /api/nicheapp/transcript/LONG0000001": { status: 200, body: TX },
    "GET /api/nicheapp/transcript/LONG0000002": { status: 200, body: { id: "LONG0000002", read: false } },
    "GET /api/nicheapp/transcript/LONG0000005": { status: 200, body: { id: "LONG0000005", read: true, at: NOW - D, lines: [], text: "plain words kept with no times", cut: true, chapters: [], peaks: [] } },
    "GET /api/nicheapp/transcript/LONG0000004": { status: 500, body: { error: "read" } },
    "GET /api/nicheapp/similar/LONG0000001": { status: 200, body: SIM },
    "GET /api/nicheapp/similar/LONG0000006": { status: 200, body: { id: "LONG0000006", kept: false } },
  }, over || {});
  const f = async (url, o) => {
    o = o || {};
    const method = String(o.method || "GET").toUpperCase();
    let body = null;
    try { body = o.body ? JSON.parse(o.body) : null; } catch (e) { body = o.body; }
    const c = { url, method, body, headers: o.headers || {} };
    calls.push(c); ALL_CALLS.push(c);
    let r = R[method + " " + url];
    if (!r && method === "GET" && /^\/api\/nicheapp\/videos(\?|$)/.test(url)) r = videos(url);
    if (!r && method === "DELETE" && url.startsWith("/api/feeds/saved/")) { saved.delete(url.slice(17)); r = { status: 200, body: view() }; }
    if (typeof r === "function") r = r(body);
    r = r || { status: 404, body: null };
    const payload = r.body == null ? null : JSON.stringify(r.body);
    return { ok: r.status >= 200 && r.status < 300, status: r.status,
      json: async () => { if (payload == null) throw new SyntaxError("Unexpected token < in JSON"); return JSON.parse(payload); } };
  };
  return { f, calls, saved, R };
}
function El() { const h = {}; return { innerHTML: "", hidden: true, h, addEventListener(ev, fn) { (h[ev] = h[ev] || []).push(fn); } }; }
let EL, S, gone = [], asked = [], askYes = true;
const GONE = [];
globalThis.ask = async (q, o) => { asked.push([q, o]); return askYes; };
async function page(over, opts, src) {
  NB._reset();
  SRC = src || { rows: ROWS, strip: [ROWS[0], ROWS[7], ROWS[6]] };   // (as A sends it: row objects - a Short, a hidden one)
  EL = { board: El(), saved: El(), channel: El(), tx: El() };
  S = studio(over); gone = []; asked = []; askYes = true;
  NB.mount(Object.assign({ board: EL.board, saved: EL.saved, channel: EL.channel, transcript: EL.tx, fetch: S.f, go: h => { gone.push(h); GONE.push(h); } }, opts || {}));
  await NB._settle();
}
const unesc = s => String(s).replace(/&quot;/g, '"').replace(/&#39;/g, "'").replace(/&lt;/g, "<").replace(/&gt;/g, ">").replace(/&amp;/g, "&");
function buttons(html) {
  const list = [], re = /<button\b([^>]*)>([\s\S]*?)<\/button>/g;
  let m;
  while ((m = re.exec(html))) {
    const a = {}, ra = /([\w-]+)(?:="([^"]*)")?/g;
    let x;
    while ((x = ra.exec(m[1]))) a[x[1]] = x[2] === undefined ? true : unesc(x[2]);
    const ds = {};
    for (const k of Object.keys(a)) if (k.startsWith("data-")) ds[k.slice(5).replace(/-([a-z])/g, (_, c) => c.toUpperCase())] = a[k];
    list.push({ ds, a, label: unesc(m[2].replace(/<[^>]+>/g, "")), disabled: a.disabled === true });
  }
  return list;
}
const BH = () => EL.board.innerHTML;
const txt = h => unesc(String(h).replace(/<[^>]+>/g, " ")).replace(/\s+/g, " ");
const grid = html => { const i = html.indexOf('<div class="nb-grid">'); return i < 0 ? "" : html.slice(i); };
const ids = html => [...html.matchAll(/<article class="nb-card" data-id="([\w-]{11})"/g)].map(m => m[1]);
function cardOf(id, html) { const g = grid(html || BH()), i = g.indexOf(`<article class="nb-card" data-id="${id}"`); return i < 0 ? "" : g.slice(i, g.indexOf("</article>", i) + 10); }
const actsOf = c => buttons(c).map(b => b.ds.nb).filter(Boolean).sort();
function order() { const g = grid(BH()), dv = g.indexOf('class="nb-div"'); const all = ids(g); return { all, ranked: dv < 0 ? all : ids(g.slice(0, dv)) }; }
const note = k => { const m = BH().match(new RegExp(`data-nbf="${k}"[\\s\\S]*?<small>([^<]*)</small>`)); return m ? unesc(m[1]) : null; };
const sortNote = () => { const m = BH().match(/<p class="nb-note">(Ranks [^<]*)<\/p>/); return m ? unesc(m[1]) : null; };
async function click(place, ds, extra) {
  const b = { dataset: Object.assign({}, ds), disabled: false };
  const e = Object.assign({ target: { closest: () => b }, preventDefault() {}, shiftKey: false }, extra || {});
  (EL[place].h.click || []).forEach(fn => fn(e));
  await NB._settle();
}
async function pick(k, value) {
  const e = { target: { dataset: { nbf: k }, value: String(value), checked: value === true } };
  (EL.board.h.change || []).forEach(fn => fn(e));
  await NB._settle();
}
const btnOf = (html, nb, v) => buttons(html).find(b => b.ds.nb === nb && (v === undefined || b.ds.v === v || b.ds.c === v || b.ds.a === v || b.ds.s === v || b.ds.h === v));
const same = (a, b) => JSON.stringify(a) === JSON.stringify(b);
const L1 = "LONG0000001", L2 = "LONG0000002", L3 = "LONG0000003", L4 = "LONG0000004", L5 = "LONG0000005", L6 = "LONG0000006";
const junk = h => (txt(h).match(/\bundefined\b|\bNaN\b|\[object|\bnull\b/g) || []);
function tiles(html) {                                 // the channel card's tiles, each with the heading above it: [{g, label, value}]
  const out = [], re = /<p class="nb-sg">([\s\S]*?)<\/p>|<div class="nb-st"><span>([\s\S]*?)<\/span><b>([\s\S]*?)<\/b><\/div>/g;
  let m, g = "";
  while ((m = re.exec(html))) { if (m[1] !== undefined) g = txt(m[1]).trim(); else out.push({ g, label: txt(m[2]).trim(), value: txt(m[3]).trim() }); }
  return out;
}
const tileOf = (html, g, label) => (tiles(html).find(x => x.g === g && x.label === label) || {}).value;
const vidReads = () => S.calls.filter(c => c.url.startsWith("/api/nicheapp/videos"));

(async () => {
  try {
    // ---------------------------------------------------------------- reading
    await page();
    const reads = S.calls.map(c => c.method + " " + c.url).sort();
    res(same(reads, ["GET /api/feeds?auto=0", "GET /api/niche", "GET /api/niche/blueprint", "GET /api/niche/boards", "GET /api/nicheapp/videos?type=long", "GET /api/start"]),
        "mounted: it reads the Long tab and the five Saved routes, all GET, nothing sent before a click", reads);
    res(!EL.board.hidden && !EL.channel.hidden && !EL.tx.hidden, "its places are shown once it is mounted");
    res(BH().includes(">All videos</h2>") && BH().includes("Long videos (6)") && BH().includes("Shorts (3)") && BH().includes("Type not known (1)"),
        "All videos: the Long / Shorts tabs with their counts (7 long ones read, one hidden in a feed: 6), 'type not known' as its own tab", txt(BH()).slice(0, 300));
    let o = order();
    res(same(o.all, [L6, L1, L5, L2, L4]) && same(o.ranked, [L6, L1, L5, L2]),
        "Long first, hide far on by default, views per hour ranks the uploads up to 30 days old, the one with no date follows after the divider", o);
    res(!o.all.includes("LONG0000007") && !ids(BH()).includes("LONG0000007"), "a video the member hid in a feed (Not for me) never shows, not even in the strip");
    res(sortNote() === "Ranks 4 of 5: uploads up to 30 days old. Views per hour is an average since upload, so older ones would mislead.",
        "the sort says how many it ranks and why", sortNote());
    res(BH().includes("Not ranked by this sort (1)"), "the divider names the videos this sort does not rank");
    res(!o.all.some(v => v.startsWith("SHRT") || v.startsWith("UNKN")), "never a Short or a 'type not known' video in the Long tab");
    // ---------------------------------------------------------------- the numbers on a card
    const c1 = cardOf(L1), c2 = cardOf(L2), c4 = cardOf(L4);
    res(c1.includes("about 2 d ago") && c1.includes('class="nb-ab"') && c2.includes("10 d ago") && !c2.includes("about"),
        "a bucket age says 'about' (with why on hover), an exact one does not", [c1.match(/about[^<]*/), c2.match(/\d+ d ago/)]);
    res(c4.includes("date not read") && !/views\/h/.test(c4), "no date: 'date not read' and no views per hour (never guessed)");
    res(c1.includes("24K views") && c1.includes("read 2 hours ago") && c1.includes("8K subscribers") && c1.includes("read 3 days ago"),
        "the views and the subscribers each show their own read time", txt(c1).slice(0, 300));
    res(txt(c4).includes("read 5 days ago, up to 3 d older"), "a source that keeps older numbers says how much older (views_late)", txt(c4).slice(0, 200));
    res(c1.includes("×3.2 its usual") && c1.includes("×4.1 the niche") && unesc(c1).includes("last 30 settled uploads") && unesc(c1).includes("x so far, it can still rise"),
        "x its usual (with how many uploads its median holds, 'so far' while growing) and x the niche on a feed row");
    res(/class="nb-x"[^>]*>×3\.2 its usual so far</.test(c1) && c2.includes(">×1.5 its usual<") && !c2.includes("so far"),
        "x still growing (under 4 days old at that read) says 'so far' on the card itself, not only on hover (a touch screen shows no title)", c1.match(/class="nb-x"[^>]*>[^<]*/g));
    res(c2.includes("&lt;b&gt;bold&lt;/b&gt;") && !c2.includes("<img src=x") && !c2.includes("<b>bold</b>"), "a title is text, never HTML (other people's words)");
    const c6 = cardOf(L6);
    res(c1.includes("My feeds: History") && c2.includes("Search: roman empire") && cardOf(L5).includes("Breakout: History") && c4.includes("Niche Finder: roman empire")
        && c6.includes("Its watch page, read before") && c6.includes("Read by the Script Reaper"), "each card says where it came from");
    // ---------------------------------------------------------------- the filters
    res(note("subs") === "5 of 6 have this number" && note("views") === "6 of 6 have this number" && note("age") === "5 of 6 have this number"
        && note("chage") === "3 of 6 have this number" && note("len") === "5 of 6 have this number" && note("faceless") === "2 of 6 have this number"
        && note("far") === "1 of 6 is far" && note("niche") === null,
        "every filter says how many of the tab have its number (no niche picked: no 'this niche' filter)",
        ["subs", "views", "age", "chage", "len", "faceless", "far", "niche"].map(k => [k, note(k)]));
    await pick("subs", 10000);
    res(same(order().all, [L1]), "subscribers under 10K: a video whose subscribers were never read drops out", order().all);
    res(BH().includes('data-nb="clear"'), "a filter is set: Clear filters is there");
    await pick("subs", 0); await pick("views", 100000);
    res(same(order().all, [L4]), "views over 100K", order().all);
    await pick("views", 0); await pick("age", 7);
    res(same(order().all, [L6, L1, L5]), "uploaded within 7 days: the latest a bucket age can be (2 weeks ago = out), no date = out", order().all);
    await pick("age", 0); await pick("chage", 12);
    res(same(order().all, [L6, L1]), "channel under 12 months (read channels only)", order().all);
    await pick("chage", 0); await pick("len", 20);
    res(same(order().all, [L6, L2]), "length 20+ min", order().all);
    await pick("len", 0); await pick("faceless", true);
    res(same(order().all, [L1]), "faceless only: an unchecked video drops out", order().all);
    await pick("faceless", false); await pick("subs", 10000); await pick("views", 1000000);
    res(BH().includes("No video here matches these filters.") && btnOf(BH(), "clear"), "nothing left: says so, with Clear filters");
    await click("board", { nb: "clear" });
    res(same(order().all, [L6, L1, L5, L2, L4]) && /data-nbf="far"[^>]*checked/.test(BH()), "Clear filters: back to the defaults (hide far on)", order().all);
    // ---------------------------------------------------------------- the sorts and their ages
    await pick("far", false);
    o = order();
    res(same(o.ranked, [L6, L1, L5, L2]) && same(o.all, [L6, L1, L5, L2, L3, L4]),
        "hide far off: the far video shows, and its 40-day-old views per hour is not ranked with the new ones", o);
    res(BH().includes("Long videos (6)") && o.all.length === 6 && note("subs") === "5 of 6 have this number" && BH().includes("6 of 6 shown"),
        "with no filter on, the tab's label, the filter notes and the footer count the same videos (the hidden one in none)", [o.all.length, note("subs")]);
    res(txt(cardOf(L3)).includes("read 1 hour ago, up to 7 d older") && txt(cardOf(L3)).includes("subscribers not read"), "a feed item kept from an earlier refresh: up to 7 d older; subscribers never read say so");
    const SORTS = [["xc", [L5, L1, L2], [L5, L1, L2, L6, L3, L4], "Ranks 3 of 6: videos whose channel was read with at least 8 settled uploads."],
      ["xn", [L3, L1, L6], [L3, L1, L6, L5, L2, L4], "Ranks 3 of 6: videos from your feeds, against their feed's median."],
      ["vps", [L1, L2], [L1, L2, L6, L5, L3, L4], "Ranks 2 of 6: uploads up to 90 days old whose channel's subscribers were read."],
      ["new", [L6, L1, L5, L2, L3], [L6, L1, L5, L2, L3, L4], "Ranks 5 of 6: videos with an upload date."],
      ["views", [L4, L3, L5, L6, L2, L1], [L4, L3, L5, L6, L2, L1], "Ranks 6 of 6: videos with a view count."]];
    for (const [k, ranked, all, nt] of SORTS) {
      await click("board", { nb: "sort", s: k });
      o = order();
      res(same(o.ranked, ranked) && same(o.all, all) && sortNote() === nt && BH().includes(`aria-pressed="true" data-nb="sort" data-s="${k}"`),
          `sort ${k}: ranks only what it can, the rest follow`, [o, sortNote()]);
    }
    await click("board", { nb: "sort", s: "vph" });
    await click("board", { nb: "tab", s: "shorts" });
    res(S.calls.filter(c => c.url === "/api/nicheapp/videos?type=shorts").length === 1, "the Shorts tab is read when it is opened, on its own (?type=shorts)");
    o = order();
    res(same(o.ranked, ["SHRT0000001", "SHRT0000002"]) && same(o.all, ["SHRT0000001", "SHRT0000002", "SHRT0000003"]) && !o.all.some(v => v.startsWith("LONG")),
        "the Shorts tab: Shorts only, ranked against Shorts (a 100-day-old Short's views per hour follows)", o);
    res(!cardOf("SHRT0000002").includes("its usual") && !cardOf("SHRT0000002").includes('class="nb-x'), "a fallback Short (below the outlier bar) gets no outlier badge");
    await click("board", { nb: "sort", s: "xc" });
    res(same(order().ranked, []) && BH().includes("Not ranked by this sort (3)") && sortNote() === "Ranks 0 of 3: videos whose channel was read with at least 8 settled uploads.",
        "x its usual never ranks a fallback row (nothing ranked: the divider says so on top)", [order(), sortNote()]);
    await click("board", { nb: "sort", s: "vps" });
    res(same(order().ranked, []), "small channel - big views ranks no upload older than 90 days", order());
    await click("board", { nb: "tab", s: "unknown" });
    res(same(order().all, ["UNKN0000001"]) && S.calls.some(c => c.url === "/api/nicheapp/videos?type=unknown"), "the 'type not known' tab holds only that video", order().all);
    await click("board", { nb: "sort", s: "vph" }); await click("board", { nb: "tab", s: "long" }); await pick("far", true);
    res(S.calls.filter(c => c.url === "/api/nicheapp/videos?type=long").length === 1, "a tab read once is not read again when it is opened again");
    // ---------------------------------------------------------------- the buttons, only where allowed
    res(same(actsOf(cardOf(L1)), ["channel", "hide", "sat", "save", "script", "sim", "tx"]), "a feed row: Save, Not for me, Script, Is it saturated?, Channel, Transcript, Similar", actsOf(cardOf(L1)));
    res(same(actsOf(cardOf(L2)), ["channel", "sat", "script"]), "a search row: no Save / Not for me (it would be saved as a bare id and steer the feed), no Transcript / Similar when none is kept", actsOf(cardOf(L2)));
    res(same(actsOf(cardOf(L4)), ["channel", "sat", "script"]) && same(actsOf(cardOf(L5)), ["channel", "sat", "script"]), "a run row and a breakout row: no Save / Not for me");
    res(same(actsOf(cardOf(L6)), ["hide", "sat", "save", "script"]) && cardOf(L6).includes('<span class="nb-chn">Space Now</span>'), "no Channel without a real channel id", actsOf(cardOf(L6)));
    const before = S.calls.length;
    await click("board", { nb: "save", v: L2 });
    res(S.calls.length === before, "Save pressed on a search row anyway: nothing is sent");
    await click("board", { nb: "save", v: L1 });
    let last = S.calls[S.calls.length - 1];
    res(last.method === "POST" && last.url === "/api/feeds/s1/save" && same(last.body, { vid: L1 }) && btnOf(cardOf(L1), "save").label === "★ Saved" && btnOf(cardOf(L1), "save").a.class.includes("on"),
        "Save on a feed row: POST /api/feeds/<its section>/save {vid}, then it shows Saved", last);
    res(EL.saved.innerHTML.includes("Saved videos (2)"), "the Saved list follows at once");
    await click("board", { nb: "save", v: L1 });
    last = S.calls[S.calls.length - 1];
    res(last.method === "DELETE" && last.url === "/api/feeds/saved/" + L1 && btnOf(cardOf(L1), "save").label === "☆ Save", "Saved again = Unsave: DELETE /api/feeds/saved/<vid>", last);
    await click("board", { nb: "hide", v: L6 });
    last = S.calls[S.calls.length - 1];
    res(last.url === "/api/feeds/s2/hide" && same(last.body, { vid: L6, channel: false }) && !order().all.includes(L6), "Not for me: POST /api/feeds/<section>/hide {vid}, the card goes", last);
    await click("board", { nb: "script", v: L2 });
    last = S.calls[S.calls.length - 1];
    res(last.url === "/api/scripts/request" && same(last.body, { kind: "catalog", url: "https://youtu.be/" + L2 }) && asked.length === 1
        && asked[0][0] === L.t("feeds.ask.sent") && gone.includes("scripts") && btnOf(cardOf(L2), "script").disabled,
        "Script: a catalogue request for that video, then 'open the Script Reaper?' (yes = its step)", [last, asked, gone]);
    await click("board", { nb: "sat", v: L2 });
    last = S.calls[S.calls.length - 1];
    res(last.url === "/api/niche/saturation" && same(last.body, { link: "https://www.youtube.com/watch?v=" + L2 }) && gone.includes("niche"), "Is it saturated?: the check of that video's link, in the Niche Finder", last);
    await click("board", { nb: "tab", s: "shorts" }); await click("board", { nb: "sat", v: "SHRT0000001" });
    last = S.calls[S.calls.length - 1];
    res(same(last.body, { link: "https://www.youtube.com/shorts/SHRT0000001" }), "a Short is checked by its Shorts link", last.body);
    await click("board", { nb: "tab", s: "long" });
    // ---------------------------------------------------------------- a 423: the studio's words, never retried; the window's error codes worded
    await page({ "POST /api/scripts/request": { status: 423, body: { error: "Updates paused: this copy starts no new work until it updates" } } });
    await click("board", { nb: "script", v: L2 });
    await new Promise(r => setTimeout(r, 60)); await NB._settle();
    const sent = S.calls.filter(c => c.url === "/api/scripts/request");
    res(sent.length === 1 && BH().includes("Updates paused: this copy starts no new work until it updates") && asked.length === 0 && !btnOf(cardOf(L2), "script").disabled,
        "a 423: the studio's own words on the board, one request only, never retried", [sent.length, asked]);
    res(S.calls.filter(c => c.url.startsWith("/api/nicheapp/videos")).length === 1, "nothing is polled: the videos were read once");
    await page(null, null, { status: 500, body: { error: "read" } });
    res(BH().includes("Could not read the videos: one of its files could not be read") && btnOf(BH(), "reload"), "the window's error code is worded ('read'), with Try again", txt(BH()).slice(0, 200));
    SRC = { rows: ROWS, strip: [] };
    await click("board", { nb: "reload" });
    res(BH().includes("Long videos (6)"), "Try again reads it again");
    // ---------------------------------------------------------------- a list cut on its way (the owner's PC, 2026-12-01: the 1 MB list reset
    // after ~1 MB, the board said "No videos yet"): read again by itself, twice; never an empty board
    let cuts = 1;
    const cut = { ok: true, status: 200, json: async () => { throw new TypeError("network error"); } };
    const cutting = async (u, o) => (/^\/api\/nicheapp\/videos/.test(u) && cuts-- > 0 ? cut : S.f(u, o));
    await page(null, { fetch: cutting, again: [5, 5] });
    let nv = S.calls.filter(c => c.url.startsWith("/api/nicheapp/videos?type=long")).length;
    res(BH().includes("Long videos (6)") && !BH().includes("No videos yet.") && nv === 1,
        "a list cut on its way once: read again by itself, the cards show", [nv, txt(BH()).slice(0, 160)]);
    cuts = 2;
    const down = async (u, o) => { if (/^\/api\/nicheapp\/videos/.test(u) && cuts-- > 0) throw new TypeError("Failed to fetch"); return S.f(u, o); };
    await page(null, { fetch: down, again: [5, 5] });
    res(BH().includes("Long videos (6)"), "no answer at all twice (the studio restarting): the 3rd read shows the cards", txt(BH()).slice(0, 160));
    cuts = 99;
    await page(null, { fetch: cutting, again: [5, 5] });
    res(BH().includes("Could not read the videos: the answer was cut off on the way") && btnOf(BH(), "reload") && !BH().includes("No videos yet."),
        "cut 3 times: the error in words + Try again, never 'No videos yet'", txt(BH()).slice(0, 200));
    cuts = 0;
    await click("board", { nb: "reload" });
    res(BH().includes("Long videos (6)"), "then Try again reads it whole");
    await page(null, null, { status: 500, body: { error: "read" } });
    nv = S.calls.filter(c => c.url.startsWith("/api/nicheapp/videos?type=long")).length;
    res(nv === 1, "an answer the studio gave (a 500) is never read again by itself", nv);
    // a tab whose videos are all hidden: the next tab with some opens, each tab read once (never back and forth for ever)
    const HIDE = r => Object.assign({}, r, { hidden: true });
    await page(null, null, { rows: ROWS.map(r => (r.short === null ? r : HIDE(r))), strip: [] });
    let vr = vidReads().map(c => c.url);
    res(same(vr, ["/api/nicheapp/videos?type=long", "/api/nicheapp/videos?type=shorts", "/api/nicheapp/videos?type=unknown"]) && same(order().all, ["UNKN0000001"])
        && BH().includes("Long videos (0)") && BH().includes("Shorts (0)") && BH().includes("Type not known (1)"),
        "every long video and Short hidden: the 'type not known' tab opens, each tab read once, its label counts what it can show", vr);
    await page(null, null, { rows: ROWS.map(HIDE), strip: [] });
    vr = vidReads().map(c => c.url);
    res(vr.length === 3 && new Set(vr).size === 3 && BH().includes("No videos yet."), "every video hidden: three reads, one per tab, then it stops", vr);
    // ---------------------------------------------------------------- the channel card
    await page();
    await click("board", { nb: "channel", c: C1, v: L1 });
    let ch = EL.channel.innerHTML;
    res(S.calls.some(c => c.url === "/api/nicheapp/channel/" + C1) && gone.includes("channel:" + C1), "Channel: its card is read (files only) and the window goes to Study (#channel:<id>)");
    res(ch.includes("Chan Full") && ch.includes("Numbers read 3 days ago") && ch.includes("Opportunity 72/100") && ch.includes("8K") && ch.includes("5 mo")
        && ch.includes("NEWV upload 0") && ch.includes("Newest Shorts") && ch.includes("SHUP upload 0") && ch.includes("Top outlier title") && ch.includes("Median Short views")
        && ch.includes("one hit: a single video holds most views") && ch.includes("slow cadence"),
        "a full read: its numbers with their read time, the opportunity, its checks, newest uploads, newest Shorts and top outliers", txt(ch).slice(0, 600));
    res(ids(ch).length === 0 && (ch.match(/NEWV upload/g) || []).length === 12, "the 12 newest uploads (a list of links, not cards)");
    let tl = tiles(ch);
    res(tileOf(ch, "Long videos", "Uploads a week") === "2.5" && tileOf(ch, "Long videos", "Median views") === "7K" && tileOf(ch, "Long videos", "Views per subscriber") === "0.9"
        && tileOf(ch, "Long videos", "Best x its usual") === "×6.3 its usual" && tileOf(ch, "Long videos", "Last upload") === "about 2 d ago"
        && tileOf(ch, "Shorts", "Median Short views") === "1K" && tl[0].g === "" && tl[1].g === "" && tl[2].g === "Long videos" && tl[tl.length - 1].g === "Shorts",
        "a full read: the numbers that count long uploads only sit under 'Long videos', the Shorts' own under 'Shorts' (never one read as the "
        + "whole channel's); the last upload is a list date: 'about'", tl);
    res(/NEWV upload 0<\/a><small>[^<]*×1\.1 its usual so far/.test(ch) && /NEWV upload 1<\/a><small>[^<]*×1\.1 its usual ·/.test(ch),
        "the channel card's upload lists say 'so far' on an upload still growing, never on a settled one", (ch.match(/NEWV upload [01]<\/a><small>[^<]*/g) || []));
    res(ch.includes("Views a month (estimate):") && ch.includes("$300 to $900") && ch.includes("YouTube Partner bar (estimate):") && ch.includes("meets the public-number bar")
        && !/monetised|meets_bar/i.test(ch), "money only as a range marked estimate, the Partner bar as an estimate (never 'monetised')");
    res(!BH().includes("$") && !BH().includes("estimate"), "no money and no estimate on a video card");
    const chb = buttons(ch).filter(b => b.ds.nb === "chact").map(b => b.ds.a).sort();
    res(same(chb, ["analyze", "comments", "ideas", "sat", "similar"]), "its buttons are the Niche Finder's own jobs", chb);
    await click("channel", { nb: "chact", a: "similar", c: C1 });
    last = S.calls[S.calls.length - 1];
    res(last.url === "/api/niche/search" && same(last.body, { seed: "https://www.youtube.com/channel/" + C1 }) && asked.some(a => a[0] === L.t("na.ch.started")) && gone.includes("niche"),
        "Similar channels: the Niche Finder's search of this channel, then 'open it?'", last);
    await click("channel", { nb: "chact", a: "analyze", c: C1 });
    last = S.calls[S.calls.length - 1];
    res(last.url === "/api/niche/analyze" && same(last.body, { url: "https://www.youtube.com/channel/" + C1 }), "Analyze with Claude: the Niche Finder's own request", last);
    await click("board", { nb: "channel", c: C2, v: L2 });
    ch = EL.channel.innerHTML;
    res(ch.includes("Chan Light") && ch.includes("Only its short list was read") && ch.includes("not read") && !ch.includes("estimate") && !ch.includes("Opportunity")
        && !ch.includes("Top outliers"), "a light read: its own numbers, 'age not read', no estimates, no outliers", txt(ch).slice(0, 400));
    res(tileOf(ch, "Long videos", "Uploads a week") === "at least 3.9" && tileOf(ch, "Long videos", "Last upload") === "about 15 d ago",
        "a light read whose 50 listed uploads all fall inside 90 days: its weekly rate is a floor and says 'at least', never the exact rate", tiles(ch));
    await click("saved", { nb: "channel", c: C3 });
    ch = EL.channel.innerHTML;
    res(ch.includes("Chan Thin") && ch.includes("under 8 settled uploads") && !ch.includes("×4 its usual"), "a thin channel (under 8 settled uploads): no x its usual, it says why", txt(ch).slice(0, 300));
    res(ch.includes("Opportunity: not scored - under 8 settled uploads") && !ch.includes("Opportunity 40/100") && !ch.includes("beat 2x its median")
        && !ch.includes("only 5 months old") && tileOf(ch, "Long videos", "Hit rate (2x+)") === "not read",
        "a thin card: no opportunity score and none of its why-lines (they rest on its hit rate and x, which the card hides too)", txt(ch).slice(0, 500));
    res(tileOf(ch, "Long videos", "Last upload") === "today", "a last upload 0 whole days ago reads 'today' (never a made-up '1 h ago')", tiles(ch));
    res(tileOf(ch, "Shorts", "Best x its usual") === "under 8 Shorts read" && !ch.includes("×3 its usual"), "4 Shorts read: no Shorts x, it says why", tiles(ch));
    await click("board", { nb: "channel", c: C4, v: L4 });
    res(EL.channel.innerHTML.includes("This channel was never read."), "a channel never read says so");
    NB.openChannel(C5); await NB._settle();
    ch = EL.channel.innerHTML; tl = tiles(ch);
    res(tl.length > 2 && tl[2].g === "Shorts" && tileOf(ch, "Shorts", "Median Short views") === "50K" && tileOf(ch, "Shorts", "Views per subscriber") === "2.5"
        && tileOf(ch, "Shorts", "Best x its usual") === "×9 its usual", "a Shorts channel (as A answers it): its Shorts' own numbers first - views per subscriber, best x", tl);
    res(tileOf(ch, "Long videos", "Uploads a week") === "0" && tileOf(ch, "Long videos", "Median views") === "not read" && tileOf(ch, "Long videos", "Views per subscriber") === "not read"
        && tileOf(ch, "Long videos", "Last upload") === "not read" && tileOf(ch, "Long videos", "Best x its usual") === "under 8 settled uploads",
        "... no settled long upload: no long median and no long views per subscriber (never a 0 read as the channel's), 0 long uploads a week", tl);
    res(ch.includes("Opportunity 55/100") && ch.includes("median views 2.5x its subscribers"), "... its opportunity still shows (no long upload, so no long x in it)");
    // ---------------------------------------------------------------- the transcript panel (read-only)
    await click("board", { nb: "tx", v: L1 });
    const tx = EL.tx.innerHTML;
    res(S.calls.some(c => c.url === "/api/nicheapp/transcript/" + L1) && gone.includes("tx:" + L1), "Transcript: read from the files, in Study (#tx:<id>)");
    res(tx.includes("Read 24 hours ago") && tx.includes("Chapters") && tx.includes("Intro") && tx.includes("The fall") && tx.includes(">1:05</a>") && tx.includes("Most replayed")
        && tx.includes("Timed lines") && tx.includes("Second line") && tx.includes("?t=65"), "chapters, timed lines and the replay peaks, each time a link to that moment", txt(tx).slice(0, 500));
    res(tx.includes("&lt;script&gt;x()&lt;/script&gt;") && !tx.includes("<script"), "other people's words are text, never run");
    res(!/<textarea|<input|contenteditable/i.test(tx) && !buttons(tx).some(b => /copy/i.test(b.ds.nb || "") || /copy/i.test(b.label)),
        "read-only: no field, no Copy button (whole-text Copy waits for the owner's call)", buttons(tx).map(b => b.ds.nb));
    res(same(buttons(tx).map(b => b.ds.nb), ["script"]) && btnOf(tx, "script").label === "Write a script in this format", "its one button: Write a script in this format");
    await click("tx", { nb: "script", v: L1 });
    last = S.calls[S.calls.length - 1];
    res(last.url === "/api/scripts/request" && same(last.body, { kind: "catalog", url: "https://youtu.be/" + L1 }), "Write a script in this format = the Script Reaper's catalogue request", last);
    NB.openTranscript(L5); await NB._settle();
    res(EL.tx.innerHTML.includes("Only the plain text was kept, with no times.") && EL.tx.innerHTML.includes("plain words kept with no times") && EL.tx.innerHTML.includes("Very long: only its first part shows here."),
        "no timings kept: the plain text; a cut one says so");
    NB.openTranscript(L2); await NB._settle();
    res(EL.tx.innerHTML.includes("This video's words were not read yet.") && btnOf(EL.tx.innerHTML, "script"), "a video not read yet says so (a Script Reaper request reads it)");
    NB.openTranscript(L4); await NB._settle();
    res(EL.tx.innerHTML.includes("one of its files could not be read"), "a 500 'read' is worded, never a code on the page", txt(EL.tx.innerHTML).slice(0, 200));
    // ---------------------------------------------------------------- similar videos
    await click("board", { nb: "sim", v: L1 });
    let sim = BH().slice(BH().indexOf('class="nb-sim"'), BH().indexOf("</section>", BH().indexOf('class="nb-sim"')));
    res(S.calls.some(c => c.url === "/api/nicheapp/similar/" + L1) && sim.includes("Recommended next to: Rome fell in one night") && sim.includes("kept 24 hours ago")
        && ids(sim).join() === "SIMV000000A,SIMV000000B", "Similar: YouTube's up-next list a feed refresh kept, with when", txt(sim).slice(0, 300));
    res(!buttons(sim).some(b => b.ds.nb === "save" || b.ds.nb === "hide"), "no Save / Not for me on a similar video (not a feed row)");
    await click("board", { nb: "simx" });
    res(!BH().includes('class="nb-sim"'), "closed");
    NB.openSimilar(L6); await NB._settle();
    res(BH().includes("No up-next list was kept for this video."), "no list kept: says so");
    // ---------------------------------------------------------------- the New outliers strip
    await page();
    let strip = BH().slice(BH().indexOf('class="nb-strip"'), BH().indexOf('<div class="nb-tabs"'));
    res(BH().includes("New outliers") && same(ids(strip), [L1, "SHRT0000001"]), "the New outliers strip from the answer's strip (a Short too, a hidden one never)", ids(strip));
    res(same(actsOf(strip.slice(strip.indexOf('data-id="SHRT0000001"'))).slice(0, 7), ["channel", "hide", "sat", "save", "script"]), "a strip card has its buttons (feed rows: Save too)");
    await page(null, null, { rows: ROWS, strip: ["LONG0000001"] });
    strip = BH().slice(BH().indexOf('class="nb-strip"'), BH().indexOf('<div class="nb-tabs"'));
    res(same(ids(strip), [L1]), "a strip given as ids", ids(strip));
    await page(null, null, { rows: ROWS, strip: [] });
    res(!BH().includes('class="nb-strip"'), "no new outlier: no strip");
    // ---------------------------------------------------------------- Saved
    await page();
    const sv = EL.saved.innerHTML;
    res(!EL.saved.hidden && sv.includes("Saved videos (1)") && sv.includes("Saved channels (1)") && sv.includes("Box Channel") && sv.includes("Analysed channels (1)")
        && sv.includes("Saturation checks (1)") && sv.includes("What viewers ask for (1)") && sv.includes("1 person") && sv.includes("Past searches (1)")
        && sv.includes("Idea boards (1)") && sv.includes("12 ideas"), "Saved: one read-only list of what the member kept", txt(sv).slice(0, 500));
    res(!sv.includes("Niche blueprints"), "the blueprint route answered 404 (switched off): its group is hidden");
    res(!buttons(sv).some(b => ["save", "hide", "unsave"].includes(b.ds.nb)) && !/<input|<textarea/.test(sv), "read-only: nothing to change there");
    for (const [h, what] of [["niche:sat=k1-long", "a saturation check"], ["niche:run=20261130-run1", "a past search"], ["niche:board=roman", "an idea board"], ["niche", "a comment set"]]) {
      gone = [];
      await click("saved", { nb: "go", h });
      res(same(gone, [h]), `${what} opens where it lives (#${h})`, gone);
    }
    await click("saved", { nb: "channel", c: C3 });
    res(S.calls.some(c => c.url === "/api/nicheapp/channel/" + C3) && gone.includes("channel:" + C3), "a saved channel opens its channel card");
    await page({ "GET /api/niche/blueprint": { status: 200, body: { runs: [{ id: "bp1", words: "roman empire", state: "done", created: NOW - D }] } } });
    res(EL.saved.innerHTML.includes("Niche blueprints (1)") && btnOf(EL.saved.innerHTML, "go", "niche:bp=bp1"), "the blueprint switched on: its group shows and opens #niche:bp=<id>");
    const none = { status: 404, body: null };
    await page({ "GET /api/feeds?auto=0": none, "GET /api/start": none, "GET /api/niche": none, "GET /api/niche/boards": none, "GET /api/niche/blueprint": none });
    res(EL.saved.hidden === true && !EL.saved.innerHTML.includes("nb-g"), "every Saved route answers 404: Saved is hidden");
    res(BH().includes("Long videos (6)"), "... and All videos still works");
    // ---------------------------------------------------------------- this niche
    await page(null, { sid: "s1" });
    res(note("niche") === "2 of 6 are in this niche", "a niche picked: 'this niche only' says how many of the tab are in it", note("niche"));
    await pick("niche", true);
    res(same(order().all, [L1]), "this niche only (hide far still on)", order().all);
    NB.setNiche(null); await NB._settle();
    res(note("niche") === null && same(order().all, [L6, L1, L5, L2, L4]), "no niche picked any more: the filter goes");
    // ---------------------------------------------------------------- 60 cards + Show more; a capped tab
    const BULK = Array.from({ length: 130 }, (_, i) => ({ id: "BULK" + String(i).padStart(7, "0"), title: "Bulk " + i, channel: "Bulk", cid: C2, short: false,
      views: 1000 + i, views_at: NOW - 3600, vph: 1000 - i, age_days: 1, age_hi: 1, age_exact: true, src: [{ kind: "search", label: "bulk" }] }));
    await page(null, null, { rows: BULK, strip: [] });
    res(ids(grid(BH())).length === 60 && BH().includes("60 of 130 shown") && btnOf(BH(), "more").label === "Show more (70 left)", "60 cards at a time, then Show more (no endless scroll)");
    await click("board", { nb: "more" });
    res(ids(grid(BH())).length === 120 && btnOf(BH(), "more").label === "Show more (10 left)", "Show more: 60 more");
    await click("board", { nb: "more" });
    res(ids(grid(BH())).length === 130 && !btnOf(BH(), "more") && BH().includes("130 of 130 shown"), "all shown: no Show more");
    await click("board", { nb: "sort", s: "views" });
    res(ids(grid(BH())).length === 60, "a new sort starts again at 60");
    await page(null, null, { rows: BULK, strip: [], cap: 100, total: 20000 });
    res(BH().includes("The newest 100 of your 20,000 videos are here.") && BH().includes("Long videos (20,000)"), "a capped tab says how many it shows of how many", txt(BH()).slice(0, 400));
    // ---------------------------------------------------------------- an empty studio
    await page(null, null, { rows: [], strip: [] });
    res(BH().includes("No videos yet.") && !BH().includes('class="nb-tabs"'), "nothing read yet: says where videos come from");
    // ---------------------------------------------------------------- inside the Niche window (app/static/nicheapp.js drives it)
    {
      class IO { constructor() {} observe() {} disconnect() {} }       // (a panel the window keeps hidden never comes into view)
      globalThis.IntersectionObserver = IO;
      let appSid = "s1";
      const appGo = [], inners = [];
      const NicheApp = { go: h => { appGo.push(h); GONE.push(h); }, niche: () => ({ id: appSid, name: "History" }), inner: p => inners.push(p), view: () => ({}) };
      NB._reset();
      SRC = { rows: ROWS, strip: [] };
      EL = { board: El(), saved: El(), channel: El(), tx: El() };
      const none4 = { status: 404, body: null };
      S = studio({ "GET /api/feeds?auto=0": none4, "GET /api/start": none4, "GET /api/niche": none4, "GET /api/niche/boards": none4 });
      NB.mount({ app: NicheApp, el: { videos: EL.board, saved: EL.saved, channel: EL.channel, tx: EL.tx }, fetch: S.f });
      await NB._settle();
      res(S.calls.length === 0 && Object.values(EL).every(e => e.hidden === true), "the window mounts it: nothing is read before a panel shows, and the board never touches the panels' hidden (the window's router does)");
      NB.show("videos", ""); await NB._settle();
      res(S.calls.some(c => c.url === "/api/nicheapp/videos?type=long") && BH().includes("Long videos (6)") && Object.values(EL).every(e => e.hidden === true),
          "show('videos'): the board reads and draws, still never un-hiding a panel");
      res(note("niche") === "2 of 6 are in this niche", "the niche picked in the window (NicheApp.niche()) without a setNiche", note("niche"));
      appSid = "s2"; NB.niche({ id: "s2", name: "Space" }); await NB._settle();
      res(note("niche") === "1 of 6 is in this niche", "niche(section): the window's new pick redraws the board", note("niche"));
      res(EL.saved.innerHTML.includes("Nothing kept yet."), "every Saved route failed: in the window, Saved says so (its panel is the window's to show)");
      await click("board", { nb: "channel", c: C1, v: L1 });
      res(same(appGo, ["#channel:" + C1]) && S.calls.some(c => c.url === "/api/nicheapp/channel/" + C1), "a channel name: the window's own address #channel:<id> (NicheApp.go), the card is read", appGo);
      NB.show("channel", C2); await NB._settle();
      res(S.calls.some(c => c.url === "/api/nicheapp/channel/" + C2) && appGo.length === 1 && EL.channel.innerHTML.includes("Chan Light"),
          "show('channel', <id>) (a reload of #channel:<id>): that card, with no second hand-off");
      NB.show("channel", C2); await NB._settle();
      res(S.calls.filter(c => c.url === "/api/nicheapp/channel/" + C2).length === 1, "the same card shown again is not read again");
      NB.show("tx", L1); await NB._settle();
      res(S.calls.some(c => c.url === "/api/nicheapp/transcript/" + L1) && appGo.length === 1 && EL.tx.innerHTML.includes("Timed lines"), "show('tx', <id>): that transcript");
      await click("board", { nb: "sim", v: L1 });
      res(same(inners, ["sim=" + L1]) && BH().includes("Recommended next to:"), "Similar keeps its place in the window's address (NicheApp.inner: #videos:sim=<id>)", inners);
      await click("board", { nb: "simx" });
      res(same(inners, ["sim=" + L1, ""]) && !BH().includes('class="nb-sim"'), "closed: the address part goes too");
      NB.show("videos", "sim=" + L1); await NB._settle();
      res(BH().includes("Recommended next to:") && inners.length === 2, "show('videos', 'sim=<id>') (a reload): the similar list opens again, no new address");
      delete globalThis.IntersectionObserver;
    }
    // ---------------------------------------------------------------- the window stays open for days: a list shown again is read again
    {
      const realNow = Date.now;
      let skew = 0;
      Date.now = () => realNow() + skew;               // (the board's clock: a minute passes when the test says so)
      try {
        const NicheApp = { go: h => GONE.push(h), niche: () => ({ id: "s1", name: "History" }), inner: () => {}, view: () => ({}) };
        NB._reset();
        const rows0 = ROWS.slice();
        SRC = { rows: rows0, strip: [] };
        EL = { board: El(), saved: El(), channel: El(), tx: El() };
        S = studio();
        NB.mount({ app: NicheApp, el: { videos: EL.board, saved: EL.saved, channel: EL.channel, tx: EL.tx }, fetch: S.f });
        await NB._settle();
        const feedReads = () => S.calls.filter(c => c.url === "/api/feeds?auto=0").length;
        NB.show("videos", ""); await NB._settle();
        res(vidReads().length === 1 && feedReads() === 1 && EL.saved.innerHTML.includes("Saved videos (1)"), "the first show reads the Long tab and Saved, once");
        res(btnOf(cardOf(L1), "save").label === "☆ Save", "(a feed row not saved yet)");
        S.saved.add(L1);                               // elsewhere in the window: Save in My feeds (a frame), and a new search's video
        rows0.push({ id: "NEWS0000777", title: "A new search's video", channel: "New", cid: C4, short: false, secs: 600, views: 5000, views_at: NOW, age_days: 1,
          age_lo: 1, age_hi: 1, age_exact: true, vph: 200, src: [{ kind: "search", label: "new words" }] });
        NB.show("saved", ""); await NB._settle();
        res(feedReads() === 2 && EL.saved.innerHTML.includes("Saved videos (2)") && EL.saved.innerHTML.includes("Saved " + L1),
            "Saved is read again each time it shows: a save made in My feeds is there (GET /api/feeds?auto=0, files only)", feedReads());
        res(btnOf(cardOf(L1), "save").label === "★ Saved", "... and that video's card in All videos shows it saved (never a second Save from an old star)");
        NB.show("saved", ""); NB.show("saved", ""); await NB._settle();
        res(feedReads() === 3, "two shows while it reads: one read (they wait for the same answer)", feedReads());
        await click("board", { nb: "sort", s: "views" }); await pick("far", false); await click("board", { nb: "tab", s: "long" });
        NB.show("videos", ""); await NB._settle();
        res(vidReads().length === 1 && !ids(BH()).includes("NEWS0000777"), "All videos shown again within a minute: not read again (nothing is polled)");
        skew += 61e3;
        const shownWas = 120;
        NB._state().shown = shownWas;                  // (as after two Show more)
        NB.show("videos", ""); await NB._settle();
        const st = NB._state();
        res(vidReads().length === 2 && ids(BH()).includes("NEWS0000777") && BH().includes("Long videos (7)") && st.tab === "long" && st.sort === "views"
            && st.f.far === false && st.shown === shownWas, "shown again over a minute later: its tab is read again - the new video and its count are "
            + "there, the tab, sort, filters and Show more kept", [vidReads().length, st.tab, st.sort, st.f.far, st.shown]);
        let mid = null;                                // a slow answer: the cards read before stay up while it reads
        skew += 61e3;
        const slow = S.f;
        S = Object.assign({}, S, { f: async (u, o) => { mid = BH(); return slow(u, o); } });
        NB.mount({ fetch: S.f });
        NB.show("videos", ""); await NB._settle();
        res(mid && ids(mid).includes(L1) && !mid.includes('class="nb-wait"'), "while a tab is read again its cards stay up (no 'Loading' flash, no lost place)");
        const v0 = vidReads().length;
        NB._front(); await NB._settle();
        res(vidReads().length === v0, "the window back in front within the minute: nothing read");
        skew += 61e3;
        NB._front(); await NB._settle();
        res(vidReads().length === v0, "the window back in front with All videos hidden (another step shows): nothing read");
        EL.board.hidden = false;                       // (the window's router shows the board's panel)
        NB._front(); await NB._settle();
        res(vidReads().length === v0 + 1, "the window back in front over a minute later, showing All videos: its tab is read again");
        skew += 61e3;
        SRC = { status: 500, body: { error: "read" } };
        NB.show("videos", ""); await NB._settle();
        res(ids(BH()).includes(L1) && BH().includes("Could not read the videos: one of its files could not be read") && btnOf(BH(), "reload"),
            "a read again that fails: the cards read before stay, the error and Try again above them", txt(BH()).slice(0, 300));
        SRC = { rows: rows0, strip: [] };
        await click("board", { nb: "tab", s: "shorts" });
        skew += 61e3;
        const v1 = vidReads().length;
        await click("board", { nb: "tab", s: "long" });
        res(vidReads().length === v1 + 1 && vidReads()[v1].url === "/api/nicheapp/videos?type=long" && !BH().includes("Could not read"),
            "a tab opened again over a minute after its read: read again (its error gone with the new answer)");
        S.R["GET /api/feeds?auto=0"] = { status: 500, body: null };
        NB.show("saved", ""); await NB._settle();
        res(EL.saved.innerHTML.includes("Saved videos (2)") && EL.saved.innerHTML.includes("Saved channels (1)"),
            "Saved read again while a route fails: that group keeps what it showed (never emptied by one failed read)");
      } finally {
        Date.now = realNow;
      }
    }
    // ---------------------------------------------------------------- Arabic
    L = lang("ar");
    await page();
    await click("board", { nb: "channel", c: C1, v: L1 });
    res(BH().includes("فيديوهات طويلة (6)") && !BH().includes("Long videos") && EL.channel.innerHTML.includes("تقدير") && EL.saved.innerHTML.includes("القنوات المحفوظة (1)"),
        "the board in Arabic: its own words, no English left", txt(BH()).slice(0, 300));
    res(same(L.missing(), []) && !junk(BH() + EL.channel.innerHTML + EL.saved.innerHTML).length, "every text it asks for exists", [L.missing(), junk(BH())]);
    L = lang("en");
    // ---------------------------------------------------------------- 3. Builder A's own sample answers
    if (SAMPLE && fs.existsSync(SAMPLE)) {
      const A = JSON.parse(fs.readFileSync(SAMPLE, "utf8")), V = A["GET /api/nicheapp/videos"] || {};
      const rows = Array.isArray(V.rows) ? V.rows : [], cid = (A["GET /api/nicheapp/channel/<cid> (full read)"] || {}).id;
      const rt = {}, keyOf = (k, path) => { rt["GET " + path] = { status: 200, body: A[k] }; };
      keyOf("GET /api/nicheapp/channel/<cid> (full read)", "/api/nicheapp/channel/" + cid);
      keyOf("GET /api/nicheapp/channel/<cid> (light read)", "/api/nicheapp/channel/" + (A["GET /api/nicheapp/channel/<cid> (light read)"] || {}).id);
      keyOf("GET /api/nicheapp/channel/<cid> (never read)", "/api/nicheapp/channel/" + (A["GET /api/nicheapp/channel/<cid> (never read)"] || {}).id);
      for (const k of ["", " (no captions kept)", " (never read)"]) keyOf("GET /api/nicheapp/transcript/<vid>" + k, "/api/nicheapp/transcript/" + (A["GET /api/nicheapp/transcript/<vid>" + k] || {}).id);
      for (const k of ["", " (none kept)"]) keyOf("GET /api/nicheapp/similar/<vid>" + k, "/api/nicheapp/similar/" + (A["GET /api/nicheapp/similar/<vid>" + k] || {}).id);
      await page(rt, null, { rows, strip: V.strip || [] });
      const seen = [];
      for (const tp of ["long", "shorts", "unknown"]) {
        await click("board", { nb: "tab", s: tp }); await pick("far", false);
        const want = rows.filter(r => !r.hidden && (r.short === true ? "shorts" : r.short === false ? "long" : "unknown") === tp).map(r => r.id).sort();
        seen.push([tp, same(ids(grid(BH())).sort(), want), junk(BH())]);
      }
      res(rows.length > 0 && seen.every(x => x[1] && !x[2].length), "A's sample: every row draws in its own tab, no undefined / NaN / [object on the page", seen);
      const outs = [];
      for (const k of Object.keys(rt)) {
        const p = k.slice(4);
        if (p.includes("/channel/")) NB.openChannel(p.split("/").pop());
        else if (p.includes("/transcript/")) NB.openTranscript(p.split("/").pop());
        else NB.openSimilar(p.split("/").pop());
        await NB._settle();
        const h = p.includes("/channel/") ? EL.channel.innerHTML : p.includes("/transcript/") ? EL.tx.innerHTML : BH();
        outs.push([p, junk(h), /nb-msg" role="alert"/.test(h)]);
      }
      res(outs.length === 8 && outs.every(x => !x[1].length && !x[2]), "A's sample: the 3 channel cards, 3 transcripts and 2 similar lists draw without an error or a junk word", outs);
      const full = A["GET /api/nicheapp/channel/<cid> (full read)"];
      NB.openChannel(full.id); await NB._settle();
      res(EL.channel.innerHTML.includes("(estimate)") && EL.channel.innerHTML.includes("meets the public-number bar") === (full.estimate && full.estimate.ypp === "meets_bar"),
          "A's sample: the full read's money is a range marked estimate, its Partner bar worded");
    } else {
      res(true, "A's sample answers are not here yet (tools/fixtures/nicheapp_sample.json comes with app/nicheapp.py): part 3 skipped");
    }
    // ---------------------------------------------------------------- across every page above
    const bad = ALL_CALLS.filter(c => /^\/api\/(alerts|autopilot)(\b|\/|\?|$)/.test(c.url) || (c.method === "GET" && /^\/api\/feeds(\?|$)/.test(c.url) && !c.url.includes("auto=0")));
    res(!bad.length, "never GET /api/alerts or /api/autopilot (they hide feed items), GET /api/feeds only with ?auto=0", bad);
    const hashes = GONE.filter(h => !/^#?(scripts|niche|niche:(sat|run|board|bp)=[\w-]+|channel:UC[\w-]{22}|tx:[\w-]{11})$/.test(h));
    res(!hashes.length, "every hand-off is one of the window's steps or a Niche Finder part", hashes);
    res(netUsed === 0, "no network at all (every socket refused, no real fetch)", netUsed);
  } catch (e) {
    res(false, "the node checks ran to the end", String((e && e.stack) || e));
  }
  finish();
})();
"""


def node_rows():
    hf = os.path.join(TMP, "harness.js")
    with open(hf, "w", encoding="utf-8") as f:
        f.write(HARNESS)
    args = [shutil.which("node"), hf, os.path.join(STATIC, "i18n.js"), os.path.join(STATIC, "nicheboard.js"),
            os.path.join(STATIC, "i18n", "en.json"), os.path.join(STATIC, "i18n", "ar.json"), SAMPLE if os.path.isfile(SAMPLE) else ""]
    r = subprocess.run(args, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=180, cwd=TMP)
    try:
        return json.loads(r.stdout.strip().splitlines()[-1])
    except (ValueError, IndexError):
        return [[False, "the node checks ran", (r.stdout.strip()[-600:] + " | " + r.stderr.strip()[-900:])]]


try:
    # ==================================================================================== 1. the files
    print("1. the files")
    src = read("app", "static", "nicheboard.js")
    code = code_only(src)
    ok(src.splitlines()[0] == read("app", "static", "tabs.js").splitlines()[0], "nicheboard.js line 1 = the licence line of tabs.js")
    # line ends: git stores these files with LF and turns them into CRLF on a Windows checkout only (core.autocrlf) - so this
    # checkout's own line end (app/server.py's) is the one asked for, never a mix; the language files are read line by line either way
    CRLF = b"\r\n" in open(os.path.join(ROOT, "app", "server.py"), "rb").read()

    def one_ending(b, crlf=None):
        """the bytes use one line end only - this checkout's (crlf True = CRLF, False = LF) - and hold at least one"""
        crlf = CRLF if crlf is None else crlf
        return b.count(b"\n") == b.count(b"\r\n") > 0 if crlf else b"\r" not in b and b.count(b"\n") > 0

    changed = ["app/static/nicheboard.js", "app/static/ideation.html", "library/suggest.json", "studio/suggest.py", ".claude/skills/ideation/SKILL.md",
               "tools/nicheboard_selftest.py"] + [f"app/static/i18n/{l}.json" for l in LANGS]
    mixed = [p for p in changed if not one_ending(open(os.path.join(ROOT, *p.split("/")), "rb").read())]
    ok(not mixed, f"this checkout's line ends ({'CRLF' if CRLF else 'LF'}, never mixed) in every file of this change" + (f" - not so in {mixed}" if mixed else ""))
    ok(one_ending(b"a\nb\n", False) and not one_ending(b"a\r\nb\n", False) and not one_ending(b"a\r\nb\r\n", False)
       and one_ending(b"a\r\nb\r\n", True) and not one_ending(b"a\r\nb\n", True) and not one_ending(b"a\nb\n", True),
       "the line-end check: an LF checkout (a Mac / Linux clone) wants LF, a CRLF one CRLF, a mix never passes")
    ok(not re.search(r"(?<![\w$.])(?:(?:window|self|globalThis|top|parent)\.)?(?:confirm|alert|prompt)\(", src),
       "no browser confirm() / alert() / prompt() (the Claude app's Browser pane answers no or never shows them)")
    ok(not re.search(r"clipboard|execCommand|contenteditable|<textarea|<input(?![^>]*type=\"checkbox\")", code, re.I),
       "no clipboard, no text field: the transcript and Saved stay read-only (a filter checkbox is the only input)")
    ok(not re.search(r"/api/(alerts|autopilot)\b", code), "the code never names GET /api/alerts or /api/autopilot (they hide feed items)")
    feeds = re.findall(r"/api/feeds[^\"'`]*", code)
    get_feeds = [f for f in feeds if not f.startswith("/api/feeds/")]                  # (/api/feeds/<sid>/save ... are its POST / DELETE)
    ok(get_feeds == ["/api/feeds?auto=0"], f"GET /api/feeds only as /api/feeds?auto=0 (the plain GET starts the daily refresh): {get_feeds}")
    en = json.load(open(os.path.join(STATIC, "i18n", "en.json"), encoding="utf-8"))
    key_call = re.compile(r"(?<![\w$.])(?:(?:I18N|core|c2|window\.I18N)\.)?(t|th|tn)\(\s*([\"'`])((?:(?!\2)[^\\]|\\.)*?)\2")
    used = {m.group(3) for m in key_call.finditer(code)}
    plain = sorted(k for k in used if "${" not in k)
    built = sorted({k.split("${")[0] for k in used if "${" in k})
    miss = [k for k in plain if k not in en and f"{k}.other" not in en] + [p for p in built if not any(k.startswith(p) for k in en)]
    ok(plain and not miss, f"every text it asks for is in en.json ({len(plain)} keys, {len(built)} built from a prefix)" + (f" - missing {miss}" if miss else ""))
    def board_block(text):
        """one language file's text, whatever its line ends -> (how many nav.editor_title lines, the board's keys, the keys right after
        nav.editor_title)"""
        rows = text.splitlines()
        at = [i for i, r in enumerate(rows) if re.match(r'^\s*"nav\.editor_title":', r)]
        keys = [re.match(r'^\s*"([^"]+)":', r).group(1) for r in rows if re.match(r'^\s*"([^"]+)":', r)]
        after = []
        for r in (rows[at[0] + 1:] if len(at) == 1 else []):
            m = re.match(r'^\s*"([^"]+)":', r)
            if not m or not m.group(1).startswith(GROUPS):
                break
            after.append(m.group(1))
        return len(at), [k for k in keys if k.startswith(GROUPS)], after

    blocks = {}
    for l in LANGS:
        n_at, mine, after = board_block(read("app", "static", "i18n", f"{l}.json", raw=True))
        if n_at != 1 or not mine:
            ok(False, f"{l}.json: one nav.editor_title line and the board's keys"); continue
        blocks[l] = mine
        ok(after == mine and len(mine) == len(set(mine)), f"{l}.json: the {len(mine)} board lines are one block right after nav.editor_title")
    en_raw = read("app", "static", "i18n", "en.json", raw=True)
    as_lf = en_raw.replace("\r\n", "\n")
    ok(board_block(as_lf)[0] == 1 and board_block(as_lf) == board_block(as_lf.replace("\n", "\r\n")) == board_block(en_raw),
       "the language files read the same with LF line ends (a Mac / Linux clone) as with CRLF: the same block, the same keys")
    base = lambda k: k.rsplit(".", 1)[0] if k.rsplit(".", 1)[-1] in FORMS["ar"] else k
    en_b = {base(k) for k in blocks.get("en", [])}
    plural_b = {base(k) for k in blocks.get("en", []) if base(k) != k}
    for l, mine in blocks.items():
        want = {k for k in en_b if k not in plural_b} | {f"{b}.{f}" for b in plural_b for f in FORMS[l]}
        ok(set(mine) == want, f"{l}.json: the same keys as English, every plural form of {l} ({len(plural_b)} plural keys)"
           + ("" if set(mine) == want else f" - missing {sorted(want - set(mine))[:4]}, extra {sorted(set(mine) - want)[:4]}"))
    # Ideation: the link beside #hint, never inside it
    ide = read("app", "static", "ideation.html")
    tr = Tree(); tr.feed(ide)
    link = next((e for e in tr.all if e["a"].get("id") == "nicheWin"), None)
    hint = next((e for e in tr.all if e["a"].get("id") == "hint"), None)
    ups = []
    u = link["up"] if link else None
    while u is not None:
        ups.append(u); u = u["up"]
    ok(link is not None and hint is not None and hint not in ups and link["up"] is hint["up"] and link["tag"] == "a" and link["a"].get("href") == "/nicheapp"
       and link["a"].get("data-i18n") == "na.board.open_window",
       "Ideation: 'Open in its own window' is its own element beside #hint (the same row), never inside it - mark() rewrites #hint")
    ok("if(was!==s)hint.innerHTML=HINT[s];" in ide and 'fetch("/api/nicheapp/open",{method:"POST",headers:{"Content-Type":"application/json","X-Studio":"1"}' in ide
       and "body:JSON.stringify(step?{step}:{})" in ide and "const step=STEPS[cur]?cur:null;" in ide
       and 'window.open("/nicheapp"+(step?"#"+step:""),"_blank","noopener")' in ide and "own=r.ok&&(await r.json()).window===true" in ide,
       "it asks the studio for its own window at the step shown (POST /api/nicheapp/open {step}, X-Studio: 1), else /nicheapp#<step> in a tab")
    # the suggest answer and its check
    sm = json.load(open(os.path.join(ROOT, "library", "suggest.json"), encoding="utf-8"))
    nw = next((f for f in sm["features"] if f.get("key") == "niche_window"), {})
    ok(nw.get("kind") == "try" and nw.get("used") == "nichewin_used" and {"niche_found", "update_done", "idle"} <= set(nw.get("after") or {})
       and nw.get("yes") == "python -m app.nicheapp open --pane", "suggest.json: niche_window (try; after niche_found / update_done / idle; yes = python -m app.nicheapp open --pane)")
    from studio import suggest as SG
    was = SG.PROJ
    SG.PROJ = os.path.join(TMP, "projects"); os.makedirs(SG.PROJ)
    before = SG.CHECKS["nichewin_used"]({})
    open(os.path.join(SG.PROJ, ".nicheapp_seen"), "w").close()
    ok(before is False and SG.CHECKS["nichewin_used"]({}) is True, "studio/suggest.py: nichewin_used = projects/.nicheapp_seen (the window was opened)")
    SG.PROJ = was
    sk = [ln for ln in read(".claude", "skills", "ideation", "SKILL.md").splitlines() if "app.nicheapp" in ln]
    ok(len(sk) == 1 and len(sk[0]) <= 60, f"the ideation skill: one pointer line of 60 characters at most ({[len(x) for x in sk]})")

    # ==================================================================================== 2. + 3. node
    print("2. the board in node (fake page, fake studio, no network)" + ("" if os.path.isfile(SAMPLE) else " - 3. A's sample answers: not here yet"))
    if not shutil.which("node"):
        print("  skip  node is not on this PC (the HyperFrames setup installs it)")
    else:
        rows = node_rows()
        ok(len(rows) >= 60, f"the node checks ran ({len(rows)} of them)")
        for good, what, detail in rows:
            ok(good, what if good else f"{what} -> {detail}")
finally:
    shutil.rmtree(TMP, ignore_errors=True)

if FAILED:
    raise SystemExit(f"FAILED: {len(FAILED)} of {N[0]}\n  " + "\n  ".join(FAILED))
print(f"\nALL OK ({N[0]} checks)")
