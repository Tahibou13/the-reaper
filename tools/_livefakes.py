"""Fakes for tools/livewatch_selftest.py (the Live Clip Watcher) - everything on 127.0.0.1, nothing reaches Twitch.

  make_media(d, fmp4=False)  ONE ffmpeg call: 150 x 1-s segments, 640x360 30 fps h264 + AAC 48 kHz; a quiet 200 Hz hum (-40 dB) with
                             1 kHz tone bursts (0.3 s) at TONES and one loud 1.5-s burst at LOUD; + 3 black / silent ad segments
  FakeHLS(media)             a threaded HTTP server sliding a LIVE playlist in real time per channel path (/<login>/live.m3u8):
                             TARGETDURATION 1, a 5-segment window, EXT-X-PROGRAM-DATE-TIME = base + k before every segment (like
                             Twitch), an ad break (EXT-X-DATERANGE CLASS="twitch-stitched-ad" + EXTINF titles "Amazon" + the
                             discontinuities around it), a 404 window (offline), ENDLIST at the end; an fMP4 variant (EXT-X-MAP);
                             Twitch-like signed paths (/<login>/v1/playlist/<sig>.m3u8, Channel(seg_prefix="../segment/<sig>/")) and
                             segments that answer 404 (Channel(fail=[k, ...])); make_media(ts_offset=42112): Twitch's stream clock;
                             Channel(variants=[(name, w, h, fps)]): /<login>/master.m3u8 = a multivariant playlist like Twitch's usher
                             (STABLE-VARIANT-ID names each variant - e.g. only "chunked" = the source + "audio_only": no transcodes)
  FakeIRC(...)               an IRC server (TLS with a self-signed localhost certificate + plain), Twitch's login replies, a scheduled
                             script per channel (PRIVMSG with IRCv3 tags + tmi-sent-ts on the fake stream's clock, USERNOTICE, CLEARMSG,
                             CLEARCHAT, PING, RECONNECT, a hard drop, a "mute": the link stays open and silent, PINGs unanswered - half-open) and a record
                             of EVERY line each connection sent (+ its receive time: Conn.got_t); tls_untrusted=True: the TLS port
                             shows a certificate of ANOTHER CA (the client refuses it - what an antivirus that re-signs TLS does). CAP
                             ACKs exactly the caps asked for; a connection that did not get twitch.tv/tags receives every line WITHOUT its
                             tag block (Twitch does the same); PART is echoed; the hunter's events: "rate" (a steady chat for some
                             minutes) and "suspended" (Twitch's untagged NOTICE for a closed room)
  FakeCDN()                  the public preview pictures for the Livestream hunter (live / offline 302 / odd / 5xx / 429 / slow)"""
import datetime as _dt, http.server, json, os, socket, socketserver, ssl, subprocess, threading, time

TONES = (20, 45, 70, 95, 120)
LOUD = (100.0, 101.5)
N_SEG = 150
NO_WINDOW = 0x08000000 if os.name == "nt" else 0


def _ff(cmd, cwd):
    r = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, creationflags=NO_WINDOW)
    if r.returncode:
        raise RuntimeError(r.stderr[-400:])


def make_media(d, fmp4=False, n=N_SEG, ts_offset=None, ads=True):
    """ts_offset: the media's timestamps start there (s) - Twitch's own stream clock (its fMP4 / CMAF parts start at the stream's
    uptime, e.g. 42112 s: the 2026-11-17 live test)"""
    os.makedirs(d, exist_ok=True)
    tone = "+".join(f"between(t,{s},{s}+0.3)" for s in TONES)
    expr = (f"0.02*sin(2*PI*200*t)+0.8*sin(2*PI*1000*t)*({tone})+0.9*sin(2*PI*700*t)*between(t,{LOUD[0]},{LOUD[1]})")
    seg = ["-hls_segment_type", "fmp4", "-hls_fmp4_init_filename", "init.mp4", "-hls_segment_filename", "seg_%03d.m4s"] if fmp4 else \
          ["-hls_segment_filename", "seg_%03d.ts"]
    off = ["-output_ts_offset", str(ts_offset)] if ts_offset else []
    _ff(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "testsrc2=size=640x360:rate=30", "-f", "lavfi", "-i",
         f"aevalsrc='{expr}':s=48000:c=mono", "-t", str(n), "-c:v", "libx264", "-preset", "ultrafast", "-g", "30", "-keyint_min", "30",
         "-sc_threshold", "0", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "64k", "-ar", "48000", "-ac", "1"] + off + ["-f", "hls",
         "-hls_time", "1", "-hls_list_size", "0", "-hls_flags", "independent_segments"] + seg + ["media.m3u8"], d)
    if not fmp4 and ads:
        _ff(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "color=black:size=640x360:rate=30", "-f", "lavfi", "-i",
             "anullsrc=r=48000:cl=mono", "-t", "3", "-c:v", "libx264", "-preset", "ultrafast", "-g", "30", "-pix_fmt", "yuv420p",
             "-c:a", "aac", "-b:a", "64k", "-f", "hls", "-hls_time", "1", "-hls_list_size", "0", "-hls_segment_filename", "ad_%03d.ts",
             "ads.m3u8"], d)
    return d


