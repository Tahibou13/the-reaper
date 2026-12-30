"""The 2026-10-26 ship-gate review of the fetch fixes - a dry run: NO YouTube, no real proxy, never the member's .env / cookies /
proxy files (studio.netproxy points at a temp folder). Local fakes only: a local HTTP stream, a modelled slow CPU, made-up slides,
synthetic building facades, a fake search + download around the real shot loop.

  .venv\\Scripts\\python.exe tools\\fetchfix_gate_selftest.py        -> "ALL OK (N checks)" or the first failed check

F1 progress from parallel download lanes: two lanes in the page's job.json bridge at once never leave sys.stdout swapped (it used
   contextlib.redirect_stdout: process-wide, a whole rushes run went silent), no clash on a shared tmp file (WinError 32), no lost
   update, the console `app.status set` still prints, rushes' film hook updates under the lanes' lock.
F2 a slow CPU is not throttling: the cut of a window already downloaded has its own frame-scaled budget, then a quicker preset -
   never TooSlow, never "YouTube off for the run", never a second download; ffmpeg reading a stream URL says TooSlow only when the
   frames stopped coming (a slow but flowing cut goes the slower way, as before).
F3 school-material titles: a singular word in the line allows its plural in the title ("student protests" -> "Students protest");
   student / presentation / tutorial are refused only next to a second school cue (a school phrase in either number, a course's
   chapter / module / week / exam / quiz, a course code; school / class / group N next to presentation / tutorial; another weak
   word even when the line says it); a car / ship / train class ("S-Class", "Virginia-class", "Class 800") is no school class.
F4 slides vs facades / filmed documents: rows of lit windows are not lines of text (solid blobs of different brightness with wall
   between them, or a regular grid lined up with the next row) - also with curtains, transom bars, double windows, light pools,
   soft focus, at any light level; the made-up slides, dark decks (a photo box, a dark texture, a starfield) and heavy-font decks
   are caught; document nouns keep filmed documents; a video is left for the whole run when the title rule or SigLIP agrees, or
   when the pixel test refuses it at a 2nd moment (else it is tried last).
F3c commentary videos (studio.commentary): the detector stays off for look-alikes in every niche (a franchise name that is an
   animal / ship / weapon / nickname / ordinary word, generic narration words, a title used as the subject), fetch / AI QC /
   rotate_queries read only the decision (the planner always writes it, `studio.commentary <slug> on|off`), search hits are an
   official channel's upload of the work first (the query's own name words allowed; 2026-11-17: then a clean upload of its scenes
   from any channel, never another channel's trailer - tools/commentary_reupload_selftest.py), web images skip fan art / AI /
   toys / social sites and stock / shop sites by host, "live" is dropped as a word only, a trailer window's edges are re-checked at build time;
   in the real shot loop a fan edit is never downloaded in a commentary plan and a "commentary": false plan uses b-roll.
   2026-10-28 fixes (end-to-end + regression review): names alone (LEGO / theme park / toys / Nintendo stock) and a CLEAR name
   next to a business word (Pokemon cards, a studio tour) are no guess; the planner writes who decided ("commentary_by": a guess
   is POSSIBLE in app.status, a catalog style beats it); real studio clip channels (JoBlo Superheroes, IGN Movie Trailers, Amazon
   Prime Video) and an official recap pass, the hit naming the character AND the film goes first, refused channels are named in
   rejected.jsonl; fetch and clean_cuts agree on trailer windows (slow dissolves too, black frames anywhere); a template never
   crashes the build (a missing panel / clip skips it, drift / pan only where taken).
   2026-11-15 (bug mwgsmu8p): search hits with no channel name (yt-dlp's answer on a member's PC) get it from the video's own lookup
   before the official-channel check - one lookup per channel a run, a bounded number per search, a failed lookup refused as "no
   channel name in YouTube's answer" (never "channel 'None'"), said once with the yt-dlp version and the login; searches.json
   keeps the channel id. Its review (the real lookup, a fake yt-dlp): a bot check kept from an earlier search ends no other lookup
   (one met now does, said as such); a timeout / HTTP 429 earlier is asked again by a later search (then less and less often), a
   removed video never; the note names the login of the search that answered (searched ahead on another lane, or remembered); a
   named hit with no verified mark gets it from a lookup when the mark decides its channel (Sony Pictures India). Its 2nd review:
   a hit refused only for YouTube's "not now" at its lookup (a bot check, YouTube skipped, a timeout, the per-search limit) marks
   the shot as the try's own failures do - "partly" (the next run searches it again), "yt_skipped" for a bot check / YouTube
   skipped, the same shot line, a spare lane hands it to another lane - while a final answer keeps the card final; a remembered
   search's lookups wait while another job rides the lane's IP (one job per IP), as its download does.
F5 FFmpeg only in the WinGet folder: the probe finds it like the rest of the studio - no false "Your FFmpeg is too old".
F6 (footage fetch speed) the reject memory re-judges a refused moment from its stored frame embeddings: gate.score_emb(clip_emb(clip))
   gives exactly score(clip) for any wording (a stand-in model), no frames = 0.0, no words / YTA_NO_GATE = no check.
F7 (footage fetch speed) one decode for every check frame: gate.prefetch's one ffmpeg run gives the face check's 3 frames, the
   slide / file / score frames and file_reason's blackdetect numbers byte for byte as the old per-check grabs (1 keyframe, gop 30,
   60 fps audio-first, 23.976 fps odd height, black, still), the same verdicts, 1 process instead of 8, the check stage timed
   before / after; the memo: several lanes at once, the newest FMEMO_CLIPS versions kept, a rewritten clip never served old
   frames, a whole film / a picture / a missing file not prefetched.
F8 (2026-11-16, bug mwf3kh6m) a non-English voice-over: the fetch reads the video's language once (cx.lang: words.json's "language",
   else its words - an old French words.json is French); the closest clip of an English search is no longer refused for sharing no
   word with a French line (no words known: the old rule; with the plan's English caption must_show_en: 2 of its words, as an
   English line's); a generic search's hits and the title rules' "a word the line uses" read only that caption; the picture
   check's wordings put it first (none: the searches, never the French must_show); an English video as before. Its review
   (2026-11-16): the caption goes into the title rules' words only - every other check (logo / ticker / caption, slide, 3D render,
   a text-only screen: a real 5-line list on a plain screen) reads an English line's words; a line's places come from its caption
   too ('En Floride' names no place the gazetteer knows: a Philippines clip was its closest clip); a plan made before the caption
   is judged by its first 2 searches, never the generic third - their COUNTRIES too (the branch's final check, 2026-11-16: a
   plan made before the update still took the Philippines clip; its 2nd: read as the line's own places they refused right clips
   - 'North Texas' / 'South Texas' for 'West Texas' searches, 'Wall Street ...' for 'New York financial district', 'Tokyo,
   Japan' beside a search naming Shanghai, glued names as places - while a Genoa, Italy clip for 'Marseille France ...', a Saudi
   one for 'Egypt ...', an Australian one for 'California ...' stay refused; a country the plan names elsewhere passes); an old
   Russian words.json (vlang: '', not English) is no English video."""
import ast, contextlib, glob, http.server, io, json, os, re, shutil, socketserver, subprocess, sys, tempfile, threading, time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
os.chdir(ROOT)
TMP = tempfile.mkdtemp(prefix="fetchfix_gate_selftest_")
for k in ("YTA_PROXY", "YTA_PROXIES", "YTA_LANES_DIRECT", "YTA_MAX_LANES", "YTA_LANES_COOKIES", "YTA_NO_RANGES", "http_proxy",
          "HTTP_PROXY", "https_proxy", "HTTPS_PROXY"):
    os.environ.pop(k, None)                                     # the member's own settings never leak into the dry run
os.environ["YTA_NO_GATE"] = "1"                                 # no SigLIP here (its opinion is faked where a check needs it)
os.environ["YTA_NO_OVERLAY"] = "1"                              # (ffmpeg test patterns carry their own counter text: the overlay
                                                                # check has its own suite, tools/overlay_selftest.py)
os.environ["YTA_NO_NVENC"] = "1"                                # the same encoder on every PC
os.environ["NO_PROXY"] = os.environ["no_proxy"] = ""
os.makedirs(os.path.join(TMP, "tmp"))
tempfile.tempdir = os.path.join(TMP, "tmp")
N = [0]


def ok(cond, what):
    N[0] += 1
    if not cond:
        raise SystemExit(f"FAILED: {what}")
    print(f"  ok  {what}")


def ff(*a):
    return subprocess.run(["ffmpeg", "-v", "error", "-y", *a], capture_output=True, text=True, check=True)


from studio import netproxy, progress, fetch, gate as G, enc as ENC, ytrange as R, preflight   # noqa: E402
from app import status                                                                      # noqa: E402

netproxy.ENV_FILE, netproxy.LANE_DIR, netproxy.ROOT = os.path.join(TMP, ".env"), os.path.join(TMP, ".lanes"), TMP
open(netproxy.ENV_FILE, "w", encoding="utf-8").write("\n")
netproxy._STATE.clear()
ENC._CACHE = os.path.join(TMP, "yta_gpu_probe.json")           # never the PC's own probe cache
SAID = []
_say = netproxy.say
netproxy.say = lambda *a: (SAID.append(" ".join(map(str, a))), _say(*a))
progress.ROOT, status.PROJ = TMP, os.path.join(TMP, "projects")

