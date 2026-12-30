"""Script Reaper: a French script is voiced in French (2026-11-15, seen in report mwf3kh6m: two French scripts were voiced with
edge-tts en-GB-RyanNeural, the English voice a script gets when its language is not known).

  .venv\\Scripts\\python.exe tools\\script_lang_selftest.py      -> "ALL OK (N checks)" or the first failed check (SLANG_ALL=1: every one)

No network, no voice is made (studio.voices' speak / synth are faked), every file goes to a temp script_lab.

1. The free voice follows the script's language however it was typed: "French", the word the page's Language box suggests in
   each studio language ("français", "Französisch", "francés", "francês", "Frans", "الفرنسية"), a code ("fr", "fr-FR");
   Spanish / German / Portuguese the same way; English or nothing = the English voice, as before.
2. A cloned voice gets the language code of those words too ("français" -> fr: it was dropped, so the clone spoke its default).
3. The language a saved script keeps (meta "lang"): the request's own lang=; a translate without one = French (what its prompt
   asks for); a script written in a catalogue whose language is French (a niche translated into French) and its 3 A/B variants;
   a similar / tweak of a French script; a translated catalogue says its language. A script in an English catalogue keeps none,
   as before. End to end: the script written in the French catalogue is voiced in French.
4. (2026-11-16, bug mwf3kh6m) A voice-over's words say their language: a cloned voice's voice.words.json (the words.json of a video
   sent from it) and a page request's cloned voice-over (app/jobs.py s_voice, `studio.voices voiceover`) - the footage step reads a
   video's language from them. Its review: the language of the WORDS - a voice's own tag never stands against them (a French
   script read by an 'en'-tagged Fish voice is French, an English one read by a French-tagged clone English).
"""
import contextlib, io, json, os, socket, sys, tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
TMP = tempfile.mkdtemp(prefix="yta_slang_selftest_")
os.environ["YTA_SCRIPT_LAB"] = os.path.join(TMP, "script_lab")        # before studio.scripter is imported: every file lives here
os.environ["YTA_AUTOPILOT_DIR"] = os.path.join(TMP, "autopilot")
os.environ["YTA_NO_AUTOPILOT"] = "1"
try:
    sys.stdout.reconfigure(errors="backslashreplace")                  # Arabic in a check line never crashes a cp1252 pipe
except Exception:                                                      # noqa: BLE001
    pass


def _no_net(*a, **k):
    raise OSError("script_lang_selftest: no network")


socket.socket.connect = _no_net
socket.getaddrinfo = _no_net
from studio import scripter as SC, voices as V                         # noqa: E402

N, FAILED = [0], []
KEEP_GOING = os.environ.get("SLANG_ALL") == "1"


def ok(cond, what):
    N[0] += 1
    if not cond:
        if KEEP_GOING:
            FAILED.append(what); print(f"  FAIL {what}"); return
        raise SystemExit(f"FAILED: {what}")
    print(f"  ok  {what}")


SPOKE, SYN = [], []


def _speak(text, v, out, **k):                                         # the free voice (edge-tts): which voice it was asked for
    SPOKE.append(v)
    open(out, "wb").write(b"ID3 fake voice")
    return {"engine": f"edge-tts ({v})", "label": "AI voice: test"}


def _synth(text, v, out, language=None, **k):                           # a cloned voice: which language it was told
    SYN.append(language)
    open(out, "wb").write(b"ID3 fake voice")
    return {"engine": "clone (test)", "label": "AI voice: test", "duration": 1.0, "words": [], "wer": 0.0}


V.speak, V.synth, V.release_engine = _speak, _synth, (lambda *a, **k: None)
FR, ES, DE, PT, EN = "fr-FR-HenriNeural", "es-ES-AlvaroNeural", "de-DE-ConradNeural", "pt-BR-AntonioNeural", "en-GB-RyanNeural"
_n = [0]


def a_script(lang=None, text="Bonjour à tous. Voici une histoire vraie.", **meta):
    _n[0] += 1
    sid = f"lang-test-{_n[0]}"
    os.makedirs(SC.D("scripts", sid), exist_ok=True)
    open(SC.D("scripts", sid, "script.md"), "w", encoding="utf-8").write(f"# Test\n\n## SCRIPT\n{text}\n")
    SC._w(SC.D("scripts", sid, "meta.json"), dict(meta, **({"lang": lang} if lang is not None else {})))
    return sid


