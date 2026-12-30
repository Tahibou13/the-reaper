"""studio/linkdl.py on the download lanes - a dry run (no YouTube, no network, no ffmpeg): yt_dlp is a fake module that records the
options every session was built with (and answers HTTP 403 when told to), the YouTube lock is a recording fake, the lanes are the
real studio.netproxy lanes on two made-up proxies in a temp .env / .lanes folder (their "relay" only names the proxy), every file
goes to a temp folder.

  .venv\\Scripts\\python.exe tools\\linkdl_lanes_selftest.py        -> "ALL OK (N checks)" or the first failed check

What it walks through: a YouTube download inside run_lane (wait=0, under the YouTube lock) with that lane's proxy, info() on light(),
the lane's own login instead of cookies.txt, cookies.txt on the home lane (temp copy removed after), every lane busy = no wait and
the first proxy's lane ridden unlocked WITH its own login (never cookies.txt through it), a dead proxy said in plain words, HTTP 403
-> the other players -> the Safari stream RETRY_GAP_S apart (the lane remembered only when Safari worked; it 403s too -> the normal
stream again), the parts of a refused stream removed before the Safari try / after a failed chain (a first-try failure keeps them
to resume), the wording after a retry, a bot check never retried (through a proxy: that proxy's, no PC-wide block; at home:
blocked.json), Twitch / Kick / other sites with the options of the code before lanes (studio/linkdl.py at da2c844 when git has it,
else a frozen copy of them), 0 proxies = the options of the code before, and no proxy password in any error, log line or
blocked.json text. The final review's cases: a dead / resting free lane while the working first proxy is busy (ridden, never refused),
a bot-check message that only promises a lane able to take the next send, a chat replay read once across a 403 retry, a dropped
connection after a 403 keeping its part, and the 403 advice matching the login the download used. 2026-10-30: a SOCKS5 lane - yt-dlp
gets its relay like an http:// one's, its refused login is said in plain words, the page's box shows it masked."""
import contextlib, glob, io, os, sys, shutil, subprocess, tempfile, time, types, importlib.util

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
TMP = tempfile.mkdtemp(prefix="linkdl_lanes_selftest_")
for k in ("YTA_PROXY", "YTA_PROXIES", "YTA_LANES_DIRECT", "YTA_MAX_LANES", "YTA_LANES_COOKIES", "YTA_NO_YT_LOCK"):
    os.environ.pop(k, None)                                     # the member's own settings never leak into the dry run
os.makedirs(os.path.join(TMP, "tmp"))
tempfile.tempdir = os.path.join(TMP, "tmp")                      # every cookie copy lands here: "none left" is checkable
N = [0]


def ok(cond, what):
    N[0] += 1
    if not cond:
        raise SystemExit(f"FAILED: {what}")
    print(f"  ok  {what}")


def dl_files(base):
    """the .dl* files of one request on the disk (its parts, its finished file)"""
    return sorted(os.path.basename(f) for f in glob.glob(glob.escape(base) + ".dl*")) if base else []


# ------------------------------------------------------------------ the fake world
class DownloadError(Exception):
    pass


class Lock:
    """studio.ytlock.YtLock stand-in: counts the holds, knows whether one is held right now"""
    held, entered = False, 0

    def __enter__(self):
        Lock.held = True; Lock.entered += 1
        return self

    def touch(self):
        pass

    def __exit__(self, *a):
        Lock.held = False


class YDL:
    """yt_dlp.YoutubeDL stand-in: records its options (+ the lane, the lock, the cookie file's text, the time and the request's .dl*
    files on the disk at that moment); parts=True: a failing download first leaves yt-dlp's .part file (the other players' merged
    format f137, the Safari stream's muxed one); fail_extract_for = {clients: error} fails the page read of those players only"""
    made, forbid, fail_extract, fail_download, fail_extract_for, parts = [], set(), None, None, {}, False
    forbid_ck = set()                                        # HTTP 403 only while signed in (YouTube refuses the LOGIN)
    fail_nock = None                                         # a failure only while signed OUT (YouTube's bot check without a login)
    fail_download_for, chat, chat_reads = {}, False, 0       # a download failure of those players only; a VOD with a chat replay
    duration = 3600                                          # the page's length (s): a 36-h walkthrough's for the long-VOD checks

    def __init__(self, opts):
        from studio import netproxy
        self.params = dict(opts)
        ck = opts.get("cookiefile")
        self.base = opts["outtmpl"]["default"].replace(".dl.%(ext)s", "") if opts.get("outtmpl") else None
        self.rec = {"opts": dict(opts), "lane": netproxy._cur(), "lock": Lock.held, "t": time.time(),
                    "cookie": open(ck, encoding="utf-8").read() if ck and os.path.exists(ck) else None, "clients": self.clients(),
                    "files": dl_files(self.base)}
        YDL.made.append(self.rec)

    def clients(self):
        ea = (self.params.get("extractor_args") or {}).get("youtube") or {}
        return tuple(ea["player_client"]) if "player_client" in ea else None

    def __enter__(self):
        return self

    def __exit__(self, *a):
        return False

    def extract_info(self, url, download=False):
        if YDL.fail_nock and not self.rec.get("cookie"):     # yt-dlp's bot check comes from the page read (the player response)
            raise DownloadError(YDL.fail_nock)
        if YDL.fail_extract:
            raise DownloadError(YDL.fail_extract)
        if self.clients() in YDL.fail_extract_for:
            raise DownloadError(YDL.fail_extract_for[self.clients()])
        return {"id": "abcdefghijk", "title": "Fake episode", "duration": YDL.duration, "vcodec": "avc1", "webpage_url": url, "uploader": "Someone",
                "extractor_key": "Youtube", "requested_formats": [{"vcodec": "avc1", "filesize": 4000}, {"vcodec": "none", "filesize": 1000}],
                **({"subtitles": {"live_chat": [{"ext": "json"}]}} if YDL.chat else {})}

    def build_format_selector(self, f):
        return f

    def process_ie_result(self, info, download=True):
        self.rec["ranges"] = self.params.get("download_ranges")
        if self.params.get("writesubtitles") and self.base:      # yt-dlp writes the chat replay BEFORE the media
            YDL.chat_reads += 1
            open(self.base + ".dl.live_chat.json", "w").write("{}")
        refused = self.clients() in YDL.forbid or (self.clients() in YDL.forbid_ck and bool(self.rec.get("cookie")))
        fails = refused or YDL.fail_download or self.clients() in YDL.fail_download_for
        if fails and YDL.parts and self.base:                   # yt-dlp's part file of this try's format
            with open(self.base + (".dl.mp4.part" if self.clients() == ("web_safari",) else ".dl.f137.mp4.part"), "ab") as fh:
                fh.write(b"\0" * 3000)
        if refused:
            raise DownloadError("ERROR: unable to download video data: HTTP Error 403: Forbidden")
        if YDL.fail_download:
            raise DownloadError(YDL.fail_download)
        if self.clients() in YDL.fail_download_for:
            raise DownloadError(YDL.fail_download_for[self.clients()])
        f = self.params["outtmpl"]["default"].replace("%(ext)s", "mp4")
        with open(f, "wb") as fh:
            fh.write(b"\0" * 5000)
        for h in self.params.get("progress_hooks") or []:
            h({"status": "finished", "filename": f, "total_bytes": 5000})
        return dict(info, requested_downloads=[{"filepath": f}])


