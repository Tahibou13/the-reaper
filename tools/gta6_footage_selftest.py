"""Are-you-sure boxes that work in the Claude app's Browser pane (bug mw90zxpu, 2026-11-09: "GTA 6 FARM I CANT DOWNLOAD THE footages").

The Claude desktop app's Browser pane - where members work, the studio next to the chat - blocks the browser's own dialogs:
confirm() answers "no" at once without showing anything, alert() and prompt() never show. The GTA 6 Farm asked confirm() before
"Download the pack" (Footage tab + step 1 on Today), "Remove" (My gameplay) and "Reap this style" (Channels), so in the pane those
buttons did nothing: no request, no message, no log line. The home page's proxy-login Remove / Replace (confirm) and the Add-ons
"Rate it" (prompt) were dead there too. They all ask with app/static/ask.js now - a box drawn on the page.

  .venv\\Scripts\\python.exe tools\\gta6_footage_selftest.py        -> "ALL OK (N checks)" or the first failed check
  G6F_ALL=1 ...                                                      report every failed check instead of stopping at the first

  1. the files: no page code under app/static (every .html / .js, ask.js itself excepted) calls confirm( / alert( / prompt( - also
     not as window.confirm( ...; gta6.html, index.html and addons.html load /static/ask.js; ask.js gives ask / say / askInput
  2. node (no page, no browser): each of those buttons' own code, cut out of its page, run as in the pane (the browser's confirm /
     prompt answer "no" at once and are counted): OK or the typed answer on the page's box sends the request with the right data,
     Cancel sends nothing, the browser's own dialog is never called
  3. headless Chrome (the studio's own, from the HyperFrames setup - skipped without it): ask.js on a blank page whose browser
     dialogs answer "no" like the pane - ask(): OK / Enter -> true, Cancel / Esc / a click outside -> false, the box on top, a double
     click on the button that opened it keeps it open, Enter on a focused Cancel cancels; askInput(): the typed text / "" / null;
     say() closes; the browser's own dialog never opens
No studio, no server, no network (the Chrome page has no server and every request out of it is refused)."""
import os as _yo, sys as _ys; _ys.path.insert(0, _yo.path.dirname(_yo.path.dirname(_yo.path.abspath(__file__))))  # licence: also when run by path
from yta_license import require as _yta_require; _yta_require()
import glob, json, os, re, shutil, subprocess, tempfile, time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
STATIC = os.path.join(ROOT, "app", "static")
KEEP_GOING = os.environ.get("G6F_ALL") == "1"
N, FAILED = [0], []
for _old in glob.glob(os.path.join(tempfile.gettempdir(), "g6foot_selftest_*")):   # an earlier run's Chrome profile, left while
    if time.time() - os.path.getmtime(_old) > 600:                               # Chrome was still closing (a busy PC)
        shutil.rmtree(_old, ignore_errors=True)
TMP = tempfile.mkdtemp(prefix="g6foot_selftest_")
# the browser's own dialogs called as a function: confirm( / alert( / prompt(, also with window. / self. / globalThis. / top. /
# parent. in front - never a method of something else (I18N.prompt(, box.confirm() and never a longer name (myconfirm()
NATIVE = re.compile(r"(?<![\w$.])(?:(?:window|self|globalThis|top|parent)\.)?(?:confirm|alert|prompt)\(")
TAG = '<script src="/static/ask.js"></script>'


def ok(cond, what):
    N[0] += 1
    if not cond:
        if KEEP_GOING:
            FAILED.append(what); print(f"  FAIL {what}"); return False
        shutil.rmtree(TMP, ignore_errors=True)
        raise SystemExit(f"FAILED: {what}")
    print(f"  ok  {what}")
    return True


def read(name):
    with open(os.path.join(STATIC, name), encoding="utf-8") as f:
        return f.read()


def node_rows(js, *args, timeout=120):
    """run a harness in node; it prints one JSON list of [good, what, detail] as its last line"""
    hf = os.path.join(TMP, f"harness_{N[0]}.js")
    with open(hf, "w", encoding="utf-8") as f:
        f.write(js)
    try:
        r = subprocess.run([NODE, hf, *args], capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=timeout)
    except subprocess.TimeoutExpired:
        return [[False, f"node answered within {timeout} s", ""]]
    try:
        return json.loads((r.stdout.strip().splitlines() or ["?"])[-1])
    except ValueError:
        return [[False, "node ran the checks", (r.stderr or r.stdout).strip()[-600:]]]


