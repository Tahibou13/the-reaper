"""Selftest: the free voice of 3D shorts, 3D Doc Studio and Stickman Studio never comes back cut short (bug mwobt28v, 2026-11-22).

    .venv\\Scripts\\python.exe tools\\threed_voice_selftest.py      -> "ALL OK (N checks)"

fedb49f made the free voice (edge-tts) whole for b-roll videos (studio.voices speak) and shorts (_edge_words), but
studio.threed voice() still sent its whole text in ONE request, with no time limit and no check - and 3D Doc Studio
(studio.doc3d voice) and Stickman Studio long-form send their whole 8-15 min script through it. Now it goes through
studio.voices.edge_timed (fedb49f's parts, checks and retries, joined to the sample). No network here: a FAKE edge_tts (real
mp3s made by ffmpeg: silence with a short beep where each answer's first word starts, word marks on a 12.5 ms tick grid, so
some ends fall on a half millisecond) that can cut an answer, drop its last words, hang, refuse or send no word marks.
  SHORT    a 3D short's scene text: ONE request with the text as it is, its mp3 byte for byte as the service sent it, the
           words exactly as before the fix (the old voice() is kept below as the reference); cut / hung / unmarked answers
           asked again; 6 bad answers -> the clear VoiceError ("part 1 of 1"), no mp3
  LONG     a ~1,850-word script (~11 min): parts of <= 900 characters, each asked once, in order; one mp3; every word timed, in order,
           in the script's spelling; the timings continuous: each part's first word sits on its beep in the joined audio (the
           same small codec delay for every part: no drift); the parts folder cleaned up
  RETRY    a part cut short / missing its last words / hung / sent without word marks: asked again, a note, and the SAME
           timings as a clean run
  DEAD     a part cut 6 times -> the very VoiceError speak() gives (it names the part, says check the internet and that the
           parts before it are kept), no mp3; the next try asks only for the rest, with the same timings as a clean run
  CALLERS  studio.doc3d voice: words.json of the whole script; a dead part -> its message says so + run it again.
           studio.stickman build (long-form): a beat on a word of the LAST part lands on its merged time; a dead part -> a
           clear SystemExit, the next build asks only for the rest. studio.threed build (a 3D short): one request, cached.
           A SAVED voice the old single request cut short (stickman's words.json, threed's .voice/ cache - cut to half its
           words here) is spoken again with all its words; a whole one is reused with 0 requests (voice_whole)
"""
import array, asyncio, contextlib, io, json, math, os, re, shutil, subprocess, sys, tempfile, time, types, wave

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
os.environ["YTA_NO_AUTO_SFX"] = "1"                      # the builds below: no automatic sound effects
from studio import voices as V, threed as T, doc3d as D, stickman as S      # noqa: E402

N = [0]
VOICE = "en-US-AndrewNeural"
WPS = 2.8                     # the fake voice's pace (the real free voices: 2.3-3.0 words / s)
GRID = 125000                 # 100-ns ticks: marks on a 12.5 ms grid - some ends on a half millisecond (rounding either way)
BEEP_AT, BEEP_LEN = 0.1, 0.12  # s: every fake answer's first word starts on a beep
SR = 24000
TMP = tempfile.mkdtemp(prefix="yta_threed_voice_")


def ok(cond, what):
    N[0] += 1
    print(("  ok  " if cond else "FAILED: ") + what)
    if not cond:
        sys.exit(1)


def section(name):
    print(f"[{name}]")


_MP3 = {}


