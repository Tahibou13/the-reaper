# The Reaper (Auto B-Roll Studio) - (c) 2026 Papa Tahibou TALL, Griovo. Proprietary software; see LICENSE.
"""AI33 (api.ai33.pro) - an ONLINE text-to-speech engine next to Fish Audio and the local engines (studio/voices.py).
Voices are the ElevenLabs voices ai33 resells: "ai33:<voice id>" (e.g. ai33:elevenlabs_dA8FBAV3PyQ1kS8tHqyE = Adrian Laurent).

  .env   AI33_KEY=...      the owner's own key. Read from .env at every use; sent ONLY as the xi-api-key header to
                           https://api.ai33.pro (API below is a constant); never printed, logged or stored (error texts are scrubbed).
         AI33_SPEED=1.07   optional: provider speed (1.05-1.10 allowed, default 1.07)

  python -m studio.voice_ai33 status
  python -m studio.voice_ai33 say [ai33:<id>] "text" | --file script.txt -o out.mp3 [--confirm]

COST: about 1.13 credits per character. Any generation longer than 1,000 characters prints the estimate and STOPS unless
confirmed (confirm=True, --confirm, or AI33_CONFIRM=1 in the environment of a pipeline run the owner approved). Short tests run free of it.

VOICES: default Adrian Laurent, fallback Ben (used only when the default fails, and said). Whispery voices are refused by id and by
name: every Etienne / Etienne, Laurent Deep, Gilles.

SYNTH(text, voice, out) -> same shape as studio.voice_fish.synth: POST /v3/text-to-speech (multipart text, voice_id, speed) -> poll
GET /v1/task/<id> -> download output_uri / metadata.audio_url -> pauses longer than 0.3 s shortened to 0.25 s -> FORCED ALIGNMENT of the
script's own words (studio.voices._force; the transcript when there is no aligner) -> -16 LUFS + the "AI voice" tag -> words."""
import os as _yo, sys as _ys; _ys.path.insert(0, _yo.path.dirname(_yo.path.dirname(_yo.path.abspath(__file__))))  # licence: also when run by path
from yta_license import require as _yta_require; _yta_require()
import os, re, shutil, sys, tempfile, time
from studio import voices as V

ROOT = V.ROOT
ENV_FILE = os.path.join(ROOT, ".env")
API = "https://api.ai33.pro"                 # the ONLY place the key is sent
DEFAULT_VOICE = "elevenlabs_dA8FBAV3PyQ1kS8tHqyE"       # Adrian Laurent
FALLBACK_VOICE = "elevenlabs_chNcgR0wN8kOhhJgnDGM"      # Ben
NAMES = {DEFAULT_VOICE: "Adrian Laurent", FALLBACK_VOICE: "Ben"}
SPEED = 1.07
SPEED_MIN, SPEED_MAX = 1.05, 1.10
CREDITS_PER_CHAR = 1.13
CONFIRM_OVER = 1000                          # characters: above this, an explicit confirm is required
CHUNK = 900                                  # max characters per request
POLL, POLL_LIMIT, TRIES = 3.0, 300, 3
PAUSE_MAX, PAUSE_KEEP, PAUSE_DB = 0.3, 0.25, -40.0
SR_F = 44100
# whispery voices (the owner's rule): refused by id and by name
BLOCKED_IDS = {"elevenlabs_28g18gLBPM5HBXcFXSdL", "elevenlabs_boxDtkT7vIGPntTHe9Ei", "elevenlabs_8XsGoBGiubBkLLQ0hupW",
               "elevenlabs_ZBWKGhtOBa1tJGLN2asL", "elevenlabs_KXnGOglEAYzwsTkeUWe6", "elevenlabs_9nKw0chWCLBXnqwaNycy"}
_BLOCK_NAME = re.compile(r"\b(etienne|gilles)\b|laurent\s*[-:,]?\s*deep", re.I)
_ID = re.compile(r"[A-Za-z0-9_-]{6,80}")
NO_KEY = "AI33 is not set up on this PC: add the line AI33_KEY=<your key> to the .env file in the studio folder (no restart needed)"


class Ai33Error(V.VoiceError):
    def __init__(self, msg, status=None, retry=False):
        super().__init__(msg)
        self.status, self.retry = status, retry