# ---------------------------------------------------------------------------------------- 2. the buttons' own code, in node
BUTTONS_JS = r"""
"use strict";
const fs = require("fs"), vm = require("vm"), path = require("path");
const S = process.argv[2], out = [];
const res = (good, what, r) => out.push([!!good, what, r ? JSON.stringify({sent: r.sent, asked: r.asked, native: r.native, error: r.error || ""}) : ""]);
function grab(file, name) {                    // the page's own `async function name(...){...}` (its braces counted)
  const html = fs.readFileSync(path.join(S, file), "utf8"), i = html.indexOf("async function " + name + "(");
  if (i < 0) return null;
  for (let k = html.indexOf("{", i), d = 0; k < html.length; k++) {
    if (html[k] === "{") d++;
    else if (html[k] === "}" && --d === 0) return html.slice(i, k + 1);
  }
  return null;
}
class FD { constructor() { this.e = []; } append(k, v) { this.e.push([k, v && typeof v === "object" ? "file:" + v.name : String(v)]); } }
// one click in the pane: the browser's own confirm / prompt answer "no" at once (counted); ask() / askInput() = ask.js's box on
// the page, answering `answers` in turn; every request the code sends is recorded, none goes out
async function run(file, name, call, answers, extra) {
  const src = grab(file, name), r = {sent: [], asked: [], native: []};
  if (!src) { r.error = name + "() is not in " + file; return r; }
  const sb = Object.assign({
    console, FormData: FD, V: {},
    t: (k, p) => k + (p ? JSON.stringify(p) : ""),
    confirm() { r.native.push("confirm"); return false; },
    prompt() { r.native.push("prompt"); return null; },
    alert() { r.native.push("alert"); },
    ask: async (q, o) => { r.asked.push([q, o || {}]); return answers.shift(); },
    askInput: async (q, o) => { r.asked.push([q, o || {}]); return answers.shift(); },
    api: async (u, b, m) => { r.sent.push([m || (b ? "POST" : "GET"), u, b == null ? null : b]); return sb.V; },
    fetch: async (u, o) => { o = o || {}; r.sent.push([o.method || "GET", u, o.body instanceof FD ? o.body.e : o.body == null ? null : o.body]);
                             return {ok: true, status: 200, json: async () => ({id: "r1"})}; },
    draw() {}, toast() {}, load() {},
  }, extra || {});
  sb.window = sb;
  try { vm.createContext(sb); vm.runInContext(src, sb, {filename: file}); await vm.runInContext(call, sb); }
  catch (e) { r.error = String((e && e.message) || e); }
  return r;
}
const one = (r, method, url) => !r.error && r.sent.length === 1 && r.sent[0][0] === method && r.sent[0][1] === url && !r.native.length;
const none = r => !r.error && !r.sent.length && !r.native.length;
(async () => {
  let r;
  // the GTA 6 Farm (the member's report: Download the pack did nothing)
  r = await run("gta6.html", "packGo", "packGo()", [true]);
  res(one(r, "POST", "/api/gta6/pack/download") && r.asked.length === 1 && r.asked[0][0] === "gta6.pack.confirm" && r.asked[0][1].ok === "gta6.pack.download",
      "GTA 6 Farm, Download the pack (Footage tab + Today step 1): OK on the page's box (named Download the pack) -> POST /api/gta6/pack/download", r);
  r = await run("gta6.html", "packGo", "packGo()", [false]);
  res(none(r) && r.asked.length === 1, "Download the pack: Cancel -> nothing sent", r);
  // Get it from Rockstar (2026-11-16): the page's own box - nothing goes unless the member ticked the age box themselves
  const RKX = on => ({RK: {name: "extended", info: {gb: 14.1, space_ok: true}, err: ""}, drawRk() {},
                      $: s => ({checked: on, disabled: false, close() {}})});
  r = await run("gta6.html", "rkGo", "rkGo()", [], RKX(false));
  res(none(r) && !r.asked.length, "Get it from Rockstar: the age box not ticked -> nothing sent (the studio never answers it for the member)", r);
  r = await run("gta6.html", "rkGo", "rkGo()", [], RKX(true));
  res(one(r, "POST", "/api/gta6/pack/rockstar") && JSON.stringify(r.sent[0][2]) === '{"name":"extended","confirm_age":true}' && !r.asked.length,
      "Get it from Rockstar: the member ticked the age box and pressed the button -> POST /api/gta6/pack/rockstar {name, confirm_age: true}", r);
  r = await run("gta6.html", "gpDel", "gpDel('1105-abc123')", [true]);
  res(one(r, "DELETE", "/api/gta6/gameplay/1105-abc123") && r.asked[0][1].ok === "common.remove" && r.asked[0][1].danger === true,
      "My gameplay, Remove: OK on the red Remove box -> DELETE /api/gta6/gameplay/<id>", r);
  r = await run("gta6.html", "gpDel", "gpDel('1105-abc123')", [false]);
  res(none(r) && r.asked.length === 1, "My gameplay, Remove: Cancel -> nothing sent", r);
  const CH = {hunt: {channels: [{id: "UCx", name: "Some channel", handle: "@somechannel", kind: "long"}]}};
  r = await run("gta6.html", "reap", "reap('UCx')", [true], {V: CH});
  res(one(r, "POST", "/api/reaper") && JSON.stringify(r.sent[0][2]).includes('["channel","https://www.youtube.com/@somechannel"]')
      && r.asked[0][0].startsWith("gta6.hunt.reap_q") && r.asked[0][1].ok === "gta6.hunt.reap",
      "Channels, Reap this style: OK -> POST /api/reaper with that channel", r);
  r = await run("gta6.html", "reap", "reap('UCx')", [false], {V: CH});
  res(none(r) && r.asked.length === 1, "Reap this style: Cancel -> nothing sent", r);
  // the home page: a proxy's own YouTube login (Remove / Replace)
  const PX = () => ({PXROWS: [{key: "k1", line: 1, n: 1, cookies: true}, {key: "k2", line: 2, n: 2, cookies: false}], PXMSG: {}, PXBUSY: "",
                     pxyText: "list", $: () => ({value: "list"}), pxyPaint() {}, pxyShow() {}, pxyTest1() {}, FILE: {name: "cookies.txt", size: 2000}});
  r = await run("index.html", "pxyLog", "pxyLog('k1',null,1)", [true], PX());
  res(one(r, "POST", "/api/proxy/login") && JSON.stringify(r.sent[0][2]) === '[["lane","1"],["key","k1"],["off","1"]]'
      && r.asked[0][0].startsWith("idx.pxy.login_remove_confirm") && r.asked[0][1].danger === true,
      "home page, Remove a proxy's login: OK on the red box -> POST /api/proxy/login with off", r);
  r = await run("index.html", "pxyLog", "pxyLog('k1',null,1)", [false], PX());
  res(none(r) && r.asked.length === 1, "Remove a proxy's login: Cancel -> nothing sent", r);
  r = await run("index.html", "pxyLog", "pxyLog('k1',FILE,0)", [true], PX());
  res(one(r, "POST", "/api/proxy/login") && JSON.stringify(r.sent[0][2]).includes('["file","file:cookies.txt"]')
      && r.asked.length === 1 && r.asked[0][0].startsWith("idx.pxy.login_replace"),
      "a 2nd cookies file on a proxy that has a login: OK on the Replace box -> the file is sent", r);
  r = await run("index.html", "pxyLog", "pxyLog('k1',FILE,0)", [false], PX());
  res(none(r) && r.asked.length === 1, "Replace a proxy's login: Cancel -> nothing sent", r);
  r = await run("index.html", "pxyLog", "pxyLog('k2',FILE,0)", [], PX());
  res(one(r, "POST", "/api/proxy/login") && !r.asked.length, "the first cookies file on a proxy: sent with no question (as before)", r);
  // the Add-ons page: Rate it (two questions: the stars, the review)
  r = await run("addons.html", "rate", "rate('ab1')", ["4", "Great style"]);
  res(one(r, "POST", "/api/addons/review") && JSON.stringify(r.sent[0][2]) === '{"id":"ab1","stars":4,"comment":"Great style"}'
      && r.asked.length === 2 && r.asked[0][0] === "addons.prompt.stars" && r.asked[0][1].value === "5" && r.asked[1][0] === "addons.prompt.review",
      "Add-ons, Rate it: the stars (5 typed in for you) and the review, typed on the page -> POST /api/addons/review", r);
  r = await run("addons.html", "rate", "rate('ab1')", ["5", ""]);
  res(one(r, "POST", "/api/addons/review") && r.sent[0][2].comment === "", "Rate it: an empty review is fine (only the stars)", r);
  for (const [ans, what] of [[[null], "Cancel on the stars"], [[""], "no stars typed"], [["4", null], "Cancel on the review"]]) {
    r = await run("addons.html", "rate", "rate('ab1')", ans);
    res(none(r), "Rate it: " + what + " -> nothing sent", r);
  }
  console.log(JSON.stringify(out));
})().catch(e => console.log(JSON.stringify(out.concat([[false, "the node checks ran", String((e && e.stack) || e)]]))));
"""

