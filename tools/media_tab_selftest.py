"""A project's video or sound opened in its OWN browser tab plays (review of security report 1, 2026-11-23).

Security report 1's M-02 put every /media answer in a CSP sandbox (app/server.py _answer_headers). A video opened in its own tab -
the Autopilot "Watch" link (target=_blank), a /media URL typed or clicked in the chat, the Browser pane sent to one - is a player
page the browser makes itself, and it loads the file AGAIN: sandboxed, that page has no origin, so its request came "from another
web site" (Sec-Fetch-Site cross-site, Origin null) and the guard refused it (403) - the tab played nothing, a sound neither. Since
the review a video or a sound (video/*, audio/*) is never sandboxed (it runs no script; nosniff keeps it a video); a picture, a
text, a PDF and everything else keep the sandbox, and an HTML / SVG / XML / script file still downloads.

  .venv\\Scripts\\python.exe tools\\media_tab_selftest.py     -> "ALL OK (N checks)" or every failed check, then "FAILED: x of N"

1. the answers (Flask's test client on app.server's own app): a video (mp4, webm) and a sound (mp3) - opened as a tab, from the
   page's own link and as the page's <video> - inline, no sandbox, nosniff + the frame headers; the player page's own range
   request (same-origin) -> 206; the same request from no origin -> 403 (the guard is unchanged); a picture, a text file and a
   PDF keep the sandbox; an HTML file downloads (attachment) in the sandbox.
2. a real browser: the studio's own chrome-headless-shell (headless - no window -, its own temp profile, a dead proxy for
   anything that is not this PC) opens ffmpeg-made 2-second files of a temp projects folder in their own tab, typed (no
   Sec-Fetch-Site) and from a same-origin link with target=_blank (the Watch link): every video and sound reaches HAVE_METADATA
   with its 2 s in the studio's own origin, the studio answered each player request with 206 and refused none on /media; a
   picture still opens in the sandbox (origin "null") and shows. The browser meets the REAL guard and headers: a loopback
   forwarder on 127.0.0.1 (an ephemeral port - never :8765, no studio started) hands each request to the same test client.
   Skipped, and said so, without node, node_modules/puppeteer-core, chrome-headless-shell or ffmpeg (an mp4 this browser build
   cannot decode is said too: the webm and the mp3 still count).
No network, no studio server, no window, nothing written outside a temp folder."""
import os as _yo, sys as _ys; _ys.path.insert(0, _yo.path.dirname(_yo.path.dirname(_yo.path.abspath(__file__))))  # licence: also when run by path
from yta_license import require as _yta_require; _yta_require()
import glob, json, os, shutil, signal, socket, subprocess, sys, tempfile, threading

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.dont_write_bytecode = True
N, FAILED = [0], []
TMP = tempfile.mkdtemp(prefix="media_tab_selftest_")
SLUG = "mt-slug"
NO_WINDOW = 0x08000000 if os.name == "nt" else 0                     # (CREATE_NO_WINDOW: node / ffmpeg never open a console)


def ok(cond, what):
    N[0] += 1
    if not cond:
        FAILED.append(what); print(f"  FAIL {what}"); return False
    print(f"  ok  {what}")
    return True


for _k, _sub in (("YTA_SCRIPT_LAB", "lab"), ("YTA_USER_STYLES", "user_styles"), ("YTA_AUTOPILOT_DIR", "autopilot"),
                 ("YTA_ANIMBUILDER_DIR", "animbuilder"), ("YTA_VIDEOPOST_DIR", "videopost"), ("YTA_LIVE_MEMORY_DIR", "live"),
                 ("YTA_SMARTLIB_DIR", "smart"), ("YTA_TEAM_HOME", "team")):
    os.environ[_k] = os.path.join(TMP, _sub)                       # every folder the studio writes: this test's own
os.environ["YTA_NO_AUTOPILOT"] = "1"
os.environ["YTA_CLOUDKEYS_ENV"] = os.path.join(TMP, "cloud.env")
for _k in ("RUNPOD_API_KEY", "VAST_API_KEY"):
    os.environ.pop(_k, None)
