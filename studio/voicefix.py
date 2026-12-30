"""Breathy / whispered voice check (2026-12-16, the owner: "pourquoi le narrateur murmure parfois ?").

An AI voice that is not whispery (ai33 Adrian Laurent) can still let the last word of a sentence fall into a breath: the
voice-over then whispers for half a second. No other check saw it: whispery voices are blocked by name / id, the voice QC
checks pace, pauses and word times, and the loudness stays normal. This module measures the timbre itself.

breathy(x, sr)            -> the start (s) of every half-second that is not silent, not voiced (pitch autocorrelation < 0.35
                             between 70 and 300 Hz) and noise-flat (spectral flatness > 0.64). Clean voice-overs measure 0.
sentences(words, times)   -> the sentence (first word index, last word index) around each time.
fix(audio, words, speak)  -> re-speaks each breathy sentence with speak(text, out_path) (up to 3 takes, the cleanest kept),
                             splices it in at the old sentence's loudness and writes the result over `audio`; returns a
                             report dict. The caller times the words again afterwards (the sentence lengths change a little).

python -m studio.voicefix check <audio> [--words words.json]   -> prints the breathy moments (and their sentences)
"""
import json
import os
import re
import subprocess
import sys
import tempfile

import numpy as np

SR = 16000
VOICED_MIN = 0.35
FLAT_MAX = 0.64
SILENT_DB = -40.0


def _load(path, sr=SR):
    import soundfile as sf
    fd, tmp = tempfile.mkstemp(suffix=".wav"); os.close(fd)
    try:
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", path, "-ac", "1", "-ar", str(sr), tmp], check=True)
        x, _ = sf.read(tmp, dtype="float32")
    finally:
        try:
            os.remove(tmp)
        except OSError:
            pass
    return x


