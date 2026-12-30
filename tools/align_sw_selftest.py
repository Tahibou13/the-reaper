"""Selftest: a cloned voice's word checks are told the script's language on every PC - WhisperX never guesses it on a short part
(studio.voices._asr -> studio.transcribe.words(..., language=)); a language with no word-timing model says so in plain words.

    .venv\\Scripts\\python.exe tools\\align_sw_selftest.py      -> "ALL OK (N checks)"

Bug mw6iix8c (2026-11-07): on a PC without a small NVIDIA card (no NVIDIA card, every Mac, a card of 6 GB or more) the check of
each part of an ENGLISH voice-over let WhisperX guess the part's language. A part full of Ugandan names (Entebbe, Kampala) was
heard as Swahili, which has no word-timing model, and the whole voice-over stopped with "No default align-model for language: sw"
(since the 11-07 update the message even blamed the internet and the antivirus). Also checked: the editor's own transcription
still detects the language with the same cache file names; a Voicebox Short is told its language when WhisperX can time it.
No models, no network: WhisperX's pipeline is a stub that hears Swahili when nobody tells it the language; the transcript cache
goes to a temp folder (never projects/.transcribe_cache).
2026-11-16 (bug mwf3kh6m): the transcript's language is written down - T.words returns it (heard, told, from the cache) and
transcribe() writes it into words.json (the footage step reads a video's language from it: studio.vlang). Its review: a transcript
cached before that ("language": null) writes none - its words decide, and a Russian one ('' to vlang) is no English video.
"""
import contextlib, io, json, os, shutil, sys, tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
os.environ["YTA_TRANSCRIBE_DEVICE"] = "cpu"                          # the member's PC: WhisperX on the processor
for _k in ("YTA_VOICE_QC_DEVICE", "YTA_NO_TRANSCRIBE_CACHE"):
    os.environ.pop(_k, None)
from studio import transcribe as T, voices as V                       # noqa: E402
from studio.torchguard import before_torch                            # noqa: E402
before_torch("the selftest")
import numpy as np, soundfile as sf, whisperx                         # noqa: E402
from whisperx import alignment as WA                                  # noqa: E402
from whisperx.utils import LANGUAGES as WHISPER_LANGS                 # noqa: E402

N = {"ok": 0, "bad": 0}
SAID = "Israeli commandos landed at Entebbe in Uganda near Kampala"
seen, aligns, HEARS = [], [], {"lang": "sw"}


def ok(cond, what):
    N["ok" if cond else "bad"] += 1
    print(("  ok  " if cond else "FAILED: ") + what)


class Pipe:
    """WhisperX's pipeline: told a language, it hears the script in it; told nothing, its detector hears HEARS["lang"]"""
    def transcribe(self, a, batch_size=16, language=None, **k):
        seen.append(language)
        if language is not None and language not in WHISPER_LANGS:      # as faster-whisper's tokenizer
            raise ValueError(f"'{language}' is not a valid language code")
        return {"segments": [{"text": " " + SAID, "start": 0.0, "end": 1.0}], "language": language or HEARS["lang"]}


def load_align_model(language_code=None, device=None, **k):           # as whisperx: no default model for most languages
    aligns.append(language_code)
    if language_code not in WA.DEFAULT_ALIGN_MODELS_TORCH and language_code not in WA.DEFAULT_ALIGN_MODELS_HF:
        raise ValueError(f"No default align-model for language: {language_code}")
    return "align-model", {"language": language_code}


def align(segs, am, meta, a, dev, return_char_alignments=False):
    return {"segments": [{"words": [{"word": w, "start": round(k * .1, 2), "end": round(k * .1 + .08, 2)}
                                    for k, w in enumerate(s["text"].split())]} for s in segs]}


def noise(p, seed, sr=24000):
    sf.write(p, np.random.default_rng(seed).normal(0, .05, sr).astype(np.float32), sr)
    return p


