"""Live Clip Watcher + GTA 6 Stream Farm self-test (V5.1, 2026-11-17) - OFFLINE: everything runs on 127.0.0.1, nothing reaches Twitch,
Kick or YouTube, no WhisperX / SigLIP / Gemini / headless Claude.

  .venv\\Scripts\\python.exe tools\\livewatch_selftest.py        -> "ALL OK (N checks)" or the failed checks (~5 min, ONE run)

Fakes (tools/_livefakes.py, all killed in finally): FakeHLS - a live playlist sliding in real time per channel (PROGRAM-DATE-TIME before
every segment, a Twitch stitched-ad break, a 404 window, an fMP4 variant), made from ONE ffmpeg media call; FakeIRC - TLS (a test CA)
+ plain ports, Twitch's login replies, a scripted chat on the fake stream's clock, and a record of EVERY line the watcher sent.
streamlink: the REAL 8.6.3 HLS machinery through YTA_LIVE_HLS_URL (no Twitch API, no GQL, no usher, no browser). The brain: the fake
one (YTA_LIVE_FAKE_BRAIN). Isolation: socket.connect / getaddrinfo refuse every host but this PC in this process AND in every child
(YTA_LIVE_NET_GUARD=1 -> live/net_refused.txt, asserted empty); projects zz-lw-* (removed at the end); the clip memory in a temp
folder (YTA_LIVE_MEMORY_DIR). This PC's antivirus may intercept loopback TLS (Avast re-signs it): then the TLS check asserts the
designed refuse-then-plain fallback instead and says so.

Sections: 1 static (requirements pin, routes in WORK / OPEN, KEEP_EN, the 7 dictionaries, What's new, skills) - 2 parse_channel -
3 chat units + the spike rule (+ merge / refractory on a watch object) - 4 IRC against FakeIRC (login order, PONG, RECONNECT, backoff,
TLS -> plain, only whitelisted commands, send() refuses PRIVMSG) - 5 the recorder in-process (whole segments, ads = gaps, the 404
window = a drop + reconnect, no duplicate, t0 = probed durations, fMP4) - 6 cuts (the tone onset, an open part, 1080x1920 with
sound, 16:9 without, poster, srt) - 7 end to end, detached (a clip <= 60 s after the burst, status, app.status check, stop, the
hand-off, chat.json on the rec clock, moderation, the fake brain's .srt, streamhooks) - 8 two streams at once + stop all - 9 crash
+ resume + the restart limit - 10 limits (disk, max hours, offline) - 11 the audio-first hand-off + fetch --window - 12 the GTA 6
Stream Farm with the fake brain (filing, hard links, the GTA rules, the GTA 5 rehearsal, the cap) - 13 take + findshots memory-first
- 15 the page's API through Flask's test client (/api/podcast source=live start + stop + remove, the GTA card's routes) - 16 the
2026-11-17 review's fixes, in this process (the run lock + the watchdog, Stop's kill, a chat outage, an ad under a moment, the
brain's chat reads, a hand-off that failed, the start grace, the brain check + model unload, slug collisions, mixed sizes, the
cutter at stop, a failed supervisor round, the page's gaps, the cut locks, a cut chat / index line, the two GTA 6 clocks of the GTA
card's Start on a fake clock - the tools' gates + the release - a bare Flask app, never app.server before section 15) - 17 the ec0fb47 verifier's
findings (a live channel without the chosen quality - only its source - through the real Twitch plugin over a fake usher playlist,
Stop's last part never a 'loud' moment of its own, the chat count after a resume + an ended watch's chat line, TLS blocked on this
PC: plain at once and plain first after a drop) - 18 the first REAL live test's findings (2026-11-17: an fMP4 / TS stream on Twitch's
own clock - media made with -output_ts_offset 42112 - through the probe thread and the hand-off: the join = the recorded length, chat.json
+ every moment on that clock, the >90-min rule not fired, a hand-off the old code made is made again by `finish` - also over a window
cut from it (window.json + its analysis set aside, the stale sound file gone) - with ONE reference length, a detached fMP4 watch on that
clock killed + resumed + stopped; the logs: mask() + the logging filter + install(), a detached watch whose fake Twitch refuses a signed
playlist reload and a segment; the brain between 2 and 3 GB of free RAM - one model loaded alone does nothing, a new language loads no
aligner; the loudness upgrade's 60-s gap; the plugin race at the first connect with a slowed lazy loader; the RECORDING line's MB /
kbps) - 19 YouTube Live, ON for every member since 2026-11-18 (its real live test passed); the kill switch YTA_LIVE_YT_OFF=1: refused
in plain words (create, the console, the GTA card's Start, the Stream tab's Watch live; GET /api/live says yt false); the links, the
chat client against FakeYT (tools/_livefakes.py: the chat page + get_live_chat, moderation, a new video, a chat that ends backs off,
read-only), a detached YouTube watch end to end (FakeHLS through streamlink's generic HLS classes, the video id from the recorder's
meta, FakeYT's chat on the stream's clock: a burst -> a clip <= 60 s, the stream end -> a request with source.site youtube) - 14
isolation."""
import os as _yo, sys as _ys; _ys.path.insert(0, _yo.path.dirname(_yo.path.dirname(_yo.path.abspath(__file__))))  # licence: also when run by path
from yta_license import require as _yta_require; _yta_require()
import ast, contextlib, glob, json, os, re, shutil, socket, subprocess, sys, tempfile, threading, time, traceback

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "tools"))
NET = []
_LOCAL = ("127.0.0.1", "::1", "localhost", "", None)


def _no_net(self, addr, _real=socket.socket.connect):
    host = addr[0] if isinstance(addr, tuple) else addr
    if host not in _LOCAL:
        NET.append(str(host))
        raise OSError(f"livewatch_selftest: no network ({host})")
    return _real(self, addr)


def _no_dns(host, *a, _real=socket.getaddrinfo, **k):
    if host not in _LOCAL:
        NET.append(str(host))
        raise socket.gaierror(f"livewatch_selftest: no network ({host})")
    return _real(host, *a, **k)


socket.socket.connect, socket.getaddrinfo = _no_net, _no_dns
TMP = tempfile.mkdtemp(prefix="lwtest_")
os.environ.update(YTA_LIVE_NET_GUARD="1", HF_HUB_OFFLINE="1", YTA_LIVE_NO_BRAIN="1", YTA_LIVE_X264_PRESET="ultrafast",
                  YTA_LIVE_BACKOFF_X="0.25", YTA_LIVE_BUCKET_S="2", YTA_LIVE_WATCHDOG_S="0", YTA_LIVE_BRAIN_IDLE_S="25",
                  YTA_LIVE_MEMORY_DIR=os.path.join(TMP, "memory"), YTA_LIVE_PART_S="10", PYTHONIOENCODING="utf-8")
for k in ("YTA_LIVE_FREE_GB_FAKE", "YTA_LIVE_AUDIO_FIRST_S", "YTA_LIVE_FAKE_BRAIN", "YTA_LIVE_OFFLINE_FILE", "YTA_LIVE_NO_STREAMLINK",
          "YTA_GTA6_NOW"):                               # (YTA_GTA6_NOW beats YTA_GTA6_TODAY in gtacue.now(): only a check's own block sets it)
    os.environ.pop(k, None)
import _livefakes as F                                    # noqa: E402
from studio import livechat as LCH, livecut as LC, livesrc as S, livewatch as LW   # noqa: E402

N, FAILS = [0], []
PIDS, SLUGS = set(), set()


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


def wait_for(fn, timeout, step=0.5):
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


def py(*args, timeout=180, env=None):
    r = subprocess.run([sys.executable, *args], cwd=ROOT, capture_output=True, text=True, encoding="utf-8", errors="replace",
                       timeout=timeout, env=env or os.environ.copy(), creationflags=0x08000000 if os.name == "nt" else 0)
    return r.returncode, (r.stdout or "") + (r.stderr or "")