def _iso(ts):
    return _dt.datetime.fromtimestamp(ts, _dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.%f")[:-3] + "Z"


class Channel:
    """one fake live channel: segment k (k = 0, 1, ...) is published when the stream has run k + 1 seconds; its PDT = base + k"""

    def __init__(self, media, base=None, ads=None, offline=None, end_after=None, fmp4=False, t0=None, n0=1000, window=5,
                 variants=None, seg_prefix="", fail=()):
        self.media, self.fmp4 = media, fmp4
        self.t0 = t0 if t0 is not None else time.time()
        self.base = base if base is not None else self.t0
        self.ads = ads                                    # (k_first, count): those segments are an ad break
        self.offline = offline                            # (k_from, seconds): the playlist answers 404
        self.end_after = end_after                        # k: ENDLIST after this segment
        self.n0, self.window = n0, window
        self.variants = variants                          # [(STABLE-VARIANT-ID, width, height, fps)] (width None: audio only)
        self.seg_prefix = seg_prefix                      # the segments' URI before their name (Twitch: "../segment/<signature>/")
        self.fail = set(fail)                             # k: that segment answers 404 (a segment that fails to download)
        self.hits = 0

    def master(self):
        """the multivariant playlist (Twitch's usher: STABLE-VARIANT-ID names each variant; each has its own URL - live.m3u8?v=<name>,
        the same live playlist) - None while the channel is offline"""
        if not self.variants or self.playlist() is None:
            return None
        out = ["#EXTM3U"]
        for name, w, h, fps in self.variants:
            if w:
                out.append(f'#EXT-X-STREAM-INF:BANDWIDTH=1500000,RESOLUTION={w}x{h},CODECS="avc1.64001F,mp4a.40.2",VIDEO="{name}",'
                           f'FRAME-RATE={float(fps):.3f},STABLE-VARIANT-ID="{name}"')
            else:
                out.append(f'#EXT-X-STREAM-INF:BANDWIDTH=160000,CODECS="mp4a.40.2",VIDEO="{name}",STABLE-VARIANT-ID="{name}"')
            out.append(f"live.m3u8?v={name}")
        return "\n".join(out) + "\n"

    def k_now(self):
        return int(time.time() - self.t0)                 # segments 0 .. k_now - 1 are published

    def is_ad(self, k):
        return bool(self.ads) and self.ads[0] <= k < self.ads[0] + self.ads[1]

    def playlist(self):
        k_now = self.k_now()
        if self.offline and self.offline[0] <= k_now < self.offline[0] + self.offline[1]:
            return None
        last = k_now if self.end_after is None else min(k_now, self.end_after + 1)
        first = max(0, last - self.window)
        if last <= first:
            return None
        out = ["#EXTM3U", "#EXT-X-VERSION:6" if self.fmp4 else "#EXT-X-VERSION:3", "#EXT-X-TARGETDURATION:1",
               f"#EXT-X-MEDIA-SEQUENCE:{self.n0 + first}"]
        if self.fmp4:
            out.append('#EXT-X-MAP:URI="init.mp4"')
        if self.ads:
            a0, an = self.ads
            if first < a0 + an and last > a0:
                out.append(f'#EXT-X-DATERANGE:ID="stitched-ad-{a0}",CLASS="twitch-stitched-ad",START-DATE="{_iso(self.base + a0)}",'
                           f'DURATION={an:.3f},X-TV-TWITCH-AD-ROLL-TYPE="MIDROLL",X-TV-TWITCH-AD-POD-FILLED-DURATION="{an}"')
        for k in range(first, last):
            ad = self.is_ad(k)
            if ad and not self.is_ad(k - 1) and k > first:
                out.append("#EXT-X-DISCONTINUITY")
            if not ad and self.is_ad(k - 1) and k > first:
                out.append("#EXT-X-DISCONTINUITY")
            out.append(f"#EXT-X-PROGRAM-DATE-TIME:{_iso(self.base + k)}")
            if ad:
                out += [f"#EXTINF:1.000,Amazon|{k}", f"ad_{(k - self.ads[0]) % 3:03d}.ts"]
            else:
                ext = "m4s" if self.fmp4 else "ts"
                name = f"gone_{k}.{ext}" if k in self.fail else f"seg_{k % N_SEG:03d}.{ext}"
                out += ["#EXTINF:1.000,live", f"{self.seg_prefix}{name}"]
        if self.end_after is not None and last > self.end_after:
            out.append("#EXT-X-ENDLIST")
        return "\n".join(out) + "\n"


class FakeHLS:
    def __init__(self):
        self.channels = {}
        fake = self

        class H(http.server.BaseHTTPRequestHandler):
            protocol_version = "HTTP/1.1"                 # keep-alive like a real CDN (an HTTP/1.0 fake raced urllib3's reuse)

            def log_message(self, *a):
                pass

            def send_error(self, code, message=None, explain=None):
                self.send_response(code)
                self.send_header("Content-Length", "0")
                self.end_headers()

            def do_GET(self):
                bits = [b for b in self.path.split("?")[0].split("/") if b]
                ch = fake.channels.get(bits[0]) if bits else None
                if not ch or len(bits) < 2:
                    self.send_error(404)
                    return
                name = bits[-1]                           # (a signed path like Twitch's: /<login>/v1/playlist/<signature>.m3u8,
                if name in ("live.m3u8", "master.m3u8") or (name.endswith(".m3u8") and len(bits) > 2):   # segments under
                    ch.hits += 1                                                                        # /<login>/v1/segment/<sig>/)
                    pl = ch.master() if name == "master.m3u8" else ch.playlist()
                    if pl is None:
                        self.send_error(404)
                        return
                    body = pl.encode()
                    ctype = "application/vnd.apple.mpegurl"
                else:
                    p = os.path.join(ch.media, os.path.basename(name))
                    if not os.path.isfile(p):
                        self.send_error(404)
                        return
                    body = open(p, "rb").read()
                    ctype = "video/mp2t" if p.endswith(".ts") else "video/mp4"
                self.send_response(200)
                self.send_header("Content-Type", ctype)
                self.send_header("Content-Length", str(len(body)))
                self.end_headers()
                try:
                    self.wfile.write(body)
                except OSError:
                    pass

        class S(socketserver.ThreadingMixIn, http.server.HTTPServer):
            daemon_threads = True
            allow_reuse_address = False

            def handle_error(self, request, client_address):
                import sys as _s
                if isinstance(_s.exc_info()[1], (ConnectionResetError, ConnectionAbortedError, BrokenPipeError)):
                    return                                # (a watch the test killed mid-request: expected)
                super().handle_error(request, client_address)

        self.srv = S(("127.0.0.1", 0), H)
        self.port = self.srv.server_address[1]
        self.th = threading.Thread(target=self.srv.serve_forever, daemon=True)
        self.th.start()

    def url(self):
        return f"http://127.0.0.1:{self.port}/{{login}}/live.m3u8"

    def master_url(self, login):
        return f"http://127.0.0.1:{self.port}/{login}/master.m3u8"

    def add(self, login, ch):
        self.channels[login] = ch
        return ch

    def close(self):
        self.srv.shutdown()
        self.srv.server_close()


# ------------------------------------------------------------------------------------------------ the fake Twitch chat
def make_cert(d):
    """a test CA + a localhost / 127.0.0.1 server certificate signed by it -> (ca.pem, server.pem, key.pem); the client trusts
    ca.pem only (YTA_LIVE_IRC_CA) - never this PC's own store"""
    from cryptography import x509
    from cryptography.hazmat.primitives import hashes, serialization
    from cryptography.hazmat.primitives.asymmetric import ec
    from cryptography.x509.oid import ExtendedKeyUsageOID, NameOID
    import ipaddress
    now = _dt.datetime.now(_dt.timezone.utc)
    ca_key = ec.generate_private_key(ec.SECP256R1())
    ca_name = x509.Name([x509.NameAttribute(NameOID.COMMON_NAME, "livewatch selftest CA")])
    ca = (x509.CertificateBuilder().subject_name(ca_name).issuer_name(ca_name).public_key(ca_key.public_key())
          .serial_number(x509.random_serial_number()).not_valid_before(now - _dt.timedelta(days=1)).not_valid_after(now + _dt.timedelta(days=2))
          .add_extension(x509.BasicConstraints(ca=True, path_length=0), True)
          .add_extension(x509.KeyUsage(digital_signature=True, content_commitment=False, key_encipherment=False, data_encipherment=False,
                                       key_agreement=False, key_cert_sign=True, crl_sign=True, encipher_only=False, decipher_only=False), True)
          .add_extension(x509.SubjectKeyIdentifier.from_public_key(ca_key.public_key()), False)
          .sign(ca_key, hashes.SHA256()))
    key = ec.generate_private_key(ec.SECP256R1())
    name = x509.Name([x509.NameAttribute(NameOID.COMMON_NAME, "localhost")])
    cert = (x509.CertificateBuilder().subject_name(name).issuer_name(ca_name).public_key(key.public_key())
            .serial_number(x509.random_serial_number()).not_valid_before(now - _dt.timedelta(days=1)).not_valid_after(now + _dt.timedelta(days=2))
            .add_extension(x509.SubjectAlternativeName([x509.DNSName("localhost"), x509.IPAddress(ipaddress.ip_address("127.0.0.1"))]), False)
            .add_extension(x509.BasicConstraints(ca=False, path_length=None), True)
            .add_extension(x509.ExtendedKeyUsage([ExtendedKeyUsageOID.SERVER_AUTH]), False)
            .add_extension(x509.AuthorityKeyIdentifier.from_issuer_public_key(ca_key.public_key()), False)
            .add_extension(x509.SubjectKeyIdentifier.from_public_key(key.public_key()), False)
            .sign(ca_key, hashes.SHA256()))
    cap, cp, kp = os.path.join(d, "ca.pem"), os.path.join(d, "server.pem"), os.path.join(d, "key.pem")
    open(cap, "wb").write(ca.public_bytes(serialization.Encoding.PEM))
    open(cp, "wb").write(cert.public_bytes(serialization.Encoding.PEM))
    open(kp, "wb").write(key.private_bytes(serialization.Encoding.PEM, serialization.PrivateFormat.PKCS8, serialization.NoEncryption()))
    return cap, cp, kp


class Conn:
    def __init__(self, sock, tls):
        self.sock, self.tls = sock, tls
        self.got, self.nick, self.chans, self.alive = [], None, set(), True
        self.got_t = []                                   # (the receive time of each line in got)
        self.caps = None                                  # the caps this connection asked for (None: no CAP REQ yet)
        self.tx = self.tx_tagged = 0                      # lines sent to this connection / of them still tagged
        self.t_open, self.t_close = time.time(), None
        self.lock = threading.Lock()
        self.pongs = []
        self.mute = False                                 # ("mute": the link stays open but says nothing, not even PONG - half-open)

    def tags(self):
        return self.caps is not None and "twitch.tv/tags" in self.caps

    def send(self, line):
        if line.startswith("@") and not self.tags():      # (no tags asked for: Twitch sends the line without its tag block)
            line = line.split(" ", 1)[1] if " " in line else ""
        self.tx += 1
        self.tx_tagged += line.startswith("@")
        with self.lock:
            try:
                self.sock.sendall((line + "\r\n").encode("utf-8"))
            except OSError:
                self.alive = False

    def drop(self):
        self.alive = False
        try:
            self.sock.shutdown(socket.SHUT_RDWR)
        except OSError:
            pass
        try:
            self.sock.close()
        except OSError:
            pass
        self.t_close = self.t_close or time.time()


class FakeIRC:
    """tls / plain: open that port (False = nothing listens there). script per channel: [(at_s, kind, data)] played against the
    channel's clock (t0 = when content second 0 was live on this PC, base = its PDT) - at_s = content seconds; kinds: "msg" {user,
    text, emotes?, id?, name?}, "burst" {n, text, users?, emote?}, "notice" {}, "clearmsg" {id}, "clearchat" {user?}, "ping", "reconnect",
    "drop" (closes every connection of that channel), "mute" (its connections stay open but silent: no line, no PONG), "rate"
    {per_min, minutes, users, min_s, bots?, cmds?} (a steady chat: per_min messages from `users` chatters in every "minute" of min_s
    seconds - 10 slices in the middle 60 % of each minute, the minutes aligned to multiples of min_s on this PC's clock - + `bots`
    bot lines and `cmds` "!command" lines a minute), "suspended" (NOTICE #chan :This channel does not exist or has been suspended.)"""

    def __init__(self, cert_dir, tls=True, plain=True, tls_untrusted=False):
        self.conns, self.lock = [], threading.Lock()
        self.scripts, self.stop_ev = {}, threading.Event()
        self.ports = {}
        self.ca, self.cert, self.key = make_cert(cert_dir)
        if tls_untrusted:                                 # (the TLS port's certificate comes from another CA: refused by the client,
            other = os.path.join(cert_dir, "untrusted")   #  which trusts self.ca only - like an antivirus re-signing TLS)
            os.makedirs(other, exist_ok=True)
            _, self.cert, self.key = make_cert(other)
        self._srv = []
        for kind, on in (("tls", tls), ("plain", plain)):
            s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            s.bind(("127.0.0.1", 0))
            self.ports[kind] = s.getsockname()[1]
            if on:
                s.listen(16)
                s.settimeout(0.5)
                self._srv.append(s)
                threading.Thread(target=self._accept, args=(s, kind == "tls"), daemon=True).start()
            else:
                s.close()                                 # (a closed port: connections are refused)
        threading.Thread(target=self._play, daemon=True).start()

    def seam(self):
        return f"127.0.0.1:{self.ports['tls']},{self.ports['plain']}"

    def _accept(self, s, tls):
        ctx = None
        if tls:
            ctx = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
            ctx.load_cert_chain(self.cert, self.key)
        while not self.stop_ev.is_set():
            try:
                c, _ = s.accept()
            except (socket.timeout, OSError):
                continue
            try:
                if ctx:
                    c.settimeout(10)
                    c = ctx.wrap_socket(c, server_side=True)
                c.settimeout(0.5)
            except (OSError, ssl.SSLError):
                c.close()
                continue
            cn = Conn(c, tls)
            with self.lock:
                self.conns.append(cn)
            threading.Thread(target=self._serve, args=(cn,), daemon=True).start()

    def _serve(self, cn):
        buf = b""
        while cn.alive and not self.stop_ev.is_set():
            try:
                d = cn.sock.recv(4096)
            except socket.timeout:
                continue
            except OSError:
                break
            if not d:
                break
            buf += d
            while b"\r\n" in buf:
                ln, buf = buf.split(b"\r\n", 1)
                line = ln.decode("utf-8", "replace")
                cn.got.append(line)
                cn.got_t.append(time.time())
                cmd = line.split(" ", 1)[0].upper()
                if cmd == "CAP":
                    want = line.split(":", 1)[1].split() if ":" in line else []
                    cn.caps = [c for c in want if c in ("twitch.tv/tags", "twitch.tv/commands", "twitch.tv/membership")]
                    cn.send(":tmi.twitch.tv CAP * ACK :" + " ".join(cn.caps))
                elif cmd == "NICK":
                    cn.nick = line.split(" ", 1)[1].strip()
                    for c, txt in (("001", "Welcome, GLHF!"), ("002", "Your host is tmi.twitch.tv"), ("003", "This server is rather new"),
                                   ("004", "-"), ("375", "-"), ("372", "You are in a maze of twisty passages."), ("376", ">")):
                        cn.send(f":tmi.twitch.tv {c} {cn.nick} :{txt}")
                elif cmd == "JOIN":
                    ch = line.split(" ", 1)[1].strip()
                    cn.chans.add(ch)
                    cn.send(f":{cn.nick}!{cn.nick}@{cn.nick}.tmi.twitch.tv JOIN {ch}")
                    cn.send(f"@emote-only=0;followers-only=-1;r9k=0;room-id=1;slow=0;subs-only=0 :tmi.twitch.tv ROOMSTATE {ch}")
                elif cmd == "PART":
                    ch = line.split(" ", 1)[1].strip()
                    cn.chans.discard(ch)
                    cn.send(f":{cn.nick}!{cn.nick}@{cn.nick}.tmi.twitch.tv PART {ch}")
                elif cmd == "PONG":
                    cn.pongs.append(time.time())
                elif cmd == "PING" and not cn.mute:
                    cn.send(":tmi.twitch.tv PONG tmi.twitch.tv :" + (line.split(":", 1)[1] if ":" in line else "tmi.twitch.tv"))
        cn.drop()

    def add(self, login, t0, base, script):
        self.scripts["#" + login] = {"t0": t0, "base": base, "ev": sorted(script, key=lambda e: e[0]), "i": 0}

    def _to(self, chan):
        with self.lock:
            return [c for c in self.conns if c.alive and chan in c.chans and not c.mute]

    def _play(self):
        mid = [0]
        while not self.stop_ev.is_set():
            now = time.time()
            for chan, sc in list(self.scripts.items()):
                while sc["i"] < len(sc["ev"]) and now >= sc["t0"] + sc["ev"][sc["i"]][0]:
                    at, kind, data = sc["ev"][sc["i"]]
                    sc["i"] += 1
                    self._emit(chan, sc, at, kind, data or {}, mid)
            time.sleep(0.05)

    def _emit(self, chan, sc, at, kind, data, mid):
        ts = int((sc["base"] + at) * 1000)
        conns = self._to(chan)
        if kind in ("msg", "burst"):
            n = data.get("n", 1)
            users = data.get("users") or [data.get("user") or "viewer"]
            for k in range(n):
                mid[0] += 1
                u = users[k % len(users)].lower()
                name = data.get("name") or u.capitalize()
                emotes = data.get("emotes", "25:0-4" if data.get("emote") else "")
                tags = (f"@badge-info=;badges=;color=#FF0000;display-name={name};emotes={emotes};id={data.get('id') or 'm%d' % mid[0]};"
                        f"mod=0;room-id=1;tmi-sent-ts={ts + k * 7};user-id={1000 + k}")
                for c in conns:
                    c.send(f"{tags} :{u}!{u}@{u}.tmi.twitch.tv PRIVMSG {chan} :{data.get('text', 'hello')}")
        elif kind == "notice":
            for c in conns:
                c.send(f"@msg-id=sub;login=fan;tmi-sent-ts={ts} :tmi.twitch.tv USERNOTICE {chan} :Fan subscribed")
        elif kind == "clearmsg":
            for c in conns:
                c.send(f"@login=x;room-id=1;target-msg-id={data['id']};tmi-sent-ts={ts} :tmi.twitch.tv CLEARMSG {chan} :bad words")
        elif kind == "clearchat":
            for c in conns:
                c.send(f"@room-id=1;tmi-sent-ts={ts} :tmi.twitch.tv CLEARCHAT {chan}" + (f" :{data['user']}" if data.get("user") else ""))
        elif kind == "ping":
            for c in conns:
                c.send("PING :tmi.twitch.tv")
        elif kind == "reconnect":
            for c in conns:
                c.send(":tmi.twitch.tv RECONNECT")
        elif kind == "drop":
            for c in conns:
                c.drop()
        elif kind == "mute":
            for c in conns:
                c.mute = True
        elif kind == "suspended":
            for c in conns:
                c.send(f":tmi.twitch.tv NOTICE {chan} :This channel does not exist or has been suspended.")
        elif kind == "rate":
            threading.Thread(target=self._rate, args=(chan, dict(data)), daemon=True).start()

    def _rate(self, chan, d):
        """a steady chat (the "rate" event): per_min messages a "minute" from `users` chatters, 10 slices a minute, each slice sent
        in the middle 60 % of the minute (far from its edges: a busy receiving PC still counts each minute exactly)"""
        per, mins, users = int(d.get("per_min", 30)), int(d.get("minutes", 1)), max(1, int(d.get("users", 10)))
        ms, bots, cmds = float(d.get("min_s", 60)), int(d.get("bots", 0)), int(d.get("cmds", 0))
        m0 = int(time.time() // ms) + 1
        sent = 0
        for m in range(mins):
            for j in range(10):
                at = (m0 + m) * ms + (0.2 + 0.06 * (j + 0.5)) * ms   # (the middle 60 % of the minute: far from its edges)
                while not self.stop_ev.is_set() and time.time() < at:
                    time.sleep(min(0.02, max(0.0, at - time.time())))
                if self.stop_ev.is_set():
                    return
                n = per * (j + 1) // 10 - per * j // 10
                lines = []
                for k in range(n):
                    u = f"chatter{(sent + k) % users}"
                    lines.append(f":{u}!{u}@{u}.tmi.twitch.tv PRIVMSG {chan} :rate line {sent + k}")
                sent += n
                if j == 0:
                    lines += [f":nightbot!nightbot@nightbot.tmi.twitch.tv PRIVMSG {chan} :a bot line" for _ in range(bots)]
                    lines += [f":chatter0!chatter0@chatter0.tmi.twitch.tv PRIVMSG {chan} :!points" for _ in range(cmds)]
                for c in self._to(chan):
                    for ln in lines:
                        c.send(ln)

    def all_lines(self):
        with self.lock:
            return [ln for c in self.conns for ln in c.got]

    def close(self):
        self.stop_ev.set()
        with self.lock:
            for c in self.conns:
                c.drop()
        for s in self._srv:
            try:
                s.close()
            except OSError:
                pass


# ------------------------------------------------------------------------------------------------ the fake preview-picture CDN (the hunter)
import io, re                                            # noqa: E402 (this part only)


def tiny_jpeg():
    """a small real JPEG (~300-650 bytes) - the 'live picture' every live login answers with"""
    try:
        from PIL import Image
        b = io.BytesIO()
        Image.new("RGB", (32, 18), (40, 40, 60)).save(b, "JPEG", quality=40)
        return b.getvalue()
    except Exception:                                     # noqa: BLE001
        return b"\xff\xd8\xff\xe0" + b"\x00" * 300 + b"\xff\xd9"


def jpeg_with(base, note):
    """the same JPEG with a comment segment (FF FE) right after its start marker: other bytes, still a valid picture"""
    c = note.encode("utf-8")[:60000]
    return base[:2] + b"\xff\xfe" + (len(c) + 2).to_bytes(2, "big") + c + base[2:]


class FakeCDN:
    """static-cdn.jtvnw.net's preview pictures for the Livestream hunter (studio/livehunt.py, seam YTA_HUNT_CDN): GET
    /previews-ttv/live_user_<login>-320x180.jpg answers per login mode - live (200 image/jpeg + an ETag; If-None-Match equal -> 304;
    each login its OWN bytes, jpeg_for(login): a real preview is a frame of that stream), offline (302 to
    /ttv-static/404_preview-320x180.jpg + X-404-Redirect: true, a 138-byte text/html body - Twitch's answer of 2026-11-17),
    placeholder200 (the risk-2 case: the SAME placeholder picture for every login, a plain 200 image/jpeg, one ETag), odd (200
    text/html), err500, err429 (Retry-After 2), slow (answers after `slow_s`, longer than the client's timeout); an unknown login is
    offline. Every request is recorded: (time, login, headers). HTTP/1.1 keep-alive like the real CDN"""

    def __init__(self, slow_s=12.0):
        self.modes, self.reqs, self.lock = {}, [], threading.Lock()
        self.jpeg, self.slow_s = tiny_jpeg(), slow_s
        self.placeholder = jpeg_with(self.jpeg, "404_preview")
        self.conns = 0
        fake = self

        class H(http.server.BaseHTTPRequestHandler):
            protocol_version = "HTTP/1.1"

            def log_message(self, *a):
                pass

            def setup(self):
                super().setup()
                with fake.lock:
                    fake.conns += 1

            def _send(self, code, body=b"", ctype="text/html", extra=None):
                self.send_response(code)
                self.send_header("Content-Type", ctype)
                self.send_header("Content-Length", str(len(body)))
                for k, v in (extra or {}).items():
                    self.send_header(k, v)
                self.end_headers()
                try:
                    self.wfile.write(body)
                except OSError:
                    pass

            def do_GET(self):
                path = self.path.split("?")[0]
                m = re.fullmatch(r"/previews-ttv/live_user_([a-z0-9_]+)-320x180\.jpg", path)
                login = m.group(1) if m else None
                with fake.lock:
                    fake.reqs.append((time.time(), login, dict(self.headers.items()), self.path))
                    mode = fake.modes.get(login, "offline")
                if not login:
                    self._send(404, b"not found")
                elif mode in ("live", "placeholder200"):
                    etag, body = (f'"{login}-1"', fake.jpeg_for(login)) if mode == "live" else ('"404-preview"', fake.placeholder)
                    if self.headers.get("If-None-Match") == etag:
                        self._send(304, b"", "image/jpeg", {"ETag": etag, "Cache-Control": "max-age=300"})
                    else:
                        self._send(200, body, "image/jpeg", {"ETag": etag, "Cache-Control": "max-age=300",
                                                             "Access-Control-Allow-Origin": "*"})
                elif mode == "offline":
                    body = (b"<html><head><title>302 Found</title></head><body><center><h1>302 Found</h1></center>"
                            b"<hr><center>CloudFront</center></body></html>\n")[:138].ljust(138, b" ")
                    self._send(302, body, "text/html", {"Location": f"http://127.0.0.1:{fake.port}/ttv-static/404_preview-320x180.jpg",
                                                        "X-404-Redirect": "true", "Cache-Control": "max-age=900"})
                elif mode == "odd":
                    self._send(200, b"<html>maintenance</html>", "text/html")
                elif mode == "err500":
                    self._send(503, b"busy")
                elif mode == "err429":
                    self._send(429, b"slow down", "text/plain", {"Retry-After": "2"})
                elif mode == "slow":
                    time.sleep(fake.slow_s)
                    self._send(200, fake.jpeg, "image/jpeg")
                else:
                    self._send(404, b"not found")

        class S(socketserver.ThreadingMixIn, http.server.HTTPServer):
            daemon_threads = True
            allow_reuse_address = False

            def handle_error(self, request, client_address):
                pass                                      # (a client that timed out mid-answer: expected in the slow case)

        self.srv = S(("127.0.0.1", 0), H)
        self.port = self.srv.server_address[1]
        self.th = threading.Thread(target=self.srv.serve_forever, daemon=True)
        self.th.start()

    def seam(self):
        return f"http://127.0.0.1:{self.port}"

    def jpeg_for(self, login):
        """the live picture of ONE login (its own bytes)"""
        return jpeg_with(self.jpeg, f"live_user_{login}")

    def set(self, **modes):
        with self.lock:
            self.modes.update(modes)

    def hits(self, login=None, since=0.0):
        with self.lock:
            return [r for r in self.reqs if r[0] >= since and (login is None or r[1] == login)]

    def close(self):
        self.srv.shutdown()
        self.srv.server_close()


# ------------------------------------------------------------------------------------------------ the fake YouTube (Live now + the watcher's chat)
YT_GAME_STYLE = "RICH_METADATA_RENDERER_STYLE_BOX_ART"


def yt_watch_page(vid, title, author="Fake Channel", game=None, start=None, live=True, upcoming=False, status="OK"):
    """a live video's watch page as a logged-out viewer gets it for a channel's /live - the real page's shapes (2026-11-18):
    canonical watch?v=, ytInitialPlayerResponse (videoDetails isLive, microformat liveBroadcastDetails isLiveNow + startTimestamp)
    followed by "var meta" (streamlink's own pattern), ytInitialData with the game's box-art chip when it has one"""
    vd = {"videoId": vid, "title": title, "author": author, "isLiveContent": True}
    if upcoming:
        vd["isUpcoming"] = True
    elif live:
        vd["isLive"] = True
    lb = {"isLiveNow": bool(live and not upcoming)}
    if start:
        lb["startTimestamp"] = _iso(start).replace("Z", "+00:00")
    pr = {"playabilityStatus": {"status": status}, "videoDetails": vd,
          "microformat": {"playerMicroformatRenderer": {"category": "Gaming", "liveBroadcastDetails": lb}}}
    rows = []
    if game:
        rows.append({"richMetadataRowRenderer": {"contents": [{"richMetadataRenderer": {"style": YT_GAME_STYLE,
                                                                                      "title": {"simpleText": game}}}]}})
    data = {"contents": {"twoColumnWatchNextResults": {"results": {"results": {"contents": [
        {"videoSecondaryInfoRenderer": {"metadataRowContainer": {"metadataRowContainerRenderer": {"rows": rows}}}}]}}}}}
    return ('<!DOCTYPE html><html><head><link rel="canonical" href="https://www.youtube.com/watch?v=' + vid + '"></head><body>'
            '<script nonce="x">var ytInitialPlayerResponse = ' + json.dumps(pr) + ";var meta = document.createElement('meta');</script>"
            '<script nonce="x">var ytInitialData = ' + json.dumps(data) + ";</script></body></html>")


def yt_channel_page(uc="UC" + "a" * 22):
    """a channel's own page (what /live answers when the channel is not live): canonical /channel/UC..., no player response"""
    return ('<!DOCTYPE html><html><head><link rel="canonical" href="https://www.youtube.com/channel/' + uc + '"></head><body>'
            '<script nonce="x">var ytInitialData = ' + json.dumps({"header": {"c4TabbedHeaderRenderer": {"title": "Fake"}}})
            + ";</script></body></html>")


def yt_msg(mid, w, name="viewer", text="hello", cid=None):
    """one addChatItemAction (a text message) - YouTube's shape"""
    return {"addChatItemAction": {"item": {"liveChatTextMessageRenderer": {
        "id": mid, "timestampUsec": str(int(w * 1e6)), "authorName": {"simpleText": name},
        "authorExternalChannelId": cid or ("UC" + (name + "x" * 22)[:22]), "message": {"runs": [{"text": text}]}}}}}


class FakeYT:
    """youtube.com for Live now's YouTube rows and the watcher's YouTube chat (seam YTA_LIVE_YT_BASE; i.ytimg.com's live picture from
    the same server): GET /@handle/live | /channel/UC.../live -> per channel mode: live (yt_watch_page - set_live(key, vid, title,
    game, start)), offline (yt_channel_page), upcoming, signin (a live behind a sign-in: LOGIN_REQUIRED), odd (a page that is
    neither: a consent wall), err500, err429 (Retry-After 2), err404; GET /vi/<id>/mqdefault_live.jpg -> a small JPEG of that video;
    GET /live_chat?is_popout=1&v=<id> -> the popout page (YouTube's key + client version + a continuation + the batch already on it:
    chat_batch(vid, [actions])), chat_off(vid) = "Chat is disabled"; POST /youtubei/v1/live_chat/get_live_chat -> the actions queued
    with push(vid, [actions]) + the next continuation (timeoutMs 50), end_chat(vid) = an answer without continuationContents. Every
    request is recorded: (time, method, path)"""

    def __init__(self):
        self.modes, self.lives, self.batches, self.queue, self.off, self.ended = {}, {}, {}, {}, set(), set()
        self.reqs, self.lock, self.jpeg = [], threading.Lock(), tiny_jpeg()
        self.polls = {}
        fake = self

        class H(http.server.BaseHTTPRequestHandler):
            protocol_version = "HTTP/1.1"

            def log_message(self, *a):
                pass

            def _send(self, code, body=b"", ctype="text/html; charset=utf-8", extra=None):
                body = body.encode("utf-8") if isinstance(body, str) else body
                self.send_response(code)
                self.send_header("Content-Type", ctype)
                self.send_header("Content-Length", str(len(body)))
                for k, v in (extra or {}).items():
                    self.send_header(k, v)
                self.end_headers()
                try:
                    self.wfile.write(body)
                except OSError:
                    pass

            def do_GET(self):
                path, _, q = self.path.partition("?")
                with fake.lock:
                    fake.reqs.append((time.time(), "GET", path))
                m = re.fullmatch(r"/(@[A-Za-z0-9._-]+|channel/UC[A-Za-z0-9_-]{22})/live", path)
                if m:
                    key = m.group(1).replace("channel/", "")
                    with fake.lock:
                        mode, lv = fake.modes.get(key, "offline"), fake.lives.get(key)
                    if mode == "live" and lv:
                        return self._send(200, yt_watch_page(**lv))
                    if mode == "upcoming" and lv:
                        return self._send(200, yt_watch_page(**dict(lv, upcoming=True)))
                    if mode == "signin" and lv:
                        return self._send(200, yt_watch_page(**dict(lv, status="LOGIN_REQUIRED")))
                    if mode == "odd":
                        return self._send(200, "<html><form action='https://consent.youtube.com/save'></form></html>")
                    if mode == "err500":
                        return self._send(503, "busy")
                    if mode == "err429":
                        return self._send(429, "slow down", "text/plain", {"Retry-After": "2"})
                    if mode == "err404":
                        return self._send(404, "not found")
                    return self._send(200, yt_channel_page())
                m = re.fullmatch(r"/vi/([A-Za-z0-9_-]{11})/mqdefault_live\.jpg", path)
                if m:
                    return self._send(200, jpeg_with(fake.jpeg, "yt_" + m.group(1)), "image/jpeg",
                                      {"Cache-Control": "public, max-age=300"})
                if path == "/live_chat":
                    v = re.search(r"(?:^|&)v=([A-Za-z0-9_-]{11})", q)
                    vid = v.group(1) if v else None
                    with fake.lock:
                        off, items = vid in fake.off, list(fake.batches.get(vid) or [])
                    if not vid or off:
                        return self._send(200, "<html><body><div>Chat is disabled for this live stream.</div></body></html>")
                    data = {"contents": {"liveChatRenderer": {"actions": items, "continuations": [
                        {"invalidationContinuationData": {"timeoutMs": 50, "continuation": "C-" + vid + "-0"}}]}}}
                    return self._send(200, '<html><script>ytcfg.set({"INNERTUBE_API_KEY":"FAKEKEY","INNERTUBE_CLIENT_VERSION":'
                                           '"2.20261118.01.00"});</script><script>window["ytInitialData"] = ' + json.dumps(data)
                                      + ";</script></html>")
                return self._send(404, "not found")

            def do_POST(self):
                path = self.path.partition("?")[0]
                n = int(self.headers.get("Content-Length") or 0)
                try:
                    body = json.loads(self.rfile.read(n) or b"{}") if n else {}
                except ValueError:
                    body = {}
                with fake.lock:
                    fake.reqs.append((time.time(), "POST", path))
                if path != "/youtubei/v1/live_chat/get_live_chat":
                    return self._send(404, "not found")
                m = re.fullmatch(r"C-([A-Za-z0-9_-]{11})-(\d+)", str(body.get("continuation") or ""))
                if not m:
                    return self._send(400, '{"error": "bad continuation"}', "application/json")
                vid, k = m.group(1), int(m.group(2))
                with fake.lock:
                    fake.polls[vid] = fake.polls.get(vid, 0) + 1
                    ended = vid in fake.ended
                    acts = [] if ended else fake.queue.pop(vid, [])
                if ended:
                    return self._send(200, json.dumps({"responseContext": {}}), "application/json")
                ans = {"continuationContents": {"liveChatContinuation": {"actions": acts, "continuations": [
                    {"invalidationContinuationData": {"timeoutMs": 50, "continuation": "C-%s-%d" % (vid, k + 1)}}]}}}
                return self._send(200, json.dumps(ans), "application/json")

        class S(socketserver.ThreadingMixIn, http.server.HTTPServer):
            daemon_threads = True
            allow_reuse_address = False

            def handle_error(self, request, client_address):
                pass

        self.srv = S(("127.0.0.1", 0), H)
        self.port = self.srv.server_address[1]
        self.th = threading.Thread(target=self.srv.serve_forever, daemon=True)
        self.th.start()

    def seam(self):
        return "http://127.0.0.1:%d" % self.port

    def set_live(self, key, vid, title, game=None, start=None, author="Fake Channel"):
        with self.lock:
            self.lives[key] = {"vid": vid, "title": title, "game": game, "start": start, "author": author}
            self.modes[key] = "live"

    def set(self, **modes):
        """set(**{"@handle": "offline"}) - a mode per channel key"""
        with self.lock:
            self.modes.update(modes)

    def chat_batch(self, vid, acts):
        with self.lock:
            self.batches[vid] = list(acts)
            self.off.discard(vid)

    def chat_off(self, vid):
        with self.lock:
            self.off.add(vid)

    def push(self, vid, acts):
        with self.lock:
            self.queue.setdefault(vid, []).extend(acts)

    def end_chat(self, vid):
        with self.lock:
            self.ended.add(vid)

    def hits(self, path_rx=None, since=0.0, method=None):
        with self.lock:
            return [r for r in self.reqs if r[0] >= since and (method is None or r[1] == method)
                    and (path_rx is None or re.search(path_rx, r[2]))]

    def close(self):
        self.srv.shutdown()
        self.srv.server_close()