yt_dlp = types.ModuleType("yt_dlp"); utils = types.ModuleType("yt_dlp.utils")
utils.DownloadError = DownloadError
utils.download_range_func = lambda chapters, ranges: ("ranges", tuple(tuple(r) for r in ranges))
yt_dlp.YoutubeDL, yt_dlp.utils = YDL, utils
sys.modules["yt_dlp"], sys.modules["yt_dlp.utils"] = yt_dlp, utils

from studio import ytlock, netproxy, linkdl                      # noqa: E402
ytlock.YtLock = Lock
GAP = linkdl.RETRY_GAP_S = 0.3                                   # the pause between two tries, short for the dry run (measured below)

ENV, LANES = os.path.join(TMP, ".env"), os.path.join(TMP, ".lanes")
netproxy.ENV_FILE, netproxy.LANE_DIR, netproxy.HANDOVER_S = ENV, LANES, 0
netproxy.relay = lambda up: "RELAY<" + up + ">"                  # the opts name the lane's proxy (in memory, only in this test)
SAID, EVERY_LINE = [], []                                       # this call's lines / every line of the whole run
netproxy.say = lambda *a: (SAID.append(" ".join(map(str, a))), EVERY_LINE.append(" ".join(map(str, a))))
EV = []
_run_lane, _light = netproxy.run_lane, netproxy.light


def run_lane(what="a download", wait=None):
    EV.append(("run_lane", what, wait, Lock.held))
    return _run_lane(what, wait)


def light(what="a YouTube lookup", wait=20):
    EV.append(("light", what, wait, Lock.held))
    return _light(what, wait)


netproxy.run_lane, netproxy.light = run_lane, light


class NF:
    """studio.nichefinder stand-in: the shared block file"""
    blocked = []

    @staticmethod
    def _check_block():
        pass

    @staticmethod
    def _blocked(msg):
        NF.blocked.append(msg)


P1 = "http://alice:s3cretPass1@10.0.0.1:8001"
P2 = "http://bob:s3cretPass2@10.0.0.2:8002"
HOME_CK = "# Netscape HTTP Cookie File\n.youtube.com\tTRUE\t/\tTRUE\t0\tSID\thome-login\n"
LANE_CK = "# Netscape HTTP Cookie File\n.youtube.com\tTRUE\t/\tTRUE\t0\tSID\tlane2-login\n"
LANE1_CK = "# Netscape HTTP Cookie File\n.youtube.com\tTRUE\t/\tTRUE\t0\tSID\tlane1-own-login\n"
open(os.path.join(TMP, "cookies.txt"), "w", encoding="utf-8").write(HOME_CK)
os.makedirs(LANES)
open(os.path.join(LANES, "cookies_Lbob.txt"), "w", encoding="utf-8").write(LANE_CK)
open(os.path.join(LANES, "cookies_Lalice.txt"), "w", encoding="utf-8").write(LANE1_CK)
OUT = os.path.join(TMP, "out"); os.makedirs(OUT)
YT, YT2 = "https://www.youtube.com/watch?v=abcdefghijk", "https://youtu.be/bcdefghijkl"
TWITCH, KICK, OTHER = ("https://www.twitch.tv/videos/123456789", "https://kick.com/somebody/videos/0123abcd-0123-4567-89ab-0123456789ab",
                       "https://vimeo.com/123456789")


def patch(mod):
    """the same fakes on linkdl and on the code before lanes: files in TMP, no DNS, no ffprobe"""
    mod.ROOT = TMP
    mod._public_host = lambda url: None
    mod._probe = lambda f: {"v": "h264", "h": 720, "a": "aac", "dur": 3600.0}
    mod._nf = lambda: NF
    return mod


patch(linkdl)
ORIG = None                                                      # studio/linkdl.py before the lanes (da2c844), when git has it
try:
    src = subprocess.run(["git", "-C", ROOT, "show", "da2c844:studio/linkdl.py"], capture_output=True, text=True, timeout=30)
    if src.returncode == 0 and "def _download_stream" in src.stdout:
        p = os.path.join(TMP, "linkdl_before_lanes.py")
        open(p, "w", encoding="utf-8").write(src.stdout)
        spec = importlib.util.spec_from_file_location("linkdl_before_lanes", p)
        ORIG = importlib.util.module_from_spec(spec); spec.loader.exec_module(ORIG); patch(ORIG)
except (OSError, subprocess.SubprocessError):
    ORIG = None


def env(*lines):
    open(ENV, "w", encoding="utf-8").write("".join(l + "\n" for l in lines))
    fresh()


def fresh(down=()):
    """every saved proxy 'checked and working' (no handshake), the ones in down 'not working'; no remembered 403 lanes"""
    netproxy._STATE.clear()
    for l in netproxy.lanes(every=True):
        if l["proxy"]:
            netproxy._STATE[l["proxy"]] = ("the proxy refused the login - check the user name and password your provider shows"
                                           if l["proxy"] in down else "", time.time())
    linkdl._SAFARI.clear()


def clear():
    YDL.made.clear(); EV.clear(); SAID.clear(); Lock.entered = 0


def reset():
    """no fake failure set any more (and the records cleared)"""
    clear(); YDL.forbid = set(); YDL.forbid_ck = set(); YDL.fail_extract = YDL.fail_download = None; YDL.fail_extract_for = {}; YDL.parts = False
    YDL.fail_download_for = {}; YDL.chat = False; YDL.chat_reads = 0; YDL.fail_nock = None; YDL.duration = 3600


def get(url, mod=linkdl, **kw):
    clear()                                                      # the records only: a fake failure set before the call stays
    out = os.path.join(OUT, f"dl_{time.time_ns()}.mp4")
    return mod.download(url, out, min_free=0, **kw)


