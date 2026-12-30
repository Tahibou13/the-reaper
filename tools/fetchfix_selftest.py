"""The 2026-10-25 fetch fixes (a member's report: clips at 3-19 KiB/s through her proxies, a silent fetch, a student slide that
passed, a lane login lost on `import --replace`, a lane login that was the home account, Avast) - a dry run: NO YouTube, no
real proxy. A local HTTP "googlevideo" serves a DASH-like fragmented MP4 made here with ffmpeg and paces every request without
an end (or over 10 MB) like YouTube does; a local fake proxy with a login sits behind the real studio.netproxy relay; .env /
.lanes / cookies / projects are temp copies. Real ffmpeg, real yt-dlp networking (to 127.0.0.1 only), real OpenCV.

  .venv\\Scripts\\python.exe tools\\fetchfix_selftest.py        -> "ALL OK (N checks)" or the first failed check

What it walks through (+ the 2026-10-26 review fixes: a stream that goes silent / trickles is "too slow" in seconds and never
reaches the slow path, whose ffmpeg now has a stall timeout; the cut frame for frame on a 24 fps stream; the slow path's KiB/s
without the lookup; a bot check never asked again the slower way; `set` keeps a lane's login; code screens kept for hacker
lines; gradient slides caught; 5-digit codes tried last; a refused deck downloaded once per run; a redo's progress lines; and
Papa Tahibou TALL's 2026-10-26 decision on shared logins: one spare Google account on several lanes is ALLOWED (`cookies` and AdsPower
--cookies, one calm INFO line; only the home account is refused), every lane sends its OWN login file (checked in the cookies
fetch / with_lane_login / apply / rushes / the test really hand over - nothing blanked), status and the page's box show an INFO
line (never PROBLEM), and a lane that FAILS while it shares its login gets ONE hint per run - test / Test all, rushes, fetch,
linkdl - never a working lane, never a lane with its own account; ship review: a refreshed gateway session list keeps every
lane's login (in order / by user name), a login no new session could be given is kept in .lanes/lost/ and said with the way back
(import / status / the page's box) until it is given back, removed or 30 days old; the home internet throttled = YouTube off for
10 min, never the whole run, and with `direct on` the run moves to a free proxy lane):
the byte-range window (bounded <= 8 MB requests only, frame-exact against a cut of the whole stream,
fast where one open request is paced), ffmpeg's bounded requests (when this ffmpeg has them) and the yt-dlp section options, the
same through a proxy lane (relay + login), fetch's fast path through the lane (byte ranges, then ffmpeg for a non-mp4 stream), a
throttled IP (TooSlow in seconds, never the slow path's second download, 3 in a row = the lane set aside / YouTube skipped), the
slow path's options (video only, stream copy, bounded ffmpeg), the live footage bar (moves inside a shot, never backwards, every
shot counted) and line-buffered console output, a whole dry fetch run through the real shot loop (a fake search with the reported
"DET30053" title and a slide deck under a normal title: both refused, the real clip taken, one flushed line per try with the
piece's speed), the rushes bar inside a whole film, the title rules (the reported "DET30053" title, lectures / student / semester,
3-4 digit codes tried last, the line's own words allowed) and the slide check (made-up slides caught, the shipped library clips
and moving textures never), lane logins kept on `import --replace` / a re-paste / a changed password, `cookies <n> off` removing
the right file, the home account refused in plain words (status / test / fetch warn, test makes no YouTube call), the trust store
loaded once on every YouTube path, and no proxy password or cookie value in any line or error.
2026-10-30, a SOCKS5 lane (some providers sell only SOCKS5): a local fake SOCKS5 proxy with a login behind the real relay - read /
saved / masked (page box, `set`, a seller's row with a SOCKS5 column, AdsPower), check()'s own handshake, byte ranges and ffmpeg
through the relay, urlopen / requests, Test / Test all saying "works", and the words for each way one fails (a refused login -
its auth reply or reply 1 -, a missing password / login, replies 2-5, a dead / silent / closing port, an HTTP port saved as
socks5://, a SOCKS5 port saved as http://: "this port speaks SOCKS5").
2026-10-31, footage fetch speed: the byte-range window checked for cuts / a talking head BEFORE its CPU re-encode - a cut window
refused with no encode at all (never the URL / the slower way), a window clean only further in cut ONCE there (frame for frame
today's encode + trim), a clean window the very same clip as before, no .win.mp4 ever left, and the piece line's seconds.
2026-11-22, a NESTED segment index (run last, on a direct connection): the made stream's fragments under a hierarchical sidx (each
part's box before its fragments), a clustered one (every box first) and a daisy chain - every entry maps to that fragment's bytes, a
window across two parts deep in the video is frame-exact against a cut of the whole stream with no index box copied in, only the
boxes that cover it are read; an index that does not add up (a count that does not fill its box, version 2, a nested entry that
points at a moof, past the stream's end, overlapping parts, a nested box that starts / lasts other than its parent says, entries
shifted into a fragment, a chain past SIDX_MAX) is refused with its reason and nothing written; fetch's cut and the channel Reaper's
windows the same way.
2026-11-26, bug mwtw83fo - the Shorts downloads (studio.shorts source, studio.shorts_reverse: a competitor short and its candidate
originals): a YouTube link whose player clients ALL answer "Requested format is not available" is tried ONCE more with yt-dlp's
default players inside the same YouTube lock + lane - the same proxy, login, format, length and info_only, the failed try's part gone
first, RETRY_GAP_S later; a TikTok / X link, any other error and a retry that fails too: exactly as before."""
import glob, io, json, os, re, shutil, socket, subprocess, sys, tempfile, threading, time, types
from urllib.parse import urlsplit, parse_qs

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
os.chdir(ROOT)
TMP = tempfile.mkdtemp(prefix="fetchfix_selftest_")
for k in ("YTA_PROXY", "YTA_PROXIES", "YTA_LANES_DIRECT", "YTA_MAX_LANES", "YTA_LANES_COOKIES", "YTA_NO_RANGES", "http_proxy",
          "HTTP_PROXY", "https_proxy", "HTTPS_PROXY"):
    os.environ.pop(k, None)                                     # the member's own settings never leak into the dry run
os.environ["YTA_NO_GATE"] = "1"                                 # no SigLIP download / load here (the pixel slide test runs)
os.environ["YTA_NO_OVERLAY"] = "1"                              # (ffmpeg test patterns carry their own counter text: the overlay
                                                                # check has its own suite, tools/overlay_selftest.py)
os.environ["YTA_NO_NVENC"] = "1"                                # the same encoder on every PC
os.environ["NO_PROXY"] = os.environ["no_proxy"] = ""
os.makedirs(os.path.join(TMP, "tmp"))
tempfile.tempdir = os.path.join(TMP, "tmp")
N = [0]
SECRET_PW, SECRET_SID, SECRET_SID2 = "fakePassW0rd", "fakeSIDvalueHOME123456", "fakeSIDvalueSPARE987654"


def ok(cond, what):
    N[0] += 1
    if not cond:
        raise SystemExit(f"FAILED: {what}")
    print(f"  ok  {what}")


def raises(fn, kind=Exception):
    try:
        fn()
    except kind as e:
        ERRS.append(str(e))
        return e
    return None


def ff(*a, check=True):
    return subprocess.run(["ffmpeg", "-v", "error", "-y", *a], capture_output=True, text=True, check=check)


def frames(p, w=160, h=90):
    import numpy as np
    b = subprocess.run(["ffmpeg", "-v", "error", "-i", p, "-vf", f"scale={w}:{h}", "-f", "rawvideo", "-pix_fmt", "gray", "-"],
                       capture_output=True).stdout
    return np.frombuffer(b, np.uint8).reshape(-1, h, w).astype(int)


# ------------------------------------------------------------------ nested segment indexes (2026-11-22): sidx boxes made here
def _sidx_box(ts, ept, first, refs, ver=0, count=None):
    """a sidx box (ISO BMFF 8.16.3): refs = [(reference_type, size, duration)], every one starting with a key frame; count = a
    wrong 16-bit count on purpose"""
    w = 4 if ver == 0 else 8
    body = bytes([ver, 0, 0, 0]) + (1).to_bytes(4, "big") + ts.to_bytes(4, "big") + ept.to_bytes(w, "big") + first.to_bytes(w, "big")
    body += (0).to_bytes(2, "big") + (len(refs) if count is None else count).to_bytes(2, "big")
    for t, s, d in refs:
        body += ((t << 31) | s).to_bytes(4, "big") + d.to_bytes(4, "big") + (0x90000000).to_bytes(4, "big")
    return (8 + len(body)).to_bytes(4, "big") + b"sidx" + body


def _flat_parts(path):
    """an ffmpeg global-sidx mp4 -> (init = ftyp + moov, timescale, earliest presentation time, [(fragment bytes, duration)], tail)"""
    b = open(path, "rb").read()
    u = lambda i, n=4: int.from_bytes(b[i:i + n], "big")      # noqa: E731
    i = 0
    while b[i + 4:i + 8] != b"sidx":
        i += u(i)
    sz, ver, ts = u(i), b[i + 8], u(i + 16)
    w = 4 if ver == 0 else 8
    ept, first, p = u(i + 20, w), u(i + 20 + w, w), i + 24 + 2 * w
    frags, off = [], i + sz + first
    for k in range(u(p - 2, 2)):
        a, d = u(p + 12 * k), u(p + 12 * k + 4)
        frags.append((b[off:off + (a & 0x7FFFFFFF)], d))
        off += a & 0x7FFFFFFF
    return b[:i], ts, ept, frags, b[off:]


def _nested(parts, how, per=5, bad=None):
    """the same fragments under a NESTED index: how = "hier" (a top box of type-1 entries, each part's own box right before its
    fragments), "clustered" (every part's box first, then all the fragments), "daisy" (each box: its fragments + a last entry
    pointing at the next box). bad = a mistake on purpose in part 5 (40-50 s, the one a window at 47 s reads): "start" (its box
    starts 1 tick late), "lasts" (it lasts 1 tick longer than its parent says); "overlap" (clustered: part 6's fragments start
    inside part 5's). -> (the file's bytes, the byte position of every part's box)"""
    init, ts, ept, frags, tail = parts
    groups = [frags[k:k + per] for k in range(0, len(frags), per)]
    durs = [sum(d for _, d in g) for g in groups]
    media = [b"".join(f for f, _ in g) for g in groups]

    def part(k, first=0, extra=()):
        refs = [(0, len(f), d) for f, d in groups[k]] + list(extra)
        if bad == "lasts" and k == 4:
            refs[0] = (0, refs[0][1], refs[0][2] + 1)
        return _sidx_box(ts, ept + sum(durs[:k]) + (1 if bad == "start" and k == 4 else 0), first, refs)
    if how == "hier":
        boxes = [part(k) for k in range(len(groups))]
        top = _sidx_box(ts, ept, 0, [(1, len(boxes[k]) + len(media[k]), durs[k]) for k in range(len(groups))])
        pos = [len(init) + len(top) + sum(len(boxes[j]) + len(media[j]) for j in range(k)) for k in range(len(groups))]
        return init + top + b"".join(boxes[k] + media[k] for k in range(len(groups))) + tail, pos
    if how == "clustered":
        sizes = [32 + 12 * len(g) for g in groups]
        boxes = [part(k, first=sum(sizes[k + 1:]) + sum(len(m) for m in media[:k]) - (1000 if bad == "overlap" and k == 5 else 0))
                 for k in range(len(groups))]
        top = _sidx_box(ts, ept, 0, [(1, len(boxes[k]), durs[k]) for k in range(len(groups))])
        pos = [len(init) + len(top) + sum(sizes[:k]) for k in range(len(groups))]
        return init + top + b"".join(boxes) + b"".join(media) + tail, pos
    rest, rest_d, pos = b"", 0, []                              # daisy: from the last box back (the entry to the next box carries
    for k in range(len(groups) - 1, -1, -1):                    # the size and the duration of the rest of the chain)
        box = part(k, extra=[(1, len(rest), rest_d)] if rest else [])
        pos = [p + len(box) + len(media[k]) for p in pos]
        pos.insert(0, 0)
        rest, rest_d = box + media[k] + rest, durs[k] + rest_d
    return init + rest + tail, [len(init) + p for p in pos]


# ------------------------------------------------------------------ the fake world: googlevideo + a proxy with a login
VIDEO = os.path.join(TMP, "stream.mp4")
ff("-f", "lavfi", "-i", "testsrc2=size=640x360:rate=30", "-t", "40", "-c:v", "libx264", "-preset", "veryfast", "-g", "150",
   "-keyint_min", "150", "-sc_threshold", "0", "-pix_fmt", "yuv420p", "-movflags", "+frag_keyframe+empty_moov+global_sidx+default_base_moof",
   "-f", "mp4", VIDEO)
SIZE = os.path.getsize(VIDEO)
LOG, PLOG = [], []
MODE = {"pace": 64, "all_slow": False, "status": 200}         # KiB/s for paced requests


FILES = {}                                                      # /<name>/videoplayback -> a file (default: VIDEO)


def _serve(s):
    try:
        while True:
            buf = b""
            while b"\r\n\r\n" not in buf:
                d = s.recv(4096)
                if not d:
                    return
                buf += d
            head = buf.split(b"\r\n\r\n")[0].decode("latin-1").split("\r\n")
            target = head[0].split(" ")[1]
            hd = {l.split(":", 1)[0].lower(): l.split(":", 1)[1].strip() for l in head[1:] if ":" in l}
            u = urlsplit(target)
            q = parse_qs(u.query)
            path = FILES.get(u.path.strip("/").split("/")[0], VIDEO)
            size = os.path.getsize(path)
            if MODE["status"] != 200:                # (logged BEFORE the answer: the client checks LOG the moment it has the
                LOG.append({"asked": "refused", "open": False, "sent": 0})   # 403 - logged after, a slow PC counted 0: a flaky FAIL)
                s.sendall(f"HTTP/1.1 {MODE['status']} Forbidden\r\nContent-Length: 0\r\n\r\n".encode())
                continue
            a, b, open_end = 0, size - 1, True
            if "range" in q:
                a, b = (int(x) for x in q["range"][0].split("-")); open_end = False; st, ex = "200 OK", ""
            elif "range" in hd:
                m = re.match(r"bytes=(\d+)-(\d*)", hd["range"])
                a = int(m.group(1)); b = int(m.group(2)) if m.group(2) else size - 1; open_end = not m.group(2)
                st, ex = "206 Partial Content", f"Content-Range: bytes {a}-{b}/{size}\r\n"
            else:
                st, ex = "200 OK", ""
            b = min(b, size - 1)
            n = max(0, b - a + 1)
            paced = MODE["all_slow"] or open_end or n > (10 << 20)
            s.sendall(f"HTTP/1.1 {st}\r\nContent-Type: video/mp4\r\nAccept-Ranges: bytes\r\n{ex}Content-Length: {n}\r\n"
                      f"Connection: keep-alive\r\n\r\n".encode())
            sent, t0 = 0, time.time()
            rec = {"asked": hd.get("range") or (q.get("range") or ["-"])[0], "open": open_end, "n": n, "sent": 0, "paced": paced}
            LOG.append(rec)
            with open(path, "rb") as f:
                f.seek(a)
                while sent < n:
                    if MODE.get("stall") is not None and sent >= MODE["stall"]:
                        while MODE.get("stall") is not None:      # silent (connection open) until the test switches it off
                            time.sleep(0.2)
                        break
                    c = f.read(min(256 if MODE.get("trickle") else 16384, n - sent))
                    s.sendall(c); sent += len(c); rec["sent"] = sent
                    if MODE.get("trickle"):                       # B/s from the first byte (the index request too)
                        dt = sent / MODE["trickle"] - (time.time() - t0)
                        if dt > 0:
                            time.sleep(dt)
                    elif paced and sent > (64 << 10):
                        dt = sent / 1024 / MODE["pace"] - (time.time() - t0)
                        if dt > 0:
                            time.sleep(dt)
    except OSError:
        pass
    finally:
        try:
            s.close()
        except OSError:
            pass


def _listen(handler):
    srv = socket.socket(); srv.bind(("127.0.0.1", 0)); srv.listen(32)

    def loop():
        while True:
            try:
                c, _ = srv.accept()
            except OSError:
                return
            threading.Thread(target=handler, args=(c,), daemon=True).start()
    threading.Thread(target=loop, daemon=True).start()
    return srv.getsockname()[1]


import base64                                                   # noqa: E402
AUTH = "Basic " + base64.b64encode(f"fakeuser:{SECRET_PW}".encode()).decode()


def _pipe(a, b):
    try:
        while True:
            d = a.recv(65536)
            if not d:
                break
            b.sendall(d)
    except OSError:
        pass
    finally:
        for x in (a, b):
            try:
                x.shutdown(2)
            except OSError:
                pass


def _shut(*socks):
    for x in socks:
        try:
            if x is not None:
                x.shutdown(2)
        except OSError:
            pass


def _back(s, c, cur):
    """an origin's answers back to the client, one response at a time and as the bytes come (pacing / stalls / trickles reach
    the client unchanged). A response to a request that said "Connection: close" ends the client's connection after its last
    byte - a real proxy's keep-alive rule (RFC 9112 9.6), which the relay's one-request-per-connection fix (06d8155) relies on.
    The origin closing ends it too."""
    buf = b""
    try:
        while True:
            while b"\r\n\r\n" not in buf:
                d = s.recv(65536)
                if not d:
                    return
                buf += d
            head, buf = buf.split(b"\r\n\r\n", 1)
            c.sendall(head + b"\r\n\r\n")
            hd = {l.split(":", 1)[0].lower(): l.split(":", 1)[1].strip()
                  for l in head.decode("latin-1").split("\r\n")[1:] if ":" in l}
            method, closing = cur["q"].pop(0) if cur["q"] else ("GET", False)
            n = 0 if method == "HEAD" else int(hd["content-length"]) if "content-length" in hd else None
            if n is None:                                         # no length: until the origin closes (as before)
                if buf:
                    c.sendall(buf)
                while True:
                    d = s.recv(65536)
                    if not d:
                        return
                    c.sendall(d)
            while n > 0:
                if not buf:
                    buf = s.recv(65536)
                    if not buf:
                        return
                k = min(n, len(buf))
                c.sendall(buf[:k]); buf, n = buf[k:], n - k
            if closing or hd.get("connection", "").lower() == "close":
                return
    except OSError:
        pass
    finally:
        if cur.get("up") is s:
            _shut(c, s)


def _proxy(c):
    """a proxy that wants a login: CONNECT tunnels; absolute-URL requests (http://) forwarded one by one, and EVERY request of a
    kept-alive (HTTP/1.1) connection must carry Proxy-Authorization - like a real proxy (and web_proxy_selftest's PA). The old
    fake checked a connection's first request only and piped the rest: a relay that adds the login to the first request only
    (e99cab7's) passed here, and bug mwcqjwv6 was found by a member instead. PLOG: one entry per request (nth = on its connection)."""
    buf, cur = b"", {"up": None, "port": None, "q": [], "k": 0}
    try:
        while True:
            while b"\r\n\r\n" not in buf:
                d = c.recv(65536)
                if not d:
                    return
                buf += d
            raw, buf = buf.split(b"\r\n\r\n", 1)
            head = raw.decode("latin-1").split("\r\n")
            hd = {l.split(":", 1)[0].lower(): l.split(":", 1)[1].strip() for l in head[1:] if ":" in l}
            method, target = head[0].split(" ")[:2]
            cur["k"] += 1
            PLOG.append({"method": method, "auth": hd.get("proxy-authorization") == AUTH, "nth": cur["k"]})
            if hd.get("proxy-authorization") != AUTH:
                c.sendall(b"HTTP/1.1 407 Proxy Authentication Required\r\nContent-Length: 0\r\nConnection: close\r\n\r\n")
                return
            if method == "CONNECT":
                host, port = target.rsplit(":", 1)
                s = socket.create_connection(("127.0.0.1", int(port)))
                c.sendall(b"HTTP/1.1 200 Connection established\r\n\r\n")
                if buf:
                    s.sendall(buf)
                threading.Thread(target=_pipe, args=(s, c), daemon=True).start()
                _pipe(c, s)
                return
            n = int(hd.get("content-length") or 0)               # a request body (GETs: none)
            while len(buf) < n:
                d = c.recv(65536)
                if not d:
                    return
                buf += d
            body, buf = buf[:n], buf[n:]
            port = urlsplit(target).port
            if cur["up"] is None or cur["port"] != port:          # this connection's origin (another origin: a new one)
                old, cur["up"], cur["port"] = cur["up"], socket.create_connection(("127.0.0.1", port)), port
                _shut(old)
                threading.Thread(target=_back, args=(cur["up"], c, cur), daemon=True).start()
            cur["q"].append((method, hd.get("connection", "").lower() == "close"))
            cur["up"].sendall(raw + b"\r\n\r\n" + body)
    except OSError:
        pass
    finally:
        _shut(cur["up"], c)


def _rx(c, n):
    b = b""
    while len(b) < n:
        d = c.recv(n - len(b))
        if not d:
            raise ConnectionError("closed")
        b += d
    return b


def _head(c):
    buf = b""
    while b"\r\n\r\n" not in buf:
        d = c.recv(4096)
        if not d:
            break
        buf += d
    return buf


S5LOG, S5 = [], {}                                              # every SOCKS5 handshake the fake saw; how it behaves now


def _socks5(c):
    """a SOCKS5 proxy (RFC 1928 + 1929) that wants the login fakeuser / SECRET_PW: CONNECT to any name or IP -> this PC's port of
    that number (the fake googlevideo); port 443 (check()'s www.youtube.com) just opens; the IP site's port is answered by its
    "exit" (203.0.113.77). S: "reply" = refuse every CONNECT with that RFC 1928 code, "open" = no login wanted (an IP-whitelist
    proxy), "http" = what it answers an HTTP CONNECT ("x05": \\x05\\xff like microsocks, "close": nothing)"""
    rec = {}
    S5LOG.append(rec)
    try:
        c.settimeout(10)
        if c.recv(1) != b"\x05":                                # an HTTP CONNECT / GET: a SOCKS5 port saved as http://
            rec["http"] = True
            _head(c)                                            # read it all (closing on unread bytes would be a reset)
            if S5.get("http") != "close":
                c.sendall(b"\x05\xff")
            return
        rec["methods"] = list(_rx(c, _rx(c, 1)[0]))
        if S5.get("open"):
            c.sendall(b"\x05\x00")
        elif 2 not in rec["methods"]:
            c.sendall(b"\x05\xff")
            return
        else:
            c.sendall(b"\x05\x02")
            _rx(c, 1)
            user, pw = _rx(c, _rx(c, 1)[0]).decode(), _rx(c, _rx(c, 1)[0]).decode()
            rec["login"] = user == "fakeuser" and pw == SECRET_PW
            c.sendall(b"\x01\x00" if rec["login"] else b"\x01\x01")
            if not rec["login"]:
                return
        _, _, _, at = _rx(c, 4)
        dest = (socket.inet_ntoa(_rx(c, 4)) if at == 1 else _rx(c, _rx(c, 1)[0]).decode() if at == 3 else
                socket.inet_ntop(socket.AF_INET6, _rx(c, 16)))
        port = int.from_bytes(_rx(c, 2), "big")
        rec.update(atyp=at, dest=dest, port=port)
        if S5.get("reply"):
            c.sendall(bytes([5, S5["reply"], 0, 1, 0, 0, 0, 0, 0, 0]))
            return
        okr = b"\x05\x00\x00\x01\x7f\x00\x00\x01" + port.to_bytes(2, "big")
        if port in (443, IPPORT):
            c.sendall(okr)
            if port == IPPORT and _head(c):                     # the IP site, seen from the proxy's exit
                c.sendall(b"HTTP/1.1 200 OK\r\nContent-Length: 13\r\nConnection: close\r\n\r\n203.0.113.77\n")
            return
        s = socket.create_connection(("127.0.0.1", port))
        c.sendall(okr)
        threading.Thread(target=_pipe, args=(s, c), daemon=True).start()
        _pipe(c, s)
    except OSError:
        pass
    finally:
        try:
            c.close()
        except OSError:
            pass