def _env(name):
    pat = re.compile(r"\s*(?:export\s+)?" + re.escape(name) + r"\s*=(.*)$")
    val, have = None, False
    try:
        with open(ENV_FILE, encoding="utf-8-sig", errors="replace") as f:
            have = True
            for line in f.read().splitlines():
                m = pat.match(line)
                if m:
                    val = m.group(1)
    except OSError:
        pass
    v = (val if val is not None else "" if have else os.environ.get(name, "")).strip()
    if len(v) >= 2 and v[0] in "'\"" and v[-1] == v[0]:
        return v[1:-1].strip()
    return re.split(r"\s+#", v, maxsplit=1)[0].strip()


def key():
    return _env("AI33_KEY")


def enabled():
    return bool(key())


def _scrub(s):
    s, k = str(s or ""), key()
    if k:
        s = s.replace(k, "***")
    return re.sub(r"(?i)bearer\s+[^\s\"']+", "Bearer ***", s)


def estimate(chars):
    """credits for this many characters"""
    return round(chars * CREDITS_PER_CHAR, 1)


def voice_id(voice):
    """"ai33:<id>" | "<id>" | "" -> the voice id (default Adrian Laurent). Whispery voices are refused (by id and by name)."""
    s = str(voice or "").strip()
    if s.lower().startswith("ai33:"):
        s = s[5:].strip()
    s = s or DEFAULT_VOICE
    if not _ID.fullmatch(s):
        raise Ai33Error(f"'{s[:40]}' is not an ai33 voice id")
    if s in BLOCKED_IDS or _BLOCK_NAME.search(s.replace("_", " ")):
        raise Ai33Error("this voice is whispery and is never used here (Etienne, Laurent Deep, Gilles are refused)")
    return s


def check_name(name):
    """refuse a voice by its display name (a voice list / name used instead of an id)"""
    if _BLOCK_NAME.search(re.sub(r"[^\w\s,:-]", "", str(name or ""))) and "adrian" not in str(name).lower():
        raise Ai33Error(f"'{str(name)[:40]}' is a whispery voice and is never used here")
    return name


def problem(voice, language=None):
    if not enabled():
        return NO_KEY
    try:
        voice_id(voice)
    except V.VoiceError as e:
        return str(e)
    return None


def _speed(speed):
    try:
        s = float(speed)
    except (TypeError, ValueError):
        s = SPEED
    s = float(_env("AI33_SPEED") or SPEED) if abs(s - 1.0) < 1e-6 else s     # the pipeline passes 1.0 = "no preference"
    return round(max(SPEED_MIN, min(SPEED_MAX, s)), 2)


def _req(method, path, **kw):
    k = key()
    if not k:
        raise Ai33Error(NO_KEY)
    R = V._rq()
    try:
        r = R.request(method, API + path, headers={"xi-api-key": k}, timeout=(10, 120), allow_redirects=False, **kw)
    except R.exceptions.RequestException as e:
        raise Ai33Error(f"AI33 cannot be reached ({type(e).__name__})", retry=True) from None
    if r.status_code in (401, 403):
        raise Ai33Error("AI33 refused the key in .env (AI33_KEY): it is wrong or expired", r.status_code)
    if r.status_code == 402:
        raise Ai33Error("AI33 has no credit left on this account", r.status_code)
    if r.status_code == 429 or r.status_code >= 500:
        raise Ai33Error(f"AI33 is busy ({r.status_code}): try again in a minute", r.status_code, retry=True)
    if r.status_code >= 300:
        raise Ai33Error(_scrub(f"AI33 refused the request ({r.status_code}: {(r.text or '')[:160]})"), r.status_code)
    try:
        return r.json()
    except ValueError:
        raise Ai33Error("AI33 sent an answer that is not JSON", r.status_code, retry=True) from None


def _download(url, dest):
    """the finished audio; a dropped connection is retried HERE (2026-12-16: a reset on the download killed a whole 10,000-
    character voice-over after its credits were spent - the paid part must never be generated twice)"""
    R = V._rq()
    last = None
    for k in range(6):
        try:
            r = R.get(url, timeout=(10, 120))        # the result URL is not ai33's API host: the key is NOT sent
            r.raise_for_status()
            if len(r.content) < 1000:
                raise Ai33Error("AI33 sent no audio", retry=True)
            with open(dest, "wb") as f:
                f.write(r.content)
            return
        except Ai33Error as e:
            last = e
        except R.exceptions.RequestException as e:
            last = Ai33Error(f"the AI33 audio could not be downloaded ({type(e).__name__})", retry=True)
        time.sleep(3 * (k + 1))
    raise last