def plain(opts):
    """options without the per-call parts: progress hooks (closures) -> how many, the cookie copy (a random temp name) -> a mark"""
    o = {k: v for k, v in opts.items() if k not in ("progress_hooks", "outtmpl")}
    o["progress_hooks"] = len(opts.get("progress_hooks") or [])
    if o.get("cookiefile"):
        o["cookiefile"] = "<temp copy>"
    return o


def leftovers():
    return [f for f in os.listdir(os.path.join(TMP, "tmp")) if "cookies" in f]


def held():
    return dict(netproxy._HELD)


def hold(n):
    return netproxy.take(1, "selftest holder", timeout=0, pick=lambda l: l["n"] == n)[0]


def raises(fn):
    try:
        fn()
    except linkdl.LinkError as e:
        return str(e)
    return None


FMT = linkdl._fmt(1080)
SNAP_PLAIN = {"quiet": True, "no_warnings": True, "noprogress": True, "noplaylist": True, "format": FMT, "merge_output_format": "mp4",
              "socket_timeout": 60, "retries": 3, "fragment_retries": 3, "continuedl": True, "concurrent_fragment_downloads": 1,
              "progress_hooks": 1}                       # the options the code before lanes gave a Twitch / Kick / other link (frozen)
SNAP_YT = dict(SNAP_PLAIN, js_runtimes={"node": {}}, remote_components=["ejs:github"], cookiefile="<temp copy>")