# ---------------------------------------------------------------------------------------- 3. ask.js in headless Chrome
BROWSER_JS = r"""
"use strict";
const fs = require("fs");
const [, , PUP, EXE, ASKJS, PROFILE] = process.argv, out = [];
const res = (good, what, detail) => out.push([!!good, what, detail === undefined ? "" : JSON.stringify(detail)]);
const finish = code => { console.log(JSON.stringify(out)); process.exit(code); };
setTimeout(() => { res(false, "the browser checks finished within 90 s"); finish(1); }, 90000).unref();
const PAGE = '<!doctype html><html lang="en"><head><meta charset="utf-8"><title>ask.js</title></head><body style="margin:0;height:100vh">' +
  '<button id="go" type="button" style="position:absolute;left:30px;top:30px;width:180px;height:44px">Go</button><script>' +
  'window.t=k=>({"common.ok":"OK","common.cancel":"Cancel"})[k]||k;window.R=[];window.NEXT=null;' +
  'document.getElementById("go").addEventListener("click",async()=>{const n=window.NEXT;window.R.push(await window[n.fn](n.q,n.o))});' +
  '</script></body></html>';
(async () => {
  const puppeteer = require(PUP);
  const browser = await puppeteer.launch({executablePath: EXE, headless: true, pipe: true, userDataDir: PROFILE,
    args: ["--no-first-run", "--no-default-browser-check", "--disable-gpu", "--disable-extensions", "--host-resolver-rules=MAP * ~NOTFOUND"]});
  try {
    const page = await browser.newPage(), dialogs = [], errors = [];
    page.on("dialog", d => { dialogs.push(d.type()); d.dismiss().catch(() => {}); });     // the pane: the browser's own dialogs answer "no"
    page.on("pageerror", e => errors.push(String((e && e.message) || e)));
    await page.setRequestInterception(true);
    page.on("request", q => (/^(about|data):/.test(q.url()) ? q.continue() : q.abort()));
    await page.setViewport({width: 900, height: 700});
    await page.setContent(PAGE);
    await page.addScriptTag({content: fs.readFileSync(ASKJS, "utf8")});
    const box = () => page.evaluate(() => {
      const b = document.querySelector(".askbg"); if (!b) return null;
      const c = document.elementFromPoint(innerWidth / 2, innerHeight / 2), a = document.activeElement, i = b.querySelector(".askin");
      return {text: b.querySelector("p").textContent, buttons: [...b.querySelectorAll("button")].map(x => x.textContent),
              danger: !!b.querySelector(".askok.askdanger"), input: i ? i.value : null, focus: a ? a.className || a.id || a.tagName : "",
              sel: i && a === i ? [i.selectionStart, i.selectionEnd] : null, top: !!(c && c.closest(".askbox"))};
    });
    const open = async (fn, q, o) => {
      await page.evaluate((fn, q, o) => { window.R = []; window.NEXT = {fn, q, o}; }, fn, q, o || {});
      await page.click("#go");
      return box();
    };
    const answer = async () => {
      await page.waitForFunction(() => !document.querySelector(".askbg") && window.R.length, {timeout: 3000}).catch(() => {});
      return page.evaluate(() => ({R: window.R, open: !!document.querySelector(".askbg"), focus: document.activeElement ? document.activeElement.id : ""}));
    };
    const step = async (what, fn) => {
      try { await fn(); }
      catch (e) { res(false, what, String((e && e.message) || e)); await page.keyboard.press("Escape").catch(() => {}); }
    };
    const is = (a, want) => JSON.stringify(a.R) === JSON.stringify(want) && !a.open;
    let a, b;
    await step("ask(): OK", async () => {
      b = await open("ask", "Download Rockstar's official GTA VI trailers?", {ok: "Download the pack"});
      res(b && b.text.startsWith("Download Rockstar") && JSON.stringify(b.buttons) === '["Cancel","Download the pack"]' && b.focus.includes("askok") && b.top,
          "ask(): the box shows on top of the page - the question, Cancel and its own OK button (focused)", b);
      await page.click(".askok"); a = await answer();
      res(is(a, [true]) && a.focus === "go", "ask(): OK -> true, the box closes, the focus goes back to the button", a);
    });
    await step("ask(): Cancel", async () => {
      b = await open("ask", "Remove this recording?", {ok: "Remove", danger: true});
      res(b && b.danger && JSON.stringify(b.buttons) === '["Cancel","Remove"]', "ask({danger}): a red Remove button", b);
      await page.click(".askno"); a = await answer();
      res(is(a, [false]), "ask(): Cancel -> false", a);
    });
    await step("ask(): Esc", async () => { await open("ask", "Q?"); await page.keyboard.press("Escape"); a = await answer(); res(is(a, [false]), "ask(): Esc -> false", a); });
    await step("ask(): Enter", async () => { await open("ask", "Q?"); await page.keyboard.press("Enter"); a = await answer(); res(is(a, [true]), "ask(): Enter -> true (like the browser's own box)", a); });
    await step("ask(): a click outside", async () => {
      await open("ask", "Q?"); await page.mouse.click(8, 690); a = await answer();
      res(is(a, [false]), "ask(): a click outside the box -> false", a);
    });
    await step("ask(): a double click", async () => {
      await page.evaluate(() => { window.R = []; window.NEXT = {fn: "ask", q: "Download the pack?", o: {}}; });
      const g = await page.$eval("#go", e => { const r = e.getBoundingClientRect(); return [r.x + r.width / 2, r.y + r.height / 2]; });
      await page.mouse.click(g[0], g[1], {count: 2});
      await new Promise(r => setTimeout(r, 300));
      b = await box(); const n = await page.evaluate(() => window.R.length);
      res(b && n === 0, "ask(): a double click on the button that opened it keeps the box open (its 2nd click lands outside the box)", {box: b, answers: n});
      if (b) { await page.click(".askok"); a = await answer(); res(is(a, [true]), "... and its OK still answers true", a); }
    });
    await step("ask(): Enter on Cancel", async () => {
      await open("ask", "Remove?", {ok: "Remove", danger: true}); await page.focus(".askno"); await page.keyboard.press("Enter"); a = await answer();
      res(is(a, [false]), "ask(): Enter on a focused Cancel -> false (it cancels, like the browser's own box)", a);
    });
    await step("askInput(): Enter", async () => {
      b = await open("askInput", "Stars (1-5):", {value: "5"});
      res(b && b.input === "5" && b.focus.includes("askin") && JSON.stringify(b.sel) === "[0,1]" && b.top,
          "askInput(): a line under the question holds the starting text, focused and selected (typing replaces it)", b);
      await page.keyboard.type("4"); await page.keyboard.press("Enter"); a = await answer();
      res(is(a, ["4"]), "askInput(): the typed text + Enter -> \"4\"", a);
    });
    await step("askInput(): OK", async () => {
      await open("askInput", "Your review:"); await page.keyboard.type("Great style"); await page.click(".askok"); a = await answer();
      res(is(a, ["Great style"]), "askInput(): typed text + OK -> the text", a);
    });
    await step("askInput(): empty", async () => {
      await open("askInput", "Your review:"); await page.click(".askok"); a = await answer();
      res(is(a, [""]), "askInput(): OK with nothing typed -> \"\" (not a cancel)", a);
    });
    await step("askInput(): Cancel", async () => {
      await open("askInput", "Stars (1-5):", {value: "5"}); await page.click(".askno"); a = await answer();
      res(is(a, [null]), "askInput(): Cancel -> null", a);
    });
    await step("askInput(): Esc", async () => {
      await open("askInput", "Stars (1-5):", {value: "5"}); await page.keyboard.press("Escape"); a = await answer();
      res(is(a, [null]), "askInput(): Esc -> null", a);
    });
    await step("say()", async () => {
      b = await open("say", "Saved"); res(b && JSON.stringify(b.buttons) === '["OK"]', "say(): one OK button", b);
      await page.keyboard.press("Escape"); a = await answer();
      res(!a.open && a.R.length === 1, "say(): Esc closes it", a);
    });
    res(!dialogs.length, "the browser's own dialog never opened (the pane would answer it \"no\")", dialogs);
    res(!errors.length, "no error on the page", errors);
  } finally {                                     // a slow shutdown (a busy PC: 48 s seen) never holds the answers back
    const proc = browser.process();
    await Promise.race([browser.close().catch(() => {}), new Promise(r => setTimeout(r, 8000))]);
    if (proc && proc.exitCode === null && proc.signalCode === null) {
      const gone = new Promise(r => proc.once("exit", r));
      try { proc.kill(); } catch (e) {}
      await Promise.race([gone, new Promise(r => setTimeout(r, 5000))]);
    }
  }
  finish(0);
})().catch(e => { res(false, "the browser checks ran", String((e && e.stack) || e)); finish(1); });
"""

