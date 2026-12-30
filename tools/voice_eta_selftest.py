"""Selftest: the cloned voice's time estimate follows this PC's newest voice-overs (video-time item 3, 2026-11-27).

    python tools\\voice_eta_selftest.py      -> "ALL OK (N checks)" or every failed check, then "FAILED: x of N"

The main PC's time study (2026-11-22): engine.json's recent_gen [13.012, 2.277, 7.086, 2.182] (oldest first) and the plain median
took 7.086 s of computing per second of voice: 'about 2 h 56' for a 4,010-word script that took 47.5 min. Now:
  RECENT    _recent_median: a weighted median, each run weighing half as much as the run four places newer - the old slow runs no
            longer hold it up, and one or two slow NEWEST runs do not take it over either
  ESTIMATE  minutes_for: the study's runs -> under an hour for its 4,010 words (was 176 min); the setup test / 3.0 fallbacks stay
  MODELS    a non-English voice-over runs the Multilingual model: _record_speed keeps its speed apart (recent_gen_ml) and minutes_for
            times a non-English script with it - or the English speed x 2.2 while there is none (never x 2.2 on top of it); a
            language given by name ("English", "French") times like its code; each list keeps the last 10 runs
No voice is spoken here: a temp engine.json only."""
import os as _yo, sys as _ys; _ys.path.insert(0, _yo.path.dirname(_yo.path.dirname(_yo.path.abspath(__file__))))  # licence: also when run by path
from yta_license import require as _yta_require; _yta_require()
import os, shutil, sys, tempfile  # noqa: E402

from studio import voices as V  # noqa: E402

N, FAILED = [0], []


def ok(cond, what):
    N[0] += 1
    if cond:
        print("  ok  " + what)
    else:
        FAILED.append(what)
        print("  FAIL " + what)


def est(words, rtf, load):
    return round((words / 2.7 * rtf + load) / 60, 1)


TMP = tempfile.mkdtemp(prefix="voice_eta_selftest_")
V.ENGINE_JSON = os.path.join(TMP, "engine.json")      # (never this PC's own engine.json)


def eng(**kw):
    V._w(V.ENGINE_JSON, kw)


try:
    print("RECENT")
    study = [13.012, 2.277, 7.086, 2.182]
    ok(V._median(study) == 7.086, "the old plain median of the study's runs: 7.086 s of computing per second of voice")
    ok(V._recent_median(study) == 2.277, f"the weighted median: 2.277 - the newest runs, not 7.086 ({V._recent_median(study)})")
    ok(V._recent_median([2.2, 2.3, 2.1, 9.0]) == 2.3, "one slow NEWEST run does not take it over (2.3, not 9.0)")
    ok(V._recent_median([9.0, 9.5, 2.1, 2.2, 2.3]) <= 2.3, "the PC got faster (a GPU): three new runs outweigh two old slow ones")
    ok(V._recent_median([2.0] * 8 + [9.0, 9.5]) == 2.0,
       "two slow NEWEST runs (voice-overs made while a render ran) do not take it over: 2.0, not 9.0")
    ok(V._recent_median([5.0]) == 5.0 and V._recent_median([]) is None and V._recent_median([None, 3.0]) == 3.0,
       "one run: itself; none: None (the fallbacks); a None in the list is skipped")
    print("ESTIMATE")
    eng(recent_gen=study, recent_load=[60.0])
    old, new = est(4010, 7.086, 60.0), V.minutes_for(4010)
    ok(old > 170 and new == est(4010, 2.277, 60.0) and 45 <= new <= 60,
       f"the study's 4,010-word script: {new} min (it took 47.5; the plain median said {old})")
    eng(probe={"rtf": 1.5, "load_s": 30})
    ok(V.minutes_for(1000) == est(1000, 1.5, 30), "no voice-over yet: the setup test's speed and load")
    eng()
    ok(V.minutes_for(1000) == est(1000, 3.0, 60.0), "no setup test either: 3.0 and 60 s, as before")
    print("MODELS")
    eng(recent_gen=[2.0], recent_load=[60.0])
    ok(V.minutes_for(1000, "fr") == est(1000, 2.0 * 2.2, 60.0), "French before any Multilingual run: the English speed x 2.2")
    eng(recent_gen=[2.0], recent_gen_ml=[4.0], recent_load=[60.0])
    ok(V.minutes_for(1000, "fr") == est(1000, 4.0, 60.0), "French after Multilingual runs: their own speed - never x 2.2 on top")
    ok(V.minutes_for(1000, "en") == est(1000, 2.0, 60.0), "English: Turbo's runs only (the Multilingual ones never mix in)")
    ok(V.minutes_for(1000, "English") == V.minutes_for(1000, "en") and V.minutes_for(1000, "French") == V.minutes_for(1000, "fr"),
       "a language given by name times like its code ('English' was timed as Multilingual before)")
    ok(V.minutes_for(1000, "xx") == V.minutes_for(1000, "fr"), "a language the cloned voices do not know: Multilingual, no error")
    eng()
    V._record_speed(gen_rtf=2.5, load_s=40, eng="turbo")
    V._record_speed(gen_rtf=5.0, eng="mtl")
    V._record_speed(gen_rtf=3.0)
    e = V._j(V.ENGINE_JSON, {}) or {}
    ok(e.get("recent_gen") == [2.5, 3.0] and e.get("recent_gen_ml") == [5.0] and e.get("recent_load") == [40.0],
       f"_record_speed: Turbo's runs (and a run with no engine named) in recent_gen, Multilingual's in recent_gen_ml ({e})")
    for i in range(12):
        V._record_speed(gen_rtf=1.0 + i, eng="mtl")
    e = V._j(V.ENGINE_JSON, {}) or {}
    ok(len(e.get("recent_gen_ml") or []) == 10 and e["recent_gen_ml"][-1] == 12.0 and e.get("recent_gen") == [2.5, 3.0],
       "each list keeps its last 10 runs, newest last")
finally:
    shutil.rmtree(TMP, ignore_errors=True)

if FAILED:
    print(f"FAILED: {len(FAILED)} of {N[0]} checks")
    sys.exit(1)
print(f"ALL OK ({N[0]} checks)")
