"""The Ideation steps' (i) popups (Papa Tahibou TALL 2026-11-14, on a screenshot of the Ideation tab: "since its all stacked up here ... maybe just
add the name for example My feeds and there is a notice button i) ... when user click an extra small popup shows up explaining what
it does and how to use it, he can close it, that way the page doesnt look stacked up and messy").
No studio, no network: it reads app/static/ideation.html, theme.css and the 7 language files, then runs the real page in the
studio's own headless Chrome against a tiny local server (127.0.0.1, every API answered with a stand-in, every other host refused).

  .venv\\Scripts\\python.exe tools\\ideation_info_selftest.py     -> "ALL OK (N checks)" or every failed check, then "FAILED: x of N"

  1. the markup: the tablist holds 6 .stepw wrappers (role="none"), each = its tab (role="tab": circle + name, no description line)
     + ONE (i) button next to it - never inside it, no button inside any button -, the (i) is no tab (no role, not in the tabs' arrow
     cycle, reachable by Tab), aria-haspopup / aria-expanded / aria-controls; the one popup #stepInfo (role="dialog",
     aria-labelledby, hidden, outside the tablist, a close button named "Close"); the "Start here" hint line stays; theme.css
     follows the new markup (the night glow of the open step) and has the popup's night card
  2. the languages: every popup key in all 7 files, really translated (never the English copy), French with "tu", {step} kept;
     each explainer names the button the member really sees on that page in that language (start.find, feeds.add.button, ...);
     English = 2-4 short sentences a step; the old card descriptions (ideation.step.*) are gone everywhere
  3. headless Chrome (skipped without the studio's Chrome or node_modules/puppeteer-core): each (i) is named "About <step>", opens
     ITS popup under its card without switching the step, one at a time (another (i) swaps it), closes on x, Esc, a click outside,
     a click in the step's page and the same (i); focus goes into it and back to its (i) (x / Esc); the arrow keys move between the
     tabs only and Tab reaches the (i); the popup stays inside the window (first + last card, a narrow window, a short one,
     Arabic right to left - its (i) on the card's left), a centred sheet on a phone; Classic + Night draw it; no page error
  4. short windows (no room under or above a card: a quarter-screen window, a landscape phone, below 1100 px where the header
     takes two rows; English, German, Arabic): every popup sits beside its card - never over its own card or its (i), which stays
     clickable -, its arrow at the (i), inside the window; when the page scrolls it follows its card, and closes (focus on its (i),
     the page not scrolled back) once the (i) has left the window"""
import os as _yo, sys as _ys; _ys.path.insert(0, _yo.path.dirname(_yo.path.dirname(_yo.path.abspath(__file__))))  # licence: also when run by path
from yta_license import require as _yta_require; _yta_require()
import glob, json, os, re, shutil, subprocess, sys, tempfile, threading, time
from html.parser import HTMLParser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from app import i18n as I                                       # noqa: E402

STATIC = os.path.join(ROOT, "app", "static")
LANGS = ("en", "de", "es", "pt-BR", "fr", "nl", "ar")
STEPS = ("start", "feeds", "autopilot", "niche", "scripts", "voices")
NAMES = {"feeds": "My feeds", "autopilot": "Autopilot", "niche": "Niche Finder", "scripts": "Script Reaper", "voices": "My voices"}
# the buttons each explainer tells the member to press - the same words as on that page, in every language
BUTTONS = {"start": ["start.find", "start.save_feed"], "feeds": ["feeds.add.button", "feeds.card.save"],
           "autopilot": ["autopilot.setup.start", "autopilot.setup.mode_tracker"], "niche": ["niche.find.go"],
           "scripts": ["scripts.cat.go"], "voices": ["voices.setup_btn", "voices.add"]}
KEYS = ["ideation.start_short", "ideation.info.about", "ideation.info.how_label", "common.close"] + \
       [f"ideation.info.{s}.{p}" for s in STEPS for p in ("what", "how")]
N, FAILED = [0], []
TMP = tempfile.mkdtemp(prefix="ideation_info_selftest_")


def ok(cond, what):
    N[0] += 1
    if not cond:
        FAILED.append(what); print(f"  FAIL {what}"); return False
    print(f"  ok  {what}")
    return True


def read(*p):
    with open(os.path.join(ROOT, *p), encoding="utf-8") as f:
        return f.read()


class Tree(HTMLParser):
    """the page as a small element tree: {tag, a (attrs), kids, up, text}"""
    VOID = {"area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta", "param", "source", "track", "wbr"}

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.root = {"tag": "#doc", "a": {}, "kids": [], "up": None, "text": ""}
        self.cur, self.all = self.root, []

    def handle_starttag(self, tag, attrs, void=False):
        el = {"tag": tag, "a": dict(attrs), "kids": [], "up": self.cur, "text": ""}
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

    def handle_data(self, data):
        el = self.cur
        while el is not None:
            el["text"] += data
            el = el["up"]


def cls(el):
    return el["a"].get("class", "").split()


def ups(el):
    u = el["up"]
    while u is not None:
        yield u
        u = u["up"]