def breathy(x, sr=SR):
    L = sr // 2
    bad = []
    for i in range(0, len(x) - L, L):
        s = x[i:i + L]
        r = np.sqrt((s ** 2).mean()) + 1e-9
        if 20 * np.log10(r) < SILENT_DB:
            continue
        f = s - s.mean()
        n = min(len(f), sr // 2)
        ac = np.correlate(f[:n], f[:n], "full")[n - 1:]
        v = ac[sr // 300:sr // 70].max() / (ac[0] + 1e-9)
        sp = np.abs(np.fft.rfft(s * np.hanning(L))) + 1e-9
        fl = np.exp(np.log(sp).mean()) / sp.mean()
        if v < VOICED_MIN and fl > FLAT_MAX:
            bad.append(round(i / sr, 2))
    return bad


FRAME = 0.03
VOICED_R = 0.45


def voiced_share(seg, sr=SR):
    """share of the 30 ms frames of `seg` (not silent) that carry a pitch (autocorrelation > 0.45 in 70-400 Hz)."""
    F = int(FRAME * sr)
    n = v = 0
    for i in range(0, len(seg) - F, F // 2):
        s = seg[i:i + F]
        if 20 * np.log10(np.sqrt((s ** 2).mean()) + 1e-9) < -45:
            continue
        f = s - s.mean()
        ac = np.correlate(f, f, "full")[F - 1:]
        n += 1
        v += ac[sr // 400:sr // 70].max() / (ac[0] + 1e-9) > VOICED_R
    return (v / n if n else None), n


def whispered(x, words, sr=SR):
    """the words said without a voice: [(start, word, voiced share)]. A spoken French word has a vowel, so 30 %+ of its
    frames are voiced (median 0.55-0.67 on our voice-overs); a whispered one has energy and almost none. A sentence's
    last word counts under 0.15, any other under 0.08 (a short word's times can be a little off)."""
    out = []
    for w in words:
        t, s, e = _w(w)
        if e - s < 0.12:
            continue
        sh, n = voiced_share(x[int(s * sr):int(e * sr)], sr)
        if sh is None or n < 4:
            continue
        lim = 0.15 if re.search(r"[.!?…]$", t.strip()) else 0.08
        if sh < lim:
            out.append((round(s, 2), t, round(sh, 2)))
    return out


def take_ok(y, sr=SR):
    """a re-spoken sentence: every 0.3 s stretch with sound must carry some voice, its last word above all."""
    L = int(0.3 * sr)
    nz = np.where(np.abs(y) > 0.01)[0]
    if not len(nz):
        return False
    y = y[nz[0]:nz[-1] + 1]
    for i in list(range(0, max(1, len(y) - L), L // 2)) + [max(0, len(y) - L)]:
        sh, n = voiced_share(y[i:i + L], sr)
        if sh is not None and n >= 6 and sh < 0.12:
            return False
    return True


def _w(w):
    return w.get("w", w.get("word", "")), float(w.get("s", w.get("start", 0))), float(w.get("e", w.get("end", 0)))


def sentences(words, times):
    ends = [i for i, w in enumerate(words) if re.search(r"[.!?…]$", _w(w)[0].strip())] or [len(words) - 1]
    if ends[-1] != len(words) - 1:
        ends.append(len(words) - 1)
    out = []
    for t in times:
        # the sentence that holds t; only a t in the pause just after a sentence (a breath, <0.6 s) goes to that one
        # (2026-12-16: "--at 268" re-spoke the sentence before, which ended at 267.4 s)
        k = next((i for i in ends if _w(words[i])[2] >= t), ends[-1])
        j = max([i for i in ends if i < k], default=-1) + 1
        if j > 0 and _w(words[j])[1] > t and t - _w(words[j - 1])[2] < 0.6:
            k = j - 1
            j = max([i for i in ends if i < k], default=-1) + 1
        if (j, k) not in out:
            out.append((j, k))
    return out


def _sentences_of(script):
    return [s.strip() for s in re.split(r"(?<=[.!?…])\s+", re.sub(r"\s+", " ", script or "")) if s.strip()]


_U = "zéro un deux trois quatre cinq six sept huit neuf dix onze douze treize quatorze quinze seize dix-sept dix-huit dix-neuf".split()
_T = {2: "vingt", 3: "trente", 4: "quarante", 5: "cinquante", 6: "soixante", 8: "quatre-vingt"}


def _fr(n):
    """a French number in words (0-9999) - only to match a transcript's digits with a script that spells them."""
    if n < 20:
        return _U[n]
    if n < 100:
        t, u = divmod(n, 10)
        if t in (7, 9):
            return _T[t - 1] + ("-et-" if n == 71 else "-") + _U[10 + u]
        base = _T[t]
        if u == 0:
            return base + ("s" if t == 8 else "")
        return base + ("-et-" if u == 1 and t != 8 else "-") + _U[u]
    if n < 1000:
        c, r = divmod(n, 100)
        head = "cent" if c == 1 else _U[c] + " cent" + ("s" if r == 0 else "")
        return head + (" " + _fr(r) if r else "")
    m, r = divmod(n, 1000)
    return ("mille" if m == 1 else _fr(m) + " mille") + (" " + _fr(r) if r else "")


def _norm(s):
    s = re.sub(r"\d+", lambda m: _fr(int(m.group())) if len(m.group()) <= 4 else m.group(), s.lower())
    return re.sub(r"[^\w]+", " ", s).strip()


def _script_sentence(heard, script, where=None):
    """the script's own sentence for what the aligner / transcript heard (never re-speak a misheard transcript).
    where = how far into the voice-over (0-1): breaks ties between sentences that read alike ("Erreur numéro ...")."""
    import difflib
    best, r = None, 0.0
    n = max(1, len(script) - 1)
    h = _norm(heard)
    # one sentence, or 2-3 in a row (the transcript can join sentences: "Erreur numéro 5, Tu pars ...")
    for i in range(len(script)):
        for m in (1, 2, 3):
            if i + m > len(script):
                break
            s = " ".join(script[i:i + m])
            ns = _norm(s)
            if not 0.8 <= len(ns) / max(1, len(h)) <= 1.25:      # it must say the same amount: a splice never drops words
                continue
            q = difflib.SequenceMatcher(None, h, ns).ratio()
            if where is not None:
                q -= 0.15 * abs(i / n - where)
            if q > r:
                best, r = s, q
    return best if r >= 0.6 else None


def says_text(path, text, lang="fr"):
    """does the take SAY the text? (2026-12-16: a re-spoken "Le vrai butin dort dans le coffre." came back from ai33 as
    "Le gifre du matin décide des motifs ..." - a voice-only check passed it). True / False, None = no transcriber here."""
    import difflib
    try:
        from studio import voices as VV
        heard = " ".join(w.get("w", w.get("word", "")) for w in VV._asr(path, lang, quick=True))
    except Exception:
        return None
    return difflib.SequenceMatcher(None, _norm(heard), _norm(text)).ratio() >= 0.75


def _take_whispers(path, text, lang="fr"):
    """whispered words in one re-spoken take, measured like the detection (forced alignment of its own words); no
    aligner -> the 0.3 s-window check. A take that does not say its text = 99 (never used)."""
    if says_text(path, text, lang) is False:
        return 99
    y16 = _load(path)
    try:
        from studio import voices as VV
        aw = VV._aw_text(text)
        tm = VV._force(path, aw, lang)
        if tm and len(tm) == len(aw):
            ws = [{"w": w, "s": s, "e": e} for w, (s, e) in zip(aw, tm)]
            if ws and not re.search(r"[.!?…]$", ws[-1]["w"]):
                ws[-1]["w"] += "."
            return len(whispered(y16, ws))
    except Exception:
        pass
    return 0 if take_ok(y16) else 1


def fix(audio, words, speak, log=print, takes=3, max_chars=0, script=None, lang="fr", only_at=None):
    """script = the script's sentences (list) or text: the re-spoken words come from it, never from a transcript."""
    if isinstance(script, str):
        script = _sentences_of(script)
    """speak(text, out_path) makes one take of `text`. Returns {"found", "fixed", "left", "sentences"}."""
    import soundfile as sf
    sr = 48000
    x = _load(audio, sr)
    x16 = _load(audio)
    if only_at:                     # these sentences, whatever they sound like (a wrong sentence heard by ear / the transcript)
        bad = list(only_at)
    else:
        bad = [s for s, _, _ in whispered(x16, words)] if words else []
        bad += [t for t in breathy(x16) if not any(abs(t - s) < 0.6 for s in bad)]
    rep = {"found": len(bad), "fixed": 0, "left": 0, "sentences": [], "chars": 0}
    if not bad or not words:
        return rep
    spans = sentences(words, sorted(bad))
    rep["chars"] = sum(len(" ".join(_w(w)[0] for w in words[j:k + 1])) for j, k in spans)
    if max_chars and rep["chars"] > max_chars:
        log(f"[voicefix] {len(spans)} whispered sentence(s), {rep['chars']} characters to re-speak - over {max_chars}: "
            "nothing re-spoken (python -m studio.voicefix fix <slug> --confirm)")
        rep["left"] = len(spans)
        return rep
    work = tempfile.mkdtemp(prefix=".voicefix_", dir=os.path.dirname(os.path.abspath(audio)))
    pieces = []
    try:
        for j, k in spans:
            heard = " ".join(_w(w)[0] for w in words[j:k + 1])
            a, b = _w(words[j])[1], _w(words[k])[2]
            text = _script_sentence(heard, script, a / max(1e-6, _w(words[-1])[2])) if script else heard
            if not text:
                log(f"[voicefix] {_w(words[j])[1]:.1f}s: no script sentence matches \"{heard[:60]}\" - kept as it is")
                rep["left"] += 1
                continue
            a, b = _w(words[j])[1], _w(words[k])[2]
            old_n = sum(1 for s, _, _ in whispered(x16, words[j:k + 1]))
            best = None
            for n in range(takes):
                out = os.path.join(work, f"s{j}_{n}.mp3")
                try:
                    speak(text, out)
                except Exception as e:  # a failed take keeps the old sentence
                    log(f"[voicefix] take {n + 1} of \"{text[:50]}\" failed: {e}")
                    continue
                y = _load(out, sr)
                nz = np.where(np.abs(y) > 0.01)[0]
                if not len(nz):
                    continue
                y = y[max(0, nz[0] - int(0.03 * sr)):nz[-1] + int(0.08 * sr)]
                nb = _take_whispers(out, text, lang)
                if best is None or nb < best[0]:
                    best = (nb, y)
                if nb == 0:
                    break
            if best is None or best[0] >= 99 or (not only_at and best[0] >= max(1, old_n)):
                log(f"[voicefix] {a:.1f}s: no take better than the original ({old_n} whispered) - kept: \"{text[:60]}\"")
                rep["left"] += 1
                continue
            pieces.append((a, b, best[1], best[0], text))
        for a, b, y, nb, text in sorted(pieces, key=lambda p: -p[0]):
            ia, ib = int(max(0, a - 0.02) * sr), int((b + 0.05) * sr)
            old = x[ia:ib]
            g = (np.sqrt((old ** 2).mean()) + 1e-9) / (np.sqrt((y ** 2).mean()) + 1e-9)
            x = np.concatenate([x[:ia], y * g, x[ib:]])
            rep["fixed" if nb == 0 else "left"] += 1
            rep["sentences"].append({"at": round(a, 2), "text": text, "clean": nb == 0})
            log(f"[voicefix] {a:.1f}s re-spoken{' (still breathy)' if nb else ''}: \"{text[:70]}\"")
        tmpw = os.path.join(work, "fixed.wav")
        sf.write(tmpw, x, sr)
        ext = os.path.splitext(audio)[1].lower()
        enc = {".mp3": ["-c:a", "libmp3lame", "-q:a", "2"], ".m4a": ["-c:a", "aac", "-b:a", "192k"]}.get(ext, ["-c:a", "pcm_s16le"])
        tmpo = os.path.join(work, "out" + ext)
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", tmpw, "-ar", "48000", "-ac", "1"] + enc + [tmpo], check=True)
        os.replace(tmpo, audio)
    finally:
        import shutil
        shutil.rmtree(work, ignore_errors=True)
    return rep


def _words(path):
    d = json.load(open(path, encoding="utf-8"))
    return d.get("words", d) if isinstance(d, dict) else d


def main(argv):
    if len(argv) < 2 or argv[0] not in ("check", "fix"):
        sys.exit("usage: python -m studio.voicefix check <audio> [--words words.json]\n"
                 "       python -m studio.voicefix fix <audio> --words words.json --script script.txt [--voice ai33:<id>] [--confirm]")
    audio = argv[1]
    words = _words(argv[argv.index("--words") + 1]) if "--words" in argv else []
    x = _load(audio)
    ww = whispered(x, words) if words else []
    br = breathy(x)
    if argv[0] == "check":
        print(f"[voicefix] {audio}: {len(ww)} whispered word(s), {len(br)} breathy half-second(s)" + ("" if ww or br else " - clean"))
        for s, t, sh in ww:
            print(f"  {s:7.2f}s  {t}  (voice {sh:.0%})")
        if not words and br:
            print(f"  breathy at {br[:20]} (give --words for the words)")
        sys.exit(1 if ww or br else 0)
    from studio import voice_ai33 as A
    voice = argv[argv.index("--voice") + 1] if "--voice" in argv else ""

    def speak(text, out):
        A.synth(text, voice, out, timing=False, qc=False, log=lambda *_: None)
    if "--script" not in argv:
        sys.exit("[voicefix] fix needs --script <script.txt>: the re-spoken sentences come from the script, never from a "
                 "transcript (a misheard 'Leonida t'attend' became 'l'énie date à temps')")
    script = open(argv[argv.index("--script") + 1], encoding="utf-8").read()
    at = [float(v) for v in argv[argv.index("--at") + 1].split(",")] if "--at" in argv else None
    rep = fix(audio, words, speak, max_chars=0 if "--confirm" in argv else A.CONFIRM_OVER, script=script, only_at=at)
    print(f"[voicefix] {rep['found']} found, {rep['fixed']} sentence(s) re-spoken clean, {rep['left']} left "
          f"({rep['chars']} characters, about {A.estimate(rep['chars']):.0f} ai33 credits)")
    if rep["fixed"]:
        print("[voicefix] the sentence lengths changed: time the words again (python -m studio.retime <slug> <audio>)")
    sys.exit(1 if rep["left"] else 0)


if __name__ == "__main__":
    main(sys.argv[1:])
