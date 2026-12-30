"""Selftest: a free voice (edge-tts) never comes back cut short (bug mwobt28v, 2026-11-20).

    .venv\\Scripts\\python.exe tools\\voice_edge_selftest.py      -> "ALL OK (N checks)"

The member's report: ONE edge-tts request for a 1,600-word script came back with ~5 of its ~9.5 minutes (cut mid-script twice,
no error, "voice.mp3 ready"); a later try hung 10+ minutes. Now studio.voices speaks a script in parts (edge_parts), checks each
part against its own word marks (_edge_check), asks a part again when it is cut, refused or hung, joins the parts, and keeps the
spoken parts for Resume. No network here: a FAKE edge_tts module (real mp3 tones made by ffmpeg, word marks like the real
service's: measured 2026-11-20 on 5 voices - a complete answer's marks cover 100% of the words and end on the last one) that can
cut an answer, drop its last two words, hang, refuse, send audio shorter than its words, or send no word marks at all.
  PARTS   edge_parts: <= 900 characters, at line / sentence ends (also 。！？, and since 2026-11-22 the Hindi । ॥ and the Arabic /
          Urdu ۔ ؟ - English and Japanese cut exactly as before), long sentences at spaces, nothing lost
  CHECK   _edge_check: complete -> ""; cut / last words missing / audio short / no audio -> why; no marks -> words per second
  SPEAK   speak(): every part asked once when all goes well, the parts joined (each trailing silence kept to EDGE_TAIL), the
          AI-voice tag; a cut / tail / hung / short-audio answer asked again (a note says so); 6 bad answers -> a VoiceError
          naming the part, no voice.mp3, the parts before it kept - and Resume asks only for the rest; no internet -> the error
          says so; a voice with no word marks -> the words-per-second check
  SHORTS  _edge_words (the shorts engines): a cut answer asked again, all words timed; 6 bad answers -> a VoiceError; a long
          text gets a longer time limit
  JOBS    the page's voice-over step turns a free voice's VoiceError into "... - ask Claude to carry on with your video: only the
          missing parts are spoken." (2026-11-22 review: a video request has no Resume button), never "ready"
"""
import asyncio, os, re, shutil, subprocess, sys, tempfile, time, types

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from studio import voices as V

N = [0]
VOICE = "en-US-AndrewNeural"
WPS = 2.8                                   # the fake voice's pace (the real free voices: 2.3-3.0 words / s)


def ok(cond, what):
    N[0] += 1
    print(("  ok  " if cond else "FAILED: ") + what)
    if not cond:
        sys.exit(1)


def section(name):
    print(f"[{name}]")


_MP3 = {}


def mp3_of(secs):
    """real mp3 bytes: a 220 Hz tone, secs long, 24 kHz mono 48 kbit/s (the free voices' own format)"""
    k = round(max(secs, 0.2), 2)
    if k not in _MP3:
        p = subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-f", "lavfi", "-i", f"sine=frequency=220:duration={k}",
                            "-ar", "24000", "-ac", "1", "-b:a", "48k", "-write_xing", "0", "-f", "mp3", "pipe:1"],
                           capture_output=True, check=True)
        _MP3[k] = p.stdout
    return _MP3[k]