def voiced(sid, pick=None):
    SPOKE.clear(); SYN.clear()
    with contextlib.redirect_stdout(io.StringIO()):
        try:
            SC.voice(sid, pick)
        except (Exception, SystemExit) as e:                           # noqa: BLE001
            return f"{type(e).__name__}: {e}"
    return SPOKE[-1] if SPOKE else ("clone", SYN[-1]) if SYN else None


print("1. the free voice for the script's language, however it was typed")
for want, words in ((FR, ("French", "français", "Français", "FRANÇAIS", "francais", "Französisch", "francés", "francês", "Frans",
                          "الفرنسية", "fr", "fr-FR", "French (Canada)")),
                    (ES, ("Spanish", "español", "espagnol", "Spanisch", "espanhol", "Spaans", "es", "es-MX")),
                    (DE, ("German", "Deutsch", "allemand", "alemán", "alemão", "Duits", "de")),
                    (PT, ("Portuguese", "português", "portugais", "portugués", "Portugiesisch", "Portugees", "pt-BR", "Brazilian Portuguese")),
                    (EN, (None, "", "English", "anglais", "en"))):
    got = {w: voiced(a_script(w)) for w in words}
    bad = {w: g for w, g in got.items() if g != want}
    ok(not bad, f"{want}: {', '.join(repr(w) for w in words)}" + (f" - got {bad}" if bad else ""))
ok(voiced(a_script("français"), "de-DE-ConradNeural") == DE, "a voice the member picked is never changed by the script's language")

print("2. a cloned voice is told the language code")
got = {w: voiced(a_script(w), "clone:test01") for w in ("French", "français", "Französisch", "fr-FR", "Deutsch", "español", None)}
ok(got == {"French": ("clone", "fr"), "français": ("clone", "fr"), "Französisch": ("clone", "fr"), "fr-FR": ("clone", "fr"),
           "Deutsch": ("clone", "de"), "español": ("clone", "es"), None: ("clone", None)}, f"clone: {got}")

print("3. the language a saved script keeps")
SC._w(SC.D("catalogs", "cat-en", "catalog.json"), {"name": "Hidden Cost", "language": "English", "structure": []})
SC._w(SC.D("catalogs", "cat-fr", "catalog.json"), {"name": "Hidden Cost (français)", "language": "French", "translated_from": "cat-en",
                                                   "structure": []})
ANSWER = ("# {t}\nTITLES: a | b | c\nLENGTH: 1 min, 20 words\n## SCRIPT\n{s}\n## BEATS\n0:00 | Intro | hook | x\n"
          "## SOURCES TO CHECK\n- x\n## DESCRIPTION\nUne ligne.\n\n0:00 Intro\n## TAGS\na, b\n")


def saved(kind, answer, **args):
    r = SC.new(kind, **args)
    SC.take(r["id"])
    SC.set_status(r["id"], "running", "Claude is writing", writer={"how": "console", "pid": os.getpid()})
    p = os.path.join(TMP, r["id"] + ".md")
    open(p, "w", encoding="utf-8").write(answer)
    with contextlib.redirect_stdout(io.StringIO()):
        try:
            out = SC.save(r["id"], p)
        except (Exception, SystemExit) as e:                           # noqa: BLE001
            return f"{type(e).__name__}: {e}", {}
    sids = out if isinstance(out, list) else [out]
    return out, {s: (SC._j(SC.D("scripts", s, "meta.json"), {}) or {}).get("lang") for s in sids}


en_sid, m = saved("write", ANSWER.format(t="The Hidden Cost", s="Hello everyone. This is a true story."), catalog="cat-en", minutes="1",
                  topic="x")
ok(list(m.values()) == [None], f"a script in an English catalogue keeps no language, as before {m}")
fr_sid, m = saved("write", ANSWER.format(t="Le coût caché", s="Bonjour à tous. Voici une histoire vraie."), catalog="cat-fr", minutes="1",
                  topic="x")