def desc(el):
    for k in el["kids"]:
        yield k
        yield from desc(k)


def node_rows(js, *args, timeout=240):
    """run a harness in node; it prints one JSON list of [good, what, detail] as its last line"""
    hf = os.path.join(TMP, "harness.js")
    with open(hf, "w", encoding="utf-8") as f:
        f.write(js)
    r = subprocess.run([shutil.which("node"), hf, *args], capture_output=True, text=True, encoding="utf-8", errors="replace",
                       timeout=timeout)
    try:
        return json.loads(r.stdout.strip().splitlines()[-1])
    except (ValueError, IndexError):
        return [[False, "the browser checks ran", (r.stdout.strip()[-500:] + " | " + r.stderr.strip()[-900:])]]


# ---------------------------------------------------------------------------------------- 3. the page in headless Chrome
# a stand-in studio: the real page + static files; /api/* answers a neutral value; the step pages are a plain page to click in
STUB_API = {"/api/settings": {"lang": None, "look": "night"}, "/api/jobs": [], "/api/flags": {}, "/api/version": {},
            "/api/alerts": {"items": [], "unseen": 0}, "/api/autopilot/status": {}}


class Stub(BaseHTTPRequestHandler):
    # keep-alive (every answer has its Content-Length): with HTTP/1.0 (one connection per request) Windows reset about one page in
    # six's synchronous i18n/<lang>.json load (ERR_CONNECTION_RESET after ~19 s: the page showed its keys, or its load timed out)
    protocol_version = "HTTP/1.1"

    def log_message(self, *a):
        pass

    def _send(self, code, body, ctype):
        b = body if isinstance(body, bytes) else body.encode("utf-8")
        self.send_response(code); self.send_header("Content-Type", ctype); self.send_header("Content-Length", str(len(b)))
        self.send_header("Cache-Control", "no-store"); self.end_headers(); self.wfile.write(b)

    def do_GET(self):
        path = self.path.split("?")[0].split("#")[0]
        if path == "/ideation":
            return self._send(200, read("app", "static", "ideation.html"), "text/html; charset=utf-8")
        if path.startswith("/static/"):
            f = os.path.normpath(os.path.join(STATIC, *path[len("/static/"):].split("/")))
            if f.startswith(STATIC) and os.path.isfile(f):
                ext = os.path.splitext(f)[1]
                ct = {".js": "application/javascript", ".css": "text/css", ".json": "application/json", ".png": "image/png",
                      ".html": "text/html; charset=utf-8"}.get(ext, "application/octet-stream")
                with open(f, "rb") as fh:
                    return self._send(200, fh.read(), ct)
            return self._send(404, "Not Found", "text/plain")
        if path.startswith("/api/"):
            return self._send(200, json.dumps(STUB_API.get(path, {})), "application/json")
        if path in ("/start", "/feeds", "/autopilot", "/niche", "/scripts", "/voices"):
            return self._send(200, f'<!doctype html><html><head><meta charset="utf-8"><title>{path}</title></head>'
                                   f'<body style="margin:0;min-height:100vh;background:#123"><main id="stub">{path}</main></body></html>',
                              "text/html; charset=utf-8")
        return self._send(404, "Not Found", "text/plain")

    def do_POST(self):
        n = int(self.headers.get("Content-Length") or 0)
        if n:
            self.rfile.read(n)                               # (read the body: the connection stays open for the next request)
        self._send(200, "{}", "application/json")