class Fake:
    """the edge_tts module the code imports. script = what the next requests do, in order (then "ok"):
    ok | cut (half the words) | tail (the last 2 words missing) | hang | err (no internet) | short_audio (all the words marked,
    half the audio) | nomarks (no word marks, all the audio) | nomarks_cut (no word marks, half the words)"""
    script, calls, boundaries = [], [], []

    class Communicate:
        def __init__(self, text, voice, rate="+0%", boundary="SentenceBoundary", **kw):
            self.text, self.voice, self.rate = text, voice, rate
            Fake.boundaries.append(boundary)

        async def stream(self):
            Fake.calls.append(self.text)
            mode = Fake.script.pop(0) if Fake.script else "ok"
            if mode == "err":
                raise ConnectionError("Cannot connect to host speech.platform.bing.com:443")
            if mode == "hang":
                await asyncio.sleep(30)
            words = self.text.split()
            if mode in ("cut", "nomarks_cut"):
                words = words[:max(1, len(words) // 2)]
            elif mode == "tail":
                words = words[:-2]
            secs = 0.1 + len(words) / WPS + 0.85
            audio = mp3_of(secs / 2 if mode == "short_audio" else secs)
            yield {"type": "audio", "data": audio[:len(audio) // 2]}
            t = 0.1
            for w in words:
                if mode not in ("nomarks", "nomarks_cut") and re.search(r"\w", w):
                    yield {"type": "WordBoundary", "offset": int(t * 1e7), "duration": int(0.3 * 1e7),
                           "text": re.sub(r"^\W+|\W+$", "", w)}
                t += 1 / WPS
            yield {"type": "audio", "data": audio[len(audio) // 2:]}


def fake_reset(script=()):
    Fake.script[:] = list(script)
    Fake.calls.clear()
    Fake.boundaries.clear()


def script_text(n_words=1600):
    """a long script: lines (paragraphs) of sentences, every 7th line one long paragraph (> 900 characters)"""
    lines, words, i = [], 0, 0
    while words < n_words:
        i += 1
        k = 14 if i % 7 == 0 else 4
        sents = [f"The boat number {i * 10 + j} crossed the open sea in {j + 3} days while the crew of {j + 2} people took "
                 f"turns at the helm." for j in range(k)]
        lines.append(" ".join(sents))
        words += sum(len(s.split()) for s in sents)
    return "\n\n".join(lines)


def tag(p):
    return subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format_tags=comment", "-of", "default=nw=1", p],
                          capture_output=True, text=True).stdout


def nows(s):
    return re.sub(r"\s+", "", s)


def parts_before(text, limit=900):
    """studio.voices edge_parts as it was before 2026-11-22 (no Hindi / Arabic sentence ends) - kept as the reference that
    English and Japanese scripts are still cut exactly as before"""
    pieces = []
    for line in str(text or "").split("\n"):
        line = " ".join(line.split())
        if not line:
            continue
        sents = [line] if len(line) <= limit else [s.strip() for s in re.split(r"(?<=[.!?…])\s+|(?<=[。！？])", line) if s.strip()]
        for n, s in enumerate(sents):
            runs, cur = [], ""
            for w in ([s] if len(s) <= limit else s.split(" ")):
                while len(w) > limit:
                    if cur:
                        runs.append(cur)
                        cur = ""
                    runs.append(w[:limit])
                    w = w[limit:]
                if cur and len(cur) + 1 + len(w) > limit:
                    runs.append(cur)
                    cur = w
                else:
                    cur = f"{cur} {w}" if cur else w
            if cur:
                runs.append(cur)
            pieces += [(r, "\n" if n == 0 and m == 0 else " ") for m, r in enumerate(runs)]
    parts = []
    for p, j in pieces:
        if parts and len(parts[-1]) + len(j) + len(p) <= limit:
            parts[-1] += j + p
        else:
            parts.append(p)
    return parts


def test_parts():
    section("PARTS")
    ok(V.edge_parts("Hello there. This is short.") == ["Hello there. This is short."], "a short script is one part")
    ok(V.edge_parts("Line one.\nLine two.") == ["Line one.\nLine two."], "lines that fit go into one part (a new line between them)")
    ok(V.edge_parts("") == [] and V.edge_parts(" \n \n") == [], "nothing to say = no part")
    s = script_text()
    parts = V.edge_parts(s)
    ok(all(len(p) <= V.EDGE_PART_CHARS for p in parts) and len(parts) >= len(s) // V.EDGE_PART_CHARS,
       f"a {len(s.split())}-word script -> {len(parts)} parts, each <= {V.EDGE_PART_CHARS} characters")
    ok(nows("".join(parts)) == nows(s), "nothing dropped or reordered (the parts hold the script's characters exactly)")
    ok(all(p.rstrip().endswith(".") for p in parts), "every part ends at a sentence end (a long paragraph cut between sentences)")
    longs = " ".join(f"word{k}" for k in range(400))
    lp = V.edge_parts(longs)
    ok(len(lp) > 1 and all(len(p) <= V.EDGE_PART_CHARS for p in lp) and " ".join(lp).split() == longs.split(),
       f"one {len(longs)}-character sentence with no full stop -> cut at spaces, no word broken ({len(lp)} parts)")
    zh = "一九七一年，岛上住着大约三千人。" * 70
    zp = V.edge_parts(zh)
    ok(len(zp) > 1 and all(len(p) <= V.EDGE_PART_CHARS and p.endswith("。") for p in zp) and nows("".join(zp)) == zh,
       f"Chinese with no spaces -> cut right after its full stops ({len(zp)} parts)")
    run = "a" * 2000
    ok([len(p) for p in V.edge_parts(run)] == [900, 900, 200], "a run with no space and no sentence end -> cut at the limit")
    hi = " ".join(["भारत में लगभग एक सौ चालीस करोड़ लोग रहते हैं और हर साल लाखों लोग नए शहरों में जाते हैं।"] * 14)
    hp = V.edge_parts(hi)
    ok(len(hi) > V.EDGE_PART_CHARS and "\n" not in hi and not re.search(r"[.!?…]", hi) and len(hp) > 1
       and all(len(p) <= V.EDGE_PART_CHARS and p.endswith("।") for p in hp) and nows("".join(hp)) == nows(hi),
       f"Hindi: one {len(hi)}-character line whose sentences end only on the danda (।) -> cut right after a danda ({len(hp)} parts), "
       f"never mid-sentence")
    ar = " ".join(["هل تعرف كم عدد سكان القاهرة اليوم؟", "يعيش فيها أكثر من عشرين مليون إنسان۔"] * 14)
    ok(all(p.endswith(("؟", "۔")) for p in V.edge_parts(ar)) and len(V.edge_parts(ar)) > 1,
       "Arabic / Urdu: a long line cut after its question marks (؟) and full stops (۔)")
    ja = "東京の人口は約千四百万人です。地下鉄は毎日八百万人を運びます！本当ですか？" * 30
    en = s + "\n\n" + " ".join(f"Wait… was it {k}? Yes! It was {k}." for k in range(120))
    ok(V.edge_parts(en) == parts_before(en) and V.edge_parts(ja) == parts_before(ja) and len(V.edge_parts(ja)) > 1,
       "English and Japanese: exactly the parts they had before the Hindi / Arabic sentence ends were added")


def test_check():
    section("CHECK")
    t = "The storm came at night and the crew of four took turns at the helm until the morning light came back."
    w = [x for x in t.split()]
    full = [(0.1 + i / WPS, 0.4 + i / WPS, re.sub(r"\W+$", "", x)) for i, x in enumerate(w)]
    end = full[-1][1]
    ok(V._edge_check(t, full, end + 0.85) == "", "every word marked and the audio past the last one = complete")
    ok("stopped after" in V._edge_check(t, full[:len(full) // 2], end / 2), "half the words = cut (it names the last word heard)")
    ok(V._edge_check(t, full[:-2], end) != "", "only the last two words missing = cut too")
    ok("before its last word" in V._edge_check(t, full, end - 2), "all the words marked but the audio stops before the last one = cut")
    ok(V._edge_check(t, full, 0.0) == "no audio came back", "no audio = not complete")
    ok(V._edge_check(t, [], len(w) / 2.7) == "", "no word marks: a normal pace (2.7 words / s) is complete")
    ok("words" in V._edge_check(t, [], len(w) / 8), "no word marks: 8 words / s = audio missing")
    ok(V._edge_check(t, [], len(w) / 6.4, speed=1.5) == "", "no word marks at speed 1.5: 6.4 words / s is still normal")
    amp = "The deal was signed by AT&T"
    ok(V._edge_check(amp, [(0.1, 0.4, "The"), (0.5, 0.8, "deal"), (0.9, 1.1, "was"), (1.2, 1.5, "signed"), (1.6, 1.8, "by"),
                           (1.9, 2.4, "AT&amp;T")], 3.0) == "",
       "a last word the service spells differently (AT&amp;T) is not taken for a cut")
    zh = "一九七一年，岛上住着大约三千人。"
    zm = [(0.1, 0.9, "一九七一年"), (1.0, 1.3, "岛上"), (1.4, 1.7, "住着"), (1.8, 2.1, "大约"), (2.2, 2.6, "三千"), (2.7, 2.9, "人")]
    ok(V._edge_check(zh, zm, 3.5) == "" and V._edge_check(zh, zm[:3], 2.0) != "", "Chinese: complete = ok, half = cut")


def run_speak(d, name, text, script=(), **kw):
    fake_reset(script)
    out = os.path.join(d, name, "voice.mp3")
    os.makedirs(os.path.dirname(out), exist_ok=True)
    said = []
    t0 = time.time()
    try:
        r = V.speak(text, VOICE, out, progress=lambda p, m: said.append(m), **kw)
        err = None
    except V.VoiceError as e:
        r, err = None, str(e)
    return r, err, out, said, time.time() - t0


def expect_secs(parts, tail=True):
    """the joined voice's length for parts all spoken complete by the fake"""
    tot = 0.0
    for p in parts:
        n = len(p.split())
        full = 0.1 + n / WPS + 0.85
        last_end = 0.1 + (n - 1) / WPS + 0.3
        tot += min(full, last_end + V.EDGE_TAIL) if tail else full
    return tot


def test_speak(d):
    section("SPEAK")
    s = script_text()
    parts = V.edge_parts(V.clean_text(s, "en"))
    r, err, out, said, took = run_speak(d, "all_ok", s)
    ok(err is None and os.path.exists(out), f"a {len(s.split())}-word script: voice.mp3 made ({len(parts)} parts, {took:.0f} s here)")
    ok(Fake.calls == parts and set(Fake.boundaries) == {"WordBoundary"},
       "every part asked exactly once, in order, each with its word marks (WordBoundary)")
    ok(max(len(c) for c in Fake.calls) <= V.EDGE_PART_CHARS, f"no request over {V.EDGE_PART_CHARS} characters (the report's was the whole script)")
    want = expect_secs(parts)
    ok(abs(r["duration"] - want) < 0.05 * len(parts) + 0.5,
       f"the parts joined, each trailing silence kept to {V.EDGE_TAIL} s: {r['duration']:.1f} s (expected {want:.1f} s)")
    ok(not os.path.exists(out + ".parts") and not os.path.exists(out + ".edge.wav"), "its parts and the joined wav are cleaned up")
    ok("AI voice: en-US-AndrewNeural (edge-tts)" in tag(out), "the AI-voice tag is on it")
    ok(f"part 1 of {len(parts)}" in " ".join(said) and f"part {len(parts)} of {len(parts)}" in " ".join(said),
       "the page shows which part is being spoken")
    ok(not r.get("notes"), "no note when every part came back whole")
    full_secs = r["duration"]

    short = script_text(380)
    sp = V.edge_parts(V.clean_text(short, "en"))
    for mode, label in (("cut", "cut in half"), ("tail", "missing its last two words"), ("short_audio", "with audio shorter than its words")):
        r, err, out, said, took = run_speak(d, f"once_{mode}", short, script=["ok", mode, mode])
        ok(err is None and len(Fake.calls) == len(sp) + 2 and Fake.calls[1] == Fake.calls[2] == Fake.calls[3] == sp[1],
           f"part 2 {label} twice: asked again until whole ({len(Fake.calls)} requests for {len(sp)} parts)")
        ok(r.get("notes") and "part 2 of" in r["notes"][0] and "asked again" in r["notes"][0], f"   a note says so: {r['notes'][0][:90]}")
        ok(abs(r["duration"] - expect_secs(sp)) < 0.05 * len(sp) + 0.3, "   the voice-over has every word (the cut answer was not used)")
        ok("asked again" in " ".join(said), "   the page shows the part asked again")

    old = V.EDGE_PART_TIMEOUT
    V.EDGE_PART_TIMEOUT = 1.0
    try:
        r, err, out, said, took = run_speak(d, "hang", short, script=["hang"])
    finally:
        V.EDGE_PART_TIMEOUT = old
    ok(err is None and len(Fake.calls) == len(sp) + 1 and took < 20,
       f"a part that hangs is given up after its time limit and asked again ({took:.0f} s here, the report's hung 10+ min)")
    ok(r.get("notes") and "no answer in 1 s" in r["notes"][0], "   the note names the hang")

    r, err, out, said, took = run_speak(d, "dead", short, script=["ok", "ok"] + ["cut"] * V.EDGE_TRIES)
    ok(r is None and err and f"part 3 of {len(sp)}" in err and f"{V.EDGE_TRIES} times" in err and "check the internet" in err,
       f"a part cut {V.EDGE_TRIES} times -> a VoiceError naming it: {err[:110]}")
    ok("the 2 part(s) before it are kept" in err, "   it says the parts before it are kept")
    ok(not os.path.exists(out) and not os.path.exists(out + ".edge.wav"), "   no voice.mp3 at all (never 'ready' on a partial file)")
    kept = sorted(f for f in os.listdir(out + ".parts") if f.endswith(".mp3"))
    ok(len(kept) == 2 and not [f for f in os.listdir(out + ".parts") if f.endswith(".tmp")],
       f"   the 2 parts spoken before it stay for Resume ({', '.join(kept)})")
    fake_reset()
    r = V.speak(short, VOICE, out)
    ok(Fake.calls == sp[2:] and os.path.exists(out) and not os.path.exists(out + ".parts"),
       f"Resume asks only for the parts not spoken yet ({len(Fake.calls)} of {len(sp)}), then cleans up")
    ok(abs(r["duration"] - expect_secs(sp)) < 0.05 * len(sp) + 0.3, "   the resumed voice-over has every word")
    fake_reset()
    r2 = V.speak(short + " One more sentence at the very end.", VOICE, os.path.join(d, "dead", "v2.mp3"))
    ok(len(Fake.calls) == len(V.edge_parts(V.clean_text(short + " One more sentence at the very end.", "en"))),
       "a changed script is spoken again from scratch (the kept parts belong to the old text)")

    r, err, out, said, took = run_speak(d, "offline", short, script=["err"] * V.EDGE_TRIES)
    ok(r is None and "ConnectionError" in err and "check the internet" in err and not os.path.exists(out),
       "no internet: the error says so, nothing written")

    r, err, out, said, took = run_speak(d, "nomarks", short, script=["nomarks"] * 40)
    ok(err is None and abs(r["duration"] - expect_secs(sp, tail=False)) < 0.05 * len(sp) + 0.3,
       "a voice that sends no word marks: each part checked by its words per second, joined whole")
    r, err, out, said, took = run_speak(d, "nomarks_cut", short, script=["nomarks_cut"] + ["nomarks"] * 40)
    ok(err is None and len(Fake.calls) == len(sp) + 1 and Fake.calls[0] == Fake.calls[1],
       "   no word marks and half the words: too fast for its words -> asked again")

    zh = "一九七一年，岛上住着大约三千人。这艘船新的时候花了八千五百万美元。" * 40
    r, err, out, said, took = run_speak(d, "zh", zh, script=["ok", "cut"])
    ok(err is None and len(Fake.calls) == len(V.edge_parts(V.clean_text(zh, "zh"))) + 1,
       "Chinese (no spaces): parts at its full stops, a cut part asked again")
    return full_secs


def test_shorts(d):
    section("SHORTS")
    t = "The storm came at night. Waves of twelve metres hit the bow for six hours, and the crew of four took turns at the helm."
    n = sum(1 for x in t.split() if re.search(r"\w", x))
    fake_reset(["cut"])
    raw = os.path.join(d, "short_raw.mp3")
    words = V._edge_words(t, VOICE, "+6%", raw)
    ok(len(Fake.calls) == 2 and len(words) == n and words[-1]["w"].endswith("helm."),
       f"a shorts voice cut in half is asked again: all {n} words timed, punctuation back")
    fake_reset(["cut"] * V.EDGE_TRIES)
    try:
        V._edge_words(t, VOICE, "+6%", raw)
        ok(False, "6 cut answers must fail")
    except V.VoiceError as e:
        ok(f"failed {V.EDGE_TRIES} times" in str(e) and "stopped after" in str(e), f"{V.EDGE_TRIES} cut answers -> {str(e)[:90]}")
    seen, orig = [], V._edge_ask
    V._edge_ask = lambda *a, **k: (seen.append(k.get("timeout")), orig(*a, **k))[1]
    try:
        fake_reset()
        V._edge_words(" ".join([t] * 20), VOICE, "+6%", raw)
    finally:
        V._edge_ask = orig
    ok(seen and seen[0] > V.EDGE_PART_TIMEOUT * 2, f"a long shorts text gets a longer time limit ({seen[0]:.0f} s)")


def test_jobs(d):
    section("JOBS")
    src = open(os.path.join(ROOT, "app", "jobs.py"), encoding="utf-8").read()
    body = src[src.index("def s_voice"):src.index("def _dur")]
    ok("except V.VoiceError as e:" in body, "the page's voice-over step catches a VoiceError (never 'ready')")
    # (2026-11-22 review F7) a video request has no Resume button: a free voice's VoiceError says the step that works - its spoken
    # parts are kept, so carrying on speaks only the missing ones. The real s_voice on a test project (speak() fails at once)
    from app import jobs as J
    keep = (J.PROJ, V.speak, V.release_engine)
    said = {}
    try:
        J.PROJ = os.path.join(d, "jobs_projects")
        os.makedirs(os.path.join(J.PROJ, "vej"))
        with open(os.path.join(J.PROJ, "vej", "script.txt"), "w", encoding="utf-8") as f:
            f.write("One short line. Then another one.")

        def _fail(*a, **k):
            raise V.VoiceError("edge-tts failed 6 times on part 2 of 3 (no internet) - check the internet")
        V.speak, V.release_engine = _fail, (lambda: None)
        for v in (VOICE, "clone:abc123"):
            j = {"id": "vej", "slug": "vej", "options": {"voice": v}, "stages": {k: {"status": "pending"} for k, _ in J.STAGES}}
            try:
                J.s_voice(j)
                said[v] = "ready"
            except RuntimeError as e:
                said[v] = str(e)
    finally:
        J.PROJ, V.speak, V.release_engine = keep
    fv = said.get(VOICE, "")
    ok(fv.startswith("edge-tts failed 6 times on part 2") and fv.endswith("ask Claude to carry on with your video: only the missing "
                                                                          "parts are spoken.") and "Resume" not in fv,
       f"a free voice's VoiceError on a video request: its error + 'ask Claude to carry on with your video: only the missing parts "
       f"are spoken' - never 'press Resume' (no such button) ({fv[-80:]!r})")
    ok(said.get("clone:abc123", "").endswith(" - then press Resume."), "...a cloned voice's error keeps its own line")
    import json
    wn = json.load(open(os.path.join(ROOT, "library", "whatsnew.json"), encoding="utf-8"))
    fw = json.dumps(next((e for e in wn if e.get("id") == "2026-11-20-free-voice-whole"), {}), ensure_ascii=False)
    ok("press Resume" not in fw and "ask Claude to carry on with your video (in the Script Reaper, press its voice-over button again) - "
       "only the missing parts are spoken" in fw, "What's new (2026-11-20-free-voice-whole): the step that works - never 'press Resume'")
    vsrc = open(os.path.join(ROOT, "studio", "voices.py"), encoding="utf-8").read()
    sp = vsrc[vsrc.index("def speak("):vsrc.index("def words_lang(")]
    ok(".save(" not in sp and "_edge_long(" in sp, "speak() never sends the whole script in one request any more")


def main():
    sys.stdout.reconfigure(errors="replace")         # a cp1252 console prints "?" for what it cannot show, never a crash
    sys.modules["edge_tts"] = types.SimpleNamespace(Communicate=Fake.Communicate)
    V._need_editor = lambda *a, **k: None
    V._edge_pause = lambda k: None
    d = tempfile.mkdtemp(prefix="yta_edge_")
    try:
        test_parts()
        test_check()
        test_speak(d)
        test_shorts(d)
        test_jobs(d)
    finally:
        shutil.rmtree(d, ignore_errors=True)
    print(f"ALL OK ({N[0]} checks)")


if __name__ == "__main__":
    main()