os.makedirs(os.path.join(TMP, "tmp"))
tempfile.tempdir = os.path.join(TMP, "tmp")
_CONNECT, _CONNECT_EX = socket.socket.connect, socket.socket.connect_ex


def _loop_only(real):
    def c(self, addr):
        host = addr[0] if isinstance(addr, tuple) else addr
        if host not in ("127.0.0.1", "::1", "localhost"):
            raise OSError(f"media_tab_selftest: no network ({host})")
        return real(self, addr)
    return c


socket.socket.connect, socket.socket.connect_ex = _loop_only(_CONNECT), _loop_only(_CONNECT_EX)

TYPED = {"Sec-Fetch-Site": "none", "Sec-Fetch-Mode": "navigate", "Sec-Fetch-Dest": "document"}            # typed / chat / pane
LINK = {"Sec-Fetch-Site": "same-origin", "Sec-Fetch-Mode": "navigate", "Sec-Fetch-Dest": "document"}      # the Watch link
IN_PAGE = {"Sec-Fetch-Site": "same-origin", "Sec-Fetch-Mode": "no-cors", "Sec-Fetch-Dest": "video"}       # the page's <video>
PLAYER = {"Sec-Fetch-Site": "same-origin", "Sec-Fetch-Mode": "cors", "Sec-Fetch-Dest": "video", "Range": "bytes=0-7"}
NO_ORIGIN = dict(PLAYER, **{"Sec-Fetch-Site": "cross-site", "Origin": "null"})                     # a sandboxed player page


def csp(r):
    return {d.strip().split(" ", 1)[0]: d.strip() for d in (r.headers.get("Content-Security-Policy") or "").split(";") if d.strip()}


def headers_ok(r, sandbox):
    c = csp(r)
    return (r.headers.get("X-Content-Type-Options") == "nosniff" and r.headers.get("X-Frame-Options") == "SAMEORIGIN"
            and c.get("frame-ancestors") == "frame-ancestors 'self'" and c.get("object-src") == "object-src 'none'"
            and ("sandbox" in c) == sandbox)


def chrome():
    """the headless Chrome hyperframes downloaded (as studio/threed/capture.js finds it), the newest first - or None"""
    base = os.path.join(os.path.expanduser("~"), ".cache", "hyperframes", "chrome", "chrome-headless-shell")
    for v in sorted(glob.glob(os.path.join(base, "*")), reverse=True):
        for sub in ("chrome-headless-shell-win64/chrome-headless-shell.exe", "chrome-headless-shell-linux64/chrome-headless-shell",
                    "chrome-headless-shell-mac-arm64/chrome-headless-shell", "chrome-headless-shell-mac-x64/chrome-headless-shell"):
            if os.path.isfile(os.path.join(v, sub)):
                return os.path.join(v, sub)
    return None