def _one(text, vid, speed, dest):
    """one request -> mp3 at dest; returns the credit cost AI33 reports (or None)"""
    j = _req("POST", "/v3/text-to-speech", files={"text": (None, text), "voice_id": (None, vid), "speed": (None, str(speed))})
    tid = (j or {}).get("task_id")
    if not tid:
        raise Ai33Error(_scrub(f"AI33 gave no task ({str(j)[:160]})"))
    t0 = time.time()
    while time.time() - t0 < POLL_LIMIT:
        r = _req("GET", f"/v1/task/{tid}")
        st = r.get("status")
        if st == "done":
            url = r.get("output_uri") or (r.get("metadata") or {}).get("audio_url")
            if not url:
                raise Ai33Error("AI33 finished without an audio address", retry=True)
            _download(url, dest)
            return r.get("credit_cost")
        if st in ("error", "failed"):
            raise Ai33Error(_scrub(f"AI33 could not make the voice ({r.get('error_message') or st})"), retry=True)
        time.sleep(POLL)
    raise Ai33Error("AI33 took too long (no result in 5 minutes)", retry=True)


def _make(text, vid, speed, dest, notes):
    """one chunk with retries; the default voice failing for good -> the fallback Ben (said in notes)"""
    last = None
    for vv in ([vid] if vid != DEFAULT_VOICE else [vid, FALLBACK_VOICE]):
        for k in range(TRIES):
            try:
                c = _one(text, vv, speed, dest)
                if vv != vid:
                    notes.append(f"the default voice {NAMES[DEFAULT_VOICE]} failed ({_scrub(last)[:100]}): {NAMES[FALLBACK_VOICE]} was used")
                return c, vv
            except Ai33Error as e:
                last = e
                if not e.retry:
                    break
                time.sleep(2 * (k + 1))
    raise last


def shorten_pauses(wav_in, wav_out, max_pause=PAUSE_MAX, keep=PAUSE_KEEP, db=PAUSE_DB):
    """silences longer than max_pause (below `db`) are cut down to `keep` seconds (the first `keep` s of the pause stay).
    Returns how many pauses were shortened. A margin below the threshold (-2 dB) keeps loudnorm's gain from re-opening one."""
    import numpy as np
    y, sr = V._read(wav_in)
    hop = max(1, int(sr * 0.01))
    n = len(y) // hop
    if n == 0:
        V._write(wav_out, y, sr)
        return 0
    fr = y[:n * hop].reshape(n, hop)
    rms = np.sqrt(np.mean(fr.astype(np.float64) ** 2, axis=1) + 1e-12)
    quiet = 20 * np.log10(rms) < (db + 2.0)
    out, i, cut = [], 0, 0
    lim, kp = int(round(max_pause / 0.01)), int(round(keep / 0.01))
    while i < n:
        if not quiet[i]:
            j = i
            while j < n and not quiet[j]:
                j += 1
            out.append(y[i * hop:j * hop]); i = j
            continue
        j = i
        while j < n and quiet[j]:
            j += 1
        if j - i > lim:
            out.append(y[i * hop:(i + kp) * hop]); cut += 1
        else:
            out.append(y[i * hop:j * hop])
        i = j
    out.append(y[n * hop:])
    V._write(wav_out, np.concatenate(out).astype(np.float32), sr)
    return cut


