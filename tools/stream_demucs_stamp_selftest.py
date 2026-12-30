"""Selftest: a stream's voice stem after Demucs arrives, and the editor helpers' install folder (bug report mwp1diep-6c5e976ab5a0,
handoffs/2026-11-22-bugs-day.md item 4). Offline: a temp projects folder, 3-s test files; Demucs, pip and WhisperX never run.

    .venv\\Scripts\\python.exe tools\\stream_demucs_stamp_selftest.py      -> "ALL OK (N checks)"

  STANDIN  no Demucs: the full mix stands in for vocals.wav and _demucs says so (False)
  REUSE    _stem_reuse: the same podcast.* serves again - unless Demucs is here now and the stem was a stand-in ("demucs": false, or a
           stamp from before that mark on a vocals.wav older than the Demucs install), or "remove the music" is on with no
           strip_mix.wav; another podcast.* is always separated again
  INGEST   ingest_stream end to end (the separation and the transcription faked): Demucs installed after a stand-in -> separated
           again, "demucs": true stamped, the stand-in's transcript set aside and made again; only strip_mix.wav missing -> separated
           again, the transcript kept; nothing changed -> nothing redone; no Demucs -> "demucs": false stamped
  EDITOR   voices._editor_install on a PC with no user_voices/ yet: the folder is made first (no FileNotFoundError)
"""
import os as _yo, sys as _ys; _ys.path.insert(0, _yo.path.dirname(_yo.path.dirname(_yo.path.abspath(__file__))))  # licence: also when run by path
from yta_license import require as _yta_require; _yta_require()
import importlib.util, json, os, shutil, subprocess, sys, tempfile, time, types  # noqa: E402

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
TMP = tempfile.mkdtemp(prefix="stream_demucs_")
os.environ.setdefault("YTA_NO_AUTOPILOT", "1")
from studio import clipper as C, streamclips as SC, torchguard as TG, voices as V  # noqa: E402

N = [0, 0]


def ok(cond, what):
    N[0 if cond else 1] += 1
    print(("  ok   " if cond else "  FAIL ") + what, flush=True)


class Stop(Exception):
    """the transcription was reached (WhisperX never loads in this test)"""


def ff(*a):
    subprocess.run(["ffmpeg", "-v", "error", "-y", *a], capture_output=True, timeout=120)