BROWSER_JS = r"""
"use strict";
const [, , PUP, EXE, BASE, PROFILE] = process.argv, out = [];
const res = (good, what, detail) => out.push([!!good, what, detail === undefined ? "" : JSON.stringify(detail)]);
const finish = code => { console.log(JSON.stringify(out)); process.exit(code); };
setTimeout(() => { res(false, "the browser checks finished within 200 s"); finish(1); }, 200000).unref();
const sleep = ms => new Promise(r => setTimeout(r, ms));
(async () => {
  const puppeteer = require(PUP);
  const browser = await puppeteer.launch({executablePath: EXE, headless: true, pipe: true, userDataDir: PROFILE,
    args: ["--no-first-run", "--no-default-browser-check", "--disable-gpu", "--disable-extensions",
           "--host-resolver-rules=MAP * ~NOTFOUND, EXCLUDE 127.0.0.1"]});
  const errors = [];
  async function open(w, h, lang, look) {
    const page = await browser.newPage();
    page.on("pageerror", e => errors.push(`${w}x${h} ${lang}: ` + String((e && e.message) || e)));
    page.on("dialog", d => { errors.push("a browser dialog opened: " + d.type()); d.dismiss().catch(() => {}); });
    await page.setViewport({width: w, height: h});
    await page.goto(`${BASE}/ideation?lang=${lang}#feeds`, {waitUntil: "load", timeout: 30000});
    await page.waitForFunction(() => document.getElementById("frame").contentDocument &&
      document.getElementById("frame").contentDocument.getElementById("stub"), {timeout: 15000}).catch(() => {});
    if (look) await page.evaluate(l => document.documentElement.setAttribute("data-look", l), look);
    await sleep(150);
    return page;
  }
  /* the state of the page: which (i) is open, the popup's box, the focus, the selected tab */
  const state = page => page.evaluate(() => {
    const pop = document.getElementById("stepInfo"), r = pop.getBoundingClientRect(), a = document.activeElement;
    const exp = [...document.querySelectorAll(".sinfo")].filter(b => b.getAttribute("aria-expanded") === "true").map(b => b.dataset.s);
    const sel = [...document.querySelectorAll('[role="tab"][aria-selected="true"]')].map(b => b.dataset.s);
    return {open: !pop.hidden && getComputedStyle(pop).display !== "none", exp, sel, hash: location.hash,
            title: document.getElementById("stepInfoT").textContent, what: document.getElementById("stepInfoW").textContent,
            how: document.getElementById("stepInfoH").innerHTML, place: pop.dataset.place || "",
            box: {l: r.left, t: r.top, r: r.right, b: r.bottom, w: r.width, h: r.height}, vw: document.documentElement.clientWidth,
            vh: innerHeight, focusIn: pop.contains(a), focus: a ? (a.className || a.id || a.tagName) + (a.dataset && a.dataset.s ? ":" + a.dataset.s : "") : "",
            bg: getComputedStyle(pop).backgroundColor, bgi: getComputedStyle(pop).backgroundImage, frame: !!document.getElementById("frame").contentDocument.getElementById("stub")};
  });
  const rect = (page, sel) => page.evaluate(s => { const r = document.querySelector(s).getBoundingClientRect();
    return {l: r.left, t: r.top, r: r.right, b: r.bottom, cx: r.left + r.width / 2, cy: r.top + r.height / 2}; }, sel);
  const inside = s => s.box.l >= 7.5 && s.box.t >= 7.5 && s.box.r <= s.vw - 7.5 && s.box.b <= s.vh - 7.5;
  const click = async (page, sel) => { const r = await rect(page, sel); await page.mouse.click(r.cx, r.cy); await sleep(120); };
  try {
    // ------------------------------------------------------------------ a wide window, English, Night
    let page = await open(1400, 900, "en", "night");
    const names = await page.evaluate(() => [...document.querySelectorAll(".sinfo")].map(b => [b.dataset.s, b.getAttribute("aria-label"), b.title]));
    res(JSON.stringify(names) === JSON.stringify([["start","About Where to start?","About Where to start?"],["feeds","About My feeds","About My feeds"],
        ["autopilot","About Autopilot","About Autopilot"],["niche","About Niche Finder","About Niche Finder"],
        ["scripts","About Script Reaper","About Script Reaper"],["voices","About My voices","About My voices"]]),
        "each (i) is named \"About <step>\" (its aria-label and its tooltip)", names);
    let s = await state(page);
    res(!s.open && s.exp.length === 0 && s.sel.join() === "feeds" && s.frame, "at load: no popup open, My feeds is the open step", s);
    await click(page, '.sinfo[data-s="niche"]');
    s = await state(page);
    const card = await rect(page, '.stepw:has(> .sinfo[data-s="niche"])'), ib = await rect(page, '.sinfo[data-s="niche"]');
    res(s.open && s.title === "Niche Finder" && /Find channels/.test(s.how) && s.what.length > 40, "a click on Niche Finder's (i) opens its popup: name, what it does, how to use it", s);
    res(s.exp.join() === "niche", "...its (i) says aria-expanded=true (the others false)", s.exp);
    res(s.sel.join() === "feeds" && s.hash === "#feeds", "...and the step does not change (My feeds stays open, the #hash too)", [s.sel, s.hash]);
    res(s.focusIn, "...focus moves into the popup", s.focus);
    res(s.place === "below" && s.box.t >= card.b && s.box.t - card.b < 24 && inside(s), "...it opens just under its card, inside the window", [s.box, card]);
    res(s.box.w <= 320.5 && s.box.w >= 240, "...a small popup (at most 320 px wide)", s.box.w);
    res(Math.abs(s.box.r - card.r) < 1 || s.box.r <= s.vw - 7.5, "...its inline-end edge under the card's (where the (i) is)", [s.box.r, card.r]);
    const tag = await page.evaluate(() => { const a = getComputedStyle(document.getElementById("stepInfo"), "::before");
      return {content: a.content, left: parseFloat(a.left)}; });
    res(tag.content !== "none" && Math.abs(s.box.l + tag.left + 7 - ib.cx) < 3, "...its little arrow points at the (i)", [tag, s.box.l, ib.cx]);
    await click(page, '.sinfo[data-s="scripts"]');
    s = await state(page);
    res(s.open && s.title === "Script Reaper" && s.exp.join() === "scripts" && s.sel.join() === "feeds",
        "another (i) swaps the popup: one open at a time, still no step change", [s.title, s.exp, s.sel]);
    await page.keyboard.press("Escape"); await sleep(100);
    s = await state(page);
    res(!s.open && s.exp.length === 0 && s.focus === "sinfo:scripts", "Esc closes it, focus back on its (i)", [s.open, s.exp, s.focus]);
    await page.keyboard.press("Enter"); await sleep(120);
    s = await state(page);
    res(s.open && s.title === "Script Reaper" && s.focusIn, "Enter on the focused (i) opens it again (keyboard)", [s.open, s.focus]);
    await click(page, "#stepInfoX");
    s = await state(page);
    res(!s.open && s.focus === "sinfo:scripts", "x closes it, focus back on its (i)", [s.open, s.focus]);
    const xname = await page.evaluate(() => document.getElementById("stepInfoX").getAttribute("aria-label"));
    res(xname === "Close", "the x is named Close", xname);
    await click(page, '.sinfo[data-s="voices"]'); await click(page, '.sinfo[data-s="voices"]');
    s = await state(page);
    res(!s.open && s.exp.length === 0 && s.focus === "sinfo:voices", "a second click on the same (i) closes it", [s.open, s.focus]);
    await click(page, '.sinfo[data-s="start"]');
    const gap = await page.evaluate(() => { const a = document.querySelectorAll(".stepw")[1].getBoundingClientRect(); return [a.right + 6, a.top + a.height / 2]; });
    await page.mouse.click(gap[0], gap[1]); await sleep(120);
    s = await state(page);
    res(!s.open && s.exp.length === 0 && s.sel.join() === "feeds", "a click outside (between two cards) closes it", [s.open, s.sel]);
    await click(page, '.sinfo[data-s="start"]');
    await page.mouse.click(700, 700); await sleep(150);
    s = await state(page);
    res(!s.open, "a click in the step's page (the frame) closes it", s.open);
    await click(page, '.sinfo[data-s="autopilot"]');
    await click(page, "#tab-niche"); await sleep(250);
    s = await state(page);
    res(!s.open && s.sel.join() === "niche", "a click on another step closes it and opens that step", [s.open, s.sel]);
    await click(page, '.sinfo[data-s="feeds"]');
    await click(page, "#stepInfoT");
    s = await state(page);
    res(s.open, "a click inside the popup keeps it open", s.open);
    await page.keyboard.press("Tab"); await sleep(60);
    s = await state(page);
    res(s.open && s.focus === "sipx", "Tab inside it reaches its x", s.focus);
    await page.keyboard.press("Tab"); await sleep(100);
    s = await state(page);
    res(!s.open, "Tab out of it closes it", [s.open, s.focus]);
    // keyboard: the arrows move between the tabs only, Tab reaches the (i)
    await page.focus("#tab-niche");
    await page.keyboard.press("ArrowRight"); await sleep(60);
    let f = await page.evaluate(() => document.activeElement.id);
    await page.keyboard.press("ArrowLeft"); await page.keyboard.press("ArrowLeft"); await sleep(60);
    const f2 = await page.evaluate(() => document.activeElement.id);
    res(f === "tab-scripts" && f2 === "tab-autopilot", "the arrow keys move from tab to tab - never onto an (i)", [f, f2]);
    await page.focus("#tab-niche"); await page.keyboard.press("Tab"); await sleep(60);
    f = await page.evaluate(() => [document.activeElement.className, document.activeElement.dataset.s]);
    res(f[0] === "sinfo" && f[1] === "niche", "Tab from the open step reaches its (i)", f);
    const night = await state(page);
    await page.close();
    // ------------------------------------------------------------------ Classic, the first and last card, a narrow + a short window
    page = await open(1400, 900, "en", "classic");
    await click(page, '.sinfo[data-s="voices"]');
    s = await state(page);
    res(s.open && inside(s) && s.bg === "rgb(16, 19, 27)", "Classic: the popup is the classic panel, inside the window (last card)", [s.bg, s.box]);
    await page.evaluate(() => document.documentElement.setAttribute("data-look", "night")); await sleep(100);
    s = await state(page);
    res(/gradient/.test(s.bgi), "Night: the popup is the night card (theme.css #stepInfo)", s.bgi);
    await page.close();
    for (const [w, h] of [[700, 800], [1000, 700]]) {
      page = await open(w, h, "en", "night");
      for (const st of ["start", "voices"]) {
        await click(page, `.sinfo[data-s="${st}"]`);
        s = await state(page);
        res(s.open && inside(s), `${w} px window: the ${st} popup stays inside the window`, s.box);
        await page.keyboard.press("Escape"); await sleep(60);
      }
      await page.close();
    }
    page = await open(1400, 230, "en", "night");
    await click(page, '.sinfo[data-s="autopilot"]');
    s = await state(page);
    res(s.open && s.box.t >= 7.5 && s.box.b <= s.vh - 7.5, "a short window (230 px): the popup fits (it scrolls inside)", [s.box, s.vh]);
    await page.close();
    // ------------------------------------------------------------------ 4. short windows: no room under or above a card -> beside it
    /* the open popup against its own card: how much of the card it covers, what is under the (i)'s centre, where its arrow points */
    const anchor = page => page.evaluate(() => {
      const pop = document.getElementById("stepInfo"), b = document.querySelector('.sinfo[aria-expanded="true"]'), f = document.activeElement;
      const base = {place: pop.dataset.place || "", sy: Math.round(scrollY), focus: f ? f.className + (f.dataset && f.dataset.s ? ":" + f.dataset.s : "") : ""};
      if (pop.hidden || !b) return Object.assign(base, {open: false});
      const p = pop.getBoundingClientRect(), c = b.parentNode.getBoundingClientRect(), i = b.getBoundingClientRect(),
        a = getComputedStyle(pop, "::before"), ix = i.left + i.width / 2, iy = i.top + i.height / 2, px = v => parseFloat(v) || 0;
      const cover = Math.max(0, Math.min(p.right, c.right) - Math.max(p.left, c.left)) * Math.max(0, Math.min(p.bottom, c.bottom) - Math.max(p.top, c.top));
      const hit = document.elementFromPoint(ix, iy), bw = px(a.borderLeftWidth) + px(a.borderRightWidth), bh = px(a.borderTopWidth) + px(a.borderBottomWidth);
      const arrow = a.content === "none" ? null : {x: p.left + pop.clientLeft + (a.left === "auto" ? pop.clientWidth - px(a.right) - bw : px(a.left)) + bw / 2,
                                                   y: p.top + pop.clientTop + px(a.top) + bh / 2};
      const aim = base.place === "below" ? !!arrow && Math.abs(arrow.x - ix) < 3 && arrow.y > i.bottom && arrow.y < p.top
        : base.place === "right" ? !!arrow && Math.abs(arrow.y - iy) < 3 && arrow.x > c.right && arrow.x < p.left
        : base.place === "left" ? !!arrow && Math.abs(arrow.y - iy) < 3 && arrow.x < c.left && arrow.x > p.right
        : base.place === "above";                    // (the popup above its card has no arrow)
      return Object.assign(base, {open: true, cover: Math.round(cover), iFree: !!(hit && hit.closest(".sinfo") === b), aim, arrow, iy,
        box: {l: p.left, t: p.top, r: p.right, b: p.bottom, w: p.width}, card: {l: c.left, t: c.top, r: c.right, b: c.bottom},
        vw: document.documentElement.clientWidth, vh: innerHeight});
    });
    const clear = a => a.open && a.cover <= 1 && a.iFree && a.aim && a.place !== "sheet" && a.box.w >= 239.5 &&
      a.box.l >= 7.5 && a.box.t >= 7.5 && a.box.r <= a.vw - 7.5 && a.box.b <= a.vh - 7.5;
    for (const [w, h, lang] of [[844, 390, "en"], [960, 430, "en"], [911, 430, "de"], [1100, 450, "en"], [960, 470, "en"], [1024, 500, "en"],
                                [667, 375, "en"], [683, 274, "en"], [641, 360, "en"], [844, 390, "ar"]]) {
      page = await open(w, h, lang, "night");
      const bad = [], places = new Set();
      for (const st of ["start", "feeds", "autopilot", "niche", "scripts", "voices"]) {
        await click(page, `.sinfo[data-s="${st}"]`);
        const a = await anchor(page);
        places.add(a.place);
        if (!clear(a)) bad.push([st, a]);
        await page.keyboard.press("Escape"); await sleep(60);
      }
      res(bad.length === 0, `${w}x${h} (${lang}): every popup is clear of its own card and (i), its arrow at the (i), inside the window (${[...places].join(" / ")})`, bad);
      await page.close();
    }
    page = await open(844, 390, "en", "night");
    const room = await page.evaluate(() => document.documentElement.scrollHeight - innerHeight);
    await click(page, '.sinfo[data-s="scripts"]');
    const a0 = await anchor(page);
    res(clear(a0) && a0.place === "left", "844x390: Script Reaper's popup sits beside its card (left of it, room on that side)", a0);
    await page.mouse.move(200, 20); await page.mouse.wheel({deltaY: 60}); await sleep(500);
    let a1 = await anchor(page);
    res(room > 200 && a1.sy >= 40 && clear(a1) && Math.abs((a0.card.t - a1.card.t) - a1.sy) < 2,
        "...a wheel scroll moves the page and the popup follows its card (still beside it, its arrow at the (i))", [room, a1]);
    await page.mouse.wheel({deltaY: 200}); await sleep(500);
    a1 = await anchor(page);
    res(!a1.open && a1.focus === "sinfo:scripts" && a1.sy > 200,
        "...scrolled on until its (i) left the window: it closes, focus on its (i), the page stays where it was scrolled", a1);
    await page.close();
    // ------------------------------------------------------------------ Arabic (right to left), a phone
    page = await open(1300, 800, "ar", "night");
    const arName = await page.evaluate(() => document.querySelector('.sinfo[data-s="start"]').getAttribute("aria-label"));
    const startCard = await rect(page, '.stepw:has(> .sinfo[data-s="start"])'), startI = await rect(page, '.sinfo[data-s="start"]');
    res(startI.cx < startCard.cx && startCard.cx > 650, "Arabic: the (i) sits on the card's left (its inline end), the first card on the right", [startI, startCard]);
    await click(page, '.sinfo[data-s="start"]');
    s = await state(page);
    res(s.open && inside(s) && s.title === "من أين أبدأ؟" && arName === "حول من أين أبدأ؟" && s.how.includes("ابحث عن 5 نيشات"),
        "Arabic: the popup in Arabic, inside the window", [s.title, arName, s.box]);
    const dir = await page.evaluate(() => getComputedStyle(document.getElementById("stepInfo")).direction);
    res(dir === "rtl", "Arabic: the popup reads right to left", dir);
    await click(page, '.sinfo[data-s="voices"]');
    s = await state(page);
    res(s.open && inside(s), "Arabic: the last card's popup (on the left) stays inside the window", s.box);
    await page.close();
    for (const lang of ["en", "ar"]) {
      page = await open(375, 740, lang, "classic");
      for (const st of ["start", "autopilot", "voices"]) {
        await click(page, `.sinfo[data-s="${st}"]`);
        s = await state(page);
        res(s.open && s.place === "sheet" && inside(s) && Math.abs(s.box.l - (s.vw - s.box.w) / 2) <= 1 && Math.abs((s.box.t + s.box.b) / 2 - s.vh / 2) <= 2,
            `phone (${lang}): the ${st} popup is a sheet in the middle of the screen`, s.box);
        await page.keyboard.press("Escape"); await sleep(60);
      }
      const over = await page.evaluate(() => [...document.querySelectorAll(".stepw")].filter(w => {
        const b = w.querySelector(".step"); return b.scrollWidth > b.clientWidth + 1; }).map(w => w.querySelector(".step").dataset.s));
      res(over.length === 0, `phone (${lang}): no step name runs out of its card`, over);
      await page.close();
    }
    res(errors.length === 0, "no page error and no browser dialog on any of these pages", errors);
  } finally {
    await browser.close().catch(() => {});
  }
  finish(0);
})().catch(e => { res(false, "the browser checks ran", String((e && e.stack) || e)); finish(1); });
"""