def synth(text, voice, out_path, speed=1.07, language=None, progress=None, log=print, timing=True, qc=True, confirm=False, **_):
    """speak a script with an ai33 voice -> out_path (.mp3 / .wav) + the script's own words with times. Same returned dict as
    studio.voices.synth ("audio", "duration", "words", "engine", "label", "notes", ...) + "credits" (estimate), "voice_id"."""
    t0 = time.time()
    if not enabled():
        raise Ai33Error(NO_KEY)
    vid = voice_id(voice)
    lang = V.lang_code(language) if language else "fr"
    say_text = V.clean_text(text, lang)
    if not re.search(r"\w", say_text):
        raise V.VoiceError("there is nothing to say (the script is empty)")
    spoken, toks = V.speakable(say_text, lang)
    chars = len(spoken)
    est = estimate(chars)
    if chars > CONFIRM_OVER and not (confirm or _env("AI33_CONFIRM") == "1" or os.environ.get("AI33_CONFIRM") == "1"):
        msg = (f"AI33: {chars} characters = about {est:.0f} credits (chars x {CREDITS_PER_CHAR}). Over {CONFIRM_OVER} characters an "
               "explicit confirm is required: nothing was sent. Confirm with --confirm / confirm=True / AI33_CONFIRM=1")
        log("[ai33] " + msg)
        raise Ai33Error(msg)
    if chars > CONFIRM_OVER:
        log(f"[ai33] estimated cost: {est:.0f} credits ({chars} characters)")
    spd = _speed(speed)
    out_path = os.path.abspath(out_path)
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    tmpd = tempfile.mkdtemp(prefix=".ai33_", dir=os.path.dirname(out_path))
    notes, used, spent = [], vid, 0.0
    try:
        # a text that fits one request is read in ONE go: split parts restart the intonation at every join (2026-12-16, the
        # owner: "la voix doit être naturelle le maximum possible"); make_chunks caps parts at ~220-286 characters
        chunks = [{"text": spoken}] if len(spoken) <= CHUNK else V.make_chunks(spoken, max_chars=CHUNK)
        n = len(chunks)
        wavs = []
        for k, c in enumerate(chunks):
            V._say(progress, 5 + 60 * k / n, f"AI33 is speaking part {k + 1}/{n}")
            mp3 = os.path.join(tmpd, f"p{k:03d}.mp3")
            # a part already paid for (same text, voice, speed) is kept between runs: a rerun after a failure pays only the rest
            import hashlib
            cdir = os.path.join(ROOT, "library", "voices", "ai33_cache")
            os.makedirs(cdir, exist_ok=True)
            cpath = os.path.join(cdir, hashlib.sha1(f"{vid}|{spd}|{c['text']}".encode("utf-8")).hexdigest() + ".mp3")
            if os.path.isfile(cpath) and os.path.getsize(cpath) > 1000:
                shutil.copyfile(cpath, mp3)
                cost = 0
            else:
                cost, used = _make(c["text"], vid, spd, mp3, notes)
                if used == vid:                      # never file the fallback voice under the asked voice
                    try:
                        shutil.copyfile(mp3, cpath)
                    except OSError:
                        pass
            try:
                spent += float(cost or 0)
            except (TypeError, ValueError):
                pass
            w = os.path.join(tmpd, f"p{k:03d}.wav")
            V._ff(["-i", mp3, "-ac", "1", "-ar", str(SR_F), "-c:a", "pcm_s16le", w], "reading AI33's audio")
            wavs.append(w)
        import numpy as np
        ys = [V._read(w)[0] for w in wavs]
        gap = np.zeros(int(PAUSE_KEEP * SR_F), dtype=np.float32)
        joined = np.concatenate([x for i, y in enumerate(ys) for x in ((gap, y) if i else (y,))]).astype(np.float32)
        raw = os.path.join(tmpd, "joined.wav")
        V._write(raw, joined, SR_F)
        V._say(progress, 70, "Shortening the long pauses")
        short = os.path.join(tmpd, "short.wav")
        cut = shorten_pauses(raw, short)
        if cut:
            notes.append(f"{cut} pause(s) longer than {PAUSE_MAX} s shortened to {PAUSE_KEEP} s")
        words = []
        if timing:
            V._say(progress, 78, "Word times (aligning the script's words)")
            wl = V._aw_text(spoken)
            tm = V._force(short, wl, lang)
            if tm and len(tm) == sum(t["n"] for t in toks):
                idx = 0
                for t in toks:
                    if t["n"]:
                        s, e = tm[idx][0], tm[idx + t["n"] - 1][1]
                        idx += t["n"]
                    else:
                        s = e = tm[idx - 1][1] if idx else 0.0
                    words.append({"w": t["w"], "s": round(s, 3), "e": round(max(e, s + 0.02), 3)})
            if not words:
                notes.append("word times from the transcript (the aligner could not place every script word)")
                words = V.align(say_text, V._asr(short, lang))
        if timing and words and qc:
            # whispered words (2026-12-16): the voice can fall into a breath on a sentence's last word - re-speak those
            # sentences, splice them in, time the words again
            from studio import voicefix as VF

            def _speak(txt, out):
                _make(txt, used, spd, out, notes)
            V._say(progress, 85, "Checking for whispered words")
            rep = VF.fix(short, words, _speak, log=log, max_chars=0 if confirm else CONFIRM_OVER)
            if rep["found"]:
                notes.append(f"whispered words: {rep['found']} found, {rep['fixed']} sentence(s) re-spoken"
                             + (f", {rep['left']} left" if rep["left"] else "") + f" ({rep['chars']} characters)")
            if rep["fixed"]:
                tm = V._force(short, V._aw_text(spoken), lang)
                if tm and len(tm) == sum(t["n"] for t in toks):
                    words, idx = [], 0
                    for t in toks:
                        if t["n"]:
                            s, e = tm[idx][0], tm[idx + t["n"] - 1][1]
                            idx += t["n"]
                        else:
                            s = e = tm[idx - 1][1] if idx else 0.0
                        words.append({"w": t["w"], "s": round(s, 3), "e": round(max(e, s + 0.02), 3)})
                else:
                    words = V.align(say_text, V._asr(short, lang))
        label = f"AI voice: {NAMES.get(used, used)} (AI33)"
        V._say(progress, 92, "Loudness and the AI-voice tag")
        ext = os.path.splitext(out_path)[1].lower()
        enc = {".mp3": ["-c:a", "libmp3lame", "-q:a", "2"], ".m4a": ["-c:a", "aac", "-b:a", "192k"]}.get(ext, ["-c:a", "pcm_s16le"])
        V._loudnorm(short, out_path, i_lufs=-16.0, tp=-2.0 if ext in (".mp3", ".m4a") else -1.5,
                    extra=["-ar", "48000", "-ac", "1"] + enc, meta={"comment": label, "title": label})
        dur = V._dur(out_path)
        for nt in notes:
            log(f"[voices] note: {nt}")
        notes.append(f"AI33: about {est:.0f} credits estimated ({chars} characters)" + (f", {spent:.0f} reported" if spent else ""))
        V._say(progress, 100, f"Done: {dur:.0f} s of voice ({n} part{'s' if n > 1 else ''})")
        return {"audio": out_path, "duration": round(dur, 3), "words": words, "asr_words": [], "wer": None,
                "engine": f"AI33 {NAMES.get(used, used)} (x{spd})", "voice": NAMES.get(used, used), "voice_id": "ai33:" + used,
                "language": lang, "chunks": n, "retried_chunks": 0, "seconds": round(time.time() - t0, 1), "load_s": 0.0,
                "waited_s": 0.0, "s_per_min": round((time.time() - t0) / max(1e-6, dur / 60), 1), "label": label, "notes": notes,
                "credits": est, "credits_reported": spent or None, "pauses_shortened": cut}
    finally:
        shutil.rmtree(tmpd, ignore_errors=True)