HARNESS = r"""
const path = require("path");
const [root, exe, base, prof, jobs] = process.argv.slice(2);
const puppeteer = require(require.resolve("puppeteer-core", { paths: [root] }));
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
const probe = () => {
  const v = document.querySelector("video, audio"), i = document.querySelector("img");
  return { origin: self.origin, tag: v ? v.tagName : (i ? "IMG" : null), readyState: v ? v.readyState : null,
           networkState: v ? v.networkState : null, error: v && v.error ? v.error.code : null,
           duration: v && isFinite(v.duration) ? Math.round(v.duration * 10) / 10 : null, imgW: i ? i.naturalWidth : null };
};
const settle = async (p) => {                       // a player page: until it has the metadata or gave up (at most ~8 s)
  let s = null;
  for (let k = 0; k < 16; k++) {
    s = await p.evaluate(probe).catch((e) => ({ evalError: String(e).slice(0, 160) }));
    if (s.evalError || s.tag === "IMG" || s.readyState >= 1 || s.networkState === 3 || s.error) break;
    await sleep(500);
  }
  return s;
};
(async () => {
  const browser = await puppeteer.launch({ executablePath: exe, headless: true, userDataDir: prof, protocolTimeout: 60000,
    args: ["--proxy-server=http://127.0.0.1:9", "--no-first-run", "--no-default-browser-check", "--disable-background-networking",
           "--disable-component-update", "--disable-sync", "--mute-audio",
           ...(process.getuid && process.getuid() === 0 ? ["--no-sandbox"] : [])] });
  const out = {};
  try {
    const page = await browser.newPage();
    for (const [how, name] of JSON.parse(jobs)) {
      const url = `${base}/media/__SLUG__/out/${name}`;
      if (how === "typed") {                         // typed, a link in the chat, the Browser pane: no Sec-Fetch-Site
        try { await page.goto(url, { waitUntil: "load", timeout: 20000 }); }
        catch (e) { out[`${how} ${name}`] = { gotoError: String(e).slice(0, 160) }; continue; }
        out[`${how} ${name}`] = await settle(page);
      } else {                                      // the page's own link, target=_blank (Autopilot's Watch link)
        await page.goto(`${base}/__media_tab_links`, { waitUntil: "load", timeout: 20000 });
        const [t] = await Promise.all([browser.waitForTarget((t) => t.url() === url, { timeout: 20000 }), page.click(`a[data-n="${name}"]`)]);
        const p2 = await t.page();
        out[`${how} ${name}`] = await settle(p2);
        await p2.close();
      }
    }
  } finally {
    await browser.close();
  }
  process.stdout.write("\n" + JSON.stringify(out) + "\n");
})().catch((e) => { process.stdout.write("\n" + JSON.stringify({ error: String((e && e.stack) || e).slice(0, 900) }) + "\n"); process.exit(1); });
""".replace("__SLUG__", SLUG)