ok(list(m.values()) == ["French"], f"a script written in the French catalogue (a niche translated into French): French {m}")
ok(voiced(fr_sid) == FR, f"...and its voice-over is French ({voiced(fr_sid)})")
_, m = saved("translate", ANSWER.format(t="Le coût caché", s="Bonjour."), script=en_sid, lang="français")
ok(list(m.values()) == ["French"], f"a translate with lang=français (the page's French placeholder word): French {m}")
_, m = saved("translate", ANSWER.format(t="El coste oculto", s="Hola."), script=en_sid, lang="Spanish")
ok(list(m.values()) == ["Spanish"], f"a translate with lang=Spanish: Spanish {m}")
_, m = saved("translate", ANSWER.format(t="Le coût caché", s="Bonjour."), script=en_sid)
ok(list(m.values()) == ["French"], f"a translate without lang= (its prompt asks for French): French {m}")
for kind, extra in (("similar", {}), ("tweak", {"notes": "plus court"})):
    _, m = saved(kind, ANSWER.format(t="Le coût caché 2", s="Bonjour encore."), script=fr_sid, **extra)
    ok(list(m.values()) == ["French"], f"a {kind} of the French script: French {m}")
_, m = saved("similar", ANSWER.format(t="Hidden Cost 2", s="Hello again."), script=en_sid)
ok(list(m.values()) == [None], f"a similar of the English script: none, as before {m}")
AB = ("RECOMMENDED: B - le meilleur crochet\n" + "".join(f"=== VARIANT {v} ===\n" + ANSWER.format(t=f"Titre {v}", s="Bonjour.")
                                                          for v in "ABC"))
out, m = saved("ideas", AB, catalog="cat-fr", angle="Le Titanic")
ok(isinstance(out, list) and len(m) == 3 and set(m.values()) == {"French"}, f"the 3 A/B test scripts in the French catalogue: French {m}")
cr = SC.new("translate", catalog="cat-en")
SC.take(cr["id"]); SC.set_status(cr["id"], "running", "Claude is writing", writer={"how": "console", "pid": os.getpid()})
cp = os.path.join(TMP, "cat_answer.md")
open(cp, "w", encoding="utf-8").write('```json\n{"name": "Le coût caché", "language": "English", "structure": []}\n```\n')
with contextlib.redirect_stdout(io.StringIO()):
    cid = SC.save(cr["id"], cp)
cat = SC._catalog(cid) or {}
ok(cat.get("language") == "French" and cat.get("name") == "Le coût caché (French)",
   f"a niche translated without lang= says French (never \"(None)\"), whatever the writer left in its language key "
   f"({cat.get('name')!r}, {cat.get('language')!r})")

print("4. a voice-over's words say their language (2026-11-16, bug mwf3kh6m: the footage step reads a video's language from them)")
WFR = [{"w": "Bonjour", "s": 0.0, "e": 0.4}, {"w": "à", "s": 0.45, "e": 0.55}, {"w": "tous.", "s": 0.6, "e": 0.9}]


def _synth_w(text, v, out, language=None, **k):                        # a cloned voice that times the script's words (forced
    return dict(_synth(text, v, out, language=language), words=WFR, language=language or "en")   # alignment) in its language


V.synth = _synth_w
fsid = a_script("français")
voiced(fsid, "clone:test01")
vw = SC._j(SC.D("scripts", fsid, "voice.words.json"), {}) or {}
ok(vw.get("language") == "fr" and vw.get("words") == WFR,
   f"the Script Reaper's cloned voice-over: voice.words.json says French - a video sent from it copies it as its words.json "
   f"({vw.get('language')!r})")
from app import jobs as J                                              # noqa: E402
J.PROJ = os.path.join(TMP, "projects")                                 # (never the tool's projects/)
pj = {"slug": "slang-page-voice", "options": {"voice": "clone:test01"},
      "stages": {k: {"label": n, "status": "waiting", "pct": 0} for k, n in J.STAGES}}