if __name__ == "__main__":
    from studio.progress import live_output
    live_output()
    import argparse, json
    ap = argparse.ArgumentParser(prog="python -m studio.voice_ai33", description="AI33 voices (online)")
    sp = ap.add_subparsers(dest="cmd")
    sp.add_parser("status")
    a = sp.add_parser("say"); a.add_argument("voice", nargs="?", default="ai33:" + DEFAULT_VOICE); a.add_argument("text", nargs="?", default="")
    a.add_argument("--file"); a.add_argument("-o", "--out", required=True); a.add_argument("--language", default="fr")
    a.add_argument("--confirm", action="store_true", help="required above 1,000 characters (prints the credit estimate first)")
    o = ap.parse_args()
    try:
        if o.cmd == "status":
            print("[ai33] key: " + ("found in .env (never shown)" if enabled() else "not set") +
                  f"\n[ai33] default voice: {NAMES[DEFAULT_VOICE]} (fallback {NAMES[FALLBACK_VOICE]}), speed {_speed(1.0)}, ~{CREDITS_PER_CHAR} credits/char")
        elif o.cmd == "say":
            txt = open(o.file, encoding="utf-8").read() if o.file else o.text
            r = synth(txt, o.voice, o.out, language=o.language, confirm=o.confirm)
            print(json.dumps({k: r[k] for k in ("audio", "duration", "voice", "credits", "pauses_shortened", "notes")}, ensure_ascii=False))
        else:
            ap.print_help()
    except V.VoiceError as e:
        sys.exit(f"[ai33] {_scrub(e)}")