try:
    # ==================================================================================== 1. the markup
    print("1. the markup (app/static/ideation.html, theme.css)")
    src = read("app", "static", "ideation.html")
    tr = Tree(); tr.feed(src)
    lists = [e for e in tr.all if e["a"].get("role") == "tablist"]
    ok(len(lists) == 1 and "steps" in cls(lists[0]), "one tablist: the steps row (.steps)")
    tl = lists[0] if lists else {"kids": []}
    wraps = tl["kids"]
    ok(len(wraps) == 6 and all(w["tag"] == "div" and "stepw" in cls(w) and w["a"].get("role") == "none" for w in wraps),
       "it holds 6 step wrappers (div.stepw role=\"none\": the tablist still owns the tabs)")
    seen = []
    for w in wraps:
        kids = w["kids"]
        tab = next((k for k in kids if k["a"].get("role") == "tab"), None)
        info = [k for k in desc(w) if "sinfo" in cls(k)]
        s = tab["a"].get("data-s") if tab else None
        seen.append(s)
        ok(tab is not None and len(kids) == 2 and kids[0] is tab and tab["tag"] == "button" and "step" in cls(tab)
           and tab["a"].get("id") == f"tab-{s}" and tab["a"].get("aria-controls") == "panel",
           f"{s}: the wrapper = its tab button (id tab-{s}) + its (i), nothing else")
        ok(len(info) == 1 and info[0]["up"] is w and info[0]["tag"] == "button" and kids[1] is info[0],
           f"{s}: exactly one (i), a button of its own next to the tab - not inside it")
        if not (tab and info):
            continue
        ia, ta = info[0]["a"], tab["a"]
        ok(ia.get("data-s") == s and ia.get("type") == "button" and "role" not in ia and "step" not in cls(info[0])
           and ia.get("tabindex") not in ("-1",),
           f"{s}: the (i) is no tab (no role, not class step = not in the arrow-key cycle) and Tab reaches it")
        ok(ia.get("aria-haspopup") == "dialog" and ia.get("aria-expanded") == "false" and ia.get("aria-controls") == "stepInfo",
           f"{s}: the (i) has aria-haspopup=dialog, aria-expanded=false, aria-controls=stepInfo")
        svg = [k for k in desc(info[0]) if k["tag"] == "svg"]
        ok(len(svg) == 1 and svg[0]["a"].get("aria-hidden") == "true" and not info[0]["text"].strip(),
           f"{s}: the (i) draws a circled i (an svg, hidden from screen readers; its name comes from the script)")
        tk = [k for k in tab["kids"]]
        ok([("n" in cls(k), "t" in cls(k)) for k in tk] == [(True, False), (False, True)] and tk[0]["a"].get("aria-hidden") == "true",
           f"{s}: the tab shows only its circle + its name")
        name = re.sub(r"\s+", " ", tk[1]["text"]).strip() if len(tk) == 2 else ""
        want = "Where to start?" if s == "start" else NAMES.get(s, "?") + ("BETA" if s == "autopilot" else "")
        ok(name == want, f"{s}: the name on the card is {want!r}" + ("" if name == want else f" (got {name!r})"))
        ok(not any(str(k["a"].get("data-i18n", "")).startswith("ideation.step.") for k in desc(tab)), f"{s}: no description line on the card")
    ok(seen == list(STEPS), f"the steps in their order: {' / '.join(STEPS)}")
    ok(not [b for b in tr.all if b["tag"] == "button" and any(u["tag"] == "button" for u in ups(b))], "no button inside a button anywhere on the page")
    sel_ok = [w["kids"][0]["a"].get("aria-selected") for w in wraps if w["kids"]]
    ok(sel_ok.count("true") == 1 and [w["kids"][0]["a"].get("tabindex") for w in wraps].count(None) == 1,
       "one tab selected (My feeds) with the only tabindex 0 (roving), the others -1")
    pop = next((e for e in tr.all if e["a"].get("id") == "stepInfo"), None)
    ok(pop is not None and pop["a"].get("role") == "dialog" and "hidden" in pop["a"] and pop["a"].get("tabindex") == "-1"
       and pop["a"].get("aria-labelledby") == "stepInfoT" and any(k["a"].get("id") == "stepInfoT" for k in desc(pop)),
       "one popup #stepInfo: role=dialog, labelled by its heading, hidden at load, focusable (tabindex -1)")
    ok(pop is not None and tl not in list(ups(pop)) and "aria-modal" not in pop["a"], "the popup sits outside the tablist (and is not modal)")
    xb = next((k for k in desc(pop) if k["a"].get("id") == "stepInfoX"), None) if pop else None
    ok(xb is not None and xb["tag"] == "button" and xb["a"].get("aria-label") == "Close" and xb["a"].get("data-i18n-aria-label") == "common.close",
       "its x is a button named Close (common.close, translated)")
    hint = next((e for e in tr.all if e["a"].get("id") == "hint"), None)
    ok(hint is not None and hint["a"].get("aria-live") == "polite" and src.index('id="hint"') > src.index('id="stepInfo"')
       and "const HINT={start:" in src and "if(was!==s)hint.innerHTML=HINT[s];" in src, "the \"Start here\" hint line under the cards stays as it was")
    ok('tabs=[...document.querySelectorAll(".step")]' in src, "the tabs' arrow keys still cycle .step (the tabs) only")
    for st in STEPS:
        ok(f't("ideation.info.{st}.what")' in src and f'th("ideation.info.{st}.how")' in src, f"the script shows {st}'s what + how (t / th)")
    ok('t("ideation.info.about",{step:infoName(b.dataset.s)})' in src and 's==="start"?t("ideation.start_short")' in src,
       "the (i)'s name = About + the name on its card, translated")
    for frag, what in (('e.key==="Escape"&&infoOn', "Esc closes it"), ('document.addEventListener("pointerdown"', "a click outside closes it"),
                       ('d.addEventListener("pointerdown",()=>infoClose(false),true)', "a click in the step's page closes it"),
                       ('if(infoOn===b)infoClose(true);else infoOpen(b);', "the same (i) toggles it, another one swaps it (infoOpen closes the open one)"),
                       ("x=Math.max(M,Math.min(x,vw-M-w));y=Math.max(M,Math.min(y,vh-M-h));", "it is kept inside the window"),
                       ('if(matchMedia("(max-width:640px)").matches)place="sheet";', "a phone (the CSS's own 640 px test): a centred sheet"),
                       ('x=side==="right"?card.right+G:card.left-G-w;', "a short window (no room under or above): beside its card"),
                       ('addEventListener("scroll",e=>{', "it follows its card when the page scrolls"),
                       ('if(back)b.focus();', "focus back to its (i)"), ("pop.focus({preventScroll:true})", "focus into it")):
        ok(frag in src, f"the script: {what}")
    ok(not re.search(r"(?<![\w$.])(?:window\.)?(?:confirm|alert|prompt)\(", src), "no browser confirm() / alert() / prompt()")
    css = src[src.index("<style>"):src.index("</style>")]
    new_css = css[css.index(".stepw{"):css.index("/* one plain line under the steps")]
    ok(not re.search(r"(?<![\w-])(margin|padding)-(left|right)\s*:|(?<![\w-])text-align\s*:\s*(left|right)", new_css)
       and "inset-inline-end" in new_css, "the new CSS is logical (inset-inline-end, padding-inline-end...): Arabic mirrors by itself")
    th = read("app", "static", "theme.css")
    ok(".steps[role=tablist]>.stepw>.step[aria-selected=\"true\"]" in th and ".steps[role=tablist]>.stepw>.step .n" in th
       and not re.search(r"\.steps\[role=tablist\]>\.step(?!w)", th), "theme.css: the night glow of the open step follows the new markup")
    ok(':root[data-look="night"] #stepInfo{' in th, "theme.css: the popup's night card")
    ok(re.search(r"\.sipop\{[^}]*background:var\(--panel,#10131b\)", css) is not None, "the popup's colours are tokens with the classic fallback")

    # ==================================================================================== 2. the languages
    print("2. the 7 language files")
    D = {l: json.load(open(os.path.join(STATIC, "i18n", f"{l}.json"), encoding="utf-8")) for l in LANGS}
    en = D["en"]
    keep = re.compile("|".join(re.escape(k) for k in sorted(I.KEEP_EN, key=len, reverse=True)))
    for k in KEYS:
        ok(all(str(D[l].get(k, "")).strip() for l in LANGS), f"{k}: in all 7 files")
        only_names = not re.search(r"[A-Za-z]{2,}", keep.sub(" ", re.sub(r"<[^>]+>|\{\w+\}", " ", en.get(k, ""))))
        same = [l for l in LANGS[1:] if D[l].get(k) == en.get(k)]
        ok(only_names or not same, f"{k}: really translated (never the English copy)" + (f" - English in {same}" if same else ""))
        ok(all(len(re.findall(r"<b>", D[l].get(k, ""))) == len(re.findall(r"<b>", en.get(k, ""))) for l in LANGS),
           f"{k}: the same <b> marks in every language")
    ok(all("{step}" in D[l].get("ideation.info.about", "") for l in LANGS), "ideation.info.about keeps {step} in every language")
    fr = " ".join(D["fr"].get(k, "") for k in KEYS)
    ok(not re.search(r"\b(vous|votre|vos)\b", fr, re.I), "French says tu (like the rest of fr.json), never vous")
    for st, bk in BUTTONS.items():
        for l in LANGS:
            how = D[l].get(f"ideation.info.{st}.how", "")
            miss = [D[l].get(b) or en.get(b) for b in bk if f"<b>{D[l].get(b) or en.get(b)}</b>" not in how]
            ok(not miss, f"{st} ({l}): the explainer names the page's own button(s)" + (f" - missing {miss}" if miss else ""))
    for l in LANGS:
        sat = re.sub(r"<[^>]+>", "", D[l].get("niche.sat.heading", "")).split("·", 1)[-1].strip()
        ok(sat and f"<b>{sat}</b>" in D[l].get("ideation.info.niche.how", ""), f"niche ({l}): names the {sat!r} box as the page does")
    for st in STEPS:
        txt = re.sub(r"<b>.*?</b>", "X", en[f"ideation.info.{st}.what"] + " " + en[f"ideation.info.{st}.how"])   # (a button name may hold a ?)
        n = len(re.findall(r"[.?!](?=\s|$)", txt))
        ok(2 <= n <= 4, f"{st} (en): {n} short sentences (2-4)")
    old = [k for l in LANGS for k in D[l] if k.startswith("ideation.step.")]
    ok(not old, "the old card descriptions (ideation.step.*) are gone from the 7 files" + (f" ({old[:3]})" if old else ""))
    users = [f for f in os.listdir(STATIC) if f.endswith((".html", ".js")) and "ideation.step." in read("app", "static", f)]
    ok(not users, "no page uses an ideation.step.* key any more" + (f" ({users})" if users else ""))
    ok(en.get("ideation.hint.feeds", "").startswith("<b>Start here:</b>"), "the hint's \"Start here:\" text is unchanged")

    # ==================================================================================== 3. headless Chrome
    print("3. the page in headless Chrome (a stand-in studio on 127.0.0.1)")
    node = shutil.which("node")
    _ch = os.path.join(os.path.expanduser("~"), ".cache", "hyperframes", "chrome", "chrome-headless-shell")
    exe = (glob.glob(os.path.join(_ch, "*", "*", "chrome-headless-shell.exe")) + glob.glob(os.path.join(_ch, "*", "*", "chrome-headless-shell")) + [None])[0]
    pup = os.path.join(ROOT, "node_modules", "puppeteer-core")
    if not (exe and os.path.isdir(pup) and node):
        print("  skip  the studio's headless Chrome or node_modules/puppeteer-core is not on this PC (the HyperFrames setup installs both)")
    else:
        srv = ThreadingHTTPServer(("127.0.0.1", 0), Stub)
        threading.Thread(target=srv.serve_forever, daemon=True).start()
        try:
            rows = node_rows(BROWSER_JS, pup, exe, f"http://127.0.0.1:{srv.server_address[1]}", os.path.join(TMP, "chrome"))
        finally:
            srv.shutdown(); srv.server_close()
        ok(len(rows) >= 30, f"the browser checks ran ({len(rows)} of them)")
        for good, what, detail in rows:
            ok(good, what if good else f"{what} -> {detail}")
finally:
    for _ in range(10):                                  # (Chrome's helpers may hold its profile a moment after it closed)
        shutil.rmtree(TMP, ignore_errors=True)
        if not os.path.exists(TMP):
            break
        time.sleep(1)

if FAILED:
    raise SystemExit(f"FAILED: {len(FAILED)} of {N[0]}\n  " + "\n  ".join(FAILED))
print(f"\nALL OK ({N[0]} checks)")