NODE = shutil.which("node")
try:
    # ==================================================================================== 1. the files
    print("1. the files")
    samples = ['if(!confirm(t("x")))return;', 'window.confirm("x")', 'alert(e.message)', 'const s=prompt(q,"5")', 'globalThis.alert(1)',
               'I18N.prompt(x)', 'box.confirm(1)', 'myconfirm(1)', 'askprompt(1)', '$confirm(1)', 'in-page confirm (window.confirm is blocked']
    ok([bool(NATIVE.search(s)) for s in samples] == [True] * 5 + [False] * 6,
       "the check's pattern finds the browser's own dialogs (also through window.) - never a method or a longer name")
    hits, seen = [], []
    for p in sorted(glob.glob(os.path.join(STATIC, "**", "*.*"), recursive=True)):
        if not p.endswith((".html", ".js")) or os.path.basename(p) == "ask.js":
            continue
        seen.append(os.path.relpath(p, STATIC).replace(os.sep, "/"))
        with open(p, encoding="utf-8", errors="replace") as f:
            for i, line in enumerate(f, 1):
                hits += [f"{seen[-1]}:{i}: ...{line[max(0, m.start() - 50):m.end() + 50].strip()}..." for m in NATIVE.finditer(line)]
    ok(len(seen) >= 20 and {"gta6.html", "index.html", "addons.html", "ideation.html", "scripts.html", "myvoices.js"} <= set(seen),
       f"every page and script of the studio is read ({len(seen)} files under app/static)")
    ok(not hits, "no page calls the browser's own confirm() / alert() / prompt(): the Claude app's Browser pane answers \"no\" at once or "
       "never shows them (Download the pack did nothing, 2026-11-09) - use ask() / say() / askInput() from ask.js"
       + "".join("\n         " + h for h in hits))
    G6, IDX, ADD, ASK = read("gta6.html"), read("index.html"), read("addons.html"), read("ask.js")
    ok(TAG in G6, "gta6.html loads ask.js (Download the pack, Remove and Reap this style ask with its box)")
    ok(TAG in IDX, "index.html loads ask.js (a proxy's login: Remove / Replace)")
    ok(TAG in ADD, "addons.html loads ask.js (Rate it)")
    IDE = read("ideation.html")
    ok(TAG in IDE, "ideation.html loads ask.js (the bug button's Send with my fix asks with its box)")
    ok(all(f"window.{n}=" in ASK for n in ("ask", "say", "askInput")), "ask.js gives ask(), say() and askInput()")

    # ==================================================================================== 2. node
    print("2. the buttons' own code in node, as in the pane (the browser's confirm / prompt answer \"no\" at once)")
    if ok(bool(NODE), "node is installed (the studio's setup installs it for HyperFrames)"):
        for good, what, detail in node_rows(BUTTONS_JS, STATIC):
            ok(good, what if good else f"{what} -> {detail}")

    # ==================================================================================== 3. headless Chrome
    print("3. ask.js in headless Chrome (its own dialogs answer \"no\", like the pane)")
    _ch = os.path.join(os.path.expanduser("~"), ".cache", "hyperframes", "chrome", "chrome-headless-shell")
    exe = (glob.glob(os.path.join(_ch, "*", "*", "chrome-headless-shell.exe")) + glob.glob(os.path.join(_ch, "*", "*", "chrome-headless-shell")) + [None])[0]
    pup = os.path.join(ROOT, "node_modules", "puppeteer-core")
    if not (exe and os.path.isdir(pup) and NODE):
        print("  skip  the studio's headless Chrome or node_modules/puppeteer-core is not on this PC (the HyperFrames setup installs both)")
    else:
        rows = node_rows(BROWSER_JS, pup, exe, os.path.join(STATIC, "ask.js"), os.path.join(TMP, "chrome"), timeout=150)
        ok(len(rows) >= 15, f"the browser checks ran ({len(rows)} of them)")
        for good, what, detail in rows:
            ok(good, what if good else f"{what} -> {detail}")
finally:
    for _ in range(10):                                  # (Chrome's helpers may hold its profile a moment after it closed)
        shutil.rmtree(TMP, ignore_errors=True)
        if not os.path.exists(TMP):
            break
        time.sleep(1)

if FAILED:
    raise SystemExit(f"{len(FAILED)} FAILED:\n  " + "\n  ".join(FAILED))
print(f"ALL OK ({N[0]} checks)")