try:
    # ---------------------------------------------------------------- 0 proxies: exactly as before
    print("0 proxies saved (the home connection):")
    env()
    r = get(YT)
    m = YDL.made
    ok(len(m) == 1 and m[0]["lane"] is not None and m[0]["lane"]["proxy"] == "" and not m[0]["lane"]["locked"],
       "a YouTube download rides the one unlocked home lane (no lock file, no proxy)")
    ok("proxy" not in m[0]["opts"] and "extractor_args" not in m[0]["opts"], "no proxy and yt-dlp's default players on the first try")
    ok(m[0]["cookie"] == HOME_CK and not leftovers(), "the home cookies.txt rides as a temp copy, removed after the download")
    new = plain(m[0]["opts"])
    ok(new == SNAP_YT, "the YouTube options equal the code before lanes (frozen copy)")
    if ORIG is not None:
        rr = get(YT, mod=ORIG)
        ok(plain(YDL.made[0]["opts"]) == new, "the code before lanes (git da2c844) gives the same YouTube options")
        ok(r == rr, "...and the same result for the member")
    reset(); r2 = linkdl.download(YT, os.path.join(OUT, "w.mp4"), min_free=0, window=(10, 70))
    ok(YDL.made[0]["clients"] == tuple(linkdl.CLIENTS) and YDL.made[0]["ranges"] == ("ranges", ((10.0, 70.0),))
       and r2["window"] == [10.0, 70.0], "a stream window: the players of before + only the window (download ranges)")
    if ORIG is not None:
        new = plain(YDL.made[0]["opts"]); reset(); ORIG.download(YT, os.path.join(OUT, "w2.mp4"), min_free=0, window=(10, 70))
        ok(plain(YDL.made[0]["opts"]) == new, "the code before lanes gives the same stream-window options")
    ok(not os.path.exists(LANES) or not [f for f in os.listdir(LANES) if f.endswith(".lock")], "no lane lock file was ever written")
    ok(not [l for l in SAID if "[lanes]" in l], "no lane line is printed (nothing changes for the member)")

    # ---------------------------------------------------------------- a window of a VOD longer than 24 h (2026-11-22)
    # (every window of the 36-h GTA 6 story walkthrough was refused: "This VOD is 36.1 h long - the most this tool reads is 24 h" -
    # a window reads only its own seconds, so the VOD's length is no reason; the whole-VOD downloads keep their limits)
    print("a window of a VOD longer than 24 h (the 36-h walkthrough):")
    LONG = 129958                                                # 36 h 05 min 58 s
    for name, url in (("YouTube", YT), ("Twitch", TWITCH)):
        reset(); YDL.duration = LONG
        msg = raises(lambda: get(url, window=(64800, 64820), max_s=70))
        r_ = YDL.made[-1] if YDL.made else {}
        ok(msg is None and r_.get("ranges") == ("ranges", ((64800.0, 64820.0),)),
           f"{name}: a 20-s window at 18:00:00 is downloaded - only those seconds (download ranges), never the VOD (refused: {msg or 'no'})")
    reset(); YDL.duration = LONG
    r3 = linkdl.download(YT, os.path.join(OUT, "deep.mp4"), min_free=0, window=(127800, 127820), max_s=70)
    ok(r3["window"] == [127800.0, 127820.0] and r3["vod_duration"] == LONG and r3["duration"] == 20.0,
       "...and one at 35:30:00: the window, its 20 s, the VOD's real length in the answer")
    reset(); YDL.duration = LONG
    msg = raises(lambda: linkdl.download(YT, os.path.join(OUT, "end.mp4"), min_free=0, window=(LONG + 5, LONG + 25)))
    ok(msg and "starts at" in msg and not [m_ for m_ in YDL.made if m_.get("ranges")], f"a window after its end is still refused ({msg})")
    reset(); YDL.duration = LONG
    msg = raises(lambda: linkdl.download(YT, os.path.join(OUT, "big.mp4"), min_free=0, window=(1000, 1200), max_s=70))
    ok(msg and "the most this tool downloads at once" in msg, f"the window's own limit holds (max_s) ({msg})")
    reset(); YDL.duration = LONG
    msg = raises(lambda: get(YT))
    ok(msg and "36.1 h long" in msg and "the most this tool downloads is 6 h" in msg and not [m_ for m_ in YDL.made if "ranges" in m_],
       f"the WHOLE VOD (no window) is still refused - a whole download keeps max_s ({msg})")
    reset(); YDL.duration = LONG
    msg = raises(lambda: linkdl.download(TWITCH, os.path.join(OUT, "snd.mp4"), min_free=0, audio_if_longer=5400))
    ok(msg and "(sound only)" in msg and "12 h" in msg, f"...and its sound-only scan keeps AUDIO_MAX_S ({msg})")
    reset()

    # ---------------------------------------------------------------- two proxies: lanes
    print("two download proxies (lane 2 has its own YouTube login):")
    env(f"YTA_PROXY={P1}", f"YTA_PROXIES={P2}  # login:Lbob")
    ls = netproxy.lanes()
    ok([l["proxy"] for l in ls] == [P1, P2] and ls[1]["cookies"], "the lanes are the two proxies, lane 2 with its own login")
    r = get(YT)
    m = YDL.made[0]
    ok([e[0] for e in EV] == ["run_lane"] and EV[0][2] == 0 and EV[0][3], "a download takes run_lane(wait=0) INSIDE the YouTube lock")
    ok(Lock.entered == 1 and m["lock"], "the YouTube lock is still taken and held while yt-dlp runs")
    ok(m["lane"]["n"] == 1 and m["opts"].get("proxy") == f"RELAY<{P1}>", "yt-dlp runs on that lane with that lane's proxy (lane 1)")
    ok(m["cookie"] == HOME_CK, "a lane without its own login carries cookies.txt (one login on this download's ONE lane, fetch.py's rule)")
    ok(not held() and not leftovers(), "the lane is given back and the cookie copy removed")
    l1 = hold(1)
    r = get(YT)
    m = YDL.made[0]
    ok(m["lane"]["n"] == 2 and m["opts"].get("proxy") == f"RELAY<{P2}>", "lane 1 busy: the download takes the free lane 2")
    ok(m["cookie"] == LANE_CK and HOME_CK not in (m["cookie"] or ""), "lane 2 uses its OWN YouTube login, not the home cookies.txt")
    ok(not leftovers() and list(held()) == [l1["id"]], "its login copy is removed after; only the test's own lane 1 stays held")
    l2 = hold(2)
    t0 = time.time(); r = get(YT); dt = time.time() - t0
    m = YDL.made[0]
    ok(dt < 3 and m["opts"].get("proxy") == f"RELAY<{P1}>",
       f"every lane busy: no wait under the YouTube lock ({dt:.1f} s), the first proxy as before lanes existed")
    ok(m["lane"] and m["lane"]["n"] == 1 and sorted(held()) == sorted([l1["id"], l2["id"]]) and m["cookie"] == HOME_CK,
       "...riding lane 1 unlocked (its lock stays the other job's), cookies.txt on it as lane 1 has no login of its own")
    ok(any("every download lane is busy" in s and "selftest holder" in s for s in SAID), "...and it says so in one line")
    reset(); i = linkdl.info(YT)
    ok(YDL.made[0]["lane"]["n"] == 1 and YDL.made[0]["opts"].get("proxy") == f"RELAY<{P1}>" and YDL.made[0]["cookie"] == HOME_CK,
       "info() with every lane busy: lane 1's IP unlocked, the same login rule")
    netproxy.release(l1); netproxy.release(l2)
    ok(not held() and not leftovers(), "nothing held by the busy-lane downloads, no cookie copy left")

    print("every lane busy and lane 1 has its own YouTube login (another job holds it):")
    env(f"YTA_PROXY={P1}  # login:Lalice", f"YTA_PROXIES={P2}")
    ok([(l["n"], bool(l["cookies"])) for l in netproxy.lanes()] == [(1, True), (2, False)], "lane 1 carries its own login")
    l1, l2 = hold(1), hold(2)
    reset(); r = get(YT); m = YDL.made[0]
    ok(m["opts"].get("proxy") == f"RELAY<{P1}>" and m["cookie"] == LANE1_CK and HOME_CK not in (m["cookie"] or ""),
       "download(): lane 1's IP AND lane 1's own login - never the home cookies.txt through that proxy")
    reset(); i = linkdl.info(YT); m = YDL.made[0]
    ok(m["opts"].get("proxy") == f"RELAY<{P1}>" and m["cookie"] == LANE1_CK, "info(): lane 1's IP and its own login too")
    reset(); r = linkdl.download(YT, os.path.join(OUT, "bw.mp4"), min_free=0, window=(10, 70)); m = YDL.made[0]
    ok(m["opts"].get("proxy") == f"RELAY<{P1}>" and m["cookie"] == LANE1_CK, "a stream window: the same")
    ok(sorted(held()) == sorted([l1["id"], l2["id"]]) and not leftovers(), "the other job keeps both lanes, no login copy left")
    netproxy.release(l1); netproxy.release(l2)
    env(f"YTA_PROXY={P1}", f"YTA_PROXIES={P2}  # login:Lbob")
    reset(); i = linkdl.info(YT)
    ok([e[0] for e in EV] == ["light"] and EV[0][2] == 0 and EV[0][3], "info() takes a quick lane: light(wait=0) inside the lock")
    ok(YDL.made[0]["opts"].get("proxy") == f"RELAY<{P1}>" and YDL.made[0]["opts"].get("skip_download") and i["title"] == "Fake episode",
       "info() reads the page on that lane, nothing downloaded")
    ok(not held() and not leftovers(), "info(): lane back, cookie copy removed")
    fresh(down=(P1,))
    reset(); r = get(YT)
    ok(YDL.made[0]["lane"]["n"] == 2 and YDL.made[0]["opts"].get("proxy") == f"RELAY<{P2}>", "a dead lane 1 is passed over: the working lane 2 downloads")
    fresh(down=(P1, P2))
    reset(); msg = raises(lambda: get(YT))
    ok(msg and msg.startswith("The download proxy is not working") and not YDL.made and not held(),
       "every proxy dead: plain words, nothing sent to YouTube, the lane given back")
    fresh()

    # ---------------------------------------------------------------- HTTP 403 -> the other players -> the Safari stream
    print("HTTP 403 on YouTube's media:")
    reset(); YDL.forbid = {None, tuple(linkdl.CLIENTS)}
    r = linkdl.download(YT, os.path.join(OUT, "s1.mp4"), min_free=0)
    ok([x["clients"] for x in YDL.made] == [None, None, tuple(linkdl.CLIENTS), ("web_safari",)] and os.path.exists(os.path.join(OUT, "s1.mp4"))
       and [bool(x["cookie"]) for x in YDL.made] == [True, False, True, True],
       "default players -> the same once more WITHOUT the login -> (login back on) mweb/tv_simply/web_embedded/web_safari -> web_safari alone: downloaded")
    ok(P1 in linkdl._SAFARI and any("using the Safari stream" in s for s in SAID), "the lane is remembered and it says 'using the Safari stream'")
    gaps = [b["t"] - a["t"] for a, b in zip(YDL.made, YDL.made[1:])]
    ok(len(gaps) == 3 and min(gaps) >= GAP * 0.95, f"the tries are RETRY_GAP_S apart, never back to back ({', '.join(f'{g:.2f}' for g in gaps)} s)")
    reset(); YDL.forbid = {None, tuple(linkdl.CLIENTS)}
    linkdl.download(YT, os.path.join(OUT, "s2.mp4"), min_free=0)
    ok([x["clients"] for x in YDL.made] == [("web_safari",)], "the next download on that lane goes straight to the Safari stream")
    reset(); YDL.forbid = {("web_safari",)}
    linkdl.download(YT, os.path.join(OUT, "s2b.mp4"), min_free=0)
    ok([x["clients"] for x in YDL.made] == [("web_safari",), ("web_safari",), None] and P1 not in linkdl._SAFARI and os.path.exists(os.path.join(OUT, "s2b.mp4"))
       and any("normal stream again" in s for s in SAID), "the remembered Safari stream 403s too: forgotten, the normal stream downloads")
    l1 = hold(1); reset(); YDL.forbid = {tuple(linkdl.CLIENTS)}
    linkdl.download(YT2, os.path.join(OUT, "s3.mp4"), min_free=0)
    ok(YDL.made[0]["lane"]["n"] == 2 and YDL.made[0]["clients"] is None and len(YDL.made) == 1, "another lane (IP) starts with the normal stream")
    netproxy.release(l1); fresh()
    reset(); YDL.forbid = {tuple(linkdl.CLIENTS)}
    r = linkdl.download(YT, os.path.join(OUT, "s4.mp4"), min_free=0, window=(100, 160))
    ok([x["clients"] for x in YDL.made] == [tuple(linkdl.CLIENTS), tuple(linkdl.CLIENTS), ("web_safari",)]
       and YDL.made[-1]["ranges"] == ("ranges", ((100.0, 160.0),)),
       "a stream window: its players -> Safari, still only the window (no whole 2-h file)")
    fresh(); reset(); YDL.forbid = {None, tuple(linkdl.CLIENTS), ("web_safari",)}
    msg = raises(lambda: linkdl.download(YT, os.path.join(OUT, "s5.mp4"), min_free=0))
    ok(len(YDL.made) == 4 and msg and "Safari" in msg and "Nothing was retried" not in msg and "WITHOUT" in msg,
       "403 everywhere: 4 tries (one signed out), then plain words - it says the login is not the (only) cause")
    ok(not linkdl._SAFARI, "a total failure remembers no Safari-only IP (the next link tries the normal stream again)")
    reset(); YDL.forbid = {None, tuple(linkdl.CLIENTS), ("web_safari",)}
    raises(lambda: linkdl.download(YT, os.path.join(OUT, "s5b.mp4"), min_free=0))
    ok([x["clients"] for x in YDL.made] == [None, None, tuple(linkdl.CLIENTS), ("web_safari",)], "...and the next link does try the normal stream first")

    print("YouTube refuses the LOGIN (the builder PC, 2026-11-11: every download 403'd with the cookies, worked signed out):")
    fresh(); reset(); YDL.forbid_ck = {None}
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        linkdl.download(YT, os.path.join(OUT, "ck1.mp4"), min_free=0)
    ok([x["clients"] for x in YDL.made] == [None, None] and YDL.made[0]["cookie"] and not YDL.made[1]["cookie"]
       and os.path.exists(os.path.join(OUT, "ck1.mp4")), "a 403 while signed in: the same players once more WITHOUT the login - downloaded")
    ok("worked WITHOUT it" in buf.getvalue() and "export a fresh one" in buf.getvalue() and not linkdl._SAFARI,
       "...it says the login is refused (export a fresh one), and no Safari-only IP is remembered")
    ok(not held() and not leftovers(), "...the dropped login's temp copy is removed at once (nothing left)")
    fresh(); reset(); YDL.forbid_ck = {tuple(linkdl.CLIENTS)}
    with contextlib.redirect_stdout(io.StringIO()):
        linkdl.download(YT, os.path.join(OUT, "ck2.mp4"), min_free=0, window=(100, 160))
    ok([x["clients"] for x in YDL.made] == [tuple(linkdl.CLIENTS), tuple(linkdl.CLIENTS)] and os.path.exists(os.path.join(OUT, "ck2.mp4")),
       "a stream window (the cue finder's): the same players signed out - never straight to the Safari stream (it had no format)")
    env(); reset(); NF.blocked.clear(); YDL.forbid_ck = {None}
    YDL.fail_nock = "ERROR: [youtube] abc: Sign in to confirm you're not a bot"
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        msg = raises(lambda: linkdl.download(YT, os.path.join(OUT, "ck3.mp4"), min_free=0))
    m3 = YDL.made
    ok(msg is None and [x["clients"] for x in m3] == [None, None, tuple(linkdl.CLIENTS)]
       and [bool(x["cookie"]) for x in m3] == [True, False, True] and os.path.exists(os.path.join(OUT, "ck3.mp4")),
       f"the signed-out retry meets a bot check: the login goes back on and the chain goes on (the other players) - downloaded ({msg})")
    ok(not NF.blocked and "worked WITHOUT it" not in buf.getvalue() and not leftovers(),
       "...that bot check is no verdict: no PC-wide block (blocked.json), no 'refused login' message, no temp copy left")
    env(); reset(); NF.blocked.clear(); YDL.forbid_ck = {tuple(linkdl.CLIENTS)}
    YDL.fail_nock = "ERROR: [youtube] abc: Sign in to confirm you're not a bot"
    with contextlib.redirect_stdout(io.StringIO()):
        msg = raises(lambda: linkdl.download(YT, os.path.join(OUT, "ck3w.mp4"), min_free=0, window=(100, 160)))
    ok(msg is None and [bool(x["cookie"]) for x in YDL.made] == [True, False, True] and not NF.blocked and not leftovers(),
       f"a stream window: the signed-out retry's bot check is no verdict either - no blocked.json ({msg})")
    env(); reset(); NF.blocked.clear(); YDL.forbid = {None, tuple(linkdl.CLIENTS), ("web_safari",)}
    with contextlib.redirect_stdout(io.StringIO()):
        msg = raises(lambda: linkdl.download(YT, os.path.join(OUT, "ck4.mp4"), min_free=0))
    ok([bool(x["cookie"]) for x in YDL.made] == [True, False, True, True] and msg and "WITHOUT your cookies.txt" in msg
       and "refusing your IP" in msg and not NF.blocked and not leftovers(),
       "403 signed in AND signed out: the other players signed in, then the advice says the IP (not the login) is refused")
    env(f"YTA_PROXY={P1}", f"YTA_PROXIES={P2}  # login:Lbob"); reset(); YDL.forbid_ck = {None}
    l1 = hold(1)
    try:
        with contextlib.redirect_stdout(io.StringIO()):
            msg = raises(lambda: get(YT))
    finally:
        netproxy.release(l1)
    ok(msg is None and YDL.made[0]["lane"]["n"] == 2 and [x["clients"] for x in YDL.made] == [None, tuple(linkdl.CLIENTS)]
       and all(x["cookie"] == LANE_CK for x in YDL.made),
       "a lane's OWN login is never dropped (its IP is bot-checked without one): the other players, with that login")
    fresh(); reset(); YDL.forbid = {tuple(linkdl.CLIENTS)}
    l1 = hold(1)
    try:
        linkdl.download(YT, os.path.join(OUT, "ck5.mp4"), min_free=0, window=(100, 160))
    finally:
        netproxy.release(l1)
    ok([x["clients"] for x in YDL.made] == [tuple(linkdl.CLIENTS), ("web_safari",)] and all(x["cookie"] == LANE_CK for x in YDL.made)
       and YDL.made[-1]["ranges"] == ("ranges", ((100.0, 160.0),)) and P2 in linkdl._SAFARI
       and any("using the Safari stream" in s for s in SAID),
       "a stream window on a lane with its own login (nothing to drop): its players -> Safari with that login, still only the window")
    env(); reset(); YDL.forbid_ck = {None}; YDL.parts = True
    real_info = YDL.extract_info

    def _audio_signed_out(self, url, download=False):
        r = real_info(self, url, download)
        return dict(r, vcodec="none", requested_formats=[{"vcodec": "none", "filesize": 1000}]) if not self.rec.get("cookie") else r
    YDL.extract_info = _audio_signed_out
    try:
        with contextlib.redirect_stdout(io.StringIO()):
            msg = raises(lambda: linkdl.download(YT, os.path.join(OUT, "ck6.mp4"), min_free=0))
    finally:
        YDL.extract_info = real_info
    ok(msg is None and [x["clients"] for x in YDL.made] == [None, None, tuple(linkdl.CLIENTS)]
       and [bool(x["cookie"]) for x in YDL.made] == [True, False, True] and YDL.made[2]["files"] == ["ck6.dl.f137.mp4.part"]
       and os.path.exists(os.path.join(OUT, "ck6.mp4")),
       f"the signed-out try offered sound only: no verdict - the login back on, the other players resume the part ({msg})")
    env(f"YTA_PROXY={P1}", f"YTA_PROXIES={P2}  # login:Lbob"); reset()

    print("the parts of a refused stream:")
    fresh(); reset(); YDL.parts = True; YDL.forbid = {None, tuple(linkdl.CLIENTS), ("web_safari",)}
    pod = os.path.join(OUT, "pod.mp4")
    raises(lambda: linkdl.download(YT, pod, min_free=0))
    ok([x["files"] for x in YDL.made] == [[], ["pod.dl.f137.mp4.part"], ["pod.dl.f137.mp4.part"], []],
       "the signed-out retry and the other players resume the first try's part; the Safari try (another format) starts with none")
    ok(dl_files(os.path.join(OUT, "pod")) == [], "a 403 chain that fails for good leaves no .part file (no GBs left in the project)")
    fresh(); reset(); YDL.parts = True; YDL.forbid = {tuple(linkdl.CLIENTS)}
    linkdl.download(YT, os.path.join(OUT, "podw.mp4"), min_free=0, window=(5, 65))
    ok([x["files"] for x in YDL.made] == [[], ["podw.dl.f137.mp4.part"], []] and os.path.exists(os.path.join(OUT, "podw.mp4")) and dl_files(os.path.join(OUT, "podw")) == [],
       "a stream window: the Safari try starts with no part of the refused stream either")
    fresh(); reset(); YDL.parts = True; YDL.fail_download = "ERROR: unable to download video data: Connection reset by peer"
    msg = raises(lambda: linkdl.download(YT, os.path.join(OUT, "pod2.mp4"), min_free=0))
    ok(len(YDL.made) == 1 and msg and dl_files(os.path.join(OUT, "pod2")) == ["pod2.dl.f137.mp4.part"],
       "a dropped connection on the first try keeps its part: sending the link again resumes it (as before lanes)")

    print("what the member reads after a retry:")
    fresh(); reset(); YDL.forbid = {None}
    YDL.fail_extract_for = {tuple(linkdl.CLIENTS): "ERROR: [youtube] abcdefghijk: Requested format is not available. Use --list-formats"}
    msg = raises(lambda: linkdl.download(YT, os.path.join(OUT, "s7.mp4"), min_free=0))
    ok([x["clients"] for x in YDL.made] == [None, None, tuple(linkdl.CLIENTS)] and msg and "Nothing was retried" not in msg and "tried too" in msg,
       "403, then 'no format' on the other players: it says they were tried (never 'Nothing was retried')")
    fresh(); reset(); YDL.fail_extract = "ERROR: [youtube] abcdefghijk: Requested format is not available. Use --list-formats"
    msg = raises(lambda: linkdl.download(YT, os.path.join(OUT, "s8.mp4"), min_free=0))
    ok(len(YDL.made) == 1 and msg and "Nothing was retried" in msg, "'no format' on the first try: 'Nothing was retried' (true there)")

    print("a bot check through a download proxy:")
    fresh(); reset(); NF.blocked.clear()
    YDL.fail_download = "ERROR: [youtube] abc: HTTP Error 403: Sign in to confirm you're not a bot"
    msg = raises(lambda: linkdl.download(YT, os.path.join(OUT, "s6.mp4"), min_free=0))
    ok(len(YDL.made) == 1 and msg and "blocking your download proxy" in msg and "alice:***@10.0.0.1:8001" in msg and "s3cretPass1" not in msg,
       "never retried, and the member reads that proxy's name (masked), not 'this PC'")
    ok(not NF.blocked and "blocking this PC" not in msg, "no PC-wide block (blocked.json): the home connection and the other lanes go on")
    ok(netproxy._down(P1) and "proxy lane 1" in msg and "own YouTube login" in msg, "that lane rests 10 min; the fix (its own login, lane 1) is named")
    reset(); r = get(YT)
    ok(YDL.made[0]["lane"]["n"] == 2 and not NF.blocked, "the next link takes the other lane")
    fresh(); reset(); YDL.fail_extract = "ERROR: [youtube] abc: Sign in to confirm you're not a bot"
    l1 = hold(1); msg = raises(lambda: linkdl.info(YT2)); netproxy.release(l1)
    ok(msg and "blocking your download proxy" in msg and "bob:***@10.0.0.2:8002" in msg and "refused too" in msg and not NF.blocked,
       "info() on lane 2 (its own login): that proxy named, its own login to renew, no PC-wide block")
    env(); reset(); NF.blocked.clear()
    YDL.fail_download = "ERROR: [youtube] abc: HTTP Error 403: Sign in to confirm you're not a bot"
    msg = raises(lambda: linkdl.download(YT, os.path.join(OUT, "s9.mp4"), min_free=0))
    ok(len(YDL.made) == 1 and msg and "blocking this PC" in msg and NF.blocked, "no proxy (the home connection): the block is written for every tool, as before")
    env(f"YTA_PROXY={P1}", f"YTA_PROXIES={P2}  # login:Lbob")

    # ---------------------------------------------------------------- the final review's findings (2026-10-24)
    print("a dead or resting free lane while the working first proxy is busy:")
    env(f"YTA_PROXY={P1}", f"YTA_PROXIES={P2}  # login:Lbob"); fresh(down=(P2,))
    l1 = hold(1); reset(); r = get(YT); m = YDL.made[0]
    ok(m["opts"].get("proxy") == f"RELAY<{P1}>" and m["lane"]["n"] == 1 and list(held()) == [l1["id"]],
       "lane 2 known dead, lane 1 busy: the link rides lane 1 (the first proxy) unlocked and downloads - never refused")
    reset(); i = linkdl.info(YT)
    ok(YDL.made and YDL.made[0]["opts"].get("proxy") == f"RELAY<{P1}>", "info(): the same, never 'the proxy is not working'")
    fresh(); netproxy._STATE.pop(P2, None)
    real_check1 = netproxy._check1
    netproxy._check1 = lambda: ("the proxy did not answer in 10 s" if netproxy.proxy() == P2 else real_check1())
    try:
        reset(); r = get(YT); m = YDL.made[0]
        ok(m["opts"].get("proxy") == f"RELAY<{P1}>" and list(held()) == [l1["id"]],
           "lane 2 found dead only by its handshake: given back, the link rides the busy first proxy")
    finally:
        netproxy._check1 = real_check1
    netproxy.release(l1)

    print("the bot-check message only promises a lane that can take the next send:")
    fresh(); l2 = hold(2); reset(); NF.blocked.clear()
    YDL.fail_download = "ERROR: [youtube] abc: HTTP Error 403: Sign in to confirm you're not a bot"
    msg = raises(lambda: get(YT))
    ok(msg and "in ~10 min" in msg and "another lane takes it" not in msg, "lane 1 bot-checked, lane 2 busy: 'send it again in ~10 min'")
    reset(); msg2 = raises(lambda: get(YT))
    ok(msg2 and msg2.startswith("The download proxy is not working") and not YDL.made, "...and indeed a resend now is refused (lane 1 rests)")
    netproxy.release(l2)
    fresh(); l1 = hold(1); reset(); YDL.fail_download = "ERROR: [youtube] abc: HTTP Error 403: Sign in to confirm you're not a bot"
    msg = raises(lambda: get(YT))
    ok(msg and "another lane takes it" in msg, "lane 2 bot-checked, lane 1 (the first proxy) busy: 'another lane takes it'")
    reset(); r = get(YT)
    ok(r and YDL.made[0]["opts"].get("proxy") == f"RELAY<{P1}>", "...and it does: the resend rides the busy first proxy")
    netproxy.release(l1)

    print("a stream's chat replay is read once, even across a 403 retry:")
    fresh(); reset(); YDL.chat = True; YDL.forbid = {tuple(linkdl.CLIENTS)}
    r = linkdl.download(YT, os.path.join(OUT, "chat", "vod.mp4"), min_free=0, window=(10, 70), chat=True)
    ok([x["clients"] for x in YDL.made] == [tuple(linkdl.CLIENTS), tuple(linkdl.CLIENTS), ("web_safari",)] and YDL.chat_reads == 1,
       "403 on the media after the chat was read: neither the signed-out retry nor the Safari try reads the chat again")
    ok(r.get("chat") and os.path.exists(r["chat"]) and dl_files(os.path.join(OUT, "chat", "vod")) == [],
       "...the chat from the first try is the one delivered (chat_raw.json), no file left behind")

    print("a dropped connection after a 403 keeps the working stream's part:")
    fresh(); reset(); YDL.parts = True; YDL.forbid = {None}
    YDL.fail_download_for = {tuple(linkdl.CLIENTS): "ERROR: unable to download video data: Connection reset by peer"}
    msg = raises(lambda: linkdl.download(YT, os.path.join(OUT, "pod3.mp4"), min_free=0))
    ok(msg and msg.startswith("The download failed") and dl_files(os.path.join(OUT, "pod3")) == ["pod3.dl.f137.mp4.part"],
       "403, then the other players lose the connection: their part is kept (the next send resumes it, not from zero)")

    print("the HTTP 403 advice fits the login this download used:")
    FORBID_ALL = {None, tuple(linkdl.CLIENTS), ("web_safari",)}
    env(f"YTA_PROXY={P1}  # login:Lalice", f"YTA_PROXIES={P2}"); reset(); YDL.forbid = FORBID_ALL
    msg = raises(lambda: get(YT))
    ok(msg and "own YouTube login may have expired" in msg and "proxy lane 1" in msg and "cookies.txt" not in msg,
       "a lane with its own login: renew THAT login (never 'export a fresh cookies.txt', which it does not use)")
    env(f"YTA_PROXY={P1}", f"YTA_PROXIES={P2}  # login:Lbob"); reset(); YDL.forbid = FORBID_ALL
    msg = raises(lambda: get(YT))
    ok(msg and "cookies.txt" in msg and "add this login to my proxy lane 1" in msg, "a proxy without its own login: cookies.txt, or give it one (lane 1)")
    env(); reset(); YDL.forbid = FORBID_ALL; NF.blocked.clear()
    msg = raises(lambda: get(YT))
    ok(msg and "cookies.txt" in msg and "proxy" not in msg, "no proxy at all: cookies.txt or wait - no advice about a proxy the member does not have")
    reset(); YDL.forbid_ck = set(FORBID_ALL); YDL.fail_nock = "ERROR: [youtube] abc: Sign in to confirm you're not a bot"; NF.blocked.clear()
    with contextlib.redirect_stdout(io.StringIO()):
        msg = raises(lambda: get(YT))
    ok(msg and "export a fresh one" in msg and "WITHOUT" not in msg and "proxy" not in msg and not NF.blocked,
       "no proxy, the signed-out retry bot-checked, every signed-in stream 403s: the plain cookies.txt-or-wait advice")
    env(f"YTA_PROXY={P1}", f"YTA_PROXIES={P2}  # login:Lbob")

    # ---------------------------------------------------------------- a SOCKS5 lane (2026-10-30: some providers sell only SOCKS5)
    print("a SOCKS5 proxy as a lane:")
    P3 = "socks5h://carol:s3cretPass3@10.0.0.3:1080"
    env(f"YTA_PROXY={P3}", f"YTA_PROXIES={P2}  # login:Lbob")
    reset(); r = get(YT); m = YDL.made[0]
    ok(m["lane"]["n"] == 1 and m["opts"].get("proxy") == f"RELAY<{P3}>" and m["cookie"] == HOME_CK and not held(),
       "a link download on the SOCKS5 lane: yt-dlp gets that lane's relay (which speaks SOCKS5 to it), never socks5:// itself")
    l1 = hold(1); reset(); r = get(YT); m = YDL.made[0]
    ok(m["lane"]["n"] == 2 and m["opts"].get("proxy") == f"RELAY<{P2}>" and m["cookie"] == LANE_CK,
       "the SOCKS5 lane busy: the http:// lane 2 takes it with its own login, as before")
    netproxy.release(l1)
    reset(); YDL.fail_extract = ("ERROR: Unable to connect to proxy: Tunnel connection failed: 407 SOCKS5 proxy refused the login "
                                 "(general SOCKS server failure)")
    msg = raises(lambda: get(YT))
    ok(msg and msg.startswith("The download proxy is not working") and "refused the login" in msg and "s3cretPass3" not in msg
       and len(YDL.made) == 1, "its refused login (the relay's words): plain words, no password, no 403 retry")
    ok("socks5h://carol:***@10.0.0.3:1080" in netproxy.lanes_status()["text"], "the page's box shows it masked")
    env(f"YTA_PROXY={P1}", f"YTA_PROXIES={P2}  # login:Lbob")

    # ---------------------------------------------------------------- Twitch / Kick / other sites: exactly as before
    print("Twitch / Kick / other sites (proxies saved):")
    for name, url in (("Twitch", TWITCH), ("Kick", KICK), ("other site", OTHER)):
        fresh(); reset(); r = get(url)
        m = YDL.made[0]
        ok(not EV and Lock.entered == 0 and m["lane"] is None and "proxy" not in m["opts"] and "cookiefile" not in m["opts"]
           and plain(m["opts"]) == SNAP_PLAIN, f"{name}: no lane, no lock, no proxy, no cookies - the options of before (frozen copy)")
        if ORIG is not None:
            new = plain(m["opts"]); get(url, mod=ORIG)
            ok(plain(YDL.made[0]["opts"]) == new, f"{name}: the code before lanes (git da2c844) gives the very same options")
    reset(); linkdl.download(TWITCH, os.path.join(OUT, "t2.mp4"), min_free=0, window=(10, 70))
    tw = plain(YDL.made[0]["opts"])
    ok(not EV and "extractor_args" not in tw and "proxy" not in tw and YDL.made[0]["clients"] is None, "a Twitch window: no lane, no players set")
    if ORIG is not None:
        reset(); ORIG.download(TWITCH, os.path.join(OUT, "t3.mp4"), min_free=0, window=(10, 70))
        ok(plain(YDL.made[0]["opts"]) == tw, "a Twitch window: the same options as the code before lanes")
    reset(); YDL.forbid = {None}
    msg = raises(lambda: get(TWITCH))
    ok(len(YDL.made) == 1 and msg, "a Twitch HTTP 403 is not retried (one try, as before)")

    # ---------------------------------------------------------------- no proxy password anywhere
    print("proxy passwords stay out of errors and logs:")
    fresh(); NF.blocked.clear()
    reset(); YDL.fail_extract = f"ERROR: [youtube] abcdefghijk: Unable to download API page: <urlopen error via {P1}> (caused by timeout)"
    msg = raises(lambda: get(YT))
    ok(msg and "s3cretPass1" not in msg and "alice:***@10.0.0.1:8001" in msg, "an error naming the proxy is scrubbed (user:***@host:port)")
    reset(); YDL.fail_extract = f"ERROR: [youtube] abc: Sign in to confirm you're not a bot (seen through {P1})"
    msg = raises(lambda: get(YT))
    ok(msg and "s3cretPass1" not in msg and not NF.blocked, "a bot check through the proxy: its message is scrubbed (and no blocked.json)")
    env("YTA_LANES_DIRECT=1", f"YTA_PROXY={P1}", f"YTA_PROXIES={P2}  # login:Lbob"); NF.blocked.clear()
    reset(); YDL.fail_extract = f"ERROR: [youtube] abc: Sign in to confirm you're not a bot (seen through {P1})"
    msg = raises(lambda: get(YT))
    ok(YDL.made[0]["lane"]["proxy"] == "" and msg and "s3cretPass1" not in msg and NF.blocked and all("s3cretPass1" not in b for b in NF.blocked),
       "a block on the home lane (your own internet as a lane) is written to blocked.json - scrubbed")
    env(f"YTA_PROXY={P1}", f"YTA_PROXIES={P2}  # login:Lbob")
    reset(); YDL.fail_extract = f"ERROR: Unable to connect to proxy {P1}: Tunnel connection failed: 407 Proxy Authentication Required"
    msg = raises(lambda: get(YT))
    ok(msg and msg.startswith("The download proxy is not working") and "s3cretPass1" not in msg and len(YDL.made) == 1,
       "the proxy's own failure: plain words, no password, no 403 retry")
    fresh(); reset(); YDL.fail_download = f"ERROR: unable to download video data: HTTP Error 403: Forbidden ({P1})"
    msg = raises(lambda: linkdl.download(YT, os.path.join(OUT, "x.mp4"), min_free=0, window=(1, 30)))
    ok(msg and "s3cretPass1" not in msg, "a stream download's error is scrubbed too")
    ok(EVERY_LINE and all("s3cretPass" not in s for s in EVERY_LINE), f"no password in any of the {len(EVERY_LINE)} lines the lanes / linkdl printed")
    ok(not held() and not leftovers(), "every lane given back, no cookie copy left behind")
finally:
    shutil.rmtree(TMP, ignore_errors=True)
print(f"ALL OK ({N[0]} checks)")