def onset(clip, thr_db=-20.0):
    """the first 20-ms audio frame of a clip above thr_db -> seconds (the tone burst's start), or None"""
    import numpy as np
    r = subprocess.run(["ffmpeg", "-v", "error", "-i", clip, "-vn", "-ac", "1", "-ar", "8000", "-f", "s16le", "-"], capture_output=True,
                       creationflags=0x08000000 if os.name == "nt" else 0)
    x = np.frombuffer(r.stdout[:len(r.stdout) // 2 * 2], "<i2").astype(np.float32) / 32768.0
    hn = 160
    n = len(x) // hn
    if not n:
        return None
    db = 10 * np.log10(np.mean(x[:n * hn].reshape(-1, hn) ** 2, axis=1) + 1e-10)
    hit = np.nonzero(db > thr_db)[0]
    return round(float(hit[0]) * 0.02, 3) if len(hit) else None


def new_slug(tag):
    s = f"zz-lw-{tag}-{os.getpid() % 10000:04d}"
    shutil.rmtree(os.path.join(LW.PROJ, s), ignore_errors=True)
    SLUGS.add(s)
    return s


class _Seg:
    """an HLS segment as streamlink hands it to the writer (PartWriter.begin / end read these)"""

    def __init__(self, num, pdt, d=2.0, disc=False):
        import datetime as _dt
        self.num, self.duration, self.discontinuity = num, d, disc
        self.date = _dt.datetime.fromtimestamp(pdt, _dt.timezone.utc)


def _fake_rec(rec, base, parts, seg_d=2.0, seg_b=10):
    """a recording on disk without media: parts [(p, segments, gap_before | None[, quality])] - part files of dummy bytes, their
    index lines (PDT = base + the Twitch second), parts.json with probed durations -> its Clock"""
    os.makedirs(rec, exist_ok=True)
    pj, idx, t_wall, t0 = [], [], base, 0.0
    for spec in parts:
        p, n, gap = spec[0], spec[1], spec[2]
        q = spec[3] if len(spec) > 3 else "720p60"
        if gap:
            t_wall += gap[0]
        fn = f"part_{p:05d}.ts"
        with open(os.path.join(rec, fn), "wb") as fh:
            fh.write(b"\0" * (seg_b * n))
        for k in range(n):
            idx.append({"p": p, "n": p * 1000 + k, "o": seg_b * k, "l": seg_b, "d": seg_d, "rt": round(seg_d * k, 3),
                        "pdt": round(t_wall + seg_d * k, 3), "recv": 0})
        dur = seg_d * n
        pj.append({"p": p, "file": fn, "t0": round(t0, 3), "dur": dur, "ext": dur, "n": [p * 1000, p * 1000 + n - 1], "pdt0": t_wall,
                   "pdt1": t_wall + dur, "bytes": seg_b * n, "q": q, "init": None, "init_len": 0, "why": "length",
                   "gap_before": list(gap) if gap else [0.0, None], "probed": True})
        t_wall += dur
        t0 += dur
    with open(os.path.join(rec, "index.jsonl"), "w", encoding="utf-8") as fh:
        for ln in idx:
            fh.write(json.dumps(ln) + "\n")
    LW._wj(os.path.join(rec, "parts.json"), {"parts": pj, "open": None})
    return S.Clock.load(rec)


def start_watch(slug, login, request=False, **kw):
    """a watch of the test (the request too when asked) -> its pid (recorded for the cleanup)"""
    if request:
        from app import podcast as PC
        PC.new_live_request("", login, {"live_rights": kw.get("rights", "own"), "stream_type": "gaming_cam"}, console=True, slug=slug,
                            site=kw.get("site", "twitch"))
    LW.create(login, context=kw.pop("context", "clip"), rights=kw.pop("rights", "own"), slug=slug, request=slug if request else None,
              **{k: v for k, v in kw.items()})
    pid = LW.start(slug, say=lambda x: None)
    PIDS.add(int(pid))
    return pid


def alive(pid):
    from studio.joblock import _alive
    return _alive(int(pid))


# ============================================================================================ 1. static
def s1_static():
    section("1. static: requirements, routes, KEEP_EN, dictionaries, What's new, skills")
    req = open(os.path.join(ROOT, "requirements.txt"), encoding="utf-8").read()
    ok(re.search(r"^streamlink==8\.6\.3\s+#.*livewatch_selftest", req, re.M) and re.search(r"^pycryptodome>=3\.4\.3,<4\.3\s+#", req, re.M),
       "requirements.txt pins streamlink==8.6.3 (comment: run this test before a new version) + pycryptodome <4.3")
    import streamlink
    ok(streamlink.__version__ == S.PIN and S.ready() == (True, ""), f"streamlink {streamlink.__version__} installed, ready() true")
    src = open(os.path.join(ROOT, "app", "livewatch_api.py"), encoding="utf-8").read()
    eps = re.findall(r'@bp\.(?:post|delete)\("[^"]+"\)\s*\ndef (\w+)', src)
    tree = ast.parse(open(os.path.join(ROOT, "app", "server.py"), encoding="utf-8").read())
    sets = {}
    for node in tree.body:
        if isinstance(node, ast.Assign) and len(node.targets) == 1 and getattr(node.targets[0], "id", None) in ("WORK", "OPEN"):
            sets[node.targets[0].id] = {e.value for e in node.value.elts}
    miss = [e for e in eps if f"live.{e}" not in sets.get("WORK", set()) | sets.get("OPEN", set())]
    ok(eps and not miss, f"every POST / DELETE of app/livewatch_api.py is in WORK or OPEN ({len(eps)} routes)" + (f" - missing {miss}" if miss else ""))
    ok({"live.live_stop", "live.live_remove"} <= sets.get("OPEN", set()) and {"live.live_start", "live.live_resume", "live.live_cut"} <=
       sets.get("WORK", set()), "Stop / Remove are OPEN (always allowed), Start / Resume / Cut are WORK (the 48-hour rule stops them)")
    from app import i18n as I
    ok(all(x in I.KEEP_EN for x in ("Live Clip Watcher", "GTA 6 Stream Farm", "Twitch")), "KEEP_EN keeps Live Clip Watcher, GTA 6 Stream Farm, Twitch")
    js = open(os.path.join(ROOT, "app", "static", "livewatch.js"), encoding="utf-8").read()
    pages = js + open(os.path.join(ROOT, "app", "static", "index.html"), encoding="utf-8").read()
    g6 = os.path.join(ROOT, "app", "static", "gta6.html")
    pages += open(g6, encoding="utf-8").read() if os.path.exists(g6) else ""
    used = set(re.findall(r"""(?<![\w$.])(?:I18N\.)?t[hn]?\(\s*["'`]((?:live|idx\.live|gta6\.live)\.[a-z0-9_.]+)["'`]""", pages))
    used |= set(re.findall(r'data-i18n(?:-[a-z-]+)?="((?:live|idx\.live|gta6\.live)\.[a-z0-9_.]+)"', pages))
    bad = []
    for code in I.CODES:
        d = json.load(open(I.path(code), encoding="utf-8"))
        for k in sorted(used):
            if k not in d and f"{k}.other" not in d:
                bad.append(f"{code}:{k}")
    ok(used and not bad, f"the 7 dictionaries hold every live.* / idx.live.* / gta6.live.* key the page uses ({len(used)} keys)"
       + (f" - missing {bad[:6]}" if bad else ""))
    wn = json.load(open(os.path.join(ROOT, "library", "whatsnew.json"), encoding="utf-8"))
    ids = [e.get("id") for e in wn]
    e = next((x for x in wn if x.get("id") == "2026-11-17-live-watch"), None)
    if e is None:
        print("  --   What's new: the V5.1 entry comes with part C")
    else:
        tx = json.dumps(e, ensure_ascii=False)
        i_lw = ids.index(e["id"])                         # (V5.1's newest feature goes first: the AI-first gameplay entry sits right
        v5 = ids.index("2026-11-16-v5") if "2026-11-16-v5" in ids else -1   # above it - 2026-11-17; a newer MAJOR release - Smart
        pm = ids.index("2026-11-16-photo-moves") if "2026-11-16-photo-moves" in ids else -1   # (the owner's order, 2026-11-17 -
        mid = wn[v5 + 1:pm] if 0 <= v5 < pm else None                                       #  aafe937: V5, Smart finder, the followers,
        ok(v5 >= 0 and all(not str(x.get("title", "")).startswith(("Fix:", "Fixes:", "V5.1")) for x in wn[:v5])   # finder's unlock,
           and mid is not None and all(not str(x.get("title", "")).startswith(("Fix:", "Fixes:", "V5.1")) for x in mid)   # then
           and e["title"].startswith("V5.1")                                                                       # photo-moves)
           and (i_lw == pm + 1 or (i_lw == pm + 2 and ids[pm + 1] == "2026-11-17-gta-ai-shots"
                                   and str(wn[pm + 1].get("title", "")).startswith("V5.1")))
           and not e["title"].startswith(("Fix:", "Fixes:")) and e.get("try") and len(e.get("items") or []) >= 3
           and not any(w in tx for w in (".py", "studio.", "/api/", "python -m")) and len(set(ids)) == len(ids),
           "What's new: the V5.1 entry under V5 in the owner's order (V5 on top - only a newer major release above it -, then Smart "
           "finder and the followers, photo-moves, then V5.1 - the newer AI-first gameplay entry may sit right above it), plain words")
        i_cr = ids.index("cloud-render-unlocked")
        ok(all(not str(x.get("title", "")).startswith(("Fix:", "Fixes:")) for x in wn[:i_cr]) and ids[i_cr + 1] == "2026-11-13-home-tab",
           "What's new: no Fix entry above cloud-render-unlocked, HOME right below it")
    sk = open(os.path.join(ROOT, ".claude", "skills", "clipping-farm", "SKILL.md"), encoding="utf-8").read()
    ok("## Live Clip Watcher" in sk and "studio.livewatch" in sk and "--rights" in sk and "never pick --rights yourself" in sk
       and "--stream-type" in sk, "the clipping-farm skill: the Live Clip Watcher section (ask whose stream it is, the commands, "
                                  "--stream-type)")
    g6t = open(g6, encoding="utf-8").read() if os.path.exists(g6) else ""
    fo = g6t.split('id="p_footage"', 1)[-1].split("</section>", 1)[0]
    i_link, i_lw, i_gp = fo.find('id="glCard"'), fo.find('id="lwGtaCard"'), fo.find('id="gpCard"')
    ok(0 <= i_link < i_lw < i_gp and 'id="lwGta"' in fo and 'LiveWatch.mountGta("#lwGta")' in g6t,
       "GTA 6 Farm (main's Footage-first page): the live card is in Footage, right under Get gameplay from a link, above My gameplay")


# ============================================================================================ 2. parse_channel
def s2_parse():
    section("2. parse_channel")
    good = {"shroud": "shroud", "@Shroud": "shroud", "twitch.tv/xQc": "xqc", "https://www.twitch.tv/summit1g": "summit1g",
            "https://m.twitch.tv/pokimane/": "pokimane", "www.twitch.tv/lirik?sr=a": "lirik", " kai_cenat ": "kai_cenat"}
    for txt, want in good.items():
        ok(S.parse_channel(txt) == (want, None), f"{txt!r} -> {want}")
    badc = {"": "empty", "https://www.twitch.tv/videos/2251234567": "vod_link", "https://clips.twitch.tv/FunnyClip-abc": "vod_link",
            "twitch.tv/shroud/clip/Abc-123": "vod_link", "https://kick.com/adinross": "kick", "https://www.youtube.com/@mkbhd/live": "youtube",
            "https://example.com/shroud": "not_twitch", "https://www.twitch.tv/directory": "bad_name", "a b": "bad_name", "x!": "bad_name",
            "twitch.tv/settings/profile": "bad_name"}
    for txt, code in badc.items():
        ok(S.parse_channel(txt) == (None, code), f"{txt!r} refused: {code}")
    ok(S.pick(["1080p60", "720p60", "720p", "480p", "audio_only", "best", "worst"], "720p60") == "720p60"
       and S.pick(["1440p60", "1080p60", "720p"], "best") == "1080p60" and S.pick(["720p", "480p"], "720p60") == "720p"
       and S.pick(["720p60", "360p", "160p"], "480p") == "360p" and S.pick(["1080p60", "720p60"], "480p") == "720p60",
       "the quality pick: the list in order, 'best' never above 1080p60; 480p missing: the closest lower (360p - never 160p while "
       "360p is there), none lower: the smallest above")
    ok(S.pick(["1080p60", "720p60", "480p30", "360p30", "160p30", "audio_only", "best", "worst"], "480p") == "480p30"
       and S.pick(["720p30", "480p30"], "720p60") == "720p30" and S.pick(["1080p60", "720p60_alt", "480p30"], "720p60") == "720p60_alt",
       "the quality pick matches the height, then the frame rate (Twitch variant ids like 480p30 - never 'worst' = 160p instead)")


# ============================================================================================ 3. chat units + the spike rule
def s3_units():
    section("3. chat units + the live spike rule")
    p = LCH.parse_line(r"@display-name=Ann\sB;emotes=25:0-4;id=x1;tmi-sent-ts=1700000000123;badge-info= :ann!ann@ann.tmi.twitch.tv PRIVMSG #c :Kappa hi\:there")
    m = LCH.message(p)
    ok(p["tags"]["display-name"] == "Ann B" and m["msg"] == r"Kappa hi\:there" and m["w"] == 1700000000.123 and m["emote"] and m["login"] == "ann",
       "IRCv3 tags unescaped (\\s -> space), tmi-sent-ts = Twitch's clock, the emotes tag counts")
    m2 = LCH.message(LCH.parse_line("@display-name=;tmi-sent-ts=5 :bob!bob@bob.tmi.twitch.tv PRIVMSG #c :\x01ACTION waves\x01"))
    ok(m2["name"] == "bob" and m2["msg"] == "waves", "an empty display-name -> the login; /me unwrapped")
    ok(LCH.message(LCH.parse_line(":x!x@x PRIVMSG #c :LUL that was crazy"))["emote"], "a third-party emote word counts (EMOTE_RX)")
    ok(not LCH.message(LCH.parse_line(":x!x@x PRIVMSG #c :the boxdrop at the apogee, a pogo stick, Kappaccino"))["emote"]
       and all(LCH.message(LCH.parse_line(f":x!x@x PRIVMSG #c :{t}"))["emote"] for t in ("xD that", "Pog moment", "KEKW", "monkaS bro")),
       "emote words count as whole words only (boxdrop / apogee / pogo are no emotes; xD, Pog, KEKW, monkaS are)")
    cp = os.path.join(TMP, "cut_chat.jsonl")             # a blue screen cut the last line in the middle
    with open(cp, "w", encoding="utf-8") as fh:
        fh.write('{"w": 1.0, "name": "a", "msg": "one"}\n{"w": 2.0, "name": "b", "ms')
    cl = LCH.ChatLog(cp)
    k3 = cl.add({"w": 3.0, "name": "c", "msg": "three", "login": "c", "id": "x3"})
    cl.drop_id("x3")
    cl.close()
    msgs, drops = LCH.ChatLog.read(cp)
    ok([m["msg"] for m in msgs] == ["one", "three"] and drops == {1} and k3 == 1,
       "a chat line cut by a power loss never swallows the next message - and the next tombstone hits the right one")
    rec = os.path.join(TMP, "cut_idx", "rec")
    _fake_rec(rec, 1_700_000_000.0, [(1, 3, None)])
    with open(os.path.join(rec, "index.jsonl"), "a", encoding="utf-8") as fh:
        fh.write('{"p": 1, "n": 3, "o": 30')                # (the line of a segment whose write was cut)
    wr = S.PartWriter(rec)
    seg = _Seg(7, 1_700_000_000.0 + 20)
    wr.begin(seg, False)
    wr.data(b"q" * 10)
    wr.end(seg, False, True)
    wr.close()
    idx = S.read_index(rec)
    ok(len(idx) == 4 and idx[-1]["n"] == 7, f"rec/index.jsonl cut by a power loss: the next segment's line still counts ({len(idx)} lines)")
    ok(not LCH.counted({"login": "nightbot", "msg": "follow!"}) and not LCH.counted({"login": "a", "msg": "!uptime"}) and
       LCH.counted({"login": "a", "msg": "nice"}), "bots and !commands are neither counted nor stored")
    ok(LCH.parse_line("PING :tmi.twitch.tv")["params"] == ["tmi.twitch.tv"] and LCH.parse_line(":tmi.twitch.tv RECONNECT")["cmd"] == "RECONNECT",
       "PING / RECONNECT parsed")
    hist = [4, 5, 3, 4, 6, 4, 5, 4]
    ok(LCH.spike_rule(hist[:5], 40) is None, "warm-up: fewer than 6 buckets -> no moment")
    r = LCH.spike_rule(hist, 12)
    ok(r and "chat" in r["kinds"] and abs(r["x"] - 3.0) < 0.01, "2.5 x the median and >= min -> a chat spike (x 3.0)")
    ok(LCH.spike_rule(hist, 9) is None, "9 messages on a median of 4 (x 2.25) -> nothing")
    ok(LCH.spike_rule([1] * 10, 4, min_=5) is None and LCH.spike_rule([1] * 10, 5, min_=5), "min 5: 4 messages never fire on a quiet chat, 5 do")
    r = LCH.spike_rule(hist, 3, callers={"a", "b"})
    ok(r and "call" in r["kinds"] and r["score"] >= 2, "'clip it' from 2 different chatters fires on its own (+2)")
    ok(LCH.spike_rule(hist, 3, callers={"a"}) is None, "one chatter's 'clip it' alone does not")
    r = LCH.spike_rule(hist, 8, e=5)
    ok(r and r["kinds"] == ["emote"] and r["score"] >= 3, "an emote burst (>= 1.5 x, 40 % emotes) fires")
    ok(LCH.spike_rule(hist, 14, n=10) is None and LCH.spike_rule(hist, 14, n=10, callers={"a", "b"}), "a sub / raid train is no moment - unless 2 call it")
    ok(LCH.spike_rule(hist, 100)["score"] == 6.0 + 0, "the score caps x at 6")
    # merge + refractory on a watch object (no process, no network)
    slug = new_slug("u3")
    LW.create("unitch", rights="own", slug=slug, before=20, after=10)
    w = LW.Watch(slug)
    base = 1_700_000_000.0
    for k in range(120):                                  # a recording of 120 s (2-s segments), PDT = base + 2k
        w.writer.clock.add({"p": 1, "n": k, "o": k, "l": 1, "d": 2.0, "rt": 2.0 * k, "pdt": base + 2.0 * k, "recv": 0})
    w.writer.clock.set_part(1, 240.0)
    w.buckets.size = 10.0
    now0 = time.time()
    for k in range(int(base // 10), int(base // 10) + 24):    # 24 buckets: 4 messages each, bursts at 10, 11 and 16 (and 22)
        n = 40 if k - int(base // 10) in (10, 11, 16, 22) else 4
        for i in range(n):
            w.buckets.add_msg({"w": k * 10.0 + 0.1 * i, "login": f"u{i}", "msg": "x", "emote": False, "call": False}, now0)
    w.buckets.offsets.clear()
    w.buckets.offsets.append(now0 - (int(base // 10) + 30) * 10.0)     # this PC's clock is 30 buckets ahead: every bucket closes now
    w._spikes()
    ms = [m for m in w.moments if m["kind"] == "chat"]
    ok(len(ms) == 3, f"bursts in buckets 10+11 merge into one moment, 16 starts another (>= 30 s), 22 another ({len(ms)} moments)")
    if ms:
        ok(abs((ms[0]["b"] - ms[0]["a"]) - 40.0) < 0.6 and ms[0]["score"] == 6.0, "the merged moment grew by one bucket (b - a = 40 s), its score kept its max")
    w.chat.close()
    w.writer.close()


# ============================================================================================ 4. IRC
def tls_intercepted(irc):
    """True when this PC's antivirus re-signs loopback TLS (the fake's own certificate never arrives)"""
    import ssl
    try:
        c = ssl.SSLContext(ssl.PROTOCOL_TLS_CLIENT)
        c.check_hostname, c.verify_mode = False, ssl.CERT_NONE
        x = c.wrap_socket(socket.create_connection(("127.0.0.1", irc.ports["tls"]), timeout=5), server_hostname="localhost")
        der = x.getpeercert(binary_form=True)
        x.close()
        return der != open(irc.cert, "rb").read() and der not in _pem_der(irc.cert)
    except Exception:                                     # noqa: BLE001
        return True


def _pem_der(p):
    import ssl
    return [ssl.PEM_cert_to_DER_cert(open(p).read())]


def s4_irc():
    section("4. IRC against FakeIRC")
    irc = F.FakeIRC(TMP)
    try:
        intercepted = tls_intercepted(irc)
        if intercepted:
            print("  --   this PC's antivirus re-signs loopback TLS (Avast Web Shield): the TLS check asserts the refuse-then-plain fallback")
            stop = threading.Event()
            os.environ.update(YTA_LIVE_IRC=irc.seam(), YTA_LIVE_IRC_CA=irc.ca)
            cl0 = LCH.IrcClient("tlschan", lambda m, a: None, lambda k, **x: None, stop)
            th0 = threading.Thread(target=cl0.run, daemon=True)
            th0.start()
            okp = wait_for(lambda: cl0.state == "ok" or None, 15)
            stop.set()
            cl0.stop()
            th0.join(10)
            ok(okp and cl0.tls is False, "TLS refused (the certificate this PC's antivirus put in is not trusted) -> plain 6667 at once")
            irc.close()
            irc = F.FakeIRC(TMP)
        os.environ.update(YTA_LIVE_IRC=irc.seam() if not intercepted else f"127.0.0.1:0,{irc.ports['plain']}", YTA_LIVE_IRC_CA=irc.ca)
        got, ev = [], []
        stop = threading.Event()
        t0 = time.time()
        irc.add("ircchan", t0, t0, [(3.0, "msg", {"user": "ann", "text": "hello"}), (4.0, "ping", {}), (6.0, "reconnect", {}),
                                    (12.0, "drop", {}), (20.0, "drop", {})])
        # (2026-11-21: the wait below counted the server's connections - tls_intercepted()'s own probe is one of them - so it ended at
        #  the client's 3rd connection and the 4th never came in time: "3 connections" on every run of the builder PC "Papi". It
        #  counts the client's logins now; the 2nd drop comes 8 s after the 1st (it was 2.5 s: a slow PC's backoff + TLS + login)
        cl = LCH.IrcClient("ircchan", lambda m, a: got.append((m, a)), lambda k, **x: ev.append((time.time(), k, x)), stop)
        th = threading.Thread(target=cl.run, daemon=True)
        th.start()
        wait_for(lambda: len([c for c in irc.conns if c.got]) >= 4 or None, 40)
        time.sleep(2.5)
        stop.set()
        cl.stop()
        th.join(10)
        conns = list(irc.conns)
        first = next((c for c in conns if c.got), None)
        ok(first and first.got[:3] == ["CAP REQ :twitch.tv/tags twitch.tv/commands", "PASS SCHMOOPIIE", f"NICK {cl.nick}"]
           and first.got[3] == "JOIN #ircchan" and re.fullmatch(r"justinfan\d{5}", cl.nick),
           "login order: CAP REQ tags/commands, PASS SCHMOOPIIE, NICK justinfan<5 digits>, JOIN #channel after 001")
        if not intercepted:
            ok(first is not None and first.tls, "TLS 6697 first, with the test CA (the trust store of this PC never involved)")
        ok(got and got[0][0]["msg"] == "hello" and got[0][0]["login"] == "ann", "a chat message arrives (on_msg)")
        pong = [c for c in conns if any(l.startswith("PONG :tmi.twitch.tv") for l in c.got)]
        ok(pong, "PING answered with PONG :tmi.twitch.tv")
        live = [c for c in conns if c.got]
        ok(len(live) >= 4, f"RECONNECT -> a new connection at once, and 2 drops -> 2 more ({len(live)} connections)")
        if len(live) >= 4:
            gap_rc = live[1].t_open - (live[0].t_close or live[1].t_open)
            gap1 = live[2].t_open - (live[1].t_close or live[2].t_open)
            gap2 = live[3].t_open - (live[2].t_close or live[3].t_open)
            ok(gap_rc < 0.8 and all("JOIN #ircchan" in c.got for c in live[:4]), f"RECONNECT: back at once ({gap_rc:.2f} s) and joined again")
            ok(0.75 <= gap1 <= 1.3 and 1.5 <= gap2 <= 2.6, f"a drop: the first retry after ~1 s ({gap1:.2f} s), then backing off (~2 s: {gap2:.2f} s)")
        allowed = set(LCH.ALLOWED)
        sent = irc.all_lines()
        ok(sent and all(l.split(" ", 1)[0].upper() in allowed for l in sent) and not any(l.upper().startswith("PRIVMSG") for l in sent),
           f"the server got ONLY CAP / PASS / NICK / JOIN / PART / PONG / PING ({len(sent)} lines, never PRIVMSG)")
        try:
            cl.sock = socket.socket()
            cl.send("PRIVMSG #ircchan :hi")
            refused = False
        except PermissionError:
            refused = True
        ok(refused, "send() refuses PRIVMSG (the reader has no way to write in a chat)")
    finally:
        irc.close()
    irc2 = F.FakeIRC(TMP, tls=False)
    try:
        os.environ.update(YTA_LIVE_IRC=irc2.seam(), YTA_LIVE_IRC_CA=irc2.ca)
        stop = threading.Event()
        states = []
        cl = LCH.IrcClient("plainchan", lambda m, a: None, lambda k, **x: states.append((k, x)), stop)
        th = threading.Thread(target=cl.run, daemon=True)
        th.start()
        okp = wait_for(lambda: cl.state == "ok" or None, 15)
        stop.set()
        cl.stop()
        th.join(10)
        ok(okp and cl.tls is False and any(c.got for c in irc2.conns), "the TLS port closed -> plain 6667 in the same attempt")
    finally:
        irc2.close()
    # a BUSY chat whose link dies without a word (half-open: open, silent, no PONG): our own PING after the busy idle, no PONG in
    # 10 s = a reconnect, and the down span starts at the last data received (its empty buckets leave the spike history)
    irc3 = F.FakeIRC(TMP, tls=False)
    try:
        os.environ.update(YTA_LIVE_IRC=f"127.0.0.1:0,{irc3.ports['plain']}", YTA_LIVE_IRC_CA=irc3.ca, YTA_LIVE_IRC_BUSY_IDLE_S="2")
        ev, got = [], []                                  # (plain only: a closed TLS port costs ~2 s a try on Windows)
        stop = threading.Event()
        cl = LCH.IrcClient("busychan", lambda m, a: got.append(a), lambda k, **x: ev.append((time.time(), k, x)), stop)
        th = threading.Thread(target=cl.run, daemon=True)
        th.start()
        wait_for(lambda: cl.state == "ok" or None, 15)
        t0 = time.time()                                  # (the chat plays once the client is in)
        irc3.add("busychan", t0, t0, [(0.5 + 0.1 * i, "msg", {"user": f"b{i % 5}", "text": "go go"}) for i in range(25)]
                 + [(3.5, "mute", {})])
        back = wait_for(lambda: len([c for c in irc3.conns if c.got]) >= 2 and cl.state == "ok" or None, 30)
        stop.set()
        cl.stop()
        th.join(10)
        span = next((x for _, k, x in ev if k == "down_span" and x.get("a", 0) > t0 + 1), None)
        ok(back and len(got) >= 20 and span and abs(span["a"] - max(got)) < 1.0,
           f"a busy chat silent for {cl.busy_idle_s:.0f} s + no PONG in 10 s: reconnected, the chat counts as down from its last "
           f"message ({(span or {}).get('a', 0) - max(got or [0]):+.2f} s)")
    finally:
        os.environ.pop("YTA_LIVE_IRC_BUSY_IDLE_S", None)
        irc3.close()
    # the TLS path itself, in memory (this PC's antivirus re-signs loopback TLS - a memory pipe it cannot reach): the client's own
    # context trusts the test CA, checks the host name and completes the handshake; a server certificate of another CA is refused
    import ssl
    mine, other = os.path.join(TMP, "mem_ca"), os.path.join(TMP, "other_ca")
    os.makedirs(mine, exist_ok=True)
    os.makedirs(other, exist_ok=True)
    ca_ok, cert_ok, key_ok = F.make_cert(mine)
    _, cert_bad, key_bad = F.make_cert(other)
    os.environ["YTA_LIVE_IRC_CA"] = ca_ok

    def handshake(cert, key):
        cctx = LCH.IrcClient("memtls", lambda m, a: None, lambda k, **x: None)._ctx()
        sctx = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
        sctx.load_cert_chain(cert, key)
        ci, co, si, so = ssl.MemoryBIO(), ssl.MemoryBIO(), ssl.MemoryBIO(), ssl.MemoryBIO()
        c, s_ = cctx.wrap_bio(ci, co, server_hostname="localhost"), sctx.wrap_bio(si, so, server_side=True)
        done = [False, False]
        for _ in range(30):
            for i, side in enumerate((c, s_)):
                if not done[i]:
                    try:
                        side.do_handshake()
                        done[i] = True
                    except ssl.SSLWantReadError:
                        pass
            si.write(co.read())
            ci.write(so.read())
            if all(done):
                break
        if not all(done):
            return None
        c.write(b"PING :tmi.twitch.tv\r\n")
        si.write(co.read())
        return c.version(), s_.read()
    r_ok = handshake(cert_ok, key_ok)
    try:
        r_bad = handshake(cert_bad, key_bad)
    except ssl.SSLCertVerificationError:
        r_bad = "refused"
    ok(r_ok and str(r_ok[0]).startswith("TLS") and r_ok[1] == b"PING :tmi.twitch.tv\r\n" and r_bad == "refused",
       f"TLS 6697's own path (in memory - no antivirus in between): the client's context completes the handshake with the trusted "
       f"CA ({(r_ok or ['?'])[0]}) and refuses a certificate of another CA")


# ============================================================================================ 5 + 6. the recorder in-process, cuts
REC = {}


def s5_recorder(media):
    section("5. the recorder in-process against FakeHLS (real streamlink 8.6.3 HLS code)")
    hls = F.FakeHLS()
    try:
        t0 = time.time() - 3
        ch = hls.add("recchan", F.Channel(media, t0=t0, base=t0 - 86400 * 2, ads=(7, 3), offline=(23, 9)))
        os.environ["YTA_LIVE_HLS_URL"] = hls.url()
        slug = new_slug("rec")
        rec = os.path.join(LW.PROJ, slug, "rec")
        closed = []
        wr = S.PartWriter(rec, on_close=closed.append, part_len=5)
        rep = []
        r = S.Recorder("recchan", "720p60", wr, lambda st, **k: rep.append((round(time.time() - t0, 1), st)), grace_s=30)
        th = threading.Thread(target=r.run, daemon=True)
        th.start()
        open_cut = None
        wait_for(lambda: (time.time() - t0 > 21) or None, 40)
        with wr.lock:
            ln = wr.clock.length()
            op = dict(wr.open) if wr.open else None
        if op and ln > 4:                                 # a cut while its part is still open (the index says what is complete)
            out = os.path.join(TMP, "open_cut.mp4")
            ok_, why = LC.cut(rec, max(0.0, ln - 3.5), ln - 0.5, out, "v916")
            open_cut = ok_ and os.path.exists(out)
        wait_for(lambda: (time.time() - t0 > 37) or None, 50)
        r.stop()
        th.join(20)
        wr.close()
        ok(open_cut, "a quick cut while its part is still being written works (only indexed segments are read)")
        pj = json.load(open(os.path.join(rec, "parts.json"), encoding="utf-8"))
        parts = pj["parts"]
        idx = S.read_index(rec)
        whole = True
        for e in parts:
            size = os.path.getsize(os.path.join(rec, e["file"]))
            mine = [x for x in idx if x["p"] == e["p"]]
            pos = int(e.get("init_len") or 0)
            for x in mine:
                whole &= x["o"] == pos and x["o"] + x["l"] <= size
                pos = x["o"] + x["l"]
            whole &= pos == size
        ok(parts and whole, f"every part holds WHOLE segments: the index's byte ranges tile each file exactly ({len(parts)} parts, {len(idx)} segments)")
        probed = [LC.probe_dur(os.path.join(rec, e["file"])) for e in parts]
        ok(all(probed), "ffprobe reads every part")
        ad_w = (ch.base + 7, ch.base + 10)
        ok(not any(ad_w[0] - 0.01 <= x["pdt"] < ad_w[1] - 0.01 for x in idx), "no ad segment in any part (streamlink's Twitch filter)")
        gaps = S.Clock.load(rec).gaps(parts)
        ok(any(g[2] == "ad" and abs(g[1] - 3.0) < 0.6 for g in gaps), f"the ad break = a gap 'ad' of 3 s ({gaps})")
        ok(any(e["why"] == "ad" for e in parts), "the part before the ad closed (why ad); the content after it starts a new part")
        ok(any(g[2] == "drop" and g[1] >= 1.5 for g in gaps), "the 404 window = a gap 'drop' (missed segments)")
        ok(any(st == "reconnecting" for _, st in rep) or any(e["why"] == "drop" for e in parts),
           "the offline window: the reader ended and reconnected (or the jump split the part: why drop)")
        pdts = [x["pdt"] for x in idx]
        ok(len(pdts) == len(set(pdts)) and pdts == sorted(pdts), "no segment twice (the live-restart duplicates were dropped by their PDT)")
        ok(any(e["why"] == "length" for e in parts), "a part closes at PART_S of content (why length)")
        for e, d in zip(parts, probed):
            wr2 = None
        wr2 = S.PartWriter(rec)                           # (a fresh writer on the files: the probe thread's job, done here)
        for e, d in zip(parts, probed):
            wr2.set_dur(e["p"], d)
        wr2.close()
        pj = json.load(open(os.path.join(rec, "parts.json"), encoding="utf-8"))
        acc, good = 0.0, True
        for e, d in zip(pj["parts"], probed):
            good &= abs(e["t0"] - acc) < 0.05
            acc += d
        ok(good, "t0 of every part = the sum of the earlier parts' ffprobe durations (+-0.05 s)")
        REC.update(slug=slug, rec=rec, base=ch.base)
    finally:
        hls.close()
    # fMP4 variant: init + fragments per part
    hls = F.FakeHLS()
    try:
        m4 = F.make_media(os.path.join(TMP, "media_fmp4"), fmp4=True, n=20)
        t0 = time.time() - 2
        hls.add("fmpchan", F.Channel(m4, t0=t0, fmp4=True))
        os.environ["YTA_LIVE_HLS_URL"] = hls.url()
        slug = new_slug("fmp4")
        rec = os.path.join(LW.PROJ, slug, "rec")
        wr = S.PartWriter(rec, part_len=4)
        r = S.Recorder("fmpchan", "720p60", wr, lambda st, **k: None, grace_s=10)
        th = threading.Thread(target=r.run, daemon=True)
        th.start()
        wait_for(lambda: (time.time() - t0 > 14) or None, 30)
        r.stop()
        th.join(20)
        wr.close()
        parts = json.load(open(os.path.join(rec, "parts.json"), encoding="utf-8"))["parts"]
        ok(parts and all(e["file"].endswith(".mp4") and e.get("init") and e.get("init_len") for e in parts)
           and all(LC.probe_dur(os.path.join(rec, e["file"])) for e in parts), f"fMP4: every part = the init + its fragments and decodes alone ({len(parts)} parts)")
        cl = S.Clock.load(rec)
        out = os.path.join(TMP, "fmp4_cut.mp4")
        ok(cl.length() > 4 and LC.cut(rec, 1.0, min(cl.length() - 0.5, 5.0), out, "v916")[0], "fMP4: a quick cut across its parts works")
    finally:
        hls.close()


def s6_cuts():
    section("6. cuts (the tone onset, sizes, sound, poster, srt)")
    rec, base = REC.get("rec"), REC.get("base")
    if not rec:
        ok(False, "section 5's recording is there")
        return
    cl = S.Clock.load(rec)
    t_tone, flag = cl.rec_of_wall(base + 20.0)
    ok(t_tone is not None and flag is None, f"the 1 kHz tone (content second 20) was recorded: rec {t_tone}")
    if t_tone is None:
        return
    a, b = t_tone - 3.0, t_tone + 2.0
    out = os.path.join(TMP, "tone_916.mp4")
    good, why = LC.cut(rec, a, b, out, "v916")
    on = onset(out) if good else None
    ok(good and on is not None and abs(on - 3.0) <= 0.1, f"the tone sits at (tone - a) = 3.00 s in the cut ({on}) - seconds-accurate")
    ok(LC.probe_wh(out) == (1080, 1920) and LC.has_audio(out), "9:16 blur-fill: 1080x1920 with sound")
    out2 = os.path.join(TMP, "tone_169.mp4")
    ok(LC.cut(rec, a, b, out2, "g169", audio=False)[0] and not LC.has_audio(out2) and LC.probe_wh(out2) == (640, 360),
       "16:9 idea clip: no sound, the source's own size")
    out3 = os.path.join(TMP, "tone_crop.mp4")
    ok(LC.cut(rec, a, b, out3, "crop916")[0] and LC.probe_wh(out3) == (1080, 1920), "centre crop 9:16 (IRL / chatting)")
    jpg = os.path.join(TMP, "tone.jpg")
    ok(LC.poster(out, 3.0, jpg) and os.path.getsize(jpg) > 1000, "the poster")
    sheet = os.path.join(TMP, "tone_sheet.jpg")
    ok(LC.sheet(out, sheet), "the 1-a-second sheet (Claude's LOOK)")
    words = [{"w": "no", "s": a + 1.0, "e": a + 1.3}, {"w": "way", "s": a + 1.35, "e": a + 1.7}, {"w": "look", "s": a + 3.2, "e": a + 3.5}]
    srt = os.path.join(TMP, "tone.srt")
    n = LC.write_srt(words, a, b, srt)
    txt = open(srt, encoding="utf-8").read()
    ok(n >= 1 and "00:00:01,000 -->" in txt and "no way" in txt, "the .srt: the words shifted by -a (00:00:01,000)")
    wav = os.path.join(TMP, "w.wav")
    ok(LC.audio_window(rec, a, b, wav) and abs((LC.probe_dur(wav) or 0) - (b - a)) < 0.15, "the brain's audio window (16 kHz wav)")


# ============================================================================================ 7. end to end, detached
E2E = {}


def chat_script(burst_at=40.0, n_base=90):
    sc = [(s + 0.3, "msg", {"user": f"u{s % 6}", "text": "nice play"}) for s in range(3, n_base)]
    sc += [(burst_at, "burst", {"n": 40, "users": [f"fan{k}" for k in range(12)], "text": "KEKW KEKW", "emote": True}),
           (burst_at + 0.5, "burst", {"n": 3, "users": ["ca", "cb", "cc"], "text": "clip it"}),
           (20.0, "msg", {"user": "nightbot", "text": "follow the socials"}), (21.0, "msg", {"user": "u1", "text": "!uptime"}),
           (25.0, "msg", {"user": "rude", "text": "delete me", "id": "bad-1"}), (25.6, "clearmsg", {"id": "bad-1"}),
           (27.0, "msg", {"user": "spammer", "text": "spam spam"}), (27.5, "clearchat", {"user": "spammer"}),
           (30.0, "notice", {}), (33.0, "ping", {})]
    return sc


BURST = 85.0                                              # (section 7: REAL 10-s buckets - 6 of them before the burst for the warm-up)


def s7_e2e(media):
    section("7. end to end: a detached watch on FakeHLS + FakeIRC (real 10-s chat buckets)")
    hls, irc = F.FakeHLS(), F.FakeIRC(TMP)
    brain = os.path.join(TMP, "fake_brain.json")
    try:
        while not 2.0 <= (time.time() - 5 + BURST) % 10.0 <= 8.0:   # (the burst + its 'clip it' 0.5 s later in ONE real 10-s chat bucket:
            time.sleep(0.1)                                        #  a bucket edge between them split the moment's chips - 1 run in 20)
        t0 = time.time() - 5
        ch = hls.add("e2echan", F.Channel(media, t0=t0, base=t0 - 86400 * 3))
        irc.add("e2echan", t0, ch.base, chat_script(burst_at=BURST, n_base=110))
        os.environ.update(YTA_LIVE_HLS_URL=hls.url(), YTA_LIVE_IRC=irc.seam(), YTA_LIVE_IRC_CA=irc.ca)
        json.dump({"words": [{"w": "no", "s": 0.0, "e": 0.0}]}, open(brain, "w"))
        os.environ["YTA_LIVE_FAKE_BRAIN"] = brain
        os.environ.pop("YTA_LIVE_NO_BRAIN", None)
        slug = new_slug("e2e")
        os.environ.pop("YTA_LIVE_BUCKET_S", None)          # (this watch: the real 10-s buckets + the 2-bucket settle - the latency
        start_watch(slug, "e2echan", request=True, before=8, after=10, max_h=1)   # a member sees)
        os.environ.update(YTA_LIVE_NO_BRAIN="1", YTA_LIVE_BUCKET_S="2")
        burst_local = t0 + BURST
        # the fake brain's words: around the burst's rec time once the recording knows it
        def words_ready():
            cl = S.Clock.load(LW.P(slug, "rec"))
            t, f = cl.rec_of_wall(ch.base + BURST)
            if t is None or f:
                return None
            json.dump({"words": [{"w": "no", "s": t - 2.0, "e": t - 1.7}, {"w": "way", "s": t - 1.6, "e": t - 1.3}]}, open(brain, "w"))
            return t
        t_burst = wait_for(words_ready, 130)
        clip = wait_for(lambda: next((m for m in (LW._rj(LW.P(slug, "moments_live.json"), {}) or {}).get("moments") or [] if m.get("clip")), None), 80)
        took = time.time() - burst_local
        ok(clip and took <= 60.0, f"the burst became a moment and its clip exists {took:.0f} s after the burst's second (<= 60 s, with "
                                  f"the real 10-s buckets + the 2-bucket settle)")
        if clip:
            ok(clip["a"] <= (t_burst or 0) <= clip["b"] and os.path.exists(LW.P(slug, clip["clip"])) and os.path.exists(LW.P(slug, clip["poster"])),
               f"the clip window holds the burst (t {clip['t']} [{clip['a']}-{clip['b']}], burst at {t_burst}) + its poster")
            ok(any(c["k"] == "emote" for c in clip.get("chips") or []) and any(c["k"] == "call" for c in clip.get("chips") or []),
               "its chips: chat, emotes, 'clip it'")
            ok(LC.probe_wh(LW.P(slug, clip["clip"])) == (1080, 1920), "the quick clip is 1080x1920")
            srt = wait_for(lambda: os.path.exists(LW.P(slug, "live_clips", f"{clip['id']}.srt")) or None, 40)
            ok(srt and "no way" in open(LW.P(slug, "live_clips", f"{clip['id']}.srt"), encoding="utf-8").read(),
               "the brain (detached, fake words) wrote the clip's .srt")
        b = LW.beat(slug)
        ok(b and time.time() - b["t"] < 10 and b["state"] in ("recording", "reconnecting") and isinstance(b.get("gaps"), list),
           "beat.json is fresh (< 10 s) and carries the gaps (the page never re-reads rec/index.jsonl for them)")
        st = "\n".join(LW.status_lines(slug))
        ok("RECORDING" in st and "VERDICT: running, not stuck" in st, "livewatch status: RECORDING + VERDICT running, not stuck")
        rc, out = py("-m", "app.status", "check", slug, timeout=120)
        ok("LIVE: LIVE" in out and "VERDICT: running, not stuck - the live watcher records" in out,
           "app.status check: a LIVE line + the verdict 'running, not stuck - the live watcher records ...'")
        pid = LW.wjson(slug).get("pid")
        t = time.time()
        LW.stop(slug, say=lambda x: None)
        gone = wait_for(lambda: not alive(pid) or None, 20)
        ok(gone and time.time() - t <= 15.5, f"stop: the watch ended and its process exited in {time.time() - t:.1f} s (<= 15 s)")
        j = json.load(open(LW.P(slug, "job.json"), encoding="utf-8"))
        o = j.get("options") or {}
        ok(j["status"] == "waiting" and j["audio"] == "podcast.mp4" and (j.get("source") or {}).get("live") and o.get("chat") == "live"
           and o.get("source_type") == "stream" and (o.get("source_live") or {}).get("rec_s") and j["stages"]["upload"]["status"] == "done",
           "hand-off: the request is 'waiting' (podcast.mp4, source.live, options.source_live.rec_s, stage upload done)")
        cl = S.Clock.load(LW.P(slug, "rec"))
        d = LC.probe_dur(LW.P(slug, "podcast.mp4"))
        ok(d and abs(d - cl.length()) <= 0.2, f"podcast.mp4 = the rec clock ({d} vs {cl.length():.2f} s, +-0.2)")
        chat = json.load(open(LW.P(slug, "chat.json"), encoding="utf-8"))["messages"]
        kek = [m for m in chat if m["msg"] == "KEKW KEKW"]
        want, _ = cl.rec_of_wall(ch.base + BURST)
        ok(kek and want is not None and all(abs(m["t"] - want) <= 0.4 for m in kek[:40]),
           f"chat.json: the burst sits at rec_of_wall(its tmi-sent-ts) (+-0.1 s per message, 7 ms apart: {kek[0]['t'] if kek else None} vs {want})")
        ok(not any(m["msg"] in ("delete me", "spam spam") for m in chat), "moderation: a CLEARMSG'd message and a CLEARCHAT'd user's lines are not in chat.json")
        ok(not any(m["name"].lower() == "nightbot" or m["msg"].startswith("!") for m in chat), "no bot, no !command in chat.json")
        ok(all(set(m) == {"t", "name", "msg"} for m in chat), "chat.json keeps t / name / msg only (no ids, badges, colours)")
        ms = json.load(open(LW.P(slug, "moments_live.json"), encoding="utf-8"))
        ok(ms.get("clock", "").startswith("rec seconds") and ms.get("moments"), "moments_live.json (rec seconds) is there")
        sent = irc.all_lines()
        ok(sent and all(l.split(" ", 1)[0].upper() in LCH.ALLOWED for l in sent), f"the watch sent only whitelisted IRC commands ({len(sent)} lines)")
        rc, out = py("-m", "app.podcast", "show", slug, timeout=60)
        ok("LIVE: recorded live from twitch.tv/e2echan" in out and "livewatch moments" in out, "app.podcast show: the LIVE block")
        rc, out = py("-m", "studio.clipper", "streamhooks", slug, timeout=240)
        mj = LW._rj(LW.P(slug, "moments.json"), None) or {}
        tone, _ = cl.rec_of_wall(ch.base + 45.0)
        cands = mj.get("candidates") or []
        ok(tone is not None and any(abs(float(c.get("t", -99)) - tone) < 3 and any("LOUD" in w for w in c.get("why") or []) for c in cands)
           and mj.get("chat") is True, f"streamhooks (audio only) on the handed-off request finds the tone spike and reads the live chat "
                                       f"(tone at {tone}, candidates {[c.get('t') for c in cands][:5]})")
        E2E.update(slug=slug)
    finally:
        hls.close()
        irc.close()


# ============================================================================================ 8. two streams at once
def s8_multi(media):
    section("8. two streams at once + stop all")
    hls, irc = F.FakeHLS(), F.FakeIRC(TMP)
    try:
        t0 = time.time() - 4
        for c in ("multia", "multib"):
            chn = hls.add(c, F.Channel(media, t0=t0, base=t0 - 86400))
            irc.add(c, t0, chn.base, [(s + 0.5, "msg", {"user": "v", "text": c}) for s in range(2, 40)])
        os.environ.update(YTA_LIVE_HLS_URL=hls.url(), YTA_LIVE_IRC=irc.seam(), YTA_LIVE_IRC_CA=irc.ca)
        sa, sb = new_slug("ma"), new_slug("mb")
        start_watch(sa, "multia", max_h=1)
        start_watch(sb, "multib", max_h=1)
        both = wait_for(lambda: all(LW.beat(s).get("segs", 0) >= 4 and (LW.beat(s).get("chat") or {}).get("n", 0) >= 2 for s in (sa, sb)) or None, 60)
        ok(both, "both watches record and read their own chat")
        others = [w["slug"] for w in LW.live_watches() if not w["slug"].startswith("zz-lw-")]
        if others:
            print(f"  --   real watches run on this PC ({others}): stop all is not run - each test watch is stopped by its slug")
            for s in (sa, sb):
                LW.stop(s, say=lambda x: None)
        else:
            rc, out = py("-m", "studio.livewatch", "stop", "all", timeout=120)
        ended = wait_for(lambda: all(LW.wjson(s).get("state") == "ended" for s in (sa, sb)) or None, 60)
        ok(ended, "stop all: both ended and handed off")
        ok(all(json.load(open(LW.P(s, "chat.json"), encoding="utf-8"))["messages"] for s in (sa, sb))
           and all(m["msg"] == "multia" for m in json.load(open(LW.P(sa, "chat.json"), encoding="utf-8"))["messages"]),
           "each chat.json holds only its own channel's chat")
    finally:
        hls.close()
        irc.close()


# ============================================================================================ 9. crash + resume
def s9_crash(media):
    section("9. crash + resume + the restart limit")
    hls, irc = F.FakeHLS(), F.FakeIRC(TMP)
    try:
        t0 = time.time() - 3
        chn = hls.add("crashchan", F.Channel(media, t0=t0, base=t0 - 86400))
        irc.add("crashchan", t0, chn.base, [(s + 0.5, "msg", {"user": "v", "text": f"m{s}"}) for s in range(2, 70)])
        os.environ.update(YTA_LIVE_HLS_URL=hls.url(), YTA_LIVE_IRC=irc.seam(), YTA_LIVE_IRC_CA=irc.ca)
        slug = new_slug("crash")
        pid = start_watch(slug, "crashchan", request=True, max_h=1)
        wait_for(lambda: LW.beat(slug).get("segs", 0) >= 14 or None, 50)
        n_chat = LW.beat(slug).get("chat", {}).get("n", 0)
        LW._kill_tree(pid)
        wait_for(lambda: not alive(pid) or None, 15)
        wait_for(lambda: not LW.is_alive(slug) or None, 15)   # (the OS frees the run lock a moment after the launcher's pid is gone: the
        code, words = LW.verdict(slug)                        #  verdict read "running" + resume() started nothing - as section 18, 14aaa29)
        ok(code == "stopped" and f"python -m studio.livewatch resume {slug}" in words, f"a killed watch reads STOPPED + the resume command ({words[:90]})")
        pj0 = json.load(open(LW.P(slug, "rec", "parts.json"), encoding="utf-8"))
        ok(pj0.get("open"), "the crash left an open part (its file and index stay consistent)")
        n_seg = len(S.read_index(LW.P(slug, "rec")))
        n_stored = len(LCH.ChatLog.read(LW.P(slug, "chat_live.jsonl"))[0])
        os.environ["YTA_LIVE_HANDOFF_SLOW_S"] = "12"     # (the resumed watch's hand-off takes 12 s - a long recording's join)
        pid2 = LW.resume(slug, say=lambda x: None)
        os.environ.pop("YTA_LIVE_HANDOFF_SLOW_S", None)
        PIDS.add(int(pid2 or 0))
        old_pid = LW.beat(slug).get("pid")
        wait_for(lambda: LW.beat(slug).get("pid") not in (None, old_pid) and len(S.read_index(LW.P(slug, "rec"))) >= n_seg + 4 or None, 50)
        wpid = LW.beat(slug).get("pid")                 # (the interpreter itself: the .venv launcher's child on Windows)
        n_res = (LW.beat(slug).get("chat") or {}).get("n", 0)
        # the watchdog against a LIVE process with an old heartbeat (a PC that slept, a long hand-off): never a 2nd run
        spawned0 = LW.wjson(slug).get("spawned")
        LW._wj(LW.P(slug, "live", "beat.json"), dict(LW.beat(slug), t=time.time() - 200))
        got = LW.resume_dead(say=lambda x: None)
        ok(slug not in got and LW.is_alive(slug) and LW.wjson(slug).get("spawned") == spawned0 and alive(pid2),
           "the watchdog leaves a watch alone whose process holds its run lock - even with a 200-s-old heartbeat (no 2nd run)")
        rc, out2 = py("-m", "studio.livewatch", "run", slug, timeout=90, env=dict(os.environ, YTA_LIVE_RUN_WAIT_S="1"))
        ok("another process already works on this watch" in out2 and alive(pid2),
           "a 2nd `run` of the same watch ends at once and touches nothing (the run lock)")
        pj = json.load(open(LW.P(slug, "rec", "parts.json"), encoding="utf-8"))
        crash = [e for e in pj["parts"] if e["why"] == "crash"]
        ok(crash and crash[0]["p"] == pj0["open"]["p"], "resume: the open part was cut back to its last indexed segment and closed (why crash)")
        idx = S.read_index(LW.P(slug, "rec"))
        okb = all(x["o"] + x["l"] <= os.path.getsize(LW.P(slug, "rec", e["file"])) for e in pj["parts"] for x in idx if x["p"] == e["p"])
        newp = max([x["p"] for x in idx] + [0])
        ok(okb and newp > pj0["open"]["p"], f"a new part after the crash; no index line points past its file (no partial segment) "
                                            f"(bytes ok {okb}, newest part {newp} vs crashed {pj0['open']['p']}, open now "
                                            f"{(pj.get('open') or {}).get('p')}, beat segs {LW.beat(slug).get('segs')})")
        n2 = wait_for(lambda: LW.beat(slug).get("chat", {}).get("n", 0) > 0 or None, 20)
        ok(n2 and len(LCH.ChatLog.read(LW.P(slug, "chat_live.jsonl"))[0]) > n_chat, "the chat goes on in the same chat_live.jsonl")
        ok(n_stored > 0 and n_res >= n_stored, f"a resume keeps counting the chat from the stored total ({n_res} right after the "
                                               f"resume, {n_stored} stored before - the count restarted at 0)")
        msgs, t = [], time.time()
        LW.stop(slug, wait=5.0, say=msgs.append)          # (Stop's own limit 5 s - the hand-off takes 12)
        h = LW.wjson(slug).get("handoff") or {}
        ok(wpid and h.get("by") == wpid and h.get("done") and not any("did not stop" in m for m in msgs) and time.time() - t >= 10,
           f"Stop during a 12-s hand-off: it waits ({time.time() - t:.0f} s) - never killed in the middle of the join; the watch's own "
           f"process made the stream request")
        j = json.load(open(LW.P(slug, "job.json"), encoding="utf-8"))
        ok(j["status"] == "waiting" and os.path.exists(LW.P(slug, "podcast.mp4")), "the resumed watch hands off as usual")
        chat_line = next((x for x in LW.status_lines(slug) if x.startswith("CHAT:")), "")
        ok(chat_line.startswith("CHAT: ended with the watch") and f"{h.get('chat_n')} messages" in chat_line
           and "could not be read" not in chat_line,
           f"status of the ended watch: its chat ended with it + the chat.json count - never 'could not be read' ({chat_line!r})")
        # the restart limit: 5 restarts in the last hour -> no 6th, state error
        slug2 = new_slug("limit")
        LW.create("limitchan", rights="own", slug=slug2)
        LW.wupd(slug2, pid=999999, restarts=[time.time() - 60 * k for k in range(5)], state="recording", run_started=time.time() - 100)
        got = LW.resume_dead(say=lambda x: None)
        w = LW.wjson(slug2)
        ok(slug2 not in got and w.get("state") == "error" and w.get("why") == "error:keeps_stopping",
           "the watchdog: 5 restarts this hour -> not restarted again, state error (keeps stopping)")
    finally:
        hls.close()
        irc.close()


# ============================================================================================ 10. limits
def s10_limits(media):
    section("10. limits: the disk floor, max hours, offline longer than the grace")
    hls, irc = F.FakeHLS(), F.FakeIRC(TMP)
    off_dir = os.path.join(TMP, "offline")
    os.makedirs(off_dir, exist_ok=True)
    try:
        t0 = time.time() - 3
        for c in ("diskchan", "maxchan", "offchan"):
            hls.add(c, F.Channel(media, t0=t0, base=t0 - 86400))
        os.environ.update(YTA_LIVE_HLS_URL=hls.url(), YTA_LIVE_IRC=irc.seam(), YTA_LIVE_IRC_CA=irc.ca,
                          YTA_LIVE_OFFLINE_FILE=os.path.join(off_dir, "{login}.offline"))
        open(os.path.join(off_dir, "offchan.offline"), "w").close()
        sd, sm, so = new_slug("disk"), new_slug("max"), new_slug("off")
        os.environ["YTA_LIVE_FREE_GB_FAKE"] = "3"
        start_watch(sd, "diskchan", request=True)
        os.environ.pop("YTA_LIVE_FREE_GB_FAKE", None)
        start_watch(sm, "maxchan", request=True, max_h=0.005)
        start_watch(so, "offchan", grace_min=0.1, start_grace_min=0.1)
        done = wait_for(lambda: all(LW.wjson(s).get("state") == "ended" for s in (sd, sm, so)) or None, 75)
        ws = {s: LW.wjson(s) for s in (sd, sm, so)}
        ok(ws[sd].get("why") == "disk" and json.load(open(LW.P(sd, "job.json"), encoding="utf-8"))["status"] in ("waiting", "error"),
           f"under the disk floor: stopped 'disk' + handed off ({ws[sd].get('state')}, {ws[sd].get('why')})")
        ok(ws[sm].get("why") == "max_hours" and json.load(open(LW.P(sm, "job.json"), encoding="utf-8"))["status"] == "waiting",
           f"max hours: stopped 'max_hours' + handed off ({ws[sm].get('why')})")
        ok(ws[so].get("why") == "offline", f"offline longer than the grace: ended 'offline' ({ws[so].get('why')})")
        ok(done, "all three ended by themselves")
    finally:
        os.environ.pop("YTA_LIVE_OFFLINE_FILE", None)
        os.environ.pop("YTA_LIVE_FREE_GB_FAKE", None)
        hls.close()
        irc.close()


# ============================================================================================ 11. the audio-first hand-off
def s11_audio(media):
    section("11. the audio-first hand-off + fetch --window from the recording")
    hls, irc = F.FakeHLS(), F.FakeIRC(TMP)
    try:
        t0 = time.time() - 3
        hls.add("audchan", F.Channel(media, t0=t0, base=t0 - 86400))
        os.environ.update(YTA_LIVE_HLS_URL=hls.url(), YTA_LIVE_IRC=irc.seam(), YTA_LIVE_IRC_CA=irc.ca, YTA_LIVE_AUDIO_FIRST_S="12")
        slug = new_slug("aud")
        start_watch(slug, "audchan", request=True, max_h=0.006)
        os.environ.pop("YTA_LIVE_AUDIO_FIRST_S", None)
        wait_for(lambda: LW.wjson(slug).get("state") == "ended" or None, 60)
        j = json.load(open(LW.P(slug, "job.json"), encoding="utf-8"))
        ok(j["status"] == "waiting" and j["audio"] == "stream_audio.m4a" and os.path.exists(LW.P(slug, "stream_audio.m4a"))
           and not os.path.exists(LW.P(slug, "podcast.mp4")) and (j.get("source") or {}).get("audio_only"),
           "a recording longer than the audio-first limit joins only the SOUND (stream_audio.m4a)")
        rc, out = py("-m", "app.podcast", "fetch", slug, timeout=60)
        ok(rc != 0 and "recorded live" in out, "fetch without a window: 'recorded live - everything is on this PC already'")
        rc, out = py("-m", "app.podcast", "fetch", slug, "--window", "3.5-9", timeout=120)
        wj = LW._rj(LW.P(slug, "window.json"), {}) or {}
        cl = S.Clock.load(LW.P(slug, "rec"))
        seg = next((s for s in cl.segs if cl.seg_rec(s) <= 3.5 < cl.seg_rec(s) + s["d"]), None)
        ok(rc == 0 and os.path.exists(LW.P(slug, "podcast.mp4")) and seg and abs(wj.get("vod_a", -1) - cl.seg_rec(seg)) < 0.01
           and wj.get("asked") == [3.5, 9.0], f"fetch --window cuts from the recording: podcast.mp4 + window.json vod_a = the start of the segment holding a ({wj.get('vod_a')})")
        d = LC.probe_dur(LW.P(slug, "podcast.mp4")) or 0
        ok(abs(d - (wj.get("vod_b", 0) - wj.get("vod_a", 0))) < 0.2, f"the window file spans vod_a..vod_b ({d:.2f} s)")
    finally:
        hls.close()
        irc.close()


# ============================================================================================ 12. GTA 6 Stream Farm (fake brain)
GTA = {}


def _gta_copy(src_slug, tag, game, meta, rights="client"):
    """a copy of a recorded GTA watch with another game / title / category (the brain's work cleared)"""
    slug = new_slug(tag)
    shutil.copytree(os.path.join(LW.PROJ, src_slug), os.path.join(LW.PROJ, slug))
    with contextlib.suppress(OSError):
        os.remove(os.path.join(LW.PROJ, slug, "ideas_live.json"))
    shutil.rmtree(os.path.join(LW.PROJ, slug, "brain"), ignore_errors=True)
    w = LW.wjson(src_slug)
    w.update(slug=slug, game=game, meta=meta, rights=rights)
    LW._wj(LW.P(slug, "live", "watch.json"), w)
    return w


def _brain_all(w, n=12):
    from studio import livememory as LM
    k = 0
    while k < n and LM.brain_step(w):
        k += 1
    return k


def s12(media):
    section("12. GTA 6 Stream Farm: the idea scorer, the folders, the cap, the GTA rules (fake brain)")
    from studio import gtacue as GC, gta6lab as LB, livememory as LM
    lab_d = os.path.join(TMP, "lab")
    os.makedirs(lab_d, exist_ok=True)
    LB.LAB_D = lab_d
    json.dump({"ideas": [{"id": "i1117000000ab12", "created": time.time(), "status": "new",
                          "versions": [{"title": "The secret swamps of Leonida", "idea": "every swamp and secret spot streamers found",
                                        "format": "map"}]}]}, open(os.path.join(lab_d, "ideas.json"), "w", encoding="utf-8"))
    LM._scripts = lambda: [{"sid": "zzscript1", "title": "Ten things in GTA 6", "cues": [{"cue": "cue07", "words": "flamingo lake",
                                                                                            "what": "a flamingo at a lake"}]}]
    LM._M.clear()
    os.environ["YTA_GTA6_TODAY"] = "2026-11-21"                       # after the launch: the GTA 6 rules apply as on a real day
    hls = F.FakeHLS()
    try:
        t0 = time.time() - 2
        base = GC.unlock_ts() + 3600
        hls.add("gtachan", F.Channel(media, t0=t0, base=base))
        os.environ["YTA_LIVE_HLS_URL"] = hls.url()
        slug = new_slug("gta")
        LW.create("gtachan", context="gta6", rights="client", slug=slug, game="gta6", display="GtaChan")
        rec = LW.P(slug, "rec")
        wr = S.PartWriter(rec, part_len=12)
        r = S.Recorder("gtachan", "1080p60", wr, lambda st, **k: None, grace_s=10)
        th = threading.Thread(target=r.run, daemon=True)
        th.start()
        wait_for(lambda: (time.time() - t0 > 41) or None, 60)
        r.stop()
        th.join(20)
        wr.close()
        for e in json.load(open(os.path.join(rec, "parts.json"), encoding="utf-8"))["parts"]:
            pass
        cl = S.Clock.load(rec)
        rt = lambda s: cl.rec_of_wall(base + s)[0]                     # noqa: E731 - content second -> rec second
        ok(cl.length() > 30, f"a GTA 6 recording of {cl.length():.0f} s (PDT after GTA 6's unlock)")
        chat = LCH.ChatLog(LW.P(slug, "chat_live.jsonl"))
        for k in range(9):
            chat.add({"w": base + 9 + k * 0.4, "name": f"viewer{k}", "msg": "the cops are coming RUN", "login": f"v{k}"})
        chat.close()
        brain = os.path.join(TMP, "gta_brain.json")
        t_pol, t_egg, t_lab, t_cue = rt(8), rt(19), rt(29), rt(36)
        words = [{"w": w, "s": t_pol + k * 0.4, "e": t_pol + k * 0.4 + 0.3} for k, w in enumerate("five stars the cops are on my supercar".split())]
        words += [{"w": w, "s": t_egg + k * 0.4, "e": t_egg + k * 0.4 + 0.3} for k, w in enumerate("i found an easter egg a ufo right there".split())]
        words += [{"w": w, "s": t_lab + k * 0.4, "e": t_lab + k * 0.4 + 0.3} for k, w in enumerate("this secret swamp spot".split())]
        words += [{"w": w, "s": t_cue + k * 0.4, "e": t_cue + k * 0.4 + 0.3} for k, w in enumerate("look a flamingo at the lake".split())]
        tags = {str(round(t_pol + 3)): [["a car chase with police cars", 0.27], ["a car driving through a city street", 0.24]],
                str(round(t_egg + 2)): [["a ufo in the night sky", 0.23]], str(round(t_lab + 2)): [["a swamp with trees", 0.22]],
                str(round(t_cue + 1)): [["cue:cue07", 0.2]]}
        json.dump({"words": words, "tags": tags, "scene": {}}, open(brain, "w"))
        os.environ["YTA_LIVE_FAKE_BRAIN"] = brain
        w = LW.wjson(slug)
        w["meta"] = [{"rec": 0, "title": "GTA 6 day 1 - first hours", "category": "Grand Theft Auto VI"}]
        LW._wj(LW.P(slug, "live", "watch.json"), w)
        whole = []                                        # (the brain reads the chat incrementally: a read of the WHOLE file per part
        real_read = LCH.ChatLog.__dict__["read"]          #  made it O(N^2) over a stream - it must never happen in brain_step)

        def no_whole_read(path):
            whole.append(path)
            return real_read.__func__(path)
        LCH.ChatLog.read = staticmethod(no_whole_read)
        try:
            n = _brain_all(w)
        finally:
            LCH.ChatLog.read = real_read
        ok(not whole and (LM._TAIL.get(slug) or LCH.ChatTail("")).k == 9,
           f"the brain reads chat_live.jsonl incrementally (ChatTail: the new lines only) - never the whole file for each part "
           f"({len(whole)} whole reads)")
        il = json.load(open(LW.P(slug, "ideas_live.json"), encoding="utf-8"))
        filed = {k for m in il["moments"] for k in m.get("filed") or []}
        ok(n >= 2 and {"police_chases-gta6", "easter_eggs-gta6"} <= filed, f"the scorer filed the police chase and the easter egg ({sorted(filed)})")
        ok("vehicles-gta6" in filed, "one window that fits two ideas (police + the supercar) is filed under both")
        lab_key = next((k for k in filed if k.startswith("lab_")), None)
        ok(lab_key, "an idea lab card is an idea too (its words + its format's picture tags)")
        cue_m = [m for m in il["moments"] if m.get("cue") == "cue07"]
        ok(cue_m and any(k.startswith("script_") for k in cue_m[0]["keys"]), "a moment matching a script's shot is filed with its cue (cue07)")
        pol = LM.idea_view("police_chases-gta6") or {}
        c0 = (pol.get("clips") or [{}])[0]
        note = LW._rj(LM.mem_d("ideas", "police_chases-gta6", "clips", (c0.get("cid") or "x") + ".json"), {}) or {}
        ok(c0 and note.get("credit") == "Gameplay: GtaChan (Twitch)" and note.get("streamer") == "GtaChan" and note.get("rights") == "client"
           and note.get("game") == "gta6" and note.get("url") == "https://www.twitch.tv/gtachan",
           "the note keeps the streamer, the time, why, the credit 'Gameplay: GtaChan (Twitch)', the rights and the game")
        ij_pol = LW._rj(LM.mem_d("ideas", "police_chases-gta6", "idea.json"), {}) or {}
        ok(note and "before_release" not in note and ij_pol.get("clips") and not any("before_release" in c for c in ij_pol["clips"])
           and not any(m.get("before_release") for m in il["moments"]),
           "after the release (11-21, moments after 11-18 10:00 UTC): filed WITHOUT before_release (the note, idea.json, the brain's record)")
        mp4 = LM.mem_d("ideas", "police_chases-gta6", "clips", c0.get("cid", "x") + ".mp4")
        ok(os.path.exists(mp4) and not LC.has_audio(mp4) and os.path.exists(mp4[:-4] + ".jpg") and os.path.exists(mp4[:-4] + "_sheet.jpg")
           and "Gameplay: GtaChan (Twitch)" in open(LM.mem_d("ideas", "police_chases-gta6", "NOTES.md"), encoding="utf-8").read(),
           "the clip is 16:9 WITHOUT sound (licensed radio) + poster + sheet; NOTES.md lists the credit")
        v_mp4 = LM.mem_d("ideas", "vehicles-gta6", "clips", c0.get("cid", "x") + ".mp4")
        ok(os.path.exists(v_mp4) and os.stat(v_mp4).st_ino == os.stat(mp4).st_ino,
           "a clip under two ideas is ONE file on disk (a hard link)")
        u = LM.usage()
        ok(u["clips"] >= 1 and u["bytes"] > 0 and u["gb_cap"] > 0, f"usage counts hard links once ({u})")
        GTA.update(slug=slug, cid=c0.get("cid"), base=base)
        # the GTA rules: each failing case files nothing and says why
        for tag, game, meta, code in (("cat", "gta6", [{"rec": 0, "title": "chatting after GTA", "category": "Just Chatting"}], "category"),
                                      ("rp", "gta6", [{"rec": 0, "title": "GTA 6 RP server night", "category": "Grand Theft Auto VI"}], "not_real")):
            wx = _gta_copy(slug, tag, game, meta)
            _brain_all(wx)
            ilx = LW._rj(LW.P(wx["slug"], "ideas_live.json"), {}) or {}
            fx = {k for m in ilx.get("moments") or [] for k in m.get("filed") or []}
            ok(not fx and (ilx.get("note") or {}).get("code") == code and (ilx.get("note") or {}).get("cat") == meta[0]["category"],
               f"{meta[0]['category']} / \"{meta[0]['title']}\": nothing filed, the row says why ({(ilx.get('note') or {}).get('why')})")
        os.environ["YTA_GTA6_TODAY"] = "2026-11-17"
        wx = _gta_copy(slug, "pre", "gta6", [{"rec": 0, "title": "GTA 6", "category": "Grand Theft Auto VI"}])
        _brain_all(wx)
        ilx = LW._rj(LW.P(wx["slug"], "ideas_live.json"), {}) or {}
        ok(not any(m.get("filed") for m in ilx.get("moments") or []) and (ilx.get("note") or {}).get("code") == "prelaunch",
           "before the tools' gates (11-17 12:00 UTC): no GTA 6 clip is filed (prelaunch) - as before")
        # the gates open, the game not out (11-17 15:00 UTC - the owner: "unlock it now that way we can catch bugs instead of waiting
        # the next day"): filed now, each tagged before_release (a memory folder of its own: the cap / take checks below keep theirs)
        with _env(YTA_GTA6_NOW=str(GC.GATES_TS + 900), YTA_LIVE_MEMORY_DIR=os.path.join(TMP, "memory_open")):
            wx = _gta_copy(slug, "open", "gta6", [{"rec": 0, "title": "GTA 6 day 1 - first hours", "category": "Grand Theft Auto VI"}])
            _brain_all(wx)
            ilx = LW._rj(LW.P(wx["slug"], "ideas_live.json"), {}) or {}
            fo = [m for m in ilx.get("moments") or [] if m.get("filed")]
            notes_o = [LW._rj(LM.mem_d("ideas", k, "clips", f"{wx['slug']}_{m['id']}.json"), {}) or {} for m in fo for k in m["filed"]]
            ents_o = [c for k in sorted({k for m in fo for k in m["filed"]})
                      for c in (LW._rj(LM.mem_d("ideas", k, "idea.json"), {}) or {}).get("clips") or []]
        ok(fo and notes_o and ents_o and (ilx.get("note") or {}).get("code") == "ok" and all(m.get("before_release") is True for m in fo)
           and all(n.get("before_release") is True and n.get("game") == "gta6" for n in notes_o)
           and all(c.get("before_release") is True for c in ents_o),
           f"11-17 15:00 UTC (the gates open, the game not out): GTA 6 moments are filed - each WITH before_release: true on its note, "
           f"its idea.json entry and the brain's record ({len(fo)} moments, {len(notes_o)} notes, {len(ents_o)} entries)")
        wx = _gta_copy(slug, "g5", "gta5", [{"rec": 0, "title": "GTA 5 heists all night", "category": "Grand Theft Auto V"}])
        _brain_all(wx)
        ilx = LW._rj(LW.P(wx["slug"], "ideas_live.json"), {}) or {}
        f5 = {k for m in ilx.get("moments") or [] for k in m.get("filed") or []}
        ok(f5 and all(k.endswith("-gta5") for k in f5) and os.path.isdir(LM.mem_d("ideas", "police_chases-gta5")),
           f"the GTA 5 rehearsal files into GTA 5 folders only ({sorted(f5)[:4]})")
        os.environ["YTA_GTA6_TODAY"] = "2026-11-21"
        with _env(YTA_LIVE_MEMORY_DIR=os.path.join(TMP, "memory_yt")):   # (a YouTube watch's clips - 2026-11-18, YouTube Live)
            wy = _gta_copy(slug, "ytgta", "gta6", [{"rec": 0, "title": "GTA 6 day 1 - first hours", "category": "Grand Theft Auto VI"}])
            wy.update(site="youtube", login="@gtayt", display="GTA YT", url="https://www.youtube.com/@gtayt/live")
            LW._wj(LW.P(wy["slug"], "live", "watch.json"), wy)
            _brain_all(wy)
            fy = [m for m in (LW._rj(LW.P(wy["slug"], "ideas_live.json"), {}) or {}).get("moments") or [] if m.get("filed")]
            notes_y = [LW._rj(LM.mem_d("ideas", k, "clips", f"{wy['slug']}_{m['id']}.json"), {}) or {} for m in fy for k in m["filed"]]
        ok(notes_y and all(n.get("credit") == "Gameplay: GTA YT (YouTube)" and n.get("site") == "youtube"
                           and n.get("url") == "https://www.youtube.com/@gtayt/live" for n in notes_y),
           f"a YouTube watch's GTA clips: credited 'Gameplay: GTA YT (YouTube)', site youtube, the channel's link ({len(notes_y)} notes)")
        # the cap: the member's number of ideas
        before = {r["key"] for r in LM.summary()["ideas"]}
        LM.set_settings(pin="easter_eggs-gta6")
        LM.set_settings(pin="police_chases-gta6")         # (section 13 takes its clip: which unpinned ideas are the weakest depends on
        go = LM.would_go(3)                               #  the segment the recording started at - a second later moves the words and
        LM.set_settings(cap=3)                            #  tags into other windows; it pruned this idea on a busy PC and section 13
        gone = LM.prune()                                 #  aborted the suite)
        after = {r["key"] for r in LM.summary()["ideas"]}
        LM.set_settings(unpin="police_chases-gta6")
        ok(len(after) == 3 and {"easter_eggs-gta6", "police_chases-gta6"} <= after and set(gone) == before - after
           and set(go) == set(gone),
           f"cap 3: the weakest unpinned ideas went first ({len(before)} -> {len(after)}: {sorted(after)}), the pinned ones stayed")
        keep = next(iter(after - {"easter_eggs-gta6"}), None)
        if keep:                                          # clips per idea: the best stay
            ij = json.load(open(LM.mem_d("ideas", keep, "idea.json"), encoding="utf-8"))
            src = LM.mem_d("ideas", keep, "clips", ij["clips"][0]["cid"] + ".mp4")
            for k in range(4):
                cid = f"zzfake_i9{k:03d}"
                shutil.copy2(src, LM.mem_d("ideas", keep, "clips", cid + ".mp4"))
                ij["clips"].append({"cid": cid, "score": 1 + k, "login": "x", "made": time.time()})
            json.dump(ij, open(LM.mem_d("ideas", keep, "idea.json"), "w", encoding="utf-8"))
            LM.set_settings(per=3)
            LM.prune()
            ij = json.load(open(LM.mem_d("ideas", keep, "idea.json"), encoding="utf-8"))
            ok(len(ij["clips"]) == 3 and min(c["score"] for c in ij["clips"]) >= 2 and not os.path.exists(LM.mem_d("ideas", keep, "clips", "zzfake_i9000.mp4")),
               "clips per idea 3: each idea keeps its 3 best clips (the files of the others are gone)")
        LM.set_settings(cap=12, per=10)
        # the free-disk floor (8 GB = the watcher's 6 + 2): NOTHING saved is deleted for it - pinned or not - and no new clip is
        # filed (before: every idea went, pinned ones too, and each clip filed after that went again)
        keys0 = sorted(r["key"] for r in LM.summary()["ideas"])
        if keys0:
            LM.set_settings(pin=keys0[-1])
        os.environ["YTA_LIVE_FREE_GB_FAKE"] = "7.5"
        try:
            gone = LM.prune()
            wf = _gta_copy(slug, "full", "gta6", [{"rec": 0, "title": "GTA 6 day 1 - first hours", "category": "Grand Theft Auto VI"}])
            _brain_all(wf)
            ilf = LW._rj(LW.P(wf["slug"], "ideas_live.json"), {}) or {}
            full = LM.summary().get("full")
        finally:
            os.environ.pop("YTA_LIVE_FREE_GB_FAKE", None)
        keys1 = sorted(r["key"] for r in LM.summary()["ideas"])
        skipped = [m for m in ilf.get("moments") or [] if m.get("rule") == "disk"]
        ok(keys0 and not gone and keys1 == keys0 and skipped and not any(m.get("filed") for m in ilf.get("moments") or []) and full,
           f"7.5 GB free (under the memory's 8-GB floor): no idea removed ({len(keys0)} kept, the pinned one too), no new clip filed "
           f"({len(skipped)} moments wait for room) and the card says the disk is full")
        if keys0:
            LM.set_settings(unpin=keys0[-1])
        GTA["keys"] = sorted({r["key"] for r in LM.summary()["ideas"]})
    finally:
        hls.close()
        os.environ.pop("YTA_LIVE_FAKE_BRAIN", None)


# ============================================================================================ 13. take + findshots (the GTA pipeline)
def s13(media):
    section("13. the clip memory -> the GTA pipeline: take (consent, creator, credit, own stream) + findshots memory-first")
    from studio import gta6 as G, gtacue as GC, gtalink as GL, livememory as LM
    if not GTA.get("cid"):
        ok(False, "section 12's clips are there")
        return
    gp = os.path.join(TMP, "gameplay")
    os.makedirs(gp, exist_ok=True)
    G.GP_D = gp
    asked = []

    def fake_consent(sid, member_yes=False, fcue=None, say=print):
        asked.append((sid, member_yes, fcue))
        if not member_yes:
            raise SystemExit(f"script {sid}: other creators' clips are not chosen by the member yet - ASK the member first, in plain "
                             f"words: {GC.OPT_NOTICE} Only after their yes in chat: the same command with --member-said-yes")
        return True
    GC.consent_for = fake_consent
    GL.cue_scripts = lambda cid: ["zzscript1"]
    cid = GTA["cid"]
    try:
        LM.take(cid, 7, say=lambda x: None, tag=False)
        refused = None
    except SystemExit as e:
        refused = str(e)
    ok(refused and "--member-said-yes" in refused and "reused-content" in refused,
       f"take without the script's consent: refused with the notice (ask first) ({(refused or '')[:90]})")
    msgs = []
    try:
        gid = LM.take(cid, 7, member_yes=True, box="0,0,320,180", say=msgs.append, tag=False)
    except SystemExit as e:                               # (a clip the memory lost: a failed check - never the end of the whole test)
        ok(False, f"--member-said-yes: take works ({e})")
        return
    meta = json.load(open(os.path.join(gp, gid, "meta.json"), encoding="utf-8"))
    cr = meta.get("creator") or {}
    ok(cr.get("site") == "twitch" and cr.get("checked") is False and cr.get("channel") == "GtaChan" and cr.get("via") == "live"
       and meta.get("cue") == "cue07" and meta.get("script") == "zzscript1" and asked[-1] == ("zzscript1", True, "cue07"),
       "--member-said-yes: My gameplay gets it with the creator (site twitch, checked false: place waits for Claude's LOOK), cue + script")
    ok(any("gameplay ok " + gid in m for m in msgs) and any("Gameplay: GtaChan (Twitch)" in m for m in msgs),
       "take says the credit and the LOOK step (gameplay ok <gid>)")
    ok(LC.probe_wh(os.path.join(gp, gid, meta["file"])) == (320, 180), "--box crops the clip (the facecam / overlays left out)")
    # the member's own stream: their own recording, no creator
    own = _gta_copy(GTA["slug"], "own", "gta6", [{"rec": 0, "title": "my GTA 6 stream", "category": "Grand Theft Auto VI"}], rights="own")
    os.environ["YTA_LIVE_FAKE_BRAIN"] = os.path.join(TMP, "gta_brain.json")
    _brain_all(own)
    os.environ.pop("YTA_LIVE_FAKE_BRAIN", None)
    ilo = LW._rj(LW.P(own["slug"], "ideas_live.json"), {}) or {}
    ocid = next((f"{own['slug']}_{m['id']}" for m in ilo.get("moments") or [] if m.get("filed")), None)
    if ocid:
        gid2 = LM.take(ocid, 7, say=lambda x: None, tag=False)
        m2 = json.load(open(os.path.join(gp, gid2, "meta.json"), encoding="utf-8"))
        ok(not m2.get("creator"), "the member's OWN stream: a plain recording of theirs (no creator, no consent ask)")
    else:
        ok(False, "the own stream's clips were filed")
    # findshots: the memory first - a strong match skips the YouTube search for that shot
    calls = []
    GC.cuefind = lambda *a, **k: calls.append(a) or []
    G.unlooked = lambda script=None: []
    G._capture_target = lambda tg: (None, None, "zzscript1")
    G.cap_state = lambda sid: {}
    G._yt_blocked = lambda: None
    GC.consent_off = lambda sid: False
    GC.script_consent = lambda sid: True
    item = {"cue": "cue07", "what": "police car chase with five stars", "where": "TBD", "recorded": False}
    G.capture = lambda tg, gm=None, write_files=False: {"script": "zzscript1", "cues": [item], "generic": []}
    out = []
    GC.findshots("zzscript1", cue=7, say=out.append)
    txt = "\n".join(out)
    ok("MEMORY " in txt and "python -m studio.livewatch take " in txt and "--cue cue07" in txt and "Gameplay: GtaChan (Twitch)" in txt,
       "findshots prints the MEMORY line(s): the streamer, the credit, the sheet and the take command")
    ok(not calls and "no YouTube search for this shot" in txt, "a strong memory match: findshots does NOT search YouTube for that shot")
    rows = LM.match("an alien spaceship over the desert", "gta6")
    ok(all(r[0] < GC.MEM_STRONG for r in rows), "a shot the memory does not have: no strong match (YouTube is searched as before)")


# ============================================================================================ 15. the page's API (Flask test client)
def s15(media):
    section("15. the page's API: /api/podcast source=live, /api/live (Flask test client, no studio server)")
    from app import server as SV
    c = SV.app.test_client()
    base = {"source_type": "stream", "source": "live", "stream_type": "gaming_cam", "clip_styles": "stream_crew", "per_style": "2",
            "live_rights": "client"}
    for chan, code in (("", "empty"), ("https://kick.com/someone", "kick"), ("https://www.twitch.tv/videos/123456789", "vod_link"),
                       ("https://www.youtube.com/@x/live", "youtube_locked")):   # (the last one under the kill switch - YouTube
        with _env(**({"YTA_LIVE_YT_OFF": "1", "YTA_LIVE_YT_TEST": None} if code == "youtube_locked" else {})):   # Live is on)
            r = c.post("/api/podcast", data=dict(base, live_channel=chan))
        ok(r.status_code == 400 and (r.get_json() or {}).get("code") == code, f"/api/podcast source=live {chan!r}: 400 {code}")
    r = c.post("/api/podcast", data=dict(base, live_channel="zzlwapi", live_rights=""))
    ok(r.status_code == 400 and (r.get_json() or {}).get("code") == "need_rights", "no rights chosen: 400 need_rights")
    for s in list(SLUGS):                                 # (sections 12-13's GTA watches are folders the brain scored in this process -
        w0 = LW.wjson(s) if os.path.isfile(os.path.join(LW.PROJ, s, "live", "watch.json")) else {}   # never started: they must not
        if w0.get("want") == "on" and not w0.get("pid"):                                              # fill the 6 live slots)
            LW.wupd(s, want="off", state="ended")
    hls, irc = F.FakeHLS(), F.FakeIRC(TMP)
    try:
        t0 = time.time() - 3
        hls.add("zzlwapi", F.Channel(media, t0=t0, base=t0 - 86400))
        irc.add("zzlwapi", t0, t0 - 86400, [(s + 0.5, "msg", {"user": "v", "text": "hi"}) for s in range(2, 60)])
        os.environ.update(YTA_LIVE_HLS_URL=hls.url(), YTA_LIVE_IRC=irc.seam(), YTA_LIVE_IRC_CA=irc.ca)
        r = c.post("/api/podcast", data=dict(base, live_channel="twitch.tv/zzlwapi", title=""))
        j = r.get_json() or {}
        slug = j.get("slug")
        if slug:
            SLUGS.add(slug)
            p = LW.wjson(slug).get("pid")
            if p:
                PIDS.add(int(p))
        ok(r.status_code == 200 and j.get("status") == "recording" and slug and slug.startswith("zzlwapi-live-")
           and (j.get("options") or {}).get("source_live", {}).get("rights") == "client",
           f"Watch live through /api/podcast: a stream request in status 'recording' ({slug or (r.status_code, j)})")
        if not slug:                                      # (no watch: the checks that need one cannot run - never a crash)
            return
        rec = wait_for(lambda: LW.beat(slug).get("segs", 0) >= 3 or None, 40) if slug else None
        ok(rec, "the page's Start began a detached watch that records")
        d = c.get("/api/live?ctx=clip&m=12").get_json() or {}
        w = next((x for x in d.get("watches") or [] if x["slug"] == slug), None)
        ok(w and w["code"] == "live" and d.get("max") == 6 and d.get("ready", {}).get("ok") and "gb_hour" in d,
           "GET /api/live: the watch is live (code live), max 6, ready, the size estimate")
        one = c.get(f"/api/live/{slug}").get_json() or {}
        ok(one.get("slug") == slug and "moments" in one, "GET /api/live/<slug>: the watch + its moments")
        ok(c.get("/api/live/..%2f..%2fyta-license.key").status_code == 404 and c.get(f"/api/live/{slug}/m/..%2fwatch.json").status_code == 404,
           "no path traversal through the live routes (404)")
        r = c.post(f"/api/live/{slug}/stop")
        ok(r.status_code == 200 and (r.get_json() or {}).get("state") in ("finishing", "ended"), "POST stop answers at once (finishing)")
        ended = wait_for(lambda: LW.wjson(slug).get("state") == "ended" or None, 60)
        gone = wait_for(lambda: not LW.is_alive(slug) or None, 30)   # (watch.json says "ended" ~70 ms before the watch's process lets
        jj = json.load(open(LW.P(slug, "job.json"), encoding="utf-8"))   # go of its run lock: a DELETE then is refused, rightly - 409)
        ok(ended and gone and jj["status"] == "waiting", "the page's Stop: the watch ended, its process is gone and the request is "
                                                         "'waiting' (reap my stream)")
        r = c.delete(f"/api/live/{slug}")
        ok(r.status_code == 409 and os.path.isdir(LW.P(slug, "rec")),
           "DELETE while its request still waits for its clips: refused on the server too (409) - rec/ stays (fetch --window cuts from it)")
        jj["status"] = "done"
        LW._wj(LW.P(slug, "job.json"), jj)
        r = c.delete(f"/api/live/{slug}")
        ok(r.status_code == 200 and not os.path.isdir(LW.P(slug, "rec")) and os.path.exists(LW.P(slug, "podcast.mp4"))
           and os.path.exists(LW.P(slug, "chat.json")), "DELETE once the request is done: the recording goes, its podcast.mp4 + chat.json stay")
    finally:
        hls.close()
        irc.close()
    # the GTA 6 card's routes
    os.environ["YTA_GTA6_TODAY"] = "2026-11-17"
    r = c.post("/api/live/start", json={"channel": "gtacard", "rights": "client", "game": "gta6"})
    ok(r.status_code == 400 and (r.get_json() or {}).get("code") == "launch", "GTA 6 before launch: the card's Start refuses GTA 6 (launch)")
    d = c.get("/api/live?ctx=gta6").get_json() or {}
    ok("memory" in d and d.get("launch", {}).get("launched") is False and d["launch"].get("date") == "2026-11-19",
       "GET /api/live?ctx=gta6: the clip memory + the launch date")
    from studio import livememory as LM
    keys = [x["key"] for x in (d.get("memory") or {}).get("ideas") or []]
    if len(keys) >= 4:
        r = c.post("/api/live/memory", json={"cap_ideas": 3})
        a = r.get_json() or {}
        ok(a.get("ok") is False and a.get("ask"), f"lowering the cap asks first ({len(a.get('ask') or [])} ideas would go)")
        r = c.post("/api/live/memory", json={"cap_ideas": 3, "confirm": True})
        ok((r.get_json() or {}).get("ok") and len(LM.summary()["ideas"]) == 3, "confirmed: the cap applies")
    k0 = (LM.summary()["ideas"] or [{}])[0].get("key")
    if k0:
        ok(c.post(f"/api/live/idea/{k0}/pin", json={"on": True}).status_code == 200 and k0 in LM.settings()["pins"], "pin an idea")
        v = c.get(f"/api/live/idea/{k0}").get_json() or {}
        cid = (v.get("clips") or [{}])[0].get("cid")
        if cid:
            rr = c.get(f"/api/live/idea/{k0}/c/{cid}.mp4", headers={"Range": "bytes=0-99"})
            ok(rr.status_code == 206 and len(rr.data) == 100, "an idea clip streams with range requests (206)")
            rr.close()
        ok(c.delete(f"/api/live/idea/{k0}").status_code == 200 and not os.path.isdir(LM.mem_d("ideas", k0)) and k0 not in LM.settings()["pins"],
           "remove an idea (its folder + its pin)")
    os.environ["YTA_GTA6_TODAY"] = "2026-11-21"


# ============================================================================================ 16. the 2026-11-17 review's fixes
_MISSING = object()


@contextlib.contextmanager
def _patched(obj, **attrs):
    """obj's attributes replaced for the block, put back after (a class: its own __dict__ entry - a staticmethod stays one)"""
    old = {}
    for k, v in attrs.items():
        old[k] = obj.__dict__.get(k, _MISSING) if isinstance(obj, type) else getattr(obj, k, _MISSING)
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


def _mj(slug):
    p = LW.P(slug, "moments_live.json")
    return open(p, encoding="utf-8").read() if os.path.exists(p) else None


def _t_runlock():
    slug = new_slug("rl")
    LW.create("runlockchan", rights="own", slug=slug)
    LW.wupd(slug, state="finishing", why="offline", pid=os.getpid(), run_started=time.time() - 900, want="on")
    LW._wj(LW.P(slug, "live", "beat.json"), {"pid": os.getpid(), "t": time.time() - 150, "state": "finishing"})
    calls = []
    lk = LW.RunLock(slug)
    held = lk.acquire(2.0)                                # (this process plays the watch's own process: it holds the run lock)
    try:
        with _patched(LW, start=lambda s, say=print: calls.append(s) or 4242):
            got = LW.resume_dead(say=lambda x: None)
            ok(held and LW.is_alive(slug) and not got and not calls and LW.wjson(slug).get("state") == "finishing",
               "the watchdog never starts a 2nd run while the watch's process holds its run lock (heartbeat 150 s old, pid alive)")
            lk.release()
            got = LW.resume_dead(say=lambda x: None)
            ok(got == [slug] and calls == [slug] and LW.wjson(slug).get("state") == "finishing",
               "its process gone (the lock free): resumed - for its hand-off only (state finishing: nothing is recorded again)")
    finally:
        lk.release()
    LW.wupd(slug, state="finishing", want="on", handoff={"done": time.time(), "audio": None, "why": "offline"}, pid=0)
    LW.finish(slug, say=lambda x: None)                   # (pid 0 again: this test's own pid never stays in a watch.json)
    w = LW.wjson(slug)
    ok(w.get("state") == "ended" and w.get("want") == "off",
       "finish() of a watch another run handed off already: the watch ends (it stayed 'finishing' for good before)")


def _t_kill():
    calls = []
    big = (999999991, 999999993)                          # (no such processes: a kill that leaked to the real os would hit nothing)
    with _patched(os, getpgid=lambda p: p if p == big[0] else 1, killpg=lambda pg, sig: calls.append(("group", pg)),
                  kill=lambda p, sig: calls.append(("pid", p))):
        LW._kill_posix(big[0])
        LW._kill_posix(big[1])
    ok(calls == [("group", big[0]), ("pid", big[1])],
       "Mac / Linux: Stop kills a stuck watch's whole process group (its ffmpeg too); a process that leads no group: that pid only")
    out = os.path.join(TMP, "tmpname", "podcast.mp4")
    os.makedirs(os.path.dirname(out), exist_ok=True)
    stale = out + f".{big[0]}_1.part.mp4"
    open(stale, "wb").close()
    tn = LC._tmp_name(out)
    ok(f".{os.getpid()}_" in os.path.basename(tn) and tn.endswith(".part.mp4") and not os.path.exists(stale),
       "the hand-off's temp file is this process's own (its pid in the name); the temp file of a run that is gone goes first")


def _t_outage():
    def run(case):
        slug = new_slug(f"out{case}")
        LW.create("outagechan", rights="own", slug=slug)
        w = LW.Watch(slug)
        base, off = 1_700_100_000.0, 2.0
        for k in range(400):
            w.writer.clock.add({"p": 1, "n": k, "o": k, "l": 1, "d": 2.0, "rt": 2.0 * k, "pdt": base + 2.0 * k, "recv": 0})
        w.writer.clock.set_part(1, 800.0)
        w.buckets.size = 10.0
        try:
            for s in range(0, 540):
                local = base + s + off
                if case == "known":                       # a drop the chat client sees at once; back after 2 min
                    if s == 180:
                        w._on_event("state", state="connecting", since=local)
                    if s == 300:
                        w._on_event("down_span", a=base + 180 + off, b=local)
                        w._on_event("state", state="ok", since=None)
                    quiet = 180 <= s < 300
                else:                                     # a dead link that still looked open: 2 silent min, then noticed
                    if s == 300:
                        w._on_event("state", state="connecting", since=base + 180 + off)
                    if s == 305:
                        w._on_event("down_span", a=base + 180 + off, b=local)
                        w._on_event("state", state="ok", since=None)
                    quiet = 180 <= s < 305
                if not quiet:
                    w.buckets.add_msg({"w": base + s + 0.1, "login": f"u{s % 7}", "msg": "x", "emote": False, "call": False},
                                      base + s + 0.1 + off)
                w._spikes(now=local + 0.5)
            return [m for m in w.moments if m["kind"] in ("chat", "call")]
        finally:
            w.chat.close()
            w.writer.close()
    a, b = run("known"), run("silent")
    ok(not a, f"a 2-min chat outage: the same steady chat after it fires NO spike (its buckets never entered the 3-min median; "
              f"{len(a)} spikes)")
    ok(not b, f"a dead link noticed after 2 silent min: its empty buckets leave the median once the span is known ({len(b)} spikes)")


def _t_after():
    slug = new_slug("adw")
    LW.create("adchan", rights="own", slug=slug, before=20, after=10)
    w = LW.Watch(slug)
    base = 1_700_200_000.0
    try:
        for k in range(60):                               # 120 s recorded, then an ad break starts (Twitch time base + 120)
            w.writer.clock.add({"p": 1, "n": k, "o": k, "l": 1, "d": 2.0, "rt": 2.0 * k, "pdt": base + 2.0 * k, "recv": 0})
        t, flag = w.writer.clock.rec_of_wall(base + 125.0)                    # (the chat exploded 5 s into the ad)
        with w.lock:
            m = w._new_moment("chat", t, base + 125.0, 6.0, [{"k": "chat", "x": 6.0, "n": 60, "base": 10.0}], ["chat x6.0"], flag)
        w.writer.ad_now = True
        w._settle()
        st1, pend1 = m["state"], m.get("pending")
        w.writer.clock.set_part(1, 120.0)
        for k in range(30):                               # the content is back after a 90-s ad (a new part: its gap is "ad")
            w.writer.clock.add({"p": 2, "n": 100 + k, "o": k, "l": 1, "d": 2.0, "rt": 2.0 * k, "pdt": base + 210.0 + 2.0 * k, "recv": 0})
        w.writer.parts = [{"p": 1, "t0": 0.0, "gap_before": [0.0, None]}, {"p": 2, "t0": 120.0, "gap_before": [90.0, "ad"]}]
        w.writer.ad_now = False
        w._settle()
        ok(flag == "after" and st1 == "waiting" and pend1 and m["state"] == "ad" and not m.get("clip"),
           f"a chat burst during an ad break: the moment WAITS while the recording has not reached it (never a clip of the seconds "
           f"before the ad), then 'during an ad break' ({st1} -> {m['state']})")
    finally:
        w.chat.close()
        w.writer.close()
    slug = new_slug("adf")
    LW.create("adfchan", rights="own", slug=slug)
    base = 1_700_300_000.0
    _fake_rec(LW.P(slug, "rec"), base, [(1, 60, None), (2, 30, (90.0, "ad"))])
    mk = lambda i, t, wall, st: {"id": f"m{i:04d}", "kind": "chat", "t": t, "a": t - 20, "b": t + 10, "wall": wall, "state": st,  # noqa: E731
                                 "score": 5.0, "why": [], "chips": []}
    LW._wj(LW.P(slug, "moments_live.json"), {"watch": slug, "moments": [mk(1, 125.0, base + 125.0, "skipped"),
                                                                       mk(2, 200.0, base + 400.0, "waiting"),
                                                                       mk(3, 49.0, base + 50.0, "skipped")]})
    LW.finish(slug, say=lambda x: None)
    got = {m["id"]: m for m in (LW._rj(LW.P(slug, "moments_live.json"), {}) or {}).get("moments") or []}
    ok(got.get("m0001", {}).get("state") == "ad" and got.get("m0002", {}).get("state") == "gap"
       and abs(float(got.get("m0003", {}).get("t") or 0) - 50.0) < 0.01,
       "the hand-off re-times every moment by its Twitch second: in an ad break -> 'ad', past the recording -> 'gap' (they kept a "
       "time pointing into other content before), inside -> its exact rec second")


def _t_tail():
    p = os.path.join(TMP, "tail_chat.jsonl")
    cl = LCH.ChatLog(p)
    for i in range(3000):
        cl.add({"w": 1000.0 + i * 0.1, "name": f"v{i % 9}", "msg": f"m{i}", "login": f"v{i % 9}", "id": f"id{i}"})
    cl.drop_id("id1500")
    tail = LCH.ChatTail(p)
    n1 = tail.update()
    got = tail.window(1150.0, 1151.0)
    r1 = tail.read_lines
    for i in range(3000, 3010):
        cl.add({"w": 1000.0 + i * 0.1, "name": "v", "msg": f"m{i}", "login": "v", "id": f"id{i}"})
    n2 = tail.update()
    late = tail.window(1300.5, 1301.0)
    cl.close()
    ok(n1 == 3001 and [m["msg"] for m in got] == [f"m{i}" for i in range(1501, 1511)] and r1 < 1200 and n2 == 10
       and [m["msg"] for m in late] == [f"m{i}" for i in range(3005, 3010)],
       f"the brain's chat reader: a window reads about its own lines ({r1} of 3,001), a tombstone drops its message, the next "
       f"update reads only the new lines ({n2})")


def _t_handoff():
    from app import podcast as PC
    slug = new_slug("hf")
    PC.new_live_request("", "hfchan", {"live_rights": "own", "stream_type": "gaming_cam"}, console=True, slug=slug)
    LW.create("hfchan", rights="own", slug=slug, request=slug)
    _fake_rec(LW.P(slug, "rec"), 1_700_400_000.0, [(1, 30, None), (2, 30, None)])
    with _env(YTA_LIVE_FREE_GB_FAKE="50"), _patched(LC, concat_all=lambda rec, out, audio_only=False: False):
        LW.finish(slug, say=lambda x: None)
    w1, j1 = LW.wjson(slug), json.load(open(LW.P(slug, "job.json"), encoding="utf-8"))

    def good(rec, out, audio_only=False):
        with open(out, "wb") as fh:
            fh.write(b"\0" * 100)
        return True
    with _env(YTA_LIVE_FREE_GB_FAKE="50"), _patched(LC, concat_all=good):
        LW.finish(slug, say=lambda x: None)
    w2, j2 = LW.wjson(slug), json.load(open(LW.P(slug, "job.json"), encoding="utf-8"))
    err1 = j1.get("error") or ""
    ok(w1.get("state") == "error" and w1.get("why") == "error:handoff" and not (w1.get("handoff") or {}).get("done")
       and j1.get("status") == "error" and "could not be joined" in err1 and "finish" in err1 and LW.verdict(slug, w1)[0] == "error",
       "a recording that could not be joined: ERROR 'could not be joined' - the hand-off stays to do (finish tries again)")
    h2 = w2.get("handoff") or {}
    ok(w2.get("state") == "ended" and h2.get("done") and h2.get("audio") == "podcast.mp4" and j2.get("status") == "waiting",
       "finish again joins it for real this time (it was a no-op before) - the request is waiting")
    s0 = new_slug("hz")
    PC.new_live_request("", "hzchan", {"live_rights": "own", "stream_type": "gaming_cam"}, console=True, slug=s0)
    LW.create("hzchan", rights="own", slug=s0, request=s0)
    LW.wupd(s0, why="offline")
    LW.finish(s0, say=lambda x: None)
    j0 = json.load(open(LW.P(s0, "job.json"), encoding="utf-8"))
    ok(LW.wjson(s0).get("state") == "ended" and j0.get("status") == "error" and "Nothing was recorded" in (j0.get("error") or "")
       and "tries again" not in (j0.get("error") or ""),
       "a watch that never saw the stream live: 'Nothing was recorded - start watching again when the streamer is live' (no retry "
       "promised that could do nothing)")


def _t_grace():
    off = os.path.join(TMP, "grace_off")
    os.makedirs(off, exist_ok=True)
    open(os.path.join(off, "gracechan.offline"), "w").close()
    rep = []
    with _env(YTA_LIVE_OFFLINE_FILE=os.path.join(off, "{login}.offline")):
        wr = S.PartWriter(os.path.join(TMP, "grace_rec"))
        r = S.Recorder("gracechan", "720p60", wr, lambda st, **k: rep.append((st, k.get("until"))), grace_s=1.0, start_grace_s=6.0)
        t = time.time()
        th = threading.Thread(target=r.run, daemon=True)
        th.start()
        th.join(25)
        took = time.time() - t
        wr.close()
    until = next((u for st, u in rep if st == "waiting" and u), 0)
    ok(r.why == "offline" and took >= 5.5 and abs(until - t - 6.0) < 1.5,
       f"a watch started before the stream waits the START grace for it ({took:.0f} s here; 60 min by default) - not the 10-min grace "
       f"of a stream that ended")
    slug = new_slug("gr")
    LW.create("grchan", rights="own", slug=slug, grace_min=10)
    w = LW.Watch(slug)
    ok(w.rec.start_grace_s == 3600.0 and w.rec.grace_s == 600.0, "the defaults: 60 min before the first second, 10 min after")
    w.chat.close()
    w.writer.close()


def _t_brain():
    import types
    from studio import detach, livebrain as LB
    slug = new_slug("tick")
    LW.create("tickchan", rights="own", slug=slug)
    w = LW.Watch(slug)
    w.rec_running = lambda: True
    w.rec.state = "recording"
    calls = []
    t = time.time()
    w.meta_at = t                                         # (no title / category read in a unit test)
    try:
        with _env(YTA_LIVE_FREE_GB_FAKE="50"), _patched(LW, _brain=lambda say=print: calls.append(1)):
            ends = [w._tick(t + dt) for dt in (0, 30, 61, 90, 125)]
    finally:
        w.chat.close()
        w.writer.close()
    ok(not any(ends) and len(calls) == 3,
       f"each watch checks the shared brain about once a minute - started again when it ended ({len(calls)} checks in 125 s)")
    fake_tr = types.ModuleType("studio.transcribe")
    fake_tr._WX, fake_tr._AL, fake_tr._LOCK = {"k": 1}, {"a": 1}, threading.RLock()
    fake_gt = types.ModuleType("studio.gate")
    fake_gt._M, fake_gt._TXT, fake_gt._LOCK = {"m": 1, "p": 1}, {"t": 1}, threading.Lock()
    saved = {n: sys.modules.get(n) for n in ("studio.transcribe", "studio.gate")}
    sys.modules.update({"studio.transcribe": fake_tr, "studio.gate": fake_gt})
    try:
        kept = LB.unload_if_low(free=2.5)
        gone = LB.unload_if_low(free=1.5)
    finally:
        for n, m in saved.items():
            if m is None:
                sys.modules.pop(n, None)
            else:
                sys.modules[n] = m
    ok(not kept and gone and not fake_tr._WX and not fake_tr._AL and not fake_gt._M and not fake_gt._TXT,
       "under 2 GB of free RAM the brain unloads WhisperX + SigLIP (light mode until there is room); above it they stay")
    spawned = []
    with contextlib.suppress(OSError):
        os.remove(LB.SPAWNF)
    with _patched(LB, running=lambda: None), \
            _patched(detach, spawn=lambda args, log, env=None, cwd=None: spawned.append(args) or types.SimpleNamespace(pid=os.getpid())):
        p1, p2 = LB.ensure(), LB.ensure()
    with contextlib.suppress(OSError):
        os.remove(LB.SPAWNF)
    ok(p1 == p2 == os.getpid() and len(spawned) == 1,
       "watches asking at once start ONE brain (a brain started less than a minute ago counts as starting)")


def _t_slug():
    import types
    import uuid as _uuid
    from app import podcast as PC
    for x in ("aaaa", "cccc", "dddd"):
        os.makedirs(LW.P(f"zzlwcoll-live-{x}", "live"), exist_ok=True)
        SLUGS.add(f"zzlwcoll-live-{x}")
    seq = iter(h + "0" * 28 for h in ("aaaa", "bbbb", "cccc", "dddd", "eeee"))
    with _patched(_uuid, uuid4=lambda: types.SimpleNamespace(hex=next(seq))):
        s1 = LW.new_slug("zzlwcoll")
        j = PC.new_live_request("", "zzlwcoll", {"live_rights": "own"}, console=True)
    SLUGS.update({s1, j["slug"]})
    ok(s1 == "zzlwcoll-live-bbbb" and j["slug"] == "zzlwcoll-live-eeee",
       f"a repeat watch of the same streamer never lands in an old folder - its job / watch / parts ({s1}, {j['slug']})")


def _t_console():
    with _env(YTA_LIVE_FREE_GB_FAKE="50"), _patched(LW, start=lambda s, say=print: 0, live_watches=lambda: []):
        slug = LW.console_start(["start", "zzlwcons", "--rights", "own"])
    SLUGS.add(slug)
    j = json.load(open(LW.P(slug, "job.json"), encoding="utf-8"))
    w = LW.Watch(slug)
    kind = w._kind()
    w.chat.close()
    w.writer.close()
    ok((j.get("options") or {}).get("stream_type") == "gaming_cam" and LW.wjson(slug).get("stream_type") == "gaming_cam" and kind == "v916",
       "a console start without --stream-type: gaming_cam like the page - the quick clips keep the whole game (blur-fill, never the "
       "centre crop that cut it off)")


def _t_sizes():
    rec = os.path.join(TMP, "mixq", "rec")
    _fake_rec(rec, 1_700_500_000.0, [(1, 30, None, "720p60"), (2, 5, (2.0, "drop"), "best"), (3, 30, (2.0, "drop"), "720p60")])
    size = {"part_00001.ts": (1280, 720), "part_00002.ts": (1920, 1080), "part_00003.ts": (1280, 720)}
    cmds = []

    def fake_run(cmd, timeout=600, low=True):
        cmds.append(list(cmd))
        if cmd[0] == "ffmpeg":
            with open(cmd[-1], "wb") as fh:
                fh.write(b"\0" * 2000)
        return subprocess.CompletedProcess(cmd, 0, "K\n", "")
    with _patched(LC, _run=fake_run, probe_wh=lambda p: size.get(os.path.basename(p))):
        okc = LC.concat_all(rec, os.path.join(TMP, "mixq", "podcast.mp4"))
        n0 = len(cmds)
        r = LC.window_file(rec, 50.0, 80.0, os.path.join(TMP, "mixq", "window.mp4"))
    full = " ".join(cmds[0]) if cmds else ""
    win = " ".join(next((c for c in cmds[n0:] if c[0] == "ffmpeg"), []))
    ok(okc and "scale=1280:720,setsar=1" in full and "-c copy" not in full,
       "a 720p -> source -> 720p reconnect: the hand-off makes ONE size (every part whose quality changed is probed)")
    ok(r and "scale=1280:720,setsar=1" in win and "-c copy" not in win,
       "fetch --window across parts of two sizes: re-encoded to one size (never a stream copy of mixed sizes)")


def _t_cutter():
    slug = new_slug("cut")
    LW.create("cutchan", rights="own", slug=slug)
    w = LW.Watch(slug)
    try:
        w.moments = [{"id": f"m{i:04d}", "kind": "chat", "t": 10.0 * i, "a": 0.0, "b": 1.0, "state": "cutting", "wall": None}
                     for i in (1, 2, 3)]
        cuts = []

        def fake_cut(m):
            cuts.append(m["id"])
            time.sleep(0.5)
            m["state"] = "cut"
        w._cut_one = fake_cut
        w.stop_ev.set()
        w.cut_until = time.time() + 0.75
        w.t_cutter()
        ok(cuts == ["m0001", "m0002"], f"stopping: quick cuts still START for CUT_TAIL_S, then none - the hand-off waits for the cutter "
                                       f"and owns moments_live.json after it ({cuts})")
        before = _mj(slug)
        w.handoff = True
        w.moments.append({"id": "m0009", "kind": "manual", "t": 1.0, "a": 0.0, "b": 2.0, "state": "cut"})
        w._save_moments()
        ok(_mj(slug) == before, "once the hand-off owns moments_live.json, a late cut never overwrites its re-timed moments")
        base = 1_700_600_000.0
        s1 = _Seg(1, base)
        w.writer.begin(s1, False)
        w.writer.data(b"x" * 10)
        w.writer.end(s1, False, True)
        w.writer.close("stop")
        late = _Seg(2, base + 2.0)
        try:
            w.writer.begin(late, False)
            w.writer.data(b"y" * 10)
            w.writer.end(late, False, True)
        except Exception:                                 # noqa: BLE001 - (the old writer raised here: that is the failure too)
            pass
        ok(len(glob.glob(LW.P(slug, "rec", "part_*"))) == 1 and len(S.read_index(LW.P(slug, "rec"))) == 1,
           "a segment streamlink hands over after the writer closed: dropped - no new part opens after the end")
    finally:
        w.chat.close()
        w.writer.close()
    s2 = new_slug("busy")
    LW.create("busychan2", rights="own", slug=s2)
    LW._wj(LW.P(s2, "moments_live.json"), {"watch": s2, "moments": [{"id": "m0001", "kind": "chat", "t": 5.0, "a": 0.0, "b": 10.0,
                                                                     "state": "skipped"}]})
    LW.wupd(s2, state="finishing")
    before = _mj(s2)
    r = LW.cut_request(s2, mid="m0001")
    ok(r == "busy" and _mj(s2) == before, "a Cut while the watch makes its stream request: 'busy' - never a 2nd writer of moments_live.json")


def _t_supervisor():
    slug = new_slug("sup")
    LW.create("supchan", rights="own", slug=slug)
    w = LW.Watch(slug)
    w.rec_running = lambda: True
    w.rec.state = "recording"
    w.meta_at = time.time()
    n = [0]
    real = LW.wjson

    def flaky(s):
        n[0] += 1
        if n[0] == 1:
            raise PermissionError(13, "held open by another program")
        return real(s)
    try:
        with _env(YTA_LIVE_FREE_GB_FAKE="50"), _patched(LW, wjson=flaky, _brain=lambda say=print: None):
            w._supervise(iters=3, pause=0)
    finally:
        w.chat.close()
        w.writer.close()
    ok(w.why is None and n[0] >= 3, "a supervisor round that failed (a file Windows held open) is printed - the watch goes on (it "
                                    "ended as 'stopped' before)")
    rec = os.path.join(TMP, "wjfail", "rec")
    wr = S.PartWriter(rec)
    seg = _Seg(1, 1_700_700_000.0)

    def refuse(p, o):
        raise PermissionError(13, "held open")
    raised = None
    with _patched(S, wj=refuse):
        try:
            wr.begin(seg, False)
            wr.data(b"z" * 50)
            wr.end(seg, False, True)
        except Exception as e:                            # noqa: BLE001
            raised = e
    wr.close()
    ok(raised is None and len(S.read_index(rec)) == 1,
       "parts.json refused for a moment (Windows): the segment is still recorded - no error reaches streamlink's writer thread")


def _t_gaps():
    from app import livewatch_api as API
    slug = new_slug("gaps")
    LW.create("gapschan", rights="own", slug=slug)
    LW._wj(LW.P(slug, "live", "beat.json"), {"pid": 0, "t": time.time(), "state": "recording", "gaps": [[12.0, 30.0, "ad"]],
                                             "chat": {}})

    def no_index(cls, d):
        raise AssertionError("rec/index.jsonl re-read by the page")
    with _patched(S.Clock, load=classmethod(no_index)):
        v = API.view(LW.wjson(slug))
    ok(v.get("gaps") == [[12.0, 30.0, "ad"]], "the page's 3-s poll takes the gaps from the heartbeat - it never re-reads rec/index.jsonl")


def _t_locks():
    from studio import livememory as LM
    pdir = os.path.join(TMP, "projects", "zzcl")
    os.makedirs(os.path.join(pdir, "live"), exist_ok=True)
    with open(os.path.join(pdir, "live", ".cut.lock"), "w") as fh:
        fh.write(str(os.getpid()))                        # (the project's own cut lock is held - by a live process)
    err = None
    try:
        with LC.cut_lock(pdir, wait=0.5):
            pass
    except Exception as e:                                # noqa: BLE001
        err = e
    ok(isinstance(err, TimeoutError) and not os.path.exists(os.path.join(TMP, "projects", ".live_cut.lock")),
       "a cut that cannot get its project's lock gives the PC-wide one back at once (it blocked every cut on the PC up to 15 min)")
    used = []

    @contextlib.contextmanager
    def fake_lock(pd, wait=120.0):
        used.append(pd)
        yield
    slug = new_slug("idl")
    LW.create("idlchan", rights="own", slug=slug)
    with _env(YTA_LIVE_FREE_GB_FAKE="50"), _patched(LC, cut_lock=fake_lock, cut=lambda *a, **k: (False, "stub")):
        filed, why = LM.file_moment(LW.wjson(slug), {"id": "i0001", "a": 0.0, "b": 5.0, "t": 2.0, "keys": []}, {},
                                    os.path.join(TMP, "idl_tmp"))
    ok(used == [LW.P(slug)] and why == "stub", "the brain's 16:9 idea clips take the PC-wide cut lock too (one cut at a time)")
    seen = {}

    class FakeP:
        def __init__(self, cmd, **kw):
            seen["kw"] = kw
            self.pid, self.returncode = 999999991, 0

        def communicate(self, timeout=None):
            return "", ""

        def kill(self):
            pass
    with _patched(LC, _NT=False, _lower=lambda pid: seen.setdefault("lowered", pid)), _patched(subprocess, Popen=FakeP):
        r = LC._run(["ffmpeg", "-version"])
    ok("preexec_fn" not in seen.get("kw", {"preexec_fn": 1}) and seen.get("lowered") == 999999991 and r.returncode == 0,
       "Mac / Linux: a cut's ffmpeg is lowered right after it started (os.setpriority) - no preexec_fn in the many-threaded watch")


def _t_clock():
    """the two GTA 6 clocks of the card (never the member's local date, gtacue.launched() >= 11-19): the TOOLS' gates
    (gtacue.gates_open(): 2026-11-17 14:45 UTC - the owner: "unlock it now that way we can catch bugs instead of waiting the next
    day") open the GTA 6 card's Start and GET /api/live?ctx=gta6's launched together with the clip memory, before the game is out;
    "out" = the release (gtacue.unlocked(): 2026-11-18 10:00 UTC) for the page's "comes out" line. A bare Flask app with the live
    blueprint only - never app.server here: its import pops _YTA_LICENSE_OK (every watch child after it runs the full licence path)
    and injects truststore into ssl (section 4's TLS check) - sections 4-13 run after this one"""
    from flask import Flask
    from app import livewatch_api as LWA
    from studio import gtacue as GC
    fa = Flask("lw_clock_test")
    fa.register_blueprint(LWA.bp)
    c = fa.test_client()
    U, GT = GC.unlock_ts(), GC.GATES_TS
    body = {"channel": "zzclockchan", "rights": "client", "game": "gta6"}
    full = [{"want": "on", "state": "live"}] * LW.MAX_WATCHES    # (after the launch rule the watch cap answers: 409, nothing starts)

    def at(t, day):
        with _env(YTA_GTA6_NOW=str(t), YTA_GTA6_TODAY=day), _patched(S, ready=lambda site="twitch": (True, None)), \
                _patched(LW, live_watches=lambda: list(full)):
            r = c.post("/api/live/start", json=body)
            d = c.get("/api/live?ctx=gta6").get_json() or {}
            return GC.launched(), r.status_code, (r.get_json() or {}).get("code"), d.get("launch")
    closed, opened, post = at(GT - 2.75 * 3600, "2026-11-17"), at(GT + 900, "2026-11-17"), at(U + 2 * 3600, "2026-11-18")
    ok(time.gmtime(U)[:5] == (2026, 11, 18, 10, 0) and time.gmtime(GT)[:5] == (2026, 11, 17, 14, 45),
       f"the two clocks: gtacue.unlock_ts() = 2026-11-18 10:00 UTC, gtacue.GATES_TS = 2026-11-17 14:45 UTC ({time.gmtime(U)[:5]}, "
       f"{time.gmtime(GT)[:5]})")
    ok(closed == (False, 400, "launch", {"launched": False, "out": False, "date": "2026-11-19"}),
       f"11-17 12:00 UTC (before the gates): the card's Start refuses GTA 6 (launch), GET /api/live?ctx=gta6 says closed - as before "
       f"({closed})")
    ok(opened == (False, 409, "max_watches", {"launched": True, "out": False, "date": "2026-11-19"}),
       f"11-17 15:00 UTC (the gates open, the game not out): Start takes GTA 6 (past the launch rule to the watch cap - nothing "
       f"started), GET /api/live?ctx=gta6 says launched (the card's launch state) and not out (the 'comes out' line) ({opened})")
    ok(post == (False, 409, "max_watches", {"launched": True, "out": True, "date": "2026-11-19"}),
       f"11-18 12:00 UTC = 04:00 for a member in UTC-8 (their local date: launched() still False): Start takes GTA 6 and GET "
       f"/api/live?ctx=gta6 says launched + out ({post})")
    ok("app.server" not in sys.modules and os.environ.get("_YTA_LICENSE_OK") == "1",
       "the clock check left app.server unimported (the watch children of sections 4-13 inherit the licence pass, ssl stays plain)")


def s16_review():
    section("16. the 2026-11-17 review's fixes (in this process: no network, no recording)")
    mine = set(SLUGS)
    for name, fn in (("the run lock + the watchdog", _t_runlock), ("Stop's kill + temp names", _t_kill), ("a chat outage", _t_outage),
                     ("an ad under a moment", _t_after), ("the brain's chat reads", _t_tail), ("a failed hand-off", _t_handoff),
                     ("the start grace", _t_grace), ("the brain check + unload", _t_brain), ("slug collisions", _t_slug),
                     ("the console's stream type", _t_console), ("mixed sizes", _t_sizes), ("the cutter at stop", _t_cutter),
                     ("a failed supervisor round", _t_supervisor), ("the page's gaps", _t_gaps), ("the cut locks", _t_locks),
                     ("the one launch clock", _t_clock)):
        try:
            fn()
        except Exception:                                 # noqa: BLE001
            traceback.print_exc()
            ok(False, f"{name}: the check itself crashed")
    for s in SLUGS - mine:                                # (these watches end: never live watches for the sections after)
        if os.path.isfile(LW.P(s, "live", "watch.json")):
            LW.wupd(s, want="off", state="ended")


# ============================================================================================ 17. the ec0fb47 verifier's findings
def _t_quality(media):
    """F1: a LIVE channel that does not offer the chosen quality (no transcodes: only its source) is recorded - never 'offline'"""
    import io
    src = ["audio_only", "chunked", "worst", "best"]      # (streamlink 8.6.3's names for a channel WITHOUT transcodes: its source is
    picks = {q: S.pick(src, q) for q in S.QUALITY}        #  "chunked" - Twitch.stream_weight makes it best = worst - + audio_only)
    ok(all(v == "best" for v in picks.values()),
       f"a channel without transcodes: every quality takes streamlink's own best = the source - never None, never audio_only ({picks})")
    ok(S.pick(["audio_only", "worst", "best"], "720p60") is None and S.pick(["1440p60", "chunked", "worst", "best"], "720p60") == "best"
       and S.pick(["720p60", "360p30", "160p30", "audio_only", "best", "worst"], "480p") == "360p30",
       "no video at all: nothing (never audio_only for video); only sizes above 1080p60: streamlink's best; 480p missing: the closest "
       "lower quality (360p30, never 160p30)")
    tr = ["audio_only", "chunked", "720p60", "480p30", "worst", "best"]
    ok(S.pick(tr, "1080p60", {"chunked": "1080p60"}) == "chunked" and S.pick(tr, "best", {"chunked": "1080p60"}) == "chunked"
       and S.pick(tr, "720p60", {"chunked": "1080p60"}) == "720p60" and S.pick(tr, "best", {"chunked": "1440p60"}) == "720p60"
       and S.pick(tr, "1080p60") == "720p60",
       "the source counts at its own size (its name 'chunked' has none): 1080p60 / best take a 1080p60 source - it was skipped for "
       "720p60; a 1440p source is still never 'best'")
    dual = ["audio_only", "chunked", "720p60", "480p30", "1080p60_portrait", "854p30_portrait", "worst", "best"]
    ok(S.pick(dual, "1080p60", {"chunked": "1080p60", "1080p60_portrait": "1080p60", "854p30_portrait": "854p30"}) == "chunked"
       and S.pick(["chunked", "854p30_portrait", "480p30", "best", "worst"], "best", {"chunked": "720p60", "854p30_portrait": "854p30"})
       == "chunked" and S.pick(["chunked", "640p30_portrait", "best", "worst"], "480p", {"chunked": "1080p60", "640p30_portrait": "640p30"})
       == "chunked",
       "a portrait variant (Twitch's dual format '..._portrait', kept out of streamlink's best / worst) is never recorded for the watch")
    import types
    pl = lambda nm, px: types.SimpleNamespace(uri="u", is_iframe=False, get_name=lambda: nm, get_name_pixels=lambda with_framerate=None: px)  # noqa: E731
    st = types.SimpleNamespace(args={"url": "u"}, multivariant=types.SimpleNamespace(playlists=[pl("chunked", "1080p60"), pl("720p60", "720p60")]))
    ok(S._px(st, "720p60") == "720p60" and S._px(st, "chunked") == "1080p60" and S._px(types.SimpleNamespace(args={}), "x") is None,
       "a variant's own size: its playlist by URL - of two with one URL, the one named like the variant (never another's size)")
    hls = F.FakeHLS()
    try:
        t0 = time.time() - 4
        hls.add("srconly", F.Channel(media, t0=t0, base=t0 - 3600, variants=[("chunked", 640, 360, 30), ("audio_only", None, None, None)]))
        hls.add("srcfull", F.Channel(media, t0=t0, base=t0 - 3600, variants=[("chunked", 1920, 1080, 60), ("720p60", 1280, 720, 60),
                                                                              ("audio_only", None, None, None)]))

        real_session = S.session

        def usher_session():                              # the REAL Twitch plugin (its variant names, best / worst, check_streams);
            sess = real_session()                         # only the access token + usher URL are the fake's - on this session's own
            cls = sess.plugins.match_url(S.channel_url("srconly"))[1]     # copy (streamlink loads the plugin module per session)
            cls._get_streams = lambda self: self._get_hls_streams(hls.master_url(self.channel), [])
            cls._get_metadata = lambda self: None         # (no GQL: the title / category come from nowhere)
            return sess
        with _env(YTA_LIVE_HLS_URL=None), _patched(S, session=usher_session):
            try:
                got = S.resolve(S.session(), "srconly", "720p60")
            except S.Offline:
                got = "offline"
            how = got[3] if isinstance(got, tuple) and len(got) == 4 else {}
            ok(isinstance(got, tuple) and got[1] == "chunked" and how.get("px") == "360p30" and "720p60" in (how.get("note") or ""),
               f"resolve(): a live channel offering only its source records the source ('chunked' = 360p30) and says 720p60 is not "
               f"offered - it was 'offline' ({got if isinstance(got, str) else got[1:]})")
            full = {q: S.resolve(S.session(), "srcfull", q) for q in ("1080p60", "720p60")}
            ok([(v[1], v[3]["px"], v[3]["note"]) for v in full.values()] == [("chunked", "1080p60", None), ("720p60", "720p60", None)],
               f"resolve() on a channel with transcodes: 1080p60 = its 1080p60 source (named 'chunked'), 720p60 = 720p60 - no note "
               f"({[(v[1], v[3]) for v in full.values()]})")
            slug = new_slug("srcq")
            LW.create("srconly", rights="own", slug=slug, quality="720p60", grace_min=0.05, start_grace_min=0.05)
            w = LW.Watch(slug)
            buf = io.StringIO()
            th = threading.Thread(target=w.rec.run, daemon=True)
            try:
                with contextlib.redirect_stdout(buf):
                    th.start()
                    wait_for(lambda: w.writer.segs_n >= 3 or w.rec.state == "ended" or None, 25)
                    w.rec.stop()
                    th.join(20)
            finally:
                w.writer.close()
                w.chat.close()
        wj = LW.wjson(slug)
        log = buf.getvalue()
        ok(w.writer.segs_n >= 3 and w.rec.why != "offline" and wj.get("q_got") == "chunked" and wj.get("q_px") == "360p30"
           and "720p60" in (wj.get("q_note") or "") and "[live] recording chunked = 360p30" in log,
           f"the watch records it ({w.writer.segs_n} segments; it ended 'offline' - Nothing was recorded) and live.log says which "
           f"quality it took ({[x for x in log.splitlines() if 'recording' in x][:1]})")
        lk = LW.RunLock(slug)
        held = lk.acquire(2.0)                            # (this process plays the watch's process: verdict live)
        try:
            w._beat()
            rl = next((x for x in LW.status_lines(slug) if x.startswith("RECORDING")), "")
        finally:
            lk.release()
        ok(held and "chunked = 360p30" in rl and "offers no 720p60" in rl, f"status says which quality it took and why ({rl!r})")
    finally:
        hls.close()


def _t_stop_chat():
    """F2 + F3: Stop never makes a 'loud' moment of its own from the last part (the chat was up - the stop itself closed it);
    the status of an ended watch says its chat ended with it (+ the chat.json count), never 'the chat could not be read'"""
    import numpy as np
    db = np.full(600, -40.0)
    db[300:316] = -18.0                                   # (the last part: 1.6 loud seconds, +22 dB, 30 s in - no moment near)

    def stop_with(chat_up):
        slug = new_slug("stl" + ("u" if chat_up else "d"))
        LW.create("stoploud", rights="own", slug=slug)
        w = LW.Watch(slug)
        now = time.time()
        if chat_up:                                       # the chat was read until the stop
            w._on_event("state", state="ok", tls=False, since=None)
            for i in range(5):
                w._on_msg({"w": now - 6 + i, "name": "v", "msg": "nice", "login": f"v{i}", "id": f"x{i}", "emote": False,
                           "call": False}, now - 6 + i)
        else:                                             # the chat could not be read at all: the sound decides (the design)
            w._on_event("state", state="down", tls=None, since=now - 300)

        def irc_stop():                                   # the chat thread once the watch stops it: its last word is "down" - then
            w._on_event("state", state="down", tls=False, since=time.time())   # the last part closes and goes to the probe
            w.probe_q.put({"p": 1, "file": "part_00001.ts", "ext": 60.0})
        w.irc.stop = irc_stop
        with _patched(LC, probe_dur=lambda p, expect=None: None, part_db=lambda p: db), \
                _patched(LW, finish=lambda s, why=None, say=print: None):
            w._start_thread("probe", w.t_probe)
            w._stop_all()
        return slug, [m for m in w.moments if m["kind"] == "loud"]
    su, lu = stop_with(True)
    sd, ld = stop_with(False)
    ok(not lu and ld, f"Stop: the last part's loud second is no moment of its own while the chat was up (the stop closed the chat - "
                      f"it was a skipped 'loud' moment); with the chat really down the sound still makes one ({len(lu)}, {len(ld)})")
    b = LW.beat(su)
    LW.wupd(su, state="ended", want="off", why="stopped", handoff={"done": time.time(), "chat_n": 4, "why": "stopped", "rec_s": 0.0})
    cl = next((x for x in LW.status_lines(su) if x.startswith("CHAT:")), "")
    ok((b.get("chat") or {}).get("state") == "ended" and cl.startswith("CHAT: ended with the watch") and "4 messages" in cl
       and "could not be read" not in cl,
       f"an ended watch: its chat ended with the watch (the heartbeat says 'ended', the status the chat.json count) - it said 'down ... "
       f"the chat could not be read' ({cl!r})")


def _t_resume_count():
    """F3: a resumed watch counts its chat on from what chat_live.jsonl holds"""
    slug = new_slug("rsc")
    LW.create("resumecount", rights="own", slug=slug)
    cl = LCH.ChatLog(LW.P(slug, "chat_live.jsonl"))
    for i in range(7):
        cl.add({"w": 1_700_800_000.0 + i, "name": "v", "msg": f"m{i}", "login": "v", "id": f"r{i}"})
    cl.drop_id("r2")                                      # (a tombstone is no message)
    cl.close()
    w = LW.Watch(slug)                                    # (the resumed run)
    try:
        n0 = w.chat_st["n"]
        w._on_msg({"w": time.time(), "name": "v", "msg": "back", "login": "v", "id": "r8", "emote": False, "call": False}, time.time())
        b = w._beat()
    finally:
        w.chat.close()
        w.writer.close()
    ok(n0 == 7 and (b.get("chat") or {}).get("n") == 8, f"a resume keeps counting the chat from the stored total (7 stored + 1 = "
                                                       f"{(b.get('chat') or {}).get('n')}; it restarted at 0)")


def _t_tls_status():
    """F4: the chat on plain because TLS is blocked on this PC - the heartbeat + status say so"""
    slug = new_slug("tlsb")
    LW.create("tlsblocked", rights="own", slug=slug)
    LW.wupd(slug, state="recording")
    w = LW.Watch(slug)
    lk = LW.RunLock(slug)
    held = lk.acquire(2.0)
    try:
        w._on_event("state", state="ok", tls=False, since=None, tls_blocked=True)
        b = w._beat("recording")
        cl = next((x for x in LW.status_lines(slug) if x.startswith("CHAT:")), "")
    finally:
        lk.release()
        w.chat.close()
        w.writer.close()
    ok(held and (b.get("chat") or {}).get("tls_blocked") is True and cl.startswith("CHAT: ok (plain - TLS blocked on this PC)"),
       f"status: 'CHAT: ok (plain - TLS blocked on this PC)' ({cl!r})")


def _t_tls_drop():
    """F4: TLS refused on this PC (a certificate the client does not trust - an antivirus re-signing it): plain in the same attempt,
    and after a drop plain FIRST - one short backoff, never the TLS tries again (the chat was away 27 s after a drop)"""
    irc = F.FakeIRC(TMP, tls_untrusted=True)
    try:
        tries, ev, got = [], [], []
        stop = threading.Event()
        with _env(YTA_LIVE_IRC=irc.seam(), YTA_LIVE_IRC_CA=irc.ca):
            cl = LCH.IrcClient("tlsdrop", lambda m, a: got.append(a), lambda k, **x: ev.append((time.time(), k, x)), stop)
        real = cl._connect

        def spy(use_tls):
            tries.append([time.time(), use_tls, None])
            try:
                return real(use_tls)
            finally:
                tries[-1][2] = time.time()
        cl._connect = spy
        th = threading.Thread(target=cl.run, daemon=True)
        th.start()
        up = wait_for(lambda: cl.state == "ok" or None, 15)
        n_up = len(tries)
        t1 = time.time()
        irc.add("tlsdrop", t1, t1, [(0.5, "msg", {"user": "a", "text": "one"}), (1.5, "drop", {})]
                + [(2.0 + 0.5 * i, "msg", {"user": "b", "text": f"after {i}"}) for i in range(10)])
        back = wait_for(lambda: len([c for c in irc.conns if c.got]) >= 2 and cl.state == "ok" or None, 12)
        stop.set()
        cl.stop()
        th.join(10)
    finally:
        irc.close()
    conns = [c for c in irc.conns if c.got]
    first = [u for _, u, _ in tries[:n_up]]
    later = [u for t, u, _ in tries[n_up:]]
    at_once = len(tries) >= 2 and tries[1][0] - (tries[0][2] or tries[1][0]) < 0.5
    gap = (conns[1].t_open - (conns[0].t_close or conns[1].t_open)) if len(conns) >= 2 else None
    st = next((x for _, k, x in reversed(ev) if k == "state" and x.get("state") == "ok"), {})
    ok(up and first == [True, False] and at_once and conns and not conns[0].tls,
       f"TLS refused: plain 6667 in the same attempt, no backoff between them (tries {first}; it backed off and tried TLS twice)")
    ok(back and later == [False] and gap is not None and gap < 2.0 and getattr(cl, "tls_blocked", None) and st.get("tls_blocked") is True,
       f"after a drop: plain first - back after one short backoff ({gap if gap is None else round(gap, 2)} s; tries {later}) - and the "
       f"chat says TLS is blocked on this PC")


def s17(media):
    section("17. the ec0fb47 verifier's findings (a channel without the chosen quality, Stop's last part, the chat count + its end, "
            "TLS blocked)")
    mine = set(SLUGS)
    for name, fn in (("F1 a channel without the chosen quality", lambda: _t_quality(media)), ("F2 + F3 Stop and the chat", _t_stop_chat),
                     ("F3 the chat count after a resume", _t_resume_count), ("F4 TLS blocked: status", _t_tls_status),
                     ("F4 TLS blocked: a drop", _t_tls_drop)):
        try:
            fn()
        except Exception:                                 # noqa: BLE001
            traceback.print_exc()
            ok(False, f"{name}: the check itself crashed")
    for s in SLUGS - mine:                                # (these watches end: never live watches for anything after)
        if os.path.isfile(LW.P(s, "live", "watch.json")):
            LW.wupd(s, want="off", state="ended")


# ============================================================================================ 18. the 2026-11-17 live test's findings
OFFSET = 42112                                            # (s) Twitch's own stream clock in the live test: its fMP4 parts started there
OFFS = {}


def _rec_media(rec, media, fmp4, base, n, part_len=4.0):
    """a recording on disk made the way the recorder makes one - a PartWriter fed whole HLS segments (and the fMP4 init) of a real
    media: parts.json (EXTINF lengths, not probed yet), index.jsonl, the part files"""
    wr = S.PartWriter(rec, part_len=part_len)
    wr.new_session("720p60")
    if fmp4:
        mp = _Seg(999, base - 1.0)
        wr.begin(mp, True)
        wr.data(open(os.path.join(media, "init.mp4"), "rb").read())
        wr.end(mp, True, True)
    ext = "m4s" if fmp4 else "ts"
    for k in range(n):
        seg = _Seg(1000 + k, base + k, d=1.0)
        wr.begin(seg, False)
        wr.data(open(os.path.join(media, f"seg_{k:03d}.{ext}"), "rb").read())
        wr.end(seg, False, True)
    wr.close("stop")


def _t_offset_handoff(fmp4):
    """A: a Twitch fMP4 / CMAF stream keeps the stream's own clock (its parts start at 42112 s): ffprobe's "duration" of such a part
    is its END time - a 15:32 recording became 638,913 s (the sound only, chat.json and the moments on another clock)"""
    from app import podcast as PC
    tag, kind = ("m4", "fMP4") if fmp4 else ("ts", "TS")
    media = F.make_media(os.path.join(TMP, f"off_{tag}"), fmp4=fmp4, n=12, ts_offset=OFFSET, ads=False)
    slug = new_slug(f"off{tag}")
    PC.new_live_request("", f"off{tag}chan", {"live_rights": "own", "stream_type": "gaming_cam"}, console=True, slug=slug)
    LW.create(f"off{tag}chan", rights="own", slug=slug, request=slug)
    base = 1_700_900_000.0
    rec = LW.P(slug, "rec")
    _rec_media(rec, media, fmp4, base, 12)
    parts0 = json.load(open(os.path.join(rec, "parts.json"), encoding="utf-8"))["parts"]
    ext_total = sum(float(e["ext"]) for e in parts0)
    first = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=start_time", "-of", "csv=p=0",
                            os.path.join(rec, parts0[0]["file"])], capture_output=True, text=True,
                           creationflags=0x08000000 if os.name == "nt" else 0).stdout.strip()
    probed = [LC.probe_dur(os.path.join(rec, e["file"])) for e in parts0]
    ok(len(parts0) == 3 and float(first or 0) > OFFSET - 1 and all(d and abs(d - float(e["ext"])) < 0.15 for d, e in zip(probed, parts0)),
       f"{kind} on Twitch's own clock (the first part starts at {first} s): ffprobe's reading of each part = its LENGTH "
       f"({[round(d or 0, 2) for d in probed]} vs {[e['ext'] for e in parts0]} s) - it was the end time on that clock")
    w = LW.Watch(slug)                                    # (the watch's probe thread on the parts it closed - the last one is left to
    try:                                                  #  the hand-off's own probe)
        for e in parts0[:-1]:
            w.probe_q.put(dict(e, chat_up=True))
        w.stop_ev.set()
        w.t_probe()
        lp = [dict(e) for e in w.writer.parts]
    finally:
        w.chat.close()
        w.writer.close()
    ok(all(e.get("probed") and abs(float(e["dur"]) - float(e["ext"])) < 0.15 for e in lp[:-1]),
       f"{kind}: the watch's probe thread takes each closed part's measured length while it records ({[e.get('dur') for e in lp]}) - "
       f"it threw the end time away before and the hand-off then took it")
    cl = LCH.ChatLog(LW.P(slug, "chat_live.jsonl"))
    walls = [base + 0.25 + 0.5 * i for i in range(23)]    # (a message every 0.5 s of the recording)
    for i, wv in enumerate(walls):
        cl.add({"w": wv, "name": f"v{i % 5}", "msg": f"m{i}", "login": f"v{i % 5}", "id": f"o{i}"})
    cl.close()
    live = S.Clock.load(rec)
    t_cut, t_sk = live.rec_of_wall(base + 6.0)[0], live.rec_of_wall(base + 10.5)[0]
    mk = lambda i, t, wall, st, a, b: {"id": f"m{i:04d}", "kind": "chat", "t": t, "a": t - a, "b": t + b, "wall": wall, "state": st,  # noqa: E731
                                       "auto": st == "cut", "clip": f"live_clips/m{i:04d}.mp4" if st == "cut" else None, "score": 5.0,
                                       "why": [], "chips": []}
    LW._wj(LW.P(slug, "moments_live.json"), {"watch": slug, "moments": [mk(1, t_cut, base + 6.0, "cut", 5.0, 3.0),
                                                                       mk(2, t_sk, base + 10.5, "skipped", 5.0, 1.0)]})
    with _env(YTA_LIVE_FREE_GB_FAKE="50"):
        LW.finish(slug, say=lambda x: None)
    wj, j = LW.wjson(slug), json.load(open(LW.P(slug, "job.json"), encoding="utf-8"))
    h, src = wj.get("handoff") or {}, j.get("source") or {}
    fin = S.Clock.load(rec)
    ln = fin.length()
    parts = json.load(open(os.path.join(rec, "parts.json"), encoding="utf-8"))["parts"]
    ok(abs(ln - ext_total) < 0.3 and abs(float(h.get("rec_s") or 0) - ext_total) < 0.3
       and all(abs(float(e["dur"]) - float(e["ext"])) < 0.15 for e in parts),
       f"{kind}: the hand-off's clock = the recorded length ({h.get('rec_s')} s for {ext_total:.0f} s of segments)")
    d = LC.probe_dur(LW.P(slug, "podcast.mp4")) if os.path.exists(LW.P(slug, "podcast.mp4")) else None
    ok(j.get("audio") == "podcast.mp4" and not src.get("audio_only") and d and abs(d - ln) <= 0.2,
       f"{kind}: the join = the recorded length within 0.2 s ({d} vs {ln:.2f} s) - podcast.mp4, never the sound only (the "
       f">90-min rule did not fire; it was {j.get('audio')})")
    ok(abs(float(src.get("duration") or 0) - ext_total) < 0.35 and j.get("status") == "waiting",
       f"{kind}: the request's source.duration = the recording ({src.get('duration')} s), status waiting")
    msgs = json.load(open(LW.P(slug, "chat.json"), encoding="utf-8"))["messages"]
    off = [m for m in msgs if not (0 <= m["t"] <= ln) or abs(m["t"] - (walls[int(m["msg"][1:])] - base)) > 0.3]
    ok(len(msgs) == 23 and not off, f"{kind}: chat.json - every message inside the recording, on its own second "
                                    f"({len(msgs)} messages, {len(off)} off: {[(m['msg'], m['t']) for m in off[:3]]})")
    ms = {m["id"]: m for m in json.load(open(LW.P(slug, "moments_live.json"), encoding="utf-8"))["moments"]}
    bad = [i for i, m in ms.items() if abs(float(m["t"]) - (fin.rec_of_wall(m["wall"])[0] or -1)) > 0.01 or not 0 <= m["a"] < m["b"] <= ln + 1]
    ok(not bad and ms.get("m0001", {}).get("state") == "cut" and ms["m0001"].get("clip"),
       f"{kind}: every moment - the cut one too - on the hand-off's clock (= chat.json / podcast.mp4 seconds; off: {bad})")
    if fmp4:
        OFFS.update(slug=slug, ext_total=ext_total)


def _old_handoff(slug):
    """the hand-off of this fMP4 recording as the code before fix A made it: every part's stored length = ffprobe's format duration
    (its END time on Twitch's clock), the sound only (the >90-min rule), the request on that clock -> the stored sum"""
    rec = LW.P(slug, "rec")
    pj = json.load(open(os.path.join(rec, "parts.json"), encoding="utf-8"))
    acc = 0.0
    for e in pj["parts"]:                                 # (the old probe's numbers: ffprobe's format duration)
        r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", os.path.join(rec, e["file"])],
                           capture_output=True, text=True, creationflags=0x08000000 if os.name == "nt" else 0)
        e.update(dur=round(float(r.stdout.strip()), 3), probed=True, t0=round(acc, 3))
        acc += e["dur"]
    LW._wj(os.path.join(rec, "parts.json"), pj)
    LW.wupd(slug, handoff=dict(LW.wjson(slug).get("handoff") or {}, rec_s=round(acc, 2), audio="stream_audio.m4a"))
    jp = LW.P(slug, "job.json")
    j = json.load(open(jp, encoding="utf-8"))
    j["audio"] = "stream_audio.m4a"
    j["source"].update(duration=round(acc, 1), audio_only=True)
    LW._wj(jp, j)
    with contextlib.suppress(OSError):
        os.remove(LW.P(slug, "podcast.mp4"))
    return acc


def _t_offset_repair():
    """A, a watch the old code handed off: its stored part lengths are end times on Twitch's clock - `finish` makes the hand-off again"""
    slug, ext_total = OFFS.get("slug"), OFFS.get("ext_total")
    if not slug:
        ok(False, "A: the fMP4 hand-off of this section is there")
        return
    acc = _old_handoff(slug)
    jp = LW.P(slug, "job.json")
    msgs = []
    with _env(YTA_LIVE_FREE_GB_FAKE="50"):
        LW.finish(slug, say=msgs.append)
    h, j2 = LW.wjson(slug).get("handoff") or {}, json.load(open(jp, encoding="utf-8"))
    d = LC.probe_dur(LW.P(slug, "podcast.mp4")) if os.path.exists(LW.P(slug, "podcast.mp4")) else None
    ok(acc > OFFSET and abs(float(h.get("rec_s") or 0) - ext_total) < 0.3 and j2.get("audio") == "podcast.mp4"
       and abs(float((j2.get("source") or {}).get("duration") or 0) - ext_total) < 0.35 and d and abs(d - ext_total) < 0.35,
       f"`finish` on a watch the old code handed off ({acc:.0f} s stored for {ext_total:.0f} s): made again - {h.get('rec_s')} s, "
       f"{j2.get('audio')} ({msgs[:1]})")


def _t_redo_window():
    """A made again, the review of the fixes (finding 3): a hand-off the old code made, then `app.podcast fetch <slug> --window a-b`
    (podcast.mp4 + window.json cut on the impossible clock, its analysis made from it), then `finish`: the redo joined the whole
    recording over that podcast.mp4 and left window.json (streamclips shifted chat.json by a stale vod_a against a full-length
    file) and the stale stream_audio.m4a (on the 638,913-s clock) next to it"""
    from app import podcast as PC
    slug, ext_total = OFFS.get("slug"), OFFS.get("ext_total")
    if not slug:
        ok(False, "A: the fMP4 hand-off of this section is there")
        return
    _old_handoff(slug)
    with open(LW.P(slug, "stream_audio.m4a"), "wb") as fh:   # (the old hand-off's sound: on the impossible clock)
        fh.write(b"\0" * 4096)
    cut = PC.live_window(slug, (1.0, 2.5))               # (a window in part 1: the same seconds on both clocks - it cuts)
    for f in ("moments.json", "words.json"):              # (streamhooks / ingest on that window)
        LW._wj(LW.P(slug, f), {"made from": "the window cut on the impossible clock"})
    w0 = LW._rj(LW.P(slug, "window.json"), {}) or {}
    st0 = (json.load(open(LW.P(slug, "job.json"), encoding="utf-8")).get("stages") or {}).get("clips") or {}
    ok(cut and w0.get("vod_a") is not None and st0.get("status") == "done",
       f"the old hand-off + a window cut from it: podcast.mp4 + window.json ({w0.get('vod_a')}), the request's step '{st0.get('detail')}'")
    msgs = []
    with _env(YTA_LIVE_FREE_GB_FAKE="50"), _patched(LC, concat_all=lambda *a, **k: False):
        LW.finish(slug, say=msgs.append)                  # (the redo's join fails once - a full disk, a file held open)
    h1 = LW.wjson(slug).get("handoff") or {}
    kept = all(os.path.exists(LW.P(slug, f)) for f in ("window.json", "moments.json", "podcast.mp4", "stream_audio.m4a"))
    ok(h1.get("redo") and not h1.get("done") and LW.wjson(slug).get("why") == "error:handoff" and kept,
       f"a redo whose join failed: nothing set aside yet, the hand-off stays to do - as a redo ({h1.get('redo')}, kept {kept})")
    with _env(YTA_LIVE_FREE_GB_FAKE="50"):
        LW.finish(slug, say=msgs.append)                  # (finish again: the join works now)
    j = json.load(open(LW.P(slug, "job.json"), encoding="utf-8"))
    there = {f: os.path.exists(LW.P(slug, f)) for f in ("window.json", "window.json.prev", "moments.json", "moments.json.prev",
                                                         "words.json", "words.json.prev", "stream_audio.m4a")}
    ok(there == {"window.json": False, "window.json.prev": True, "moments.json": False, "moments.json.prev": True, "words.json": False,
                 "words.json.prev": True, "stream_audio.m4a": False},
       f"`finish` makes it again and sets aside what the impossible clock made: window.json + the window's analysis -> *.prev, the "
       f"stale stream_audio.m4a deleted ({there}; {msgs[-2:]})")
    d = LC.probe_dur(LW.P(slug, "podcast.mp4")) if os.path.exists(LW.P(slug, "podcast.mp4")) else None
    clips = (j.get("stages") or {}).get("clips") or {}
    ok(j.get("audio") == "podcast.mp4" and not (j.get("source") or {}).get("audio_only") and d and abs(d - ext_total) < 0.35
       and clips.get("status") == "pending" and not clips.get("detail"),
       f"...podcast.mp4 = the whole recording again ({d} s for {ext_total:.0f} s), the request's window step back to to-do "
       f"({clips.get('status')}: {clips.get('detail')!r})")


def _t_ref_len():
    """A made again, the review of the fixes (finding 3): ONE reference length - the hand-off judged a part's reading against
    parts.json's EXTINF sum but fell back to rec/index.jsonl's, and bad_lengths judged against parts.json's: two sums 5 s or more
    apart made every `finish` join the recording again"""
    media = os.path.join(TMP, "off_ts")
    if not os.path.isfile(os.path.join(media, "seg_011.ts")):
        F.make_media(media, fmp4=False, n=12, ts_offset=OFFSET, ads=False)
    slug = new_slug("reflen")
    LW.create("reflenchan", rights="own", slug=slug)
    rec = LW.P(slug, "rec")
    _rec_media(rec, media, False, 1_700_970_000.0, 12, part_len=8.0)   # (two parts: 8 + 4 s)
    pp = os.path.join(rec, "parts.json")
    pj = json.load(open(pp, encoding="utf-8"))
    lens = {}
    for s in S.read_index(rec):
        lens[s["p"]] = lens.get(s["p"], 0.0) + float(s["d"])
    p1 = pj["parts"][0]
    p1.update(ext=round(float(p1["ext"]) + 6.0, 3), probed=False)       # (its stored EXTINF sum 6 s off the index's)
    LW._wj(pp, pj)
    m1, m2 = [], []
    LW.finish(slug, say=m1.append)
    bad = LW.bad_lengths(slug)
    LW.finish(slug, say=m2.append)
    pj2 = json.load(open(pp, encoding="utf-8"))
    d1 = float(pj2["parts"][0]["dur"])
    ok(not bad and not any("made again" in x for x in m2) and abs(d1 - lens[p1["p"]]) < 0.15,
       f"the hand-off's reading, its fallback and bad_lengths share one reference: a second `finish` does nothing (bad {bad}, "
       f"{m2[:1]}); the part keeps its measured length ({d1} s, the index {lens[p1['p']]:.2f} s)")


def _t_offset_resume():
    """A, the review of the fixes (finding 5 - section 9's crash test is TS only): a detached watch on an fMP4 stream on Twitch's own
    clock is killed, resumed and stopped - the next run closes the crashed part with its EXTINF length (probed: False), its probe
    thread measures it (duration - start_time), and the hand-off joins exactly the segments recorded"""
    m4 = os.path.join(TMP, "off_live_m4")
    if not os.path.isfile(os.path.join(m4, "init.mp4")):
        F.make_media(m4, fmp4=True, n=80, ts_offset=OFFSET, ads=False)
    hls, irc = F.FakeHLS(), F.FakeIRC(TMP)
    slug = new_slug("offres")
    pj0, crash_first = {}, None
    try:
        t0 = time.time() - 3
        ch = hls.add("offres", F.Channel(m4, t0=t0, base=t0 - 86400, fmp4=True))
        irc.add("offres", t0, ch.base, [(s + 0.5, "msg", {"user": "v", "text": f"m{s}"}) for s in range(2, 75)])
        def open_part():                                  # (a closed part + an open one with >= 2 segments: the kill cuts that one)
            pj_ = LW._rj(LW.P(slug, "rec", "parts.json"), {}) or {}
            op = (pj_.get("open") or {}).get("p")
            return (pj_.get("parts") and op and len([s for s in S.read_index(LW.P(slug, "rec")) if s["p"] == op]) >= 2) or None
        with _env(YTA_LIVE_HLS_URL=hls.url(), YTA_LIVE_IRC=irc.seam(), YTA_LIVE_IRC_CA=irc.ca):
            pid = start_watch(slug, "offres", request=True, max_h=1)
            wait_for(open_part, 60)
            LW._kill_tree(pid)
            wait_for(lambda: not alive(pid) or None, 15)
            wait_for(lambda: not LW.is_alive(slug) or None, 15)   # (the OS frees the run lock a moment after the launcher's pid is gone:
            pj0 = json.load(open(LW.P(slug, "rec", "parts.json"), encoding="utf-8"))   # a resume before that answered "it is running"
            n_seg = len(S.read_index(LW.P(slug, "rec")))                               # and nothing ran - 1 of 6 tries, 2026-11-17)
            pid2 = LW.resume(slug, say=lambda x: None)
            PIDS.add(int(pid2 or 0))
            crash_first = wait_for(lambda: next((e for e in json.load(open(LW.P(slug, "rec", "parts.json"), encoding="utf-8"))["parts"]
                                                 if e.get("why") == "crash" and e.get("probed")), None), 30)
            wait_for(lambda: len(S.read_index(LW.P(slug, "rec"))) >= n_seg + 6 or None, 60)
        LW.stop(slug, say=lambda x: None)
        wait_for(lambda: LW.wjson(slug).get("state") == "ended" or None, 60)
    finally:
        hls.close()
        irc.close()
    rec = LW.P(slug, "rec")
    pj = json.load(open(os.path.join(rec, "parts.json"), encoding="utf-8"))
    seg_sum = sum(float(s["d"]) for s in S.read_index(rec))
    crash = [e for e in pj["parts"] if e.get("why") == "crash"]
    st0 = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=start_time", "-of", "csv=p=0",
                          os.path.join(rec, pj["parts"][0]["file"])], capture_output=True, text=True,
                         creationflags=0x08000000 if os.name == "nt" else 0).stdout.strip() if pj["parts"] else ""
    ok((pj0.get("open") or {}).get("p") and crash and crash[0]["p"] == pj0["open"]["p"] and float(st0 or 0) > OFFSET - 1
       and crash_first and abs(float(crash_first["dur"]) - float(crash_first["ext"])) < 0.15,
       f"fMP4 on Twitch's clock (parts from {st0} s): the kill left an open part, the resumed run closed it (why crash) and its probe "
       f"thread measured it - its length, never its end time ({(crash_first or {}).get('dur')} s for {(crash_first or {}).get('ext')} s)")
    bad = [(e["p"], e.get("dur"), e.get("ext")) for e in pj["parts"] if not e.get("probed") or abs(float(e["dur"]) - float(e["ext"])) > 0.15]
    ok(pj["parts"] and not bad, f"after the stop every part - the crashed one too - holds its measured length ({len(pj['parts'])} parts, "
                                f"off: {bad})")
    h, j = LW.wjson(slug).get("handoff") or {}, json.load(open(LW.P(slug, "job.json"), encoding="utf-8"))
    d = LC.probe_dur(LW.P(slug, "podcast.mp4")) if os.path.exists(LW.P(slug, "podcast.mp4")) else None
    ok(h.get("done") and abs(float(h.get("rec_s") or 0) - seg_sum) < 0.3 and j.get("audio") == "podcast.mp4"
       and not (j.get("source") or {}).get("audio_only") and d and abs(d - seg_sum) <= 0.2,
       f"the hand-off after the crash + resume: the join = the segments' sum within 0.2 s ({d} vs {seg_sum:.2f} s, rec_s "
       f"{h.get('rec_s')}, {j.get('audio')})")


def _t_scrub_units():
    """F: mask() / scrub() / the logging filter / install() - no signed Twitch URL, token or IP in a log line"""
    import io, logging
    from studio import livescrub as SC
    sig = "CpkF" + "x7Qz9" * 12 + "QZ"
    cases = {
        "playlist": f"Reloading failed: Unable to open URL: https://video-weaver.fra05.hls.ttvnw.net/v1/playlist/{sig}.m3u8 (404 Client "
                    f"Error: Not Found for url: https://video-weaver.fra05.hls.ttvnw.net/v1/playlist/{sig}.m3u8)",
        "segment": f"Failed to fetch segment 21300: Unable to open URL: https://video-edge-c2a4d8.fra05.abs.hls.ttvnw.net/v1/segment/"
                   f"{sig}.ts (Read timed out.)",
        "usher": "Unable to open URL: https://usher.ttvnw.net/api/channel/hls/summit1g.m3u8?player=twitchweb&p=4823&sig=0123456789abcdef"
                 "0123456789abcdef01234567&token=%7B%22adblock%22%3Afalse%2C%22user_ip%22%3A%2281.2.3.4%22%7D",
        "urllib3": f"HTTPSConnectionPool(host='video-weaver.fra05.hls.ttvnw.net', port=443): Max retries exceeded with url: /v1/playlist/"
                   f"{sig[:30]}.m3u8 (Caused by NewConnectionError('<HTTPSConnection>: Failed to establish a new connection'))",
        "ips": "connect to 81.2.3.4:443 / [2a02:810d:4b40:3e00:1c2d:7f3:a1b2:c3d4]:443 / fe80::1c2d:7f3:a1b2:c3d4%12 failed",
        "header": "Client-ID: kimne78kx3ncx6brgo4mv6wki5h1ko Authorization: OAuth abcdefghij0123456789",
        "cdn": "a picture: https://static-cdn.jtvnw.net/previews-ttv/live_user_xqc-320x180.jpg?nocache=1 (304)",
        "yt_manifest": "Reloading failed: Unable to open URL: https://manifest.googlevideo.com/api/manifest/hls_playlist/expire/1795000000/"
                       "ei/AbCdEf/ip/41.82.10.20/id/4t4AQ15yj1M.2/itag/95/sig/AOq0QJ8wRQIgYtSigPartZz/file/index.m3u8 (403)",
        "yt_urllib3": "HTTPSConnectionPool(host='rr3---sn-q4fl6n6s.googlevideo.com', port=443): Max retries exceeded with url: "
                      "/videoplayback/id/4t4AQ15yj1M.2/itag/95/ip/41.82.10.20/sig/AOq0QJ8wRQIgYtSigPartZz/sq/12345 (Caused by timeout)",
    }
    secrets = [sig, sig[:30], "/v1/playlist", "/v1/segment", "fra05", "0123456789abcdef0123456789abcdef01234567", "81.2.3.4", "user_ip",
               "2a02:810d", "fe80::", "kimne78kx3ncx6brgo4mv6wki5h1ko", "abcdefghij0123456789", "/api/channel/hls", "live_user_xqc",
               "41.82.10.20", "AOq0QJ8wRQIgYtSigPartZz", "/api/manifest", "/videoplayback", "sn-q4fl6n6s"]   # (+ YouTube's video hosts)
    masked = {k: SC.mask(v) for k, v in cases.items()}
    leaks = [(k, s) for k, v in masked.items() for s in secrets if s in v]
    ok(not leaks and all(("<masked>" in v or "<ip>" in v) for v in masked.values()),
       f"mask(): a Twitch playlist / segment / usher / picture URL, YouTube's manifest / segment (googlevideo.com), urllib3's host + "
       f"bare path, IPv4 + IPv6, Client-ID / OAuth - none "
       f"is left ({leaks[:3]})")
    keep = ["[live] m0001 cut (5:06-5:51)", "[live] summit1g-live-9572: ended (stopped) - 15:32 recorded, 498 chat messages, 5 moments",
            "--- 2026-11-17 10:26:44 -u -m studio.livewatch run summit1g-live-9572", "[live] watching twitch.tv/summit1g (clip) - rights: own",
            "see https://www.twitch.tv/summit1g", "C:\\Users\\x\\.venv\\Lib\\site-packages\\streamlink\\plugins\\twitch.py", "[live] recording 720p60",
            "[transcribe] WhisperX on cuda...", "at 10:26:44, 0:24 and 177:28:32 - std::string, ::1"]
    ok(all(SC.mask(x) == x for x in keep) and SC.mask("a\nhttps://usher.ttvnw.net/x?sig=1\nb").count("\n") == 2
       and SC.mask("https://github.com/pytorch/torchcodec?tab=readme-ov-file#install") == "https://github.com/pytorch/torchcodec"
       and SC.mask(SC.mask(cases["usher"])) == SC.mask(cases["usher"]),
       f"mask() keeps an ordinary line word for word (times, Windows paths, twitch.tv/<name>), its lines, a URL without its query; "
       f"twice = once ({[x for x in keep if SC.mask(x) != x][:2]})")
    ok(SC.scrub("x " + cases["urllib3"] + "\nsecond line") == SC.scrub("x " + cases["urllib3"]) and "\n" not in SC.scrub("a\nb")
       and len(SC.scrub("y" * 300)) <= 200 and not any(s in SC.scrub(cases["ips"]) for s in secrets),
       "scrub(): one line, <= 200 characters, masked")
    buf = io.StringIO()
    lg = logging.getLogger("zz.lw.scrub")
    hd = logging.StreamHandler(buf)
    hd.addFilter(SC.FILTER)
    lg.addHandler(hd)
    lg.propagate = False
    try:
        lg.warning("stream: %s", OSError(cases["segment"]))
        try:
            raise OSError(cases["urllib3"])
        except OSError:
            lg.exception("reload")
    finally:
        lg.removeHandler(hd)
    out = buf.getvalue()
    ok("Failed to fetch segment 21300" in out and "Traceback" in out and not [s for s in secrets if s in out],
       "the logging filter masks a record's arguments and its traceback text")
    script = os.path.join(TMP, "scrub_child.py")
    with open(script, "w", encoding="utf-8") as fh:
        fh.write("import os, sys\nsys.path.insert(0, %r)\nfrom studio import livescrub as SC\nSC.install()\nimport logging, threading, "
                 "traceback, warnings\nlogging.basicConfig(level=logging.WARNING, format='[streamlink] %%(levelname)s %%(message)s', "
                 "stream=sys.stderr)\nC = %r\nprint('[live] reconnecting: ' + C['usher'], flush=True)\n"
                 "logging.getLogger('streamlink.stream.hls').warning('Reloading failed: %%s', C['playlist'])\n"
                 "logging.getLogger('yta.livesrc').warning('stream: %%s', C['ips'])\n"
                 "try:\n    raise OSError(C['urllib3'])\nexcept OSError:\n    traceback.print_exc()\n"
                 "warnings.warn(C['header'])\nsys.stdout.write('half ' + C['segment'][:60])\nsys.stdout.write(C['segment'][60:] + '\\n')\n"
                 "t = threading.Thread(target=lambda: print('thread ' + C['cdn']))\nt.start(); t.join()\nprint('[live] the end')\n"
                 % (ROOT, cases))
    rc, out = py(script, timeout=60)
    ok(rc == 0 and "[live] the end" in out and "Reloading failed" in out and "Traceback" in out and "UserWarning" in out
       and not [s for s in secrets if s in out],
       f"install() (the watch + the brain processes): every print, logging record, traceback and warning on stdout / stderr is "
       f"masked ({[s for s in secrets if s in out][:3]})")


def _t_scrub_live(media):
    """F, for real: a detached watch whose fake Twitch answers 404 to one playlist reload and to one segment - streamlink writes both
    errors (with the signed URL) into live.log"""
    hls, irc = F.FakeHLS(), F.FakeIRC(TMP)
    sig, sig2 = "CpkF" + "Yq3" * 20 + "Q", "Cq0F" + "Zr7" * 20 + "W"
    log = ""
    try:
        t0 = time.time() - 3
        ch = hls.add("scrubchan", F.Channel(media, t0=t0, base=t0 - 86400, seg_prefix=f"../segment/{sig2}/"))
        irc.add("scrubchan", t0, ch.base, [(s + 0.5, "msg", {"user": "v", "text": "hi"}) for s in range(2, 50)])
        url = f"http://127.0.0.1:{hls.port}/{{login}}/v1/playlist/{sig}.m3u8"
        slug = new_slug("scrub")
        with _env(YTA_LIVE_HLS_URL=url, YTA_LIVE_IRC=irc.seam(), YTA_LIVE_IRC_CA=irc.ca):
            start_watch(slug, "scrubchan", max_h=0.0125)  # (45 s)
        wait_for(lambda: ch.hits >= 3 or None, 30)        # (its playlist reloads run: the 404s come from THEM - fixed at 9-12 s after the
        k = ch.k_now()                                    #  start, a busy PC's watch read its first playlist after that window: no
        ch.offline, ch.fail = (k + 2, 3), {k + 7}         #  "Reloading failed") - the playlist 404s ~2-5 s from now, segment k+7 at ~8 s
        wait_for(lambda: LW.wjson(slug).get("state") == "ended" or None, 100)
        log = open(LW.P(slug, "live.log"), encoding="utf-8", errors="replace").read()
    finally:
        hls.close()
        irc.close()
    ok("Reloading failed" in log and "Failed to fetch segment" in log,
       f"the fake Twitch refused one playlist reload and one segment: live.log has both of streamlink's lines "
       f"({[x for x in log.splitlines() if 'failed' in x.lower()][:2]})")
    leaks = [x for x in (sig, sig2, sig[:24], sig2[:24], "127.0.0.1", "/v1/playlist", "/v1/segment", "scrubchan/v1", f":{hls.port}/scrub")
             if x in log]
    ok(log and not leaks, f"live.log holds no URL path, no signature, no IP ({leaks[:4]})")


def _t_brain_ram():
    """G: the brain LOADS its models only with >= 3 GB free; once loaded they keep working down to 2 GB (captions + the GTA idea
    scorer sat idle between 2 and 3 GB - WhisperX alone took this PC from 4.97 to 3.40 GB free)"""
    import types
    import studio
    from PIL import Image
    from studio import livebrain as LB, livememory as LM
    slug = new_slug("ram")
    LW.create("ramchan", rights="own", slug=slug, context="gta6")
    os.makedirs(LW.P(slug, "live_clips"), exist_ok=True)
    LW._wj(LW.P(slug, "moments_live.json"), {"watch": slug, "moments": [{"id": "m0001", "kind": "chat", "t": 5.0, "a": 1.0, "b": 9.0,
                                                                       "state": "cut", "clip": "live_clips/m0001.mp4"}]})
    fake_tr = types.ModuleType("studio.transcribe")
    fake_tr._WX, fake_tr._AL, fake_tr._LOCK = {}, {}, threading.RLock()
    fake_tr._device = lambda: ("cpu", "int8")
    fake_tr.words = lambda path, *a, **k: {"words": [{"w": "no", "s": 0.5, "e": 0.8}, {"w": "way", "s": 0.9, "e": 1.2}], "language": "en"}
    fake_gt = types.ModuleType("studio.gate")
    fake_gt._M, fake_gt._TXT, fake_gt._LOCK = {}, {}, threading.Lock()
    names = ("transcribe", "gate")
    saved = {n: sys.modules.get(f"studio.{n}") for n in names}
    saved_attr = {n: studio.__dict__.get(n, _MISSING) for n in names}
    img = Image.new("RGB", (64, 36))

    def aw(rec, a, b, out, sr=16000, tmp_dir=None):
        open(out, "wb").close()
        return True

    def at(free):
        with _env(YTA_LIVE_FREE_RAM_FAKE=str(free), YTA_LIVE_FAKE_BRAIN=None):
            return (LB.words(slug, 0.0, 10.0), LM._frames_tags(LW.wjson(slug), 0.0, 12.0, [{"tags": ["a police chase"], "cues": []}]),
                    LB.mode())
    cap = None
    try:
        sys.modules.update({"studio.transcribe": fake_tr, "studio.gate": fake_gt})
        studio.transcribe, studio.gate = fake_tr, fake_gt
        with _patched(LC, audio_window=aw, frames=lambda *a, **k: [(0.0, img), (6.0, img)]), \
                _patched(LM, _siglip=lambda ims, ph: [[0.3] * len(ph) for _ in ims]):
            cold = at(2.5)
            fake_tr._WX["base"], fake_tr._AL[("en", "cpu")], fake_gt._M["m"] = object(), object(), object()
            roomy = at(3.5)                               # (first with room: WhisperX hears this stream in English - its aligner is
            warm, low = at(2.5), at(1.9)                  #  loaded; under 3 GB the words go on only in a language heard on it)
            with _env(YTA_LIVE_FREE_RAM_FAKE="2.5", YTA_LIVE_FAKE_BRAIN=None):
                cap = LB._captions(LW.wjson(slug))
    finally:
        for n in names:
            if saved[n] is None:
                sys.modules.pop(f"studio.{n}", None)
            else:
                sys.modules[f"studio.{n}"] = saved[n]
            if saved_attr[n] is _MISSING:
                with contextlib.suppress(AttributeError):
                    delattr(studio, n)
            else:
                setattr(studio, n, saved_attr[n])
    ok(cold[0] is None and cold[1] is None and cold[2] == "light", f"2.5 GB free, no model loaded yet: nothing is LOADED (light) {cold[2]}")
    ok(warm[0] and warm[1] and warm[2] == "full",
       f"2.5 GB free with WhisperX + SigLIP loaded: the captions' words and the GTA idea scorer's picture tags keep working (mode "
       f"{warm[2]}) - they waited idle between 2 and 3 GB")
    ok(low[0] is None and low[1] is None and low[2] == "light" and roomy[0] and roomy[1] and roomy[2] == "full",
       "under 2 GB: light (the models go); 3.5 GB: full")
    said = LW._rj(LW.P(slug, "brain", "said.json"), {}) or {}
    ok(cap == 1 and os.path.exists(LW.P(slug, "live_clips", "m0001.srt")) and said.get("m0001") == "no way",
       f"the brain's captions at 2.5 GB with WhisperX loaded: the clip's .srt + said.json ({cap})")


def _t_brain_mixed():
    """G, the review of the fixes (2026-11-17): between 2 and 3 GB free with ONE of the two models loaded, the GTA idea scorer did that
    model's work every 3 s for nothing (WhisperX loaded - it always loads first - and SigLIP not: the newest part transcribed again
    and again, never scored, the page saying "listens: yes"); under 3 GB a clip heard in a NEW language loaded its word-timing model
    (Japanese ~1.2 GB) - a model load the 3-GB rule forbids"""
    import types
    import studio
    from PIL import Image
    from studio import livebrain as LB, livememory as LM
    gta, clip, fresh = new_slug("mixg"), new_slug("mixc"), new_slug("mixf")
    LW.create("mixgchan", rights="own", slug=gta, context="gta6")
    LW.create("mixcchan", rights="own", slug=clip)
    LW.create("mixfchan", rights="own", slug=fresh)
    LW._wj(LW.P(gta, "rec", "parts.json"), {"parts": [{"p": 1, "file": "part_00001.ts", "t0": 0.0, "dur": 60.0, "ext": 60.0,
                                                       "probed": True}], "open": None})
    calls = {"aw": 0, "frames": 0, "sig": 0, "tr": []}
    hears = ["en"]                                        # (the language the fake WhisperX hears when it is not told one)
    tr = types.ModuleType("studio.transcribe")
    tr._WX, tr._AL, tr._LOCK = {}, {}, threading.RLock()
    tr._device = lambda: ("cpu", "int8")

    def tr_words(path, name="base", language=None):
        calls["tr"].append(language)
        lg = language or hears[0]
        tr._AL.setdefault((lg, "cpu"), object())          # (transcribe.align_model(lg): a LOAD when it is not there yet)
        return {"words": [{"w": "no", "s": 0.5, "e": 0.8}], "language": lg}
    tr.words = tr_words
    gt = types.ModuleType("studio.gate")
    gt._M, gt._TXT, gt._LOCK = {}, {}, threading.Lock()
    img = Image.new("RGB", (64, 36))

    def aw(rec, a, b, out, sr=16000, tmp_dir=None):
        calls["aw"] += 1
        open(out, "wb").close()
        return True

    def frames(*a, **k):
        calls["frames"] += 1
        return [(0.0, img), (6.0, img)]

    def sig(ims, ph):
        calls["sig"] += 1
        return [[0.3] * len(ph) for _ in ims]

    def at(free, fn):
        calls.update(aw=0, frames=0, sig=0, tr=[])
        with _env(YTA_LIVE_FREE_RAM_FAKE=str(free)):
            return fn(), dict(calls, tr=list(calls["tr"]))

    def st(free, fn):                                     # (the brain's status words for a watch - one that cannot be read is a
        with _env(YTA_LIVE_FREE_RAM_FAKE=str(free)):      #  failed check, never a crash: the work checks still run)
            try:
                return fn()
            except Exception as e:                        # noqa: BLE001
                return f"{type(e).__name__}: {e}"
    names = ("transcribe", "gate")
    saved = {n: sys.modules.get(f"studio.{n}") for n in names}
    saved_attr = {n: studio.__dict__.get(n, _MISSING) for n in names}
    r = {}
    try:
        sys.modules.update({"studio.transcribe": tr, "studio.gate": gt})
        studio.transcribe, studio.gate = tr, gt
        with _patched(LC, audio_window=aw, frames=frames), _patched(LM, _siglip=sig, score_windows=lambda *a, **k: []), \
                _env(YTA_LIVE_FAKE_BRAIN=None):
            tr._WX["base"] = object()                     # WhisperX loaded at 3.5 GB (+ the English aligner of its first words); SigLIP not
            at(3.5, lambda: (LB.words(gta, 0.0, 10.0), LB.words(clip, 0.0, 10.0)))
            gw, cw, fw = LW.wjson(gta), LW.wjson(clip), LW.wjson(fresh)
            r["w"] = at(2.5, lambda: LM.brain_step(gw))
            r["w_st"] = st(2.5, lambda: (LB.mode(gw), LB.mode(cw), LB.waits(gta, ("words", "tags"))))

            def page():                                   # (what the brain writes for the watches' heartbeats -> /api/live -> the page)
                modes, wait = LB._modes([gw, cw])
                sp = os.path.join(TMP, "brain_state.json")
                LW._wj(sp, {"pid": os.getpid(), "t": time.time(), "mode": LB.mode(), "modes": modes, "wait": wait, "behind": {}})
                with _patched(LB, STATE=sp):
                    return LB.status_for(gta), LB.status_for(clip)
            r["w_page"] = st(2.5, page)
            tr._WX.clear()                                # SigLIP loaded, WhisperX not
            gt._M["m"] = object()
            r["t"] = at(2.5, lambda: LM.brain_step(gw))
            r["t_st"] = st(2.5, lambda: LB.mode(gw))
            tr._WX["base"] = object()                     # both loaded - and the fake WhisperX would hear Japanese now
            hears[0] = "ja"
            r["both"] = at(2.5, lambda: (LM.brain_step(gw), sorted(k[0] for k in tr._AL)))
            r["both_st"] = st(2.5, lambda: LB.mode(gw))
            r["fresh_st"] = st(2.5, lambda: (LB.waits(fresh), LB.mode(fw)))
            r["fresh"] = at(2.5, lambda: LB.words(fresh, 0.0, 10.0))
            r["roomy"] = at(3.5, lambda: (LB.words(fresh, 0.0, 10.0), sorted(k[0] for k in tr._AL)))
    finally:
        for n in names:
            if saved[n] is None:
                sys.modules.pop(f"studio.{n}", None)
            else:
                sys.modules[f"studio.{n}"] = saved[n]
            if saved_attr[n] is _MISSING:
                with contextlib.suppress(AttributeError):
                    delattr(studio, n)
            else:
                setattr(studio, n, saved_attr[n])
    n_w, c = r["w"]
    ok(n_w == 0 and not c["aw"] and not c["tr"] and not c["frames"],
       f"2.5 GB, WhisperX loaded, SigLIP not: the GTA idea scorer waits doing NOTHING - no audio window, no transcription, no frames "
       f"({n_w}, {c}; it transcribed the newest part again every 3 s, never scored)")
    ok(r["w_st"] == ("light", "full", "tags"),
       f"...and its watch says light (\"Claude listens: partly\"), waiting for the picture model; a Clipping Farm watch's captions stay "
       f"full ({r['w_st']})")
    pg = r["w_page"]
    ok(isinstance(pg, tuple) and pg[0].get("mode") == "light" and pg[0].get("wait") == "tags" and pg[1].get("mode") == "full"
       and "wait" not in pg[1], f"the brain's status per watch (beat.json -> the page): the GTA watch light + what it waits for, the "
                                f"Clipping Farm watch full - the brain-wide 'full' said 'listens: yes' for both ({pg})")
    n_t, c = r["t"]
    ok(n_t == 0 and not c["frames"] and not c["sig"] and not c["aw"] and r["t_st"] == "light",
       f"2.5 GB, SigLIP loaded, WhisperX not: no frames, no picture tags either ({n_t}, {c}, {r['t_st']})")
    (n_b, langs), c = r["both"]
    done = (LW._rj(LW.P(gta, "brain", "done.json"), {}) or {}).get("parts")
    ok(n_b == 1 and c["aw"] == 1 and c["frames"] == 1 and done == [1] and r["both_st"] == "full",
       f"2.5 GB with both loaded: the part is scored ({n_b}, {c}, done {done}, {r['both_st']})")
    ok(c["tr"] == ["en"] and langs == ["en"],
       f"under 3 GB the words are transcribed in the language heard on this stream ({c['tr']}) - no new word-timing model is loaded "
       f"(aligners {langs}; a clip WhisperX heard as Japanese loaded a 1.2-GB one between 2 and 3 GB)")
    w_f, c = r["fresh"]
    ok(w_f is None and not c["aw"] and not c["tr"] and r["fresh_st"] == ("lang", "light"),
       f"2.5 GB, a stream not heard yet in this brain: its words wait for 3 GB - before any work ({w_f}, {c}, {r['fresh_st']})")
    (w_r, langs_r), c = r["roomy"]
    ok(w_r and c["tr"] == [None] and "ja" in langs_r,
       f"3.5 GB: WhisperX hears the language itself, as always - it may load its word-timing model ({c['tr']}, {langs_r})")


def _t_loud_gap():
    """C: the loudness upgrade of a skipped moment keeps the 60-s gap between quick clips (m0002 was cut 40 s after m0001)"""
    import numpy as np
    slug = new_slug("lgap")
    LW.create("loudgap", rights="own", slug=slug)
    w = LW.Watch(slug)
    try:
        w.writer.clock.set_part(1, 600.0)
        now = time.time()
        mk = lambda i, t, st, auto, score: {"id": f"m{i:04d}", "kind": "chat", "t": t, "a": t - 20, "b": t + 25, "state": st,  # noqa: E731
                                            "auto": auto, "score": score, "chips": [], "why": [], "made": now, "settled": now}
        w.moments = [mk(1, 326.4, "cut", True, 7.2), mk(2, 366.4, "skipped", False, 3.0), mk(3, 466.4, "skipped", False, 3.0)]
        w.quick = [now - 40]
        db = np.full(6000, -40.0)
        for t in (365.0, 465.0):
            db[int(t * 10):int(t * 10) + 12] = -20.0      # (+20 dB for 1.2 s, right at each moment)
        w._loud({"p": 1, "file": "part_00001.ts", "chat_up": True}, db)
        st = {m["id"]: (m["state"], m.get("auto"), m["score"]) for m in w.moments}
    finally:
        w.chat.close()
        w.writer.close()
    ok(st["m0002"][0] == "skipped" and not st["m0002"][1] and st["m0002"][2] > 3.0 and st["m0003"][0] == "cutting" and st["m0003"][1],
       f"the loudness bonus: a skipped moment 40 s after a quick clip keeps its Cut button (its score goes up), one 140 s after it is "
       f"cut ({st}) - near-duplicate clips before")


def _t_plugin_race():
    """B: streamlink's lazy plugin loader puts an EMPTY module into sys.modules before running it - the recorder's resolve() and the
    title thread's new session raced on it ("cannot import name 'TwitchHLSStream'" at the first connect)"""
    import importlib.util
    from streamlink.session import plugins as SP
    slug = new_slug("race")
    LW.create("racechan", rights="own", slug=slug)
    w = LW.Watch(slug)
    made, starts, seen = [], [], []
    real_session = S.session

    def counted():
        s = real_session()
        made.append(s)
        return s

    def no_start(name, fn):
        sess = w.rec.sess
        starts.append((name, sess, bool(sess) and "twitch" in (sess.plugins.get_loaded() or {})))
    try:
        with _patched(S, session=counted, meta_refresh=lambda sess, login, site="twitch": seen.append(sess) or {}), _patched(LW, _awake=lambda on: None), \
                _patched(w, _start_thread=no_start, _supervise=lambda iters=None, pause=1.0: None, _stop_all=lambda: None):
            w.run()
            wait_for(lambda: seen or None, 10)
    finally:
        w.chat.close()
        w.writer.close()
    ok(len(made) == 1 and len(starts) == 5 and all(s is made[0] and loaded for _, s, loaded in starts) and seen and seen[0] is made[0],
       f"a watch makes ONE streamlink session, its Twitch plugin loaded BEFORE the recorder / chat / probe threads start, and the "
       f"title thread reads with it ({len(made)} sessions, plugin loaded first: {[x[2] for x in starts]})")
    in_win, fixups = threading.Event(), []

    def slow_exec(finder, name, override=False):          # (the lazy loader, its window held open for 0.6 s)
        spec = finder.find_spec(name)
        mod = importlib.util.module_from_spec(spec)
        sys.modules[spec.name] = mod
        if name == "streamlink.plugins.twitch":
            in_win.set()
            time.sleep(0.6)
        spec.loader.exec_module(mod)
        if name == "streamlink.plugins.twitch":
            fixups.append((mod.Twitch, mod.Twitch.__dict__.get("_get_metadata")))
            mod.Twitch._get_metadata = lambda self: None  # (no metadata request: never the network)
        return mod
    real_seam, errs, res = S._seam, [], {}

    def seam(name, login=""):                             # (the recorder thread reads a fake playlist URL - nothing is fetched; the
        if name == "YTA_LIVE_HLS_URL" and threading.current_thread().name == "zz-race-rec":     # title thread goes to the plugin)
            return f"http://127.0.0.1:9/{login}/live.m3u8"
        return None if name in ("YTA_LIVE_HLS_URL", "YTA_LIVE_META_FILE", "YTA_LIVE_OFFLINE_FILE") else real_seam(name, login)

    def title():
        try:
            res["meta"] = S.meta_refresh(real_session(), "racechan")
        except Exception as e:                            # noqa: BLE001
            errs.append(("meta", f"{type(e).__name__}: {e}"))

    def recorder():
        in_win.wait(10)
        try:
            res["rec"] = S.resolve(real_session(), "racechan", "720p60")
        except Exception as e:                            # noqa: BLE001
            errs.append(("rec", f"{type(e).__name__}: {e}"))
    try:
        with _patched(SP, exec_module=slow_exec), _patched(S, _seam=seam):
            ta = threading.Thread(target=title, name="zz-race-meta", daemon=True)
            tb = threading.Thread(target=recorder, name="zz-race-rec", daemon=True)
            ta.start()
            tb.start()
            ta.join(30)
            tb.join(30)
    finally:
        for cls, fn in fixups:
            if fn is not None:
                cls._get_metadata = fn
    ok(in_win.is_set() and not errs and (res.get("rec") or (None, None))[1] == "test" and isinstance(res.get("meta"), dict),
       f"the recorder's resolve() while a new session loads the Twitch plugin: it waits for the load - no 'cannot import name' "
       f"({errs[:2]})")


def _t_bytes():
    """D: the RECORDING line's MB / kbps - the open part's bytes were added on top of a count that already held them"""
    slug = new_slug("kbps")
    LW.create("kbpschan", rights="own", slug=slug)
    w = LW.Watch(slug)
    fake = [1_700_960_000.0]

    class _T:
        def time(self):
            return fake[0]

        def __getattr__(self, k):
            return getattr(time, k)
    rows, true, n = [], 0, 0
    try:
        with _patched(LW, time=_T()), _env(YTA_LIVE_FREE_GB_FAKE="50"):
            for s in range(0, 200):
                fake[0] = 1_700_960_000.0 + s
                if s % 2 == 0:                            # (a 2-s segment of 250 KB every 2 s = 1,000 kbps; 10-s parts)
                    seg = _Seg(500 + n, 1_700_960_000.0 + s, d=2.0)
                    w.writer.begin(seg, False)
                    w.writer.data(b"v" * 250_000)
                    w.writer.end(seg, False, True)
                    true += 250_000
                    n += 1
                if s % 5 == 0:
                    b = w._beat("recording")
                    rows.append((fake[0], true, b.get("mb"), b.get("kbps")))
    finally:
        w.chat.close()
        w.writer.close()
    bad = []
    for i, (t, tb, mb, kb) in enumerate(rows):
        j0 = max(0, i - 29)
        want = round((tb - rows[j0][1]) * 8 / 1000 / (t - rows[j0][0])) if t - rows[j0][0] > 5 else None
        if mb != round(tb / 1e6, 1) or (want is not None and kb != want):
            bad.append((round(t - rows[0][0]), mb, round(tb / 1e6, 1), kb, want))
    ok(rows and not bad, f"while it records: MB = the bytes recorded, kbps = their rate over the last 150 s, every heartbeat "
                         f"({len(rows)} beats, wrong: {bad[:3]})")


def s18(media):
    section("18. the 2026-11-17 live test's findings (an fMP4 stream on Twitch's own clock, the logs, the brain's RAM, the loudness "
            "gap, the plugin race, the byte count)")
    mine = set(SLUGS)
    for name, fn in (("A fMP4 on Twitch's own clock", lambda: _t_offset_handoff(True)), ("A TS on Twitch's own clock", lambda: _t_offset_handoff(False)),
                     ("A an old hand-off made again", _t_offset_repair), ("A made again over a window cut from it", _t_redo_window),
                     ("A one reference length", _t_ref_len), ("A a crash + resume on Twitch's clock", _t_offset_resume),
                     ("F mask + the logging filter", _t_scrub_units),
                     ("F a watch's live.log", lambda: _t_scrub_live(media)), ("G the brain between 2 and 3 GB", _t_brain_ram),
                     ("G one model loaded, a new language", _t_brain_mixed), ("C the loudness upgrade's gap", _t_loud_gap),
                     ("B the plugin race", _t_plugin_race), ("D the byte count", _t_bytes)):
        try:
            fn()
        except Exception:                                 # noqa: BLE001
            traceback.print_exc()
            ok(False, f"{name}: the check itself crashed")
    for s in SLUGS - mine:                                # (these watches end: never live watches for anything after)
        if os.path.isfile(LW.P(s, "live", "watch.json")):
            LW.wupd(s, want="off", state="ended")


# ============================================================================================ 19. YouTube Live (LOCKED until the real live test)
YT_UC = "UC" + "a" * 22


def s19(media):
    section("19. YouTube Live: on for every member (2026-11-18); its kill switch locks it (refused in plain words everywhere); the "
            "links, the chat client against FakeYT, a detached YouTube watch end to end (FakeHLS through streamlink's generic HLS "
            "classes + FakeYT's chat)")
    with _env(YTA_LIVE_YT_TEST=None, YTA_LIVE_YT_OFF=None):
        ok(S.YT_LIVE_UNLOCKED is True and S.yt_unlocked() and S.parse_source("https://www.youtube.com/@gtafan/live")[0] == "youtube"
           and "coming soon" not in str(S.ready("youtube")[1] or ""),
           "YouTube Live is ON for every member (2026-11-18, the owner's OK after its real live test): a YouTube live link is a "
           "source on any PC - no tester switch")
    with _env(YTA_LIVE_YT_OFF="1", YTA_LIVE_YT_TEST=None):
        _t_yt_locked()
    with _env(YTA_LIVE_YT_TEST="1"):
        _t_yt_parse()
    yt = F.FakeYT()
    try:
        with _env(YTA_LIVE_YT_TEST="1", YTA_LIVE_YT_BASE=yt.seam(), YTA_LIVE_YT_POLL_S="0.3", YTA_NO_YT_LOCK="1"):
            _t_yt_chat(yt)
            _t_yt_e2e(media, yt)
    finally:
        yt.close()


def _t_yt_locked():
    from app import server as SV
    c = SV.app.test_client()
    ok(S.YT_LIVE_UNLOCKED is True and not S.yt_unlocked() and S.parse_source("https://www.youtube.com/@x/live") == (None, None, "youtube_locked")
       and S.parse_source("https://youtu.be/abcdefghijk") == (None, None, "youtube_locked") and S.parse_source("xqc") == ("twitch", "xqc", None)
       and S.ready("youtube")[0] is False and "coming soon" in S.ready("youtube")[1],
       "LOCKED by the kill switch YTA_LIVE_YT_OFF=1: a YouTube live link -> youtube_locked, ready(youtube) says coming "
       "soon; a Twitch channel as before")
    try:
        LW.create("@x", rights="own", slug=new_slug("ytlock"), site="youtube")
        why = ""
    except SystemExit as e:
        why = str(e)
    ok("coming soon" in why and not os.path.exists(LW.P(new_slug("ytlock"), "live", "watch.json")),
       "locked: LW.create(site youtube) refuses in plain words, no watch.json")
    rc, out = py("-m", "studio.livewatch", "start", "https://www.youtube.com/@x/live", "--rights", "own", timeout=90)
    ok(rc != 0 and "coming soon" in out, "locked: python -m studio.livewatch start <youtube link> -> 'coming soon', no watch")
    r = c.post("/api/live/start", json={"channel": "https://www.youtube.com/@x/live", "rights": "own", "game": "gta6"})
    ok(r.status_code == 400 and (r.get_json() or {}).get("code") == "youtube_locked", "locked: the GTA card's Start -> 400 youtube_locked")
    base = {"source_type": "stream", "source": "live", "stream_type": "gaming_cam", "clip_styles": "stream_crew", "per_style": "2",
            "live_rights": "client"}
    r = c.post("/api/podcast", data=dict(base, live_channel="https://www.youtube.com/watch?v=abcdefghijk"))
    ok(r.status_code == 400 and (r.get_json() or {}).get("code") == "youtube_locked", "locked: the Stream tab's Watch live -> 400 youtube_locked")
    d = c.get("/api/live?ctx=gta6").get_json() or {}
    ok(d.get("yt") is False, "GET /api/live says yt: false (the cards show 'YouTube - coming soon')")


def _t_yt_parse():
    good = {"https://www.youtube.com/@GtaFan/live": "@gtafan", "youtube.com/@GtaFan": "@gtafan",
            "https://m.youtube.com/@GtaFan/streams": "@gtafan", f"https://www.youtube.com/channel/{YT_UC}/live": YT_UC,
            "https://www.youtube.com/watch?v=abcdefghijk&t=5": "v:abcdefghijk", "https://youtu.be/abcdefghijk?si=x": "v:abcdefghijk",
            "https://www.youtube.com/live/abcdefghijk?si=x": "v:abcdefghijk", "https://www.youtube.com/embed/abcdefghijk": "v:abcdefghijk"}
    for txt, want in good.items():
        ok(S.parse_source(txt) == ("youtube", want, None), f"tester switch: {txt!r} -> youtube {want}")
    bad = {"https://www.youtube.com/shorts/abcdefghijk": "bad_name", "https://www.youtube.com/clip/Ugkx12345": "clip",
           "https://www.youtube.com/playlist?list=PL1": "bad_name", "https://music.youtube.com/watch?v=abcdefghijk": "bad_name",
           "https://www.youtube.com/results?search_query=gta": "bad_name", "https://www.youtube.com/c/OldName": "bad_name"}
    for txt, code in bad.items():
        ok(S.parse_source(txt) == (None, None, code), f"tester switch: {txt!r} refused: {code}")
    ok(S.channel_url("@gtafan", "youtube") == "https://www.youtube.com/@gtafan/live"
       and S.channel_url(YT_UC, "youtube") == f"https://www.youtube.com/channel/{YT_UC}/live"
       and S.channel_url("v:abcdefghijk", "youtube") == "https://www.youtube.com/watch?v=abcdefghijk"
       and S.channel_url("xqc") == "https://www.twitch.tv/xqc",
       "channel_url: a channel's /live page, a video's watch page; Twitch as before")
    ok(LW.where({"site": "youtube", "login": "@gtafan"}) == "youtube.com/@gtafan" and LW.where({"login": "xqc"}) == "twitch.tv/xqc"
       and LW.where({"site": "youtube", "login": "v:abcdefghijk"}) == "youtube.com/watch?v=abcdefghijk",
       "where(): the stream a watch reads, in plain words")
    ok(S.ready("youtube")[0] and LW.read_only("youtube") != LW.READ_ONLY and "YouTube" in LW.read_only("youtube"),
       "tester switch: ready(youtube) - the same pinned streamlink (its YouTube plugin + generic HLS classes); the read-only line names YouTube")


def _t_yt_chat(yt):
    from studio import livechat_yt as YC
    vid, now = "chatvid0001", time.time()
    yt.chat_batch(vid, [F.yt_msg(f"old{k}", now - 60 + k, name="old") for k in range(6)])   # (the page's own batch: older than the watch)
    got, ev, cur = [], [], {"v": vid}
    stop = threading.Event()
    c = YC.YtChat(lambda: cur["v"], lambda m, arr: got.append(m), lambda k, **kw: ev.append((k, kw)), stop)
    th = threading.Thread(target=c.run, daemon=True)
    th.start()
    up = wait_for(lambda: c.state == "ok" or None, 15, 0.1)
    t = time.time()
    yt.push(vid, [F.yt_msg("a1", t, name="Alice", text="KEKW KEKW"), F.yt_msg("a2", t + 0.1, name="Bob", text="clip it"),
                  {"addChatItemAction": {"item": {"liveChatPaidMessageRenderer": {"id": "p1", "timestampUsec": str(int(t * 1e6))}}}},
                  F.yt_msg("a1", t, name="Alice", text="KEKW KEKW")])
    wait_for(lambda: len(got) >= 2 or None, 10, 0.1)
    yt.push(vid, [{"markChatItemAsDeletedAction": {"targetItemId": "a2"}},
                  {"markChatItemsByAuthorAsDeletedAction": {"externalChannelId": "UCbadguy"}}])
    wait_for(lambda: any(k == "clearchat" for k, _ in ev) or None, 10, 0.1)
    ok(up and len(got) == 2 and got[0]["name"] == "Alice" and got[0]["emote"] and got[1]["call"] and abs(got[0]["w"] - t) < 0.01
       and not any(m["name"] == "old" for m in got),
       "YtChat: the polled messages in Twitch's message shape (YouTube's own timestamp, emotes, 'clip it'); the page's older batch is "
       "never counted; a repeated message id once")
    ok(any(k == "notice" for k, _ in ev) and any(k == "clearmsg" and kw.get("id") == "a2" for k, kw in ev)
       and any(k == "clearchat" and kw.get("login") == "ucbadguy" for k, kw in ev),
       "YtChat: a paid message -> notice (counted, never stored); a deleted message -> clearmsg; an author's messages deleted -> clearchat")
    vid2 = "chatvid0002"
    yt.chat_batch(vid2, [])
    cur["v"] = vid2
    wait_for(lambda: yt.polls.get(vid2) or None, 15, 0.1)
    ok(yt.polls.get(vid2) and c.vid == vid2, "a new video (the channel restarted its stream): the chat follows it")
    n0 = len(yt.hits(r"^/live_chat$"))
    yt.end_chat(vid2)
    wait_for(lambda: len(yt.hits(r"^/live_chat$")) >= n0 + 2 or None, 15, 0.1)
    hits = [h[0] for h in yt.hits(r"^/live_chat$")][n0:]
    ok(len(hits) >= 2 and all(b - a >= 0.15 for a, b in zip(hits, hits[1:])),
       f"a chat that ends at once, again and again (a stream that ended): the page reads back off - never one after every answer "
       f"({[round(b - a, 2) for a, b in zip(hits, hits[1:])][:4]} s apart)")
    stop.set()
    th.join(15)
    ok(not th.is_alive() and c.state == "down", "Stop: the chat client ends")
    posts = {r[2] for r in yt.reqs if r[1] == "POST"}
    ok(posts == {"/youtubei/v1/live_chat/get_live_chat"}, f"read-only: its only POST is get_live_chat - it has no way to post ({posts})")
    yt.chat_batch("smplvid0001", [F.yt_msg(f"s{k}", now - 120 + k * 6) for k in range(21)])
    yt.chat_batch("quietvid001", [F.yt_msg("q1", now)])
    yt.chat_off("offvid00001")
    rate = YC.sample("smplvid0001")
    ok(rate is not None and abs(rate - 10.5) < 0.6 and YC.sample("quietvid001") == 0.0 and YC.sample("offvid00001") is None,
       f"sample (Live now): the page's batch -> {rate} a minute; a quiet chat 0; no chat None")
    info = YC.page_info("<html>Live chat replay is on for this video</html><script>{\"continuation\": \"" + "R" * 30 + "\"}</script>")
    ok(info["cont"] is None and info["gone"], "a replay page's continuation is never taken for a live chat's (gone)")


YT_BURST = 50.0


def _t_yt_e2e(media, yt):
    hls = F.FakeHLS()
    vid, login = "yte2evid001", "@yte2e"
    feed_stop = threading.Event()
    try:
        t0 = time.time() - 5
        ch = hls.add(login, F.Channel(media, t0=t0, base=t0 - 86400 * 3))
        os.makedirs(os.path.join(TMP, "ytmeta"), exist_ok=True)
        json.dump({"id": vid, "title": "GTA 6 live - YouTube test", "author": "YT E2E", "category": "Grand Theft Auto VI"},
                  open(os.path.join(TMP, "ytmeta", f"{login}.json"), "w", encoding="utf-8"))
        yt.chat_batch(vid, [F.yt_msg("pre1", ch.base + 1, name="early", text="before the watch")])
        bsz = float(os.environ.get("YTA_LIVE_BUCKET_S") or 10)
        wb = (ch.base + YT_BURST) // bsz * bsz + 0.2       # (the burst + its 'clip it' in ONE chat bucket - buckets are w // size)

        def feed():                                       # the chat on the stream's own clock (YouTube's timestampUsec = the PDT clock)
            k = 0
            while not feed_stop.is_set():
                s = time.time() - t0
                if s >= 3 + k:
                    yt.push(vid, [F.yt_msg(f"b{k}", ch.base + 3 + k + 0.3, name=f"u{k % 6}", text="nice play")])
                    if 3 + k <= YT_BURST < 4 + k:
                        burst = [F.yt_msg(f"k{j}", wb + j * 0.007, name=f"fan{j % 12}", text="KEKW KEKW") for j in range(40)]
                        burst += [F.yt_msg(f"c{j}", wb + 0.5, name=f"c{j}", text="clip it") for j in range(3)]
                        burst += [F.yt_msg("bad-1", wb - bsz, name="rude", text="delete me")]
                        yt.push(vid, burst)
                    if 3 + k <= YT_BURST + 3 < 4 + k:
                        yt.push(vid, [{"markChatItemAsDeletedAction": {"targetItemId": "bad-1"}}])
                    k += 1
                feed_stop.wait(0.1)
        th = threading.Thread(target=feed, daemon=True)
        th.start()
        slug = new_slug("yte2e")
        with _env(YTA_LIVE_HLS_URL=hls.url(), YTA_LIVE_META_FILE=os.path.join(TMP, "ytmeta", "{login}.json")):
            start_watch(slug, login, request=True, before=8, after=10, max_h=1, site="youtube")
        w = LW.wjson(slug)
        ok(w.get("site") == "youtube" and w.get("login") == login and w.get("url") == "https://www.youtube.com/@yte2e/live",
           f"a YouTube watch: watch.json site youtube, the @handle, its /live page ({w.get('url')})")
        clip = wait_for(lambda: next((m for m in (LW._rj(LW.P(slug, "moments_live.json"), {}) or {}).get("moments") or [] if m.get("clip")),
                                     None), YT_BURST + 70)
        took = time.time() - (t0 + YT_BURST)
        ok(clip and took <= 60.0, f"YouTube's chat burst became a moment and its clip exists {took:.0f} s after the burst's second (<= 60 s)")
        if clip:
            wh = LC.probe_wh(LW.P(slug, clip["clip"])) if os.path.exists(LW.P(slug, clip["clip"])) else None
            ok(any(c["k"] == "emote" for c in clip.get("chips") or []) and any(c["k"] == "call" for c in clip.get("chips") or [])
               and wh == (1080, 1920), f"its chips (chat, emotes, 'clip it') + the 1080x1920 quick clip ({clip.get('chips')}, {wh})")
        b = LW.beat(slug)
        ok(b and b.get("state") in ("recording", "reconnecting") and (b.get("chat") or {}).get("n", 0) > 0,
           f"beat.json: recording, the chat read ({(b.get('chat') or {}).get('n')} messages)")
        idx = [json.loads(x) for x in open(LW.P(slug, "rec", "index.jsonl"), encoding="utf-8") if x.strip()]
        ok(idx and all(x.get("pdt") for x in idx), f"every recorded segment carries its PROGRAM-DATE-TIME ({len(idx)} segments)")
        st = "\n".join(LW.status_lines(slug))
        ok("youtube.com/@yte2e" in st and "VERDICT: running, not stuck" in st, "livewatch status: youtube.com/@yte2e + running, not stuck")
        from app import livewatch_api as LA                   # (the page picks YouTube's own words by it - the real live test, 2026-11-18)
        ok(LA.view(LW.wjson(slug)).get("site") == "youtube", "GET /api/live: a YouTube watch's entry says site youtube (the page's YouTube words)")
        pid = w.get("pid") or LW.wjson(slug).get("pid")
        LW.stop(slug, say=lambda x: None)
        wait_for(lambda: not alive(pid) or None, 30)
        j = json.load(open(LW.P(slug, "job.json"), encoding="utf-8"))
        o = j.get("options") or {}
        ok(j["status"] == "waiting" and (j.get("source") or {}).get("site") == "youtube" and (o.get("source_live") or {}).get("site") == "youtube"
           and (o.get("source_live") or {}).get("url") == "https://www.youtube.com/@yte2e/live" and (o.get("source_live") or {}).get("rec_s"),
           "the stream end -> a stream request 'waiting' (source.site youtube, source_live: the channel's /live link + rec_s)")
        chat = json.load(open(LW.P(slug, "chat.json"), encoding="utf-8"))["messages"]
        cl = S.Clock.load(LW.P(slug, "rec"))
        want_t, _ = cl.rec_of_wall(wb)
        kek = [m for m in chat if m["msg"] == "KEKW KEKW"]
        ok(kek and want_t is not None and all(abs(m["t"] - want_t) <= 0.4 for m in kek[:40]) and not any(m["msg"] == "delete me" for m in chat)
           and not any(m["msg"] == "before the watch" for m in chat) and all(set(m) == {"t", "name", "msg"} for m in chat),
           f"chat.json: the burst on the rec clock ({kek[0]['t'] if kek else None} vs {want_t}), a deleted message out, the page's older "
           f"batch out, t / name / msg only")
        rc, out = py("-m", "app.podcast", "show", slug, timeout=60)
        ok("LIVE: recorded live from youtube.com/@yte2e/live" in out, "app.podcast show: 'LIVE: recorded live from youtube.com/@yte2e/live'")
        ok(not [r for r in yt.reqs if r[1] == "POST" and r[2] != "/youtubei/v1/live_chat/get_live_chat"],
           "the watch only read YouTube (the chat page + get_live_chat): no other request, no post")
    finally:
        feed_stop.set()
        hls.close()


# ============================================================================================ 14. isolation
def s14_isolation():
    section("14. isolation")
    refused = []
    for s in SLUGS:
        f = os.path.join(LW.PROJ, s, "live", "net_refused.txt")
        if os.path.exists(f):
            refused += open(f, encoding="utf-8").read().split()
    f = os.path.join(LW.PROJ, ".live_brain_net_refused.txt")
    if os.path.exists(f):
        refused += open(f, encoding="utf-8").read().split()
        os.remove(f)
    ok(not NET and not refused, f"no connection out of this PC - in this test and in every child (refused: {NET + refused})")


def cleanup():
    from studio import livebrain
    with open(os.path.join(LW.PROJ, ".live_brain.stop"), "w") as fh:
        fh.write("selftest")
    bp = livebrain.running()
    if bp:
        PIDS.add(int(bp))
        wait_for(lambda: not livebrain.running() or None, 15)
    for s in list(SLUGS):
        p = LW.wjson(s).get("pid") if os.path.isfile(os.path.join(LW.PROJ, s, "live", "watch.json")) else None
        if p:
            PIDS.add(int(p))
    PIDS.discard(os.getpid())                             # (never this test itself - a unit check may have written its own pid)
    left = [p for p in PIDS if p and alive(p)]
    for p in left:
        LW._kill_tree(p)
    time.sleep(1.0)
    still = [p for p in PIDS if p and alive(p)]
    for s in list(SLUGS):
        shutil.rmtree(os.path.join(LW.PROJ, s), ignore_errors=True)
    for f in (".live_brain.stop", ".live_brain.json", ".live_brain.lock", ".live_brain.spawn"):
        try:
            os.remove(os.path.join(LW.PROJ, f))
        except OSError:
            pass
    shutil.rmtree(TMP, ignore_errors=True)
    return left, still


def main():
    t_all = time.time()
    left = still = []
    only = set(sys.argv[sys.argv.index("--only") + 1].split(",")) if "--only" in sys.argv else None   # (development: --only 1,2,3)
    want = lambda n: only is None or str(n) in only                                                     # noqa: E731
    def run_section(n, fn, *a):                           # (a section that crashes - an Exception, or a SystemExit from the code
        try:                                              #  it tests - is one failed check: the sections after it still run)
            fn(*a)
        except (Exception, SystemExit):                   # noqa: BLE001
            traceback.print_exc()
            ok(False, f"section {n}: the test itself crashed")
    try:
        for n, fn in ((1, s1_static), (2, s2_parse), (3, s3_units), (16, s16_review)):
            if want(n):
                run_section(n, fn)
        media = F.make_media(os.path.join(TMP, "media")) if any(want(n) for n in (4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 15, 17, 18, 19)) \
            else None
        for n, fn in ((4, s4_irc), (5, s5_recorder), (6, s6_cuts), (7, s7_e2e), (8, s8_multi), (9, s9_crash), (10, s10_limits),
                      (11, s11_audio)):
            if want(n):
                run_section(n, fn, media) if n not in (4, 6) else run_section(n, fn)
        for n in (12, 13, 15, 17, 18, 19):                # (GTA 6 Stream Farm: parts B and C; 15: the page's API; 17: the verifier's;
            #                                               18: the first real live test's findings; 19: YouTube Live, locked)
            fn = globals().get(f"s{n}")
            if fn and want(n):
                run_section(n, fn, media)
        s14_isolation()
    except Exception:                                     # noqa: BLE001
        traceback.print_exc()
        FAILS.append("the test itself crashed")
    finally:
        left, still = cleanup()
    section("cleanup")
    ok(not still, f"every child process ended ({len(left)} were killed at the end{': ' + str(still) if still else ''})")
    ok(not any(os.path.isdir(os.path.join(LW.PROJ, s)) for s in SLUGS) and not os.path.isdir(TMP), "zz-lw-* projects and the temp folder removed")
    print(f"\n{time.time() - t_all:.0f} s")
    if FAILS:
        print(f"FAILED {len(FAILS)} of {N[0]} checks:")
        for f in FAILS:
            print("  - " + f)
        sys.exit(1)
    print(f"ALL OK ({N[0]} checks)")


if __name__ == "__main__":
    main()