def mp3_of(secs):
    """real mp3 bytes, secs long, 24 kHz mono 48 kbit/s (the free voices' own format, no Xing header): silence with a 1 kHz
    beep from BEEP_AT, where the answer's first word starts"""
    k = round(max(secs, 0.4), 2)
    if k not in _MP3:
        pcm = array.array("h", bytes(2 * int(k * SR)))
        for i in range(int(BEEP_AT * SR), int((BEEP_AT + BEEP_LEN) * SR)):
            pcm[i] = int(16000 * math.sin(2 * math.pi * 1000 * i / SR))
        wav = os.path.join(TMP, f"tone_{k}.wav")
        with wave.open(wav, "wb") as w:
            w.setnchannels(1)
            w.setsampwidth(2)
            w.setframerate(SR)
            w.writeframes(pcm.tobytes())
        _MP3[k] = subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-i", wav, "-ar", str(SR), "-ac", "1", "-b:a", "48k",
                                  "-write_xing", "0", "-f", "mp3", "pipe:1"], capture_output=True, check=True).stdout
        os.remove(wav)
    return _MP3[k]


class Fake:
    """the edge_tts module the code imports. script = what the next requests do, in order (then "ok"):
    ok | cut (half the words) | tail (the last 2 words missing) | hang | err (no internet) | nomarks (all the audio, no marks)"""
    script, calls, boundaries = [], [], []

    class Communicate:
        def __init__(self, text, voice, rate="+0%", boundary="SentenceBoundary", **kw):
            self.text = text
            Fake.boundaries.append(boundary)

        async def stream(self):
            Fake.calls.append(self.text)
            mode = Fake.script.pop(0) if Fake.script else "ok"
            if mode == "err":
                raise ConnectionError("Cannot connect to host speech.platform.bing.com:443")
            if mode == "hang":
                await asyncio.sleep(30)
            words = self.text.split()
            if mode == "cut":
                words = words[:max(1, len(words) // 2)]
            elif mode == "tail":
                words = words[:-2]
            audio = mp3_of(BEEP_AT + len(words) / WPS + 0.85)
            yield {"type": "audio", "data": audio[:len(audio) // 2]}
            t = BEEP_AT
            for w in words:
                if mode != "nomarks" and re.search(r"\w", w):
                    yield {"type": "WordBoundary", "offset": int(round(t * 1e7 / GRID)) * GRID, "duration": 3_000_000,
                           "text": re.sub(r"^\W+|\W+$", "", w)}
                t += 1 / WPS
            yield {"type": "audio", "data": audio[len(audio) // 2:]}


def fake_reset(script=()):
    Fake.script[:] = list(script)
    Fake.calls.clear()
    Fake.boundaries.clear()


def old_voice(text, out_mp3, name=VOICE, rate="+6%"):
    """studio.threed voice() as it was before this fix (origin/main 8ff2f76) - the reference a 3D short must still match:
    ONE request, no time limit, no check"""
    import edge_tts

    async def go():
        words, audio = [], bytearray()
        com = edge_tts.Communicate(text, name, rate=rate, boundary="WordBoundary")
        async for ch in com.stream():
            if ch["type"] == "audio":
                audio.extend(ch["data"])
            elif ch["type"] == "WordBoundary":
                s = ch["offset"] / 1e7
                words.append({"w": ch["text"], "s": round(s, 3), "e": round(s + ch["duration"] / 1e7, 3)})
        open(out_mp3, "wb").write(audio)
        toks = text.split(); j = 0
        for w in words:
            key = re.sub(r"\W", "", w["w"]).lower()
            for k in range(j, min(j + 4, len(toks))):
                if re.sub(r"\W", "", toks[k]).lower() == key:
                    w["w"] = toks[k]; j = k + 1; break
        return words
    return asyncio.run(go())


def long_script(n_words=1600):
    """an 8-15 min long-form script: paragraphs of sentences (every 6th one longer than a part), quotes, numbers and
    punctuation to give back, the word "Zanzibar" only in its last line"""
    lines, words, i = [], 0, 0
    while words < n_words:
        i += 1
        k = 13 if i % 6 == 0 else 3
        sents = [f"In {1900 + 3 * i + j}, the \"Harbour {i}-{j}\" ship crossed the open sea in {j + 3} days; its crew of {j + 2} "
                 f"took turns at the helm." for j in range(k)]
        lines.append(" ".join(sents))
        words += sum(len(s.split()) for s in sents)
    lines.append("And that is how the last of them reached Zanzibar.")
    return "\n\n".join(lines)


SHORT = ("The storm came at night.  Waves of twelve metres hit the bow for six hours,\nand the crew of four took turns at "
         "the \"helm\" until 6:40 in the morning.")


def run(fn, *a, **k):
    """fn(*a, **k) with its console lines caught -> (result, error text or None, the lines)"""
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        try:
            return fn(*a, **k), None, buf.getvalue()
        except (V.VoiceError, SystemExit) as e:
            return None, str(e), buf.getvalue()


def pcm_of(mp3):
    return subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-i", mp3, "-f", "s16le", "-ac", "1", "-ar", str(SR),
                           "pipe:1"], capture_output=True, check=True).stdout


def beeps(mp3):
    """where the beeps start in an mp3 (s): 2 ms windows, a loud one after >= 100 ms of quiet"""
    import numpy as np
    a = np.abs(np.frombuffer(pcm_of(mp3), dtype=np.int16).astype(np.int32))
    win = 48
    loud = a[:len(a) // win * win].reshape(-1, win).max(1) > 4000
    out, quiet = [], 10 ** 9
    for j, x in enumerate(loud):
        if x and quiet >= 50:
            out.append(j * win / SR)
        quiet = 0 if x else quiet + 1
    return out


def probe(p):
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "stream=codec_name,sample_rate,channels:format=duration", "-of",
                        "json", p], capture_output=True, text=True).stdout
    d = json.loads(r or "{}")
    st = (d.get("streams") or [{}])[0]
    return st.get("codec_name"), int(st.get("sample_rate") or 0), st.get("channels"), float((d.get("format") or {}).get("duration") or 0)


def spoken_tokens(text):
    return [t for t in text.split() if re.search(r"\w", t)]


def ticks(text):
    """the start ticks of the fake's word marks for text (its own loop)"""
    t, out = BEEP_AT, []
    for w in text.split():
        if re.search(r"\w", w):
            out.append(int(round(t * 1e7 / GRID)) * GRID)
        t += 1 / WPS
    return out


def tail(mp3, words):
    """s of voice after the last word's end"""
    return probe(mp3)[3] - words[-1]["e"]


def in_order(words):
    return all(b["s"] >= a["e"] >= a["s"] for a, b in zip(words, words[1:])) and words[-1]["e"] >= words[-1]["s"]


# ------------------------------------------------------------------ the sections
def test_short(d):
    section("SHORT")
    ref_mp3, new_mp3 = os.path.join(d, "ref.mp3"), os.path.join(d, "new.mp3")
    fake_reset()
    ref = old_voice(SHORT, ref_mp3)
    fake_reset()
    words, err, out = run(T.voice, SHORT, new_mp3, VOICE, "+6%")
    ok(err is None and Fake.calls == [SHORT] and Fake.boundaries == ["WordBoundary"],
       "a 3D short's scene text: ONE request, the text exactly as it is (double space and line break kept), word marks asked")
    ok(open(new_mp3, "rb").read() == open(ref_mp3, "rb").read() == mp3_of(BEEP_AT + len(SHORT.split()) / WPS + 0.85),
       "its mp3 is byte for byte what the service sent (no join, no re-encode) - as before the fix")
    ends = [o + 3_000_000 for o in ticks(SHORT)]                # a word's end tick; a half millisecond rounds either way:
    tie = sum(1 for o, e in zip(ticks(SHORT), ends) if round(e / 1e7, 3) != round(o / 1e7 + 0.3, 3))
    ok(words == ref and len(words) == len(spoken_tokens(SHORT)) and tie,
       f"its {len(words)} words are exactly the old voice()'s - spelling, punctuation, starts and ends to the millisecond "
       f"(also the {tie} ends on a half millisecond of the 12.5 ms grid, which one division of the end tick rounds the other way)")
    ok(words[-1]["w"] == "morning." and words[-2]["w"] == "the" and any(w["w"] == "\"helm\"" for w in words),
       "   the script's punctuation and quotes given back (\"helm\", morning.)")
    ok(out == "" and not os.path.exists(new_mp3 + ".tmp") and not os.path.exists(new_mp3 + ".parts"),
       "   nothing printed when the answer is whole, no temp file, no parts folder")

    for mode, label in (("cut", "cut in half"), ("tail", "missing its last two words"), ("nomarks", "with no word marks")):
        fake_reset([mode])
        words, err, out = run(T.voice, SHORT, new_mp3, VOICE, "+6%")
        ok(err is None and len(Fake.calls) == 2 and words == ref,
           f"an answer {label}: asked again, the second answer's words used (the same as a clean run)")
        ok("asked again" in out and "voice note: free voice part 1 of 1" in out, f"   the console says so: {out.splitlines()[-1][:100]}")

    old = V.EDGE_PART_TIMEOUT
    V.EDGE_PART_TIMEOUT = 1.0
    try:
        fake_reset(["hang"])
        t0 = time.time()
        words, err, out = run(T.voice, SHORT, new_mp3, VOICE, "+6%")
    finally:
        V.EDGE_PART_TIMEOUT = old
    ok(err is None and len(Fake.calls) == 2 and words == ref and time.time() - t0 < 20 and "no answer in 1 s" in out,
       "an answer that hangs is given up after its time limit and asked again (before: no time limit at all)")

    gone = os.path.join(d, "gone.mp3")
    fake_reset(["cut"] * V.EDGE_TRIES)
    words, err, out = run(T.voice, SHORT, gone, VOICE, "+6%")
    ok(words is None and err and err.startswith(f"the free voice service cut part 1 of 1 short {V.EDGE_TRIES} times (last: it stopped after")
       and err.endswith("- check the internet") and len(Fake.calls) == V.EDGE_TRIES,
       f"{V.EDGE_TRIES} cut answers -> the clear VoiceError: {err[:100]}")
    ok(not os.path.exists(gone) and not os.path.exists(gone + ".tmp"), "   no mp3 at all (never a voice-over cut short)")
    fake_reset(["err"] * V.EDGE_TRIES)
    words, err, out = run(T.voice, SHORT, gone, VOICE, "+6%")
    ok(words is None and "ConnectionError" in err and "check the internet" in err and not os.path.exists(gone),
       "no internet: the error says so, nothing written")
    fake_reset()
    words, err, out = run(T.voice, " \n ", gone, VOICE, "+6%")
    ok(err == "the script has no words to speak" and not Fake.calls, "an empty text: a clear error, no request")
    return ref


def test_long(d):
    section("LONG")
    s = long_script()
    parts = V.edge_parts(s)
    out = os.path.join(d, "long", "voice.mp3")
    os.makedirs(os.path.dirname(out))
    fake_reset()
    t0 = time.time()
    words, err, said = run(T.voice, s, out, VOICE, "-4%")
    took = time.time() - t0
    toks = spoken_tokens(s)
    ok(err is None and len(parts) >= 8 and Fake.calls == parts and set(Fake.boundaries) == {"WordBoundary"},
       f"a {len(s.split())}-word script: {len(parts)} parts, each asked exactly once, in order ({took:.0f} s here)")
    ok(max(len(c) for c in Fake.calls) <= V.EDGE_PART_CHARS, f"no request over {V.EDGE_PART_CHARS} characters (before: the whole script in one)")
    codec, sr, ch, secs = probe(out)
    ok(codec == "mp3" and sr == SR and ch == 1 and not os.path.exists(out + ".parts"),
       f"one voice.mp3 ({codec}, {sr} Hz, mono, {secs:.0f} s); the parts folder is cleaned up")
    ok([w["w"] for w in words] == toks, f"all {len(toks)} words timed, in the script's spelling and punctuation "
       f"({' '.join(toks[:4])} ... {toks[-1]})")
    ok(in_order(words), "the merged timings are in order: every word starts after the one before it ends, across every join")
    first, idx = [], 0
    for p in parts:
        first.append(idx)
        idx += len(spoken_tokens(p))
    found = beeps(out)
    errs = [b - words[i]["s"] for b, i in zip(found, first)]
    ok(len(found) == len(parts) and all(0 <= e < 0.08 for e in errs) and max(errs) - min(errs) <= 0.006,
       f"continuous: each part's first word sits on its beep in the joined audio, {min(errs) * 1000:.0f}-{max(errs) * 1000:.0f} ms "
       f"(the codec's delay) for all {len(parts)} parts - no drift")
    gaps = [words[i]["s"] - words[i - 1]["e"] for i in first[1:]]
    ok(all(0.45 <= g <= 0.65 for g in gaps), f"   a part's trailing silence kept to {V.EDGE_TAIL} s at each join "
       f"(pauses {min(gaps):.2f}-{max(gaps):.2f} s between parts)")
    one = os.path.join(d, "long", "last_part_alone.mp3")
    fake_reset()
    alone = old_voice(parts[-1], one)
    ok(abs(tail(out, words) - tail(one, alone)) < 0.06, f"   the last part kept whole: the voice ends {tail(out, words):.2f} s after "
       f"its last word, as one answer for that part does ({tail(one, alone):.2f} s)")
    ok(f"part 1 of {len(parts)}" in said and f"part {len(parts)} of {len(parts)}" in said and f"Joining the {len(parts)} parts" in said,
       "the console shows each part being spoken and the join")
    return s, parts, words


def test_retry(d, s, parts, clean):
    section("RETRY")
    for mode, label in (("cut", "cut in half"), ("tail", "missing its last two words"), ("nomarks", "without word marks")):
        out = os.path.join(d, f"retry_{mode}", "voice.mp3")
        os.makedirs(os.path.dirname(out))
        fake_reset(["ok", "ok", "ok", mode, mode])
        words, err, said = run(T.voice, s, out, VOICE, "-4%")
        ok(err is None and len(Fake.calls) == len(parts) + 2 and Fake.calls[3] == Fake.calls[4] == Fake.calls[5] == parts[3],
           f"part 4 {label} twice: asked again until whole ({len(Fake.calls)} requests for {len(parts)} parts)")
        ok(words == clean, "   the same word times as a clean run (the bad answers were not used)")
        ok(f"voice note: free voice part 4 of {len(parts)}" in said and "complete on request 3" in said, "   a note says so")
    old = V.EDGE_PART_TIMEOUT
    V.EDGE_PART_TIMEOUT = 1.0
    try:
        out = os.path.join(d, "retry_hang", "voice.mp3")
        os.makedirs(os.path.dirname(out))
        fake_reset(["ok", "hang"])
        t0 = time.time()
        words, err, said = run(T.voice, s, out, VOICE, "-4%")
    finally:
        V.EDGE_PART_TIMEOUT = old
    ok(err is None and words == clean and len(Fake.calls) == len(parts) + 1 and time.time() - t0 < 30 and "no answer in 1 s" in said,
       "a part that hangs: given up after its time limit, asked again, the same word times")


def test_dead(d, s, parts, clean):
    section("DEAD")
    out = os.path.join(d, "dead", "voice.mp3")
    os.makedirs(os.path.dirname(out))
    fake_reset(["ok", "ok"] + ["cut"] * V.EDGE_TRIES)
    words, err, said = run(T.voice, s, out, VOICE, "-4%")
    fake_reset(["ok", "ok"] + ["cut"] * V.EDGE_TRIES)
    sp = os.path.join(d, "dead_speak", "voice.mp3")
    os.makedirs(os.path.dirname(sp))
    _, err_speak, _ = run(V.speak, s, VOICE, sp, speed=0.96)
    ok(words is None and err == err_speak and f"part 3 of {len(parts)} short {V.EDGE_TRIES} times" in err
       and "check the internet; the 2 part(s) before it are kept" in err,
       f"a part cut {V.EDGE_TRIES} times -> the very VoiceError speak() gives: {err[:120]}")
    ok(not os.path.exists(out) and not [f for f in os.listdir(out + ".parts") if f.endswith(".tmp")],
       "   no voice.mp3 at all (never a voice-over cut short), no temp file")
    kept = sorted(f for f in os.listdir(out + ".parts") if f.endswith(".mp3"))
    recs = [json.load(open(os.path.join(out + ".parts", f + ".json"), encoding="utf-8")) for f in kept]
    ok(len(kept) == 2 and all(r.get("marks") for r in recs), f"   the 2 parts spoken before it are kept with their word times ({', '.join(kept)})")
    fake_reset()
    words, err, said = run(T.voice, s, out, VOICE, "-4%")
    ok(err is None and Fake.calls == parts[2:] and words == clean and not os.path.exists(out + ".parts"),
       f"the next try asks only for the rest ({len(Fake.calls)} of {len(parts)} parts) and gives the same word times as a clean run")


def test_callers(d, ref_short, clean_long):
    section("CALLERS")
    # 3D Doc Studio: python -m studio.doc3d voice <slug> (the free voice is the request's default)
    D.PROJ = os.path.join(d, "projects")
    s = long_script(1200)
    slug = "td-voice-0001"
    os.makedirs(D.P(slug))
    open(D.P(slug, "script.txt"), "w", encoding="utf-8").write("# sources: placeholder\n" + s + "\n")
    fake_reset()
    words, err, said = run(D.voice, slug, VOICE)
    wj = json.load(open(D.P(slug, "words.json"), encoding="utf-8"))
    ok(err is None and Fake.calls == V.edge_parts(s) and len(Fake.calls) > 1 and wj == words and [w["w"] for w in wj] == spoken_tokens(s)
       and in_order(wj) and os.path.exists(D.P(slug, "voice.mp3")),
       f"studio.doc3d voice: the whole script in {len(Fake.calls)} parts -> words.json with all {len(wj)} words, in order")
    ok(0.5 < tail(D.P(slug, "voice.mp3"), wj) < 1.5 and not os.path.exists(D.P(slug, "voice.mp3.parts")),
       f"   voice.mp3 holds every word (it ends {tail(D.P(slug, 'voice.mp3'), wj):.2f} s after the last one); no parts folder left")
    s2 = "td-voice-0002"
    os.makedirs(D.P(s2))
    open(D.P(s2, "script.txt"), "w", encoding="utf-8").write(s)
    fake_reset(["ok"] + ["cut"] * V.EDGE_TRIES)
    words, err, said = run(D.voice, s2, VOICE)
    ok(words is None and err.startswith("The free voice (edge-tts) could not speak the whole script: the free voice service cut part 2 of")
       and "the 1 part(s) before it are kept - then run the same command again" in err and f"voice {s2} --audio" in err
       and not os.path.exists(D.P(s2, "words.json")) and not os.path.exists(D.P(s2, "voice.mp3")),
       f"   a dead part: no words.json, no voice.mp3, the message: {err[:150]}...")
    fake_reset()
    words, err, said = run(D.voice, s2, VOICE)
    ok(err is None and Fake.calls == V.edge_parts(s)[1:] and json.load(open(D.P(s2, "words.json"), encoding="utf-8")) == wj,
       "   the same command again: only the rest is asked, the same words.json as a clean run")

    # Stickman Studio long-form: scene.json "voice": {"text": <the script>} (app.stickman_req)
    S.engine_check = lambda hf: True                     # (node --check of the page's engine: not this test)
    s = long_script(900)
    pd = os.path.join(d, "stick_long")
    os.makedirs(pd)
    json.dump({"aspect": "16:9", "voice": {"text": s, "voice": VOICE}, "captions": False,
               "beats": [{"t": 0, "items": []}, {"t": "@Zanzibar", "items": []}]}, open(os.path.join(pd, "scene.json"), "w"))
    fake_reset()
    r, err, said = run(S.build, pd)
    ok(err is None and r, f"studio.stickman build of a long-form scene runs ({err or 'no error'})")
    hf, dur = r
    built = json.load(open(os.path.join(hf, "built.json"), encoding="utf-8"))
    words = json.load(open(os.path.join(pd, "words.json"), encoding="utf-8"))
    zw = [w for w in words if w["w"].startswith("Zanzibar")]
    ok(len(Fake.calls) == len(V.edge_parts(s)) > 1 and [w["w"] for w in words] == spoken_tokens(s) and in_order(words)
       and len(zw) == 1 and built["scene"]["beats"][1]["t"] == zw[0]["s"] and zw[0]["s"] > words[0]["s"] + 60
       and dur == round(words[-1]["e"] + .5, 2) and os.path.exists(os.path.join(hf, "assets", "voice.mp3"))
       and not os.path.exists(os.path.join(hf, "assets", "voice.mp3.parts")),
       f"studio.stickman build: {len(Fake.calls)} parts; a beat on a word of the LAST part (\"@Zanzibar\") lands on its merged "
       f"time ({zw[0]['s']:.1f} s of {dur:.1f} s)")
    wpath = os.path.join(pd, "words.json")
    json.dump(words[:len(words) // 2], open(wpath, "w"), indent=0)          # what the old single request could save: half the words
    fake_reset()
    r, err, said = run(S.build, pd)
    ok(err is None and r and Fake.calls == V.edge_parts(s) and json.load(open(wpath, encoding="utf-8")) == words
       and "holds only part of the script" in said and "speaking it again" in said,
       f"   a saved voice cut to half its words (what the old single request could save): spoken again, all {len(words)} words back")
    fake_reset()
    r, err, said = run(S.build, pd)
    ok(err is None and r and not Fake.calls and json.load(open(wpath, encoding="utf-8")) == words and "holds only part" not in said,
       "   a whole saved voice: reused with 0 requests (renders stay identical)")
    pd2 = os.path.join(d, "stick_dead")
    os.makedirs(pd2)
    json.dump({"aspect": "16:9", "voice": {"text": s, "voice": VOICE}, "captions": False, "beats": [{"t": 0, "items": []}]},
              open(os.path.join(pd2, "scene.json"), "w"))
    fake_reset(["ok"] + ["cut"] * V.EDGE_TRIES)
    r, err, said = run(S.build, pd2)
    ok(r is None and err.startswith("[stickman] the AI voice failed: the free voice service cut part 2 of")
       and err.endswith("the 1 part(s) before it are kept - then run the same command again")
       and not os.path.exists(os.path.join(pd2, "words.json")),
       f"   a dead part: a clear stop, no words.json: {err[:120]}...")
    fake_reset()
    r, err, said = run(S.build, pd2)
    ok(r and Fake.calls == V.edge_parts(s)[1:], "   the next build asks only for the rest")

    # 3D shorts: scene.json "voice": {"text": ...} (studio.threed build: cached in .voice/)
    pd3 = os.path.join(d, "short3d")
    os.makedirs(pd3)
    scene = {"voice": {"text": SHORT, "voice": VOICE, "rate": "+6%"}, "end_pad": .25, "actors": [],
             "cams": [{"t": 0, "pos": [0, 1.6, 6], "look": [0, 1, 0], "fov": 40}], "world": {"sky": "#8fd8f2", "ground": {"color": "#74cbea"}}}
    json.dump(scene, open(os.path.join(pd3, "scene.json"), "w"))
    fake_reset()
    r, err, said = run(T.build, pd3)
    w3 = json.load(open(os.path.join(pd3, "words.json"), encoding="utf-8"))
    ok(err is None and Fake.calls == [SHORT] and w3 == ref_short
       and open(os.path.join(pd3, "hf", "assets", "voice.mp3"), "rb").read() == mp3_of(BEEP_AT + len(SHORT.split()) / WPS + 0.85),
       "studio.threed build (a 3D short): one request, the same words and mp3 as before the fix")
    fake_reset()
    r, err, said = run(T.build, pd3)
    ok(err is None and not Fake.calls, "   built again: the cached voice, no request")
    ok(T.voice_whole(ref_short, SHORT) and not T.voice_whole(ref_short[:len(ref_short) // 2], SHORT) and not T.voice_whole([], SHORT)
       and not T.voice_whole({"words": ref_short}, SHORT) and T.voice_whole(clean_long, long_script()),
       "voice_whole: a whole voice (short or long) yes; half of it, none, or not a word list no")
    cj = next(os.path.join(pd3, ".voice", f) for f in os.listdir(os.path.join(pd3, ".voice")) if f.endswith(".json"))
    json.dump(ref_short[:len(ref_short) // 2], open(cj, "w", encoding="utf-8"))     # what the old single request could cache
    fake_reset()
    r, err, said = run(T.build, pd3)
    ok(err is None and Fake.calls == [SHORT] and json.load(open(os.path.join(pd3, "words.json"), encoding="utf-8")) == ref_short
       and json.load(open(cj, encoding="utf-8")) == ref_short and "holds only part of the script" in said,
       "   a cached voice cut to half its words (what the old single request could cache): spoken again in one request, all its "
       "words, the cache replaced")
    fake_reset()
    r, err, said = run(T.build, pd3)
    ok(err is None and not Fake.calls and "holds only part" not in said, "   the whole cached voice: reused with 0 requests")
    pd4 = os.path.join(d, "short3d_dead")
    os.makedirs(pd4)
    json.dump(dict(scene, voice={"text": SHORT + " One more line.", "voice": VOICE}), open(os.path.join(pd4, "scene.json"), "w"))
    fake_reset(["cut"] * V.EDGE_TRIES)
    r, err, said = run(T.build, pd4)
    ok(err and err.startswith(f"[threed] the AI voice failed: the free voice service cut part 1 of 1 short {V.EDGE_TRIES} times")
       and len(Fake.calls) == V.EDGE_TRIES and not os.path.isdir(os.path.join(pd4, ".voice")),
       f"   {V.EDGE_TRIES} cut answers: a clear stop, nothing cached (before: a cut answer was cached as if whole): {err[:90]}...")


def test_source():
    section("SOURCE")
    src = open(os.path.join(ROOT, "studio", "threed", "__init__.py"), encoding="utf-8").read()
    body = src[src.index("def voice("):src.index("def voice_whole(")]
    ok("edge_timed(" in body and "Communicate(" not in body and "asyncio" not in body,
       "studio.threed voice() never sends a text to edge-tts itself any more (studio.voices.edge_timed does, in checked parts)")


def main():
    sys.stdout.reconfigure(errors="replace")         # a cp1252 console prints "?" for what it cannot show, never a crash
    sys.modules["edge_tts"] = types.SimpleNamespace(Communicate=Fake.Communicate)
    V._need_editor = lambda *a, **k: None
    V._edge_pause = lambda k: None
    try:
        ref = test_short(TMP)
        s, parts, clean = test_long(TMP)
        test_retry(TMP, s, parts, clean)
        test_dead(TMP, s, parts, clean)
        test_callers(TMP, ref, clean)
        test_source()
    finally:
        shutil.rmtree(TMP, ignore_errors=True)
    print(f"ALL OK ({N[0]} checks)")


if __name__ == "__main__":
    main()