def main(tmp):
    print("1. the check of each part of an ENGLISH voice-over (a PC without a small NVIDIA card)")
    ok(V._qc_cpu() is False, "the emulated PC takes the English shortcut (no NVIDIA card: every Mac, most laptops)")
    part = noise(os.path.join(tmp, "part.wav"), 1)
    try:
        tk = V._check(part, {"i": 0, "text": SAID}, "en", True, None, tmp, 0)
        ok(seen == ["en"], f"WhisperX is told the script's language, it never guesses it (got {seen})")
        ok([w["w"] for w in tk["asr"]] == SAID.split() and not tk["flags"], f"the English words come back, no flags (WER {tk['wer']:.2f})")
        ok("sw" not in aligns, "no Swahili word-timing model is asked for")
    except Exception as e:                                             # noqa: BLE001
        ok(False, f"the voice-over STOPS at this part: {type(e).__name__}: {str(e)[:170]}")

    print("2. the transcript cache: the editor's own transcription is unchanged")
    HEARS["lang"] = "fr"                                               # (a language with a word-timing model: detection finishes)
    ed = noise(os.path.join(tmp, "editor.wav"), 2)
    base = os.path.join(T._CDIR, f"{T.audio_hash(ed)}_{T.MODEL}_{T._dev_tag()}_v{T._PIPE_V}")
    try:
        seen.clear()
        T.words(ed)
        ok(seen == [None], f"T.words(audio) with no language still lets WhisperX detect it (a member's own recording) (got {seen})")
        ok(os.path.exists(base + ".json"), "  cached under the same file name as before (the transcripts on members' PCs still hit)")
        seen.clear()
        T.words(ed)
        ok(seen == [], "  the same audio again: from the cache")
        seen.clear()
        T.words(ed, language="en")
        ok(seen == ["en"] and os.path.exists(base + "_en.json"), "told the language: its own cache file, never the guessed transcript")
    except Exception as e:                                             # noqa: BLE001
        ok(False, f"T.words: {type(e).__name__}: {str(e)[:170]}")

    print("3. a language with no word-timing model says so (it is no download problem)")
    aligns.clear()
    try:
        T.load_align("sw", "cpu")
        ok(False, "load_align('sw') raises")
    except RuntimeError as e:
        m = str(e)
        ok("no word-timing model for 'sw'" in m and "internet" not in m and "antivirus" not in m, f"plain words: {m[:110]}")
        ok(len(aligns) <= 1, f"  at once: nothing deleted, no second download (WhisperX asked {len(aligns)}x)")
    aligns.clear()
    ok(T.load_align("en", "cpu") == ("align-model", {"language": "en"}) and aligns == ["en"], "a language with a model loads as before")
    has = getattr(T, "has_align", None)
    ok(has is not None and all(has(x) for x in ("en", "fr", "pt", "id")) and not any(has(x) for x in ("sw", "ms", "br")),
       "has_align: en / fr / pt / id have a word-timing model, sw / ms / br none (WhisperX's own tables)")

    print("4. Shorts: a Voicebox profile's voice-over is transcribed in the script's language")
    keep = {k: getattr(V, k) for k in ("voice_for_profile", "vb_status", "_vb_profile", "vb_generate", "_loudnorm", "_tighten_to",
                                       "_dur", "release_engine")}
    V.voice_for_profile = lambda pid: None                             # a profile made in Voicebox (not one of My voices)
    V.vb_status = lambda fresh=False: {"clone": False, "generate": True}
    V._vb_profile = lambda pid: ("Test voice", None, None)
    seeds = iter(range(3, 99))                                         # (new audio every time: the cache never answers)
    V.vb_generate = lambda pid, text, lang, out_wav, engine=None, progress=None: (noise(out_wav, next(seeds)), "Voicebox test")[1]
    V._loudnorm = lambda src, dst, **k: shutil.copyfile(src, dst)
    V._tighten_to = lambda raw, words, out_path, max_pause, label: (open(out_path, "wb").close(), words)[1]
    V._dur = lambda p: 1.0
    V.release_engine = lambda: None
    HEARS["lang"] = "en"
    out = os.path.join(tmp, "short", "voice.mp3")
    try:
        seen.clear()
        r = V.shorts_voice(SAID, "voicebox:p1", out, language="English")
        ok(seen == ["en"] and [w["w"] for w in r["words"]] == SAID.split(), f"WhisperX is told 'en' (got {seen})")
        seen.clear()
        V.shorts_voice(SAID, "voicebox:p1", out, language="Indonesian")
        ok(seen == [None], f"a code we do not know ('in' from 'Indonesian') is never passed: WhisperX detects it as before (got {seen})")
        seen.clear()
        V.shorts_voice(SAID, "voicebox:p1", out, language="Malay")
        ok(seen == [None], f"Malay (no word-timing model) is detected as before - often heard as Indonesian, which has one (got {seen})")
    except Exception as e:                                             # noqa: BLE001
        ok(False, f"shorts_voice: {type(e).__name__}: {str(e)[:170]}")
    finally:
        for k, f in keep.items():
            setattr(V, k, f)

    print("5. the transcript's language is written down (2026-11-16, bug mwf3kh6m: the footage step reads a video's language from it)")
    HEARS["lang"] = "fr"
    fr = noise(os.path.join(tmp, "fr.wav"), 201)
    try:
        d1, d2 = T.words(fr), T.words(fr)                              # (the 2nd from the cache)
        d3 = T.words(noise(os.path.join(tmp, "de.wav"), 202), language="de")
        ok((d1.get("language"), d2.get("language"), d3.get("language")) == ("fr", "fr", "de"),
           f"T.words returns the language WhisperX heard (fr), from the cache too, or the one it was told (de) "
           f"({d1.get('language')}, {d2.get('language')}, {d3.get('language')})")
        cwd = os.getcwd()
        os.chdir(tmp)                                                  # (projects/<slug> of the temp folder, never the tool's)
        try:
            with contextlib.redirect_stdout(io.StringIO()):
                T.transcribe(fr, "alignsw_lang_selftest")
            wj = json.load(open(os.path.join(tmp, "projects", "alignsw_lang_selftest", "words.json"), encoding="utf-8"))
        finally:
            os.chdir(cwd)
        ok(wj.get("language") == "fr" and wj.get("words"), f"transcribe() writes it into projects/<slug>/words.json ({wj.get('language')!r})")
    except Exception as e:                                             # noqa: BLE001
        ok(False, f"the transcript's language: {type(e).__name__}: {str(e)[:170]}")

    print("6. a transcript cached before 2026-11-16 (\"language\": null) of a voice-over in a language vlang has no words for")
    from studio import gate as G, vlang as VL                          # (the review of F2: vlang's '' = not English - never English)
    RU = ("Ночь опускается на деревню. Вечером в тихом доме над спящими улицами всё ещё горит одно окно. Никто по-настоящему "
          "не спит на этой улице, а собаки лают вдали. Утро приходит с дождём на крышах.")
    ru = noise(os.path.join(tmp, "ru.wav"), 203)
    try:
        os.makedirs(T._CDIR, exist_ok=True)
        rw = [{"w": w, "s": round(k * .4, 2), "e": round(k * .4 + .3, 2)} for k, w in enumerate(RU.split())]
        json.dump({"duration": rw[-1]["e"], "words": rw, "language": None},
                  open(os.path.join(T._CDIR, T._key(ru, T.MODEL) + ".json"), "w", encoding="utf-8"), ensure_ascii=False)
        seen.clear()
        d4 = T.words(ru)
        cwd = os.getcwd()
        os.chdir(tmp)
        try:
            with contextlib.redirect_stdout(io.StringIO()):
                T.transcribe(ru, "alignsw_nolang_selftest")
            lg = VL.video_lang(os.path.join("projects", "alignsw_nolang_selftest"))
        finally:
            os.chdir(cwd)
        ok(seen == [] and "language" not in d4 and lg == "" and G.foreign(lg) is True,
           f"a cache hit whose \"language\" is null: no language written - the words decide, and a Russian voice-over (vlang: '', "
           f"not English) is judged as a non-English video, never as an English one ({lg!r}, foreign {G.foreign(lg)})")
    except Exception as e:                                             # noqa: BLE001
        ok(False, f"a null-language cache hit: {type(e).__name__}: {str(e)[:170]}")


if __name__ == "__main__":
    tmp = tempfile.mkdtemp(prefix="yta_alignsw_")
    keep = (T.model, T._CDIR, whisperx.load_audio, whisperx.align, whisperx.load_align_model)
    try:
        T._CDIR = os.path.join(tmp, "cache")                          # never projects/.transcribe_cache
        V._GPU["v"] = None; V._QCD.clear()                            # nvidia-smi finds no card
        T.model = lambda name=T.MODEL: Pipe()
        whisperx.load_audio = lambda p: np.zeros(16000, dtype=np.float32)
        whisperx.align = align
        whisperx.load_align_model = load_align_model
        main(tmp)
    finally:
        T.model, T._CDIR, whisperx.load_audio, whisperx.align, whisperx.load_align_model = keep
        T._AL.clear(); V._GPU.clear(); V._QCD.clear()
        shutil.rmtree(tmp, ignore_errors=True)
    print(f"\nALL OK ({N['ok']} checks)" if not N["bad"] else f"\n{N['bad']} FAILED, {N['ok']} ok")
    sys.exit(1 if N["bad"] else 0)