try:
    # ================================================================ F1
    print("F1 progress from parallel download lanes:")
    slug = "race"
    pdir = os.path.join(TMP, "projects", slug)
    os.makedirs(pdir)
    json.dump({"slug": slug, "status": "running", "stage": "fetch", "title": "t", "options": {"pad": "x" * 4000},
               "stages": {k: {"status": "", "pct": 0, "label": k} for k in status.ORDER}},
              open(os.path.join(pdir, "job.json"), "w", encoding="utf-8"))
    REAL = sys.stdout
    evB, seen, _log = threading.Event(), {}, status._log

    def slow_log(s, msg):                                       # A in the bridge, B comes in, A leaves first, B last
        n = threading.current_thread().name
        seen[n] = sys.stdout
        if n == "A":
            evB.wait(1.5)
        elif n == "B":
            evB.set(); time.sleep(0.3)
        _log(s, msg)

    status._log = slow_log
    try:
        A = threading.Thread(target=progress.set, args=(slug, "footage", 10, "lane 1 film 20 %"), kwargs={"quiet": True}, name="A")
        B = threading.Thread(target=progress.set, args=(slug, "footage", 12, "lane 2 film 30 %"), kwargs={"quiet": True}, name="B")
        A.start(); time.sleep(0.05); B.start(); A.join(); B.join()
    finally:
        status._log = _log
    stuck = sys.stdout is not REAL
    sys.stdout = REAL
    ok(not stuck and len(seen) == 2 and all(v is REAL for v in seen.values()),
       "two lanes in the page's job.json bridge at once: sys.stdout is never swapped (it stayed on a StringIO for the rest of the run)")
    errs, rep = [], os.replace

    def watch_replace(a, b):
        try:
            return rep(a, b)
        except OSError as e:
            errs.append(f"{os.path.basename(a)}: {type(e).__name__}")
            raise

    open(os.path.join(pdir, "job.log"), "w").close()
    os.replace = watch_replace
    try:
        th = [threading.Thread(target=lambda i=i: [progress.set(slug, "footage", 10 + k, f"lane {i} film {k} %", quiet=True)
                                                    for k in range(40)]) for i in range(4)]
        [t.start() for t in th]; [t.join() for t in th]
    finally:
        os.replace = rep
    stuck = sys.stdout is not REAL
    sys.stdout = REAL
    ok(not errs and not stuck, f"4 lanes x 40 updates: no clash on a shared tmp file (it was 26 WinError 32 here){': ' + str(errs[:3]) if errs else ''}")
    valid = True
    for f in ("job.json", "progress.json"):
        try:
            json.load(open(os.path.join(pdir, f), encoding="utf-8"))
        except Exception:
            valid = False
    ok(valid and not [f for f in os.listdir(pdir) if f.endswith(".tmp")], "progress.json and job.json stay valid JSON, no tmp file left")
    nlog = sum(1 for _ in open(os.path.join(pdir, "job.log"), encoding="utf-8"))
    ok(nlog == 160, f"every one of the 160 updates reached the page's job.log ({nlog})")
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        status.quiet_set(slug, "fetch", 50, "")
        status.main(["set", slug, "fetch", "51", "by hand"])
        progress.set(slug, "footage", 52, "visible")
    out = buf.getvalue()
    ok(out.startswith(f"{slug} running fetch") and "[progress] step 3/7 Footage 52% (visible)" in out,
       "the bridge prints nothing; `app.status set` and a non-quiet progress line still print")
    j = json.load(open(os.path.join(pdir, "job.json"), encoding="utf-8"))
    ok(j["stage"] == "fetch" and j["stages"]["fetch"]["pct"] == 52 and j["stages"]["plan"]["status"] == "done",
       "the page's bar follows (stage, %, earlier stages done)")
    tree = ast.parse(open(os.path.join(ROOT, "studio", "rushes.py"), encoding="utf-8").read())
    parent = {c: p for p in ast.walk(tree) for c in ast.iter_child_nodes(p)}
    hook = next(n for n in ast.walk(tree) if isinstance(n, ast.FunctionDef) and n.name == "hook_for")
    sets = [n for n in ast.walk(hook) if isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute) and n.func.attr == "set"
            and isinstance(n.func.value, ast.Name) and n.func.value.id == "progress"]

    def locked(n):
        while n in parent:
            n = parent[n]
            if isinstance(n, ast.With) and any(isinstance(i.context_expr, ast.Name) and i.context_expr.id == "lock" for i in n.items):
                return True
        return False

    ok(sets and all(locked(n) for n in sets), "rushes: a film's progress hook updates under the lanes' lock (like pc.tick)")

    # ================================================================ F2
    print("F2 a slow CPU is not throttling:")
    WIN = os.path.join(TMP, "win60.mp4")
    ff("-f", "lavfi", "-i", "testsrc2=size=1280x720:rate=60", "-t", "14", "-c:v", "libx264", "-preset", "ultrafast", "-pix_fmt",
       "yuv420p", WIN)
    calls, wins, slow_path = [], [], []
    NEED = [150.0]
    _run, _window, _frag, _on, _lk, _base = ENC.run, R.window, R.fragmented, R.on, fetch._lookup, fetch._yt_base

    def slow_cpu(cmd, **kw):                                    # a CPU-only PC that needs NEED[0] s for the window's encode
        src = cmd[cmd.index("-i") + 1]
        calls.append({"src": "url" if src.startswith("http") else "local", "timeout": kw.get("timeout"), "cmd": cmd})
        if "-c:v" in cmd and cmd[cmd.index("-c:v") + 1] != "copy" and kw.get("timeout") is not None and kw["timeout"] < NEED[0]:
            raise subprocess.TimeoutExpired(cmd, kw["timeout"])
        if src.startswith("http"):
            raise RuntimeError("the stream URL is never read in this part")
        r = _run(cmd, **kw)
        r.took = NEED[0]                                        # (how long this PC took: fetch says the slow processor once)
        return r

    def fake_window(y, info, start, dur, path, meter=None, lk=None):   # the network part: fast, local
        wins.append(start)
        shutil.copy(WIN, path)
        if meter is not None:
            meter.got = os.path.getsize(path)
        return 0.0, 14.0, os.path.getsize(path)

    INFO = {"url": "http://127.0.0.1:9/videoplayback", "protocol": "http", "ext": "mp4", "fps": 60, "height": 1080, "width": 1920,
            "http_headers": {}}
    ENC.run, R.window, R.fragmented, R.on = slow_cpu, fake_window, (lambda f: True), (lambda: True)
    fetch._lookup = lambda vid: INFO
    fetch._yt_base = lambda *a, **k: slow_path.append(1) or (_ for _ in ()).throw(RuntimeError("slow path (not in this check)"))

    def three(need):
        NEED[0] = need
        calls.clear(); wins.clear(); slow_path.clear(); SAID.clear(); fetch._CPU_SLOW.clear()
        fetch._BOT.clear(); fetch._BOT["n"] = 0; fetch._SLOW.clear()
        res = []
        for i in range(3):
            dest = os.path.join(TMP, f"cut_{i}.mp4")
            try:
                fetch.yt_download("abcdefghijk", dest, 2.0, 10.0, 300)
                res.append("ok" if os.path.getsize(dest) > 5000 else "empty")
                fetch.slow_ok()
            except R.TooSlow as e:
                res.append("TooSlow"); fetch.slow_note(e)
            except fetch.LocalCutError:
                res.append("LocalCutError")
            except Exception as e:
                res.append(type(e).__name__)
        return res

    try:
        b = fetch.cut_budget(10.0, 60, 1080)
        ok(b >= 200 and fetch.cut_budget(13.0, 30, 1080) >= 140 and fetch.cut_budget(7.0, 30, 720) == fetch.CUT_TIMEOUT
           and fetch.cut_budget(600, 60, 2160) == fetch.LOCAL_CUT_MAX,
           f"the local cut's budget grows with the frames (10 s of 1080p60: {b} s; was 90 s for any clip)")
        res = three(150.0)
        ok(res == ["ok"] * 3 and all(c["src"] == "local" and c["timeout"] >= 150 for c in calls),
           f"a PC that needs 150 s per cut: every clip is cut ({res}) - before: 3 x TooSlow")
        ok(not fetch._yt_off() and not fetch._BOT.get("slow") and not slow_path and wins == [2.0] * 3,
           "YouTube stays on for the run, no second download of the window, never the slow path")
        res = three(400.0)
        ok(res == ["ok"] * 3 and len(calls) == 3                 # (2026-11-09: veryfast crf 18 is every CPU cut's own preset -
           and all("veryfast" in c["cmd"] and "18" in c["cmd"] and c["timeout"] == fetch.LOCAL_CUT_MAX for c in calls),   # never killed
           "a PC that needs 400 s: every clip cut ONCE to its end (veryfast crf 18, no kill and 2nd encode, no 2nd download)")   # + redone)
        ok(sum("not the internet" in s for s in SAID) == 1 and not fetch._yt_off(), "said once, in plain words: the processor, not the internet")
        res = three(1000.0)
        ok(res == ["LocalCutError"] * 3 and wins == [2.0] * 3 and not any(c["src"] == "url" for c in calls) and not slow_path
           and not fetch._yt_off() and not fetch._SLOW.get(""),
           "a PC that cannot cut in 15 min: LocalCutError - never TooSlow, never the URL or the slow path, YouTube stays on")
        fetch._PRE.need, fetch._PRE.lic = 7.0, True                # the raw window checked first (a footage shot)
        try:
            res = three(1000.0)
            res2 = three(150.0)
        finally:
            fetch._PRE.need = fetch._PRE.at = None
        ok(res == ["LocalCutError"] * 3 and res2 == ["ok"] * 3 and wins == [2.0] * 3 and not slow_path and not fetch._yt_off()
           and not fetch._SLOW.get("") and not glob.glob(os.path.join(TMP, "*.win.mp4")),
           "with the raw-window check first: the same answers (LocalCutError / every clip cut), never the slow path, no .win.mp4 left")
    finally:
        ENC.run, R.window, R.fragmented, R.on = _run, _window, _frag, _on
        fetch._lookup, fetch._yt_base = _lk, _base
        fetch._CPU_SLOW.clear(); fetch._BOT.clear(); fetch._BOT["n"] = 0; fetch._SLOW.clear()

    # ffmpeg reading a stream URL itself: a local HTTP server (flowing / stops after a part / sends nothing)
    TS = os.path.join(TMP, "src.ts")
    ff("-f", "lavfi", "-i", "testsrc2=size=640x360:rate=30", "-t", "14", "-c:v", "libx264", "-preset", "ultrafast", "-g", "30",
       "-pix_fmt", "yuv420p", "-f", "mpegts", TS)
    DATA = open(TS, "rb").read()
    RELEASE = threading.Event()

    class H(http.server.BaseHTTPRequestHandler):
        def log_message(self, *a):
            pass

        def do_GET(self):
            mode = self.path.split("/")[1]
            self.send_response(200)
            self.send_header("Content-Type", "video/mp2t")                 # no length: ffmpeg reads it in order, like a live read
            self.end_headers()
            try:
                if mode == "flow":
                    self.wfile.write(DATA)
                    return
                if mode == "part":
                    self.wfile.write(DATA[:int(len(DATA) * 0.75)]); self.wfile.flush()   # ~10 s of the 14
                RELEASE.wait(40)                                 # then nothing: the connection stays open
            except OSError:
                pass

    class S(socketserver.ThreadingMixIn, http.server.HTTPServer):
        daemon_threads = True

    srv = S(("127.0.0.1", 0), H)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    PORT = srv.server_address[1]
    os.environ["YTA_NO_RANGES"] = "1"                           # a plain sequential read: this server ignores byte ranges
    _cut, _stop, _stall, _v = fetch.CUT_TIMEOUT, fetch.STOPPED_S, R.STALL_S, ENC.v
    fetch._LOOK.clear()
    try:
        def url_info(mode):
            return {"url": f"http://127.0.0.1:{PORT}/{mode}/src.ts", "protocol": "http", "ext": "ts", "http_headers": {}}
        dest = os.path.join(TMP, "url_cut.mp4")
        fetch._lookup = lambda vid: url_info("flow")
        info = fetch._fast_cut("abcdefghijk", dest, 1.0, 6.0)
        w, h, d = fetch._probe(dest)
        ok(info and abs(d - 6.0) < 0.2 and "ffmpeg" in fetch.last_piece().get("how", ""), f"a flowing stream is cut by ffmpeg from the URL ({d:.2f} s)")
        fetch.CUT_TIMEOUT, fetch.STOPPED_S = 6, 2
        ENC.v = lambda: ["-vf", "realtime"] + list(ENC.X264)    # the encode runs at real time: a slow CPU, frames keep coming
        fetch._lookup = lambda vid: dict(url_info("flow"), url=TS)   # (read from disk: all data there, only the CPU is slow)
        e = None
        t = time.time()
        try:
            fetch._fast_cut("abcdefghijk", dest, 1.0, 11.0)
        except Exception as x:
            e = x
        ok(e is not None and not isinstance(e, R.TooSlow) and "still sending" in str(e) and time.time() - t < 15,
           f"the cut still running at the limit while frames keep coming: not TooSlow - {e}")
        slow_path.clear()
        fetch._yt_base = lambda *a, **k: slow_path.append(1) or (_ for _ in ()).throw(RuntimeError("slow path reached"))
        try:
            fetch.yt_download("abcdefghijk", dest, 1.0, 11.0, 300)
        except R.TooSlow:
            slow_path.append("TooSlow")
        except Exception:
            pass
        ok(slow_path == [1], "...it goes the slower way, as before the fetch fixes (no 'too slow' count for the IP)")
        ENC.v = _v
        R.STALL_S = 60                                          # ffmpeg's own -rw_timeout must not end it first
        fetch.CUT_TIMEOUT, fetch.STOPPED_S = 12, 2           # (room for a busy PC to encode what came before it stopped)
        ENC.v = lambda: ["-c:v", "libx264", "-preset", "ultrafast"]     # (a light encode: only the stream decides here)
        fetch._lookup = lambda vid: url_info("part")
        t = time.time()
        try:
            fetch._fast_cut("abcdefghijk", dest, 0.5, 13.0); e = None
        except Exception as x:
            e = x
        nf = int((re.search(r"(\d+) frames", str(e)) or [0, 0])[1]) if e is not None else 0
        ok(isinstance(e, R.TooSlow) and "stopped" in str(e) and nf > 0 and time.time() - t < 20,
           f"a stream that stops after a part (frames came, then none): TooSlow at the limit - {e}")
        fetch.CUT_TIMEOUT = 3
        fetch._lookup = lambda vid: url_info("none")
        try:
            fetch._fast_cut("abcdefghijk", dest, 0.5, 6.0); e = None
        except Exception as x:
            e = x
        ok(isinstance(e, R.TooSlow) and re.search(r"\b0 frames", str(e)), f"a stream that sends nothing: TooSlow - {e}")
    finally:
        RELEASE.set()
        srv.shutdown()
        os.environ.pop("YTA_NO_RANGES", None)
        fetch.CUT_TIMEOUT, fetch.STOPPED_S, R.STALL_S, ENC.v = _cut, _stop, _stall, _v
        fetch._lookup, fetch._yt_base = _lk, _base
        fetch._BOT.clear(); fetch._BOT["n"] = 0; fetch._SLOW.clear(); fetch._LOOK.clear()

    # ================================================================ F3
    print("F3 school-material titles:")
    for t, line in (("Students protest in Paris, May 1968 (archive footage)", "In May 1968 student protests shut down Paris"),
                    ("College students walking on campus 4k", "student loan debt crushed a whole generation"),
                    ("Student protest at the university", "students marched through the city"),
                    ("Tiananmen Square students 1989 footage", "Tiananmen Square 1989 protests"),
                    ("Apple iPhone presentation 2007 Steve Jobs", "Apple launched the iPhone in 2007"),
                    ("Blender tutorials for beginners", "a beginner opens Blender for the first time"),
                    ("Students start the semester", "the semester starts in september"),
                    ("Students walking on campus", "students go back to school"),
                    ("College students walking on campus 4k", "debt crushed a whole generation"),
                    ("University students protest in Hong Kong", "Hong Kong protests"),
                    ("Emirates First Class presentation", "the Emirates luxury cabin"),
                    # ship review 2026-10-26: a car / ship / train class is not a school class
                    ("Mercedes-Benz S-Class presentation 2021 4K", "the Mercedes S-Class"),
                    ("New Mercedes E-Class Presentation - Exterior Interior", "the Mercedes S-Class"),
                    ("Mercedes S Class presentation", "the Mercedes flagship"),
                    ("Virginia-class submarine presentation", "nuclear submarines"),
                    ("Class 800 Azuma presentation at Kings Cross", "british trains"),
                    ("Class 37 locomotive presentation", "british trains"),
                    ("first-class cabin presentation", "a luxury flight"),
                    ("Students return to class after lockdown", "schools reopened after the pandemic")):
        ok(G.title_reason(t, line) is None, f"kept: '{t}' for '{line[:40]}'")
    line = "power lines high voltage transmission lines electricity"
    for t in ("Electrical substation tour | Final Year Project", "Transmission line group presentation", "Student presentation on power lines",
              "Students explain power lines - assignment 2", "Power plant timelapse - semester project", "Power lines tutorial week 3",
              "Presentation for students on power lines", "Power lines quiz for students", "ECE3204 students lab session",
              "Power lines lectures",
              # 2026-10-26 verify: the plurals / singulars of the school phrases, and the course words next to a weak word
              "Class presentations on power lines", "Student projects on power lines", "Power lines presentation slide",
              "Final year projects: power lines", "Lab reports - power lines", "Power lines tutorial chapter 3", "Power lines tutorial module 2",
              "Power lines exam tutorial", "Students exam on power lines", "Power lines course tutorial", "Power lines tutorial - week3",
              "Power lines tutorial wk 3", "Power lines presentation (school project)", "School presentation on power lines",
              "University presentation: power lines", "Power lines presentation for class", "Power lines presentation - group 4",
              # ...a school class stays one (only a car / ship / train class is let through)
              "Physics class presentation: power lines", "A class presentation on power lines", "Class 10 science presentation power lines",
              "Power lines presentation for class 12", "Class presentation: power lines"):
        why = G.title_reason(t, line)
        ok(why and why.startswith("school material"), f"refused: '{t}' ({why})")
    for t in ("Presentation by students on power lines", "Tutorial for students: power lines", "Students tutorial on power lines"):
        why = G.title_reason(t, "a student studies how power lines work")
        ok(why and why.startswith("school material"), f"refused for a line that says 'student': '{t}' ({why})")
    ok(G.title_reason("Students semester exam quiz", "the semester starts in september") == "school material: 'students' next to 'exam' in title",
       "a cue the line itself says does not count, another one does")
    vr = ["Panama Canal | Cocoli Locks | 360º Video | Time Lapse", "Pedro Miguel Locks 360° VR", "VR180 3D carrier deck",
          "USS Missouri 360 degree walkthrough", "A 360-degree view of the Iowa", "360 Degree Virtual Tour of USS Iowa", "Panama Canal 360 video"]
    plain = ["Boeing 360 test flight", "Ship is 360 feet long", "360 days at sea", "Turn 180 degrees and fire", "Battleship turns 180° in a storm",
             "Cruise ship azipod 360° rotation", "Tugboat does a 360 degree spin", "Boeing 360 flight video"]
    ok(all((G.title_reason(t, "the battleship went through the lock") or "").startswith("360 / VR video") for t in vr)
       and not any(G.title_reason(t, "the battleship went through the lock") for t in plain),
       "a 360 / VR upload (a warped panorama) is refused by its title; a turn or a model (a 360 degree spin, azipod 360° rotation, a Boeing 360, "
       "360 feet, 180 degrees) is not")
    ok(G.title_reason("Sea Ray Sundancer 360 Video Walkthrough", "the Sea Ray Sundancer 360 cruises in") is None
       and (G.title_reason("Sea Ray Sundancer 360 Video Walkthrough", "the battleship went through the lock") or "").startswith("360 / VR"),
       "a line that names a 360 (a boat model) keeps a '<model> 360 video' title; any other line refuses it")
    ok(G._stem("students") == G._stem("student") and G._stem("classes") == "class" and G._stem("studies") == "study"
       and G._stem("class") == "class" and G._stem("bus") == "bus", "the plural / singular stems")

    # ================================================================ F3c (2026-10-28: Marvel / movie videos came out with stock)
    print("F3c commentary videos (movie / comic / anime / game explainers) use the real work - and no other video does:")
    from studio import commentary as CM
    ok(CM.detect("", "", "comiclore")[0] and CM.detect("Doctor Doom", "", "deepdive")[0], "Comic Lore always; any style with 'Doctor Doom' as subject")
    ok(CM.detect("", "Victor von Doom first appeared in Fantastic Four issue 5. In the comics, Marvel made him a villain.", "my_reaped_style")[0],
       "a reaped style: franchise names + comic words in the script")
    R_ = "my_reaped_style"
    for subj, txt, st in (
            ("Avengers Doomsday", "Robert Downey Jr is back, but not as Tony Stark. The MCU is betting everything on one villain.", R_),
            ("Batman", "Bruce Wayne watched his parents die in Crime Alley. That night created the Dark Knight.", "deepdive"),
            ("Gojo Satoru", "In Jujutsu Kaisen, Gojo is the strongest sorcerer alive. The manga sealed him away, and the anime made season 2 "
             "the most watched arc.", R_),
            ("Frieren", "Frieren is an elf mage who outlives her party. The anime adaptation follows the manga closely.", R_),
            ("Darth Vader", "Anakin Skywalker fell to the dark side on Mustafar.", R_),
            ("Elden Ring", "The Lands Between were shattered when Marika broke the Elden Ring.", R_),
            ("Hollow Knight", "Hallownest fell long before the Knight arrived. The lore hides in every boss fight, and the sequel Silksong "
             "expands it. The game never tells you directly.", R_),
            ("Squid Game", "In season 2 of Squid Game, Gi-hun goes back into the games.", R_),
            ("Stan Lee", "Stan Lee co-created Spider-Man, the X-Men and the Fantastic Four at Marvel in the sixties. His comic books "
             "made superheroes human.", R_),
            ("Wolverine", "Logan first appeared in The Incredible Hulk issue 181. The comics made him the X-Men's most famous mutant, and "
             "the live-action films turned him into a superhero icon.", R_),
            ("GTA 6", "Rockstar just dropped Trailer 2.", "gamehype"), ("Galactus", "Galactus eats planets.", "comiclore"),
            ("", "Spider-Man first appeared in Amazing Fantasy issue 15. The comics, the animated series and the live-action movies all "
             "kept his origin story.", R_)):
        ok(CM.detect(subj, txt, st)[0], f"commentary: {subj or txt[:30]} ({CM.detect(subj, txt, st)[1]})")
    stan = "Stan Lee co-created Spider-Man, the X-Men and the Fantastic Four at Marvel in the sixties."
    ok(not CM.detect("Stan Lee", stan, R_)[0] and CM.detect("", stan, R_, loose=True)[0],
       "three franchise names and no work word: never the planner's guess, only a POSSIBLE hint for Claude (app.status show)")
    # look-alikes from every niche (2026-10-28 review): a franchise name that is an ordinary word / animal / ship / weapon /
    # nickname, generic narration words (episode, the series, villain, variants, franchise, box office, multiverse, origin story)
    NOT = [("Lithium", "Chile holds most of the lithium; mining companies race to build electric cars.", "documentary"),
           ("Thor", "The Norse god Thor carried a hammer. Vikings prayed to him before battles.", "documentary"),
           ("World War II", "The film footage of D-Day. The director of the FBI. The episode ended the war. Hitler was a villain. "
            "In the next episode of the series, the origin story of the Allies.", "documentary"),
           ("Odin", "Odin was the all-father of the Norse gods. His son Thor carried the hammer Mjolnir, and Loki was the trickster. "
            "Tyr was the god of war. The Vikings prayed to them before every raid.", "documentary"),
           ("HMS Invincible", "HMS Invincible sailed to the Falklands in 1982 with Harrier jets on board.", "navalpower"),
           ("TBF Avenger", "The Grumman TBF Avenger was the heaviest single-engine aircraft of the war. Later variants carried radar.", "flighttest"),
           ("Black Panther", "South Korea's K2 Black Panther is one of the most expensive tanks ever built.", "deepdive"),
           ("Black Panther Party", "The Black Panther Party was founded in Oakland in 1966 by Huey Newton and Bobby Seale.", "documentary"),
           ("Black Widow", "She married five times, and four of her husbands died of arsenic. The newspapers called her the Black Widow.", "documentary"),
           ("Ted Bundy", "In this episode we look at Ted Bundy. He was first arrested for grand theft auto. In the next episode of the "
            "series we follow the trial.", "documentary"),
           ("Power grid", "In this episode we follow electricity to your home. Transformers step the voltage up, and other transformers "
            "step it down again. In the next episodes we look at substations.", "deepdive"),
           ("Ford F-150", "The F-150 can tow a trailer of up to 14,000 pounds. Most owners never pull trailers that heavy. The base "
            "variant has a V6; the hybrid variants changed the game for contractors.", "carinvest"),
           ("Multiverse theory", "The multiverse idea comes from cosmic inflation. In some versions there are variants of you. In this "
            "episode, and in the next episodes of the series, we test it. It is the origin story of the universe.", "discovery"),
           ("McDonald's", "The origin story of McDonald's starts in 1940. Ray Kroc sold the first franchise in 1955, and the movie The "
            "Founder made him the villain. Franchises make up 95 percent of restaurants.", "documentary"),
           ("Uranium", "Uranium 238 has a half-life of 4.5 billion years. In this episode we explain why that matters.", "discovery"),
           ("Medal of Honor", "He went far beyond the call of duty. In this episode of our series, the men who earned it.", "documentary"),
           ("Dune du Pilat", "The Dune du Pilat is the tallest sand dune in Europe at 110 metres.", "discovery"),
           ("Halo device", "In 2018 the FIA made the halo mandatory in Formula 1. Then the halo saved Romain Grosjean.", "carinvest"),
           ("Halo effect", "The halo effect makes us trust attractive people more. One hit product lifts the whole franchise.", "documentary"),
           ("Golden Gate Bridge", "The Golden Gate Bridge was a marvel of engineering. The towers were built in one piece of steel each.", "discovery"),
           ("Covid", "Each variant spread faster than the last. The delta variant and then the omicron variants. Some people drank "
            "bleach. New mutants keep appearing, and the series of waves follows every new season.", "documentary"),
           ("Disney stock", "Disney's share price fell 40 percent. Marvel's box office is down; Pixar and Marvel used to print money.", "documentary"),
           ("Wolverine", "The wolverine is the largest land-dwelling member of the weasel family.", "discovery"),
           ("Strategic Defense", "In 1983 Reagan announced the Strategic Defense Initiative. The press called it Star Wars.", "documentary"),
           ("Titanic", "When the lifeboats were gone, the last of us on deck held on to anything that floated.", "documentary"),
           ("Ares", "Ares, the Greek god of war, was hated even by his father Zeus. In most myths he is the villain, and the Romans "
            "rebuilt his origin story.", "documentary"),
           ("D-Day", "The boys of Easy Company jumped into Normandy. Many went above and beyond the call of duty. The film footage "
            "from that morning is still hard to watch.", "documentary"),
           ("Antwerp", "It sounds like the plot of a movie, and Hollywood has bought the rights to the adaptation.", "documentary"),
           ("Belle Gunness", "Newspapers called her the Black Widow of La Porte. The Netflix series retold it in four episodes.", "documentary"),
           ("Trailer Parks", "Private equity is the villain of this story. They buy trailer parks, the residents own their trailers but "
            "not the land, and the villains raise the lot rent every year. The trailer is worth nothing without the lot.", "deepdive"),
           ("Dr Doom", "Nouriel Roubini predicted 2008 and earned the name Dr. Doom. Now he says the next crash is worse.", "deepdive"),
           ("Nouriel Roubini", "They call him Dr. Doom for a reason. The Big Short, the film, never even mentioned him. Doom and gloom "
            "sells - but he was right.", "deepdive"),
           ("Batmobile", "This is a full-size replica of the 1989 Batmobile from Tim Burton's Batman. The builder matched the movie car; "
            "the film's turbine was fake.", "carinvest"),
           ("Chicxulub", "Unlike in Jurassic Park, the dinosaurs had no warning. Doom arrived from space. It was the movie ending "
            "nobody would believe.", "documentary"),
           ("Alain Robert", "Alain Robert, the French Spider-Man, has climbed the Burj Khalifa with no ropes.", "documentary"),
           ("Hollywood", "Hollywood made 40 percent fewer films this year. Box office receipts are down, sequels flop, and even Marvel "
            "cannot carry a weekend. The franchise model is breaking.", "deepdive"),
           ("RTX 5090", "The RTX 5090 runs Cyberpunk 2077 at 4K above 100 frames per second. In Call of Duty the CPU is the limit.", "deepdive"),
           ("PS5 Pro", "The PS5 Pro costs 700 dollars. In gameplay the difference is hard to see: most video games just raise the frame "
            "rate. Multiplayer shooters gain the most, and the game you play decides.", "deepdive"),
           ("Elon Musk", "Robert Downey Jr modelled Tony Stark on him, and Musk had a cameo in Iron Man 2. The film made him an icon.", "documentary"),
           ("Hulk Hogan", "Hulk Hogan sold out arenas. His movie bombed at the box office, and his reality show lasted four seasons.", "documentary"),
           ("Dune of Pyla", "The Dune of Pyla is the tallest sand dune in Europe.", "documentary"),
           ("Transformers", "Transformers are the architecture behind ChatGPT. They run on chips first built for video games.", "deepdive"),
           ("Bleach", "Never mix bleach and ammonia.", "documentary"),
           ("Caffeine", "Caffeine has a half-life of about five hours. Gene variants keep it twice as long, and in some it triggers "
            "panic episodes.", "documentary"),
           ("Black Widow", "The black widow's venom is fifteen times stronger than a rattlesnake's.", "documentary"),
           ("Star Wars program", "The press called it Star Wars. It never stopped a single missile.", "documentary"),
           ("Nietzsche", "Nietzsche's Superman is not a hero in a cape. The matrix of values is his own.", "documentary"),
           ("Dodge Avenger", "The Dodge Avenger was one of the worst sedans of its decade.", "carinvest"),
           ("The Hobbit of Flores", "Homo floresiensis, nicknamed the hobbit, stood one metre tall.", "documentary"),
           ("The Matrix", "Escape the matrix: the nine to five is designed to keep you broke.", "deepdive"),
           ("Apollo 13", "NASA brought the crew home in one piece. The film with Tom Hanks got the scrubber scene right, and the movie "
            "made Gene Kranz famous.", "documentary"),
           ("Multiverse", "Thanks to Marvel everyone has heard of the multiverse. The film Everything Everywhere made it mainstream.", "documentary"),
           ("Cam Newton", "Cam Newton called himself Superman. In the 2015 season he won MVP, but the game that defined him was a loss.", "documentary"),
           ("Millau Viaduct", "The Millau Viaduct is a marvel of engineering.", "documentary"),
           ("Zelda Fitzgerald", "Zelda Fitzgerald was the first flapper.", "documentary"),
           ("Kang Ho-sun", "Kang Ho-sun killed at least ten women between 2006 and 2008.", "documentary"),
           ("Chernobyl", "Cesium-137 has a half-life of thirty years. The HBO series compressed the timeline, and episode 1 shows the "
            "roof fire.", "documentary"),
           ("Silent Hill", "Centralia, Pennsylvania, burns underground since 1962.", "documentary"),
           ("Master Chief", "A master chief petty officer is the Navy's top enlisted rank.", "documentary"),
           ("", "Semi trailers carry most freight. Trailers, sequels of the same design, the franchise of truck stops, in this episode.", "carinvest"),
           ("", "In this episode of the series we look at the villain's origin story and his secret identity.", "documentary"),
           ("", "Scientists call this El Nino a godzilla. It brings floods, and the dune fields of the Atacama bloom.", "documentary"),
           ("", "The magneto fires the spark plugs. In this episode of the series we restore a Model T; the reboot took months.", "carinvest"),
           # the 2026-10-28 regression review: franchise names in business / toy / theme-park scripts, a CLEAR name + business word
           ("Nintendo", "Nintendo's stock hit a record this year. The Switch 2 sold faster than any console in history. Mario Kart World "
            "came bundled with it, and Donkey Kong Bananza followed. The Legend of Zelda movie is coming, and Pokemon is still the most "
            "valuable media franchise on earth. Analysts expect profits to double.", "documentary"),
           ("LEGO", "LEGO was nearly bankrupt in 2003. Then it licensed Star Wars, Harry Potter and Marvel, and became the biggest toy "
            "company in the world. The Millennium Falcon set has over seven thousand pieces.", "documentary"),
           ("Pokemon cards", "In 2021 a first edition Charizard sold for 420,000 dollars. Pokemon cards had become an asset class.", "deepdive"),
           ("Minecraft Education", "Schools use Minecraft to teach chemistry and coding.", "documentary"),
           ("Harry Potter Studio Tour", "The Warner Bros studio tour in Leavenworth gets two million visitors.", "documentary"),
           ("Ares", "Ares was the Greek god of war, the son of Zeus and Hera. The Greeks did not love him. Homer calls him the most "
            "hateful of the gods. Unlike Athena, who stood for strategy, Ares was the raw violence of battle. His sons Phobos and Deimos, "
            "fear and terror, rode with him into every fight. In Sparta, his statue was chained so that the spirit of war would never "
            "leave the city. Today most people know him from Marvel comics, where he fights Thor and Hercules, and from the God of War "
            "video games, where Kratos kills him in the very first game. But the real myths are darker. When Ares was caught with "
            "Aphrodite, her husband Hephaestus trapped them in an unbreakable net and invited every god to laugh. When his son was "
            "killed, he raged against Olympus itself. The Romans turned him into Mars, a father of Rome, a farmer and a soldier at once, "
            "and gave him a month. The Greeks never did. To them, he was the god you prayed to only when there was no other choice.",
            "documentary")]
    for subj, txt, st in NOT:
        ok(not CM.detect(subj, txt, st)[0], f"not commentary: {subj or txt[:40]} ({CM.detect(subj, txt, st)[1]})")
    padb = " ".join(["The company cut costs, closed two factories and moved production closer to its biggest markets in Europe and "
                     "Asia."] * 70)
    for subj, mid in (("LEGO", "Then LEGO licensed Star Wars, and later Harry Potter and Marvel, and sales tripled."),
                      ("Epic Universe", "Epic Universe has four worlds: the Wizarding World of Harry Potter, Super Nintendo World with a "
                       "Mario Kart ride, How to Train Your Dragon and the Dark Universe. Jurassic World is next door."),
                      ("Hasbro", "Hasbro owns Transformers and Monopoly; Mattel has Barbie. Hasbro's Pokemon license and its Star Wars "
                       "figures carried 2019. The Harry Potter wands sold out."),
                      ("Pokemon cards", "A first edition Charizard sold for 420,000 dollars."),
                      ("Harry Potter Studio Tour", "The Warner Bros studio tour in Leavenworth gets two million visitors.")):
        txt = padb + " " + mid + " " + padb
        ok(not CM.detect(subj, txt, "documentary")[0] and not CM.detect("", txt, "documentary", loose=True)[0],
           f"a {len(txt.split())}-word {subj} business script naming franchises: not commentary, not even POSSIBLE")
    # a real-length history script with ONE aside about the comic is still not a commentary video (one strong word per 400 words)
    pad = " ".join(["The party ran free breakfast programs, health clinics and patrols in Oakland, Chicago and Los Angeles."] * 40)
    aside = "Months earlier, Marvel had introduced Black Panther, the first Black superhero in mainstream comics."
    ok(not CM.detect("Black Panther Party", pad + " " + aside + " " + pad, "documentary")[0]
       and not CM.detect("", pad + " " + aside + " " + pad, "documentary")[0],
       f"a {len((pad + aside + pad).split())}-word Black Panther Party history with one comic aside: not commentary")
    # app.status show: the member's TITLE is more script, never the subject
    for t in ("Dr. Doom's Terrifying 2027 Crash Warning", "The Black Widow Who Poisoned Five Husbands", "How Transformers Quietly Rewired "
              "the Power Grid", "This Engineering Marvel Took 30 Years to Build", "Above and Beyond the Call of Duty: Desmond Doss",
              "Why the Halo Effect Keeps You Poor", "Reagan's Star Wars: The $30 Billion Bluff", "The Black Panther Party's Free "
              "Breakfast Program", "Escape the Matrix: 7 Money Habits of the Rich", "Inside the World's Tallest Sand Dune",
              "The Wolverine: Nature's Most Fearless Animal", "How Evel Knievel Became America's Greatest Daredevil",
              "The French Spider-Man Who Climbed the Burj Khalifa", "The One Piece of Advice Warren Buffett Repeats",
              "The Invincible Armada: Why Spain's Fleet Sank", "God of War: How Ares Was Worshipped in Sparta",
              "Jedi Mind Tricks Car Salesmen Use on You", "Godzilla El Nino Is Coming This Winter", "Bleach vs Vinegar: Which "
              "Actually Cleans Better", "Why Iron Man Triathletes Burn Out", "The Thanos Snap of the Stock Market",
              "Grand Theft Auto: How America's Car Thieves Work", "The Last of Us: Why the Final Survivors of Pompeii Stayed"):
        ok(not CM.detect("", t, "documentary")[0], f"a title as text, not as the subject: '{t}'")
    # who decides: the plan / the request / a catalog style - fetch, AI QC and rotate_queries never guess from words
    ok(CM.for_plan({"commentary": False, "subject": "Doctor Doom"})[0] is False, 'plan "commentary": false wins over the detector')
    truck = {"subject": "Ford F-150", "style": "carinvest", "shots": [{"must_show": "F-150 variants towing trailers", "queries": [
        "pickup truck towing trailer highway b-roll", "truck pulling trailers drone footage", "Ford F-150 variants lineup"]}]}
    ok(CM.for_plan(truck)[0] is False and CM.for_plan({"subject": "Colosseum", "shots": [{"must_show": "like the film Gladiator, "
       "the villain of the games, a marvel of engineering"}]})[0] is False,
       "no decision in the plan = not commentary: its queries / must_show are never re-read for work words (a plan the planner made b-roll)")
    ok(CM.for_plan({"style": "movie"})[0] and CM.for_plan({"style": "comiclore", "commentary": False})[0] is False,
       "a catalog style built on the work is commentary unless its plan says false")
    ok(CM.for_plan({"commentary": False, "commentary_by": "guess", "style": "comiclore"})[0] is True
       and CM.for_plan({"commentary": True, "commentary_by": "guess"}) == (True, CM.GUESS)
       and CM.for_plan({"commentary": False, "commentary_by": "guess"})[0] is False,
       "the planner's GUESS: a catalog style beats it; alone it is followed (fetch agrees with the planner) and named a guess")
    cmd = os.path.join(TMP, "projects", "cmjob")
    os.makedirs(cmd, exist_ok=True)
    json.dump({"slug": "cmjob", "status": "waiting", "options": {"style": R_}}, open(os.path.join(cmd, "job.json"), "w", encoding="utf-8"))
    os.chdir(TMP)
    try:
        ok(CM.for_slug("cmjob")[0] is False and CM.decided("cmjob")[0] is None, "a reaped-style request without a decision: not commentary")
        ok(CM._set("cmjob", True) == ["job.json options.commentary"] and CM.for_slug("cmjob") == (True, "the request says so"),
           "`python -m studio.commentary <slug> on` before any plan: the request decides (rushes catalog / the planner read it)")
        json.dump({"subject": "x", "shots": []}, open(os.path.join(cmd, "plan.json"), "w", encoding="utf-8"))
        ok(CM._set("cmjob", False) == ["job.json options.commentary", "plan.json"] and CM.for_slug("cmjob") == (False, "plan.json says so"),
           "`... off` writes the request and the plan")
        # the planner (Gemini faked): a non-commentary video plans b-roll and WRITES commentary: false; a decision in the request wins
        from studio import plan_gemini as PG
        tp = os.path.join(TMP, "projects", "truck")
        os.makedirs(tp, exist_ok=True)
        words = [{"w": w, "s": i * .4, "e": i * .4 + .3} for i, w in enumerate(
            "The F-150 can tow a trailer of 14,000 pounds. The base variant has a V6. The hybrid variants changed the game.".split())]
        json.dump({"duration": 9.0, "words": words}, open(os.path.join(tp, "words.json"), "w", encoding="utf-8"))
        prompts = []
        fake = [{"start": 0, "kind": "video", "queries": ["pickup truck towing trailer b-roll", "truck pulling trailers drone footage"],
                 "must_show": "a truck towing a trailer", "overlays": []},
                {"start": 4.4, "kind": "video", "queries": ["Ford F-150 variants lineup", "F-150 hybrid"], "must_show": "F-150 variants", "overlays": []}]
        saved = PG._client, PG.detect_subject, PG._ask
        PG._client, PG.detect_subject = (lambda: None), (lambda c, s, log=print: "Ford F-150")
        PG._ask = lambda c, prompt, log, attempts=14, **kw: (prompts.append(prompt), [dict(x) for x in fake])[1]
        try:
            with contextlib.redirect_stdout(io.StringIO()):
                plan = PG.make_plan("truck", style="carinvest", log=lambda *a: None)
            ok(plan.get("commentary") is False and plan.get("commentary_by") == "guess" and "COMMENTARY VIDEO" not in prompts[0]
               and CM.for_slug("truck")[0] is False,
               'the planner says no -> plan.json "commentary": false + "commentary_by": "guess" (written), b-roll prompt, fetch / QC / '
               'rotate read no')
            # re-planned in Comic Lore: the style beats that guess; drift only on cl_panel, pan only on cl_full ("<panel>" dropped)
            fake_cl = [{"start": 0, "kind": "video", "queries": ["Doctor Doom Fantastic Four comic panel"], "must_show": "Doom",
                        "overlays": [], "template": {"type": "cl_panel", "img": "<panel>", "drift": "up", "caption": "DOOM"}},
                       {"start": 4.4, "kind": "image", "queries": ["Doctor Doom mask comic cover"], "must_show": "Doom", "overlays": [],
                        "template": {"type": "cl_tilt", "img": "<panel>", "drift": "left", "pan": "right", "caption": "MASK"}}]
            _fake_ask = PG._ask
            PG._ask = lambda c, prompt, log, attempts=14, **kw: (prompts.append(prompt), [dict(x, template=dict(x["template"])) for x in fake_cl])[1]
            with contextlib.redirect_stdout(io.StringIO()):
                plan = PG.make_plan("truck", style="comiclore", log=lambda *a: None)
            PG._ask = _fake_ask
            t1, t2 = plan["shots"][0].get("template"), plan["shots"][1].get("template")
            ok(plan.get("commentary") is True and plan.get("commentary_by") == "style" and plan.get("any_license") is True
               and t1 == {"type": "cl_panel", "drift": "up", "caption": "DOOM"} and t2 == {"type": "cl_tilt", "caption": "MASK"},
               f"re-planned in Comic Lore over the guessed false: the style decides; drift / pan only where the card takes them ({t1}, {t2})")
            json.dump({"subject": "x", "commentary": False, "shots": []}, open(os.path.join(tp, "plan.json"), "w", encoding="utf-8"))
            with contextlib.redirect_stdout(io.StringIO()):
                plan = PG.make_plan("truck", style="comiclore", log=lambda *a: None)
            ok(plan.get("commentary") is False and "commentary_by" not in plan,
               "...but a false Claude / `off` wrote (no commentary_by) stays: a human decision beats the style")
            json.dump({"slug": "truck", "options": {"style": "carinvest", "commentary": True}}, open(os.path.join(tp, "job.json"), "w", encoding="utf-8"))
            os.remove(os.path.join(tp, "plan.json"))
            prompts.clear()
            with contextlib.redirect_stdout(io.StringIO()):
                plan = PG.make_plan("truck", style="carinvest", log=lambda *a: None)
            ok(plan.get("commentary") is True and plan.get("any_license") is True and "COMMENTARY VIDEO" in prompts[0],
               "options.commentary true (`studio.commentary <slug> on`): the planner plans the real work")
        finally:
            PG._client, PG.detect_subject, PG._ask = saved
        # rotate_queries: the stock-word cleanup of every plan never eats "scene" / "clip"; a commentary plan swaps only its own suffix
        from app import jobs as J
        J.PROJ = os.path.join(TMP, "projects")
        rp = os.path.join(TMP, "projects", "ripper")
        os.makedirs(rp, exist_ok=True)
        json.dump({"subject": "Jack the Ripper", "commentary": False, "shots": [{"id": 1, "kind": "video", "queries": [
            "Whitechapel crime scene 1888 b-roll", "paper clip macro", "Tokyo street scene night"]}]}, open(os.path.join(rp, "plan.json"), "w"))
        J.rotate_queries({"slug": "ripper"}, [1])
        qs = json.load(open(os.path.join(rp, "plan.json")))["shots"][0]["queries"]
        ok(any(q.startswith("Whitechapel crime scene 1888") for q in qs) and any(q.startswith("paper clip macro") for q in qs)
           and any(q.startswith("Tokyo street scene night") for q in qs), f"a non-commentary plan keeps 'crime scene' / 'paper clip' ({qs})")
        json.dump({"subject": "Doctor Doom", "commentary": True, "shots": [{"id": 1, "kind": "video", "queries": [
            "Doctor Doom Fantastic Four official trailer", "Doctor Doom origin scene"]}]}, open(os.path.join(rp, "plan.json"), "w"))
        J.rotate_queries({"slug": "ripper"}, [1])
        qs = json.load(open(os.path.join(rp, "plan.json")))["shots"][0]["queries"]
        ok(qs[0] == "Doctor Doom Fantastic Four official trailer" and "Doctor Doom origin clip" in qs, f"a commentary plan rotates its suffixes ({qs})")
    finally:
        os.chdir(ROOT)
    # search hits: only an official channel's upload of the work, the query's own name words allowed
    off = "The Fantastic Four: First Steps | Official Trailer | In Theaters July 25"
    ok(G.title_reason(off, "doctor doom", work=True) is None and G.title_reason(off, "a power plant"), "an official trailer passes only in a commentary video")
    for t in ("Fantastic Four Concept Trailer 2025 (AI)", "Doctor Doom Explained", "Fantastic Four 2025 Trailer Reaction",
              "Fantastic Four (1994) FULL MOVIE", "Avengers Doomsday New Trailer & Dr Doom's Team Revealed"):
        ok(G.title_reason(t, "doctor doom", work=True), f"refused in a commentary video: '{t}'")
    q = "Doctor Doom Fantastic Four scene"
    for t, ch in (("Why I Despise Reed Richards and You Should Too", "Comic Drake"),
                  ("Avengers: Doomsday Trailer - Doctor Doom vs The Council of Kangs", "timeory"),
                  ("Doctor Doom Edit 4K | Fantastic Four scene", "doomfan2009"), ("Doctor Doom - CEO Edit | Fantastic Four Clips", "SigmaEdits"),
                  ("Doctor Doom x Phonk | Fantastic Four fight scene", "phonkzone"), ("All Doctor Doom Scenes | Fantastic Four 2005 [4K]", "SceneHub"),
                  ("Doctor Doom vs Fantastic Four 1080p HD", "Marvel Movies Vault"), ("Fantastic Four Doctor Doom final fight", "Disney Lover 2005"),
                  ("Doctor Doom vs Fantastic Four fight scene | Fan Animation", "StickStudios"),
                  ("Fantastic Four Official Trailer 2026 Unreal Engine 5 Doctor Doom", "TeaserPlay"),
                  ("FANTASTIC FOUR 2: Doctor Doom - Official Teaser Trailer (2026)", "Screen Culture"),
                  ("AVENGERS: SECRET WARS - Official Trailer (2027) | Marvel Studios", "KH Studio"),
                  ("Reacting to Doctor Doom in the Fantastic Four Official Trailer", "Marvel Entertainment"),
                  ("FIRST TIME WATCHING Fantastic Four Doctor Doom scene", "Movie Reacts"),
                  ("Fantastic Four Doctor Doom official trailer - My Thoughts", "Doom Talks"),
                  ("Doctor Doom: The Greatest Villain | Fantastic Four scenes", "Comic Drake"),
                  ("Doctor Doom's 10 Most Powerful Moments", "Marvel Daily"), ("GTA 6 Map Size Compared to Every GTA", "Legendary Gamer"),
                  ("Zelda Tears of the Kingdom Ending", "Nintendo Prime"),
                  ("Elden Ring Malenia Boss Fight Gameplay (Facecam)", "Asmongold Clips"),
                  ("Elden Ring Malenia boss fight gameplay with commentary", "xQc Clips"),
                  ("Fantastic Four (2015) Doctor Doom scene Hindi dubbed", "Hindi Movies Clips"),
                  ("Doctor Doom Fantastic Four Abridged scene", "TeamFourStar"),
                  ("Invincible S01E08 Omni-Man vs Invincible full fight scene 1080p", "AnimeFlix HD")):
        ok(not CM.work_title(t, ch, q, True), f"not an official upload of the work: '{t}' [{ch}]")
    for q, t, ch in (("Doctor Doom Marvel Super Hero Adventures", "Doctor Doom Says Come Visit Latveria | Marvel Super Hero Adventures", "Marvel HQ"),
                     ("Doctor Doom Fantastic Four scene", "Doctor Doom Origin Scene | FANTASTIC FOUR (2015) Movie CLIP HD", "JoBlo Movie Clips"),
                     ("Breaking Bad official trailer", "Breaking Bad - Official Trailer (Season 5)", "AMC"),
                     ("Toy Story 5 official teaser", "Toy Story 5 | Official Teaser Trailer", "Pixar"),
                     ("Minecraft Tricky Trials official trailer", "Minecraft Tricky Trials Update - Official Trailer", "Minecraft"),
                     ("LEGO Star Wars Skywalker Saga trailer", "LEGO Star Wars: The Skywalker Saga - Official Launch Trailer", "PlayStation"),
                     ("Interview with the Vampire official trailer", "Interview with the Vampire | Official Trailer | AMC+", "AMC"),
                     ("Theory of Everything official trailer", "The Theory of Everything - Official Trailer (Universal Pictures) HD", "Universal Pictures"),
                     ("Avengers Age of Ultron Ultron scene", "Avengers: Age of Ultron - Ultron AI scene | Movie Clip", "Movieclips"),
                     ("GTA 6 official trailer", "Grand Theft Auto VI Trailer 2", "Rockstar Games")):
        ok(CM.work_title(t, ch, q) and CM.title_names(q, t) and G.title_reason(t, q.lower(), work=True) is None,
           f"the work's own upload, its own title words allowed: '{t}' [{ch}]")
    for ch, v in (("Marvel Daily", True), ("Marvel Clips Daily", True), ("Legendary Gamer", True), ("Nintendo Prime", True),
                  ("Nintendo Life", True), ("Universal Gaming Hub", True), ("Pure Xbox", True), ("Disney Plus Daily", True),
                  ("HBO Max Leaks", True), ("Sony Pictures India", None)):
        ok(not CM.official_channel(ch, v), f"not an official channel: {ch} (verified={v})")
    ok(CM.official_channel("Sony Pictures India", True) and CM.official_channel("Marvel Entertainment"), "an allowlisted or verified studio channel is")
    for ch, v in (("JoBlo Superheroes", True), ("JoBlo Superheroes", None), ("IGN Movie Trailers", True), ("IGN Movie Trailers", None),
                  ("Amazon Prime Video", None), ("Movieclips Coming Soon", None), ("Prime Video India", True), ("Netflix India", True)):
        ok(CM.official_channel(ch, v), f"a real studio / official clip channel the Doom run refused: {ch} (verified={v})")
    for ch, v in (("IGN Daily Fix", True), ("Prime Video Leaks", True), ("JoBlo Fan Edits", True), ("Marvel Clips HD", True)):
        ok(not CM.official_channel(ch, v), f"a fan / news word after the studio's name: {ch}")
    rq = "Doctor Doom origin Reed Richards panel"
    recap = "The Comics History of Doctor Doom | Marvel Recap - Parts 1-3"
    ok(CM.work_title(recap, "Marvel Entertainment", rq, True) and G.title_reason(recap, rq.lower(), work=True, official=True) is None
       and G.title_reason(recap, rq.lower(), work=True) and not CM.work_title("Doctor Doom Origin Recap", "Comic Drake", rq, True),
       "Marvel's own comic recap passes (an official channel's recap), another channel's recap never")
    ok(CM.title_names("Doctor Doom official trailer", "Dr. Doom | Official Trailer") and CM.name_words("Marvel comic panel") == ["marvel"]
       and not CM.title_names("Marvel comic panel", "Batman: The Long Halloween panel"),
       "'Dr.' = 'Doctor'; a query of only stop words keeps its franchise name (the name filter never switches off)")
    ok(CM.not_work("Kingdom Hearts IV - Sora's Journey | Official Trailer", "Kingdom Hearts 4 official trailer") is None
       and G.title_reason("Kingdom Hearts IV - Sora's Journey | Official Trailer", "kingdom hearts 4 official trailer", work=True) is None
       and CM.not_work("Batman Official Trailer (made with Sora AI)", "Batman official trailer")
       and CM.not_work("OpenAI Sora Batman trailer", "Batman trailer"), "Kingdom Hearts' Sora passes, an AI video made with Sora never")
    mq = "Doctor Doom Julian McMahon Fantastic Four 2005 scene"
    ben, doom5 = 'FANTASTIC FOUR Clip - "Ben Becomes Human" (2005)', "All VICTOR VON DOOM Scenes in FANTASTIC FOUR (2005) Julian McMahon - Part One"
    ok(CM.name_hits(mq, doom5) == 6 and CM.name_hits(mq, ben) == 3 and CM.work_title(doom5, "JoBlo Superheroes", mq, True),
       "the McMahon-as-Doom clip names 6 of the query's names, the 'Ben Becomes Human' clip 3 (it goes first)")
    for q, t, want in (("Doctor Doom Fantastic Four trailer", off, True), ("Doctor Doom Fantastic Four trailer", "DOOM: The Dark Ages - Official Trailer", False),
                       ("Batman Begins Ra's al Ghul scene", "Batman Returns (1992) - Official Trailer", False),
                       ("Batman Begins Ra's al Ghul scene", "Robin Hood: Prince of Thieves - Official Trailer", False),
                       ("Iron Man suit up scene", "IRONMAN World Championship 2024 | Official Highlights", False),
                       ("Iron Man suit up scene", "Iron Man (2008) - Suit Up Scene | Movieclips", True),
                       ("GTA 6 Lucia Vice City trailer", "Grand Theft Auto VI Trailer 1", True),
                       ("Thor Love and Thunder official trailer", "THUNDERBOLTS* | Official Trailer", False)):
        ok(CM.title_names(q, t) == want, f"title_names: '{q}' vs '{t}' = {want} (whole name words, GTA 6 = Grand Theft Auto VI)")
    ok(CM.NEWS_Q.search("Take-Two GTA 6 delay news report") and not CM.NEWS_Q.search("GTA 6 official trailer Lucia")
       and not CM.NEWS_Q.search("Doctor Doom post-credits scene"), "Game Hype's news queries are searched as news footage, the rest as the work")
    # web images: fan art / AI / toys / cosplay / wallpapers / social posts never; whole name words; stock / shop sites by HOST only
    import numpy as np
    from PIL import Image
    buf = io.BytesIO(); Image.fromarray((np.random.rand(900, 1400, 3) * 255).astype("uint8")).save(buf, "JPEG", quality=90)

    class _R:
        def __init__(self, text="", content=b""):
            self.text, self.content, self.status_code = text, content, 200

    import html as _html
    _get, _gap = fetch.requests.get, fetch.BING_GAP_S
    fetch.BING_GAP_S = 0

    def wimg(query, hits, words=True, subject=None):
        fetch._BING["cache"].clear()
        pg = "".join('<a m="%s"></a>' % _html.escape(json.dumps({"murl": u, "t": t, "purl": p}), quote=True) for t, p, u in hits)
        fetch.requests.get = lambda url, params=None, headers=None, timeout=None: _R(text=pg) if "bing.com" in url else _R(content=buf.getvalue())
        m = fetch.web_image(query, os.path.join(TMP, "w.jpg"), subject=subject, words=CM.name_words(query) if words else None, portrait=True)
        return m and m["page"]
    try:
        cq = "Doctor Doom Fantastic Four comic panel"
        for q, (t, p, u) in ((cq, ("Doctor Doom fan art I drew", "https://www.reddit.com/r/Marvel/comments/x", "https://i.redd.it/abc.jpg")),
                             (cq, ("Doctor Doom AI generated 4k wallpaper", "https://wallpapers.com/doom", "https://wallpapers.com/images/doom-ai.jpg")),
                             (cq, ("Hot Toys Doctor Doom 1/6 scale figure", "https://www.sideshow.com/collectibles/doom", "https://www.sideshow.com/doom.jpg")),
                             (cq, ("Doctor Doom cosplay at Comic-Con", "https://www.instagram.com/p/xyz", "https://cdninstagram.com/doom.jpg")),
                             (cq, ("Doctor Who season 14 poster", "https://www.bbc.co.uk/doctorwho", "https://bbc.co.uk/dw.jpg")),
                             ("Iron Man Mark 3 armor comic panel", ("Pac-Man arcade cabinet", "https://example.com/pacman", "https://example.com/pacman.jpg"))):
            ok(not wimg(q, [(t, p, u)]), f"commentary web image refused: '{t}' ({p})")
        ok(wimg(cq, [("Doctor Doom (Marvel Comics) panel", "https://comicsblog.example.com/doom", "https://comicsblog.example.com/doctor-doom.jpg"),
                     ("Doctor Doom", "https://www.marvel.com/characters/doctor-doom", "https://cdn.marvel.com/doctor-doom.jpg")])
           == "https://www.marvel.com/characters/doctor-doom", "the publisher's own picture is tried first")
        ok(wimg("Toy Story 4 official still", [("Toy Story 4 official still", "https://www.imdb.com/title/tt1979376/mediaviewer/",
                                                "https://m.media-amazon.com/images/M/toy-story-4.jpg")])
           and wimg("The LEGO Movie official still", [("The LEGO Movie (2014) still", "https://www.imdb.com/title/tt1490017/",
                                                       "https://m.media-amazon.com/images/M/lego-movie.jpg")])
           and not wimg("Toy Story 4 official still", [("Toy Story 4 Woody action figure", "https://example.com/toys",
                                                       "https://example.com/woody-figure.jpg")]),
           "a toy word the query names itself passes (Toy Story, The LEGO Movie); an action figure still does not")
        ok(not wimg("Marvel comic panel", [("Marvel comic panel I drew", "https://www.reddit.com/r/Marvel/comments/y",
                                            "https://i.redd.it/marvel.jpg")]),
           "a query of only stop words still skips fan art and social sites (commentary mode, the franchise as its name)")
        for subj, (t, p, u), want in (("Betsy Ross", ("Betsy Ross flag", "https://www.ushistory.org/betsy/", "https://www.ushistory.org/betsy/flag.jpg"), True),
                                      ("Amazon", ("Amazon rainforest aerial", "https://rainforest.example.org/the-amazon.html", "https://rainforest.example.org/amazon.jpg"), True),
                                      ("Horus", ("Horus", "https://wh40k.lexicanum.com/wiki/Horus", "https://wh40k.lexicanum.com/images/horus.jpg"), True),
                                      ("Gladiator", ("Gladiator still", "https://www.imdb.com/title/tt0172495/mediaviewer/", "https://m.media-amazon.com/images/M/gladiator.jpg"), True),
                                      ("Amazon", ("Amazon river poster", "https://www.amazon.co.uk/dp/X", "https://images.example.com/amazon.jpg"), False),
                                      ("Amazon", ("Amazon river print", "https://www.etsy.com/listing/1", "https://i.etsystatic.com/amazon.jpg"), False),
                                      ("Amazon", ("Amazon river", "https://www.shutterstock.com/x", "https://image.shutterstock.com/amazon.jpg"), False)):
            ok(bool(wimg(subj + " photo", [(t, p, u)], words=False, subject=subj)) == want,
               f"any-licence web photo {'kept' if want else 'skipped'} by its host: {p}")
    finally:
        fetch.requests.get, fetch.BING_GAP_S = _get, _gap
    ent = [{"id": str(i), "title": t, "duration": 200} for i, t in enumerate((
        "Oliver Queen vs Deathstroke | Arrow clip", "Liverpool docks 1950s", "Bees alive in winter", "Thor live-action trailer",
        "LIVE stream", "Fantastic Four Trailer Reactions", "Top 10 Tesla Podcasts", "Funniest TikToks of the week",
        "Live-stream of the rocket launch", "SpaceX Starship launch livestreams"))]
    ok([e["id"] for e in fetch.yt_candidates("q", 5, cc=False, entries=ent)] == ["0", "1", "2", "3"],
       "all-licence search: 'live' only as a word or a stream ('Oliver', 'live-action' kept); plurals still dropped (Reactions, TikToks)")
    ent2 = [{"id": str(i), "title": t, "duration": 200} for i, t in enumerate((
        "One Piece | Live Action Series | Official Teaser", "LiveNOW from FOX: tornado", "Live24 news", "Concert (Live)"))]
    ent2.append({"id": "4", "title": "The Comics History of Doctor Doom | Marvel Recap - Parts 1-3", "duration": 4875})
    ok([e["id"] for e in fetch.yt_candidates("q", 5, cc=False, entries=ent2)] == ["0"]
       and [e["id"] for e in fetch.yt_candidates("q", 5, cc=False, entries=ent2, max_dur=3 * 3600)] == ["0", "4"],
       "'Live Action' kept, a live news channel (LiveNOW, Live24) dropped; an 81-min official recap only where asked (commentary)")
    # footage round 3, gap 16: a search reads SEARCH_HITS (16) hits from its one results page, not 8 - the old first 8 stay first in
    # their old order, ranks 9-16 after them: a rank-15 "drone 4k footage" upload never jumps ahead on its good words (gap 10)
    ent3 = [{"id": str(i), "title": t, "duration": 200} for i, t in enumerate(
        [f"Harbour clip {i}" for i in range(15)] + ["Harbour drone 4k footage"] + [f"Harbour clip {i}" for i in range(16, 20)])]
    got3 = [e["id"] for e in fetch.yt_candidates("q", 5, cc=False, entries=ent3)]
    ok(got3[:8] == [str(i) for i in range(8)] and got3[8] == "15" and got3.index("15") > got3.index("1"),
       f"gap 16: ranks 1-8 first in their order, then 9-20 (good words first among THEM): a rank-16 'drone 4k footage' title never "
       f"goes before rank 2 ({got3[:10]})")
    ent4 = [{"id": str(i), "title": (f"Harbour clip {i} reaction" if i < 8 else f"Harbour clip {i}"), "duration": 200} for i in range(12)]
    ok([e["id"] for e in fetch.yt_candidates("q", 5, cc=False, entries=ent4)][:2] == ["8", "9"],
       "...ranks 1-8 all dropped (reactions): ranks 9-10 lead - hits a search of 8 threw away")
    # a trailer window's SEEN edges are checked again at build time (clean_cuts never skips it)
    from studio import clean_cuts as CC
    A_, B_, T_ = os.path.join(TMP, "ca.mp4"), os.path.join(TMP, "cb.mp4"), os.path.join(TMP, "cl.txt")
    ff("-f", "lavfi", "-i", "testsrc2=size=1280x720:rate=30", "-t", "4.6", "-c:v", "libx264", "-preset", "veryfast", "-pix_fmt", "yuv420p", A_)
    ff("-f", "lavfi", "-i", "smptehdbars=size=1280x720:rate=30", "-t", "3.4", "-c:v", "libx264", "-preset", "veryfast", "-pix_fmt", "yuv420p", B_)
    open(T_, "w").write(f"file '{A_}'\nfile '{B_}'\n")
    END = os.path.join(TMP, "montage_end.mp4")
    ff("-f", "concat", "-safe", "0", "-i", T_, "-c:v", "libx264", "-preset", "veryfast", "-pix_fmt", "yuv420p", END)
    os.environ["YTA_NO_CUT_CACHE"] = "1"
    try:
        play = 5.0
        sc, dr = CC.scores(END, 0.3, play), CC.drift_times(END, 0.3, play)
        k = CC._montage_edges(END, play, sc, dr, True)
        sc2, dr2 = CC.scores(END, 0.3, play), CC.drift_times(END, 0.3, play)
        ok(isinstance(k, float) and k > 0 and CC._montage_edges(END, play, sc2, dr2, False) is None,
           f"a trailer window cut 0.7 s before its end is moved {k} s to clean edges (re-cut), then passes")
        MID = os.path.join(TMP, "montage_mid.mp4")
        open(T_, "w").write(f"file '{B_}'\nfile '{A_}'\n")
        ff("-f", "concat", "-safe", "0", "-i", T_, "-c:v", "libx264", "-preset", "veryfast", "-pix_fmt", "yuv420p", MID)
        ok(CC._montage_edges(MID, 6.0, CC.scores(MID, 0.3, 6.0), CC.drift_times(MID, 0.3, 6.0), False) is None,
           "a cut in the middle of the view is the trailer's own editing: left alone")
        SRC3 = ["testsrc2=s=1280x720:r=30", "smptehdbars=s=1280x720:r=30", "mandelbrot=s=1280x720:r=30"]

        def cuts_clip(path, cuts, total, black=None):
            edges = [0.0] + cuts + [total]
            segs = [(edges[i + 1] - edges[i], "color=c=black:s=1280x720:r=30" if black == i else SRC3[i % 3]) for i in range(len(edges) - 1)]
            args = []
            for d_, s_ in segs:
                args += ["-f", "lavfi", "-t", f"{d_:.3f}", "-i", s_]
            fc = "".join(f"[{i}:v]scale=1280:720,setsar=1,format=yuv420p[v{i}];" for i in range(len(segs))) + \
                "".join(f"[v{i}]" for i in range(len(segs))) + f"concat=n={len(segs)}:v=1:a=0[o]"
            ff(*args, "-filter_complex", fc, "-map", "[o]", "-c:v", "libx264", "-preset", "ultrafast", "-crf", "18", path)
            return path

        for cuts in ([1.65, 3.0], [1.9, 3.3], [2.2, 3.2]):    # the review's clips: fetch said 0.0, clean_cuts said DIRTY
            W = cuts_clip(os.path.join(TMP, "win.mp4"), cuts, 7.5)
            off = fetch.edge_offset(W, 5.5, 7.5, 4.45)
            ok(off == 0.0 and CC._montage_edges(W, 4.45, CC.scores(W, 0.3, 4.45), CC.drift_times(W, 0.3, 4.45), False) is None,
               f"fetch and clean_cuts agree on a trailer window with cuts at {cuts} (offset {off}, clean at build time)")
        W = cuts_clip(os.path.join(TMP, "winb.mp4"), [2.4, 2.6], 7.5, black=1)   # a 0.2 s black flash in the middle of the view
        ok(fetch.edge_offset(W, 5.5, 7.5, 4.45) is None
           and CC._montage_edges(W, 4.45, CC.scores(W, 0.3, 4.45), CC.drift_times(W, 0.3, 4.45), False) is False,
           "a black flash anywhere in a trailer window: fetch takes no window there, clean_cuts calls it dirty (the render doctor's black)")
    finally:
        os.environ.pop("YTA_NO_CUT_CACHE", None)
    # a Comic Lore / Movie Explainer template never crashes the build: a shot that found nothing (no panel / clip: a card) skips its
    # template, a key the card does not take (drift / pan from the planner) is dropped
    from studio import hf_build
    for slug_, tpl_, theme_ in (("clhf", {"type": "cl_panel", "drift": "up", "caption": "DOCTOR DOOM"}, "comiclore"),
                                ("fchf", {"type": "film_card", "caption": "DOOM"}, "movie"),
                                ("tthf", {"type": "cl_title", "text": "DOOM", "drift": "up", "pan": "left"}, "comiclore")):
        hd = os.path.join(TMP, "projects", slug_)
        os.makedirs(os.path.join(hd, "media"), exist_ok=True)
        wav = os.path.join(hd, "voice.wav")
        ff("-f", "lavfi", "-t", "8", "-i", "anullsrc=r=48000:cl=mono", wav)
        ff("-f", "lavfi", "-t", "8", "-i", "testsrc2=s=1920x1080:r=30", "-c:v", "libx264", "-preset", "ultrafast", "-pix_fmt", "yuv420p",
           os.path.join(hd, "media", "shot_2.mp4"))
        json.dump({"duration": 7.6, "audio": wav, "words": [{"w": w, "s": i * .5, "e": i * .5 + .4} for i, w in enumerate(
            "Victor von Doom first appeared in Fantastic Four issue five in nineteen sixty two".split())]},
            open(os.path.join(hd, "words.json"), "w", encoding="utf-8"))
        json.dump({"subject": "Doctor Doom", "commentary": True, "any_license": True, "motion": True, "theme": theme_, "style": theme_,
                   "cuts_only": True, "da": {"accent": "#FFD43B", "background": "#0B1220", "text": "#FFFFFF"},
                   "shots": [{"id": 1, "start": 0.0, "kind": "video", "queries": ["Doctor Doom comic panel"], "must_show": "Doom",
                              "overlays": [], "template": tpl_},
                             {"id": 2, "start": 4.0, "kind": "video", "queries": ["Fantastic Four trailer"], "must_show": "x", "overlays": []}]},
                  open(os.path.join(hd, "plan.json"), "w", encoding="utf-8"))
        json.dump({"1": {"platform": "none", "file": None, "kind": "card", "from": 0, "to": 0},
                   "2": {"platform": "youtube", "id": "x", "title": "t", "file": "media/shot_2.mp4", "from": 0, "to": 8, "kind": "video"}},
                  open(os.path.join(hd, "sources.json"), "w", encoding="utf-8"))
        out = io.StringIO()
        os.chdir(TMP)
        try:
            with contextlib.redirect_stdout(out):
                hf_build.build(slug_)
        except TypeError as e:
            ok(False, f"{tpl_['type']}: the build crashed - {e}")
        finally:
            os.chdir(ROOT)
        miss = tpl_["type"] in ("cl_panel", "film_card")
        skip_ = "skipped - no" in out.getvalue() or " is its subject, and this shot has no footage" in out.getvalue()   # (no text
        ok(os.path.exists(os.path.join(hd, "hf", "index.html")) and skip_ == miss,      #  cards: the next shot's picture held - img / src)
           f"{tpl_['type']} on a shot that found nothing: the build goes on" + (" (template skipped - no picture of its own)" if miss
                                                                               else " (drift / pan it does not take dropped)"))

    # ================================================================ F4
    print("F4 slides vs facades / filmed documents:")
    import numpy as np
    from PIL import Image, ImageDraw, ImageFilter, ImageFont
    import random

    def facade(seed, lit=0.6, win=(16, 24), gap=(10, 14), rot=0.0, blur=1.0, noise=6, night=True, floors_gap=14, x0=120, x1=840):
        """a building filling the frame: a grid of lit windows (night) or dark ones on a wall (day), tilt, blur, grain, JPEG"""
        rnd = random.Random(seed)
        W, Hh, s = 1920, 1080, 2
        im = Image.new("RGB", (W, Hh), (8, 10, 18) if night else (190, 185, 175))
        d = ImageDraw.Draw(im)
        d.rectangle((x0 * s - 20, 80, x1 * s + 20, Hh), fill=(22, 22, 28) if night else (170, 165, 155))
        ww, wh = win; gx, gy = gap[0], floors_gap
        y = 120
        while y + wh * s < Hh - 40:
            x = x0 * s
            while x + ww * s < x1 * s:
                if rnd.random() < lit:
                    if night:
                        v = rnd.randint(150, 255); c = (v, int(v * rnd.uniform(.75, .95)), int(v * rnd.uniform(.45, .8)))
                    else:
                        v = rnd.randint(40, 90); c = (v, v + 10, v + 25)
                    d.rectangle((x, y, x + ww * s, y + wh * s), fill=c)
                x += (ww + gx) * s
            y += (wh + gy) * s
        if rot:
            im = im.rotate(rot, resample=Image.BICUBIC, fillcolor=(8, 10, 18) if night else (150, 180, 220))
        if blur:
            im = im.filter(ImageFilter.GaussianBlur(blur))
        a = np.asarray(im).astype(np.float32) + np.random.default_rng(seed).normal(0, noise, (Hh, W, 3))
        im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
        bb = io.BytesIO(); im.save(bb, "JPEG", quality=70)
        return Image.open(io.BytesIO(bb.getvalue())).convert("RGB").resize((960, 540))

    cases = [dict(lit=lit, rot=rot, win=win, gap=gap, night=night, floors_gap=gap[1]) for lit in (1.0, 0.8, 0.6, 0.4) for rot in (0, 2, 5)
             for win, gap in (((16, 24), (10, 14)), ((10, 14), (8, 10)), ((24, 36), (20, 20))) for night in (True, False)]
    bad = [kw for kw in cases if G._slide_frame(facade(1, **kw))[0]]
    ok(not bad, f"0 of {len(cases)} synthetic facades (night / day, 40-100 % lit, 0-5 deg tilt, blur, grain) read as a slide "
                f"(it was 36){': ' + str(bad[:2]) if bad else ''}")

    def push_in(im, path, secs=12, z="1+0.0004*on"):
        png = path + ".png"
        im.resize((1920, 1080)).save(png)
        ff("-loop", "1", "-i", png, "-vf", f"zoompan=z='{z}':d={secs * 30}:s=1280x720:fps=30", "-t", str(secs), "-c:v", "libx264",
           "-preset", "veryfast", "-pix_fmt", "yuv420p", path)
        return path

    FILES = {}
    hotel = "the hotel towers over the city at night"
    for i, kw in enumerate((dict(lit=0.8, night=True), dict(lit=1.0, night=True, win=(10, 14), gap=(8, 10), floors_gap=10),
                            dict(lit=1.0, night=False))):
        p = push_in(facade(1, **kw), os.path.join(TMP, f"facade{i}.mp4"), z="1+0.0015*on")
        FILES[f"facade{i}"] = p
        ok(G.slide_reason(p, hotel) is None, f"a facade push-in is footage, not a slide ({kw})")

    def facade2(seed, wall, sky, win=(14, 20), gapx=10, gapy=12, curtains=True, mullion=True, blur=0.8, day=False, pool=0.0):
        """the 2026-10-26 verifier's harder facades: lit windows of different brightness cut by curtains / transom bars / mullions,
        some double (rows that do not line up), a pool of light over a wall that is not near-black, soft focus, grain, JPEG"""
        rnd = random.Random(seed)
        W, Hh, s = 1920, 1080, 2
        im = Image.new("RGB", (W, Hh), sky); d = ImageDraw.Draw(im)
        d.rectangle((60 * s - 20, 40 * s, 900 * s + 20, Hh), fill=wall)
        ww, wh = win
        y = 40 * s + 30
        while y + wh * s < Hh - 20:
            x = 60 * s
            while True:
                wc = ww * (2 if rnd.random() < 0.15 else 1)
                if x + wc * s >= 900 * s:
                    break
                if rnd.random() < 0.8:
                    if day:
                        b = rnd.randint(30, 80); c = (b, b + 8, b + 20)
                    else:
                        b = rnd.randint(170, 255); c = (b, int(b * rnd.uniform(.75, .95)), int(b * rnd.uniform(.45, .8)))
                    X0, Y0, X1, Y1 = x, y, x + wc * s, y + wh * s
                    d.rectangle((X0, Y0, X1, Y1), fill=c)
                    if curtains:                                # drapes from the left / right, tied back: a slanted edge
                        cc = (150, 145, 135) if day else tuple(int(v * 0.35) for v in c)
                        for side in (0, 1):
                            if rnd.random() < 0.6:
                                ft, fb = rnd.uniform(0.1, 0.45) * (X1 - X0), rnd.uniform(0.0, 0.25) * (X1 - X0)
                                d.polygon([(X0, Y0), (X0 + ft, Y0), (X0 + fb, Y1), (X0, Y1)] if side == 0 else
                                          [(X1, Y0), (X1 - ft, Y0), (X1 - fb, Y1), (X1, Y1)], fill=cc)
                    if mullion and rnd.random() < 0.7:          # a transom bar (+ a mullion): an E / U shape, not a block
                        ty = Y0 + (Y1 - Y0) * rnd.uniform(0.25, 0.4)
                        d.rectangle((X0 + 3, ty, X1 - rnd.randint(3, 9), ty + 3), fill=wall)
                        if rnd.random() < 0.5:
                            d.rectangle(((X0 + X1) // 2 - 1, ty, (X0 + X1) // 2 + 1, Y1 - rnd.randint(4, 12)), fill=wall)
                x += (wc + gapx) * s
            y += (wh + gapy) * s
        a = np.asarray(im.filter(ImageFilter.GaussianBlur(blur))).astype(np.float32)
        if pool:
            yy, xx = np.mgrid[0:Hh, 0:W].astype(np.float32)
            cx, cy = rnd.uniform(.2, .8), rnd.uniform(.2, .8)
            a *= (1 + pool * (1 - 2 * np.sqrt((xx / W - cx) ** 2 + (yy / Hh - cy) ** 2)))[..., None]
        a += np.random.default_rng(seed).normal(0, 3, a.shape)
        bb = io.BytesIO(); Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).resize((960, 540)).save(bb, "JPEG", quality=75)
        return Image.open(io.BytesIO(bb.getvalue())).convert("RGB")

    LIGHTS = {"deep night": ((22, 22, 28), (8, 10, 18)), "floodlit night": ((70, 58, 45), (8, 10, 18)),
              "dusk": ((45, 46, 58), (20, 34, 78)), "blue hour": ((36, 40, 60), (24, 44, 100)), "day": ((175, 168, 155), (150, 185, 225))}
    cases = [(light, win, gx, gy, cur, pool, blur) for light in LIGHTS for win, gx, gy in (((14, 20), 10, 12), ((18, 26), 12, 14))
             for cur in (True, False) for pool, blur in ((0.0, 0.8), (0.3, 2.0))]
    bad = [c[:2] for i, c in enumerate(cases)
           if G._slide_frame(facade2(i, *LIGHTS[c[0]], win=c[1], gapx=c[2], gapy=c[3], curtains=c[4], pool=c[5], blur=c[6],
                                     day=c[0] == "day"))[0]]
    ok(not bad, f"0 of {len(cases)} harder facades (curtains, transom bars, double windows, light pools, soft focus; deep night, "
                f"floodlit, dusk, blue hour, day) read as a slide (HEAD 1f7d9b0: 34-43 of 72 floodlit){': ' + str(bad[:3]) if bad else ''}")
    p = push_in(facade2(7, *LIGHTS["dusk"], win=(18, 26), gapx=12, gapy=14, pool=0.15, blur=2.0), os.path.join(TMP, "facade_dusk.mp4"),
                z="1+0.0008*on")
    ok(G.slide_reason(p, hotel) is None, "...and a dusk facade push-in (curtains, a light pool, soft focus) is footage")

    def hollow(seed, wall, sky, shape):
        """a regular grid of lit window FRAMES around dark panes (blinds down) - not solid blobs: the grid rule"""
        rnd = random.Random(seed)
        im = Image.new("RGB", (1920, 1080), sky); d = ImageDraw.Draw(im)
        d.rectangle((100, 60, 1820, 1080), fill=wall)
        for y in range(100, 1020, 76):
            for x in range(140, 1760, 68):
                if rnd.random() < 0.85:
                    b = rnd.randint(170, 255)
                    d.rectangle((x, y, x + 44, y + 60), fill=(b, int(b * .85), int(b * .6)))
                    d.rectangle((x + 6, y + 6, x + 38, y + (54 if shape == "frame" else 60)), fill=wall)
        a = np.asarray(im.filter(ImageFilter.GaussianBlur(0.8))).astype(np.float32) + np.random.default_rng(seed).normal(0, 3, (1080, 1920, 3))
        return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).resize((960, 540))

    hs = [hollow(i, *LIGHTS[l], sh) for i, (l, sh) in enumerate((("deep night", "frame"), ("floodlit night", "arch"), ("dusk", "frame")))]
    ok(not any(G._slide_frame(im)[0] for im in hs), "0 of 3 grids of lit window frames (hollow, not blobs) read as a slide (957774d: all)")

    def font(sz, bold=True):
        for p in ((os.path.join(ROOT, "library", "fonts", "Montserrat-Bold.ttf"), r"C:\Windows\Fonts\arialbd.ttf",
                   "/System/Library/Fonts/Supplemental/Arial Bold.ttf", "/Library/Fonts/Arial.ttf") if bold else
                  (os.path.join(ROOT, "library", "fonts", "Montserrat-Medium.ttf"), r"C:\Windows\Fonts\arial.ttf",
                   "/System/Library/Fonts/Supplemental/Arial.ttf", "/Library/Fonts/Arial.ttf")):
            if os.path.exists(p):
                return ImageFont.truetype(p, sz)
        return ImageFont.load_default()

    def grad(c0, c1, horiz=False, radial=False, w=1920, h=1080):
        yy = np.linspace(0, 1, h)[:, None, None]; xx = np.linspace(0, 1, w)[None, :, None]
        t = np.sqrt((xx - .5) ** 2 + (yy - .5) ** 2) * 1.4 if radial else (xx if horiz else yy) + 0 * xx + 0 * yy
        c0, c1 = np.array(c0, float), np.array(c1, float)
        return Image.fromarray((c0 + (c1 - c0) * np.clip(t, 0, 1)).astype(np.uint8))

    ITEMS = ["Corona discharge at high voltage", "Resistive heating of conductors", "Dielectric losses in cables",
             "Skin effect at higher frequencies", "Reactive power flow", "Bundled conductors reduce corona", "Line sag and temperature",
             "Insulator leakage current", "Harmonics from converters"]

    def bullets(bg, ink=(245, 245, 250), n=7):
        im = bg.copy(); d = ImageDraw.Draw(im)
        d.text((100, 70), "Transmission Line Losses", font=font(78), fill=ink)
        for i, t in enumerate(ITEMS[:n]):
            d.text((140, 230 + i * 92), "- " + t, font=font(48, False), fill=ink)
        return im

    slides = {"gradient blue": bullets(grad((20, 60, 140), (50, 120, 220)), n=9),
              "gradient blue strong": bullets(grad((5, 20, 60), (60, 140, 230))),
              "gradient teal sideways": bullets(grad((10, 90, 100), (40, 170, 160), horiz=True), n=6),
              "radial dark": bullets(grad((60, 20, 80), (10, 5, 30), radial=True), n=6),
              "gradient light": bullets(grad((250, 250, 255), (200, 215, 240)), ink=(20, 20, 40)),
              "flat white": bullets(Image.new("RGB", (1920, 1080), (255, 255, 255)), ink=(20, 20, 30), n=6),
              "flat dark blue": bullets(Image.new("RGB", (1920, 1080), (18, 28, 60)), n=6),
              "black (a night-dark background)": bullets(Image.new("RGB", (1920, 1080), (0, 0, 0)), n=6)}
    for name, im in slides.items():
        p = push_in(im, os.path.join(TMP, "slide_" + re.sub(r"\W+", "_", name) + ".mp4"), secs=6)
        FILES["slide " + name] = p
        why = G.slide_reason(p, "power lines high voltage")
        ok(why and why.startswith("slide / text card"), f"a made-up slide is still caught: {name}")

    # the dark student decks HEAD 1f7d9b0 let through (its near-black rule wanted a smooth background): a photo box, a dark texture,
    # a starfield behind the text; and heavy fonts (Archivo Black, Anton: solid letters, but one ink set close together)
    def photo(w, h, seed=3):
        """a made-up photo (no file needed): soft light and shade, shapes, grain"""
        r = np.random.default_rng(seed)
        im = Image.fromarray(r.uniform(20, 235, (6, 8, 3)).astype(np.uint8)).resize((w, h), Image.BICUBIC)
        d = ImageDraw.Draw(im)
        for _ in range(14):
            x, y, s = int(r.uniform(0, w)), int(r.uniform(0, h)), int(r.uniform(20, w / 3))
            d.ellipse((x, y, x + s, y + s * 0.7), fill=tuple(int(v) for v in r.uniform(0, 255, 3)))
        a = np.asarray(im.filter(ImageFilter.GaussianBlur(3))).astype(np.float32) + r.normal(0, 6, (h, w, 3))
        return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))

    def dark(kind):
        if kind == "texture":                          # a dark template with a fine texture (chalkboard / dark marble)
            a = np.random.default_rng(1).normal(14, 5, (270, 480))
            t = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).resize((1920, 1080), Image.BICUBIC).filter(ImageFilter.GaussianBlur(1.5))
            return Image.merge("RGB", (t, t, t))
        im = Image.new("RGB", (1920, 1080), {"black": (0, 0, 0), "charcoal": (24, 24, 24), "stars": (4, 6, 14)}[kind])
        if kind == "stars":
            d = ImageDraw.Draw(im); r = random.Random(3)
            for _ in range(900):
                x, y, b, s = r.randrange(1920), r.randrange(1080), r.randint(60, 200), r.choice((1, 1, 2))
                d.ellipse((x, y, x + s, y + s), fill=(b, b, b))
        return im

    def ttf(name, sz):
        p = os.path.join(ROOT, "library", "fonts", name)
        return ImageFont.truetype(p, sz) if os.path.exists(p) else font(sz)

    def deck_names(bg, f="Montserrat-Medium.ttf", tf="Montserrat-Bold.ttf", ink=(240, 240, 240)):
        """the member's incident: group members + student IDs"""
        im = bg.copy(); d = ImageDraw.Draw(im)
        d.text((120, 70), "GROUP 3 - POWER LINES", font=ttf(tf, 76), fill=ink)
        for i, (n, sid) in enumerate((("MUHAMMAD AIMAN BIN AHMAD", "08DEP21F1001"), ("NUR AISYAH BINTI ROSLAN", "08DEP21F1014"),
                                      ("AHMAD FARHAN BIN ZAKARIA", "08DEP21F1027"), ("SITI NURHALIZA BINTI OMAR", "08DEP21F1033"),
                                      ("MOHD HAFIZ BIN ISMAIL", "08DEP21F1042"))):
            d.text((140, 240 + i * 100), n, font=ttf(f, 50), fill=ink)
            d.text((1320, 240 + i * 100), sid, font=ttf(f, 50), fill=ink)
        return im

    def deck_bullets(bg, n=6, f=None, with_photo=True):
        im = bullets(bg, n=n) if f is None else bg.copy()
        if f is not None:
            d = ImageDraw.Draw(im)
            d.text((100, 70), "Transmission Line Losses", font=ttf(f, 78), fill=(240, 240, 240))
            for i, t in enumerate(ITEMS[:n]):
                d.text((140, 230 + i * 92), "- " + t, font=ttf(f, 48), fill=(240, 240, 240))
        if with_photo:
            im.paste(photo(660, 500), (1180, 260))
        return im

    decks = {"black, bullets + a photo": deck_bullets(dark("black")), "charcoal, bullets + a photo": deck_bullets(dark("charcoal")),
             "starfield, bullets + a photo": deck_bullets(dark("stars")), "dark texture, names + student IDs": deck_names(dark("texture")),
             "black, names + student IDs in Archivo Black": deck_names(dark("black"), "ArchivoBlack-Regular.ttf", "ArchivoBlack-Regular.ttf"),
             "navy, bullets in Anton": deck_bullets(Image.new("RGB", (1920, 1080), (18, 28, 60)), f="Anton-Regular.ttf", with_photo=False)}
    for name, im in decks.items():
        p = push_in(im, os.path.join(TMP, "deck_" + re.sub(r"\W+", "_", name) + ".mp4"), secs=6)
        why = G.slide_reason(p, "power lines carry electricity across the country")
        ok(why and why.startswith("slide / text card"), f"a dark / heavy-font student deck is caught: {name}")
    for l in ("the hackers broke into the network", "the attackers leaked the files online", "a scam on the internet"):
        ok(G.DOC_WORDS.search(l), f"a text-on-screen clip (a hacker code-screen loop reads as a text card) is kept for '{l}'")
    for l in ("the treaty was signed in 1648", "the Constitution was ratified", "the Declaration of Independence", "a medieval manuscript",
              "the royal charter", "an ancient scroll", "an old map of the city", "a birth certificate", "his passport was stamped",
              "a letter from the front", "the newspaper reported it", "the Magna Carta"):
        ok(G.DOC_WORDS.search(l) and G.slide_reason(FILES["slide flat white"], l) is None, f"a filmed document is kept for '{l}'")
    ok(not G.DOC_WORDS.search(hotel) and not G.DOC_WORDS.search("power lines high voltage"), "...not for lines that name no document")

    deck = FILES["slide flat white"]
    ok(not G._text_lines(np.asarray(hs[0].convert("L").resize((G.SLIDE_W, 540)), dtype=np.uint8)),
       "the lit window frames give no line of text (each row lines up with the next: a grid)")
    ok(G.slide_ban(deck, "Power lines valley drone footage 4K", "power lines") is None,
       "a deck seen by the pixel test alone (normal title, no picture check): not left for the whole run")
    ok((G.slide_ban(deck, "HIGH VOLTAGE IN TRANSMISSION LINES - DET30053 POWER SYSTEM", "power lines") or "").startswith("title:"),
       "...left for the run when its title looked like school material")
    _sp = G.slide_prob
    try:
        G.slide_prob = lambda path, ws=None, lt="": (0.2, None)
        ok((G.slide_ban(deck, "Power lines valley", "power lines") or "").startswith("picture check"), "...or when SigLIP agrees (0.20)")
        G.slide_prob = lambda path, ws=None, lt="": (0.01, None)
        ok(G.slide_ban(deck, "Power lines valley", "power lines") is None, "...not when SigLIP disagrees (0.01)")
    finally:
        G.slide_prob = _sp

    # the real shot loop with a fake search + download: a facade clip is taken; a deck is tried last / dropped
    GOOD = os.path.join(TMP, "good.mp4")
    ff("-f", "lavfi", "-i", "testsrc2=size=1280x720:rate=30", "-t", "14", "-c:v", "libx264", "-preset", "veryfast", "-pix_fmt", "yuv420p", GOOD)
    FILES["good01"] = FILES["good02"] = GOOD
    FILES["deck01"] = push_in(slides["flat white"], os.path.join(TMP, "deck14.mp4"), secs=14)
    FILES["still01"] = os.path.join(TMP, "still14.mp4")             # a still slide posing as a video (no motion at all)
    slides["flat white"].resize((1280, 720)).save(os.path.join(TMP, "still.png"))
    ff("-loop", "1", "-i", os.path.join(TMP, "still.png"), "-t", "14", "-r", "30", "-c:v", "libx264", "-preset", "veryfast",
       "-pix_fmt", "yuv420p", FILES["still01"])
    FILES["hotel01"] = push_in(facade(1, lit=0.8, night=True), os.path.join(TMP, "hotel14.mp4"), secs=14, z="1+0.0005*on")
    got = []

    def fake_dl(vid, dest, start, dur, total=0, tell=None):
        got.append(vid)
        shutil.copy(FILES[vid], dest)
        return {"title": vid, "uploader": "Someone", "license": "Creative Commons Attribution license (reuse allowed)"}

    def dry(slug, shots, hits, extra=None):
        d = os.path.join(TMP, "projects", slug)
        os.makedirs(d, exist_ok=True)
        json.dump({"subject": "", "photo_every": 0, **(extra or {}), "shots": shots}, open(os.path.join(d, "plan.json"), "w", encoding="utf-8"))
        json.dump({"duration": shots[-1]["start"] + 10.0}, open(os.path.join(d, "words.json"), "w", encoding="utf-8"))
        got.clear(); SAID.clear()
        _s, _dl, _gap = fetch._yt_search, fetch.yt_download, fetch.SEARCH_GAP_S
        fetch._yt_search = lambda q, limit=8, cc=True, own_login=True: [dict(h) for h in hits]
        fetch.yt_download, fetch.SEARCH_GAP_S = fake_dl, 0
        os.chdir(TMP)
        try:
            with contextlib.redirect_stdout(io.StringIO()):
                fetch._fetch(slug)
        finally:
            os.chdir(ROOT)
            fetch._yt_search, fetch.yt_download, fetch.SEARCH_GAP_S = _s, _dl, _gap
        return json.load(open(os.path.join(d, "sources.json"), encoding="utf-8")), list(SAID)

    reg, said = dry("hotel", [{"id": 1, "kind": "video", "start": 0, "text": hotel, "queries": ["hotel at night"]}],
                    [{"id": "hotel01", "title": "Hotel at night 4K", "duration": 58}])
    ok(reg.get("1", {}).get("id") == "hotel01", "the real shot loop takes the facade clip for a hotel-at-night line (it was refused as a slide)")
    two = [{"id": 1, "kind": "video", "start": 0, "text": "high voltage power lines cross the valley", "queries": ["power lines valley"]},
           {"id": 2, "kind": "video", "start": 10, "text": "the power lines run on over the valley", "queries": ["power lines valley"]}]
    hits = [{"id": "still01", "title": "Power lines valley drone footage 4K timelapse", "duration": 58},
            {"id": "deck01", "title": "Power lines valley drone footage 4K", "duration": 58},
            {"id": "good01", "title": "Power lines in the valley 4K", "duration": 58},
            {"id": "good02", "title": "Power lines over the valley 4K footage", "duration": 58}]
    reg, said = dry("later", two, hits)
    ok(got.count("deck01") == 1 and reg["1"]["id"].startswith("good") and reg["2"]["id"].startswith("good")
       and any("tried last for the next shots" in s for s in said) and any(re.search(r"shot 2: search .*1 slide-like earlier tried last", s) for s in said),
       f"pixel test alone: the deck is downloaded once, then tried last for shot 2 - not dropped ({got})")
    ok(got.count("still01") == 1 and any("a still picture: left for this run" in s for s in said)
       and any(re.search(r"shot 2: search .*dropped: 1 slides / a still picture earlier", s) for s in said),
       "a still slide (no motion at all) is still left for the whole run - the still-picture rule, as before")
    ok(any(re.search(r"shot 2: search .*1 slides / a still picture earlier.*1 slide-like earlier tried last - remembered from an "
                     r"earlier search, no new YouTube search", s) for s in said)
       and os.path.exists(os.path.join(TMP, "projects", "later", "searches.json")),
       "footage fetch speed: shot 2's search comes from the run's memory (no 2nd search) and the same slide / still rules still "
       "run on its hits")
    _ban = G.slide_ban
    G.slide_ban = lambda path, title="", line_text="": "picture check: slide 0.20"
    try:
        reg, said = dry("ban", two, hits)
    finally:
        G.slide_ban = _ban
    ok(got.count("deck01") == 1 and any("picture check: slide 0.20: left for this run" in s for s in said)
       and any(re.search(r"shot 2: search .*dropped: 2 slides / a still picture earlier", s) for s in said),
       "SigLIP agrees: the deck is left for the whole run (dropped from shot 2's hits)")
    three = two + [{"id": 3, "kind": "video", "start": 20, "text": "the power lines hum over the valley", "queries": ["power lines valley"]}]
    reg, said = dry("twice", three, [{"id": "deck01", "title": "Power lines valley drone footage 4K", "duration": 58}])
    ok(got.count("deck01") == 2 and any("slide-like at 2 moments: left for this run" in s for s in said)
       and any(re.search(r"shot 3: search .*dropped: 1 slides / a still picture earlier", s) for s in said),
       f"pixel test alone, the only hit: refused at 2 moments (shots 1 and 2) = a deck, left for the run - 2 downloads, not one a shot ({got})")
    # F3c in the real shot loop: a commentary plan downloads only the official upload; a plan the planner said no to stays b-roll
    FILES["fan01"] = FILES["off01"] = FILES["truck01"] = GOOD
    _wi, _ls = fetch.web_image, fetch.local_stock
    fetch.web_image = lambda *a, **k: None                      # no web search in a dry run
    try:
        doom = [{"id": 1, "kind": "video", "start": 0, "text": "Doctor Doom rules Latveria", "queries": ["Doctor Doom Fantastic Four trailer"]}]
        hits = [{"id": "fan01", "title": "Fantastic Four Doctor Doom final fight", "channel": "Disney Lover 2005", "duration": 58},
                {"id": "off01", "title": "The Fantastic Four: First Steps | Official Trailer", "channel": "Marvel Entertainment", "duration": 58}]
        reg, said = dry("doom", doom, hits, {"commentary": True, "any_license": True})
        # (2026-11-17, the owner's decision: a commentary video takes the work's scenes from any upload - the fan re-upload of the
        # scene is no longer refused; the official channel still goes first - tools/commentary_reupload_selftest.py)
        ok(reg["1"].get("id") == "off01" and got == ["off01"] and not any("not an official upload of the work" in x for x in said),
           f"commentary plan: the studio's trailer is used first - the fan re-upload of the scene waits behind it, no longer "
           f"refused ({got})")
        FILES["ben01"] = FILES["mcm01"] = FILES["fbox01"] = GOOD
        mcm = [{"id": 1, "kind": "video", "start": 0, "text": "Julian McMahon played Doom in Fantastic Four in 2005",
                "queries": ["Doctor Doom Julian McMahon Fantastic Four 2005 scene"]}]
        hits = [{"id": "ben01", "title": 'FANTASTIC FOUR Clip - "Ben Becomes Human" (2005)', "channel": "JoBlo Movie Clips",
                 "channel_is_verified": True, "duration": 305},
                {"id": "fbox01", "title": "Victor Von Doom's Arm Mutation Scene | Fantastic Four (2005) 4K HDR Movie Clip",
                 "channel": "Filmey Box", "channel_is_verified": True, "duration": 108},
                {"id": "mcm01", "title": "All VICTOR VON DOOM Scenes in FANTASTIC FOUR (2005) Julian McMahon - Part One",
                 "channel": "JoBlo Superheroes", "channel_is_verified": True, "duration": 599}]
        reg, said = dry("mcm", mcm, hits, {"commentary": True, "any_license": True})
        rp_ = os.path.join(TMP, "projects", "mcm", "rejected.jsonl")
        rej = open(rp_, encoding="utf-8").read() if os.path.exists(rp_) else ""
        # (2026-11-17: the re-upload of the scene - Filmey Box - is no longer refused, it waits behind the official channels; a
        # refused upload's channel is still named in rejected.jsonl: the RDR checks below)
        ok(reg["1"].get("id") == "mcm01" and got == ["mcm01"] and "Filmey Box" not in rej,
           f"the official clip naming Doom AND the 2005 film is used (not 'Ben Becomes Human'), before the re-upload that names more "
           f"of the line's words ({got})")
        fetch.local_stock = lambda *a, **k: None
        truck = [{"id": 1, "kind": "video", "start": 0, "text": "the truck tows a trailer and its variants",
                  "queries": ["pickup truck towing trailer"]}]
        reg, said = dry("truck", truck, [{"id": "truck01", "title": "Pickup truck towing a trailer 4K", "channel": "Drone Pilot",
                                          "duration": 58}], {"commentary": False, "any_license": False})
        ok(reg["1"].get("id") == "truck01" and not any("commentary video" in x for x in said),
           'plan "commentary": false: ordinary b-roll (a stock-titled clip) is used, no commentary rules')
        # 2026-11-15 (bug mwgsmu8p): yt-dlp's search answer on a member's PC (probably its lockupViewModel parser, with the login)
        # carried id / title / duration and at most the channel id - no channel, no uploader: even Rockstar Games' own uploads were
        # refused as "channel 'None' is not an official one" (3668 rows, 68 of 172 shots became cards). The video's own lookup
        # (stubbed here: no YouTube) names the channel now - one lookup per channel a run, a bounded number per search, its own reason
        # when it fails
        import yt_dlp.version as YV
        RS, FAN = "UCmadeUpRockstarChannel0", "UCmadeUpFanChannel000000"   # (made-up channel ids)
        who = {"F63h3v9QV7w": ("Rockstar Games", RS, True), "rdr2gameplay": ("Rockstar Games", RS, True),
               "rdr2fan4k": ("RDR Fan Uploads", FAN, None)}
        looked, _lk2 = [], fetch._lookup

        def fake_lookup(vid):                                   # the video's own yt-dlp lookup, as _lookup returns it
            looked.append(vid)
            if vid not in who:
                raise RuntimeError(f"ERROR: [youtube] {vid}: Video unavailable")
            ch, cid, ver = who[vid]
            return {"id": vid, "url": "http://127.0.0.1:9/videoplayback", "channel": ch, "uploader": ch, "channel_id": cid,
                    "uploader_id": "@" + ch.replace(" ", ""), "channel_is_verified": ver}

        q_rdr = "Red Dead Redemption 2 official trailer"
        rdr = [{"id": 1, "kind": "video", "start": 0, "text": "Arthur Morgan rides out in the second trailer", "queries": [q_rdr]},
               {"id": 2, "kind": "video", "start": 10, "text": "the gang hides out in the snowy mountains", "queries": [q_rdr]}]
        flat = [{"id": "rdr2breakdown", "title": "Red Dead Redemption 2 Official Trailer 2 Breakdown", "duration": 600},
                {"id": "rdr2fan4k", "title": "Red Dead Redemption 2 Official Trailer 2 (4K 60FPS)", "duration": 160, "channel_id": FAN},
                {"id": "F63h3v9QV7w", "title": "Red Dead Redemption 2: Official Trailer #2", "duration": 158, "channel_id": RS,
                 "uploader_id": "@RockstarGames"},
                {"id": "rdr2gameplay", "title": "Red Dead Redemption 2: Official Gameplay Video", "duration": 300, "channel_id": RS},
                {"id": "rdr2gone", "title": "Red Dead Redemption 2 Official Trailer", "duration": 150}]
        for h in flat:
            FILES[h["id"]] = GOOD
        fetch._lookup = fake_lookup
        try:
            reg, said = dry("rdr", rdr, flat, {"commentary": True, "any_license": True})
        finally:
            fetch._lookup = _lk2
        rej = open(os.path.join(TMP, "projects", "rdr", "rejected.jsonl"), encoding="utf-8").read()
        ok(reg.get("1", {}).get("id") == "F63h3v9QV7w" and reg.get("2", {}).get("id") == "rdr2gameplay",
           f"flat commentary hits with only id / title / duration (+ channel id): 'Red Dead Redemption 2: Official Trailer #2' is "
           f"used once its lookup names 'Rockstar Games' (it was refused as channel 'None'), Rockstar's gameplay video for shot 2 "
           f"({reg.get('1', {}).get('id')}, {reg.get('2', {}).get('id')})")
        ok(looked.count("F63h3v9QV7w") + looked.count("rdr2gameplay") == 1 and looked.count("rdr2fan4k") == 1
           and "rdr2breakdown" not in looked,
           f"one lookup per channel id per run: Rockstar's 2 uploads over 2 shots (the 2nd shot's hits from the run's search memory) "
           f"cost ONE lookup, the fan channel's one; a title the rules refuse ('Breakdown') costs none ({looked})")
        ok("Red Dead Redemption 2 Official Trailer [no channel name]" in rej and "no channel name in YouTube's answer" in rej
           and "'None'" not in rej and "[None" not in rej and "[RDR Fan Uploads]" in rej
           and "on a channel that is not the work's own" in rej and "not an official one" not in rej,   # (2026-11-18 review: the real reason)
           "a failed lookup is refused with its own reason in rejected.jsonl ('no channel name in YouTube's answer'), never as "
           "\"channel 'None'\"; a looked-up fan channel is named")
        note = [x for x in said if "without channel names" in x]
        ok(len(note) == 1 and f"yt-dlp {YV.__version__}" in note[0] and "login" in note[0],
           f"said once in the run (both searches came without channel names), with the yt-dlp version and the YouTube login ({note})")
        back = fetch._Found.load(os.path.join(TMP, "projects", "rdr", "searches.json")).get((q_rdr, False)) or []
        f63 = next((h for h in back if h.get("id") == "F63h3v9QV7w"), {})
        ok(f63.get("channel_id") == RS and f63.get("uploader_id") == "@RockstarGames"
           and {"channel_id", "uploader_id"} <= set(fetch._Found.KEEP),
           f"channel_id and uploader_id survive a round trip through searches.json (_Found.KEEP) ({f63})")
        cap = getattr(fetch, "CHANNEL_LOOKUPS", 6)
        many = [{"id": f"rdr2up{k:02d}", "title": f"Red Dead Redemption 2 - Official Trailer {k}", "duration": 150}
                for k in range(cap + 3)]
        many.append({"id": "rdr2rsnamed", "title": "Red Dead Redemption 2 | Official Launch Trailer", "channel": "Rockstar Games",
                     "duration": 150})
        who.update({h["id"]: (f"Upload Channel {k}", None, None) for k, h in enumerate(many[:-1])})
        for h in many:
            FILES[h["id"]] = GOOD
        looked.clear()
        fetch._lookup = fake_lookup
        try:
            reg, said = dry("rdrcap", rdr[:1], many, {"commentary": True, "any_license": True})
        finally:
            fetch._lookup = _lk2
        rej = open(os.path.join(TMP, "projects", "rdrcap", "rejected.jsonl"), encoding="utf-8").read()
        ok(looked == [h["id"] for h in many[:cap]] and reg.get("1", {}).get("id") == "rdr2rsnamed"
           and rej.count("not looked up") == 3,
           f"the lookups per search are bounded: the first {cap} hits with no channel name are looked up (each one a YouTube "
           f"request), the other 3 refused as not looked up; a hit that carries its channel name costs none ({looked})")
        # 2026-11-15, the review of that fix: the REAL _lookup, with a fake yt-dlp (yt_dlp.YoutubeDL answers from a script - no
        # socket, no YouTube). The stubbed lookup above kept nothing in _LOOK, so what a run keeps between searches went untested
        import yt_dlp
        from yt_dlp.utils import DownloadError
        calls, script = [], {}                                  # the lookups sent to "YouTube" (video ids); video id -> its answers

        class FakeYDL:                                          # (its answers in order, the last one again and again)
            def __init__(self, opts=None):
                self.opts = opts or {}

            def __enter__(self):
                return self

            def __exit__(self, *a):
                return False

            def extract_info(self, url, download=False, **k):
                vid = url.split("v=")[-1]
                calls.append(vid)
                seq = script.get(vid) or [DownloadError(f"ERROR: [youtube] {vid}: Video unavailable")]
                out = seq.pop(0) if len(seq) > 1 else seq[0]
                if isinstance(out, BaseException):
                    raise out
                return dict(out)

        def page(vid, ch="Rockstar Games", cid=None, ver=True):   # the video's own page, as yt-dlp's lookup reads it
            return {"id": vid, "title": vid, "url": "http://127.0.0.1:9/videoplayback", "channel": ch, "uploader": ch,
                    "channel_id": cid, "uploader_id": "@" + ch.replace(" ", ""), "channel_is_verified": ver}

        def fails(vid, why):
            return DownloadError(f"ERROR: [youtube] {vid}: {why}")

        def rows(slug_):
            p_ = os.path.join(TMP, "projects", slug_, "rejected.jsonl")
            return open(p_, encoding="utf-8").read() if os.path.exists(p_) else ""

        BOTQ = "Sign in to confirm you're not a bot. Use --cookies-from-browser or --cookies for the authentication."
        com = {"commentary": True, "any_license": True}
        gta = [{"id": k + 1, "kind": "video", "start": 10.0 * k, "text": t, "queries": ["Grand Theft Auto VI official trailer"]}
               for k, t in enumerate(("Lucia drives through Vice City in the second trailer", "Jason looks out over the Leonida Keys",
                                      "the two of them run from the police in the trailer"))]
        _ydl, _ck, _cb, _nok, _lbad = yt_dlp.YoutubeDL, fetch.COOKIES_TXT, fetch.COOKIES_BROWSER, fetch._net_ok, dict(fetch._LOGIN_BAD)
        yt_dlp.YoutubeDL, fetch.COOKIES_TXT, fetch.COOKIES_BROWSER = FakeYDL, os.path.join(TMP, "no-cookies.txt"), ""
        fetch._net_ok = lambda timeout=5.0: True                # (a shot that ends as a card asks whether the internet answers)
        fetch._LOGIN_BAD.clear()
        try:
            # (1) a bot check KEPT for the run (_LOOK 'bot': an earlier search met it) on the hit that ranks first is that hit's own
            # failure - it ended every other lookup of each later search ("not looked up: 6 lookups per search", no request made),
            # so the Rockstar uploads after it were refused and the shot became a card
            fetch._LOOK[("gta6botvid1", netproxy.proxy())] = "bot"
            script.update({"gta6botvid1": [fails("gta6botvid1", BOTQ)], "gta6rsup001": [page("gta6rsup001")],
                           "gta6rsup002": [page("gta6rsup002")]})
            flat = [{"id": "gta6botvid1", "title": "Grand Theft Auto VI: Official Trailer 2", "duration": 166},
                    {"id": "gta6rsup001", "title": "Grand Theft Auto VI - Official Trailer 2", "duration": 166},
                    {"id": "gta6rsup002", "title": "Grand Theft Auto VI - Official Trailer 1", "duration": 91}]
            for h in flat:
                FILES[h["id"]] = GOOD
            calls.clear()
            reg, said = dry("gtabot", gta[:1], flat, com)
            rej = rows("gtabot")
            ok(reg.get("1", {}).get("id") == "gta6rsup001" and calls == ["gta6rsup001", "gta6rsup002"]
               and "not looked up" not in rej and "bot check on this video earlier" in rej
               and any("(2 new lookup(s))" in x for x in said),
               f"a bot check kept from an earlier search on the hit that ranks first ends no other lookup: the Rockstar uploads "
               f"after it are looked up and used, the shot line counts the 2 requests made ({calls}, "
               f"{reg.get('1', {}).get('id') or reg.get('1', {}).get('kind')})")
            # ...a bot check met NOW still ends the search's new lookups (no request after it) - said as such, never as the limit
            # of lookups per search, and the shot line counts the one request made (it said 6)
            script.update({"gta6botvid2": [fails("gta6botvid2", BOTQ)], "gta6rsup003": [page("gta6rsup003")]})
            flat = [{"id": "gta6botvid2", "title": "Grand Theft Auto VI: Official Trailer 2", "duration": 166},
                    {"id": "gta6rsup003", "title": "Grand Theft Auto VI - Official Trailer 1", "duration": 91}]
            for h in flat:
                FILES[h["id"]] = GOOD
            calls.clear()
            reg, said = dry("gtabot2", gta[:1], flat, com)
            rej = rows("gtabot2")
            fetch._BOT["n"] = 0
            ok(calls == ["gta6botvid2"] and "not looked up: YouTube asked for a bot check" in rej and "lookups per search" not in rej
               and any("(1 new lookup(s))" in x for x in said),
               f"a bot check met now ends the search's other lookups, said as such (not as '6 lookups per search'), 1 request "
               f"counted ({calls})")
            # (2) a lookup that failed for a reason that can pass (a 15 s timeout, HTTP 429) is asked again in a later search - kept
            # as failed for the run, it refused Rockstar's trailer in every later shot while a download would still have tried it;
            # one that fails again waits before its next ask (AGAIN_S: never 15-30 s in every search); a video's own answer
            # (removed) is never asked again; a 429 met now ends the search's other lookups (no burst into it)
            timeout = "Unable to download API page: HTTPSConnectionPool(host='www.youtube.com', port=443): Read timed out."
            script.update({"gta6rstime1": [fails("gta6rstime1", timeout), page("gta6rstime1")],
                           "gta6goneyt1": [fails("gta6goneyt1", "Video unavailable. This video has been removed by the uploader")],
                           "gta6rstime2": [fails("gta6rstime2", timeout)],
                           "gta6rs429x1": [fails("gta6rs429x1", "Unable to download webpage: HTTP Error 429: Too Many Requests "
                                                                "(caused by <HTTPError 429: Too Many Requests>)"),
                                           page("gta6rs429x1")],
                           "gta6rsup004": [page("gta6rsup004")]})
            flat = [{"id": "gta6rstime1", "title": "Grand Theft Auto VI: Official Trailer 2", "duration": 166},
                    {"id": "gta6goneyt1", "title": "Grand Theft Auto VI - Official Trailer 2", "duration": 166},
                    {"id": "gta6rstime2", "title": "Grand Theft Auto VI (Official Trailer 2)", "duration": 166},
                    {"id": "gta6rs429x1", "title": "Grand Theft Auto VI | Official Trailer 1", "duration": 166},
                    {"id": "gta6rsup004", "title": "Grand Theft Auto VI - Official Trailer 1", "duration": 166}]
            for h in flat:
                FILES[h["id"]] = GOOD
            calls.clear()
            _ag = getattr(fetch, "AGAIN_S", None)
            fetch.AGAIN_S = 3600                                # (its 2nd failure waits an hour here: shot 3 never asks it)
            try:
                reg, said = dry("gtapass", gta, flat, com)
            finally:
                if _ag is None:
                    del fetch.AGAIN_S
                else:
                    fetch.AGAIN_S = _ag
            rej = rows("gtapass")
            picks = [reg.get(str(k), {}).get("id") for k in (1, 2, 3)]
            ok(picks[1:] == ["gta6rstime1", "gta6rs429x1"] and calls.count("gta6rstime1") == 2 and calls.count("gta6rs429x1") == 2
               and calls.count("gta6goneyt1") == 1 and calls.count("gta6rstime2") == 2,
               f"a lookup that failed for a reason that can pass (a timeout, HTTP 429) is asked again in the next search and its "
               f"official trailer is used (it was refused for the rest of the run); failed again, it waits (2 asks in 3 shots); a "
               f"removed video is asked once ({picks}, {calls})")
            ok(calls[:4] == ["gta6rstime1", "gta6goneyt1", "gta6rstime2", "gta6rs429x1"] and calls.count("gta6rsup004") == 1
               and "not looked up: YouTube answered another lookup of this search with 'too many requests'" in rej,
               f"HTTP 429 met now ends the search's other lookups - the hit after it is looked up in the next search ({calls})")
            # (3) the run's note on hits without channel names names the login of the search that answered: hits remembered from an
            # earlier run's searches.json (its login not known; a search made this run is still said after it, with its own) and
            # hits another lane searched ahead without a login - it named this lane's login (Chrome's) for both
            fetch.COOKIES_BROWSER = "chrome"                    # (this lane's login: an option only - the fake yt-dlp reads no browser)
            q_m1, q_m2 = "Grand Theft Auto VI launch trailer", "Grand Theft Auto VI gameplay trailer"
            script.update({"gta6memo001": [page("gta6memo001")], "gta6memo002": [page("gta6memo002")]})
            flat_m1 = [{"id": "gta6memo001", "title": "Grand Theft Auto VI: Official Launch Trailer", "duration": 166}]
            flat_m2 = [{"id": "gta6memo002", "title": "Grand Theft Auto VI: Official Gameplay Trailer", "duration": 166}]
            for h in flat_m1 + flat_m2:
                FILES[h["id"]] = GOOD
            os.makedirs(os.path.join(TMP, "projects", "gtamemo"), exist_ok=True)
            with open(os.path.join(TMP, "projects", "gtamemo", "searches.json"), "w", encoding="utf-8") as fh:
                json.dump({"searches": [{"q": q_m1, "cc": False, "t": time.time() - 3600, "hits": flat_m1}]}, fh)
            reg, said = dry("gtamemo", [dict(gta[0], queries=[q_m1]), dict(gta[1], queries=[q_m2])], flat_m2, com)
            note = [x for x in said if "without channel names" in x]
            ok(len(note) == 2 and "remembered from an earlier search" in note[0] and "Chrome" not in note[0]
               and f"yt-dlp {YV.__version__}, YouTube login: Chrome's" in note[1]
               and [reg.get(k, {}).get("id") for k in ("1", "2")] == ["gta6memo001", "gta6memo002"],
               f"hits remembered from an earlier run's searches.json: the note says so, not this lane's Chrome login - and the "
               f"first search made this run is still said, with its own login ({note})")
            q_a = "Grand Theft Auto VI reveal trailer"
            script.update({"gta6ahead01": [page("gta6ahead01")]})
            flat_a = [{"id": "gta6ahead01", "title": "Grand Theft Auto VI: Official Reveal Trailer", "duration": 166}]
            FILES["gta6ahead01"] = GOOD
            lane2 = {"id": "selftest-lane-2", "n": 2, "label": "Proxy 2 (made up)", "proxy": "", "cookies": "", "locked": False,
                     "source": "env", "mark": ""}
            lane1 = dict(lane2, id="direct", n=1, label="home internet")
            asked = []                                          # (each search run ahead: its words, own_login, a login in its options?)

            def ahead_search(q, limit=8, cc=True, own_login=None):
                o = fetch._yt_base(own_login)
                asked.append((q, own_login, "cookiefile" in o or "cookiesfrombrowser" in o))
                return [dict(h) for h in flat_a]

            a = fetch._Ahead([(0, (q_a, False))], "selftest")
            _s2, _gap2 = fetch._yt_search, fetch.SEARCH_GAP_S
            fetch._yt_search, fetch.SEARCH_GAP_S = ahead_search, 0
            try:
                a._run(lane2)                                   # (the real search-ahead loop, on this thread: one search on lane 2)
            finally:
                fetch._yt_search, fetch.SEARCH_GAP_S = _s2, _gap2
            a.opener = threading.Thread(target=lambda: None, daemon=True)
            a.opener.start()                                    # (its lane opener never ran here: stop() joins this one instead)
            _st, _lanes = fetch._Ahead.__dict__["start"], netproxy.lanes
            fetch._Ahead.start, netproxy.lanes = (lambda *x, **k: a), (lambda every=False: [lane1, lane2])
            try:
                reg, said = dry("gtaahead", [dict(gta[0], queries=[q_a])], flat_a, com)
            finally:
                fetch._Ahead.start, netproxy.lanes = _st, _lanes
            note = [x for x in said if "without channel names" in x]
            os.chdir(TMP)                                       # (_yt_base falls back to a cookies.txt in the current folder: on a PC
            try:                                                #  with the member's own export in the studio folder it read that one)
                home_o = fetch._yt_base()
            finally:
                os.chdir(ROOT)
            ok(asked == [(q_a, False, False)] and "cookiesfrombrowser" in home_o and a.used == 1 and len(note) == 1
               and "searched ahead on lane 2" in note[0] and "no YouTube login" in note[0] and "Chrome" not in note[0]
               and reg.get("1", {}).get("id") == "gta6ahead01",
               f"hits searched ahead on another lane without a login (this lane has Chrome's): the note names that lane and no "
               f"login - it said 'YouTube login: Chrome's' ({note})")
            # (4) a named hit with no verified mark at all (yt-dlp's newer results format never reads it) whose verdict hangs on the
            # mark gets it from the video's own lookup - Sony Pictures India's own trailer was refused as "not an official one".
            # One lookup per channel id; a hit whose answer did read the mark (the older format: None) costs none
            fetch.COOKIES_BROWSER = ""
            q_sv = "Spider-Man Across the Spider-Verse official trailer"
            SONY, PVA, NFI = "UCmadeUpSonyPicturesIndia", "UCmadeUpPrimeVideoArabia", "UCmadeUpNetflixIndia0000"   # (made up)
            script.update({"spvsony0001": [page("spvsony0001", "Sony Pictures India", SONY, True)],
                           "spvsony0002": [page("spvsony0002", "Sony Pictures India", SONY, True)],
                           "spvprime001": [page("spvprime001", "Prime Video Arabia", PVA, None)]})
            flat = [{"id": "spvsony0001", "title": "SPIDER-MAN: ACROSS THE SPIDER-VERSE - Official Trailer #2 (HD)",
                     "duration": 151, "channel": "Sony Pictures India", "uploader": "Sony Pictures India", "channel_id": SONY},
                    {"id": "spvsony0002", "title": "SPIDER-MAN: ACROSS THE SPIDER-VERSE - Official Trailer (HD)",
                     "duration": 151, "channel": "Sony Pictures India", "uploader": "Sony Pictures India", "channel_id": SONY},
                    {"id": "spvprime001", "title": "Spider-Man: Across the Spider-Verse | Official Trailer | Prime Video Arabia",
                     "duration": 151, "channel": "Prime Video Arabia", "channel_id": PVA},
                    {"id": "spvnflx0001", "title": "Spider-Man: Across the Spider-Verse - Official Trailer 2", "duration": 151,
                     "channel": "Netflix India", "channel_id": NFI, "channel_is_verified": None}]
            for h in flat:
                FILES[h["id"]] = GOOD
            calls.clear()
            reg, said = dry("spvmark", [{"id": 1, "kind": "video", "start": 0, "queries": [q_sv],
                                         "text": "Miles Morales swings through the Spider-Verse in the second trailer"}], flat, com)
            rej = rows("spvmark")
            ok(reg.get("1", {}).get("id") == "spvsony0001" and calls == ["spvsony0001", "spvprime001"]
               and "Sony Pictures India" not in rej and "[Prime Video Arabia]" in rej and "[Netflix India]" in rej
               and rej.count("on a channel that is not the work's own") >= 2 and "not an official one" not in rej,   # (2026-11-18
               #                                       review: a commentary video's refusal says its real reason - the title)
               f"a named hit with no verified mark gets it from a lookup when the mark decides: Sony Pictures India's (verified) "
               f"trailer is used - one lookup for its channel's 2 uploads; Prime Video Arabia (not verified) is refused, and so is "
               f"Netflix India (the older format: its mark read, None) with no lookup ({calls})")
            # (5) 2026-11-15, the review's 2nd pass (lens f1-side): a hit refused ONLY because its channel lookup met a bot check, was
            # skipped (YouTube off on this IP, the per-search limit) or failed for a reason that can pass is YouTube's "not now", never
            # its answer - the shot ends as the try's own failures end it: "partly" (a resumed run searches it again), "yt_skipped" for
            # a bot check / YouTube skipped (--retry-skipped), the same shot line, another lane takes it. It was a final card: the next
            # run said "found nothing then and are NOT searched again", and --retry-skipped never listed it
            def mk(vid, title="Red Dead Redemption 2: Official Trailer #2", cid=RS):   # a hit with no channel name (its channel id)
                return {"id": vid, "title": title, "duration": 158, **({"channel_id": cid} if cid else {})}

            def proj(slug_):
                return os.path.join(TMP, "projects", slug_)
            fetch._BOT["n"] = 0
            script.update({"rdr2nlbot01": [fails("rdr2nlbot01", BOTQ)]})
            FILES["rdr2nlbot01"] = GOOD
            calls.clear()
            reg, said = dry("rdrnlbot", rdr[:1], [mk("rdr2nlbot01")], com)
            got1 = {k: reg.get("1", {}).get(k) for k in ("kind", "partly", "yt_skipped")}
            ok(got1 == {"kind": "card", "partly": "YouTube asked for a bot check", "yt_skipped": "a bot check"}
               and status._skipped(proj("rdrnlbot")) == ["1"] and calls == ["rdr2nlbot01"]
               and any("shot 1: YouTube asked for a bot check (1 in a row) -> another video" in x for x in said),
               f"a nameless official trailer whose channel lookup meets a bot check: its card is marked as the try's own bot check "
               f"marks it - 'partly', 'yt_skipped' (--retry-skipped lists it), the same shot line - not a final card ({got1})")
            fetch._LOOK.clear()                                 # (its next run: a new process, nothing kept - YouTube answers now)
            fetch._BOT["n"] = 0
            script["rdr2nlbot01"] = [page("rdr2nlbot01", "Rockstar Games", RS, True)]
            calls.clear()
            reg, said = dry("rdrnlbot", rdr[:1], [mk("rdr2nlbot01")], com)
            ok(reg.get("1", {}).get("id") == "rdr2nlbot01" and calls == ["rdr2nlbot01"],
               f"...and the project's next run searches that shot again: its channel is looked up, Rockstar's trailer is used (it "
               f"said 'found nothing then and are NOT searched again') ({calls}, {reg.get('1', {}).get('kind')})")
            # a timeout at the lookup (it can pass): "partly" only - the lanes cut nothing short; YouTube skipped on this IP (the
            # lookup's own YouTubeBlocked): both, said as the try says it; a final answer (a fan channel, a removed video, a lookup
            # that names no channel either) leaves the card final, as before
            script.update({"rdr2nltime1": [fails("rdr2nltime1", timeout)],
                           "rdr2nlfan01": [page("rdr2nlfan01", "RDR Fan Uploads", FAN, None)],
                           "rdr2nlgone1": [fails("rdr2nlgone1", "Video unavailable. This video has been removed by the uploader")],
                           "rdr2nlnone1": [{"id": "rdr2nlnone1", "title": "x", "url": "http://127.0.0.1:9/videoplayback"}]})
            for v in ("rdr2nltime1", "rdr2nlskip1", "rdr2nlfan01", "rdr2nlgone1", "rdr2nlnone1"):
                FILES[v] = GOOD
            reg_t, _ = dry("rdrnltime", rdr[:1], [mk("rdr2nltime1")], com)

            def off_lookup(vid):                                # (YouTube skipped on this IP: _lookup's own answer, no request)
                raise fetch.YouTubeBlocked("YouTube keeps asking for a bot check: skipping YouTube for the rest of this run")
            _lk3 = fetch._lookup
            fetch._lookup = off_lookup
            try:
                reg_s, said_s = dry("rdrnlskip", rdr[:1], [mk("rdr2nlskip1")], com)
            finally:
                fetch._lookup = _lk3
            reg_f, _ = dry("rdrnlfinal", rdr[:1], [mk("rdr2nlfan01", "Red Dead Redemption 2 - Official Trailer 2 (4K 60FPS)", FAN),
                                                  mk("rdr2nlgone1", "Red Dead Redemption 2 Official Trailer", None),
                                                  mk("rdr2nlnone1", "Red Dead Redemption 2 | Official Trailer #2", None)], com)
            e_t, e_s, e_f = (r.get("1", {}) for r in (reg_t, reg_s, reg_f))
            ok(e_t.get("partly") == "a channel lookup failed or was not made" and not e_t.get("yt_skipped")
               and e_s.get("partly") == "YouTube was skipped (bot checks / a throttled IP)"
               and e_s.get("yt_skipped") == "bot checks / a throttled IP"
               and any("shot 1: YouTube skipped: YouTube keeps asking for a bot check" in x for x in said_s)
               and e_f.get("kind") == "card" and not e_f.get("partly") and not e_f.get("yt_skipped"),
               f"...a timeout at the lookup (it can pass) marks 'partly' only; YouTube skipped at the lookup marks both, said as the try "
               f"says it; a final answer (a fan channel, a removed video, a lookup naming no channel either) keeps the card final "
               f"({e_t.get('partly')} / {e_s.get('partly')}, {e_s.get('yt_skipped')} / {e_f.get('partly')})")
            # the per-search limit: Rockstar's own nameless upload ranked behind CHANNEL_LOOKUPS nameless fan uploads is not looked up
            # - "partly": a resumed run judges it again (this run's channel memory may name its channel by then)
            fans = [mk(f"rdr2nlcap{k:02d}", f"Red Dead Redemption 2 - Official Trailer {k + 1} (4K 60FPS)", None) for k in range(cap)]
            for k, h in enumerate(fans):
                script[h["id"]] = [page(h["id"], f"RDR Fan Uploads {k}", f"UCmadeUpCapFan{k:010d}", None)]
                FILES[h["id"]] = GOOD
            script["rdr2nlcaprs"] = [page("rdr2nlcaprs", "Rockstar Games", RS, True)]
            FILES["rdr2nlcaprs"] = GOOD
            calls.clear()
            reg, said = dry("rdrnlcap", rdr[:1], fans + [mk("rdr2nlcaprs")], com)
            got1 = {k: reg.get("1", {}).get(k) for k in ("kind", "partly", "yt_skipped")}
            ok(calls == [h["id"] for h in fans] and f"not looked up: {cap} lookups per search" in rows("rdrnlcap")
               and got1 == {"kind": "card", "partly": "a channel lookup failed or was not made", "yt_skipped": None},
               f"...Rockstar's nameless upload behind {cap} nameless fan uploads is not looked up (the per-search limit): its card "
               f"is marked 'partly' - a resumed run judges it again ({got1})")
            # several lanes - a lane worker's own call for a shot (fetch._Lanes.work: rt = _Rt(lanes=True, handed); _shot) on a made-up
            # spare lane (no home login: it stops at its first bot check, SPARE_BOT_LIMIT), the real shot code and lane rules
            spare = {"id": "selftest-spare-2", "n": 2, "label": "Proxy 2 (made up)", "proxy": "", "cookies": "", "locked": True,
                     "source": "env", "mark": ""}
            searched = []

            def lane_shot(slug_, hits_, handed=0, memo=False):
                d_ = proj(slug_)
                os.makedirs(d_, exist_ok=True)
                json.dump({"subject": "", "photo_every": 0, **com, "shots": rdr[:1]},
                          open(os.path.join(d_, "plan.json"), "w", encoding="utf-8"))
                json.dump({"duration": 10.0}, open(os.path.join(d_, "words.json"), "w", encoding="utf-8"))
                if memo:                                        # (an earlier search's hits: no search - no rt.gap(), no ride wait there)
                    json.dump({"searches": [{"q": q_rdr, "cc": False, "t": time.time() - 60, "hits": hits_}]},
                              open(os.path.join(d_, "searches.json"), "w", encoding="utf-8"))
                res_ = {}

                def work():
                    fetch._W.lane, fetch._W.key = True, spare["n"]
                    with netproxy.using(spare, what="selftest"):
                        cx_ = fetch._setup(slug_)
                        rt_ = fetch._Rt(lanes=True, handed=handed)
                        try:
                            res_["entry"] = fetch._shot(cx_, 0, cx_.plan["shots"][0], rt_)
                        except fetch.LaneRetired as e_:
                            res_["handed on"] = str(e_)
                        finally:
                            res_["retired"] = rt_.retired
                            cx_.live.idle()
                SAID.clear(); searched.clear()
                _s, _dl, _gap, _lm = fetch._yt_search, fetch.yt_download, fetch.SEARCH_GAP_S, dict(fetch._LM)
                fetch._yt_search = lambda q, limit=8, cc=True, own_login=None: (searched.append(q), [dict(h) for h in hits_])[1]
                fetch.yt_download, fetch.SEARCH_GAP_S = fake_dl, 0
                fetch._LM.update(on=True, login="")           # (several lanes, the home login on no lane: a spare lane)
                fetch._BOT_N.clear()
                os.chdir(TMP)
                try:
                    with contextlib.redirect_stdout(io.StringIO()):
                        th_ = threading.Thread(target=work)
                        th_.start()
                        th_.join(120)
                finally:
                    os.chdir(ROOT)
                    fetch._yt_search, fetch.yt_download, fetch.SEARCH_GAP_S = _s, _dl, _gap
                    fetch._LM.clear()
                    fetch._LM.update(_lm)
                    res_["bot_n"] = dict(fetch._BOT_N)
                    fetch._BOT_N.clear()
                return res_, list(SAID)

            script.update({"rdr2nlspare": [fails("rdr2nlspare", BOTQ)]})
            FILES["rdr2nlspare"] = GOOD
            res0, _ = lane_shot("rdrlane0", [mk("rdr2nlspare")])
            fetch._LOOK.pop(("rdr2nlspare", ""), None)        # (another lane: its own IP, its own lookup)
            res2, _ = lane_shot("rdrlane2", [mk("rdr2nlspare")], handed=fetch.HANDBACK_MAX)
            e2 = res2.get("entry") or {}
            ok("bot check" in (res0.get("handed on") or "") and "entry" not in res0 and res0.get("bot_n") == {spare["id"]: 1}
               and e2.get("partly") == "YouTube asked for a bot check" and e2.get("yt_skipped") == "a bot check"
               and "bot check" in (res2.get("retired") or ""),
               f"several lanes, a spare lane: a bot check met at a channel lookup hands the shot to another lane now (LaneRetired, as "
               f"one met by a try does - it kept the shot here as a final card); at HANDBACK_MAX the shot ends there, marked, and the "
               f"lane stops after it ({res0}, {res2})")
            # one job per IP: a shot whose search comes from the run's memory (no search, so no rt.gap() and its ride wait) on a lane
            # that another job rides unlocked (a link download that found every lane busy) - its channel lookups wait until that job
            # is done, as its download does; they went out at once, beside it
            script.update({"rdr2nlride1": [page("rdr2nlride1", "Rockstar Games", RS, True)]})
            FILES["rdr2nlride1"] = GOOD
            when, ride, rode = [], {}, threading.Event()

            class StampYDL(FakeYDL):                            # (the same answers, the time of each request kept)
                def extract_info(self, url, download=False, **k):
                    when.append(time.time())
                    return FakeYDL.extract_info(self, url, download, **k)

            def rider():                                        # the real writer of a ride mark on the spare lane; it rides until
                with netproxy._unlocked("a link download (selftest)", ln=spare):   # the lane says it waits, or a request went out
                    ride["t0"] = time.time()
                    rode.set()
                    while time.time() - ride["t0"] < 30 and not when and not any("lane 2 waits:" in x for x in list(SAID)):
                        time.sleep(0.02)
                    time.sleep(0.2)                             # (the lane looks at the mark every RIDE_POLL_S)
                    ride["t1"] = time.time()
            _rp = fetch.RIDE_POLL_S
            fetch.RIDE_POLL_S, yt_dlp.YoutubeDL = 0.05, StampYDL
            try:
                rth = threading.Thread(target=rider, daemon=True)
                rth.start()
                rode.wait(10)
                res, said = lane_shot("rdrride", [mk("rdr2nlride1")], memo=True)
                rth.join(30)
            finally:
                fetch.RIDE_POLL_S, yt_dlp.YoutubeDL = _rp, FakeYDL
            lag = f"{when[0] - ride['t1']:+.2f}" if when and ride.get("t1") else "?"
            ok(len(when) == 1 and ride.get("t1") and when[0] >= ride["t1"] and not searched
               and (res.get("entry") or {}).get("id") == "rdr2nlride1"
               and any("lane 2 waits: a link download (selftest) uses this IP right now (one job per IP)" in x for x in said),
               f"several lanes, one job per IP: a remembered search's channel lookup waits while another job rides the lane's IP, as "
               f"the shot's download does (it went out beside that job) - its request came {lag} s after that job ended; then "
               f"Rockstar's trailer is used ({(res.get('entry') or {}).get('id')}, {len(when)} request(s))")
        finally:
            yt_dlp.YoutubeDL, fetch.COOKIES_TXT, fetch.COOKIES_BROWSER, fetch._net_ok = _ydl, _ck, _cb, _nok
            fetch._LOGIN_BAD.clear()
            fetch._LOGIN_BAD.update(_lbad)
            fetch._BOT["n"] = 0
    finally:
        fetch.web_image, fetch.local_stock = _wi, _ls

    # ================================================================ F5
    print("F5 FFmpeg only in the WinGet folder:")
    if os.name != "nt":
        print("  --  not Windows: no WinGet folder to test")
    else:
        real = shutil.which("ffmpeg")
        ENC._FFID.clear(); R._HTTP.clear()
        want_opts, want_hint = R.ffmpeg_http_opts(), R.old_ffmpeg_hint()
        PATH0, LAD0 = os.environ.get("PATH", ""), os.environ.get("LOCALAPPDATA")
        LA = os.path.join(TMP, "la")
        bindir = os.path.join(LA, "Microsoft", "WinGet", "Packages", "Gyan.FFmpeg_Microsoft.Winget.Source_8wekyb3d8bbwe",
                              "ffmpeg-9.0-full_build", "bin")
        os.makedirs(bindir)
        try:
            os.link(real, os.path.join(bindir, "ffmpeg.exe"))
        except OSError:
            shutil.copy(real, os.path.join(bindir, "ffmpeg.exe"))
        try:
            os.environ["PATH"] = os.pathsep.join(p for p in PATH0.split(os.pathsep) if p and not os.path.exists(os.path.join(p, "ffmpeg.exe")))
            os.environ["LOCALAPPDATA"] = LA
            ENC._FFID.clear(); R._HTTP.clear()
            ok(shutil.which("ffmpeg") is None and os.path.dirname(ENC.ffmpeg_exe()) == bindir,
               "not on PATH: the studio's resolver finds it in the WinGet folder")
            ok(R.ffmpeg_http_opts() == want_opts and R.old_ffmpeg_hint() == want_hint,
               f"the probe gives the same answer as with FFmpeg on PATH ({sorted(want_opts)}) - it said 'too old' before")
            e, w = preflight.run()
            ok(not any("FFmpeg" in x for x in e) and any("too old" in x for x in w) == bool(want_hint),
               "preflight: FFmpeg found, no false 'Your FFmpeg is too old'")
            os.environ["LOCALAPPDATA"] = os.path.join(TMP, "empty")
            ENC._FFID.clear(); R._HTTP.clear()
            o = R.ffmpeg_http_opts()
            ok(o == set() and "o" not in R._HTTP and R.old_ffmpeg_hint() == "", "no FFmpeg at all: no options, nothing kept, no 'too old' line")
            e, w = preflight.run()
            ok("FFmpeg not found." in e and not any("too old" in x for x in w), "...preflight says 'FFmpeg not found.' instead")
        finally:
            os.environ["PATH"] = PATH0
            if LAD0 is None:
                os.environ.pop("LOCALAPPDATA", None)
            else:
                os.environ["LOCALAPPDATA"] = LAD0
            ENC._FFID.clear(); R._HTTP.clear()

    # ================================================================ F6 (2026-10-31, footage fetch speed: the reject memory)
    print("F6 the reject memory's picture re-check: score_emb(clip_emb(clip)) is score(clip) for any words")
    import torch

    class FakeProc:                                             # a tiny stand-in for SigLIP: a picture -> its mean colours,
        def __call__(self, images=None, text=None, padding=None, return_tensors=None):   # a wording -> numbers from its letters
            if images is not None:
                return {"pixel_values": torch.tensor([[sum(px[c] for px in im.resize((8, 8)).getdata()) / 64.0 / 255.0
                                                       for c in range(3)] for im in images])}
            return {"input_ids": torch.tensor([[sum(map(ord, t)) % 97 / 97.0, len(t) / 40.0, t.count("o") / 5.0] for t in text])}

    class FakeModel:
        logit_scale, logit_bias = torch.tensor(2.3), torch.tensor(-6.0)
        W = torch.tensor([[1.0, -0.5, 0.2, 0.9], [0.3, 1.2, -0.7, 0.1], [-0.4, 0.6, 1.1, 0.5]])

        def get_image_features(self, pixel_values):
            return pixel_values @ self.W

        def get_text_features(self, input_ids):
            return input_ids @ self.W.flip(0)
    clipF = os.path.join(TMP, "f6_clip.mp4")                   # (not in the temp folder: score() would cache it - the cache is off)
    ff("-f", "lavfi", "-i", "testsrc2=size=320x180:rate=10", "-t", "6", "-c:v", "libx264", "-pix_fmt", "yuv420p", clipF)
    M0, T0 = dict(G._M), dict(G._TXT)
    os.environ.pop("YTA_NO_GATE", None)
    os.environ["YTA_NO_GATE_CACHE"] = "1"
    try:
        G._M.clear(); G._M.update({"m": FakeModel(), "p": FakeProc(), "dev": "cpu"}); G._TXT.clear()
        words = [["boat harbour", "boat harbour drone"], ["boat engine room"], ["a coloured test card", "harbour"]]
        emb = G.clip_emb(clipF)
        got = [(G.score(clipF, w), G.score_emb(emb, w)) for w in words]
        ok(emb is not None and tuple(emb.shape) == (2, 4) and all(a is not None and a == b for a, b in got)
           and len({a for a, _ in got}) == 3,
           f"the same number for 3 different wordings (score {[a for a, _ in got]}) - the same accept / reject at MIN_MATCH")
        ok(G.score_emb(None, words[0]) == 0.0
           and G.score_emb(emb, []) is None and G.score_emb(emb, ["  "]) is None,
           "no frames: 0.0 like score(); no words: None like score()")
        os.environ["YTA_NO_GATE"] = "1"
        ok(G.clip_emb(clipF) is None and G.score_emb(emb, words[0]) is None, "YTA_NO_GATE: nothing kept, no re-check")
    finally:
        os.environ["YTA_NO_GATE"] = "1"
        os.environ.pop("YTA_NO_GATE_CACHE", None)
        G._M.clear(); G._M.update(M0); G._TXT.clear(); G._TXT.update(T0)

    # ================================================================ F7
    print("F7 (footage fetch speed) one decode for every check frame:")
    import numpy as np, cv2
    HV = fetch.HEAD_VF

    def old_face(p, t):                                         # the face check's old grab (_head_at before 2026-10-31), as-is
        o = os.path.join(TMP, "f7_face.jpg")
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-ss", f"{t:.6f}", "-i", p, "-frames:v", "1", "-vf", HV, o], capture_output=True)
        try:
            return open(o, "rb").read() if os.path.exists(o) else None
        finally:
            if os.path.exists(o):
                os.remove(o)

    def old_black(p):                                           # file_reason's old blackdetect run, as-is
        return subprocess.run(["ffmpeg", "-hide_banner", "-i", p, "-vf", "blackdetect=d=0.1:pix_th=0.08", "-an", "-f", "null", "-"],
                              capture_output=True, text=True, errors="replace").stderr

    def bnums(e):                                               # what file_reason reads from it: the Duration and the black spans
        d = re.search(r"Duration: (\d+):(\d+):([\d.]+)", e)
        return d and d.groups(), re.findall(r"black_duration:([\d.]+)", e)

    class Count:                                                # every process the checks start (ffmpeg / ffprobe)
        def __enter__(self):
            self.n, self.run = [], subprocess.run
            subprocess.run = lambda cmd, *a, **k: (self.n.append("freeze" if "freezedetect" in " ".join(cmd) else
                                                              os.path.basename(cmd[0])), self.run(cmd, *a, **k))[1]
            return self

        def __exit__(self, *a):
            subprocess.run = self.run

    def checks(p):                                              # the clip checks of _do_shot (face, slide, file, score()'s frames)
        return (fetch.has_talking_head(p), G.slide_reason(p, ""), G.file_reason(p),
                [np.asarray(im).tobytes() for im in G._frames(p, (0.3, 0.7))])

    L = lambda s: ["-f", "lavfi", "-i", s]
    X = ["-c:v", "libx264", "-preset", "veryfast", "-pix_fmt", "yuv420p"]
    k7 = {   # 1 keyframe + a black flash (the usual cut clip), gop 30 at 25 fps, 60 fps with the audio 0.3 s before the video,
             # 23.976 fps at an odd 640 px height (scale=640:-1 vs -2), mostly black, a still picture
        "key1": L("testsrc2=s=1920x1080:r=30:d=11,drawbox=c=black:t=fill:enable='between(t,4,5.2)'") + X + ["-g", "9999"],
        "gop30": L("testsrc2=s=1280x720:r=25:d=9.37") + X + ["-g", "30"],
        "fps60": ["-f", "lavfi", "-i", "anullsrc=r=48000:cl=stereo", "-itsoffset", "0.3"] + L("testsrc2=s=1280x720:r=60:d=8")
                 + ["-map", "1:v", "-map", "0:a", "-t", "8.3", "-c:a", "aac"] + X,
        "ntsc": L("testsrc2=s=1280x534:r=24000/1001:d=7.5") + X,
        "black": L("testsrc2=s=1280x720:r=30:d=6,drawbox=c=black:t=fill:enable='gte(t,1.5)'") + X,
        "still": L("color=c=0x4060a0:s=1280x720:r=30:d=6,drawbox=x=200:y=200:w=300:h=120:c=white:t=fill") + X,
    }
    same, procs, res7 = [], {}, {}
    for name, args in k7.items():
        p = os.path.join(TMP, f"f7_{name}.mp4")
        ff(*args, p)
        G._FMEMO.clear()
        d0 = fetch._probe(p)[2]
        face0 = [old_face(p, t) for t in fetch._head_times(d0)]
        fr0 = [G._frame_jpgs(p, fr, G.SLIDE_W if w == "slide" else w) for fr, w in G.CHECK_FRAMES]
        bk0 = bnums(old_black(p))
        G._FMEMO.clear()
        with Count() as c_old:
            c0 = checks(p)
        G._FMEMO.clear()
        with Count() as cn:
            pf = G.prefetch(p, fetch._head_frames)
            c1 = checks(p)
        face1 = [G.memo_jpg(p, f"{t:.6f}", HV) for t in fetch._head_times(d0)]
        fr1 = [G._mget(G._ckey(p), "f", (tuple(fr), G.SLIDE_W if w == "slide" else w)) for fr, w in G.CHECK_FRAMES]
        im0 = [cv2.imdecode(np.frombuffer(b, np.uint8), cv2.IMREAD_COLOR) for b in face1]
        cv0 = []
        for b in face0:
            o = os.path.join(TMP, "f7_cv.jpg"); open(o, "wb").write(b); cv0.append(cv2.imread(o)); os.remove(o)
        same.append((name, pf and G.memo_dur(p) == d0, face0 == face1 and None not in face0,
                     list(map(list, fr1)) == fr0, bnums(G.memo_black(p)) == bk0 and bk0[0] is not None,
                     all(np.array_equal(a, b) for a, b in zip(im0, cv0)), c0 == c1))
        procs[name], res7[name] = (c_old.n, cn.n), c0[:3]
    bad7 = [s for s in same if not all(s[1:])]
    ok(not bad7, f"6 clips (1 keyframe, gop 30, 60 fps audio-first, 23.976 fps odd height, mostly black, still): the shared decode's "
                 f"face frames, slide / file / score frames and blackdetect numbers are the old ones byte for byte, the same "
                 f"length as ffprobe's ({bad7[:1]})")
    ok(res7["key1"][2] is None and res7["black"][2] and res7["black"][2].startswith("mostly black")
       and res7["still"][2] == "still image, not moving footage",
       f"...and the checks decide the same: a black flash passes, {res7['black'][2]!r}, {res7['still'][2]!r}")
    nf = 1                                                     # the face frames of a clip with no memo: ONE batch grab since
                                                               # 2026-11-09 (fetch._grab_many - was a grab per frame)
    ok(all([x for x in b if x != "freeze"] == ["ffmpeg"] and b.count("freeze") == a.count("freeze")
           and len([x for x in a if x != "freeze"]) == (4 if k == "black" else 5) + nf for k, (a, b) in procs.items()),
       f"one process per checked clip instead of {5 + nf} (ffprobe + {nf} face grabs, slide, blackdetect, file frames, score "
       f"frames; a mostly black clip {4 + nf}); a still-looking clip's freezedetect run as before: "
       f"{ {k: f'{len(a)}->{len(b)}' for k, (a, b) in procs.items()} }")

    # the check stage's time on a local 11 s 1080p clip with one keyframe (the usual cut clip): old per-check grabs vs one decode
    p = os.path.join(TMP, "f7_key1.mp4")
    tb, ta = [], []
    for _ in range(3):
        G._FMEMO.clear(); t0 = time.perf_counter(); checks(p); tb.append(time.perf_counter() - t0)
        G._FMEMO.clear(); t0 = time.perf_counter(); G.prefetch(p, fetch._head_frames); checks(p); ta.append(time.perf_counter() - t0)
    ok(min(ta) < min(tb), f"the check stage: {min(tb):.2f} s with a grab per check -> {min(ta):.2f} s with one decode "
                          f"(best of 3, an 11 s 1080p clip, 1 keyframe)")

    # the memo: per clip version, several lanes at once, room for every lane's clip; misses = the old grab
    G._FMEMO.clear()
    ps = [os.path.join(TMP, f"f7_{n}.mp4") for n in ("gop30", "fps60", "ntsc", "black")]
    ref = {q: [G.memo_jpg(q, *x) for x in fetch._head_frames(G._clip_dur(q))] for q in ps
           if G.prefetch(q, fetch._head_frames)}
    G._FMEMO.clear()
    ths = [threading.Thread(target=G.prefetch, args=(q, fetch._head_frames)) for q in ps]
    for t in ths:
        t.start()
    for t in ths:
        t.join()
    ok(len(ref) == 4 and all([G.memo_jpg(q, *x) for x in fetch._head_frames(G._clip_dur(q))] == ref[q] for q in ps),
       "4 lanes prefetching at once: each clip's frames the same as one at a time")
    for i in range(G.FMEMO_CLIPS + 2):                          # more clip versions than the memo holds: the oldest go first
        G._mput(("x", i, 0), "d", float(i))
    ok(G.FMEMO_CLIPS >= 12 and len(G._FMEMO) == G.FMEMO_CLIPS and ("x", 0, 0) not in G._FMEMO and ("x", 2, 0) in G._FMEMO,
       f"the memo keeps the {G.FMEMO_CLIPS} newest clip versions (was wiped at 4: two lanes wiped each other's frames)")
    G._FMEMO.clear()
    q = ps[0]
    G.prefetch(q, fetch._head_frames)
    os.utime(q, ns=(time.time_ns(), time.time_ns() + 5_000_000_000))   # a new version of the file (the trim re-encode)
    ok(G.memo_dur(q) is None and G.memo_black(q) is None and G.memo_jpg(q, *fetch._head_frames(G._clip_dur(q))[0]) is None,
       "a rewritten clip (new time stamp) is never served its old frames")
    longp = os.path.join(TMP, "f7_long.mp4")
    ff(*L("testsrc2=s=640x360:r=10:d=31"), *X, "-g", "10", longp)
    with Count() as cn:
        pl = G.prefetch(longp, fetch._head_frames)
    ok(pl is False and not cn.n and G.memo_dur(longp) is None and fetch.has_talking_head(longp) is False
       and G.prefetch(os.path.join(TMP, "f7_none.mp4")) is False and G.prefetch(os.path.join(TMP, "f7_none.jpg")) is False,
       "a whole film (> PREFETCH_MAX_S), a missing file, a picture: nothing prefetched, the checks grab as before")

    # ================================================================ F8 (2026-11-16, bug mwf3kh6m)
    print("F8 a non-English voice-over: the closest clip, a generic search's hits and the title rules read English wording - never "
          "the words said (an English video as before)")
    FRL = "Le soir, une fenêtre allumée dans une maison silencieuse veille encore sur le village."
    FR8 = ("La nuit tombe sur le village. " + FRL + " Personne ne dort vraiment dans cette rue, et les chiens aboient au loin. "
           "Le matin arrive avec la pluie sur les toits.")
    ENL = "In the evening, one light still burns in a quiet home above the sleeping streets."
    EN8 = ("Night falls on the village. " + ENL + " Nobody really sleeps on this street, and the dogs bark far away. "
           "The morning comes with rain on the roofs.")
    QW = "lit window at night house footage"                   # (the planner's generic English search, shot 304's)

    def f8(slug, text, line, lang=None, **ms):
        """a project: words.json of `text` ("language" = lang; None = a words.json made before 2026-11-16), a plan whose shot 2
        is on `line` with the generic search QW (ms q2: its own searches) and an English press search on shot 3 -> (fetch._setup's
        cx, shot 2, shot 3)"""
        d = os.path.join(TMP, "projects", slug)
        os.makedirs(d, exist_ok=True)
        ws = [{"w": w, "s": round(i * 0.4, 2), "e": round(i * 0.4 + 0.3, 2)} for i, w in enumerate(text.split())]
        json.dump({"duration": ws[-1]["e"] + 0.5, "words": ws, **({"language": lang} if lang else {})},
                  open(os.path.join(d, "words.json"), "w", encoding="utf-8"))
        n0 = len(text.split(line)[0].split())
        t2, t3 = n0 * 0.4, (n0 + len(line.split())) * 0.4
        shots = [{"id": 1, "start": 0.0, "kind": "video", "must_show": "x", "queries": ["village at night drone footage"]},
                 {"id": 2, "start": t2, "kind": "video", "must_show": ms.get("ms2", "x"), "queries": ms.get("q2", [QW]), "text": line,
                  **({"must_show_en": ms["en2"]} if ms.get("en2") else {})},
                 {"id": 3, "start": t3, "kind": "video", "must_show": ms.get("ms3", "x"), "queries": ["Elysee palace president footage"],
                  "text": ms.get("t3", ""), **({"must_show_en": ms["en3"]} if ms.get("en3") else {})}]
        json.dump({"subject": "", "photo_every": 0, "commentary": False, "pool": False, "shots": shots},
                  open(os.path.join(d, "plan.json"), "w", encoding="utf-8"))
        os.chdir(TMP)
        try:
            with contextlib.redirect_stdout(io.StringIO()):
                cx_ = fetch._setup(slug)
        finally:
            os.chdir(ROOT)
        by_ = {s["id"]: s for s in cx_.plan["shots"]}
        return cx_, by_[2], by_[3]

    def tried(fn, *a):
        try:
            return fn(*a)
        except Exception as e:                                  # noqa: BLE001 - a fetch before this fix: no such argument / helper
            return f"{type(e).__name__}: {e}"
    FRMS = dict(ms2="Fenêtre allumée d'une maison la nuit", ms3="Le président en conférence de presse",
                t3="Le président tient une conférence de presse.")
    cfr, s2fr, s3fr = f8("f8fr", FR8, FRL, "fr", **FRMS)
    cold, s2old, _ = f8("f8old", FR8, FRL, None, **FRMS)
    cen, s2en, s3en = f8("f8en", EN8, ENL, "en", ms2="A light in a quiet home at night", t3="The president holds a press conference.")
    ok((getattr(cfr, "lang", None), getattr(cold, "lang", None), getattr(cen, "lang", None)) == ("fr", "fr", "en"),
       f"the fetch reads the video's language once (cx.lang, studio.vlang): words.json's 'language' (fr); an old French words.json "
       f"without one is French by its words; English ({getattr(cfr, 'lang', None)}, {getattr(cold, 'lang', None)}, "
       f"{getattr(cen, 'lang', None)})")
    ok(tried(fetch._alt_named, cfr, s2fr, QW, []) is True and tried(fetch._alt_named, cold, s2old, QW, []) is True,
       "shot 304's case: the closest clip from 'lit window at night house footage' may stand in for 'Le soir, une fenêtre allumée "
       "dans une maison silencieuse ...' (an English search never shares a word with a French line: no words known, the old rule) "
       "- with an old French words.json too")
    ok(tried(fetch._alt_named, cfr, dict(s2fr, must_show_en="Lit window of a quiet house at night"), QW, []) is True
       and tried(fetch._alt_named, cfr, dict(s2fr, must_show_en="Dogs barking in a dark street"), QW, []) is False
       and tried(fetch._alt_named, cfr, dict(s2fr, must_show_en="Dogs barking in a dark street", ms_parent=True), QW, []) is True,
       "...a plan with the English caption (must_show_en): the search must share 2 of its words, as an English line's words - never "
       "a split piece's parent's caption (no words known there: the old rule)")
    ok(fetch._alt_named(cen, s2en, QW, []) is False
       and fetch._alt_named(cen, dict(s2en, text="At night, a lit window in a quiet house."), QW, []) is True,
       "...an English line decides as before: refused on 'In the evening, one light still burns ...', kept when the line says it")
    sfr = fetch._spoken(cfr, s2fr)
    ok(tried(fetch._ms_word, "Polished stone slab macro", s2fr, sfr, "fr") is True
       and tried(fetch._ms_word, "Lit window at night 4K", dict(s2fr, must_show_en="Lit window of a quiet house at night"), sfr, "fr")
       is True
       and tried(fetch._ms_word, "Polished stone slab macro", dict(s2fr, must_show_en="Lit window of a quiet house at night"), sfr,
                 "fr") is False,
       "a generic search's hits on a French line: judged by the English caption only (must_show_en) - never its French must_show or "
       "the French words said (they dropped every English title); none: kept as with no words at all")
    sen = fetch._spoken(cen, s2en)
    ok(fetch._ms_word("Polished stone slab macro", s2en, sen) is False and fetch._ms_word("Quiet home at night 4K", s2en, sen) is True
       and tried(fetch._ms_word, "Polished stone slab macro", s2en, sen, "en") is False,
       "...an English line as before: its must_show and the words said over it")
    PC = "President press conference at the Elysee Palace"
    lw = lambda cx_, s: " ".join(["", tried(fetch._line_text, cx_, s), *s["queries"]])
    s3en_fr = dict(s3fr, must_show_en="the president at a press conference")
    ok(G.title_reason(PC, lw(cfr, s3en_fr)) is None and "conférence" not in lw(cfr, s3en_fr)
       and (G.title_reason(PC, lw(cfr, s3fr)) or "").startswith("talking format") and "conférence" not in lw(cfr, s3fr),
       f"the title rules' 'a word the line uses is allowed' reads the English caption on a French line ('press conference' kept for "
       f"'the president at a press conference') - never the French words said ({lw(cfr, s3fr)!r})")
    ok(lw(cen, s3en) == " The president holds a press conference. Elysee palace president footage" and G.title_reason(PC, lw(cen, s3en)) is None,
       "...an English line: its own words, as before")
    ok(G.wanted(s2fr) == ["Fenêtre allumée d'une maison la nuit", "lit window at night house"]
       and tried(G.wanted, s2fr, "fr") == ["lit window at night house"]
       and tried(G.wanted, dict(s2fr, must_show_en="Lit window of a quiet house at night"), "fr")
       == ["Lit window of a quiet house at night", "lit window at night house"]
       and tried(G.wanted, s2en, "en") == G.wanted(s2en) == ["A light in a quiet home at night", "lit window at night house"],
       "the picture check's wordings (gate.wanted): the English caption first; a French plan made before it: the searches, never the "
       "French must_show; an English shot as before")

    # ---- the review of F2 (2026-11-16): the English caption reaches the title rules only; a line's places from it; never the
    # planner's generic third search as the line; a language vlang has no words for is no English
    from studio import subjectpool as SP
    LWS = lambda cx_, s: tried(getattr(fetch, "_line_words", None), cx_, s)   # (-> (every check's line words, the title rules'))
    plain = lambda s: {k: v for k, v in s.items() if k != "text"}            # (a planner's shot: it carries no "text")
    MKT = {"must_show": "Les écrans de la bourse virent au rouge", "must_show_en": "Market screens turning red",
           "queries": ["Wall Street stock exchange floor", "New York financial district", "busy city office workers"]}
    mfr = LWS(cfr, dict(plain(s2fr), **MKT))
    men = LWS(cen, dict(plain(s2en), must_show="Market screens turning red", queries=MKT["queries"]))
    ok(isinstance(mfr, tuple) and isinstance(men, tuple) and mfr[0] == men[0] and not G.DOC_WORDS.search(mfr[0])
       and getattr(mfr[0], "said", None) == "" and "Market screens turning red" in mfr[1] and "Market screens" not in mfr[0]
       and men[1] == men[0],
       f"a French line's English caption ('Market screens turning red') goes into the title rules' words only: the line words the "
       f"logo / ticker / caption, slide and 3D-render checks read are an English line's - its subject and searches, no 'screens' "
       f"to turn them off ({mfr if isinstance(mfr, str) else mfr[0]!r})")
    from PIL import Image, ImageDraw, ImageFont
    im8 = Image.new("RGB", (1920, 1080), (14, 16, 22))
    dr8 = ImageDraw.Draw(im8)
    fn8 = ImageFont.truetype(os.path.join(ROOT, "library", "fonts", "Anton-Regular.ttf"), 72)
    for k, row in enumerate(("TOP 5 ONLINE CASINOS", "1. ROYAL SPIN PALACE", "2. GOLDEN ACE CLUB", "3. LUCKY STAR BET",
                             "4. DIAMOND REEL HOUSE")):
        dr8.text((300, 170 + k * 150), row, font=fn8, fill=(238, 238, 238))
    im8.save(os.path.join(TMP, "f8_list.png"))
    TL8 = os.path.join(TMP, "f8_list.mp4")
    ff("-loop", "1", "-i", os.path.join(TMP, "f8_list.png"), "-t", "3", "-r", "10", "-vf", "scale=1280:720", "-c:v", "libx264",
       "-preset", "ultrafast", "-pix_fmt", "yuv420p", TL8)
    CAS = {"must_show": "Un site de casino en ligne sur un téléphone", "must_show_en": "Online casino website on a phone screen",
           "queries": ["online casino roulette footage", "casino chips table", "slot machines footage"]}
    cas = [LWS(cfr, dict(plain(s2fr), **CAS)),
           LWS(cen, dict(plain(s2en), must_show="Online casino website on a phone screen", queries=CAS["queries"]))]
    rs8 = [G.slide_reason(TL8, x[0]) if isinstance(x, tuple) else x for x in cas]
    ok(all(r and "text screen" in r for r in rs8),
       f"a 5-line list typed on a plain screen ('TOP 5 ONLINE CASINOS'): refused on a French line whose English caption says "
       f"'Online casino website on a phone screen', as on the English line - the text-screen test's exemption reads the line said "
       f"(its \"text\"), never the planner's caption ({rs8})")
    FLL = "En Floride, les ouragans frappent la côte chaque automne et détruisent des milliers de maisons."
    FL8 = ("La saison commence en juin sur toute la région. " + FLL + " Les familles perdent tout ce qu'elles avaient. "
           "Le soleil revient ensuite sur la plage.")
    ENFL = "In Florida, hurricanes hit the coast every autumn and destroy thousands of homes."
    EN8FL = ("The season starts in June across the whole region. " + ENFL + " Families lose everything they had. "
             "The sun comes back on the beach.")
    HAI = "Typhoon Haiyan storm surge hits the Philippines coast"
    QFL = ["Florida hurricane damage aerial", "hurricane storm surge coast", "destroyed houses after storm"]   # (the planner's)
    cfl, s2fl, _ = f8("f8fl", FL8, FLL, "fr", ms2="Un ouragan frappe la côte de Floride", en2="A hurricane hitting the Florida coast")
    cflo, s2flo, _ = f8("f8flo", FL8, FLL, "fr", ms2="Un ouragan frappe la côte de Floride", q2=QFL)   # (a plan made before the caption)
    cfle, s2fle, _ = f8("f8fle", EN8FL, ENFL, "en", ms2="A hurricane hitting the Florida coast", q2=QFL)
    pl8 = lambda cx_, s: (tried(fetch._line_places, cx_, s), tried(fetch._line_places, cx_, s, False))
    (lp_fr, al_fr), (lp_o, al_o), (lp_en, al_en) = pl8(cfl, s2fl), pl8(cflo, s2flo), pl8(cfle, s2fle)
    low8 = lambda ps: [p.lower() for p in ps] if isinstance(ps, list) else ps
    ok(low8(al_fr) == ["florida"] and low8(lp_fr) == ["florida"] and fetch._alt_place_ok(HAI, al_fr) is False
       and fetch._alt_place_ok("Hurricane Ian storm surge hits the Florida coast", al_fr) is True
       and (SP.place_reason(HAI, lp_fr, cfl.vsaid, cfl.vpaired) or "").startswith("another place: Philippines")
       and low8(al_en) == ["florida"],
       f"a French line about Florida ('En Floride, ...' - no place the gazetteer knows): its English caption names Florida, so a "
       f"closest clip of the Philippines is refused and its title refused before any download, as on the English line "
       f"({lp_fr}, {al_fr}; English {al_en})")
    # (the branch's final check, 2026-11-16: a plan made before the caption - every member's plan, the reporter's own video when
    # its missing shots are searched again - named no place, and the Philippines clip stood in for the Florida line. Its 2nd final
    # check: read as the line's own places, its searches' places refused right clips on this PC's real plans - only their
    # COUNTRIES count, fetch._search_countries / subjectpool.country_reason)
    SCC = lambda cx_, s, qs=None: tried(getattr(fetch, "_search_countries", None), cx_, s if qs is None else dict(s, queries=qs))
    CWHY = lambda t, cc, video=(): tried(getattr(SP, "country_reason", None), t, cc, video) if isinstance(cc, dict) else cc
    sc_o = SCC(cflo, s2flo)
    ok(lp_o == [] and al_o == [] and tried(fetch._caption_places, cflo, s2flo) == [] and sc_o == {"US": ["florida"]}
       and (CWHY(HAI, sc_o) or "").startswith("another place: Philippines (another country than the line's searches name: Florida")
       and CWHY("Hurricane Ian storm surge hits the Florida coast", sc_o) is None,
       f"...a plan made before the caption: the line names no place of its own (its searches' places are never the line's) - its "
       f"first 2 English searches give its COUNTRIES ('Florida hurricane damage aerial': US), and a title naming another country "
       f"is refused (the Philippines clip), a Florida one kept ({lp_o}, {sc_o}, {CWHY(HAI, sc_o)!r})")
    TX = "Texas Ranch Life 4k Aerial Drone photography - Luxury Ranch - North Texas Farm Land"
    TXC = "Cotton Field South Texas Pan Rt Hd. Stock Footage"
    QTX = ["West Texas cattle ranch drone", "Texas cotton field footage", "cattle ranch aerial"]
    QWS = ["Wall Street stock exchange floor", "New York financial district", "busy city office workers"]
    QTS = ["Tokyo skyline night aerial", "Shanghai skyline at night", "modern city skyline"]
    QGL = (["Asian City Skyline At Night", "Skyscrapers Construction Timelapse", "x"],
           ["Great White Shark hunting seal dawn", "Great White Shark Seal Island sunrise", "x"],
           ["hammerhead shark school Darwin Island", "scalloped hammerhead school Galapagos", "x"])
    sc_tx, sc_ws, sc_ts = SCC(cflo, s2flo, QTX), SCC(cflo, s2flo, QWS), SCC(cflo, s2flo, QTS)
    sc_gl = [SCC(cflo, s2flo, qs) for qs in QGL]
    # (the line's own places of these old plans - the first fix's: ['Texas', 'West Texas'], ['New York'], ['Shanghai'],
    # ['Asian City Skyline'], ['Great White Shark Seal Island'] - and so its title / closest-clip place tests)
    lp_q = [tried(fetch._line_places, cflo, dict(s2flo, queries=qs)) for qs in (QTX, QWS, QTS) + QGL]
    al_ws = tried(fetch._line_places, cflo, dict(s2flo, queries=QWS), False)
    ok(lp_q == [[]] * 6 and fetch._alt_place_ok("Wall Street stock exchange trading floor 4K", al_ws) is True
       and isinstance(sc_tx, dict) and set(sc_tx) == {"US"} and CWHY(TX, sc_tx) is None and CWHY(TXC, sc_tx) is None
       and sc_ws == {"US": ["new york"]} and CWHY("Wall Street stock exchange trading floor 4K", sc_ws) is None
       and isinstance(sc_ts, dict) and set(sc_ts) == {"CN", "JP"} and CWHY("Tokyo, Japan skyline at night 4K", sc_ts) is None
       and sc_gl == [{}, {}, {}],
       f"...the right clips its first fix refused there pass: the 'North Texas' ranch / 'South Texas' cotton clips of 'West Texas' "
       f"searches (one country: {sc_tx}), 'Wall Street stock exchange trading floor 4K' for 'New York financial district' (it names "
       f"no country), 'Tokyo, Japan skyline' when one search names Tokyo, the other Shanghai ({sc_ts}); glued names are no place "
       f"('Asian City Skyline At Night', 'Great White Shark Seal Island') and a bare town alone never turns the rule on ('Darwin "
       f"Island') ({sc_gl}); the line's own places stay its voice-over's - none here ({lp_q})")
    TG = [(["Marseille France fishing boats harbor", "fishing boats harbor morning"], "Fishing boats in the harbor of Genoa, Italy at "
           "morning", "Marseille France fishing boats harbor morning 4K", "Italy"),
          (["Egypt new capital city construction aerial", "desert city construction cranes"], "NEOM The Line desert city "
           "construction cranes, Saudi Arabia", "Egypt new capital city construction cranes drone 4K", "Saudi Arabia"),
          (["California wildfire forest aerial", "wildfire burning forest night"], "Australia bushfire wildfire burning forest at "
           "night", "California wildfire burning forest at night 4K", "Australia"),
          (["Germany car factory assembly line", "car factory robots"], "Tesla Shanghai Gigafactory robots 4K",
           "BMW car factory robots in Germany 4K", "Shanghai")]
    tg = [(SCC(cflo, s2flo, qs), w, r, c) for qs, w, r, c in TG]
    ok(all((CWHY(w, cc) or "").startswith(f"another place: {c} ") and CWHY(r, cc) is None for cc, w, r, c in tg),
       f"...and the wrong ones are refused: a Genoa, Italy clip for 'Marseille France ...' searches, a Saudi Arabia one for "
       f"'Egypt ...', an Australian one for 'California ...', a Shanghai one for 'Germany ...' - each search's own country kept "
       f"({[(cc, CWHY(w, cc)) for cc, w, r, c in tg]})")
    CAN = "Discovering Mistaken Point: Earth's Oldest Fossils in Canada"
    sc_ed = SCC(cflo, s2flo, ["Ediacaran biota Namibia fossils", "Ediacaran biota Nilpena Australia", "Mistaken Point Canada"])
    vcc = tried(getattr(fetch, "_video_countries", None), cflo)
    ok(isinstance(sc_ed, dict) and set(sc_ed) == {"NA", "AU"} and (CWHY(CAN, sc_ed) or "").startswith("another place: Canada")
       and CWHY(CAN, sc_ed, {"CA"}) is None and CWHY(HAI, sc_o, {"CA"}) is not None
       and isinstance(vcc, frozenset) and "US" in vcc and "PH" not in vcc
       and CWHY("Cage divers off South Australia", {"ZA": ["south africa"]}, {"AU"}) is None,
       f"...a country the video names elsewhere passes, as a place the voice-over says anywhere passes the English rule: the "
       f"Ediacaran line 'Namibia, Australia and Canada' whose first 2 searches name Namibia and Australia keeps its Mistaken Point, "
       f"Canada clip when the plan names Canada elsewhere (fetch._video_countries: every search of the plan, every name said - "
       f"{sorted(vcc) if isinstance(vcc, frozenset) else vcc})")
    QNO = ["hurricane damage aerial", "storm surge coast", "Florida beach at sunset"]
    nop = (tried(fetch._line_places, cfr, s2fr), tried(fetch._line_places, cflo, dict(s2flo, queries=QNO)), SCC(cflo, s2flo, QNO))
    capo = tried(fetch._line_places, cfl, dict(s2fl, queries=["Texas hurricane damage aerial", "Houston flood footage"]))
    en_tx = dict(s2fle, queries=["Texas hurricane damage aerial", "Houston flood footage"])
    cfl_com = fetch._Ctx()
    cfl_com.__dict__.update(vars(cflo), com=True)
    ok(nop == ([], [], {}) and low8(capo) == ["florida"] and low8(lp_en) == ["florida"]
       and low8(tried(fetch._line_places, cfle, en_tx)) == ["florida"] and tried(fetch._caption_places, cfle, en_tx) == []
       and SCC(cfle, en_tx) == {} and SCC(cfl, s2fl, en_tx["queries"]) == {} and SCC(cfl_com, s2flo) == {},
       f"...a search naming no place adds none, never the generic third one; a shot with the caption reads the caption only, as "
       f"before, and no search's country; an English line reads only its own words, never its searches; a commentary video: no "
       f"country rule ({nop}, {capo}, English {lp_en})")
    BK = {"must_show": "La tour Burj Khalifa domine Dubaï",
          "queries": ["Burj Khalifa drone footage", "Dubai skyline at night", "tall skyscraper city aerial"]}
    ok(G.wanted(BK, "fr") == ["Burj Khalifa", "Dubai skyline at night"]
       and G.wanted(dict(BK, must_show_en="The Burj Khalifa towering over Dubai"), "fr")
       == G.wanted(dict(BK, must_show="The Burj Khalifa towering over Dubai"), "en")
       == ["The Burj Khalifa towering over Dubai", "Burj Khalifa", "Dubai skyline at night"],
       f"a French plan made before the caption: the picture check reads its first 2 searches - never the planner's 'safe generic' "
       f"third one, which passed any skyline as the Burj Khalifa line ({G.wanted(BK, 'fr')})")
    RUL = "Вечером в тихом доме над спящими улицами всё ещё горит одно окно."
    RU8 = ("Ночь опускается на деревню. " + RUL + " Никто по-настоящему не спит на этой улице, а собаки лают вдали. "
           "Утро приходит с дождём на крышах, и люди снова идут на работу.")
    n8 = len(SAID)
    cru, s2ru, _ = f8("f8ru", RU8, RUL, None, ms2="Светящееся окно дома ночью")
    ok(getattr(cru, "lang", None) == "" and G.foreign("") is True and G.foreign(None) is False and G.foreign("en") is False
       and tried(fetch._alt_named, cru, s2ru, QW, []) is True
       and tried(fetch._ms_word, "Lit window at night 4K", s2ru, fetch._spoken(cru, s2ru), cru.lang) is True
       and tried(G.wanted, s2ru, cru.lang) == ["lit window at night house"]
       and any("not in English" in x for x in SAID[n8:]),
       f"an old Russian words.json (no \"language\"; vlang: not English, a language it has no words for - '') is no English video: "
       f"shot 304's closest clip and a generic search's English titles are kept, the picture check never reads the Russian "
       f"must_show, the run says so ({getattr(cru, 'lang', None)!r}, {[x for x in SAID[n8:] if 'English' in x][:1]})")
finally:
    os.chdir(ROOT)
    shutil.rmtree(TMP, ignore_errors=True)
print(f"ALL OK ({N[0]} checks)")