try:
    from app import server, jobs                                    # noqa: E402
    jobs.PROJ = os.path.join(TMP, "projects")
    OUT = os.path.join(jobs.PROJ, SLUG, "out")
    os.makedirs(OUT)
    LINKS = ["v.mp4", "v.webm", "voice.mp3", "poster.jpg"]
    server.app.add_url_rule("/__media_tab_links", "__media_tab_links", lambda: (   # (this test's own page: the Watch link's shape)
        "<!doctype html><title>links</title>" + "".join(f'<a data-n="{n}" href="/media/{SLUG}/out/{n}" target="_blank">{n}</a> '
                                                        for n in LINKS)))
    C = server.app.test_client()

    def call(path, h=None):
        r = C.open(path, headers=dict(h or {}), base_url="http://localhost:8765", buffered=True)
        r.close()
        return r

    # ================================================================== 1. the answers
    print("1. the answers: a video / sound is never sandboxed, the rest still is")
    STUB = {"v.mp4": b"\x00\x00\x00\x18ftypmp42" + bytes(40), "v.webm": b"\x1aE\xdf\xa3" + bytes(40),
            "voice.mp3": b"ID3\x03\x00\x00\x00\x00\x00\x00" + bytes(40), "poster.jpg": b"\xff\xd8\xff\xe0" + bytes(32) + b"\xff\xd9",
            "notes.txt": b"chapters\n", "guide.pdf": b"%PDF-1.4\n%%EOF\n", "page.html": b"<html><script>alert(1)</script></html>"}
    for n, b in STUB.items():
        with open(os.path.join(OUT, n), "wb") as f:
            f.write(b)
    for n, want in (("v.mp4", "video/mp4"), ("v.webm", "video/webm"), ("voice.mp3", "audio/mpeg")):
        for h, who in ((TYPED, "typed / the chat / the pane"), (LINK, "the page's own link"), (IN_PAGE, "the page's <video>")):
            r = call(f"/media/{SLUG}/out/{n}", h)
            ok(r.status_code == 200 and r.mimetype == want and r.data == STUB[n] and headers_ok(r, sandbox=False)
               and (r.headers.get("Content-Disposition") or "").startswith("inline"),
               f"{n} ({who}): 200 {want}, inline, nosniff + the frame headers, NO sandbox ({r.status_code} {r.mimetype}, "
               f"{r.headers.get('Content-Security-Policy')!r})")
        r = call(f"/media/{SLUG}/out/{n}", PLAYER)
        ok(r.status_code == 206 and r.data == STUB[n][:8] and headers_ok(r, sandbox=False),
           f"{n}: the player page's own range request (same-origin) -> 206, no sandbox ({r.status_code})")
        r = call(f"/media/{SLUG}/out/{n}", NO_ORIGIN)
        ok(r.status_code == 403, f"{n}: the same request from no origin (a sandboxed page, another site) -> 403 ({r.status_code})")
    for n in ("poster.jpg", "notes.txt", "guide.pdf"):
        r = call(f"/media/{SLUG}/out/{n}", TYPED)
        ok(r.status_code == 200 and headers_ok(r, sandbox=True) and (r.headers.get("Content-Disposition") or "").startswith("inline"),
           f"{n} ({r.mimetype}): inline, still in the sandbox ({r.status_code}, {r.headers.get('Content-Security-Policy')!r})")
    r = call(f"/media/{SLUG}/out/page.html", TYPED)
    ok(r.status_code == 200 and headers_ok(r, sandbox=True) and (r.headers.get("Content-Disposition") or "").startswith("attachment"),
       f"page.html: a download (attachment) in the sandbox - never a page of the studio ({r.status_code}, "
       f"{r.headers.get('Content-Disposition')!r})")

    # ================================================================== 2. a real browser
    print("2. a real browser opens them in their own tab")
    node, exe, ff = shutil.which("node"), chrome(), shutil.which("ffmpeg")
    pup = os.path.isdir(os.path.join(ROOT, "node_modules", "puppeteer-core"))
    missing = [w for w, have in (("node", node), ("node_modules/puppeteer-core", pup), ("chrome-headless-shell (hyperframes)", exe),
                                 ("ffmpeg", ff)) if not have]
    if missing:
        print(f"  skip: no {', '.join(missing)} on this PC - the browser part is not checked")
    else:
        made = {}
        for n, args in (("v.mp4", ["-f", "lavfi", "-i", "testsrc=size=320x240:rate=25", "-t", "2", "-c:v", "libx264", "-pix_fmt",
                                   "yuv420p", "-movflags", "+faststart"]),
                        ("v.webm", ["-f", "lavfi", "-i", "testsrc=size=320x240:rate=25", "-t", "2", "-c:v", "libvpx-vp9", "-b:v", "200k"]),
                        ("voice.mp3", ["-f", "lavfi", "-i", "sine=frequency=440:duration=2", "-c:a", "libmp3lame", "-q:a", "6"]),
                        ("poster.jpg", ["-f", "lavfi", "-i", "testsrc=size=320x240", "-frames:v", "1"])):
            p = os.path.join(OUT, n)
            os.remove(p)
            q = subprocess.run([ff, "-hide_banner", "-loglevel", "error", "-y", *args, p], capture_output=True, text=True,
                               encoding="utf-8", errors="replace", timeout=120, creationflags=NO_WINDOW)
            made[n] = q.returncode == 0 and os.path.isfile(p) and os.path.getsize(p) > 1000
            if not made[n]:
                print(f"  note: ffmpeg could not make {n} here ({(q.stderr or '').strip()[-160:]}) - it is not checked")
        ok(made.get("v.webm") and made.get("voice.mp3") and made.get("poster.jpg"),
           f"ffmpeg made the 2-second test files in the temp projects folder ({made})")
        LOG, LOCK = [], threading.Lock()
        from http.server import ThreadingHTTPServer, BaseHTTPRequestHandler   # noqa: E402

        class Forward(BaseHTTPRequestHandler):
            """the browser's request -> the studio's own app (its guard, routes and headers) through the test client"""
            protocol_version = "HTTP/1.1"

            def _go(self):
                n_ = int(self.headers.get("Content-Length") or 0)
                body = self.rfile.read(n_) if n_ else None
                hs = [(k, v) for k, v in self.headers.items() if k.lower() not in ("host", "content-length", "connection")]
                r = C.open(self.path, method=self.command, headers=hs, base_url=f"http://{self.headers.get('Host')}", data=body,
                           buffered=True)
                data = r.get_data()
                with LOCK:
                    LOG.append({"path": self.path, "site": self.headers.get("Sec-Fetch-Site"), "dest": self.headers.get("Sec-Fetch-Dest"),
                                "origin": self.headers.get("Origin"), "range": self.headers.get("Range"), "status": r.status_code})
                self.send_response(r.status_code)
                for k, v in r.headers.items():
                    if k.lower() not in ("content-length", "transfer-encoding", "connection"):
                        self.send_header(k, v)
                self.send_header("Content-Length", str(len(data)))
                self.end_headers()
                if self.command != "HEAD":
                    self.wfile.write(data)
                r.close()

            do_GET = do_HEAD = do_POST = do_OPTIONS = _go

            def log_message(self, *a):
                pass

        srv = ThreadingHTTPServer(("127.0.0.1", 0), Forward)
        threading.Thread(target=srv.serve_forever, daemon=True).start()
        base = f"http://127.0.0.1:{srv.server_address[1]}"
        plays = [n for n in ("v.mp4", "v.webm", "voice.mp3") if made.get(n)]
        todo = [["typed", n] for n in plays + ["poster.jpg"]] + [["link", n] for n in plays]
        js = os.path.join(TMP, "media_tab_harness.js")
        with open(js, "w", encoding="utf-8") as f:
            f.write(HARNESS)
        kw = {"creationflags": NO_WINDOW | subprocess.CREATE_NEW_PROCESS_GROUP} if os.name == "nt" else {"start_new_session": True}
        pr = subprocess.Popen([node, js, ROOT, exe, base, os.path.join(TMP, "chrome_profile"), json.dumps(todo)], stdout=subprocess.PIPE,
                              stderr=subprocess.PIPE, text=True, encoding="utf-8", errors="replace", **kw)
        try:
            so, se = pr.communicate(timeout=240)
        except subprocess.TimeoutExpired:                           # node AND the Chrome it started (this test's own tree only)
            if os.name == "nt":
                subprocess.run(["taskkill", "/T", "/F", "/PID", str(pr.pid)], capture_output=True, creationflags=NO_WINDOW)
            else:
                os.killpg(pr.pid, signal.SIGKILL)
            so, se = pr.communicate()
        finally:
            srv.shutdown()
        try:
            res = json.loads((so or "").strip().splitlines()[-1])
        except (ValueError, IndexError):
            res = {"error": f"node printed no JSON (exit {pr.returncode}): {(so or '')[-300:]} {(se or '')[-600:]}"}
        ok("error" not in res, f"the browser ran ({str(res.get('error'))[:600] if 'error' in res else 'headless, its own profile'})")
        for how, n in todo:
            s = res.get(f"{how} {n}") or {}
            if n == "poster.jpg":
                ok(s.get("tag") == "IMG" and s.get("imgW") == 320 and s.get("origin") == "null",
                   f"the picture opened in its own tab shows, still in the sandbox (origin \"null\") ({s})")
                continue
            if n == "v.mp4" and s.get("error") == 4:                # (MEDIA_ERR_SRC_NOT_SUPPORTED: a build without H.264)
                print(f"  note: this browser build cannot decode H.264 ({how} {n}: {s}) - the webm and the mp3 count")
                continue
            ok(s.get("tag") in ("VIDEO", "AUDIO") and (s.get("readyState") or 0) >= 1 and abs((s.get("duration") or 0) - 2) <= 0.2
               and s.get("origin") == base and not s.get("error"),
               f"{how} {n}: its own tab plays it - metadata in (readyState {s.get('readyState')}), {s.get('duration')} s, the studio's "
               f"own origin ({s.get('origin')})")
        media = [x for x in LOG if x["path"].startswith(f"/media/{SLUG}/")]
        refused = [x for x in media if x["status"] == 403]
        players = [x for x in media if x["dest"] in ("video", "audio")]
        ok(media and not refused, f"the studio refused no /media request of the browser ({len(media)} answered; refused: {refused[:2]})")
        ok(len(players) >= len(plays) and all(x["status"] == 206 and x["site"] == "same-origin" and x["origin"] in (None, base)
                                              for x in players),
           f"every player request came from the studio's own origin and got 206 ({[(x['path'][-9:], x['site'], x['status']) for x in players]})")
finally:
    shutil.rmtree(TMP, ignore_errors=True)

if FAILED:
    print(f"FAILED: {len(FAILED)} of {N[0]} checks")
    sys.exit(1)
print(f"ALL OK ({N[0]} checks)")
