"""Selftest: the voice check counts real word errors, not number formats, and catches a code said wrong (studio.voices.wer,
_heard, _code_miss).

    .venv\\Scripts\\python.exe tools\\voice_wer_selftest.py      -> "ALL OK (N checks)"

Test 3 (2026-11-01): the cloned voice-over scored WER 11 % because the transcript writes numbers its own way ($8.8 million, 25%,
1.5) while the voice is given them spelled out - and that noise hid the two real errors, one of them "D-D-D" said for "D-D-G"
(one wrong letter in a long part is far under the 25 % limit). Now the transcript is spelled the same way before the count, and a
code heard as another code of the same length flags the part ("heard DDD for DDG"), so it is made again. Pure text: no audio.
"""
import os, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from studio import voices as V

N = [0]


def ok(cond, what):
    N[0] += 1
    print(("  ok  " if cond else "FAILED: ") + what)
    if not cond:
        sys.exit(1)


def given(script):
    """the words the voice is given for a script line (as _synth: clean_text, then speakable)"""
    return V.speakable(V.clean_text(script, "en"), "en")[0].split()


def main():
    print("1. number formats are no word errors")
    for script, heard in (("It cost $8.8 million to refit.", "It cost $8.8 million to refit."),
                          ("About 25% of the 1,500 sailors stayed.", "About 25% of the 1,500 sailors stayed."),
                          ("She made 1.5 knots.", "She made 1.5 knots."),
                          ("In 1953 she was laid up.", "In 1953 she was laid up."),
                          ("It cost $8.8 million to refit.", "It cost eight point eight million dollars to refit."),
                          ("The 2nd turret fired 9 shells.", "The second turret fired nine shells.")):
        e = V.wer(given(script), heard.split())
        ok(e == 0.0, f"{script!r} heard as {heard!r} -> WER {e:.2f}")
    old = V._wer_tokens(given("She made 1.5 knots.")) != V._wer_tokens("She made 1.5 knots.".split())
    ok(old, "(before: '1.5' in the transcript became 'fifteen' - a word error on every decimal)")
    print("2. real word errors still count")
    ok(abs(V.wer("the ship sank fast".split(), "the ship sank slowly".split()) - 0.25) < 1e-9, "one wrong word in four = 25 %")
    ok(V.wer(given("It cost $8.8 million."), "It cost $8 million.".split()) > 0, "'$8 million' for '$8.8 million' is an error")
    ok(V.wer(given("Three ships."), []) == 1.0 and V.wer([], []) == 0.0, "nothing heard = everything missed; nothing to say = 0")
    print("3. a code said wrong flags the part")
    line = "The D-D-G hull number was painted over in nineteen ninety two and the crew never saw it again after the refit."
    e = V.wer(given(line), line.replace("D-D-G", "D-D-D").split())
    ok(0 < e < 0.25, f"one wrong letter in a long part stays under the 25 % limit (WER {e:.3f}) - why test 3 missed it")
    ok(V._code_miss(given(line), line.replace("D-D-G", "D-D-D").split()) == "heard DDD for DDG", "...so the code check flags it")
    for heard, what in (("D-D-G", "as written"), ("DDG", "without hyphens"), ("D.D.G.", "with dots"), ("D D G", "letter by letter")):
        ok(V._code_miss(given(line), line.replace("D-D-G", heard).split()) == "", f"the code heard right {what}: no flag")
    ok(V._code_miss(given("USS Iowa sailed."), "U.S.S. Iowa sailed.".split()) == "", "USS heard as U.S.S.: no flag")
    ok(V._code_miss(given("This was THE turning point."), "This was the turning point.".split()) == "", "a word in capitals for emphasis: no flag")
    ok(V._code_miss(given("NATO met."), "Nato met.".split()) == "", "an acronym written in lower case: no flag")
    ok(V._code_miss(given("No code here at all."), "No code here at all.".split()) == "", "no code in the part: nothing to check")
    src = open(os.path.join(ROOT, "studio", "voices.py"), encoding="utf-8").read()
    ok('("words", e > 0.25 or bool(code))' in src and 'f" ({best[c[\'i\']][\'code\']})"' in src,
       "a code miss counts as a words flag (the part is made again) and the note names it")
    print("4. other languages: the transcript as it is")
    ok(V._heard(["vingt", "20%"], "fr") == ["vingt", "20%"], "French: no English spelling of the transcript")
    print(f"ALL OK ({N[0]} checks)")


if __name__ == "__main__":
    main()
