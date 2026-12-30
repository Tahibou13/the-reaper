"""Selftest: a long silence the cloned voice leaves mid-sentence is closed (studio.voices.close_holes), real pauses stay.

    .venv\\Scripts\\python.exe tools\\voice_holes_selftest.py      -> "ALL OK (N checks)"

Made from ffmpeg tones in a temp folder: 0.5 s lead-in, speech, a 3 s hole, speech, a 1.2 s pause, speech, 0.5 s tail.
"""
import os, shutil, subprocess, sys, tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from studio import voices as V

N = [0]


def ok(cond, what):
    N[0] += 1
    print(("  ok  " if cond else "FAILED: ") + what)
    if not cond:
        sys.exit(1)


def tone(path, secs):
    subprocess.run(["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", "-f", "lavfi", "-i", f"sine=frequency=220:duration={secs}",
                    "-ar", "48000", "-ac", "1", path], check=True)


def silence(path, secs):
    subprocess.run(["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", "-f", "lavfi", "-i", f"anullsrc=r=48000:cl=mono",
                    "-t", str(secs), path], check=True)


def main():
    d = tempfile.mkdtemp(prefix="yta_holes_")
    try:
        parts = [("s", 0.5), ("t", 3.0), ("s", 3.0), ("t", 3.0), ("s", 1.2), ("t", 2.0), ("s", 0.5)]
        files = []
        for k, (kind, secs) in enumerate(parts):
            p = os.path.join(d, f"p{k}.wav"); (tone if kind == "t" else silence)(p, secs); files.append(p)
        lst = os.path.join(d, "l.txt"); open(lst, "w").write("".join(f"file '{p}'\n" for p in files))
        mp3 = os.path.join(d, "voice.mp3")
        subprocess.run(["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", lst, "-c:a", "libmp3lame",
                        "-q:a", "2", "-metadata", "comment=AI voice: test", mp3], check=True)
        d0 = V._dur(mp3)
        # words: one in the first speech, one stretched across the hole (the aligner's mistake), one after it, one after the pause
        words = [{"w": "ships", "s": 0.6, "e": 3.4}, {"w": "the", "s": 3.45, "e": 6.4}, {"w": "old", "s": 6.6, "e": 9.4},
                 {"w": "locks", "s": 10.8, "e": 12.6}]
        nw, na, cuts = V.close_holes(mp3, words, list(words), log=lambda m: None)
        d1 = V._dur(mp3)
        ok(len(cuts) == 1 and 3.5 <= cuts[0][0] <= 3.9 and 6.1 <= cuts[0][1] <= 6.5,
           f"the 3 s hole is the only cut, half a second of it kept: {cuts}")
        ok(abs((d0 - d1) - (cuts[0][1] - cuts[0][0])) < 0.15, f"the voice is shorter by exactly the cut ({d0:.2f} -> {d1:.2f} s)")
        L = cuts[0][1] - cuts[0][0]
        ok(nw[0] == words[0] and abs(nw[2]["s"] - (6.6 - L)) < 0.01 and abs(nw[3]["e"] - (12.6 - L)) < 0.01,
           "words before the hole keep their times, words after it move back by the cut")
        ok(nw[1]["e"] <= nw[2]["s"] + 1e-6 and all(w["e"] > w["s"] for w in nw), "the word stretched across the hole ends at the join; times stay in order")
        ok(na == nw, "the transcript's words move the same way")
        _w, _a, again = V.close_holes(mp3, nw, None, log=lambda m: None)
        ok(again == [], "a 1.2 s pause, the lead-in and the tail are not holes (a second pass cuts nothing)")
        tags = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format_tags=comment", "-of", "default=nw=1", mp3],
                              capture_output=True, text=True).stdout
        ok("AI voice: test" in tags, "the AI-voice tag is kept")
        clean = os.path.join(d, "clean.mp3")
        tone(clean.replace(".mp3", ".wav"), 5.0)
        shutil.copy(clean.replace(".mp3", ".wav"), clean.replace(".mp3", "2.wav"))
        w2 = [{"w": "a", "s": 0.1, "e": 4.9}]
        r2 = V.close_holes(clean.replace(".mp3", "2.wav"), w2, None, log=lambda m: None)
        ok(r2[2] == [] and r2[0] is w2, "a voice-over with no hole is left untouched (same words object back)")
    finally:
        shutil.rmtree(d, ignore_errors=True)
    print(f"ALL OK ({N[0]} checks)")


if __name__ == "__main__":
    main()