def _ipsite(c):
    """an IP-check site: the IP it sees without a proxy"""
    try:
        if _head(c):
            c.sendall(b"HTTP/1.1 200 OK\r\nContent-Length: 13\r\nConnection: close\r\n\r\n198.51.100.1\n")
    except OSError:
        pass
    finally:
        c.close()


def _http400(c):
    """an HTTP proxy port that answers anything it can't read with 400 at once"""
    try:
        c.recv(4096)
        c.sendall(b"HTTP/1.1 400 Bad Request\r\nContent-Length: 0\r\nConnection: close\r\n\r\n")
    except OSError:
        pass
    finally:
        c.close()


def _silent(c):
    time.sleep(30)                                              # accepts, never answers
    c.close()


def _closer(c):
    c.close()                                                   # accepts, closes at once (no SOCKS5, no HTTP)


SPORT, PPORT = _listen(_serve), _listen(_proxy)
S5PORT, IPPORT, H400PORT, SILENTPORT, CLOSEPORT = (_listen(_socks5), _listen(_ipsite), _listen(_http400), _listen(_silent),
                                                    _listen(_closer))
_free = socket.socket(); _free.bind(("127.0.0.1", 0)); DEADPORT = _free.getsockname()[1]; _free.close()     # nothing listens there
URL = f"http://127.0.0.1:{SPORT}/videoplayback?itag=137&expire=1"
FMT = {"url": URL, "protocol": "http", "ext": "mp4", "filesize": SIZE, "http_headers": {"User-Agent": "selftest"}, "vcodec": "avc1",
       "license": "Creative Commons Attribution license (reuse allowed)", "title": "Fake power lines"}
PROXY = f"http://fakeuser:{SECRET_PW}@127.0.0.1:{PPORT}"

from studio import netproxy, ytrange as R, fetch, gate as G, progress   # noqa: E402
import yt_dlp                                                    # noqa: E402

ENV, LANES = os.path.join(TMP, ".env"), os.path.join(TMP, ".lanes")
netproxy.ENV_FILE, netproxy.LANE_DIR, netproxy.ROOT = ENV, LANES, TMP
SAID, EVERY, ERRS = [], [], []                                 # this part's lines / every line of the run / every error text
_say = netproxy.say
netproxy.say = lambda *a: (SAID.append(" ".join(map(str, a))), EVERY.append(" ".join(map(str, a))), _say(*a))


def env(*lines):
    open(ENV, "w", encoding="utf-8").write("\n".join(lines) + "\n")
    netproxy._STATE.clear()


def ydl():
    return yt_dlp.YoutubeDL(netproxy.apply({"quiet": True, "no_warnings": True, "socket_timeout": 15}))