os.makedirs(J.pdir(pj))
open(os.path.join(J.pdir(pj), "script.txt"), "w", encoding="utf-8").write("Bonjour à tous.\n")
_speak0 = V.speak
V.speak = lambda text, v, out, **k: (open(out, "wb").write(b"ID3 fake voice"),
                                     {"engine": "clone (test)", "audio": out, "duration": 0.9, "words": WFR, "label": "AI voice: test",
                                      "language": "fr"})[1]
try:
    with contextlib.redirect_stdout(io.StringIO()):
        J.s_voice(pj)
    pw = json.load(open(os.path.join(J.pdir(pj), "words.json"), encoding="utf-8"))
except Exception as e:                                                 # noqa: BLE001
    pw = {"error": f"{type(e).__name__}: {e}"}
finally:
    V.speak = _speak0
ok(pw.get("language") == "fr" and pw.get("words") == WFR,
   f"a page request's cloned voice-over (studio.voices voiceover): its words.json says the language it was read in ({pw.get('language')!r})")
# (the review of F2, 2026-11-16) the language a voice-over's words.json records is its WORDS' language: the voice's own tag (Fish's
# My-voices language, a clone's - the page sends no script language) never stands against them. A French script read by an
# 'en'-tagged Fish voice is French, an English one read by a French-tagged clone English; a script too short to tell keeps it
from studio import vlang as VL                                         # noqa: E402
FR25 = ("Le soir tombe sur le village et les lumières s'allument une à une dans les maisons de la vallée pendant que le vent "
        "souffle encore sur les toits.")
EN25 = ("The evening falls on the village and the lights come on one by one in the houses of the valley while the wind still "
        "blows over the roofs.")
WW = lambda t: [{"w": w, "s": round(k * 0.4, 2), "e": round(k * 0.4 + 0.3, 2)} for k, w in enumerate(t.split())]


def page_voice(slug, text, tag, voice="fish:test01"):
    """the page's voice-over of `text` by a voice whose result says `tag` -> (words.json's "language", vlang's answer)"""
    pj_ = {"slug": slug, "options": {"voice": voice}, "stages": {k: {"label": n, "status": "waiting", "pct": 0} for k, n in J.STAGES}}
    os.makedirs(J.pdir(pj_))
    open(os.path.join(J.pdir(pj_), "script.txt"), "w", encoding="utf-8").write(text + "\n")
    V.speak = lambda t, v, out, **k: (open(out, "wb").write(b"ID3 fake voice"),
                                      {"engine": "fish (test)", "audio": out, "duration": 9.0, "words": WW(text),
                                       "label": "AI voice: test", "language": tag})[1]
    try:
        with contextlib.redirect_stdout(io.StringIO()):
            J.s_voice(pj_)
        w = json.load(open(os.path.join(J.pdir(pj_), "words.json"), encoding="utf-8"))
        return w.get("language"), VL.video_lang(J.pdir(pj_))
    except Exception as e:                                             # noqa: BLE001
        return f"{type(e).__name__}: {e}"
    finally:
        V.speak = _speak0


got = [page_voice("slang-fr-by-en", FR25, "en"), page_voice("slang-en-by-fr", EN25, "fr", "clone:test01"),
       page_voice("slang-fr-by-fr", FR25, "fr")]
ok(got == [(None, "fr"), (None, "en"), ("fr", "fr")],
   f"the page's voice-over records the language of its words: a French script read by an 'en'-tagged Fish voice is French, an "
   f"English one read by a French-tagged clone English (never the voice's own tag against them); one that agrees is kept ({got})")
V.synth = lambda text, v, out, language=None, **k: dict(_synth(text, v, out, language=language), words=WW(EN25),
                                                        language=language or "fr")   # (a clone tagged French: its own language)
esid = a_script(None, text=EN25)                                       # (a script with no language: an English catalogue's)
voiced(esid, "clone:test01")
ve = SC._j(SC.D("scripts", esid, "voice.words.json"), {}) or {}
ok(ve.get("words") == WW(EN25) and "language" not in ve,
   f"...and the Script Reaper's, for a script with no language of its own: an English script read by a French-tagged clone "
   f"records no French ({ve.get('language')!r})")
if FAILED:
    raise SystemExit(f"{len(FAILED)} FAILED of {N[0]} checks:\n  " + "\n  ".join(FAILED))
print(f"ALL OK ({N[0]} checks)")