def main():
    C.PROJ = os.path.join(TMP, "projects")                     # (P(slug, ...) reads it: never this PC's projects/)
    slug = "zz-stream"
    os.makedirs(SC.P(slug), exist_ok=True)
    src = SC.P(slug, "podcast.wav")
    ff("-f", "lavfi", "-i", "sine=frequency=440:duration=3", "-ac", "2", src)
    voc = SC.P(slug, "vocals.wav")
    real_find = importlib.util.find_spec
    demucs_here = {"v": False}
    importlib.util.find_spec = lambda name, *a, **k: (types.SimpleNamespace(name=name) if demucs_here["v"] else None) \
        if name == "demucs" else real_find(name, *a, **k)
    keep = SC._demucs, SC._demucs_installed_at, TG.before_torch
    try:
        print("\n[STANDIN]")
        got = SC._demucs(slug, src, 3.0, voc)
        ok(got is False and os.path.isfile(voc), "no Demucs: the full mix stands in for vocals.wav and _demucs returns False")

        print("\n[REUSE]")
        stamp = {"src": "podcast.wav", "size": os.path.getsize(src), "duration": 3.0}
        stand_in = dict(stamp, demucs=False)
        ok(SC._stem_reuse(slug, voc, stamp, stand_in, 3.0) == (True, "", False), "still no Demucs: the stand-in serves again (nothing better yet)")
        demucs_here["v"] = True
        SC._demucs_installed_at = lambda: os.path.getmtime(voc) - 3600     # (Demucs installed an hour before this vocals.wav)
        r1 = SC._stem_reuse(slug, voc, stamp, stand_in, 3.0)
        ok(r1[0] is False and r1[2] is True and "Demucs is installed now" in r1[1],
           f"Demucs here now, the stem marked a stand-in: separated again and transcribed again ({r1[1]})")
        ok(SC._stem_reuse(slug, voc, stamp, dict(stamp, demucs=True), 3.0) == (True, "", False), "a real separation of this podcast.*: serves again")
        ok(SC._stem_reuse(slug, voc, stamp, dict(stamp), 3.0) == (True, "", False),
           "a stamp from before the mark, its vocals.wav made after Demucs was installed: serves again (no needless separation)")
        SC._demucs_installed_at = lambda: time.time() + 60                 # (Demucs installed after this vocals.wav was made)
        r2 = SC._stem_reuse(slug, voc, stamp, dict(stamp), 3.0)
        ok(r2[0] is False and r2[2] is True and "installed after" in r2[1],
           f"a stamp from before the mark, its vocals.wav older than the Demucs install (the reported case): separated again ({r2[1]})")
        SC._demucs_installed_at = lambda: 0.0                              # (an install it cannot date: never a reason to separate)
        json.dump({"options": {"strip_music": True}}, open(SC.P(slug, "job.json"), "w"))
        r3 = SC._stem_reuse(slug, voc, stamp, dict(stamp, demucs=True), 3.0)
        ok(r3[0] is False and r3[2] is False and "strip_mix.wav" in r3[1],
           f"'remove the music' on, no strip_mix.wav, Demucs here: separated again to make it, the transcript kept ({r3[1]})")
        open(SC.P(slug, "strip_mix.wav"), "wb").write(b"\0" * 64)
        ok(SC._stem_reuse(slug, voc, stamp, dict(stamp, demucs=True), 3.0) == (True, "", False), "...with its strip_mix.wav there: serves again")
        r4 = SC._stem_reuse(slug, voc, dict(stamp, size=stamp["size"] + 1), dict(stamp, demucs=True), 3.0)
        ok(r4[0] is False and r4[2] is True and "older podcast" in r4[1], "another podcast.* (a new window / compile): separated again, as before")

        print("\n[INGEST]")
        s2 = "zz-ingest"
        os.makedirs(SC.P(s2), exist_ok=True)
        vid = SC.P(s2, "podcast.mp4")
        ff("-f", "lavfi", "-i", "color=c=black:s=64x64:r=10:d=3", "-f", "lavfi", "-i", "sine=frequency=440:duration=3", "-shortest",
           "-c:v", "mpeg4", "-c:a", "aac", vid)
        v2, seps = SC.P(s2, "vocals.wav"), []

        def fake_demucs(slug_, src_, dur_, voc_):
            seps.append(slug_)
            shutil.copy(voc, voc_)                                 # (a 3-s voice stem, as Demucs / the stand-in would write)
            return demucs_here["v"]

        def stop(what):
            raise Stop(what)
        SC._demucs, TG.before_torch = fake_demucs, stop

        def prime(mark, model="small-vocals", stem=True):
            for f in ("vocals.wav", "vocals.json", "vocals.wav.prev", "words.json", "words.json.prev", "words.base.json", "strip_mix.wav",
                      "job.json"):
                if os.path.exists(SC.P(s2, f)):
                    os.remove(SC.P(s2, f))
            if stem:
                shutil.copy(voc, v2)
                st = {"src": "podcast.mp4", "size": os.path.getsize(vid), "duration": 3.0}
                if mark is not None:
                    st["demucs"] = mark
                json.dump(st, open(SC.P(s2, "vocals.json"), "w"))
            json.dump({"model": model, "words": [{"w": "hello", "s": 0.1, "e": 0.5}]}, open(SC.P(s2, "words.json"), "w"))
            seps.clear()

        def go():
            try:
                SC.ingest_stream(s2)
                return "returned"
            except Stop:
                return "transcribing"

        def has(*fs):
            return all(os.path.exists(SC.P(s2, f)) for f in fs)

        def stamped():
            return (C.jl(SC.P(s2, "vocals.json"), {}) or {}).get("demucs")

        demucs_here["v"] = True
        SC._demucs_installed_at = lambda: os.path.getmtime(v2) - 3600
        prime(False)
        g = go()
        ok(g == "transcribing" and seps == [s2] and stamped() is True and has("words.json.prev", "vocals.wav.prev") and not has("words.json")
           and (C.jl(SC.P(s2, "words.json.prev")) or {}).get("model") == "small-vocals",
           f"Demucs installed after a stand-in: separated again, \"demucs\": true, the stand-in's transcript set aside and made again ({g}, {seps})")
        prime(None)
        SC._demucs_installed_at = lambda: time.time() + 60
        g = go()
        ok(g == "transcribing" and seps == [s2] and stamped() is True and has("words.json.prev"),
           f"the reported case - a stamp from before the mark, Demucs installed since: separated and transcribed again ({g}, {seps})")
        prime(None)
        SC._demucs_installed_at = lambda: os.path.getmtime(v2) - 3600
        g = go()
        ok(g == "returned" and seps == [] and has("words.json") and not has("words.json.prev"),
           f"a stamp from before the mark on a real separation: nothing redone, the stream transcript kept ({g}, {seps})")
        prime(True)
        json.dump({"options": {"strip_music": True}}, open(SC.P(s2, "job.json"), "w"))
        g = go()
        ok(g == "returned" and seps == [s2] and stamped() is True and has("words.json") and not has("words.json.prev"),
           f"'remove the music' on with no strip_mix.wav: separated again to make it, the transcript kept ({g}, {seps})")
        demucs_here["v"] = False
        prime(False)
        g = go()
        ok(g == "returned" and seps == [] and has("words.json"), f"still no Demucs: the stand-in and its transcript serve again ({g}, {seps})")
        prime(None, model="base", stem=False)
        g = go()
        ok(g == "transcribing" and seps == [s2] and stamped() is False and has("words.base.json"),
           f"a first ingest with no Demucs: the full mix stands in and vocals.json says so (\"demucs\": false) ({g}, {seps})")
    finally:
        importlib.util.find_spec = real_find
        SC._demucs, SC._demucs_installed_at, TG.before_torch = keep

    print("\n[EDITOR]")
    keep_v = V.LIB, V.editor_missing, V.subprocess
    calls = []
    V.LIB = os.path.join(TMP, "user_voices_not_made_yet")
    miss = [["edge-tts"], []]
    V.editor_missing = lambda: miss.pop(0) if miss else []
    V.subprocess = types.SimpleNamespace(run=lambda cmd, **k: calls.append(cmd) or types.SimpleNamespace(returncode=0))
    err = None
    try:
        V._editor_install(lambda m: None)
    except Exception as e:                                     # noqa: BLE001
        err = e
    finally:
        V.LIB, V.editor_missing, V.subprocess = keep_v
    ok(err is None and os.path.isfile(os.path.join(TMP, "user_voices_not_made_yet", ".editor_constraints.txt")) and calls
       and "edge-tts" in calls[0], f"no user_voices/ yet: the folder is made first, the pins written, pip asked ({err!r})")
    shutil.rmtree(TMP, ignore_errors=True)
    print(f"\n{'ALL OK' if not N[1] else 'FAILED'} ({N[0]} checks{'' if not N[1] else f', {N[1]} failed'})")
    return 1 if N[1] else 0


if __name__ == "__main__":
    from studio.progress import live_output
    live_output()
    sys.exit(main())