try:
    # ---------------------------------------------------------------- 1. byte ranges
    print("byte ranges (studio.ytrange):")
    env()
    LOG.clear()
    m = R.Meter()
    t = time.time()
    with ydl() as y:
        got = R.window(y, FMT, 17.3, 6.0, os.path.join(TMP, "win.mp4"), m)
    secs = time.time() - t
    ok(got is not None and got[0] <= 17.3 < got[1] and got[1] >= 23.3, f"the window's fragments cover 17.3-23.3 s (got {got[0]:.2f}-{got[1]:.2f})")
    ok(LOG and all(not r["open"] and r["n"] <= R.CHUNK for r in LOG), f"only bounded requests of <= 8 MB ({len(LOG)} requests, none open-ended)")
    ok(got[2] < SIZE * 0.5, f"only the window's bytes came down ({got[2] / 2 ** 20:.1f} of {SIZE / 2 ** 20:.1f} MB)")
    ok(secs < 5 and m.kibs() > 4 * MODE["pace"], f"fast where one open request is paced to {MODE['pace']} KiB/s: {m.kibs():,.0f} KiB/s in {secs:.2f} s")
    ff("-ss", f"{17.3 - got[0]:.3f}", "-t", "6", "-i", os.path.join(TMP, "win.mp4"), "-an", "-c:v", "libx264", "-preset", "veryfast",
       "-pix_fmt", "yuv420p", os.path.join(TMP, "cut_win.mp4"))
    ff("-ss", "17.3", "-t", "6", "-i", VIDEO, "-an", "-c:v", "libx264", "-preset", "veryfast", "-pix_fmt", "yuv420p", os.path.join(TMP, "cut_ref.mp4"))
    import numpy as np
    a, r = frames(os.path.join(TMP, "cut_win.mp4")), frames(os.path.join(TMP, "cut_ref.mp4"))
    diff = float(np.mean([np.abs(a[i] - r[i]).mean() for i in range(min(len(a), len(r)))]))
    ok(len(a) == len(r) and diff < 1.0, f"the cut is frame-exact against a cut of the whole stream ({len(a)} frames, mean diff {diff:.2f})")
    # fetch's own cut where a fragment starts between whole seconds (24 fps, a key frame every 49 frames = every 2.0417 s) and
    # `start` sits exactly on a frame: the offset had 3 decimals and dropped that frame (every frame one late)
    FILES["s24"] = os.path.join(TMP, "s24.mp4")
    ff("-f", "lavfi", "-i", "testsrc2=size=640x360:rate=24", "-t", "30", "-c:v", "libx264", "-preset", "veryfast", "-g", "49",
       "-keyint_min", "49", "-sc_threshold", "0", "-pix_fmt", "yuv420p", "-movflags",
       "+frag_keyframe+empty_moov+global_sidx+default_base_moof", "-f", "mp4", FILES["s24"])
    I24 = dict(FMT, url=f"http://127.0.0.1:{SPORT}/s24/videoplayback?itag=137", filesize=os.path.getsize(FILES["s24"]), duration=30.0)
    ok(fetch._range_cut(I24, os.path.join(TMP, "rc24.mp4"), 12.0, 4.0), "a 24 fps stream with fragments every 2.0417 s: cut from byte ranges")
    ff("-ss", "12.00", "-t", "4.00", "-i", FILES["s24"], "-an", "-c:v", "libx264", "-preset", "veryfast", "-pix_fmt", "yuv420p",
       os.path.join(TMP, "ref24.mp4"))
    a, r = frames(os.path.join(TMP, "rc24.mp4")), frames(os.path.join(TMP, "ref24.mp4"))
    n24 = min(len(a), len(r)) - 2
    d0 = float(np.mean([np.abs(a[i] - r[i]).mean() for i in range(n24)]))
    d1 = float(np.mean([np.abs(a[i] - r[i + 1]).mean() for i in range(n24)]))
    ok(len(a) == len(r) and d0 < 1.0 < d1, f"...frame for frame: the frame on `start` is the first one (mean diff {d0:.2f}, one frame off {d1:.2f})")
    ok(R.refused(Exception("HTTP Error 403: Forbidden")) and R.refused(Exception("Sign in to confirm you're not a bot"))
       and not R.refused(Exception("timed out")), "403 / 429 / bot check = refused (never asked again), a timeout is retried")
    MODE["status"] = 403
    e = raises(lambda: R.get(yt_dlp.YoutubeDL({"quiet": True}), FMT, 0, 1000))
    MODE["status"] = 200
    ok(e is not None and sum(1 for x in LOG if x["asked"] == "refused") == 1, "a refused range is asked ONCE (no retry into a refusal)")

    # ---------------------------------------------------------------- 2. ffmpeg's bounded requests
    print("ffmpeg reading a stream URL:")
    have = "request_size" in subprocess.run(["ffmpeg", "-hide_banner", "-h", "protocol=http"], capture_output=True, text=True).stdout
    args = R.ffmpeg_args()
    ok(bool(args) == have and (not args or args[:2] == ["-request_size", str(R.FF_REQUEST)]),
       "ffmpeg_args() = -request_size 10 MB when this ffmpeg has it, [] when not (an old ffmpeg would refuse the option)")
    real_opts = R._HTTP.get("o")
    R._HTTP["o"] = set()
    STALL = ["-rw_timeout", str(R.STALL_S * 1000000)]
    ok(R.ffmpeg_args() == [] and R.section_opts({"download_ranges": 1})["external_downloader_args"]["ffmpeg_i"] == STALL,
       "an ffmpeg without the option: the old read, only the stall timeout added (every build has -rw_timeout)")
    R._HTTP["o"] = {"request_size", "multiple_requests"}
    o = R.section_opts({"download_ranges": 1})
    ok(o["external_downloader_args"]["ffmpeg_i"] == ["-request_size", str(R.FF_REQUEST), "-multiple_requests", "1", *STALL],
       "yt-dlp section downloads get the bounded requests + a 15 s stall timeout before every -i (external_downloader_args ffmpeg_i)")
    ok(R.section_opts(R.section_opts({}))["external_downloader_args"]["ffmpeg_i"].count("-rw_timeout") == 1, "...added once")
    os.environ["YTA_NO_RANGES"] = "1"
    ok(R.ffmpeg_args() == [] and not R.on() and R.section_opts({})["external_downloader_args"]["ffmpeg_i"] == STALL,
       "YTA_NO_RANGES=1 turns the pieces off (the stall timeout stays)")
    os.environ.pop("YTA_NO_RANGES")
    R._HTTP["o"] = real_opts
    if have:
        LOG.clear(); t = time.time()
        ff(*R.ffmpeg_args(), "-ss", "17.3", "-t", "6", "-i", URL, "-an", "-c", "copy", os.path.join(TMP, "ff_bounded.mp4"))
        fast = time.time() - t
        ok(LOG and all(not r["open"] for r in LOG) and fast < 12, f"with them: only bounded requests, {fast:.1f} s")
        LOG.clear(); t = time.time()
        try:
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", "17.3", "-t", "6", "-i", URL, "-an", "-c", "copy",
                            os.path.join(TMP, "ff_open.mp4")], capture_output=True, timeout=12)
            slow = time.time() - t
        except subprocess.TimeoutExpired:
            slow = 99.0
        ok(any(r["open"] for r in LOG) and slow > 3 * fast, f"without them (the old read): open-ended requests, paced ({slow:.0f} s+ vs {fast:.1f} s)")
    else:
        print("  --  this ffmpeg has no -request_size: the byte-range path above is what keeps clips fast here")

    # ---------------------------------------------------------------- 2b. a stream that goes silent / trickles
    print("a stream that goes silent or trickles (limits shortened: stall 2 s, judge 2 s, budget 6 s):")
    R.STALL_S, R.JUDGE_S, R.PIECE_S = 2, 2, 6
    fetch._LOOK.clear(); fetch._BOT.clear(); fetch._BOT["n"] = 0; fetch._SLOW.clear()
    _lk0, _base0 = fetch._lookup, fetch._yt_base
    slow_path = []
    fetch._yt_base = lambda *a, **k: slow_path.append(1) or _base0(*a, **k)
    try:
        MODE["stall"] = 0                                         # headers, then nothing (the connection stays open)
        fetch._lookup = lambda vid: dict(FMT, duration=40.0)
        t = time.time()
        e = raises(lambda: fetch.yt_download("abcdefghijk", os.path.join(TMP, "stall.mp4"), 12.0, 7.0, 300), R.TooSlow)
        secs = time.time() - t
        ok(e is not None and "stalled" in str(e) and not slow_path and secs < 15,
           f"byte ranges that stall: 'too slow' in {secs:.0f} s - never ffmpeg's fallback, never the slow path's 2nd download ({e})")
        fetch._lookup = lambda vid: dict(FMT, ext="webm")         # not a DASH mp4: ffmpeg reads the URL itself
        t = time.time()
        e = raises(lambda: fetch.yt_download("abcdefghijk", os.path.join(TMP, "stall.mp4"), 12.0, 7.0, 300), R.TooSlow)
        secs = time.time() - t
        ok(e is not None and "stalled" in str(e) and not slow_path and secs < 15, f"ffmpeg on a stream that stalls: 'too slow' in {secs:.0f} s, no slow path")
        MODE["stall"] = 300 << 10                                 # the slow path's own ffmpeg (yt-dlp waits on it with no limit)
        a = R.section_opts({"download_ranges": 1})["external_downloader_args"]["ffmpeg_i"]
        t = time.time()
        try:
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", "12", "-t", "7", *a, "-i", URL, "-c", "copy", os.path.join(TMP, "stall2.mp4")],
                           capture_output=True, timeout=30)
            secs = time.time() - t
        except subprocess.TimeoutExpired:
            secs = 99.0
        ok(secs < 12, f"the slow path's ffmpeg gives up on a silent stream ({secs:.0f} s; it waited for good before)")
        MODE["stall"] = None
        MODE["trickle"] = 512                                     # 0.5 KiB/s from the first byte
        m = R.Meter()
        t = time.time()
        with ydl() as y:
            e = raises(lambda: R.window(y, dict(FMT, duration=40.0), 12.0, 7.0, os.path.join(TMP, "trickle.mp4"), m), R.TooSlow)
        secs = time.time() - t
        ok(e is not None and secs < 8, f"a trickle (0.5 KiB/s) is judged at the judge time, the index request too ({secs:.1f} s: "
                                       f"a 64 KiB read took 2 min before): {e}")
    finally:
        MODE["stall"] = MODE["trickle"] = None
        R.STALL_S, R.JUDGE_S, R.PIECE_S = 15, 20, 150
        fetch._lookup, fetch._yt_base = _lk0, _base0
        fetch._LOOK.clear(); fetch._BOT.clear(); fetch._BOT["n"] = 0; fetch._SLOW.clear()
    ok(R.stalled(TimeoutError("timed out")) and R.stalled(RuntimeError("x")) is False and not R.stalled(Exception("HTTP Error 404")),
       "stalled(): a timeout / broken connection yes, any other error no")

    # ---------------------------------------------------------------- 3. fetch's fast path on a proxy lane
    print("fetch's fast path through a proxy lane (real relay, a proxy with a login):")
    env(f"YTA_PROXY={PROXY}")
    fetch._LOOK.clear(); fetch._BOT.clear(); fetch._BOT["n"] = 0; fetch._SLOW.clear()
    _lookup = fetch._lookup
    INFO = dict(FMT)
    fetch._lookup = lambda vid: INFO
    dest = os.path.join(TMP, "shot_1.mp4")
    with netproxy.run_lane("selftest fetch"):
        LOG.clear(); PLOG.clear(); TOLD = []
        info = fetch._fast_cut("abcdefghijk", dest, 12.0, 7.0, tell=TOLD.append)
        pz = fetch.last_piece()
        ok(info is INFO and os.path.getsize(dest) > 5000 and pz.get("how") == "byte ranges",
           f"the clip came as byte ranges through the lane ({pz.get('mb', 0):.1f} MB, {pz.get('kibs', 0):,.0f} KiB/s)")
        w, h, d = fetch._probe(dest)
        ok(abs(d - 7.0) < 0.15 and h == 360, f"the cut is the window asked for ({d:.2f} s)")
        ok(PLOG and all(p["auth"] for p in PLOG) and LOG and all(not r["open"] for r in LOG),
           f"every request went through the proxy with its login - a kept-alive connection's next one too ({len(PLOG)} requests, "
           f"{sum(1 for p in PLOG if p['nth'] == 1)} connections), all bounded")
        if have:
            INFO2 = dict(FMT, ext="webm")                         # not a DASH mp4: ffmpeg reads the URL itself
            fetch._lookup = lambda vid: INFO2
            LOG.clear(); PLOG.clear()
            fetch._fast_cut("abcdefghijk", dest, 12.0, 7.0)
            pz = fetch.last_piece()
            ok("ffmpeg" in pz.get("how", "") and LOG and all(not r["open"] for r in LOG) and PLOG and all(p["auth"] for p in PLOG),
               f"a stream that is not a DASH mp4: ffmpeg reads it in bounded requests through the lane ({pz.get('how')})")

        # ------------------------------------------------------------ 4. a throttled IP
        print("a throttled IP:")
        R.JUDGE_S, R.PIECE_S = 2, 6
        fetch._lookup = lambda vid: INFO
        MODE["all_slow"], MODE["pace"] = True, 20
        slow_path = []
        _base = fetch._yt_base
        fetch._yt_base = lambda *a, **k: slow_path.append(1) or _base(*a, **k)
        t = time.time()
        e = raises(lambda: fetch.yt_download("abcdefghijk", dest, 12.0, 7.0, 300), R.TooSlow)
        ok(e is not None and time.time() - t < 15 and "KiB/s" in str(e), f"TooSlow in {time.time() - t:.0f} s with the speed in it: {e}")
        ok(not slow_path, "never the slow path's second download of the same window")
        ok(not fetch.slow_note(e) and not fetch.slow_note(e) and fetch.slow_note(e), "the 3rd too-slow piece in a row sets the lane aside")
        ok(netproxy.check() and "throttled" in netproxy.check(), "that proxy lane counts as not working for now (check() says why)")
        ok(any("residential proxy" in s for s in SAID), "said once, in plain words, with what to do")
        MODE["all_slow"], MODE["pace"] = False, 64
        R.JUDGE_S, R.PIECE_S = 20, 150
    netproxy._STATE.clear()
    env()
    fetch._lookup = _lookup
    fetch._BOT.clear(); fetch._BOT["n"] = 0
    for _ in range(3):
        fetch.slow_note(R.TooSlow("x", 9.0))
    e = raises(lambda: fetch._lookup("abcdefghijk"), fetch.YouTubeBlocked)
    ok(e is not None and "9.0 KiB/s" in str(e) and "10 min" in str(e) and fetch._yt_off(),
       "the home internet throttled 3 times: YouTube skipped for 10 min (no call)")
    SAID.clear()
    fetch._BOT["slow"] = (fetch._BOT["slow"][0], time.time() - fetch.HOME_SLOW_S - 1)        # 10 min later
    ok(not fetch._yt_off() and not fetch._BOT.get("slow") and sum("trying YouTube again" in s for s in SAID) == 1,
       "...then YouTube is tried again (a few slow minutes never cost the rest of the video its clips), said once")
    # the home internet as a lane next to a proxy (`direct on`): set aside for 10 min like a proxy - the run moves to the free
    # proxy lane instead of switching YouTube off for the whole run
    env(f"YTA_PROXY={PROXY}", "YTA_LANES_DIRECT=1")
    netproxy._STATE[PROXY] = ("", time.time())                      # its handshake passed earlier in this run (no CONNECT here)
    fetch._BOT.clear(); fetch._BOT["n"] = 0; fetch._SLOW.clear(); SAID.clear()
    with netproxy.run_lane("selftest fetch") as ln:
        ok(ln and ln["id"] == "direct" and ln["n"] == 1, "`direct on`: the run starts on lane 1, the home internet")
        moved = [fetch.slow_note(R.TooSlow("x", 9.0)) for _ in range(3)][-1]
        why, cur = fetch._yt_down(None), netproxy._cur()
        ok(moved and not why and cur and cur["proxy"] == PROXY and not fetch._yt_off(),
           f"...3 too-slow pieces there set it aside: the run goes on through the free proxy lane ({cur and cur['n']}), YouTube stays on")
        ok(any("your own internet only 9.0 KiB/s" in s and "set aside for 10 min" in s for s in SAID)
           and any("lane 1 is not working" in s and "through lane 2" in s for s in SAID), "said in plain words, with the lane it moved to")
    netproxy._STATE["direct"] = ("x", time.time() - 601)
    ok(not netproxy._ldown({"id": "direct", "proxy": ""}), "...and the home lane counts as working again 10 min later")
    netproxy._STATE.clear()
    env()
    fetch._BOT.clear(); fetch._BOT["n"] = 0; fetch._SLOW.clear()
    fetch._yt_base = _base

    # ---------------------------------------------------------------- 4b. a SOCKS5 lane (2026-10-30)
    # some providers sell only SOCKS5 (a member's Canadian residential one): saved, masked, check(), Test / Test all, byte ranges,
    # ffmpeg, urlopen / requests - all through the real relay, whose leg to the fake SOCKS5 proxy above speaks SOCKS5 (no PySocks)
    print("a SOCKS5 lane (a local fake SOCKS5 proxy with a login, behind the real relay):")
    import contextlib
    P5, P5H = (f"{s}://fakeuser:{SECRET_PW}@127.0.0.1:{S5PORT}" for s in ("socks5", "socks5h"))
    M5 = f"socks5://fakeuser:***@127.0.0.1:{S5PORT}"
    ok(netproxy._norm(P5) == P5 and netproxy._norm(P5H) == P5H and netproxy._norm(P5H.replace("socks5h", "SOCKS5H")) == P5H
       and netproxy._norm(f"socks5://127.0.0.1:{S5PORT}") == f"socks5://127.0.0.1:{S5PORT}",
       "socks5:// and socks5h:// are read as they are, with or without a login")
    ok(netproxy._norm(f"socks5://127.0.0.1:{S5PORT}:fakeuser:{SECRET_PW}") == P5
       and netproxy._norm(f"127.0.0.1\t{S5PORT}\tfakeuser\t{SECRET_PW}\tSOCKS5\tCanada") == P5
       and netproxy._norm(f"SOCKS5h;127.0.0.1;{S5PORT};fakeuser;{SECRET_PW}") == P5H
       and netproxy._norm(f"127.0.0.1 {S5PORT} fakeuser {SECRET_PW}") == f"http://fakeuser:{SECRET_PW}@127.0.0.1:{S5PORT}",
       "socks5://host:port:user:pass and a seller's row with a SOCKS5 type column (a row without one stays http://)")
    e1, e2 = raises(lambda: netproxy._norm("socks4://1.2.3.4:1080"), ValueError), raises(lambda: netproxy._norm("ftp://1.2.3.4:21"), ValueError)
    ok(e1 is not None and "SOCKS5" in str(e1) and e2 is not None and "socks5://" in str(e2),
       f"SOCKS4 / another scheme: refused in plain words ({e1})")
    ok(netproxy._s5addr("socks5h", "www.youtube.com", 443) == b"\x03\x0fwww.youtube.com"
       and netproxy._s5addr("socks5", "localhost", 80) == b"\x01\x7f\x00\x00\x01" and netproxy._s5addr("socks5", "10.1.2.3", 80) == b"\x01\n\x01\x02\x03",
       "CONNECT by NAME for socks5h (the proxy looks it up), by this PC's IPv4 for socks5, an IP as it is")
    env()
    st = netproxy.save_list(P5)
    ok(st["count"] == 1 and st["text"] == M5 and not st["problems"] and netproxy.lanes()[0]["proxy"] == P5 and netproxy.masked(P5) == M5,
       f"the page's box saves it, shown masked ({st['text']})")
    st = netproxy.save_list(st["text"])
    ok(st["count"] == 1 and netproxy.lanes()[0]["proxy"] == P5, "the masked line saved again keeps that proxy")
    o5 = io.StringIO()
    with contextlib.redirect_stdout(o5):
        netproxy.main(["set", P5H])
    EVERY.append(o5.getvalue())
    ok(f"Saved in .env: socks5h://fakeuser:***@127.0.0.1:{S5PORT}" in o5.getvalue() and netproxy.first() == P5H,
       "`python -m studio.netproxy set` takes it too (masked in its answer)")
    S5LOG.clear(); SAID.clear(); netproxy._STATE.clear()
    why = netproxy.check()
    ok(why == "" and len(S5LOG) == 1 and S5LOG[0].get("login") and S5LOG[0].get("methods") == [0, 2]
       and (S5LOG[0].get("atyp"), S5LOG[0].get("dest"), S5LOG[0].get("port")) == (3, "www.youtube.com", 443),
       "check(): ONE SOCKS5 handshake - greeting, login, CONNECT www.youtube.com:443 by name (socks5h)")
    ok(any(f"YouTube goes through your download proxy socks5h://fakeuser:***@127.0.0.1:{S5PORT}" in s for s in SAID), "...said once, masked")
    # fetch's fast path on the SOCKS5 lane: yt-dlp's byte ranges and ffmpeg both talk HTTP to the relay, the relay SOCKS5 to the proxy
    env(f"YTA_PROXY={P5}")
    netproxy._STATE[P5] = ("", time.time())                         # its handshake passed (check() above)
    fetch._LOOK.clear(); fetch._BOT.clear(); fetch._BOT["n"] = 0; fetch._SLOW.clear()
    _lookup = fetch._lookup
    try:
        fetch._lookup = lambda vid: INFO
        dest5 = os.path.join(TMP, "shot_socks.mp4")
        with netproxy.run_lane("selftest fetch (SOCKS5)"):
            S5LOG.clear(); PLOG.clear(); LOG.clear()
            fetch._fast_cut("abcdefghijk", dest5, 12.0, 7.0)
            pz = fetch.last_piece()
            ok(os.path.getsize(dest5) > 5000 and pz.get("how") == "byte ranges" and S5LOG and not PLOG and LOG
               and all(r.get("login") and (r.get("atyp"), r.get("dest"), r.get("port")) == (1, "127.0.0.1", SPORT) for r in S5LOG)
               and all(not r["open"] for r in LOG),
               f"byte ranges through the SOCKS5 lane: {len(S5LOG)} connection(s), each the relay's own SOCKS5 handshake (login, "
               f"CONNECT by IP), {pz.get('mb', 0):.1f} MB at {pz.get('kibs', 0):,.0f} KiB/s")
            w, h, d = fetch._probe(dest5)
            ok(abs(d - 7.0) < 0.15 and h == 360, f"the cut is the window asked for ({d:.2f} s)")
            if have:
                fetch._lookup = lambda vid: dict(FMT, ext="webm")   # not a DASH mp4: ffmpeg reads the URL itself
                S5LOG.clear(); LOG.clear()
                fetch._fast_cut("abcdefghijk", dest5, 12.0, 7.0)
                pz = fetch.last_piece()
                ok("ffmpeg" in pz.get("how", "") and S5LOG and all(r.get("login") for r in S5LOG) and LOG and all(not r["open"] for r in LOG),
                   f"ffmpeg (it can't speak SOCKS) cuts a non-mp4 stream through the relay's SOCKS5 leg ({pz.get('how')})")
    finally:
        fetch._lookup = _lookup
        fetch._LOOK.clear(); fetch._BOT.clear(); fetch._BOT["n"] = 0; fetch._SLOW.clear()
    # requests / urllib: a SOCKS5 lane is handed over as its local relay (127.0.0.1 counts as a YouTube host for this check)
    px_ = netproxy.proxies("https://www.youtube.com/watch?v=x")
    ok(px_ == {"http": netproxy.relay(P5), "https": netproxy.relay(P5)} and px_["https"].startswith("http://127.0.0.1:")
       and netproxy.proxies("https://github.com/x") == {} and netproxy.as_http(PROXY) == PROXY and netproxy.as_http("") == "",
       "proxies(): a SOCKS5 lane goes to requests as its local relay (http://127.0.0.1:...), an http:// one as it is")
    hosts0, np0 = netproxy.YT_HOSTS, os.environ.get("no_proxy", "")
    netproxy.YT_HOSTS, os.environ["no_proxy"] = hosts0 + ("127.0.0.1",), "selftest.invalid"     # no system proxy bypass either
    try:
        S5LOG.clear()
        u5 = f"http://127.0.0.1:{SPORT}/videoplayback?range=0-99"
        b1 = netproxy.urlopen(u5, timeout=10).read()
        import requests
        b2 = requests.get(u5, proxies=netproxy.proxies(u5), timeout=10).content
    finally:
        netproxy.YT_HOSTS, os.environ["no_proxy"] = hosts0, np0
    ok(len(b1) == 100 and b2 == b1 and len(S5LOG) == 2 and all(r.get("login") and r.get("port") == SPORT for r in S5LOG),
       "urlopen() and requests with proxies(): through the relay's SOCKS5 leg (a plain http:// request too: sent on in origin form)")
    import http.client                                              # YouTube is https: a CONNECT tunnel through the relay
    rh, rp = urlsplit(netproxy.relay(P5)).hostname, urlsplit(netproxy.relay(P5)).port
    S5LOG.clear()
    hc = http.client.HTTPConnection(rh, rp, timeout=10)
    hc.set_tunnel("127.0.0.1", SPORT)
    hc.request("GET", "/videoplayback?range=0-99")
    b3 = hc.getresponse().read()
    hc.close()
    S5["reply"] = 4
    hc = http.client.HTTPConnection(rh, rp, timeout=10)
    hc.set_tunnel("www.youtube.com", 443)
    e3 = raises(lambda: hc.connect(), OSError)
    hc.close(); S5.clear()
    ok(b3 == b1 and S5LOG and (S5LOG[0].get("atyp"), S5LOG[0].get("port")) == (1, SPORT) and e3 is not None
       and "Tunnel connection failed: 502 SOCKS5 proxy can't reach the site (Host unreachable)" in str(e3)
       and netproxy._why(e3, P5).startswith("the proxy can't reach the site") and netproxy._site_only(e3, P5),
       f"a CONNECT tunnel through the relay's SOCKS5 leg; a CONNECT the proxy refuses comes back as the relay's answer ({e3}) - "
       "one site's failure (the IP check tries the next site)")
    # Test / Test all through it: the IP check and the YouTube check go the downloads' way (the relay); a fake IP site, a fake
    # YouTube check that makes one real request through the lane
    _urls, _ytc, _hello = netproxy.IP_URLS, netproxy._yt_check, netproxy.SOCKS_HELLO_S
    yts = []

    def yt5(p, ck=""):
        yts.append(p)
        with yt_dlp.YoutubeDL({"quiet": True, "no_warnings": True, "socket_timeout": 10, "proxy": netproxy.as_http(p)}) as y:
            n_ = len(y.urlopen(f"http://127.0.0.1:{SPORT}/videoplayback?range=0-99").read())
        return 1080 if n_ == 100 else 0

    def chk(p, **mode):                                         # check()'s handshake against the fake in that mode -> its words
        S5.clear(); S5.update(mode); env(f"YTA_PROXY={p}"); netproxy._S5PORT.clear(); S5LOG.clear()
        try:
            return netproxy._check1()
        finally:
            S5.clear()
    netproxy.IP_URLS, netproxy._yt_check = (f"http://127.0.0.1:{IPPORT}/",), yt5
    try:
        S5LOG.clear(); netproxy._IP_SITE.clear()
        res = netproxy.test(say=None)
        ok(res["ok"] and res["verdict"].startswith("works - YouTube sees 203.0.113.x") and res["proxy"] == M5 and yts == [P5]
           and sum(1 for r in S5LOG if r.get("port") == IPPORT and r.get("login")) == 3
           and any("Without the proxy, YouTube sees 198.51.100.x" in s for s in res["steps"])
           and any("Same IP on 3 checks" in s for s in res["steps"]),
           f"Test: 198.51.100.x without it, 203.0.113.x through it 3 times (sticky), then YouTube through it -> {res['verdict']}")
        env(f"YTA_PROXY={P5H}", "YTA_LANES_DIRECT=1")
        S5LOG.clear(); yts.clear(); netproxy._IP_SITE.clear()
        res = netproxy.test(say=None)
        rows = res["lanes"]
        ok(res["ok"] and [r["ok"] for r in rows] == [True, True] and rows[1]["label"] == f"socks5h://fakeuser:***@127.0.0.1:{S5PORT}"
           and rows[1]["verdict"].startswith("works - YouTube sees 203.0.113.x") and yts == ["", P5H],
           f"Test all: lane 1 your own internet, lane 2 the SOCKS5 proxy - both work ({res['verdict']})")
        BADPW = f"socks5h://fakeuser:x{SECRET_PW}@127.0.0.1:{S5PORT}"
        DEAD5 = f"socks5h://fakeuser:{SECRET_PW}@127.0.0.1:{DEADPORT}"
        env(f"YTA_PROXY={BADPW}", f"YTA_PROXIES={DEAD5}")
        S5LOG.clear(); yts.clear(); netproxy._IP_SITE.clear()
        res = netproxy.test(say=None)
        r1, r2 = res["lanes"]
        ok(not r1["ok"] and r1["verdict"] == netproxy.BAD_LOGIN and len(S5LOG) == 1 and S5LOG[0].get("login") is False and not yts,
           f"Test all: a wrong SOCKS5 password = '{netproxy.BAD_LOGIN}' at the first IP site (one handshake), no YouTube call")
        ok(not r2["ok"] and r2["verdict"] == "can't reach the proxy - check the host and the port",
           f"...a SOCKS5 proxy that can't be reached: '{r2['verdict']}' (never 'too slow')")
        HS5 = f"http://fakeuser:{SECRET_PW}@127.0.0.1:{S5PORT}"         # the SOCKS5 port pasted as host:port:user:pass
        env(f"YTA_PROXY={HS5}"); S5LOG.clear(); yts.clear(); netproxy._IP_SITE.clear()
        res = netproxy.test(say=None)
        ok(not res["ok"] and res["verdict"] == netproxy.SOCKS_PORT and len(S5LOG) == 1 and S5LOG[0].get("http") and not yts,
           f"Test: a SOCKS5 port saved as http:// = '{netproxy.SOCKS_PORT}' at the first IP site, no YouTube call")
        # check()'s words for what a SOCKS5 proxy answers (the relay answers the same words to yt-dlp / ffmpeg)
        W = {"reply 1": chk(P5H, reply=1), "reply 4": chk(P5H, reply=4), "reply 2": chk(P5H, reply=2), "bad pw": chk(BADPW),
             "no pw": chk(f"socks5h://fakeuser@127.0.0.1:{S5PORT}"), "no login": chk(f"socks5h://127.0.0.1:{S5PORT}"),
             "whitelist": chk(f"socks5h://127.0.0.1:{S5PORT}", open=True), "dead": chk(DEAD5),
             "http port": chk(f"socks5h://fakeuser:{SECRET_PW}@127.0.0.1:{H400PORT}"),
             "closes": chk(f"socks5h://fakeuser:{SECRET_PW}@127.0.0.1:{CLOSEPORT}"),
             "s5 as http": chk(HS5), "s5 as http, closes": chk(HS5, http="close"), "closes as http": chk(f"http://fakeuser:{SECRET_PW}@127.0.0.1:{CLOSEPORT}")}
        netproxy.SOCKS_HELLO_S = 1
        W["silent"] = chk(f"socks5h://fakeuser:{SECRET_PW}@127.0.0.1:{SILENTPORT}")
        netproxy.SOCKS_HELLO_S = _hello
        ok(W["reply 1"] == W["bad pw"] == netproxy.BAD_LOGIN and W["no pw"] == netproxy.NO_PW and W["no login"] == netproxy.NEEDS_LOGIN
           and W["whitelist"] == "", f"check(): a refused login - its own reply or 'general SOCKS server failure' (reply 1) - says so; a user "
                                     f"name without a password: the password is missing; no login at all: {W['no login'][:50]}...; an "
                                     "IP-whitelist proxy without a login works")
        ok(W["reply 4"].startswith("the proxy can't reach the site (SOCKS5: host unreachable)")
           and W["reply 2"].startswith("the proxy refused to open the site (SOCKS5: not allowed by its rules)")
           and W["dead"] == "can't reach the proxy - check the host and the port",
           f"check(): replies 3-5 = the proxy can't reach the site ({W['reply 4'][:60]}...), 2 = its rules, a dead port = can't reach it")
        ok(W["http port"] == netproxy.HTTP_PORT and W["silent"].startswith("the proxy did not answer as a SOCKS5 proxy")
           and W["closes"].startswith("the proxy closed the connection at once"),
           f"check(): an HTTP port saved as socks5:// ({W['http port'][:40]}...), a port that never answers, one that closes at once")
        ok(W["s5 as http"] == W["s5 as http, closes"] == netproxy.SOCKS_PORT and "before any YouTube call" in W["closes as http"]
           and netproxy.SOCKS_PORT not in W["closes as http"],
           "check(): a SOCKS5 port saved as http:// - its \\x05 answer, or a closed connection and a SOCKS5 greeting answered - "
           "'this port speaks SOCKS5'; a port that only closes is not called SOCKS5")
        ok(netproxy._why(RuntimeError("[Errno 1] general SOCKS server failure"), P5) == netproxy.BAD_LOGIN
           and netproxy._why(RuntimeError("('Unable to connect to proxy', Socks5Error(4, 'Host unreachable'))"), P5).startswith(
               "the proxy can't reach the site") and netproxy._why(RuntimeError("Invalid response version from server. Expected 05 got 48"),
                                                                    P5) == netproxy.HTTP_PORT
           and netproxy._why(RuntimeError("[Errno 255] all offered authentication methods were rejected"), f"socks5://127.0.0.1:{S5PORT}")
           == netproxy.NEEDS_LOGIN, "yt-dlp's own SOCKS5 words read the same way")
        RULES403 = "HTTP Error 403: SOCKS5 proxy refused the site (connection not allowed by ruleset)"   # the relay's answer to a plain GET
        ok(not any(netproxy.is_block(w_) for w_ in list(W.values()) + [RULES403] if w_),
           "a SOCKS5 proxy's own failure is never 'YouTube blocks the lane' (no shared-login hint), its 403 to a plain GET neither")
        env(f"YTA_PROXY={P5H}")
        ok(netproxy.failed(RuntimeError("HTTP Error 407: SOCKS5 proxy refused the login (unknown username or invalid password)"))
           == netproxy.BAD_LOGIN and netproxy._down(P5H), "failed(): a download's error with the relay's SOCKS5 words = the proxy is down, in plain words")
    finally:
        netproxy.IP_URLS, netproxy._yt_check, netproxy.SOCKS_HELLO_S = _urls, _ytc, _hello
        S5.clear(); netproxy._STATE.clear(); netproxy._IP_SITE.clear(); netproxy._S5PORT.clear()
    from studio import adspower as AP
    rowA = lambda typ: {"cfg": {"proxy_soft": "other", "proxy_type": typ, "proxy_host": "127.0.0.1", "proxy_port": str(S5PORT),
                                "proxy_user": "fakeuser", "proxy_password": SECRET_PW}, "saved": ""}
    a5, a4 = AP.proxy_of(rowA("socks5")), AP.proxy_of(rowA("socks4"))
    ok(a5[0] == P5H and not a5[1] and a5[2] == netproxy.masked(P5H) and not a4[0] and "only HTTP and SOCKS5" in a4[1],
       "Import from AdsPower: a socks5 profile becomes a socks5h:// lane (its browser lets the proxy look names up), socks4 is refused")
    env()

    # ---------------------------------------------------------------- 5. the slow path's options
    print("the slower way (yt-dlp sections):")
    rec = {}

    class Rec:
        def __init__(self, o):
            rec.update(o)

        def __enter__(self):
            return self

        def __exit__(self, *a):
            return False

        def extract_info(self, *a, **k):
            raise RuntimeError("selftest: recorded")
    _fc, _Y = fetch._fast_cut, yt_dlp.YoutubeDL
    fetch._fast_cut = lambda *a, **k: (_ for _ in ()).throw(RuntimeError("selftest: the stream cut failed"))   # (not a lookup's "no HD")
    yt_dlp.YoutubeDL = Rec
    try:
        raises(lambda: fetch.yt_download("abcdefghijk", dest, 12.0, 7.0, 3000))
    finally:
        fetch._fast_cut, yt_dlp.YoutubeDL = _fc, _Y
    ok(rec.get("download_ranges") and rec.get("force_keyframes_at_cuts") is False and "+ba" not in rec.get("format", "+ba"),
       "video only, a stream copy of the window (no slow CPU re-encode inside yt-dlp)")
    ok((("-request_size" in ((rec.get("external_downloader_args") or {}).get("ffmpeg_i") or [])) == have),
       "ffmpeg asks in 10 MB pieces there too (when it can)")
    ok(isinstance(rec.get("logger"), fetch._YtLog), "a logger that says a failed player puzzle once (instead of no_warnings)")
    ok("-rw_timeout" in ((rec.get("external_downloader_args") or {}).get("ffmpeg_i") or []),
       "its ffmpeg gives up on a silent stream (-rw_timeout: yt-dlp waits on it with no time limit)")

    class SlowYDL(Rec):                                          # 1 s of page lookup + yt-dlp's sleep, then a 0.2 s download
        def extract_info(self, *a, **k):
            time.sleep(1.0)
            shutil.copy(VIDEO, rec["outtmpl"])
            for h in rec.get("progress_hooks") or []:
                h({"status": "finished", "elapsed": 0.2, "downloaded_bytes": SIZE, "total_bytes": SIZE})
            return {"title": "t", "license": "Creative Commons"}
    fetch._fast_cut = lambda *a, **k: (_ for _ in ()).throw(RuntimeError("selftest: the stream cut failed"))   # (not a lookup's "no HD")
    yt_dlp.YoutubeDL = SlowYDL
    try:
        fetch.yt_download("abcdefghijk", dest, 12.0, 7.0, 3000)
    finally:
        fetch._fast_cut, yt_dlp.YoutubeDL = _fc, _Y
    pz = fetch.last_piece()
    ok(abs(pz.get("secs", 0) - 0.2) < 0.01 and pz.get("how") == "yt-dlp section",
       f"its KiB/s line counts the download only, never the lookup + the 8-16 s wait ({pz.get('secs', 0):.2f} s, a fast link looked throttled)")

    calls = []

    class BotYDL(Rec):                                           # YouTube answers every call with its bot check
        def extract_info(self, url, download=False, process=True):
            calls.append("download" if download else "lookup")
            raise yt_dlp.utils.DownloadError("ERROR: [youtube] abcdefghijk: Sign in to confirm you're not a bot. Use --cookies")
    fetch._LOOK.clear(); fetch._BOT.clear(); fetch._BOT["n"] = 0
    yt_dlp.YoutubeDL = BotYDL
    try:
        e = raises(lambda: fetch.yt_download("abcdefghijk", dest, 12.0, 7.0, 300), fetch.BotCheck)
        n1 = len(calls)
        e2 = raises(lambda: fetch.yt_download("abcdefghijk", dest, 40.0, 7.0, 300), fetch.BotCheck)
    finally:
        yt_dlp.YoutubeDL = _Y
    ok(e is not None and "download" not in calls and n1 <= 2 and fetch._BOT["n"] == 1,
       f"a bot check in the lookup: another video, never the slow path's extract_info into the same check ({n1} calls: {calls[:n1]})")
    ok(e2 is not None and len(calls) == n1, "the same video again this run: no YouTube call at all")
    fetch._LOOK.clear(); fetch._BOT.clear(); fetch._BOT["n"] = 0

    # 2026-10-31 footage fetch speed: the lookup's own "no HD here" never runs the slower way (it always failed there too: one more
    # youtube.com request each time); a 403 still does, up to the Safari stream
    class CountYDL(Rec):
        def extract_info(self, url, download=False, process=True):
            calls.append((rec.get("extractor_args") or {}).get("youtube", {}).get("player_client") or "default")
            raise yt_dlp.utils.DownloadError("ERROR: [youtube] abcdefghijk: Unable to download video data: HTTP Error 403: Forbidden")
    said = []
    _nsay = netproxy.say
    netproxy.say = lambda m, *a, **k: said.append(m)
    yt_dlp.YoutubeDL = CountYDL
    try:
        for msg, vid in (("ERROR: [youtube] lNHwjnxBx8M: Requested format is not available. Use --list-formats for a list of "
                          "available formats", "lNHwjnxBx8M"), ("no direct HD stream", "abcdefghijk"),
                         ("lookup failed earlier: ERROR: [youtube] abcdefghijk: Requested format is not available.", "abcdefghijk"),
                         ("ERROR: [youtube] ab403cd_efg: Requested format is not available.", "ab403cd_efg")):   # "403" in the id
            del calls[:], said[:]
            fetch._fast_cut = lambda *a, _m=msg, **k: (_ for _ in ()).throw(RuntimeError(_m))
            e = raises(lambda: fetch.yt_download(vid, dest, 12.0, 7.0, 300))
            ok(e is not None and str(e) == msg and not calls and not any("slower way" in m for m in said),
               f"'{msg[:44]}': no slower way (no yt-dlp call, no 'trying the slower way' line) - the same error goes to the shot")
        del calls[:], said[:]
        rec.pop("extractor_args", None)
        fetch._fast_cut = lambda *a, **k: (_ for _ in ()).throw(RuntimeError("YouTube refused the stream: HTTP Error 403: Forbidden"))
        e = raises(lambda: fetch.yt_download("abcdefghijk", dest, 12.0, 7.0, 300))
        ok(any("slower way" in m for m in said) and calls[:1] == ["default"] and calls[-1] == ["web_safari"] and len(calls) == 3,
           f"an HTTP 403 on the stream: the slower way as before, up to the Safari stream ({calls})")
        del calls[:]
        fetch._fast_cut = lambda *a, **k: (_ for _ in ()).throw(RuntimeError("ffmpeg exited with 3436169992"))
        raises(lambda: fetch.yt_download("abcdefghijk", dest, 12.0, 7.0, 300))
        ok(calls and calls[0] == ["web_safari"], "...ffmpeg's own 403 (3436169992) too (this lane now goes straight to Safari)")
        ok(not fetch._doomed(RuntimeError("Requested format is not available: HTTP Error 403")) and fetch._doomed(
           RuntimeError("ERROR: [youtube] ab403cd_efg: Requested format is not available."), "ab403cd_efg"),
           "a message with a real 403 is never 'doomed'; a '403' inside the video id does not count")
        ok(not fetch._doomed(RuntimeError("lookup failed earlier: Unable to download API page: timed out")) and not fetch._doomed(
           RuntimeError("lookup failed earlier")),
           "a video whose lookup failed earlier on a timeout (or for no known reason) keeps the slower way on its next moment")
        fetch._LOOK.clear()
        fetch._LOOK[("zyxwvutsrqp", netproxy.proxy())] = "ERROR: [youtube] zyxwvutsrqp: Requested format is not available."
        e = raises(lambda: fetch._lookup("zyxwvutsrqp"))
        ok(e is not None and "lookup failed earlier: " in str(e) and fetch._doomed(e, "zyxwvutsrqp"),
           "a cached failed lookup says its reason: a 'no HD format' one stays doomed for the video's next moment")
    finally:
        fetch._fast_cut, yt_dlp.YoutubeDL, netproxy.say = _fc, _Y, _nsay
        fetch._SAFARI_LANES.clear()
    fetch._LOOK.clear(); fetch._BOT.clear(); fetch._BOT["n"] = 0

    # the same day: NVENC off with no word on Papa Tahibou TALL's PC (FFmpeg 9.0.2 needs NVIDIA driver 610+, the PC has 576.52) - said once,
    # in plain words; the answer itself (the CPU cuts) is unchanged
    from studio import enc as ENC
    DRV = ("[h264_nvenc @ 000001] Driver does not support the required nvenc API version. Required: 13.1 Found: 13.0\n"
           "[h264_nvenc @ 000001] The minimum required Nvidia driver for nvenc is 610.00 or newer\n"
           "[vost#0:0/h264_nvenc @ 000002] Error while opening encoder - maybe incorrect parameters such as bit_rate, rate")
    h = ENC._hint(DRV)
    ok(ENC._why(DRV) == "never" and "NVIDIA driver is too old" in h and "610 or newer" in h and "faster" in h,
       f"the probe's exact 'driver too old' error: still 'never', and its reason in plain words ({h[:60]}...)")
    ok(not ENC._hint("Unknown encoder 'h264_nvenc'") and not ENC._hint("Cannot load nvcuda.dll") and not ENC._hint(""),
       "no NVENC in this FFmpeg / no NVIDIA card: nothing said (nothing the member can fix)")
    pcalls = []

    def fprobe(cmd, tries=2, err=None):
        pcalls.append(tries)
        if err is not None:
            err[:] = [DRV]
        return False, "never"
    saved = (ENC._CACHE, ENC._probe, ENC._ok, list(ENC._SAID), os.environ.pop("YTA_NO_NVENC", None), ENC._MAC)
    ENC._CACHE, ENC._probe, ENC._MAC = os.path.join(TMP, "gpu_probe.json"), fprobe, False   # never the PC's own probe cache
    buf, _err = io.StringIO(), sys.stderr
    try:
        sys.stderr = buf
        ENC._ok, ENC._SAID[:] = None, []
        r1 = ENC.nvenc(); ENC._ok = None; r2 = ENC.nvenc(); ENC._ok = None; r3 = ENC.nvenc()
        c = json.load(open(ENC._CACHE))["nvenc"]
        ok(r1 is False and r2 is False and r3 is False and pcalls == [2] and c["why"] == "never" and "too old" in c["hint"],
           f"nvenc(): a fresh probe keeps its reason in the cache; the cached answer is used after that ({len(pcalls)} probe)")
        ok(buf.getvalue().count("NVIDIA driver is too old") == 1, "...and the reason is said ONCE per run, on stderr")
        del pcalls[:]
        ENC._write_cache(nvenc={"ok": False, "t": time.time(), "why": "never"})       # a cache from before the reason was kept
        ENC._ok, ENC._SAID[:] = None, []; buf.seek(0); buf.truncate()
        r1 = ENC.nvenc(); ENC._ok = None; r2 = ENC.nvenc()
        c = json.load(open(ENC._CACHE))["nvenc"]
        ok(r1 is False and r2 is False and pcalls == [1] and "too old" in c.get("hint", "") and c["ok"] is False
           and buf.getvalue().count("too old") == 1,
           f"an older cache without the reason: ONE test run to learn it (the answer stays 'CPU'), then never again ({pcalls})")
        del pcalls[:]
        ENC._write_cache(nvenc={"ok": False, "t": time.time(), "why": "never", "hint": ""})   # e.g. no NVIDIA card
        ENC._ok, ENC._SAID[:] = None, []; buf.seek(0); buf.truncate()
        ok(ENC.nvenc() is False and not pcalls and not buf.getvalue(), "a PC without NVENC: no test run, nothing said")
        os.environ["YTA_NO_NVENC"] = "1"; ENC._ok, ENC._SAID[:] = None, []
        ok(ENC.v() == ENC.X264 and not buf.getvalue(), "YTA_NO_NVENC=1: libx264, nothing said")
    finally:
        sys.stderr = _err
        ENC._CACHE, ENC._probe, ENC._ok, ENC._SAID[:], ENC._MAC = saved[0], saved[1], saved[2], saved[3], saved[5]
        os.environ["YTA_NO_NVENC"] = saved[4] or "1"
    ok(ENC.v() == ENC.X264, "...the selftest's own CPU encoder is back")
    fsrc = open(os.path.join(ROOT, "studio", "fetch.py"), encoding="utf-8").read()
    ok("\"sleep_requests\"" not in fsrc and "sleep_interval_requests" in fsrc,
       "fetch: no 'sleep_requests' key yt-dlp never reads (it reads 'sleep_interval_requests'), and the comments say so")
    for f in ("studio/linkdl.py", "studio/voices.py", "studio/shorts_reverse.py", "studio/sounddesign.py", "studio/reapchannel.py",
              "tools/fetch_sections.py"):
        src = open(os.path.join(ROOT, f), encoding="utf-8").read()
        ok("download_ranges" in src and "section_opts(" in src, f"{f}: its YouTube section download asks in pieces too")

    # ---------------------------------------------------------------- 5b. the Shorts downloads (bug mwtw83fo)
    # studio.shorts `source` and studio.shorts_reverse._ydl (a competitor short, its candidate originals) ask YouTube with the player
    # clients mweb / tv_simply / web_embedded / web_safari; on some PCs every one of them answers a public Short "Requested format is
    # not available". Such a link is tried ONCE more with yt-dlp's default players (studio/linkdl.py's first try) inside the same
    # YouTube lock (+ the reverse download's lane), every other option the same; another error / another site: exactly as before
    print("the Shorts downloads (studio.shorts source / reverse): 'Requested format is not available' from every player client:")
    import contextlib
    from studio import shorts as SHS, shorts_reverse as SRV, clipper as CLP
    NOFMT = "ERROR: [youtube] abcdefghijk: Requested format is not available. Use --list-formats for a list of available formats"
    SHT, TIK = "https://www.youtube.com/shorts/abcdefghijk", "https://www.tiktok.com/@someone/video/7300000000000000001"
    PCS = ["mweb", "tv_simply", "web_embedded", "web_safari"]
    shd = os.path.join(TMP, "shorts_nofmt")
    os.makedirs(os.path.join(shd, "ref", "cand"))
    open(os.path.join(shd, "cookies.txt"), "w").write("# Netscape HTTP Cookie File\n")      # a login (no value): rides on both tries
    nf_tries, nf_held, nf_plan = [], {"lock": 0, "lane": 0}, {}

    class NfHeld:                                               # the YouTube lock / the reverse download's lane, counted while held
        def __init__(self, k):
            self.k = k

        def __enter__(self):
            nf_held[self.k] += 1
            return self

        def __exit__(self, *a):
            nf_held[self.k] -= 1
            return False

    class NoFmtYDL:                                             # nf_plan["err"](try number, its player clients) -> error text / None
        def __init__(self, o):
            self.o = dict(o)

        def __enter__(self):
            return self

        def __exit__(self, *a):
            return False

        def extract_info(self, url, download=True, **k):
            pc = ((self.o.get("extractor_args") or {}).get("youtube") or {}).get("player_client")
            base = self.o["outtmpl"][:-len(".%(ext)s")]
            nf_tries.append({"pc": pc, "dl": download, "lock": nf_held["lock"], "lane": nf_held["lane"], "o": self.o, "t": time.time(),
                             "left": sorted(os.path.basename(x) for x in glob.glob(base + ".*"))})
            err = nf_plan["err"](len(nf_tries), pc)
            if err:
                open(base + ".f137.mp4.part", "wb").write(b"half")      # (this try's part: never there when a retry starts)
                raise yt_dlp.utils.DownloadError(err)
            if download:
                open(base + ".mp4", "wb").write(b"clip")
            return {"id": "abcdefghijk", "title": "a made-up short", "uploader": "Some Uploader", "webpage_url": url,
                    "extractor_key": "Youtube" if "youtu" in url else "TikTok", "view_count": 2000000}

    def nf_run(err, fn):
        """one download with YouTube's answers made up -> (its result or None, its error or None, what it printed)"""
        del nf_tries[:]
        nf_plan["err"] = err
        res, buf5 = [], io.StringIO()
        with contextlib.redirect_stdout(buf5):
            e_ = raises(lambda: res.append(fn()))
        return (res[0] if res else None), e_, buf5.getvalue()

    def pcs():
        return [t["pc"] for t in nf_tries]

    def no_ea(o):
        return {k: v for k, v in o.items() if k != "extractor_args"}
    sh_saved = (yt_dlp.YoutubeDL, SHS.yt_lock, netproxy.light, SHS.ROOT, CLP.PROJ, SHS._norm_clip, SHS._wh, SHS._dur, SHS._has_audio,
                getattr(SHS, "RETRY_GAP_S", 8))
    yt_dlp.YoutubeDL, SHS.yt_lock, netproxy.light = NoFmtYDL, (lambda *a, **k: NfHeld("lock")), (lambda *a, **k: NfHeld("lane"))
    SHS.ROOT, CLP.PROJ, SHS.RETRY_GAP_S = shd, os.path.join(shd, "projects"), 0.3      # (never this PC's cookies.txt / projects)
    SHS._norm_clip = lambda p, out: out if p == out else (os.replace(p, out), out)[1]      # (the made-up clips: no ffmpeg / ffprobe)
    SHS._wh, SHS._dur, SHS._has_audio = (lambda p: (1080, 1920)), (lambda p: 30.0), (lambda p: True)
    env(f"YTA_PROXY={PROXY}")                                   # a YouTube link goes through the download proxy (a TikTok / X one never)
    try:
        comp = os.path.join(shd, "ref", "competitor")
        got5, e5, out5 = nf_run(lambda n, pc: NOFMT if pc else None, lambda: SRV._ydl(SHT, comp, height=720))
        ok(e5 is None and got5 and got5[1] == comp + ".mp4" and got5[0].get("id") == "abcdefghijk" and pcs() == [PCS, None]
           and "extractor_args" not in nf_tries[-1]["o"] and "default players" in out5,
           f"reverse, the member's case: every player client said 'Requested format is not available' -> ONCE more with yt-dlp's "
           f"default players (no extractor_args), the competitor short downloaded ({pcs()}, {e5})")
        ok([(t["lock"], t["lane"]) for t in nf_tries] == [(1, 1), (1, 1)] and nf_held == {"lock": 0, "lane": 0}
           and nf_tries[1]["o"] == no_ea(nf_tries[0]["o"]) and nf_tries[1]["o"].get("proxy") and nf_tries[1]["o"].get("cookiefile")
           and nf_tries[1]["dl"] is True and nf_tries[1]["left"] == [] and nf_tries[1]["t"] - nf_tries[0]["t"] >= 0.25
           and sh_saved[-1] >= 8,
           "...the retry inside the same YouTube lock and lane, through the same proxy with the same login and options, the failed "
           "try's part removed first, RETRY_GAP_S (8 s) after it - never two page reads back to back")
        got5, e5, out5 = nf_run(lambda n, pc: NOFMT if pc else None,
                                lambda: SRV._ydl(SHT, os.path.join(shd, "ref", "cand", "k0"), fmt="bv*[height<=360]+ba/b[height<=480]/b",
                                                 height=360, max_s=1200, info_only=True))
        ok(e5 is None and got5 and got5[1] is None and pcs() == [PCS, None] and [t["dl"] for t in nf_tries] == [False, False]
           and nf_tries[1]["o"] == no_ea(nf_tries[0]["o"]) and nf_tries[1]["o"].get("download_ranges") is not None
           and nf_tries[1]["o"].get("external_downloader_args") and nf_tries[1]["o"].get("format") == "bv*[height<=360]+ba/b[height<=480]/b",
           "reverse's _ydl with info_only and a 1200-s window (a candidate original's length): the retry keeps info_only, the length (download_ranges + "
           "ffmpeg's pieces) and the format - only the player clients go")
        _r5, e5, out5 = nf_run(lambda n, pc: NOFMT.replace("[youtube]", "[TikTok]"), lambda: SRV._ydl(TIK, os.path.join(shd, "ref", "tik")))
        ok(e5 is not None and "Requested format is not available" in str(e5) and len(nf_tries) == 1
           and (nf_tries[0]["lock"], nf_tries[0]["lane"]) == (0, 0) and "proxy" not in nf_tries[0]["o"] and "default players" not in out5,
           "...a TikTok link: one try, its error raised - exactly as before (no YouTube lock, lane or proxy)")
        for k5, why5 in enumerate(("ERROR: [youtube] abcdefghijk: Sign in to confirm you're not a bot. Use --cookies",
                                   "ERROR: unable to download video data: HTTP Error 403: Forbidden")):
            _r5, e5, out5 = nf_run(lambda n, pc, _w=why5: _w, lambda: SRV._ydl(SHT, os.path.join(shd, "ref", f"other{k5}")))
            ok(e5 is not None and why5 in str(e5) and len(nf_tries) == 1, f"...another YouTube error: one try, raised as before ({why5[:50]})")
        _r5, e5, out5 = nf_run(lambda n, pc: NOFMT, lambda: SRV._ydl(SHT, os.path.join(shd, "ref", "both")))
        ok(e5 is not None and "Requested format is not available" in str(e5) and pcs() == [PCS, None] and nf_held == {"lock": 0, "lane": 0},
           "...no format from yt-dlp's default players either: that retry's error is raised (ONE retry, never a third try)")
        pj5 = os.path.join(shd, "projects", "selftest_nofmt")
        src5, sj5 = os.path.join(pj5, "src"), os.path.join(pj5, "sources.json")
        got5, e5, out5 = nf_run(lambda n, pc: NOFMT if pc else None, lambda: SHS.source("selftest_nofmt", [f"c1={SHT}"], post=False))
        reg5 = json.load(open(sj5, encoding="utf-8")) if os.path.exists(sj5) else {}
        ok(got5 == ["c1"] and (reg5.get("c1") or {}).get("url") == SHT and "FAILED" not in out5 and "default players" in out5
           and pcs() == [PCS, None] and os.path.isdir(src5) and sorted(os.listdir(src5)) == ["c1.mp4"],
           f"source, the member's case: the Short is tried ONCE more with yt-dlp's default players and comes down as c1 - never "
           f"'FAILED' ({pcs()}: {out5.strip()[-100:]!r})")
        ok([t["lock"] for t in nf_tries] == [1, 1] and nf_held["lock"] == 0 and nf_tries[1]["o"] == no_ea(nf_tries[0]["o"])
           and nf_tries[1]["o"].get("proxy") and nf_tries[1]["o"].get("cookiefile") and nf_tries[1]["left"] == []
           and nf_tries[1]["t"] - nf_tries[0]["t"] >= 0.25,
           "...inside the same YouTube lock, through the same proxy with the same login and options, the failed try's c1.* removed first")
        for nm5, url5 in (("c2", TIK), ("c5", "https://x.com/someone/status/1800000000000000001")):
            got5, e5, out5 = nf_run(lambda n, pc: "ERROR: [generic] someone: Requested format is not available. Use --list-formats",
                                    lambda: SHS.source("selftest_nofmt", [f"{nm5}={url5}"], post=False))
            ok(got5 == [] and f"{nm5} FAILED" in out5 and len(nf_tries) == 1 and nf_tries[0]["lock"] == 0 and "proxy" not in nf_tries[0]["o"]
               and "default players" not in out5 and ("need a login" in out5) == (nm5 == "c5"),
               f"...{'a TikTok' if nm5 == 'c2' else 'an X'} link: one try, 'FAILED' and on to the next link - exactly as before")
        got5, e5, out5 = nf_run(lambda n, pc: "ERROR: unable to download video data: HTTP Error 403: Forbidden",
                                lambda: SHS.source("selftest_nofmt", [f"c3={SHT}"], post=False))
        ok(got5 == [] and "c3 FAILED" in out5 and len(nf_tries) == 1, "...another YouTube error (HTTP 403): one try, 'FAILED', as before")
        got5, e5, out5 = nf_run(lambda n, pc: NOFMT, lambda: SHS.source("selftest_nofmt", [f"c4={SHT}"], post=False))
        ok(got5 == [] and "c4 FAILED" in out5 and "Requested format is not available" in out5 and pcs() == [PCS, None]
           and not glob.glob(os.path.join(src5, "c4.*")) and nf_held["lock"] == 0,
           "...no format from the default players either: 'FAILED' with that error, no c4.* file left, the next link goes on")
    finally:
        (yt_dlp.YoutubeDL, SHS.yt_lock, netproxy.light, SHS.ROOT, CLP.PROJ, SHS._norm_clip, SHS._wh, SHS._dur, SHS._has_audio,
         SHS.RETRY_GAP_S) = sh_saved
        env()

    # ---------------------------------------------------------------- 6. live progress
    print("live progress:")
    progress.ROOT = TMP
    slug = "selftest_live"
    os.makedirs(os.path.join(TMP, "projects", slug))
    live = fetch._Live(slug, 11)
    live.LIVE_S = 0
    pj = lambda: json.load(open(os.path.join(TMP, "projects", slug, "progress.json"), encoding="utf-8"))["steps"]["footage"]
    live.start()
    seen = [pj()["pct"]]
    for k in range(1, 4):
        live.shot_done(k)
        seen.append(pj()["pct"]); ok(pj()["detail"] == f"{k}/11 shots", f"shot {k} counted ({k}/11 - every shot, not every other one)")
    live.t = 0; live.note(3, "4", "clip 2/8 downloading 40 % at 2,950 KiB/s", 0.2)
    seen.append(pj()["pct"])
    ok("shot 4: clip 2/8" in pj()["detail"] and seen[-1] > seen[-2], f"the bar moves INSIDE a shot: '{pj()['detail']}' ({seen[-1]} %)")
    live.t = 0; live.note(3, "4", "clip 1/8", 0.0)
    ok(pj()["pct"] >= seen[-1], "never backwards")
    tell = fetch._teller(live, 3, "4", 2, lambda s: None)
    mm = R.Meter(need=4 << 20); mm.got = 1 << 20
    live.t = 0; tell(mm)
    ok("downloading 25 %" in pj()["detail"], f"a download's own % and speed reach the page: '{pj()['detail']}'")
    code = ("import sys, time; sys.path.insert(0, r'%s'); from studio import progress; progress.live_output(); "
            "print('first', flush=False); time.sleep(7); print('second')" % ROOT)
    pr = subprocess.Popen([sys.executable, "-c", code], stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, cwd=ROOT)
    t = time.time()
    first = pr.stdout.readline().decode().strip()
    ok(first == "first" and time.time() - t < 6.5, f"a piped console shows each line at once (first line after {time.time() - t:.1f} s, not at exit)")
    pr.wait(10)
    src = open(os.path.join(ROOT, "studio", "fetch.py"), encoding="utf-8").read()
    ok("live_output()" in src.split('if __name__ == "__main__":')[1] and "print(" not in src[src.index("def _fetch("):src.index("    if ahead:\n        ahead.stop()")],
       "fetch's shot loop prints only through flushed [fetch] shot lines; its __main__ turns line buffering on")
    for f in ("studio/rushes.py", "studio/linkdl.py"):
        s2 = open(os.path.join(ROOT, f), encoding="utf-8").read()
        ok("live_output()" in s2.split('if __name__ == "__main__":')[1], f"{f}: line-buffered console output too")

    # ---------------------------------------------------------------- 6b. a whole (dry) fetch run: the real shot loop
    print("a whole fetch run (the real shot loop, a fake search, the local googlevideo):")
    from PIL import Image, ImageDraw, ImageFont

    def font(sz):
        for p in (os.path.join(ROOT, "library", "fonts", "Montserrat-Bold.ttf"), r"C:\Windows\Fonts\arialbd.ttf",
                  "/System/Library/Fonts/Supplemental/Arial Bold.ttf", "/Library/Fonts/Arial.ttf"):
            if os.path.exists(p):
                return ImageFont.truetype(p, sz)
        return ImageFont.load_default()

    def bullet_slide(path, dark=False):
        im = Image.new("RGB", (1920, 1080), (18, 28, 60) if dark else (245, 245, 250))
        d = ImageDraw.Draw(im)
        ink = (240, 240, 250) if dark else (20, 20, 30)
        d.text((100, 80), "Transmission Line Losses", font=font(80), fill=ink)
        for i, t in enumerate(["Corona discharge at high voltage", "Resistive heating of conductors", "Dielectric losses",
                               "Skin effect at higher frequencies", "Reactive power flow", "Bundled conductors"]):
            d.text((140, 260 + i * 110), "- " + t, font=font(50), fill=ink)
        im.resize((1280, 720)).save(path)

    frag = ["-c:v", "libx264", "-preset", "veryfast", "-crf", "30", "-g", "150", "-keyint_min", "150", "-sc_threshold", "0",
            "-pix_fmt", "yuv420p", "-movflags", "+frag_keyframe+empty_moov+global_sidx+default_base_moof", "-f", "mp4"]
    FILES["good"] = os.path.join(TMP, "good720.mp4")
    ff("-f", "lavfi", "-i", "testsrc2=size=1280x720:rate=30", "-t", "60", *frag, FILES["good"])
    bullet_slide(os.path.join(TMP, "deck.png"))
    FILES["deck"] = os.path.join(TMP, "deck720.mp4")
    ff("-i", os.path.join(TMP, "deck.png"), "-vf", "zoompan=z='1.1+0.05*sin(on/20)':d=1800:s=1280x720:fps=30", *frag, FILES["deck"])
    dry = os.path.join(TMP, "projects", "dry")
    os.makedirs(dry, exist_ok=True)
    json.dump({"subject": "power", "photo_every": 0, "shots": [{"id": 1, "kind": "video", "start": 0, "must_show": "power lines",
               "text": "high voltage power lines cross the valley", "queries": ["power lines valley"]}]},
              open(os.path.join(dry, "plan.json"), "w", encoding="utf-8"))
    json.dump({"duration": 8.0}, open(os.path.join(dry, "words.json"), "w", encoding="utf-8"))
    HITS = [{"id": "det30053aaa", "title": "HIGH VOLTAGE IN TRANSMISSION LINES - DET30053 POWER SYSTEM", "duration": 58},
            {"id": "lecture0001", "title": "Power lines valley - semester 2 assignment", "duration": 58},
            {"id": "slidedeck01", "title": "Power lines valley drone footage 4K timelapse", "duration": 58},   # ranked first
            {"id": "goodclip001", "title": "Power lines in the valley 4K", "duration": 58}]
    SRC = {"slidedeck01": "deck", "goodclip001": "good"}
    looked = []

    def fake_lookup(vid):
        looked.append(vid)
        name = SRC[vid]
        return dict(FMT, url=f"http://127.0.0.1:{SPORT}/{name}/videoplayback?itag=137", filesize=os.path.getsize(FILES[name]),
                    title=next(h["title"] for h in HITS if h["id"] == vid), uploader="Someone")
    _search, _lk = fetch._yt_search, fetch._lookup
    fetch._yt_search = lambda q, limit=8, cc=True, own_login=True: [dict(h) for h in HITS]
    fetch._lookup = fake_lookup
    fetch.SEARCH_GAP_S, _gap = 0, fetch.SEARCH_GAP_S
    env()
    n0 = len(EVERY)
    os.chdir(TMP)                                               # fetch works in projects/<slug> of the folder it runs in
    try:
        fetch._fetch("dry")
    finally:
        os.chdir(ROOT)
        fetch._yt_search, fetch._lookup, fetch.SEARCH_GAP_S = _search, _lk, _gap
    lines = EVERY[n0:]
    reg = json.load(open(os.path.join(dry, "sources.json"), encoding="utf-8"))
    rej = [json.loads(x) for x in open(os.path.join(dry, "rejected.jsonl"), encoding="utf-8")]
    ok(reg["1"].get("id") == "goodclip001" and os.path.exists(os.path.join(dry, "media", "shot_1.mp4")),
       "the shot got the real footage clip")
    ok("det30053aaa" not in looked and "lecture0001" not in looked and any("school material" in r["reason"] for r in rej),
       "the course-code title is tried last (never downloaded once a real clip works); the school-assignment title is refused (rejected.jsonl)")
    ok(looked[:1] == ["slidedeck01"] and any(r["source"].startswith("slidedeck01") and r["reason"].startswith("slide") for r in rej),
       "a slide deck under a normal title was downloaded, seen as slides and dropped")
    ok(all(l.startswith("[fetch] shot 1: ") for l in lines if "shot" in l[:14]) and
       any(re.search(r"search 'power lines valley': 4 hits, 3 kept \(dropped: 1 school material\)", l) for l in lines),
       "every line starts '[fetch] shot 1:'; the search line says hits, kept and why dropped")
    ok(sum(1 for l in lines if re.search(r"try \d/8: ", l)) == 2 and sum(1 for l in lines if re.search(r"piece [\d.]+ MB in [\d.]+ s \([\d,]+ KiB/s, byte ranges", l)) == 2,
       "one line per try, and each piece's MB / seconds / KiB/s")
    ok(json.load(open(os.path.join(dry, "progress.json"), encoding="utf-8"))["steps"]["footage"]["pct"] == 100, "the footage step ends at 100 %")

    # ---------------------------------------------------------------- 6d. two shots with the same hits; a redo in a long plan
    print("two shots, the same search hits (a still slide deck, a moving one); a redo of 1 shot in a 61-shot plan:")
    FILES["still"] = os.path.join(TMP, "still720.mp4")
    ff("-loop", "1", "-i", os.path.join(TMP, "deck.png"), "-t", "60", "-r", "30", "-vf", "scale=1280:720", *frag, FILES["still"])
    FILES["good2"] = os.path.join(TMP, "good2_720.mp4")
    ff("-f", "lavfi", "-i", "testsrc=size=1280x720:rate=30", "-t", "60", *frag, FILES["good2"])
    HITS2 = [{"id": "stilldeck01", "title": "Power lines valley drone footage 4K timelapse", "duration": 58},
             {"id": "slidedeck01", "title": "Power lines valley aerial footage 4K", "duration": 58},
             {"id": "goodclip002", "title": "Power lines over the valley 4K footage", "duration": 58},
             {"id": "goodclip001", "title": "Power lines in the valley 4K", "duration": 58}]
    SRC2 = {"stilldeck01": "still", "slidedeck01": "deck", "goodclip001": "good", "goodclip002": "good2"}
    got = []

    def lookup2(vid):
        got.append(vid)
        return dict(FMT, url=f"http://127.0.0.1:{SPORT}/{SRC2[vid]}/videoplayback?itag=137", filesize=os.path.getsize(FILES[SRC2[vid]]),
                    title=vid, uploader="Someone", duration=60.0)
    two = os.path.join(TMP, "projects", "two")
    os.makedirs(two, exist_ok=True)
    json.dump({"subject": "power", "photo_every": 0, "shots": [
        {"id": 1, "kind": "video", "start": 0, "text": "high voltage power lines cross the valley", "queries": ["power lines valley"]},
        {"id": 2, "kind": "video", "start": 10, "text": "the power lines run on over the valley", "queries": ["power lines valley"]}]},
        open(os.path.join(two, "plan.json"), "w", encoding="utf-8"))
    json.dump({"duration": 20.0}, open(os.path.join(two, "words.json"), "w", encoding="utf-8"))
    fetch._yt_search = lambda q, limit=8, cc=True, own_login=True: [dict(h) for h in HITS2]
    fetch._lookup, fetch.SEARCH_GAP_S = lookup2, 0
    n0 = len(EVERY)
    os.chdir(TMP)
    try:
        fetch._fetch("two")
    finally:
        os.chdir(ROOT)
        fetch._yt_search, fetch._lookup, fetch.SEARCH_GAP_S = _search, _lk, _gap
    lines = EVERY[n0:]
    reg = json.load(open(os.path.join(two, "sources.json"), encoding="utf-8"))
    ok(got.count("stilldeck01") == 1 and got.count("slidedeck01") == 1,
       f"each slide deck is downloaded ONCE in the run - a still deck is left at its first moment ({got}; it was 3 + 1 per shot)")
    ok(any(re.search(r"\[fetch\] shot 2: search .*slides / a still picture earlier", l) for l in lines)
       and reg["1"].get("id", "").startswith("goodclip") and reg["2"].get("id", "").startswith("goodclip"),
       "shot 2's search line says why they were skipped; both shots got real clips")
    ok(any(re.search(r"\[fetch\] shot 2: search .*slides / a still picture earlier.* - remembered from an earlier search", l) for l in lines)
       and [x["q"] for x in json.load(open(os.path.join(two, "searches.json"), encoding="utf-8"))["searches"]] == ["power lines valley"],
       "footage fetch speed: shot 2 takes the run's remembered search (no 2nd YouTube search), its filters run as before; "
       "searches.json keeps it for a redo")
    r61 = os.path.join(TMP, "projects", "redo61")
    os.makedirs(r61, exist_ok=True)
    shots61 = [{"id": i, "kind": "card", "start": (i - 1) * 6.0, "text": "a card"} for i in range(1, 61)]
    shots61.append({"id": 61, "kind": "video", "start": 360.0, "text": "power lines in the valley", "queries": ["power lines valley"]})
    json.dump({"subject": "power", "photo_every": 0, "shots": shots61}, open(os.path.join(r61, "plan.json"), "w", encoding="utf-8"))
    json.dump({"duration": 368.0}, open(os.path.join(r61, "words.json"), "w", encoding="utf-8"))
    sets, _pset = [], progress.set
    progress.set = lambda slug, step, pct, detail="", quiet=False: (sets.append((pct, detail, quiet)), _pset(slug, step, pct, detail, quiet=True))[1]
    fetch._yt_search = lambda q, limit=8, cc=True, own_login=True: [dict(h) for h in HITS2[3:]]
    fetch._lookup, fetch.SEARCH_GAP_S = lookup2, 0
    os.chdir(TMP)
    try:
        fetch._fetch("redo61", redo=[61])
    finally:
        os.chdir(ROOT)
        progress.set = _pset
        fetch._yt_search, fetch._lookup, fetch.SEARCH_GAP_S = _search, _lk, _gap
    loud = [s for s in sets if not s[2]]
    ok(len(loud) <= 3 and len(sets) <= 6 and not any("60/61" in s[1] or "/61 shots" in s[1] for s in sets),
       f"a redo of 1 shot: {len(sets)} progress writes, {len(loud)} console lines (62 before), counted as 1 shot: {[s[1] for s in loud]}")
    # a redo whose every new clip is refused keeps the shot's old clip (2026-10-31: it became a card - Nordhavn 77 -> 100 cards).
    # The real byte-range downloads + checks: the slide decks are cut INTO media/shot_2.mp4 and deleted there, one after another
    old2 = dict(reg["2"])
    f2 = os.path.join(two, old2["file"])
    b2 = open(f2, "rb").read()
    fetch._yt_search = lambda q, limit=8, cc=True, own_login=True: [dict(h) for h in HITS2 if h["id"] in ("stilldeck01", "slidedeck01", old2["id"])]
    fetch._lookup, fetch.SEARCH_GAP_S = lookup2, 0
    got.clear()
    n0 = len(EVERY)
    os.chdir(TMP)
    try:
        fetch._fetch("two", redo=[2])
    finally:
        os.chdir(ROOT)
        fetch._yt_search, fetch._lookup, fetch.SEARCH_GAP_S = _search, _lk, _gap
    lines = EVERY[n0:]
    reg2 = json.load(open(os.path.join(two, "sources.json"), encoding="utf-8"))
    ok(reg2["2"].get("id") == old2["id"] and reg2["2"].get("kept") and open(f2, "rb").read() == b2 and old2["id"] not in got
       and {"stilldeck01", "slidedeck01"} <= set(got) and not glob.glob(os.path.join(two, "media", "shot_2.prev*")),
       f"a redo whose new clips are all refused (both decks downloaded into the shot's file and deleted: {got}): the shot keeps its "
       "old clip byte for byte, its old video is never looked up again, no copy left")
    ok(any("nothing better found -> keeps its old clip" in l for l in lines) and not any("NOTHING FOUND" in l for l in lines)
       and reg2["1"] == reg["1"], "...its line says so, it is never a card, and the other shot is untouched")
    # review-3 fixes (2026-10-31): who beats whom in a redo, and the file signature that spares a needless swap
    yt_old, photo_old, lib_old = {"platform": "youtube", "id": "v", "match": 0.02}, {"platform": "wikimedia", "kind": "image"}, \
        {"platform": "library", "title": "harbour1.mp4"}
    ok(fetch._old_beats((yt_old, "", None), False) and not fetch._old_beats((yt_old, "", None), True)
       and not fetch._old_beats((yt_old, "", None), False, 0.03) and fetch._old_beats((yt_old, "", None), False, 0.005),
       "a soft miss's old clip beats library stock and a weaker clip, never a better one; a hard miss takes either")
    ok(not fetch._old_beats((lib_old, "", None), False, 0.005), "an old LIBRARY clip never beats real footage (never fill with generic stock)")
    ok(fetch._old_beats((photo_old, "", None), False, 0.005, None),
       "an old photo with no score and no copy to score: it stays over a weak clip (unscored = the old one stays)")
    sg = fetch._sig(f2)
    ok(sg == [os.path.getsize(f2), os.stat(f2).st_mtime_ns] and fetch._sig(f2 + ".nope") is None,
       "the old file's signature = (size, mtime_ns); a missing file has none")

    # ---------------------------------------------------------------- 6e. the raw window checked before its re-encode
    # (2026-10-30 footage fetch speed: every try paid the CPU x264 cut, then 60 % were thrown away for a cut or a face)
    print("the raw window: cuts / a talking head seen BEFORE the re-encode, a clean window cut ONCE at its clean start:")
    from studio import enc as ENC
    FILES["cuts"] = os.path.join(TMP, "cuts720.mp4")            # a hard cut every 2.5 s: no clean 7 s anywhere
    ff("-f", "lavfi", "-i", "testsrc2=size=1280x720:rate=30:duration=60", "-f", "lavfi", "-i", "testsrc=size=1280x720:rate=30:duration=60",
       "-filter_complex", "[0][1]overlay=enable='lt(mod(t,5),2.5)'", *frag, FILES["cuts"])
    FILES["late"] = os.path.join(TMP, "late720.mp4")            # one hard cut at 11 s, clean after it
    ff("-f", "lavfi", "-i", "testsrc=size=1280x720:rate=30:duration=11", "-f", "lavfi", "-i", "testsrc2=size=1280x720:rate=30:duration=49",
       "-filter_complex", "[0][1]concat=n=2:v=1", *frag, FILES["late"])
    ENCS, _erun = [], ENC.run

    def counted(cmd, **kw):
        ENCS.append(cmd)
        return _erun(cmd, **kw)

    def info_of(name, lic=FMT["license"]):
        return dict(FMT, url=f"http://127.0.0.1:{SPORT}/{name}/videoplayback?itag=137", filesize=os.path.getsize(FILES[name]),
                    title=name, uploader="Someone", duration=60.0, license=lic)

    def cut(name, start, need, lic=FMT["license"], dest=None):
        """fetch._range_cut of [start, start+need+EXTRA] as _do_shot asks for it (need=None: today's way, no raw check)
        -> (dest, the encodes it ran, the clean start it handed back, the Refused raised or None)"""
        dest = dest or os.path.join(TMP, f"pre_{name}_{need}.mp4")
        ENCS.clear()
        fetch._PRE.need, fetch._PRE.lic, fetch._PRE.at = need, False, None
        e = None
        try:
            fetch._range_cut(info_of(name, lic), dest, start, 7.0 + fetch.EXTRA)
        except fetch.Refused as x:
            e = x
        finally:
            fetch._PRE.need = None
        at, fetch._PRE.at = fetch._PRE.at, None
        return dest, len(ENCS), at, e

    def wins():
        return glob.glob(os.path.join(TMP, "**", "*.win.mp4"), recursive=True)
    ENC.run = counted
    try:
        fetch._SEEN_T.bad = None
        d1, n1, _, e1 = cut("cuts", 20.0, 7.0)
        sure_raw, fetch._SEEN_T.bad = fetch._SEEN_T.bad, None   # (the reject memory's sure cuts of the raw window, past `start`)
        ok(isinstance(e1, fetch.Refused) and e1.kind == "cut" and n1 == 0 and not os.path.exists(d1) and not wins(),
           f"a window with a cut every 2.5 s: refused as 'cut' with NO re-encode ({n1} encodes), no clip and no .win.mp4 left")
        d0, n0, _, e0 = cut("cuts", 20.0, None)
        ok(e0 is None and n0 == 1 and fetch.clean_offset(d0, 7.0, fetch._probe(d0)[2]) is None,
           "...today's way (no raw check) pays the encode, then clean_offset refuses the same window: the same verdict")
        sure_clip = fetch._SEEN_T.bad                          # (clean_offset's, on the re-encoded clip)
        near = lambda xs, ys: all(any(abs(x - y) < 0.05 for y in ys) for x in xs)
        ok(sure_raw and sure_clip and near(sure_raw, sure_clip) and near([t for t in sure_clip if t < 9.8], sure_raw)
           and near([2.5, 5.0, 7.5], sure_raw),
           f"footage fetch speed, the reject memory: the raw window and its re-encode show the same SURE cuts ({sure_raw} / {sure_clip})")
        fetch._SEEN_T.bad = None
        dl8, _, _, _ = cut("late", 8.0, None, dest=os.path.join(TMP, "late8.mp4"))
        fetch.clean_offset(dl8, 7.0, fetch._probe(dl8)[2])
        sure8, fetch._SEEN_T.bad = fetch._SEEN_T.bad, None
        fetch._SEEN_T.bad = None
        cut("late", 10.0, 7.0, dest=os.path.join(TMP, "late10.mp4"))
        sure10, fetch._SEEN_T.bad = fetch._SEEN_T.bad, None
        ok(near([3.0], sure8) and near([1.0], sure10) and len(sure8) == len(sure10) == 1,
           f"...and two different windows over the cut at 11 s both see it there (8 + {sure8}, 10 + {sure10}): a window holding a "
           "remembered sure cut is refused by any new download too")
        dl, nl, atl, el = cut("cuts", 20.0, 7.0, lic="Standard YouTube License")
        ok(el is None and nl == 1, "not Creative Commons: no raw verdict (that check comes first and leaves the VIDEO): cut as before")
        # one cut 1 s into the window: today = encode the window, clean_offset 1.1, trim() = a 2nd encode
        ref = os.path.join(TMP, "late_ref.mp4")
        _, nr, _, _ = cut("late", 10.0, None, dest=ref)
        off_ref = fetch.clean_offset(ref, 7.0, fetch._probe(ref)[2])
        fetch.trim(ref, off_ref, 7.0)
        nr = len(ENCS)                                          # the window's encode + trim's
        d2, n2, at2, e2 = cut("late", 10.0, 7.0)
        a2, r2 = frames(d2), frames(ref)
        dd = float(np.mean([np.abs(a2[i] - r2[i]).mean() for i in range(min(len(a2), len(r2)))]))
        d1f = float(np.mean([np.abs(a2[i] - r2[i + 1]).mean() for i in range(min(len(a2), len(r2)) - 1)]))
        ok(e2 is None and n2 == 1 and nr == 2 and at2 == off_ref and 1.0 <= at2 <= 1.3,
           f"a cut 1 s into the window: cut ONCE at the clean start {at2} (today: {nr} encodes, clean_offset {off_ref} + trim)")
        ok(len(a2) == len(r2) and dd < 1.0 < d1f and fetch.clean_start(d2, 7.0) == 0.0,
           f"...frame for frame today's clip ({len(a2)} frames, mean diff {dd:.2f}, one frame off {d1f:.2f}); still clean after the encode")
        # a clean window: the SAME single encode as today, so the same clip
        d3, n3, at3, e3 = cut("good", 20.0, 7.0)
        r3, _, _, _ = cut("good", 20.0, None, dest=os.path.join(TMP, "good_ref.mp4"))
        a3, b3 = frames(d3), frames(r3)
        ok(e3 is None and n3 == 1 and at3 is None and len(a3) == len(b3) and np.array_equal(a3, b3) and not wins(),
           f"a clean window: one encode from `start`, identical to today's clip ({len(a3)} frames, every pixel), no .win.mp4 left")
        # a talking head: the same 5 frames has_talking_head would look at (fetch.HEAD_AT), seen in the raw window
        asked, _ha = [], fetch._head_at
        fetch._head_at = lambda p, ts: asked.append((p, list(ts))) or p.endswith(".win.mp4")
        try:
            d4, n4, _, e4 = cut("good", 20.0, 7.0, dest=os.path.join(TMP, "pre_face.mp4"))
            ref_d = fetch._probe(r3)[2]
            fetch.has_talking_head(r3)
        finally:
            fetch._head_at = _ha
        raw_t, clip_t = asked[0][1], asked[1][1]
        off4 = raw_t[0] - clip_t[0]
        ok(isinstance(e4, fetch.Refused) and e4.kind == "face" and n4 == 0 and not os.path.exists(d4) and not wins(),
           f"a talking head in the raw window: refused as 'face' with NO re-encode ({n4} encodes), no .win.mp4 left")
        ok(len(raw_t) == len(fetch.HEAD_AT) and all(abs((r - off4) - c) < 0.04 for r, c in zip(raw_t, clip_t)) and 0 <= off4 < 5.1,
           f"...at the frames the clip check looks at ({[round(t - off4, 2) for t in raw_t]} vs {clip_t} of a {ref_d:.2f} s clip)")
        # Refused never reaches ffmpeg-from-URL or the slower way (that would download the same window again)
        _lk6, _base6, _w6 = fetch._lookup, fetch._yt_base, fetch._watch
        slow6 = []
        fetch._lookup = lambda vid: info_of("cuts")
        fetch._yt_base = lambda *a, **k: slow6.append(1) or (_ for _ in ()).throw(RuntimeError("slow path"))
        fetch._watch = lambda *a, **k: slow6.append(2) or (_ for _ in ()).throw(RuntimeError("ffmpeg from the URL"))
        fetch._PRE.need, fetch._PRE.lic = 7.0, False
        ENCS.clear()
        try:
            e6 = raises(lambda: fetch.yt_download("cutsvideo01", os.path.join(TMP, "pre_dl.mp4"), 20.0, 10.0, 60), fetch.Refused)
        finally:
            fetch._PRE.need = None
            fetch._lookup, fetch._yt_base, fetch._watch = _lk6, _base6, _w6
        ok(e6 is not None and not slow6 and not ENCS and not wins(),
           "yt_download: the raw window's refusal goes straight to the shot (no ffmpeg from the URL, no slower way, no encode)")
    finally:
        ENC.run = _erun
        fetch._PRE.need = fetch._PRE.at = None
    # the whole shot loop: a video with cuts everywhere, then a clean one
    rawp = os.path.join(TMP, "projects", "raw")
    os.makedirs(rawp, exist_ok=True)
    json.dump({"subject": "power", "photo_every": 0, "shots": [{"id": 1, "kind": "video", "start": 0, "must_show": "power lines",
               "text": "high voltage power lines cross the valley", "queries": ["power lines valley"]}]},
              open(os.path.join(rawp, "plan.json"), "w", encoding="utf-8"))
    json.dump({"duration": 8.0}, open(os.path.join(rawp, "words.json"), "w", encoding="utf-8"))
    HITS3 = [{"id": "cutscut0001", "title": "Power lines valley drone footage 4K", "duration": 58},
             {"id": "goodclip001", "title": "Power lines in the valley 4K", "duration": 58}]
    SRC3 = {"cutscut0001": "cuts", "goodclip001": "good"}
    fetch._yt_search = lambda q, limit=8, cc=True, own_login=True: [dict(h) for h in HITS3]
    fetch._lookup, fetch.SEARCH_GAP_S = (lambda vid: info_of(SRC3[vid]) | {"title": vid}), 0
    ENC.run = counted
    ENCS.clear()
    n0 = len(EVERY)
    os.chdir(TMP)
    try:
        fetch._fetch("raw")
    finally:
        os.chdir(ROOT)
        ENC.run = _erun
        fetch._yt_search, fetch._lookup, fetch.SEARCH_GAP_S = _search, _lk, _gap
    lines = EVERY[n0:]
    reg = json.load(open(os.path.join(rawp, "sources.json"), encoding="utf-8"))
    rej = [json.loads(x) for x in open(os.path.join(rawp, "rejected.jsonl"), encoding="utf-8")]
    seen = [l for l in lines if "cut / black flash inside the clip" in l and "(seen before cutting it) -> next video: a montage" in l]
    enc1 = [c for c in ENCS if c[-1].endswith("shot_1.mp4")]
    ok(reg["1"].get("id") == "goodclip001" and len(seen) == 1 and len(enc1) == 1
       and sum(1 for r in rej if r["source"].startswith("cutscut0001") and "cut / black flash" in r["reason"]) == 1,
       f"the shot loop: the cut video (a cut every 2.5 s) refused before any encode at its FIRST moment - a montage: its other "
       f"moments never downloaded (2026-11-03: was 3 refused moments) - the clean video taken, {len(enc1)} encode in all (was 4)")
    pl = [l for l in lines if re.search(r"piece [\d.]+ MB in [\d.]+ s \([\d,]+ KiB/s, byte ranges\) - seconds: lookup [\d.]+, download "
                                        r"[\d.]+, check before the cut [\d.]+", l)]
    ok(len(pl) == 2 and sum(1 for l in pl if re.search(r", cut [\d.]+$", l)) == 1 and not wins(),
       f"every try's piece line says its seconds: lookup, download, the check before the cut, the cut (the accepted try only); no .win.mp4")

    # ---------------------------------------------------------------- 6c. rushes: progress inside a whole film
    print("rushes (whole films): the bar moves inside a film:")
    from studio import rushes
    os.makedirs(os.path.join(TMP, "projects", "rdry"), exist_ok=True)
    seen_pct = []

    class FilmYDL:
        def __init__(self, o):
            self.o = o

        def __enter__(self):
            return self

        def __exit__(self, *a):
            return False

        def close(self):
            pass

        def extract_info(self, url, download=True, process=True):   # rushes looks first (process=False), then downloads that
            raw = {"id": url[-11:], "title": "A film", "channel": "Someone", "duration": 600,
                   "formats": [{"url": "https://example.invalid/f.mp4", "vcodec": "avc1", "height": 1080}]}
            return self.process_ie_result(raw) if process else raw

        def process_ie_result(self, info, download=True):
            for got in (10 << 20, 25 << 20):
                for h in self.o.get("progress_hooks") or []:
                    h({"status": "downloading", "downloaded_bytes": got, "total_bytes": 50 << 20, "speed": 3 << 20, "eta": 9})
                seen_pct.append(json.load(open(os.path.join(TMP, "projects", "rdry", "progress.json"), encoding="utf-8"))["steps"]["footage"])
            open(self.o["outtmpl"].replace("%(ext)s", "mp4"), "wb").write(b"\0" * 1000)
            return {**info, "height": 1080}
    _R, _Y = rushes.ROOT, yt_dlp.YoutubeDL
    rushes.ROOT, yt_dlp.YoutubeDL = TMP, FilmYDL
    env()
    try:
        rushes._download("rdry", ["abcdefghijk:film1"], audio=True)
    finally:
        rushes.ROOT, yt_dlp.YoutubeDL = _R, _Y
    ok(seen_pct and "film1 20 %" in seen_pct[0]["detail"] and seen_pct[0]["pct"] > 0,
       f"the footage bar shows the film's own % while it downloads: '{seen_pct[0]['detail'] if seen_pct else None}' ({seen_pct[0]['pct'] if seen_pct else 0} %)")
    ok(os.path.exists(os.path.join(TMP, "projects", "rdry", "pool", "film1.mp4")), "the film still lands in pool/ as before")

    # ---------------------------------------------------------------- 7. titles + slides
    print("school material and slides:")
    line = "power lines high voltage transmission lines electricity"
    ok(G.title_reason("HIGH VOLTAGE IN TRANSMISSION LINES - DET30053 POWER SYSTEM", line) is None
       and G.title_flag("HIGH VOLTAGE IN TRANSMISSION LINES - DET30053 POWER SYSTEM", line),
       "the reported title is tried last (a course-code look - the slide check decides)")
    ok(G.title_reason("DET30053 POWER SYSTEM - Chapter 3 transmission lines", line) == "school material: course code 'DET30053' in title",
       "a 5-digit course code next to chapter / topic / module / exam words is refused")
    for t in ("Spitfire RAF 20067 restoration first flight", "ROYAL CANADIAN NAVY WWII TRAINING  HMCS CARAQUET & SUBMARINE P553 XD42064",
              "LNER 60103 Flying Scotsman at speed", "BR 70000 Britannia steam train", "MSC 24000 TEU", "ISS 25544 pass", "DSC01234",
              "MAH00123"):
        ok(G.title_reason(t, line) is None and G.title_flag(t, line), f"real footage with a 5-digit number: tried last, never refused: '{t}'")
    for t in ("Electrical substation tour | Final Year Project", "Power grid lecture slides", "Transmission line group presentation",
              "Students explain power lines - assignment 2", "Power plant timelapse - semester project"):
        ok(G.title_reason(t, line) and G.title_reason(t, line).startswith(("school material", "talking format")), f"refused: '{t}'")
    for t in ("High voltage transmission lines 4K drone footage", "Power lines at sunset - free stock footage", "NASA 2023 rocket launch 4k",
              "Airbus A380 landing 4K", "FIFA 2026 stadium drone", "Boeing 737 MAX takeoff", "BOEING 737 MAX LANDING", "Water slides aerial 4k",
              "Landslide footage", "Electricity pylons in fog, cinematic b-roll"):
        ok(G.title_reason(t, line) is None and G.title_flag(t, line) is None, f"kept: '{t}'")
    for t in ("ECE3204 power systems project clip", "RTX 4090 cinematic b-roll", "CAT 797 mining truck in action"):
        ok(G.title_reason(t, line) is None and G.title_flag(t, line), f"tried last (slide check decides): '{t}'")
    ok(G.title_flag("RTX 4090 cinematic b-roll", "the RTX 4090 graphics card") is None
       and G.title_reason("Students walking on campus", "students go back to school") is None, "a word / code the line says is allowed")

    from PIL import Image, ImageDraw, ImageFont

    def font(sz):
        for p in (os.path.join(ROOT, "library", "fonts", "Montserrat-Bold.ttf"), r"C:\Windows\Fonts\arialbd.ttf",
                  "/System/Library/Fonts/Supplemental/Arial Bold.ttf", "/Library/Fonts/Arial.ttf"):
            if os.path.exists(p):
                return ImageFont.truetype(p, sz)
        return ImageFont.load_default()

    snap = os.path.join(TMP, "snap.png")
    ff("-ss", "5", "-i", VIDEO, "-frames:v", "1", snap)

    def slide_video(kind, path):
        im = Image.new("RGB", (1920, 1080), (245, 245, 250) if kind != "dark" else (18, 28, 60))
        d = ImageDraw.Draw(im)
        ink = (20, 20, 30) if kind not in ("dark", "gradient") else (240, 240, 250)
        if kind == "gradient":                                    # a PowerPoint theme: blue top-to-bottom gradient, 9 bullets
            yy = np.linspace(0, 1, 1080)[:, None, None]
            im = Image.fromarray((np.array([20, 60, 140]) + np.array([30, 60, 80]) * yy + 0 * np.ones((1, 1920, 1))).astype(np.uint8))
            d = ImageDraw.Draw(im)
            d.text((100, 70), "Transmission Line Losses", font=font(78), fill=ink)
            for i, t in enumerate(["Corona discharge at high voltage", "Resistive heating of conductors", "Dielectric losses in cables",
                                   "Skin effect at higher frequencies", "Reactive power flow", "Bundled conductors reduce corona",
                                   "Line sag and temperature", "Insulator leakage current", "Harmonics from converters"]):
                d.text((140, 230 + i * 92), "- " + t, font=font(46), fill=ink)
        elif kind == "student":
            d.rectangle((0, 0, 1920, 170), fill=(20, 60, 140))
            d.text((80, 40), "HIGH VOLTAGE IN TRANSMISSION LINES", font=font(70), fill=(255, 255, 255))
            d.text((80, 200), "DET30053 POWER SYSTEM - GROUP 4", font=font(46), fill=ink)
            ph = Image.open(snap).convert("RGB")
            for i, (nm, sid) in enumerate([("AHMAD BIN ALI", "08DET21F1001"), ("NUR AISYAH", "08DET21F1023"), ("LIM WEI JIE", "08DET21F1045")]):
                im.paste(ph.resize((320, 400)), (160 + i * 580, 330))
                d.text((160 + i * 580, 760), nm, font=font(40), fill=ink)
                d.text((160 + i * 580, 820), sid, font=font(36), fill=ink)
            d.text((80, 960), "Lecturer: Pn. Siti   |   Politeknik", font=font(34), fill=ink)
        else:
            d.text((100, 80), "Transmission Line Losses", font=font(80), fill=ink)
            for i, t in enumerate(["Corona discharge at high voltage", "Resistive heating of conductors", "Dielectric losses",
                                   "Skin effect at higher frequencies", "Reactive power flow", "Bundled conductors"]):
                d.text((140, 260 + i * 110), "- " + t, font=font(50), fill=ink)
        im.resize((1280, 720)).save(os.path.join(TMP, "slide.png"))
        ff("-i", os.path.join(TMP, "slide.png"), "-vf", "zoompan=z='1+0.0004*on':d=180:s=1280x720:fps=30",
           "-c:v", "libx264", "-preset", "veryfast", "-pix_fmt", "yuv420p", path)

    for kind in ("student", "bullets", "dark", "gradient"):
        p = os.path.join(TMP, f"slide_{kind}.mp4")
        slide_video(kind, p)
        why = G.slide_reason(p, line)
        ok(why and why.startswith("slide / text card"), f"a made-up {kind} slide (slow push-in) is refused: {why}")
        ok(G.slide_reason(p, "the lecture slides of the course") is None, f"...but kept for a line about lecture slides ({kind})")
    # a hacker / code screen: lines of text on a plain dark background IS the footage for a line about hackers, code, email
    mono = next((ImageFont.truetype(f, 26) for f in (r"C:\Windows\Fonts\consola.ttf", "/System/Library/Fonts/Menlo.ttc",
                                                     "/Library/Fonts/Courier New.ttf") if os.path.exists(f)), None) or font(26)
    code = ["def breach(target):", "    for port in scan(target):", "        if open_port(port):", "            inject(payload, port)",
            "    keys = dump_hashes()", "    return crack(keys)", "", "while True:", "    host = next(queue)", "    log(host.ip, host.os)",
            "    if breach(host):", "        exfiltrate('/var/db')", "    sleep(0.2)", "# root shell opened", "sudo cat /etc/shadow",
            "Access granted", "Downloading 4.2 GB ...", "Connection closed"]
    cdir = os.path.join(TMP, "code")
    os.makedirs(cdir, exist_ok=True)
    for k in range(60):
        im = Image.new("RGB", (1280, 720), (4, 8, 4))
        d = ImageDraw.Draw(im)
        for i in range(19):
            d.text((60, 20 + i * 36 - (k * 3) % 36), code[(i + k // 12) % len(code)], font=mono, fill=(40, 230, 90))
        im.save(os.path.join(cdir, f"{k:03d}.png"))
    cp = os.path.join(TMP, "code_scroll.mp4")
    ff("-framerate", "15", "-i", os.path.join(cdir, "%03d.png"), "-c:v", "libx264", "-preset", "veryfast", "-pix_fmt", "yuv420p", "-r", "30", cp)
    for hl in ("hackers broke into the bank's network and stole forty million dollars",
               "the programmer wrote thousands of lines of code in one night", "a single phishing email gave them the passwords"):
        ok(G.slide_reason(cp, hl) is None, f"a code-screen clip is kept for '{hl[:45]}...'")
    print(f"  --  (for a line about power lines the same clip: {G.slide_reason(cp, line) or 'kept'})")
    for name, src in (("mandelbrot zoom", "mandelbrot=size=1280x720:rate=30"), ("cellular texture", "cellauto=s=1280x720:rule=110"),
                      ("test pattern with text", "testsrc2=size=1280x720:rate=30")):
        p = os.path.join(TMP, "tex.mp4")
        ff("-f", "lavfi", "-i", src, "-t", "4", "-c:v", "libx264", "-preset", "veryfast", "-pix_fmt", "yuv420p", p)
        ok(G.slide_reason(p, line) is None, f"moving footage is never a slide: {name}")
    stock = sorted(glob.glob(os.path.join(ROOT, "library", "stock", "*.mp4")))
    bad = [os.path.basename(p) for p in stock if G.slide_reason(p, "")]
    ok(not bad, f"none of the {len(stock)} shipped library clips (charts, phones, screens, offices) is called a slide" + (f": {bad}" if bad else ""))
    ok(G.slide_prob(stock[0] if stock else VIDEO, 0.1, line) is None, "the picture-check opinion is off with YTA_NO_GATE=1 (no model)")

    # ---------------------------------------------------------------- 8. lane logins
    print("proxy lane logins:")
    P1 = f"http://alice:{SECRET_PW}A@10.0.0.1:8001"
    P2 = f"http://bob:{SECRET_PW}B@10.0.0.2:8002"
    P1b = f"http://alice:{SECRET_PW}C@10.0.0.1:8001"              # the same host:port, a new password / session
    P1c = f"http://alice:{SECRET_PW}D@10.0.0.1:8001"

    def cookies(path, sid):
        with open(path, "w", encoding="utf-8") as fh:
            fh.write("# Netscape HTTP Cookie File\n")
            for dom in (".youtube.com", ".google.com"):
                for nm in ("SID", "__Secure-3PSID", "LOGIN_INFO"):
                    fh.write(f"{dom}\tTRUE\t/\tTRUE\t1999999999\t{nm}\t{sid}{nm}\n")
            fh.write(".youtube.com\tTRUE\t/\tFALSE\t1999999999\tPREF\tf6=40000000\n")
        return path

    os.chdir(TMP)                                               # no cookies.txt in the folder the tool runs in
    home = cookies(os.path.join(TMP, "cookies.txt"), SECRET_SID)
    spare = cookies(os.path.join(TMP, "spare_cookies.txt"), SECRET_SID2)
    spare2 = cookies(os.path.join(TMP, "spare2_cookies.txt"), SECRET_SID2 + "X")
    env(f"YTA_PROXY={P1}", f"YTA_PROXIES={P2}")
    lab = netproxy.attach_cookies(1, spare)
    ls = netproxy.lanes()
    ok(ls[0]["cookies"] and ls[0]["mark"].startswith("login:"), "lane 1 has its own login (cookies <n> <file>)")
    lid = ls[0]["mark"][6:]
    copy = os.path.join(TMP, "Downloads_www.youtube.com_cookies.txt")
    shutil.copy(home, copy)                                     # the member's case: a copy of the home cookies.txt
    e = raises(lambda: netproxy.attach_cookies(2, copy), ValueError)
    ok(e is not None and "same YouTube login as your home cookies.txt" in str(e) and "DIFFERENT spare Google account" in str(e)
       and not netproxy.lanes()[1]["cookies"], "a copy of the home cookies.txt as a lane login is refused, in plain words, with the steps")
    e = raises(lambda: netproxy.attach_cookies(2, home), ValueError)
    ok(e is not None and "home cookies.txt" in str(e), "...and so is cookies.txt itself")
    # one spare Google account on two lanes is ALLOWED again (Papa Tahibou TALL, 2026-10-26: its own account per proxy is the best setup,
    # sharing works - a failing lane that shares its login gets one hint, further down)
    INFO12 = "Proxy lanes 1 and 2 share one YouTube login - fine while they work; if one gets bot checks, give it its own spare account"
    lid2 = "L" + netproxy.lanes()[1]["id"][3:13]
    SAID.clear()
    e = raises(lambda: netproxy.attach_cookies(2, spare), ValueError)
    ls = netproxy.lanes()
    ok(e is None and ls[1]["cookies"] and ls[1]["mark"] == f"login:{lid2}" and os.path.exists(os.path.join(LANES, f"cookies_{lid2}.txt"))
       and ls[0]["mark"] == f"login:{lid}" and ls[0]["cookies"],
       "the same spare account on a 2nd lane is ALLOWED: saved for lane 2, lane 1's login untouched")
    ok(SAID == ["INFO: " + INFO12], f"...said in ONE calm INFO line - no refusal, no warning ({SAID})")
    ok(not netproxy.login_warnings(), "...and no warning at the start of a run (fetch / rushes)")
    netproxy.attach_cookies(1, spare)
    respare = shutil.copy(spare, os.path.join(TMP, "spare_again_cookies.txt"))     # the same login exported again
    netproxy.attach_cookies(1, respare)
    ok(netproxy.lanes()[0]["cookies"] and netproxy.lanes()[0]["mark"] == f"login:{lid}", "the SAME login on the SAME lane again is fine")
    netproxy.attach_cookies(2, "off")
    ok(not netproxy.lanes()[1]["cookies"] and os.path.exists(os.path.join(LANES, f"cookies_{lid}.txt")), "cookies 2 off removes lane 2's login only")
    # the reported bug: import --replace with the same proxies dropped the login
    lst = os.path.join(TMP, "proxies.txt")
    open(lst, "w", encoding="utf-8").write(f"{P1}\n{P2}\n")
    res = netproxy.import_file(lst, replace=True)
    ls = netproxy.lanes()
    ok(ls[0]["cookies"] and ls[0]["mark"] == f"login:{lid}" and res["kept_login"], "import --replace with the same proxies keeps lane 1's login")
    open(lst, "w", encoding="utf-8").write(f"{P1b}\n{P2}\n")
    res = netproxy.import_file(lst, replace=True)
    ls = netproxy.lanes()
    ok(ls[0]["proxy"] == P1b and ls[0]["mark"] == f"login:{lid}" and ls[0]["cookies"], "a new password / session on the same host:port keeps it too")
    open(lst, "w", encoding="utf-8").write(f"{P1}\n{P1c}\n{P2}\n")
    netproxy.import_file(lst, replace=True)
    ok(not any(l["mark"] for l in netproxy.lanes()), "two NEW sessions on that host:port: never guessed (the login goes to neither)")
    # a gateway (one host:port, the session in the user name - the page's recommended residential setup; ship review 2026-10-26):
    # a refreshed session list keeps every lane's login, a line edited in the box keeps its login, and a login that no new
    # session can be given is KEPT and said - never deleted in silence
    import contextlib
    GW = lambda s: f"http://user-session-{s}:{SECRET_PW}@gate.example.com:7000"
    LOST = os.path.join(LANES, "lost")
    env(f"YTA_PROXY={GW('aaa')}", f"YTA_PROXIES={GW('bbb')}", f"YTA_PROXIES={P2}")
    netproxy.attach_cookies(1, spare); netproxy.attach_cookies(2, spare2)
    g1, g2 = [l["mark"] for l in netproxy.lanes()[:2]]
    open(lst, "w", encoding="utf-8").write(f"{GW('ccc')}\n{GW('ddd')}\n{P2}\n")
    res = netproxy.import_file(lst, replace=True)
    ls = netproxy.lanes()
    ok([l["mark"] for l in ls[:2]] == [g1, g2] and ls[0]["cookies"] and ls[1]["cookies"] and ls[0]["proxy"] == GW("ccc")
       and len(res["kept_login"]) == 2 and not res["lost_login"],
       "a refreshed gateway session list (import --replace, 2 sessions -> 2 new ones): each lane keeps its own login, in order")
    st = netproxy.save_list(f"{GW('eee')}\n{ls[1]['label']}\n{ls[2]['label']}")
    ls = netproxy.lanes()
    ok(ls[0]["proxy"] == GW("eee") and ls[0]["mark"] == g1 and ls[0]["cookies"] and ls[1]["mark"] == g2 and st["kept_login"] == 1
       and not st["lost_login"], "the page's box: ONE gateway line pasted with a new session keeps its login (the other kept masked)")
    open(lst, "w", encoding="utf-8").write(f"{GW('fff')}\n{GW('ggg')}\n{GW('hhh')}\n{P2}\n")
    res = netproxy.import_file(lst, replace=True)
    ls = netproxy.lanes()
    ok(not any(l["mark"] for l in ls) and len(res["lost_login"]) == 2
       and all(os.path.exists(os.path.join(LOST, f"cookies_{m[6:]}.txt")) and not os.path.exists(os.path.join(LANES, f"cookies_{m[6:]}.txt"))
               for m in (g1, g2)),
       "2 sessions -> 3 new ones: which gets which is never guessed - both logins are KEPT (.lanes/lost/), not deleted")
    t = res["lost_login"][0]
    ok(t.startswith("Proxy lane 1 lost its own YouTube login") and "gate.example.com:7000" in t and "kept for 30 days" in t
       and "add this login to my proxy lane N: " + os.path.join(LOST, f"cookies_{g1[6:]}.txt") in t and "N = 1, 2 or 3" in t,
       f"...said in plain words with the way back: {t}")
    out3 = io.StringIO()
    with contextlib.redirect_stdout(out3):
        netproxy._import_cli([lst, "--replace"])                    # the same list again: nothing lost now, the kept ones stay
        netproxy._print_lanes()
    st = netproxy.lanes_status()
    ok(len(st["lost_login"]) == 2 and out3.getvalue().count("NOTE: Proxy lane") == 2 and SECRET_PW not in out3.getvalue() + json.dumps(st),
       "`status` and the page's proxy box keep saying it (NOTE / lost_login) until it is given back - never a password")
    k1 = netproxy.lost_logins()[0]
    netproxy.attach_cookies(2, k1["path"])                          # "add this login to my proxy lane 2: <that path>"
    ls = netproxy.lanes()
    left = netproxy.lost_logins()
    ok(ls[1]["cookies"] and not os.path.exists(k1["path"]) and len(left) == 1 and left[0]["lanes"] == [1, 3]
       and "N = 1 or 3" in left[0]["text"], "given back with `cookies 2 <that path>`: lane 2 uses it, its kept copy goes, the other still waits")
    netproxy.attach_cookies(1, spare); netproxy.attach_cookies(3, spare2)
    ok(not netproxy.lost_logins() and not os.path.exists(LOST), "every proxy on that gateway has its own login now: the kept one goes")
    env(f"YTA_PROXY={GW('fff')}", f"YTA_PROXIES={GW('ggg')}")
    netproxy.attach_cookies(1, spare)
    netproxy.save_list(f"{GW('x1')}\n{GW('x2')}\n{GW('x3')}")
    ok(len(netproxy.lost_logins()) == 1, "(one kept again)")
    d = json.load(open(os.path.join(LOST, "lost.json"), encoding="utf-8"))
    json.dump({k: dict(v, at=v["at"] - 31 * 86400) for k, v in d.items()}, open(os.path.join(LOST, "lost.json"), "w", encoding="utf-8"))
    ok(not netproxy.lost_logins() and not os.path.exists(LOST), "a kept login nobody took back goes after 30 days")
    netproxy.attach_cookies(1, spare)
    netproxy.save_list(f"{GW('y1')}\n{GW('y2')}\n{GW('y3')}\n{GW('y4')}")
    ok(len(netproxy.lost_logins()) == 1, "(one kept again)")
    netproxy.save_list(P2)
    ok(not netproxy.lost_logins() and not os.path.exists(LOST), "the gateway's proxies removed: the kept login goes with them")
    # one IP per user name on a gateway (a new password for every user, the list re-ordered): the login stays with ITS user
    W = lambda u, pw: f"http://{u}:{pw}@p.example.net:80"
    env(f"YTA_PROXY={W('acct-1', SECRET_PW + 'o')}", f"YTA_PROXIES={W('acct-2', SECRET_PW + 'o')}")
    netproxy.attach_cookies(2, spare)
    m2 = netproxy.lanes()[1]["mark"]
    open(lst, "w", encoding="utf-8").write("\n".join(W(u, SECRET_PW + "n") for u in ("acct-3", "acct-2", "acct-1")) + "\n")
    res = netproxy.import_file(lst, replace=True)
    ls = netproxy.lanes()
    ok(ls[1]["proxy"] == W("acct-2", SECRET_PW + "n") and ls[1]["mark"] == m2 and ls[1]["cookies"] and not ls[0]["mark"]
       and not ls[2]["mark"] and not res["lost_login"],
       "one IP per user name (a new password for all, the list re-ordered): the login stays with ITS user name")
    netproxy._put([])                                               # Remove all
    ok(not netproxy.lanes()[0]["proxy"] and not os.path.exists(LOST), "Remove all: nothing kept")
    env(f"YTA_PROXY={P1}", f"YTA_PROXIES={P2}")
    netproxy.attach_cookies(1, spare)
    lid = netproxy.lanes()[0]["mark"][6:]
    st = netproxy.save_list(f"{P1}\n{netproxy.lanes()[1]['label']}")   # lane 1 pasted again in full, lane 2 kept masked
    ok(netproxy.lanes()[0]["mark"] == f"login:{lid}" and netproxy.lanes()[0]["cookies"] and st.get("kept_login") == 1,
       "the page's box: a proxy pasted again in full keeps its login")
    netproxy.save(P1)                                           # `netproxy set` / POST /api/proxy {"url"} with the same proxy
    ok(netproxy.lanes()[0]["mark"] == f"login:{lid}" and netproxy.lanes()[0]["cookies"], "`netproxy set` with the same proxy keeps its login")
    netproxy.save(P1b)
    ok(netproxy.lanes()[0]["proxy"] == P1b and netproxy.lanes()[0]["mark"] == f"login:{lid}" and netproxy.lanes()[0]["cookies"],
       "...and with a new password / session on the same host:port")
    ok(netproxy.lanes()[1]["proxy"] == P2 and not netproxy.lanes()[1]["mark"], "the other lanes' lines are untouched")
    netproxy.save(P1)
    netproxy.attach_cookies(1, spare2)
    ok(netproxy.lanes()[0]["mark"] == f"login:{lid}", "a new login file for the lane keeps its file name (cookies <n> <file> again)")
    netproxy.attach_cookies(1, "off")
    ok(not os.path.exists(os.path.join(LANES, f"cookies_{lid}.txt")) and not netproxy.lanes()[0]["mark"], "cookies 1 off removes that file")
    netproxy.attach_cookies(1, spare2)
    lid = netproxy.lanes()[0]["mark"][6:]
    netproxy.save(f"http://carol:{SECRET_PW}E@10.0.0.9:8009")      # another address: that login was made through the old IP
    ok(not netproxy.lanes()[0]["mark"] and not os.path.exists(os.path.join(LANES, f"cookies_{lid}.txt")),
       "`netproxy set` with a proxy on another address: the old lane's login goes with its file (never left behind)")
    # two lanes on ONE spare account (allowed): each lane sends its OWN login file - checked in the cookies a request really gets
    import contextlib
    P3 = f"http://dave:{SECRET_PW}F@10.0.0.3:8003"
    MARK = ".youtube.com\tTRUE\t/\tFALSE\t1999999999\tYTA_TEST_LANE\t{}\n"      # a plain cookie (no login one): which file it is
    os.makedirs(LANES, exist_ok=True)
    for k_ in ("1", "2"):
        shutil.copy(spare, os.path.join(LANES, f"cookies_Lsh{k_}.txt"))
        open(os.path.join(LANES, f"cookies_Lsh{k_}.txt"), "a", encoding="utf-8").write(MARK.format("lane" + k_))
    env(f"YTA_PROXY={P1}   # login:Lsh1", f"YTA_PROXIES={P2}   # login:Lsh2", f"YTA_PROXIES={P3}")

    def whose(path):                                            # which file a request got: its lane mark, else the home login, else none
        if not path or not os.path.exists(path):
            return "none"
        m = re.search(r"\tYTA_TEST_LANE\t(\w+)", open(path, encoding="utf-8").read())
        if m:
            return m.group(1)
        mk = netproxy._login_marks(path)
        return "home" if mk & netproxy._login_marks(home) else "other" if mk else "none"

    ls = netproxy.lanes()
    ok(ls[0]["cookies"].endswith("cookies_Lsh1.txt") and ls[1]["cookies"].endswith("cookies_Lsh2.txt") and not ls[2]["cookies"]
       and netproxy.shared_with(1) == [2] and netproxy.shared_with(2) == [1] and netproxy.shared_with(3) == []
       and not any("login_of" in l or "login_file" in l for l in ls),
       "one spare account on lanes 1 and 2: each keeps its OWN login file (nothing blanked, nothing moved)")
    _ff, _fck = fetch.__file__, fetch.COOKIES_TXT
    fetch.__file__ = os.path.join(TMP, "studio", "fetch.py")    # fetch's home cookies.txt = the fake one in TMP (never this PC's):
    fetch.COOKIES_TXT = home                                    # (_yt_base reads COOKIES_TXT, set once at import - __file__ alone
    from studio import cookiecopy as _CCX                       # left this PC's real cookies.txt in the run)
    _CCX.drop_tag("fetch")                                      # fetch keeps one login copy per lane for a run: fresh copies - this
    #                                                             process's own only, through studio.cookiecopy (security report 1,
    #                                                             M-04: never every yta_cookies_* of the PC's temp folder - a running
    #                                                             studio's downloads keep theirs)
    sent = {}
    try:
        for l in ls:
            with netproxy.using(l):
                sent[l["n"]] = (whose(fetch._yt_base().get("cookiefile")), whose(fetch._yt_base(own_login=False).get("cookiefile")),
                                whose(netproxy.with_lane_login({"cookiefile": home}).get("cookiefile")),
                                whose(netproxy.apply({"cookiefile": home}).get("cookiefile")))
    finally:
        fetch.__file__, fetch.COOKIES_TXT = _ff, _fck
    ok(sent[1] == ("lane1",) * 4, f"lane 1's requests carry lane 1's own file (a fetch run, a search ahead, with_lane_login, apply): {sent[1]}")
    ok(sent[2] == ("lane2",) * 4, f"lane 2's requests carry lane 2's own file - never lane 1's, never the home cookies.txt: {sent[2]}")
    ok(sent[3][:2] == ("home", "none"), f"control: lane 3 has no login - a run's own lane takes cookies.txt, a search ahead none: {sent[3][:2]}")
    # a YouTube call made OUTSIDE every lane (the Autopilot channel's views check, the Niche Finder, Shorts find / source) goes
    # through proxy 1 - so it carries lane 1's own login, never the home cookies.txt through a proxy that has its own login
    fetch.__file__, fetch.COOKIES_TXT = os.path.join(TMP, "studio", "fetch.py"), home
    try:
        out1 = (netproxy._cur() is None, (netproxy.ridden() or {}).get("n"), whose(netproxy.lane_cookies()),
                whose(netproxy.apply({"cookiefile": home}).get("cookiefile")),
                whose(netproxy.with_lane_login({"cookiefile": home}).get("cookiefile")), whose(fetch._yt_base().get("cookiefile")))
        env(f"YTA_PROXY={P3}", f"YTA_PROXIES={P1}   # login:Lsh1", f"YTA_PROXIES={P2}   # login:Lsh2")   # proxy 1 without a login
        out0 = (netproxy.proxy() == P3, whose(netproxy.apply({"cookiefile": home}).get("cookiefile")))
        env("YTA_LANES_DIRECT=1", f"YTA_PROXY={P1}   # login:Lsh1", f"YTA_PROXIES={P2}   # login:Lsh2")  # lane 1 = the home internet
        outd = ((netproxy.ridden() or {}).get("n"), whose(netproxy.apply({"cookiefile": home}).get("cookiefile")),
                netproxy.lanes_status()["login_info"], netproxy.shared_hint(3))
    finally:
        fetch.__file__, fetch.COOKIES_TXT = _ff, _fck
        env(f"YTA_PROXY={P1}   # login:Lsh1", f"YTA_PROXIES={P2}   # login:Lsh2", f"YTA_PROXIES={P3}")
    ok(out1 == (True, 1, "lane1", "lane1", "lane1", "lane1"),
       f"outside every lane: the call rides proxy 1's lane and carries ITS own login (lane_cookies, apply, with_lane_login, fetch): {out1}")
    ok(out0 == (True, "home"), f"control: outside every lane with proxy 1 WITHOUT its own login: cookies.txt as before: {out0}")
    ok(outd[:2] == (2, "lane1") and outd[2] == ["Proxy lanes 2 and 3 share one YouTube login - fine while they work; if one gets bot "
                                                "checks, give it its own spare account"]
       and outd[3].startswith("Proxy lane 3 uses the same YouTube login (the same spare Google account) as proxy lane 2.")
       and "my proxy lane 3" in outd[3],
       "with `direct on` (lane 1 = the home internet): the first proxy is lane 2 outside a lane too, and the INFO line / hint say "
       "'proxy lane N' - the lane numbers of status and Test all, never 'proxy N'")
    # status / the page: a calm INFO line, never PROBLEM / WARNING
    st = netproxy.lanes_status()
    r1, r2, r3 = st["lanes"]
    ok(r1["shared_with"] == [2] and r2["shared_with"] == [1] and r3["shared_with"] == [] and r1["cookies"] and r2["cookies"]
       and not (r1["same_login"] or r2["same_login"] or r3["same_login"]), "status: lanes 1 and 2 share one account, nothing flagged")
    ok(st["login_info"] == [INFO12] and "login_problems" not in st, f"the page's proxy box: ONE calm INFO line ({st['login_info']})")
    out2 = io.StringIO()
    with contextlib.redirect_stdout(out2):
        netproxy._print_lanes()
    ok(out2.getvalue().count("INFO: " + INFO12) == 1 and "PROBLEM" not in out2.getvalue() and "WARNING" not in out2.getvalue(),
       "`status` prints the INFO line once - no PROBLEM, no WARNING")
    ok(not netproxy.login_warnings(), "fetch / rushes say nothing about it at the start of a run")
    page = open(os.path.join(ROOT, "app", "static", "index.html"), encoding="utf-8").read()
    EN = json.load(open(os.path.join(ROOT, "app", "static", "i18n", "en.json"), encoding="utf-8"))   # the page's texts (interface languages)
    guide = EN.get("idx.pxy.best_its_own_spare", "")
    ok("s.login_info" in page and 't("idx.pxy.info"' in page and "INFO - " in EN.get("idx.pxy.info", "") and "login_problems" not in page
       and "needs its OWN spare" not in page + json.dumps(EN) and '"idx.pxy.best_its_own_spare"' in page
       and "Best: its own spare Google account for each proxy" in guide and "sharing one account between several proxies works" in guide,
       "the page shows login_info as INFO lines; its guide: best its own account per proxy, sharing works (no 'each needs its own' rule)")
    # test / Test all: each lane tested with its own file; the hint only on a FAILING lane that shares its login
    HINT2 = ("Proxy lane 2 uses the same YouTube login (the same spare Google account) as proxy lane 1. YouTube can block an account it sees "
             "from two places at once - if this proxy keeps failing, give it its own spare Google account")
    calls, BLOCKED = [], {"2", "3"}
    oct_ = lambda p: re.search(r"@10\.0\.0\.(\d+):", p).group(1)
    _ip, _yt = netproxy._ip, netproxy._yt_check

    def yt_fake(p, ck=""):
        calls.append((oct_(p), whose(ck)))
        if oct_(p) in BLOCKED:
            raise RuntimeError("ERROR: [youtube] aqz-KE-bpKQ: Sign in to confirm you're not a bot. Use --cookies-from-browser or --cookies")
        return 1080
    netproxy._ip = lambda p, alive=None: ("203.0.113." + (oct_(p) if p else "200"), 0.1)        # one IP per proxy (no "same IP" verdict)
    netproxy._yt_check = yt_fake
    try:
        res = netproxy.test(say=None)
    finally:
        netproxy._ip, netproxy._yt_check = _ip, _yt
    rows = res["lanes"]
    ok(("1", "lane1") in calls and ("2", "lane2") in calls and ("3", "none") in calls,
       f"test: each lane is tested with its OWN login file (lane 1's, lane 2's, none on lane 3): {calls}")
    ok(rows[0]["ok"] and "same YouTube login" not in rows[0]["verdict"], "test: lane 1 works - no hint on a working lane (it shares the account too)")
    ok(not rows[1]["ok"] and "YouTube blocks this proxy too" in rows[1]["verdict"] and rows[1]["verdict"].count(HINT2) == 1
       and "add this login to my proxy lane 2" in rows[1]["verdict"] and "never one that owns a channel" in rows[1]["verdict"]
       and netproxy.GUIDE in rows[1]["verdict"], "test: lane 2 is blocked AND shares lane 1's account -> the hint (once), with the steps")
    ok(not rows[2]["ok"] and "same YouTube login" not in rows[2]["verdict"], "test: lane 3 is blocked too, but shares no login -> no hint")
    ok(HINT2 in res["verdict"] and not res["ok"], "the page's Test all result carries the hint for lane 2")
    print(f"  --  the hint: {rows[1]['verdict'][rows[1]['verdict'].index('Proxy lane 2 uses'):]}")
    # rushes over the three lanes: each lane downloads with its own file; lane 2 meets bot checks -> ONE hint line for it
    from studio import rushes
    RUSH = []

    class LaneYDL:
        def __init__(self, o):
            self.o = o

        def __enter__(self):
            return self

        def __exit__(self, *a):
            return False

        def close(self):
            pass

        def extract_info(self, url, download=True, process=True):   # every look records the login file it carries
            n_ = netproxy._cur()["n"]
            RUSH.append((n_, whose(self.o.get("cookiefile"))))
            if n_ == 2:
                raise RuntimeError("ERROR: [youtube] abcdefghij0: Sign in to confirm you're not a bot. Use --cookies-from-browser or --cookies")
            raw = {"id": url[-11:], "title": "A film", "channel": "Someone", "duration": 600,
                   "formats": [{"url": "https://example.invalid/f.mp4", "vcodec": "avc1", "height": 1080}]}
            return self.process_ie_result(raw) if process else raw

        def process_ie_result(self, info, download=True):
            time.sleep(0.4)
            open(self.o["outtmpl"].replace("%(ext)s", "mp4"), "wb").write(b"\0" * 1000)
            return {**info, "height": 1080}
    _R, _Y, _G, _C = rushes.ROOT, yt_dlp.YoutubeDL, rushes.GAP_S, netproxy.check
    rushes.ROOT, yt_dlp.YoutubeDL, rushes.GAP_S, netproxy.check = TMP, LaneYDL, 0.05, (lambda: "")   # no real proxy, no YouTube
    os.makedirs(os.path.join(TMP, "projects", "rshare"), exist_ok=True)
    netproxy._HINTED.clear(); SAID.clear()
    try:
        rushes._download("rshare", [f"abcdefghij{k}:s{k}" for k in range(6)], audio=True)
    finally:
        rushes.ROOT, yt_dlp.YoutubeDL, rushes.GAP_S, netproxy.check = _R, _Y, _G, _C
    hints = [s for s in SAID if "uses the same YouTube login" in s]
    fails2 = sum(1 for n_, _ in RUSH if n_ == 2)
    ok(RUSH and all(w == f"lane{n_}" for n_, w in RUSH if n_ in (1, 2)) and all(w in ("home", "none") for n_, w in RUSH if n_ == 3),
       f"rushes: lane 1 downloads with lane 1's file, lane 2 with lane 2's, cookies.txt only on lane 3 ({sorted(set(RUSH))})")
    ok(fails2 >= 2 and len(hints) == 1 and hints[0].startswith("[rushes] [lane 2] " + HINT2),
       f"rushes: lane 2 met {fails2} bot checks -> ONE hint line for it (once per run per lane), none for the working lanes")
    # fetch through lane 2: every lookup meets a bot check -> ONE hint line; the same on lane 3 (no shared login): none
    hs = os.path.join(TMP, "projects", "hshare")
    os.makedirs(hs, exist_ok=True)
    json.dump({"subject": "zzqx", "photo_every": 0, "shots": [
        {"id": 1, "kind": "video", "start": 0, "text": "zzqx qqzz footage", "queries": ["zzqx qqzz"]}]},
        open(os.path.join(hs, "plan.json"), "w", encoding="utf-8"))
    json.dump({"duration": 8.0}, open(os.path.join(hs, "words.json"), "w", encoding="utf-8"))
    HITS3 = [{"id": f"zzqxclip00{k}", "title": f"zzqx qqzz footage {k}", "duration": 58} for k in range(3)]

    def bot_lookup(vid):
        raise fetch.BotCheck("ERROR: [youtube] x: Sign in to confirm you're not a bot")
    _search, _lk, _ah, _C = fetch._yt_search, fetch._lookup, fetch._Ahead.__dict__["start"], netproxy.check
    fetch._yt_search = lambda q, limit=8, cc=True, own_login=True: [dict(h) for h in HITS3]
    fetch._lookup, fetch.SEARCH_GAP_S, netproxy.check = bot_lookup, 0, (lambda: "")
    fetch._Ahead.start = lambda *a, **k: None                  # no searches ahead on the other lanes in this dry run
    fetch._BOT.clear(); fetch._BOT["n"] = 0
    fres = {}
    try:
        for n_ in (2, 3):
            netproxy._HINTED.clear(); SAID.clear()
            with netproxy.using(netproxy.lanes()[n_ - 1]):
                fetch._fetch("hshare")
            fres[n_] = ([s for s in SAID if "uses the same YouTube login" in s], sum(1 for s in SAID if "asked for a bot check" in s))
    finally:
        fetch._yt_search, fetch._lookup, fetch.SEARCH_GAP_S, netproxy.check = _search, _lk, _gap, _C
        fetch._Ahead.start = _ah
    ok(fres[2][1] >= 2 and len(fres[2][0]) == 1 and fres[2][0][0].startswith("[fetch] " + HINT2),
       f"fetch on lane 2: {fres[2][1]} bot checks -> ONE hint line (once per run per lane)")
    ok(fres[3][1] >= 2 and not fres[3][0], f"fetch on lane 3 (no shared login): {fres[3][1]} bot checks, no hint")
    # linkdl: the block / 403 message of a link download on lane 2 names the shared login; on lane 3 it does not
    from studio import linkdl
    with netproxy.using(netproxy.lanes()[1]):
        lk2, f2 = str(linkdl._proxy_block()), linkdl._fix403()
    with netproxy.using(netproxy.lanes()[2]):
        lk3 = str(linkdl._proxy_block())
    netproxy._STATE.clear()                                     # _proxy_block rests those lanes 10 min in this process
    ok(lk2.count(HINT2) == 1 and HINT2 in f2 and "same YouTube login" not in lk3,
       "linkdl: a bot check / 403 through lane 2 carries the hint in its message; lane 3's does not")
    # what is NOT YouTube blocking the lane never brings the hint (review LOW): a 403 / 429 that is only digits inside a video id or
    # a stream URL, a private / members-only / removed video, the proxy's own answer before any YouTube call (the IP check, CONNECT)
    NOT_BLOCK = ["ERROR: [youtube] ab403cdEfgh: Video unavailable", "ERROR: [youtube] x-429-yzABC: Video unavailable",
                 "ERROR: [youtube] abcdefghijk: Video unavailable. This video is private",
                 "ERROR: [youtube] abcdefghijk: Private video. Sign in if you've been granted access to this video",
                 "YouTube refused the stream: ERROR: [youtube] zz403zz429z: Video unavailable. This video is private",
                 "ERROR: [youtube] q-403-q4290: Join this channel to get access to members-only content like this video",
                 "download failed: https://rr3---sn-x.googlevideo.com/videoplayback?itag=403&id=o-429&n=1 ended early",
                 "Tunnel connection failed: 403 Forbidden", netproxy._why_ip(RuntimeError("HTTP Error 403: Forbidden"), P2),
                 netproxy._why_ip(RuntimeError("HTTP Error 429: Too Many Requests"), P2),
                 netproxy._why_ip(RuntimeError("Tunnel connection failed: 429 Too Many Requests"), P2, "opening its connection to YouTube")]
    IS_BLOCK = ["ERROR: [youtube] ab403cdEfgh: Sign in to confirm you're not a bot. Use --cookies", "HTTP Error 403: Forbidden",
                "ERROR: unable to download video data: HTTP Error 429: Too Many Requests", "ffmpeg exited with code 3436169992",
                "YouTube refused the stream: HTTP Error 403: Forbidden", "YouTube only gives 360p through this proxy: use a residential proxy",
                "ERROR: [youtube] abcdefghijk: Private video ... Sign in to confirm you're not a bot"]
    hk = {}
    with netproxy.using(netproxy.lanes()[1]):                    # lane 2: shares lane 1's account
        for m_ in NOT_BLOCK + IS_BLOCK:
            netproxy._HINTED.clear()
            hk[m_] = bool(netproxy.hint_once(m_, out=lambda s: None))
    ok(not any(netproxy.is_block(m_) or hk[m_] for m_ in NOT_BLOCK),
       f"no hint for what is not a block: digits in a video id / URL, private / members-only, the proxy's own 403 / 429 before any "
       f"YouTube call ({[m_[:40] for m_ in NOT_BLOCK if netproxy.is_block(m_) or hk[m_]]})")
    ok(all(netproxy.is_block(m_) and hk[m_] for m_ in IS_BLOCK),
       f"...while a real block on that lane still gets it ({[m_[:40] for m_ in IS_BLOCK if not hk[m_]]})")
    ok(not linkdl._is403("ERROR: [youtube] a-403-bcdefg: Video unavailable") and not linkdl._is403("https://x/videoplayback?itag=403 x")
       and linkdl._is403("HTTP Error 403: Forbidden") and linkdl._is403("ffmpeg exited with code 3436169992"),
       "linkdl's 403 test (it brings the 403 advice + hint): never digits inside a video id or a URL")
    # Test all: lane 2's IP check (no YouTube call) answers 403 and lane 1's 429 - both share one account: the proxy's own failure, no hint
    IPFAIL = {"1": "HTTP Error 429: Too Many Requests", "2": "HTTP Error 403: Forbidden"}

    def ip_fake(p, alive=None):
        if p and oct_(p) in IPFAIL:
            raise RuntimeError(IPFAIL[oct_(p)])
        return ("203.0.113." + (oct_(p) if p else "200"), 0.1)
    calls.clear(); BLOCKED = set()
    netproxy._ip, netproxy._yt_check = ip_fake, yt_fake
    try:
        res = netproxy.test(say=None)
    finally:
        netproxy._ip, netproxy._yt_check = _ip, _yt
    v1, v2 = res["lanes"][0]["verdict"], res["lanes"][1]["verdict"]
    ok(not res["lanes"][0]["ok"] and not res["lanes"][1]["ok"] and res["lanes"][2]["ok"] and "same YouTube login" not in res["verdict"]
       and all("before any YouTube call" in v_ and "YouTube blocks" not in v_ for v_ in (v1, v2)) and [c_[0] for c_ in calls] == ["3"],
       f"Test all: a 403 / 429 from the IP check through lanes 1 and 2 (sharing one account) = the proxy's own failure, no YouTube "
       f"call, no hint ({v2[:90]})")
    # the IP check itself (a member's bug): an IP site hangs through some proxy networks (Cloudflare drops a Canadian ISP range)
    # while YouTube runs 4K through them - the next IP site answers, when none does YouTube itself decides, and a proxy that hangs on
    # YouTube too still fails at once. A fake yt-dlp opener: per (lane, host) an answer, an error, or a list of them in turn
    SITES, opened, touts = {}, [], []

    class FakeYDL:
        def __init__(self, o):
            self.k, self.o = (oct_(o["proxy"]) if o.get("proxy") else "home"), o

        def __enter__(self):
            return self

        def __exit__(self, *a):
            return False

        def urlopen(self, u):
            h = urlsplit(u).hostname
            opened.append((self.k, h)); touts.append(self.o.get("socket_timeout"))
            a_ = SITES.get((self.k, h), SITES.get((self.k, "*"), "203.0.113." + ("200" if self.k == "home" else self.k)))
            if isinstance(a_, list):
                a_ = a_.pop(0) if len(a_) > 1 else a_[0]
            if isinstance(a_, Exception):
                raise a_
            return io.BytesIO((json.dumps({"ip": a_}) if u == netproxy.IP_URL else a_ + "\n").encode())
    HANG = RuntimeError("The read operation timed out")
    PX = lambda code: RuntimeError(f"('Unable to connect to proxy', OSError('Tunnel connection failed: {code}'))")  # yt-dlp's words
    IP1, IP2, IP3 = (urlsplit(u_).hostname for u_ in netproxy.IP_URLS)     # the 1st / 2nd / 3rd IP-check site, in netproxy's order
    YT = "www.youtube.com"
    _ydl0 = yt_dlp.YoutubeDL

    def run_test(sites):
        SITES.clear(); SITES.update(sites); opened.clear(); touts.clear(); calls.clear(); netproxy._IP_SITE.clear(); netproxy._STATE.clear()
        yt_dlp.YoutubeDL, netproxy._yt_check = FakeYDL, yt_fake
        try:
            res_ = netproxy.test(say=None)
        finally:
            yt_dlp.YoutubeDL, netproxy._yt_check = _ydl0, _yt
        return res_["lanes"], res_["steps"]
    seen_ = lambda n: [h for k, h in opened if k == n]
    yt_ = lambda: sorted(c_[0] for c_ in calls)
    BLOCKED = set()
    r, steps = run_test({("1", IP1): HANG, ("2", "*"): HANG, ("2", YT): "ok", ("3", IP1): HANG,
                         ("3", IP2): RuntimeError("HTTP Error 403: Forbidden"), ("3", IP3): RuntimeError("HTTP Error 429: Too Many Requests")})
    ok(r[0]["ok"] and "203.0.113.x (with this lane's own YouTube login)" in r[0]["verdict"] and "sticky" not in r[0]["verdict"]
       and seen_("1") == [IP1, YT, IP2, IP2, IP2] and set(touts) == {10},
       f"IP check: the first site hangs through lane 1 -> one tiny YouTube request (it answers: not a dead proxy), the next site "
       f"answers, the sticky re-checks go straight to it, 10 s per site ({seen_('1')})")
    ok(r[1]["ok"] and "1080p" in r[1]["verdict"] and "its IP could not be checked" in r[1]["verdict"] and seen_("2") == [IP1, YT, IP2, IP3]
       and any("None of the 3 IP-check sites answered" in s_ for s_ in steps),
       f"IP check: NO site answers through lane 2 while YouTube does -> YouTube itself decides (works), the verdict says its sticky "
       f"session was not checked; lane 2 starts at the first site (lane 1's site is lane 1's) ({r[1]['verdict'][:110]})")
    ok(r[2]["ok"] and "its IP could not be checked" in r[2]["verdict"] and seen_("3") == [IP1, YT, IP2, IP3]
       and "same IP" not in r[1]["verdict"] + r[2]["verdict"] and yt_() == ["1", "2", "3"],
       f"IP check: a hang wins over the other sites' 403 / 429 (lane 3: YouTube decides), and two lanes without an IP are never "
       f"'the same IP' ({r[2]['verdict'][:90]})")
    sticky_ = [s_.split(" ")[1] for s_ in steps if "Same IP on 3 checks" in s_]
    ok(sticky_ == ["1"], f"IP check: 'Same IP on 3 checks (sticky session)' only for the lane whose 3 checks answered ({sticky_})")
    r, steps = run_test({("1", IP1): PX("504 Gateway Timeout"), ("2", IP1): PX("403 Forbidden"),
                         ("2", IP2): RuntimeError("HTTP Error 429: Too Many Requests"), ("3", "*"): HANG})
    ok(r[0]["ok"] and "203.0.113.x" in r[0]["verdict"] and seen_("1") == [IP1, YT, IP2, IP2, IP2],
       f"IP check: the proxy answers '504 Gateway Timeout' for one site (it timed out reaching it) -> the next site, the lane works "
       f"({r[0]['verdict'][:70]})")
    ok(r[1]["ok"] and "203.0.113.x" in r[1]["verdict"] and seen_("2") == [IP1, IP2, IP3, IP3, IP3],
       f"IP check: the proxy refuses one site (CONNECT 403, its block list), the next answers 429 -> the third answers; a refusal "
       f"needs no YouTube request ({seen_('2')})")
    ok(not r[2]["ok"] and r[2]["verdict"].startswith(netproxy.SLOW_PROXY) and seen_("3") == [IP1, YT] and yt_() == ["1", "2"],
       f"IP check: a dead proxy (the first site AND YouTube hang) fails at once - no other site, no full YouTube check "
       f"({r[2]['verdict'][:60]}, {seen_('3')})")
    LOGIN = RuntimeError("Unable to connect to proxy: Tunnel connection failed: 407 Proxy Authentication Required")
    r, steps = run_test({("1", "*"): LOGIN, ("2", IP1): "<html>Just a moment...</html>", ("3", "*"): RuntimeError("HTTP Error 403: Forbidden")})
    ok(not r[0]["ok"] and "refused the login" in r[0]["verdict"] and seen_("1") == [IP1],
       f"IP check: a wrong password stops at the first site (every site would fail alike), no YouTube call ({r[0]['verdict'][:60]})")
    ok(r[1]["ok"] and "203.0.113.x" in r[1]["verdict"] and seen_("2")[:2] == [IP1, IP2],
       "IP check: a page that is not an IP (a Cloudflare / captcha page) -> the next site")
    ok(not r[2]["ok"] and "before any YouTube call" in r[2]["verdict"] and seen_("3") == [IP1, IP2, IP3] and yt_() == ["2"],
       f"IP check: every site refuses lane 3 (403) -> the proxy's own failure, no YouTube call ({r[2]['verdict'][:70]})")
    UNREACH = RuntimeError("('Unable to connect to proxy', ConnectTimeoutError(<HTTPSConnection(host='10.0.0.2', port=8002)>, "
                           "'Connection to 10.0.0.2 timed out. (connect timeout=10.0)'))")
    r, steps = run_test({("1", "*"): PX("402 Payment Required"), ("2", "*"): UNREACH,
                         ("3", IP1): ["203.0.113.3", HANG], ("3", IP2): HANG, ("3", IP3): HANG})
    ok(not r[0]["ok"] and "out of data or expired" in r[0]["verdict"] and seen_("1") == [IP1]
       and not r[1]["ok"] and "can't reach the proxy" in r[1]["verdict"] and seen_("2") == [IP1],
       f"IP check: a dead plan (CONNECT 402) and a proxy that can't be reached stop at the first site too "
       f"({r[0]['verdict'][:40]} / {r[1]['verdict'][:40]})")
    ok(r[2]["ok"] and "203.0.113.x" in r[2]["verdict"] and "an IP re-check did not answer" in r[2]["verdict"] and yt_() == ["3"],
       f"IP check: the first check answers, then a re-check hangs on every site (YouTube answers) -> works, its IP kept, the verdict "
       f"says the sticky session was not confirmed ({r[2]['verdict'][:100]})")
    r, steps = run_test({("1", IP1): ["203.0.113.1", "203.0.113.9"], ("2", "*"): "203.0.113.7",
                         ("3", IP1): ["203.0.113.7", HANG], ("3", IP2): HANG, ("3", IP3): HANG})
    ok(not r[0]["ok"] and "changes IP on every request" in r[0]["verdict"] and seen_("1") == [IP1, IP1],
       f"IP check: a rotating proxy fails at the first re-check that differs ({seen_('1')})")
    ok(r[1]["ok"] and not r[2]["ok"] and "same IP as lane 2" in r[2]["verdict"],
       f"IP check: the IP kept when a re-check hangs still meets Test all's 'same IP as lane N' ({r[2]['verdict'][:60]})")
    netproxy._STATE.clear(); netproxy._IP_SITE.clear()
    # a lane with its OWN other spare account that fails: no hint either
    netproxy.attach_cookies(3, spare2)
    BLOCKED = {"3"}
    netproxy._ip = lambda p, alive=None: ("203.0.113." + (oct_(p) if p else "200"), 0.1)
    netproxy._yt_check = yt_fake
    try:
        res = netproxy.test(say=None)
    finally:
        netproxy._ip, netproxy._yt_check = _ip, _yt
    ok(res["lanes"][0]["ok"] and res["lanes"][1]["ok"] and not res["lanes"][2]["ok"] and "same YouTube login" not in res["verdict"]
       and netproxy.lanes_status()["login_info"] == [INFO12], "lane 3 with its own (other) spare account, blocked: no hint; lanes 1 + 2 work: none")
    # AdsPower --cookies carries a login too: a shared spare account is allowed, the home account still refused (a fake AdsPower)
    from studio import adspower as AP
    P4 = f"http://erin:{SECRET_PW}G@10.0.0.4:8004"
    env(f"YTA_PROXY={P1}   # login:Lsh1", f"YTA_PROXIES={P2}   # login:Lsh2", f"YTA_PROXIES={P3}", f"YTA_PROXIES={P4}   # adspower:prof9")
    ads = lambda sid: [{"domain": ".youtube.com", "name": nm, "value": f"{sid}{nm}", "path": "/", "secure": True, "httpOnly": True,
                        "expires": 1999999999} for nm in ("SID", "__Secure-3PSID", "LOGIN_INFO")]
    _ap0 = (AP._call, AP.profiles, AP._saved, AP.proxy_of)
    try:
        AP._call = lambda path, body=None, query=None: {"cookies": json.dumps(ads(SECRET_SID2))}    # lanes 1 and 2's account
        AP.profiles = lambda: [{"id": "prof9", "no": 9, "name": "downloads 9", "group": ""}]
        AP._saved = lambda rows: {}
        AP.proxy_of = lambda r, saved=None: (P4, "", netproxy.masked(P4))
        r_ = AP.use(["prof9"], "prof9")
        ok(r_["ok"] and "YouTube cookies saved for the lane of profile prof9" in r_["cookies"] and netproxy.lanes()[3]["cookies"]
           and netproxy.shared_with(4) == [1, 2] and "INFO: Proxy lanes 1, 2 and 4 share one YouTube login" in r_["cookies"],
           f"AdsPower --cookies with the account lanes 1 and 2 use: ALLOWED, saved, one INFO line ({r_['cookies'][:90]}...)")
        AP._call = lambda path, body=None, query=None: {"cookies": json.dumps(ads(SECRET_SID))}     # the home account
        e = raises(lambda: AP.cookies("prof9"), AP.AdsError)
        ok(e is not None and "same YouTube login as your home cookies.txt" in str(e) and "AdsPower profile prof9" in str(e)
           and not netproxy._login_marks(netproxy.lanes()[3]["cookies"]) & netproxy._login_marks(home),
           "...the home account is still refused (its steps name the AdsPower profile), nothing replaced")
    finally:
        AP._call, AP.profiles, AP._saved, AP.proxy_of = _ap0
    env(f"YTA_PROXY={P1}   # login:Lsh1", f"YTA_PROXIES={P2}   # login:Lsh2", f"YTA_PROXIES={P3}")
    netproxy.attach_cookies(1, "off")
    ls = netproxy.lanes()
    ok(not ls[0]["cookies"] and not os.path.exists(os.path.join(LANES, "cookies_Lsh1.txt")) and ls[1]["cookies"]
       and not netproxy.lanes_status()["login_info"] and not netproxy.shared_with(2), "cookies 1 off: lane 2 keeps its own login, no INFO line any more")
    netproxy._HINTED.clear()
    # a login that IS the home account, slipped in by hand: status / test / fetch say it
    os.makedirs(LANES, exist_ok=True)
    shutil.copy(home, os.path.join(LANES, "cookies_Lhomecopy.txt"))
    env(f"YTA_PROXY={P1}   # login:Lhomecopy", f"YTA_PROXIES={P2}")
    st = netproxy.lanes_status()
    ok(st["lanes"][0]["same_login"] == "home", "status: that lane's login is the home account")
    out = io.StringIO()
    import contextlib
    with contextlib.redirect_stdout(out):
        netproxy._print_lanes()
    ok("PROBLEM" in out.getvalue() and "home cookies.txt" in out.getvalue(), "status prints PROBLEM in plain words")
    ok(netproxy.login_warnings() and "home cookies.txt" in netproxy.login_warnings()[0], "fetch / rushes warn at the start of a run")
    calls = []
    _ip, _yt = netproxy._ip, netproxy._yt_check
    netproxy._ip = lambda p, alive=None: (calls.append("ip"), ("203.0.113." + ("9" if p else "1"), 0.1))[1]
    netproxy._yt_check = lambda p, ck="": calls.append(("yt", bool(ck))) or 1080
    try:
        res = netproxy.test(say=None)
    finally:
        netproxy._ip, netproxy._yt_check = _ip, _yt
    row = res["lanes"][0]
    ok(not row["ok"] and "home cookies.txt" in row["verdict"] and ("yt", True) not in calls,
       "test: PROBLEM for that lane without a YouTube call (it would only cost a bot check)")
    ok(res["lanes"][1]["ok"], "the other lane is tested as usual")
    os.chdir(ROOT)

    # ---------------------------------------------------------------- 9. trust store
    print("trust store (antivirus HTTPS scanning):")
    fake, count = types.ModuleType("truststore"), []
    fake.inject_into_ssl = lambda: count.append(1)
    real_ts = sys.modules.get("truststore")
    sys.modules["truststore"] = fake
    netproxy._TRUSTED.clear()
    try:
        env()
        netproxy.apply({}); netproxy.proxies("https://www.youtube.com/watch?v=x"); netproxy.apply({})
        netproxy.urlopen(f"http://127.0.0.1:{SPORT}/videoplayback?range=0-10", timeout=10).read()
    finally:
        if real_ts is not None:
            sys.modules["truststore"] = real_ts
    ok(count == [1], "loaded once, by the first YouTube path (apply / proxies / urlopen), before any request")

    # ---------------------------------------------------------------- 10. secrets
    print("no secrets:")
    every = "\n".join(EVERY + ERRS) + out.getvalue() + out2.getvalue() + json.dumps(netproxy.lanes_status())
    ok(SECRET_PW not in every and SECRET_SID not in every and SECRET_SID2 not in every,
       f"no proxy password and no cookie value in any of the {len(EVERY)} lines, {len(ERRS)} errors, the status or the page's lane list")
    marks = netproxy._login_marks(home)
    ok(marks and all(SECRET_SID not in m[1] for m in marks), "the login fingerprint is a salted hash, never the value")

    # ---------------------------------------------------------------- 11. a nested segment index (2026-11-22)
    # (the reader took every sidx entry for a fragment and read its count without checking it; reference_type 1 = the entry is
    # ANOTHER sidx box - a hierarchy or a daisy chain, what a muxer writes past 65,535 entries: a window then got an index box, or a
    # whole part of the video, as its "media". A 36-h YouTube stream measured that day has one flat box of 21,662 entries.)
    print("a nested segment index (sidx reference_type 1 = the entry is another sidx box) and an index that does not add up:")
    env()                                                       # (last: every check above runs as it did before this
                                                                #  section existed; here a direct connection, no lane)
    os.chdir(ROOT)
    FILES["nflat"] = os.path.join(TMP, "nflat.mp4")
    ff("-f", "lavfi", "-i", "testsrc2=size=320x180:rate=30", "-t", "60", "-c:v", "libx264", "-preset", "veryfast", "-g", "60",
       "-keyint_min", "60", "-sc_threshold", "0", "-pix_fmt", "yuv420p", "-movflags",
       "+frag_keyframe+empty_moov+global_sidx+default_base_moof", "-f", "mp4", FILES["nflat"])
    PARTS = _flat_parts(FILES["nflat"])
    NPOS = {}

    def nfile(name, data):
        FILES[name] = os.path.join(TMP, name + ".mp4")
        open(FILES[name], "wb").write(data)

    def nfmt(name):
        return dict(FMT, url=f"http://127.0.0.1:{SPORT}/{name}/videoplayback?itag=137", filesize=os.path.getsize(FILES[name]), duration=60.0)
    for how in ("hier", "clustered", "daisy"):
        data, NPOS[how] = _nested(PARTS, how)
        nfile(how, data)
    with ydl() as y:
        flat = R.index(y, nfmt("nflat"))[1]
    fl_bytes = [f for f, _ in PARTS[3]]
    ok(len(flat) == 30 and all(open(FILES["nflat"], "rb").read()[s[2]:s[3] + 1] == fl_bytes[k] for k, s in enumerate(flat)),
       "the flat index of the made stream: 30 fragments of 2 s, each one's bytes")
    ff("-ss", "47.3", "-t", "4", "-i", FILES["nflat"], "-an", "-c:v", "libx264", "-preset", "veryfast", "-pix_fmt", "yuv420p",
       os.path.join(TMP, "ncut_ref.mp4"))
    nref = frames(os.path.join(TMP, "ncut_ref.mp4"))
    for how in ("hier", "clustered", "daisy"):
        raw = open(FILES[how], "rb").read()
        with ydl() as y:
            idx = R.index(y, nfmt(how))
        segs = idx[1] if idx else []
        ok(len(segs) == 30 and [(s[0], s[1]) for s in segs] == [(s[0], s[1]) for s in flat]
           and all(raw[s[2]:s[3] + 1] == fl_bytes[k] for k, s in enumerate(segs)),
           f"{how}: every nested box followed - the same 30 fragments, the same times, each entry's bytes = that fragment's bytes")
        LOG.clear()
        wp = os.path.join(TMP, f"nwin_{how}.mp4")
        with ydl() as y:
            got = R.window(y, nfmt(how), 47.3, 4.0, wp)
        wb = open(wp, "rb").read() if got else b""
        tops, i_ = [], 0
        while i_ + 8 <= len(wb):
            tops.append(wb[i_ + 4:i_ + 8]); i_ += int.from_bytes(wb[i_:i_ + 4], "big")
        cut = os.path.join(TMP, f"ncut_{how}.mp4")
        if got:
            ff("-ss", f"{47.3 - got[0]:.6f}", "-t", "4", "-i", wp, "-an", "-c:v", "libx264", "-preset", "veryfast", "-pix_fmt", "yuv420p", cut)
        fr = frames(cut) if got else []
        diff = float(np.mean([np.abs(fr[k] - nref[k]).mean() for k in range(min(len(fr), len(nref)))])) if len(fr) else 99.0
        ok(got and got[0] <= 47.3 < got[1] and got[1] >= 51.3 and len(fr) == len(nref) and diff < 1.0
           and set(tops[2:]) <= {b"moof", b"mdat"} and all(not r["open"] and r["n"] <= R.CHUNK for r in LOG),
           f"{how}: a window deep in the video (47.3-51.3 s, across two parts) - frame-exact against a cut of the whole stream "
           f"({len(fr)} frames, mean diff {diff:.2f}); the file is the init + movie fragments only (no index box copied in)")
        if how == "hier":                                       # (clustered: every box sits in the first 64 KB; a daisy chain is
            asked = [tuple(int(x) for x in r["asked"].split("-")) for r in LOG if re.fullmatch(r"\d+-\d+", str(r["asked"]))]
            skipped = [p for p in NPOS[how][1:4] if not any(a <= p <= b for a, b in asked)]     # walked box after box up to it)
            ok(len(skipped) == 3, f"{how}: only the boxes that cover the window are read (+ the first): parts 2-4's boxes never asked "
                                  f"({len(LOG)} requests)")
    # what a reader must refuse - an index that does not add up: never a guessed byte range, no file written
    init_, ts_, ept_, fr_, tail_ = PARTS
    refs_ = [(0, len(f), d) for f, d in fr_]
    flat_box = _sidx_box(ts_, ept_, 0, refs_)

    def with_box(box):
        return init_ + box + b"".join(f for f, _ in fr_) + tail_
    vbad = bytearray(flat_box); vbad[8] = 2
    bad = {"count": with_box(_sidx_box(ts_, ept_, 0, refs_, count=len(refs_) - 1)),                  # its count does not fill the box
           "version": with_box(bytes(vbad)),                                                       # a version that does not exist
           "notsidx": with_box(_sidx_box(ts_, ept_, 0, [(1 if k == 23 else 0, s, d) for k, (_, s, d) in enumerate(refs_)])),
           "past": with_box(_sidx_box(ts_, ept_, 0, refs_[:-1] + [(0, refs_[-1][1] + 5000, refs_[-1][2])])),   # past the end
           "overlap": _nested(PARTS, "clustered", bad="overlap")[0],
           "start": _nested(PARTS, "hier", bad="start")[0], "lasts": _nested(PARTS, "hier", bad="lasts")[0],
           "shifted": with_box(_sidx_box(ts_, ept_, 24, refs_))}                                 # every entry 24 bytes off
    for k_, d_ in bad.items():
        nfile("bad_" + k_, d_)
    words = {"count": "says 29 entries, its box holds 30", "version": "version 2", "notsidx": "points at a 'moof' box",
             "past": "past the end of the stream", "overlap": "overlap", "start": "starts at 40.0",
             "lasts": "lasts 10.0", "shifted": "movie fragments"}
    for k_ in bad:
        wp = os.path.join(TMP, f"nbad_{k_}.mp4")
        with ydl() as y:
            e = raises(lambda: R.window(y, nfmt("bad_" + k_), 47.3, 4.0, wp), R.BadIndex)
        ok(e is not None and words[k_] in str(e) and not os.path.exists(wp),
           f"{k_}: refused with its reason, nothing written ({e})")
    real_max = R.SIDX_MAX
    R.SIDX_MAX = 3
    try:
        with ydl() as y:
            e = raises(lambda: R.window(y, nfmt("daisy"), 47.3, 4.0, os.path.join(TMP, "nbad_many.mp4")), R.BadIndex)
    finally:
        R.SIDX_MAX = real_max
    ok(e is not None and "more than 3 nested boxes" in str(e), f"a chain longer than SIDX_MAX boxes is refused, never a request storm ({e})")
    dest = os.path.join(TMP, "nbad_cut.mp4")
    e = raises(lambda: fetch._range_cut(nfmt("bad_shifted"), dest, 47.3, 4.0), R.BadIndex)
    ok(e is not None and not os.path.exists(dest) and not os.path.exists(dest + ".win.mp4"),
       "fetch's byte-range cut raises it (its caller says why, ffmpeg reads the window) - no clip, no .win.mp4 left")
    odd = [R.BadIndex("an index box of 5100540 bytes is not one this reader reads"),
           R.BadIndex("a nested index starts at 10060.000000 s, its parent says 10054.000000 s"),
           R.BadIndex("an index box of 4030 bytes: 403 forbidden too many"), RuntimeError("cut failed")]
    odd[3].__cause__ = odd[1]
    ok(not any(R.stalled(x) or R.refused(x) for x in odd[:3]) and not R.stalled(odd[3])
       and R.stalled(ConnectionResetError("[WinError 10054] forcibly closed")) and R.refused(Exception("HTTP Error 403: Forbidden")),
       "a BadIndex is never a stall or a refusal, whatever numbers its text holds (a bare 10054 / 10060 / 403 in a byte count or a time), "
       "also when it caused the error fetch sees - a real WinError 10054 and an HTTP 403 still are")
    from studio import reapchannel as RC
    spy, inside, real_frag, real_get = [], [False], R.fragments, R.get

    def frag_spy(*a, **k):
        inside[0] = True
        try:
            return real_frag(*a, **k)
        finally:
            inside[0] = False

    def get_spy(y, fmt, a, b, *k, **kw):
        if inside[0]:
            spy.append((a, b))
        return real_get(y, fmt, a, b, *k, **kw)
    R.fragments, R.get = frag_spy, get_spy
    try:
        with ydl() as y:
            rw = RC._dash_windows(y, nfmt("hier"), [(47.3, 51.3)], os.path.join(TMP, "rcw"))
    finally:
        R.fragments, R.get = real_frag, real_get
    p6 = NPOS["hier"][5]
    ok(rw and os.path.exists(os.path.join(TMP, "rcw_w1.mp4")) and len(spy) == 2 and not any(a <= p6 <= b for a, b in spy),
       f"the channel Reaper's byte-range windows: run by run too - part 6's index box between the two runs never copied ({spy})")
    made = [FILES.pop(k_) for k_ in list(FILES) if k_ == "nflat" or k_ in NPOS or k_.startswith("bad_")]
    for f_ in set(made + glob.glob(os.path.join(TMP, "n*_*.mp4")) + glob.glob(os.path.join(TMP, "rcw*"))):
        try:                                                    # (this section's files go at once - the temp folder at the end)
            os.remove(f_)
        except OSError:
            pass
    del PARTS, bad, raw
finally:
    os.chdir(ROOT)
    shutil.rmtree(TMP, ignore_errors=True)
print(f"ALL OK ({N[0]} checks)")
