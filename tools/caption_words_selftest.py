# The Reaper (Auto B-Roll Studio) - (c) 2026 Papa Tahibou TALL. Proprietary software; see LICENSE.
"""Subtitle lines a style chooses: the plan key "caption_words" (studio/hf_build.py caption_words + caption_groups, 2026-12-01).
A member's bug report mx4dhlyn: "please let a style choose longer subtitle lines that follow the sentence (e.g. a 10-word sentence
split 5 + 5, the period ending the second part) instead of the fixed 4 words per caption slide" - the 4 was written into the caption
loop, and a member cannot edit studio/hf_build.py (a local edit stops their automatic updates). A style sets the key in its STYLE
"plan" (plan_gemini.finish copies it into plan.json, render parts keep it):
  missing / null / 4  = the usual line (up to 4 words, cut early at . ? !) - the page byte for byte as before, no new CSS
  2 .. 12 ("6" too)   = up to that many words a line, cut early at a sentence end
  "sentence"          = the line follows the sentence: up to 8 words = one line, a longer one ceil(n / 8) near-even lines, cut at a
                        comma / semicolon / colon / dash within 2 words of the even point, the period ending the last; a pause of
                        0.8 s+ is a cut too; never a 1-word line unless the sentence is one word
  anything else       = one WARNING line and the usual line
A line over 4 words wraps inside the frame (hf_build.CAP_WRAP, only on such pages), and captions.srt of the Premiere / CapCut / Fast
export (studio/premiere.py captions(plan=)) cuts the same lines. The 2026-12-01 review's fixes: the lines are cut once for the whole
voice-over and a render part shows them whole - a line across a join on both sides (hf_build.part_caption_lines, studio/slice.py);
a card cuts a keyed line by its words, never a flash (hf_build.caption_spans); a line over a graphic shot at all is lifted above
it; every keyed page sets a line too big for the frame smaller (hf_build.CAP_FIT); a comma near the middle of a 14-16-word
sentence is its cut (the lines beside it up to 10 words).
   python tools/caption_words_selftest.py          (no network; builds small pages from still pictures in a temp folder, never in
                                                    projects/; node, when it is on the PC, runs every page's timeline script)
   python tools/caption_words_selftest.py --look   (+ real frames: HyperFrames snapshots of a 10-word line, a 17-word sentence and
                                                    12-word lines at 1920x1080, and long words under a THEME's 110 px and a THEME
                                                    anchored at its top (with the fit script, and a control without it), each
                                                    caption's box measured against the frame - saved in projects/_caption_words_proof/)"""
import contextlib, copy, io, json, os, random, re, shutil, stat, struct, subprocess, sys, tempfile, wave

sys.dont_write_bytecode = True                                      # (loading the styles must not write into user_styles/)
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
with contextlib.redirect_stdout(io.StringIO()):
    from studio import hf_build as HB, motion as M, premiere as PR  # noqa: E402

N = {"ok": 0, "bad": 0}
LOOK = "--look" in sys.argv[1:]


def ok(cond, what):
    N["ok" if cond else "bad"] += 1
    print(("  ok   " if cond else "  FAIL ") + what, flush=True)


def _rm(p):
    def force(fn, path, *_):                                        # read-only files on Windows
        try:
            os.chmod(path, stat.S_IWRITE)
            fn(path)
        except OSError:
            pass
    shutil.rmtree(p, **({"onexc": force} if sys.version_info >= (3, 12) else {"onerror": force}))


def words(text, gap=0.06, pauses=None, t0=0.3, d=0.30):
    """text -> words.json words: each word d s long, gap s apart; pauses = {index of the word BEFORE a silence: its seconds}"""
    out, t = [], t0
    for i, w in enumerate(text.split()):
        out.append({"w": w, "s": round(t, 3), "e": round(t + d, 3)})
        t += d + (pauses or {}).get(i, gap)
    return out


def lens(gs):
    return [len(g) for g in gs]


def txt(g):
    return " ".join(x["w"] for x in g)


def src(*p):
    return open(os.path.join(ROOT, *p), encoding="utf-8").read()


def today(ws):
    """the caption loop's own cut before 2026-12-01 (studio/hf_build.py, word for word): the reference for the usual line"""
    out, gi = [], 0
    while gi < len(ws):
        grp = ws[gi:gi + 4]
        for q, x in enumerate(grp):
            if x["w"].endswith((".", "?", "!")) and q < len(grp) - 1:
                grp = grp[:q + 1]; break
        gi += len(grp)
        out.append(grp)
    return out


CW = getattr(HB, "caption_words", None)
CG = getattr(HB, "caption_groups", None)
MISSING = object()


def check(v, say=print):
    """caption_words({"caption_words": v}) -> (its answer, the lines it printed)"""
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        r = CW({} if v is MISSING else {"caption_words": v}, say=say)
    return r, [x for x in buf.getvalue().splitlines() if x.strip()]


# ------------------------------------------------------------------------------------------------------------------ 1. the key
print("1. the plan key (caption_words)")
ok(CW is not None and CG is not None, "hf_build has caption_words() and caption_groups()")
if not (CW and CG):
    print(f"\n{N['ok']} ok, {N['bad']} FAILED")
    sys.exit(1)
for v in (MISSING, None, 4, "4", 4.0, " 4 "):
    r, out = check(v)
    ok(r is None and not out, f"{'no key' if v is MISSING else repr(v)}: the usual 4-word line (None), nothing printed")
for v, want in ((2, 2), (3, 3), (5, 5), (6, 6), (12, 12), ("6", 6), (" 8 ", 8), (10.0, 10), ("12", 12)):
    r, out = check(v)
    ok(r == want and type(r) is int and not out, f"{v!r}: up to {want} words a line")
for v in ("sentence", " Sentence ", "SENTENCES"):
    r, out = check(v)
    ok(r == "sentence" and not out, f"{v!r}: the line follows the sentence")
for v in ("long", "", "six", 0, 1, 13, -4, 6.5, "nan", "NaN", "inf", float("nan"), float("inf"), True, False, [6], {"n": 6}):
    r, out = check(v)
    ok(r is None and len(out) == 1 and out[0].startswith('[hf_build] WARNING plan "caption_words"') and "the usual 4 words" in out[0],
       f"{v!r}: the usual line + ONE WARNING line" + (f" ({out[0]})" if out and v == "long" else ""))
r, out = check("long", say=None)
ok(r is None and not out, "say=None (the exports): a wrong value is the usual line, nothing printed (the page's build said it)")
ok(CW(None) is None and CW([]) is None, "no plan at all: the usual line")
ok(all(HB.caption_wraps(h) for h in ("sentence", 5, 8, 12)) and not any(HB.caption_wraps(h) for h in (None, 2, 3, 4, True)),
   "the wrap rule is for lines over 4 words only (a number over 4, or \"sentence\")")

# ------------------------------------------------------------------------------------------------------------------ 2. the lines
print("2. the lines (caption_groups)")
g = CG(words("one two three four five six seven eight nine ten."), "sentence")
ok(lens(g) == [5, 5] and g[1][-1]["w"] == "ten." and not g[0][-1]["w"].endswith("."),
   f"a 10-word sentence: 5 + 5, its period ends the second part ({' | '.join(map(txt, g))})")
g = CG(words("one two three four five six seven eight nine."), "sentence")
ok(lens(g) == [5, 4], f"9 words: 5 + 4 ({lens(g)})")
g = CG(words("a b c d e f g h i j k l m n o p q."), "sentence")
ok(lens(g) == [6, 6, 5], f"17 words: 6 + 6 + 5 ({lens(g)})")
for n_, want in ((8, [8]), (16, [8, 8]), (24, [8, 8, 8])):
    g = CG(words(" ".join(f"w{i}" for i in range(n_)) + "."), "sentence")
    ok(lens(g) == want, f"{n_} words: {want} (up to 8 words = one line)")
for n_ in (25, 33, 61, 100):
    g = CG(words(" ".join(f"w{i}" for i in range(n_)) + "."), "sentence")
    ok(len(g) == -(-n_ // 8) and sum(lens(g)) == n_ and max(lens(g)) <= 8 and max(lens(g)) - min(lens(g)) <= 2,
       f"{n_} words: ceil(n / 8) = {len(g)} near-even lines {lens(g)}")
for text, want, end in (("After a long silence, the old captain finally stood up.", [4, 6], "silence,"),
                        ("The tower stood for sixteen centuries; then an earthquake hit.", [6, 4], "centuries;"),
                        ("He said one thing to the crowd: we sail at dawn.", [7, 4], "crowd:"),
                        ("It weighed three million tons - more than anything afloat.", [6, 4], "-"),
                        ('He turned to the crew and said "stay," then walked out into the cold.', [8, 6], '"stay,"'),
                        ("One two three, four five, six seven eight nine ten.", [5, 5], "five,")):
    g = CG(words(text), "sentence")
    ok(lens(g) == want and g[0][-1]["w"] == end, f"a cut after {end!r} near the even point wins: {' | '.join(map(txt, g))}")
g = CG(words("One two three four five six seven eight nine, ten eleven twelve."), "sentence")
ok(lens(g) == [6, 6], f"a comma 3 words off the even point is too far: the even cut ({' | '.join(map(txt, g))})")
for n_, comma, want in ((16, 9, [9, 7]), (16, 6, [6, 10]), (16, 10, [10, 6]), (16, 7, [7, 9]), (16, 5, [8, 8]), (15, 6, [6, 9]),
                        (15, 9, [9, 6]), (14, 5, [5, 9]), (14, 9, [9, 5]), (24, 10, [10, 7, 7])):
    g = CG(words(" ".join(f"w{i}," if i == comma else f"w{i}" for i in range(1, n_ + 1)) + "."), "sentence")
    ok(lens(g) == want, f"{n_} words, a comma after the {comma}th: {want} - " +
       ("3 words off the even point: the even cut" if want[0] != comma else
        f"the lines beside the comma may run to 10 words ({' | '.join(map(txt, g))})"))
g = CG(words("The tower stood for sixteen long centuries, and then one night an earthquake brought it down."), "sentence")
ok(lens(g) == [7, 9] and g[0][-1]["w"] == "centuries,",
   f"a 16-word narration sentence breaks at its comma, never 8 + 8 with 'and' left after it ({' | '.join(map(txt, g))})")
S11 = "He walked to the window and looked out at the harbour."
g0_, g1_ = CG(words(S11), "sentence"), CG(words(S11, pauses={4: 1.0}), "sentence")
ok(lens(g0_) == [6, 5] and lens(g1_) == [5, 6] and g1_[0][-1]["w"] == "window",
   f"a 1.0 s pause inside a sentence is a cut: {' | '.join(map(txt, g1_))} (without it {lens(g0_)})")
ok(lens(CG(words(S11, pauses={4: 0.7}), "sentence")) == [6, 5] and lens(CG(words(S11, pauses={4: 0.8}), "sentence")) == [5, 6],
   "a pause of 0.7 s is none; 0.8 s is one")
ok(lens(CG(words("The tower fell into the sea.", pauses={2: 1.2}), "sentence")) == [3, 3],
   "a pause cuts a short sentence too (3 + 3)")
ok(lens(CG(words("So the end came quickly.", pauses={0: 1.5}), "sentence")) == [5]
   and lens(CG(words("The end came very quickly.", pauses={3: 1.5}), "sentence")) == [5],
   "a pause after the first word or before the last is no cut: never a 1-word line")
g = CG(words("Wow. Then the tower fell."), "sentence")
ok(lens(g) == [1, 4] and lens(CG(words("Wow."), "sentence")) == [1], "a 1-word sentence is its own line (the only 1-word line)")
for how in (None, 6, "sentence"):
    ok(CG([], how) == [] and CG(None, how) == [] and lens(CG(words("Hello"), how)) == [1], f"{how!r}: no words = no line; one word = one line")
g = CG(words("Mr. Smith met Dr. Jones in the U.S. and J. R. Hartley said hi."), "sentence")
ok(lens(g) == [7, 7], f"Mr. / Dr. / U.S. / J. / R. end no sentence: one 14-word sentence, 7 + 7 ({' | '.join(map(txt, g))})")
END = HB._cap_end
ok(not any(END(w) for w in ("Mr.", "mrs.", "Ms.", "Dr.", "St.", "Prof.", "vs.", "etc.", "e.g.", "i.e.", "U.S.", "U.K.", "a.m.", "J.",
                            "(Dr.", '"Mr.', "3.5", "$1.5", "U.S", "word,", "Then")),
   "abbreviations, initials, decimals and words without . ? ! end no sentence")
ok(all(END(w) for w in ("years.", "hit.", "Why?", "Wow!", "over...", "over…", 'dawn."', "answered.)", '"Why?"', "really?!",
                        "it.'", "dawn.”", "1,600.")),
   "a . ? ! or an ellipsis ends a sentence - also before a closing quote or bracket")
ok(not END("3.", "5") and not END("$1.", "5") and END("1998.", "Then") and END("Mr", None) is False,
   "a number cut at its decimal point (\"3.\" + \"5\") is no sentence end; a year before the next sentence is")
g = CG(words('"Why?" she asked. (Nobody answered.) It was over...'), "sentence")
ok(lens(g) == [1, 2, 2, 3], f"closing quotes and brackets: {' | '.join(map(txt, g))}")
g = CG(words("one two three four five six seven eight nine ten."), 6)
ok(lens(g) == [6, 4], f"6 words a line: 10 words = 6 + 4 ({' | '.join(map(txt, g))})")
g = CG(words("Mr. Smith met Dr. Jones. Then he left the old town at night."), 6)
ok(lens(g) == [5, 6, 2] and g[0][-1]["w"] == "Jones.", f"6 words a line, cut early at a sentence end - not at Mr. / Dr. ({' | '.join(map(txt, g))})")
ok(lens(CG(words("one two three four five."), 2)) == [2, 2, 1] and lens(CG(words(" ".join(f"w{i}" for i in range(13)) + "."), 12)) == [12, 1],
   "2 and 12 words a line")
MRS = words("Mr. Smith met Dr. Jones. Then he left.")
ok(lens(CG(MRS, None)) == [1, 3, 1, 3] and CG(MRS, None) == today(MRS),
   "no key: the usual line keeps its plain test (\"Mr.\" and \"Dr.\" end a line, as always)")
plan6 = {"caption_words": "6"}
buf = io.StringIO()
before = copy.deepcopy(MRS)
with contextlib.redirect_stdout(buf):
    a_, b_ = CG(MRS, plan6), CG(MRS, {"caption_words": "long"})
ok(a_ == CG(MRS, 6) and b_ == today(MRS) and not buf.getvalue() and MRS == before,
   "caption_groups(words, plan) = its checked value, prints nothing, leaves the words as they were")
rng = random.Random(1201)
VOC = ["the", "tower", "sea", "Mr.", "Dr.", "U.S.", "J.", "3.5", "3.", "5", "years.", "hit!", "why?", "over...", '"no."', "(yes.)",
       "word,", "this;", "that:", "-", "and", "1998.", "etc.", "fell", "a", "Then", "end…", "e.g.", "harbour"]
VOC_LONG = ["the", "tower", "sea", "and", "fell", "a", "Then", "harbour", "slowly", "into", "of", "stone", "word,", "this;", "-",
            "years.", "Mr.", "3.5"]                                 # (few sentence ends: long sentences, commas near their middle)
bad, n_cases = [], 0
for case in range(800):
    ws = []
    t = rng.uniform(0, 2)
    voc = VOC if case % 2 == 0 else VOC_LONG
    for i in range(rng.randint(0, 70)):
        d = rng.uniform(0.1, 0.6)
        ws.append({"w": rng.choice(voc), "s": round(t, 3), "e": round(t + d, 3)})
        t += d + rng.choice((0.02, 0.05, 0.1, 0.3, 0.79, 0.81, 1.4) if voc is VOC else (0.02, 0.05, 0.06, 0.08, 0.1, 0.3, 0.81))
    n_cases += 1
    if CG(ws, None) != today(ws):
        bad.append(("usual", case))
    for how in ("sentence", 2, 3, 5, 6, 8, 10, 12):
        gs = CG(ws, how)
        flat = [x for gg in gs for x in gg]
        if len(flat) != len(ws) or any(a is not b for a, b in zip(flat, ws)) or any(not gg for gg in gs):
            bad.append((how, case, "not every word once, in order")); continue
        most = 8 if how == "sentence" else how
        for k_, gg in enumerate(gs):                               # "sentence": over 8 words only beside a cut after a , ; : or dash
            soft_by = how == "sentence" and (HB._cap_soft(gg[-1]["w"]) or (k_ and HB._cap_soft(gs[k_ - 1][-1]["w"])))
            if len(gg) > (most + HB.CAP_NEAR if soft_by else most):
                bad.append((how, case, "too long")); break
        for gg in gs:                                              # a sentence end is always the last word of its line
            for q in range(len(gg) - 1):
                if END(gg[q]["w"], gg[q + 1]["w"]):
                    bad.append((how, case, "a line goes on past a sentence end"))
        if how == "sentence":
            ends = {id(x) for k, x in enumerate(ws) if END(x["w"], ws[k + 1]["w"] if k + 1 < len(ws) else None) or k + 1 == len(ws)}
            starts = {id(ws[0])} | {id(ws[k + 1]) for k, x in enumerate(ws[:-1]) if id(x) in ends} if ws else set()
            if any(len(gg) == 1 and not (id(gg[0]) in starts and id(gg[0]) in ends) for gg in gs):
                bad.append((how, case, "a 1-word line in a longer sentence"))
ok(not bad, f"{n_cases} random transcripts x 9 ways: the usual line = the loop as it was, word for word; every word once and in "
            f"order; no line over its length (\"sentence\": 8, 10 beside a comma cut); a sentence end always ends its line; no "
            f"1-word line in a longer sentence" + (f" - {bad[:4]}" if bad else ""))
n_long = 0
rng2 = random.Random(1202)
for case in range(300):                                             # the longer lines really happen in those transcripts
    ws = [{"w": rng2.choice(VOC_LONG), "s": i * 0.36, "e": i * 0.36 + 0.3} for i in range(rng2.randint(9, 40))]
    n_long += any(len(gg) > 8 for gg in CG(ws, "sentence"))
ok(n_long > 0, f"  (lines of 9-10 words beside a comma came up in {n_long} of 300 long random sentences - the rule above was tried)")

# ------------------------------------------------------------------------------------------------------ 2b. the lines on screen
print("2b. the lines on screen (caption_spans: cards, graphic shots, render parts)")
CS = getattr(HB, "caption_spans", None)
PCL = getattr(HB, "part_caption_lines", None)
ok(CS is not None and PCL is not None, "hf_build has caption_spans() and part_caption_lines()")


def today_spans(groups, hide, over_at):
    """the caption loop's own timing before 2026-12-01 (studio/hf_build.py, word for word): the reference for the usual line"""
    out = []
    for gk, grp in enumerate(groups):
        g0 = grp[0]["s"]; g1 = max(grp[-1]["e"], grp[-1]["s"] + 0.25)
        if gk + 1 < len(groups):
            g1 = min(g1, groups[gk + 1][0]["s"] - 0.03)
        g1 = max(g1, g0 + 0.2)
        if any(a <= g0 < b for a, b in hide):
            continue
        out.append((grp, g0, g1, any(a <= g0 < b for a, b in over_at), True))
    return out


def shown(spans, w):
    """is word w on screen while it is said: a line holding it, from its start"""
    return any(g0 - 1e-6 <= max(w["s"], 0.0) < g1 and any(x is w for x in g) for g, g0, g1, _, _ in spans)


SP_TXT = ("The ancient lighthouse guided sailors into Alexandria for sixteen centuries. Then a powerful earthquake shook the coast "
          "and the great tower slowly collapsed into the harbour below while the frightened sailors watched it fall. Mr. Smith found "
          "it.")
SPW = words(SP_TXT)
if CS and PCL:
    rng3, bad_old, bad_new = random.Random(1203), [], []
    for case in range(300):
        ws = []
        t = rng3.uniform(0, 1)
        for i in range(rng3.randint(1, 60)):
            d = rng3.uniform(0.15, 0.5)
            ws.append({"w": rng3.choice(VOC), "s": round(t, 3), "e": round(t + d, 3)})
            t += d + rng3.choice((0.02, 0.06, 0.1, 0.3, 0.9))
        hide, over_at, a = [], [], rng3.uniform(0, 3)
        while a < t:
            b = a + rng3.choice((0.1, 0.24, 0.8, 2.0, 3.0))
            (hide if rng3.random() < 0.6 else over_at).append((round(a, 2), round(b, 2)))
            a = b + rng3.uniform(0.5, 6)
        for how in (None, "sentence", 6, 12):
            gs = CG(ws, how)
            if how is None:
                if CS(gs, hide, over_at, None, None) != today_spans(gs, hide, over_at):
                    bad_old.append(case)
                continue
            line_of = {id(x): len(gg) for gg in gs for x in gg}
            for g, g0, g1, lift, ent in CS(gs, hide, over_at, None, how):
                nat = max(g[-1]["e"], g[-1]["s"] + 0.25)
                why = ("a word said over a card" if any(a_ <= x["s"] < b_ for x in g for a_, b_ in hide) else
                       "on screen over a card" if any(a_ < g1 - 1e-6 and g0 < b_ - 1e-6 for a_, b_ in hide) else
                       "a 1-word piece of a longer line" if len(g) == 1 and line_of[id(g[0])] > 1 else
                       "a flash before a card" if any(abs(g1 - (a_ - 0.03)) < 1e-6 and a_ < nat for a_, b_ in hide)
                       and g1 - g0 < HB.CAP_MIN_CUT - 1e-6 else
                       "not lifted over a graphic shot" if lift != any(a_ < g1 and g0 < b_ for a_, b_ in over_at) else None)
                if why:
                    bad_new.append((how, case, why, txt(g)[:40]))
    ok(not bad_old, "no key: the lines on screen = the caption loop's timing as it was, line for line (300 random transcripts with "
                    "cards and graphic shots)" + (f" - {bad_old[:4]}" if bad_old else ""))
    ok(not bad_new, "a key: no word said over a card has a subtitle, no line is on screen over a card, no 1-word piece of a longer "
                    "line, nothing a card cuts to under 0.5 s, a line over a graphic shot at all is lifted" +
                    (f" - {bad_new[:4]}" if bad_new else ""))
    # the reviewers' cases (0.36 s a word; the 12-word line "a powerful earthquake ... slowly" runs 4.26 - 8.22 s)
    for how in (12, 10, 8, "sentence"):
        gs = CG(SPW, how)
        sp = CS(gs, [(4.0, 4.24)], [], None, how)
        after = [w for w in SPW if 4.24 <= w["s"] < 8.3]
        ok(all(shown(sp, w) for w in after) and not any(g0 < 4.24 and g1 > 4.0 for _, g0, g1, _, _ in sp),
           f"caption_words {how!r}, a 0.24 s card at 4.00 s inside a long line: every word said after it has its subtitle "
           f"({', '.join(sorted({txt(g)[:30] for g, g0, *_ in sp if 4.2 < g0 < 4.4}))})")
    for how in (12, 10, "sentence"):
        gs = CG(SPW, how)
        sp = CS(gs, [(2.08, 2.80)], [], None, how)                 # a card over "into Alexandria" - the line started before it
        miss = [w["w"] for w in SPW if 2.80 <= w["s"] < 3.9 and not shown(sp, w)]
        ok(not miss and not any(2.08 <= g0 < 2.80 for _, g0, *_ in sp),
           f"caption_words {how!r}, a card over the middle of a line: the words after it are a line of their own from the first of "
           f"them ({', '.join(txt(g) for g, g0, *_ in sp if 2.8 <= g0 < 3.0)})")
    gs = CG(SPW, "sentence")
    sp = CS(gs, [(2.0, 3.0)], [], None, "sentence")                # a card from the first words of a line to past them
    ok(shown(sp, SPW[8]) and shown(sp, SPW[9]) and not any(2.0 <= g0 < 3.0 for _, g0, *_ in sp),
       "a line that starts on a card and runs past it: the words said after the card are on screen from the first of them")
    for how in ("sentence", 8, 12):
        gs = CG(SPW, how)
        sp = CS(gs, [(4.0, 7.0)], [], None, how)                   # "Then" (3.90 s) alone before a 3-second card
        near = [(round(g0, 2), round(g1 - g0, 2), txt(g)) for g, g0, g1, _, _ in sp if 3.0 < g1 <= 4.0]
        ok(all(d_ >= HB.CAP_MIN_CUT - 1e-6 for _, d_, _ in near) and not any(t_ == "Then" for *_, t_ in near)
           and all(shown(sp, w) for w in SPW if 7.0 <= w["s"] < 9.5),
           f"caption_words {how!r}, a card at 4.0 - 7.0 s: no 8-word flash of 0.2 s before it ('Then' alone is left out), the "
           f"words after it have their subtitles")
    plain = CS(CG(SPW, None), [(4.0, 7.0)], [], None, None)
    ok(any(txt(g) == "Then a powerful earthquake" and abs(g1 - g0 - 1.38) < 1e-6 for g, g0, g1, _, _ in plain),
       "  with no key the 4-word line before the card keeps its timing (on over the card, as always)")
    WSO = words("The mine kept growing for decades. Then one night the whole north wall slid into the pit below. Nobody was hurt.",
                d=0.34, gap=0.06)
    ga = (WSO[8]["s"] - 0.02, WSO[16]["s"] - 0.02)                 # a graphic shot from "the" (2nd word of the 2nd sentence)
    sp = CS(CG(WSO, "sentence"), [], [ga], None, "sentence")
    into = [(txt(g), lift) for g, g0, g1, lift, _ in sp if g0 < ga[0] < g1]
    ok(into and all(lift for _, lift in into),
       f"captions_on_cards: a line that starts before a graphic shot and runs into it is lifted above it too ({into[0][0] if into else '?'})")
    old_into = [lift for g, g0, g1, lift, _ in CS(CG(WSO, None), [], [ga], None, None) if g0 < ga[0] < g1]
    ok(old_into == [False], "  no key: only a line that starts over it, as always")
    # a render part (part_caption_lines): the whole video's lines, each one on screen in the part whole, on the part's clock
    gs = CG(SPW, "sentence")
    cut = SPW[13]["s"] - 0.02                                      # a join on "earthquake": mid-sentence
    p1, p2 = PCL(SPW, {"caption_words": "sentence"}, 0.0, cut), PCL(SPW, {"caption_words": "sentence"}, cut, 30.0)
    j = [k for k, g in enumerate(gs) if g[0]["s"] < cut < max(g[-1]["e"], g[-1]["s"] + 0.25)]
    ok(p1 and p2 and p1["how"] == "sentence" and len(j) == 1 and [txt(g) for g in p1["lines"]] == [txt(g) for g in gs[:j[0] + 1]]
       and [txt(g) for g in p2["lines"]] == [txt(g) for g in gs[j[0]:]]
       and p2["lines"][0][0]["s"] == round(gs[j[0]][0]["s"] - cut, 2) < 0 and p1["lines"][-1][-1]["s"] > cut,
       f"part_caption_lines: the line across the join ({txt(gs[j[0]]) if j else '?'}) is in both parts whole, on each part's clock")
    ok(PCL(SPW, {}, 0.0, cut) is None and PCL(SPW, {"caption_words": 4}, 0.0, cut) is None and PCL([], {"caption_words": 6}, 0, 9) is None,
       "  no key (or 4): no lines - the part cuts its own words as always")
    lines2 = [[dict(x) for x in g] for g in p2["lines"]]
    sp = CS(lines2, [], [], 30.0 - cut, "sentence")
    first = sp[0] if sp else None
    ok(first and first[1] == 0.0 and first[4] is False and txt(first[0]) == txt(gs[j[0]]),
       "  the part after the join shows that line from its first frame, with no entrance (it is on screen already)")
    lines1 = [[dict(x) for x in g] for g in p1["lines"]]
    last = CS(lines1, [], [], cut, "sentence")[-1]
    ok(abs(last[2] - cut) < 1e-9 and txt(last[0]) == txt(gs[j[0]]), "  the part before shows it to its last frame")

# ------------------------------------------------------------------------------------------------------------------ 3. pages
print("3. pages built with it (hf_build in a temp folder)")
ACC = "#C9A227"
W12 = [("The", .30, .45), ("Lighthouse", .45, 1.0), ("of", 1.0, 1.1), ("Alexandria", 1.1, 1.8), ("stood", 1.9, 2.2),
       ("for", 2.2, 2.35), ("1,600", 2.35, 2.9), ("years.", 2.9, 3.4), ("Then", 3.7, 3.9), ("an", 3.9, 4.0),
       ("earthquake", 4.0, 4.6), ("hit.", 4.6, 5.0)]
PINNED = ['<div id="cp1" class="clip cap" data-start="0.300" data-duration="1.500" data-track-index="7"><span class="w">THE</span>'
          '<span class="w">LIGHTHOUSE</span><span class="w">OF</span><span class="w">ALEXANDRIA</span></div>',
          '<div id="cp2" class="clip cap" data-start="1.900" data-duration="1.500" data-track-index="7"><span class="w">STOOD</span>'
          '<span class="w">FOR</span><span class="w">1,600</span><span class="w">YEARS.</span></div>',
          '<div id="cp3" class="clip cap" data-start="3.700" data-duration="1.300" data-track-index="7"><span class="w">THEN</span>'
          '<span class="w">AN</span><span class="w">EARTHQUAKE</span><span class="w">HIT.</span></div>']
PINNED_JS = ['tl.from("#cp1",{y:24,opacity:0,duration:0.14,ease:"power2.out"},0.300);',
             'tl.to("#cp1 .w:nth-child(1)",{color:"#C9A227",scale:1.14,duration:0.1,ease:"back.out(3)"},0.300);',
             'tl.to("#cp1 .w:nth-child(1)",{color:"#ffffff",scale:1,duration:0.1},0.420);']
PAGE_TXT = ("The ancient lighthouse guided sailors into Alexandria for sixteen centuries. Then a powerful earthquake shook the coast, "
            "and the great tower slowly collapsed into the harbour below. Mr. Smith found it.")
PW = words(PAGE_TXT)                                                # 31 words: a 10-word sentence, a 17-word one, a 4-word one
PDUR = round(PW[-1]["e"] + 0.5, 3)
BASE = {"subject": "", "da": {"accent": ACC, "background": "#0A0A0A", "text": "#FFFFFF"}, "captions": True, "motion": False,
        "cuts_only": True, "wipes": 0, "glitch": False, "burn_style": "leak", "burns": 0, "icons": False, "money_rain": False,
        "shots": [{"id": 1, "start": 0.0, "kind": "image", "overlays": [], "movement": "zoom_in"},
                  {"id": 2, "start": 3.87, "kind": "image", "overlays": [], "movement": "zoom_in"}]}
CARD = [{"id": 1, "start": 0.0, "kind": "image", "overlays": [], "movement": "zoom_in"},
        {"id": 2, "start": 5.0, "kind": "card", "overlays": [], "card": {"type": "statement", "text": "A CARD"}},
        {"id": 3, "start": 7.0, "kind": "image", "overlays": [], "movement": "zoom_in"}]
TH = {"motion": True, "theme": "_cw_theme"}                         # a reaped style's THEME restyles .cap (font, size, shadow)


def two(at):
    """two picture shots, the 2nd from `at` s: slice_project(slug, 2) puts the join there"""
    return [{"id": 1, "start": 0.0, "kind": "image", "overlays": [], "movement": "zoom_in"},
            {"id": 2, "start": round(at, 3), "kind": "image", "overlays": [], "movement": "zoom_in"}]


SLICED = {"_cw_parts": "a sentence start (\"Then\")", "_cw_mid": "mid-sentence (\"earthquake\")",
          "_cw_last": "one word before its sentence ends (\"below.\")", "_cw_plain": "mid-sentence, no key"}
CASES = {"p12_old": ({}, W12, 5.6), "p_old": ({}, PW, PDUR), "p_four": ({"caption_words": 4}, PW, PDUR),
         "p_null": ({"caption_words": None}, PW, PDUR), "p_str4": ({"caption_words": "4"}, PW, PDUR),
         "p_bad": ({"caption_words": "long"}, PW, PDUR), "p_sent": ({"caption_words": "sentence"}, PW, PDUR),
         "p_six": ({"caption_words": 6}, PW, PDUR), "p_three": ({"caption_words": 3}, PW, PDUR),
         "p_old_theme": (TH, PW, PDUR), "p_sent_theme": ({**TH, "caption_words": "sentence"}, PW, PDUR),
         "p_nocap": ({"captions": False, "caption_words": "long"}, PW, PDUR),
         "p_card": ({"caption_words": "sentence", "shots": CARD}, PW, PDUR), "p_card_old": ({"shots": CARD}, PW, PDUR),
         "_cw_parts": ({"caption_words": "sentence"}, PW, PDUR),
         "_cw_mid": ({"caption_words": "sentence", "shots": two(PW[13]["s"] - 0.02)}, PW, PDUR),
         "_cw_last": ({"caption_words": "sentence", "shots": two(PW[26]["s"] - 0.02)}, PW, PDUR),
         "_cw_plain": ({"shots": two(PW[13]["s"] - 0.02)}, PW, PDUR)}
WORK = tempfile.mkdtemp(prefix="caption_words_")
NODE = shutil.which("node")
pages, logs, part_plans = {}, {}, []
part_wd, again6, again0, broken_said = {}, None, None, ""
old_env, old_cwd = os.environ.get("YTA_NO_AUTO_SFX"), os.getcwd()


def make(work, slug, extra, ws, dur, colour=(40, 70, 110)):
    """a small project in work/projects/<slug>: still pictures, a silent voice, these words, BASE + extra as its plan"""
    from PIL import Image
    proj = os.path.join(work, "projects", slug)
    os.makedirs(os.path.join(proj, "media"))
    wav = os.path.join(work, f"{slug}.wav")
    with wave.open(wav, "w") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(16000)
        w.writeframes(struct.pack("<h", 0) * int(16000 * (dur + 1)))
    plan = {**json.loads(json.dumps(BASE)), **json.loads(json.dumps(extra))}
    for s in plan["shots"]:
        Image.new("RGB", (1920, 1080), colour).save(os.path.join(proj, "media", f"s{s['id']}.png"))
    json.dump({str(s["id"]): {"kind": "image", "file": f"media/s{s['id']}.png"} for s in plan["shots"]},
              open(os.path.join(proj, "sources.json"), "w", encoding="utf-8"))
    json.dump({"words": [x if isinstance(x, dict) else {"w": x[0], "s": x[1], "e": x[2]} for x in ws], "duration": dur, "audio": wav},
              open(os.path.join(proj, "words.json"), "w", encoding="utf-8"))
    json.dump(plan, open(os.path.join(proj, "plan.json"), "w", encoding="utf-8"))


def build(work, slug):
    buf = io.StringIO()
    old = os.getcwd()
    os.chdir(work)                                                  # hf_build reads projects/<slug> from here
    try:
        with contextlib.redirect_stdout(buf):
            HB.build(slug)
        page = open(os.path.join("projects", slug, "hf", "index.html"), encoding="utf-8").read()
    finally:
        os.chdir(old)
    return page, buf.getvalue()


try:
    M.THEMES["_cw_theme"] = {"accent": ACC, "faces": [],            # in memory only (user_styles.register adds a style's the same way)
                             "css": ".cap{font-family:'Inter',sans-serif;font-weight:500;font-size:50px;letter-spacing:0;"
                                    "-webkit-text-stroke:0;text-shadow:0 2px 6px rgba(0,0,0,.9)}"}
    os.environ["YTA_NO_AUTO_SFX"] = "1"                             # (no sound files copied: the captions are what is checked)
    for slug, (extra, ws, dur) in CASES.items():
        make(WORK, slug, extra, ws, dur)
    for slug in CASES:
        pages[slug], logs[slug] = build(WORK, slug)
    from studio import aibroll, slice as SL
    real_apply, aibroll.apply = aibroll.apply, (lambda slug: 0)    # (never the real projects/ folder's AI pictures)
    os.chdir(WORK)
    try:
        with contextlib.redirect_stdout(io.StringIO()):
            for slug in SLICED:
                SL.slice_project(slug, 2)                           # what every long render does first: one mini project a part
        part_plans = [json.load(open(os.path.join("projects", f"_cw_parts_p{k}", "plan.json"), encoding="utf-8")) for k in (1, 2)]
        part_words = json.load(open(os.path.join("projects", "_cw_parts_p1", "words.json"), encoding="utf-8"))["words"]
        part_wd = {f"{slug}_p{k}": json.load(open(os.path.join("projects", f"{slug}_p{k}", "words.json"), encoding="utf-8"))
                   for slug in SLICED for k in (1, 2)}
    finally:
        aibroll.apply = real_apply
        os.chdir(old_cwd)
    for name in part_wd:
        pages[name], logs[name] = build(WORK, name)
    pd = os.path.join(WORK, "projects", "_cw_mid_p1")              # a part built again with no new cut (render_parts --only)
    t0_, t1_ = part_wd["_cw_mid_p1"]["voice_cut"]
    with contextlib.redirect_stdout(io.StringIO()):
        SL.caption_lines_again(pd, PW, {"caption_words": 6}, t0_, t1_)
        again6 = json.load(open(os.path.join(pd, "words.json"), encoding="utf-8"))
        SL.caption_lines_again(pd, PW, {}, t0_, t1_)
        again0 = json.load(open(os.path.join(pd, "words.json"), encoding="utf-8"))
    broken = os.path.join(WORK, "projects", "_cw_broken")
    os.makedirs(broken)
    open(os.path.join(broken, "words.json"), "w", encoding="utf-8").write("{")
    buf2 = io.StringIO()
    with contextlib.redirect_stdout(buf2):
        SL.caption_lines_again(broken, PW, {"caption_words": 6}, 0.0, 5.0)
    broken_said = buf2.getvalue()
except Exception as e:                                              # noqa: BLE001
    ok(False, f"the pages build: {type(e).__name__}: {e}")
    part_words = []
finally:
    os.chdir(old_cwd)
    M.THEMES.pop("_cw_theme", None)
    os.environ.pop("YTA_NO_AUTO_SFX") if old_env is None else os.environ.__setitem__("YTA_NO_AUTO_SFX", old_env)

CAPDIV = re.compile(r'<div id="(cp\d+)" class="clip cap" data-start="([\d.]+)" data-duration="([\d.]+)" data-track-index="7"[^>]*>'
                    r'(.*?)</div>')


def lines(p):
    """the page's caption lines: [(id, start, duration, [its words])]"""
    return [(m.group(1), float(m.group(2)), float(m.group(3)), re.findall(r'<span class="w">([^<]*)</span>', m.group(4)))
            for m in CAPDIV.finditer(p)]


def bare(p):
    """the page without its captions: no caption div, no caption tween, no wrap rule, no fit script"""
    p = re.sub(r'<div id="cp\d+" class="clip cap"[^>]*>.*?</div>\n?', "", p.replace(HB.CAP_FIT, ""))
    p = re.sub(r'tl\.(?:from|to)\("#cp\d+[^;]*;', "", p)
    return re.sub(r"\n(?:[ \t]*\n)+", "\n", p.replace(HB.CAP_WRAP, ""))   # (the lines its tweens stood on: one fewer line a caption)


def esc(s):
    return s.replace("&", "&amp;").replace('"', "&quot;").replace("<", "&lt;").replace(">", "&gt;").replace("'", "&#x27;")


if pages.get("p_old"):
    p = pages["p_old"]
    ok(all(pages.get(k) == p for k in ("p_four", "p_null", "p_str4", "p_bad")),
       "caption_words 4, null, \"4\" and a wrong value (\"long\"): the page of no key, byte for byte")
    ok(logs["p_bad"].count("WARNING") == 1 and 'plan "caption_words" \'long\'' in logs["p_bad"] and "WARNING" not in logs["p_old"],
       "  the wrong value's build says it once: " + " | ".join(x for x in logs["p_bad"].splitlines() if "WARNING" in x))
    ok(".clip.cap{" not in p and "text-wrap" not in p and "white-space:nowrap" in p and "data-capfit" not in p,
       "  no key: no new CSS and no fit script - the captions keep white-space:nowrap")
    ok([w for _, _, _, w in lines(p)] == [[esc(x["w"]).upper() for x in gg] for gg in today(PW)],
       f"  no key: the usual 4-word lines, cut as always ({len(lines(p))} lines, 'MR.' alone as before)")
    q = pages.get("p12_old", "")
    ok([m.group(0) for m in CAPDIV.finditer(q)] == PINNED and all(x in q for x in PINNED_JS),
       "  the quiet_subs 12-word fixture: the caption divs and tweens the page has always had (pinned)")
    ok(pages.get("p_old_theme") and ".clip.cap{" not in pages["p_old_theme"], "  a style THEME with no key: no new CSS either")
if pages.get("p_sent"):
    p = pages["p_sent"]
    want = [[esc(x["w"]).upper() for x in gg] for gg in CG(PW, "sentence")]
    got = [w for _, _, _, w in lines(p)]
    ok(got == want and [len(w) for w in got] == [5, 5, 7, 5, 5, 4],
       f"\"sentence\": the page's lines are caption_groups' ({' | '.join(' '.join(w) for w in got[:3])} ...)")
    ok(p.count(HB.CAP_WRAP) == 1 and p.find(".cap .w{") < p.find(HB.CAP_WRAP) < p.find("</style>"),
       "  the wrap rule once, after hf_build's own caption rules: " + HB.CAP_WRAP.strip())
    ok(p.count(HB.CAP_FIT) == 1 and p.rfind('</div>', 0, p.find(HB.CAP_FIT)) > p.find('<div id="root"')
       and p.find(HB.CAP_FIT) < p.find("<script>\nwindow.__timelines"),
       "  the fit script once, after the page's elements and before its timeline (a line too big for the frame is set smaller)")
    ok(bare(p) == bare(pages["p_old"]), "  nothing else on the page changed (the page without its captions = the page of no key)")
    rows = lines(p)
    tm = all(abs(st - gg[0]["s"]) < 1e-6 for (_, st, _, _), gg in zip(rows, CG(PW, "sentence")))
    gap = all(du >= 0.2 - 1e-6 and (st + du <= rows[k + 1][1] - 0.03 + 2e-3 or abs(du - 0.2) < 2e-3)
              for k, (_, st, du, _) in enumerate(rows[:-1]))
    tw = all(len(re.findall(r'tl\.to\("#%s \.w:nth-child\(\d+\)"' % cid, p)) == 2 * len(w) for cid, _, _, w in rows)
    ok(tm and gap and tw, "  each line starts on its first word, lasts 0.2 s+, ends 0.03 s before the next; every word pops and rests")
    t = pages.get("p_sent_theme", "")
    ok(t.count(HB.CAP_WRAP) == 1 and -1 < t.find(HB.CAP_WRAP) < t.find(".cap{font-family:'Inter'"),
       "  a style THEME's own .cap{...} comes after the wrap rule: its font / size / shadow still win")
    ok(bare(t) == bare(pages.get("p_old_theme", "")), "  and that page without its captions = the theme page of no key")
if pages.get("p_six"):
    for slug, how, wrap in (("p_six", 6, True), ("p_three", 3, False)):
        p = pages[slug]
        ok([w for _, _, _, w in lines(p)] == [[esc(x["w"]).upper() for x in gg] for gg in CG(PW, how)]
           and (p.count(HB.CAP_WRAP) == 1) == wrap and (".clip.cap{" in p) == wrap and p.count(HB.CAP_FIT) == 1,
           f"caption_words {how}: up to {how} words a line ({[len(w) for _, _, _, w in lines(p)]}), "
           f"{'the wrap rule' if wrap else 'no wrap rule (short lines)'}, the fit script")
if "p_nocap" in pages:
    p = pages["p_nocap"]
    ok('class="clip cap"' not in p and HB.CAP_WRAP not in p and "WARNING" not in logs["p_nocap"],
       "captions off: no caption, no wrap rule, no WARNING for a key with nothing to cut")
if pages.get("p_card"):
    rows, old_rows = lines(pages["p_card"]), lines(pages["p_card_old"])
    inside = [r for r in rows if 5.0 <= r[1] < 7.0]
    first = next((r for r in rows if r[1] < 5.0 < r[1] + r[2] + 0.5), None)
    ok(not inside and first is not None and abs(first[1] + first[2] - 4.97) < 2e-3,
       f"a text card from 5.0 s to 7.0 s: no line starts on it, and the long line before it ends at 4.97 s "
       f"({first[1] if first else '?'} + {first[2] if first else '?'} s)")
    o = next((r for r in old_rows if r[1] < 5.0 < r[1] + r[2]), None)
    ok(o is not None and abs(o[1] + o[2] - 5.28) < 2e-3 and not [r for r in old_rows if 5.0 <= r[1] < 7.0],
       "  with no key the 4-word line before it keeps today's end (5.28 s): only the new lines end at a card")
    after = [w for w in PW if w["s"] >= 7.0]
    miss = [w["w"] for w in after if not any(st - 1e-3 <= w["s"] < st + du and esc(w["w"]).upper() in ws_ for _, st, du, ws_ in rows)]
    ok(not miss and all(du >= 0.2 - 1e-6 for _, st, du, _ in rows),
       f"  every word said after the card has its subtitle ({' | '.join(' '.join(w) for _, st, _, w in rows if 7.0 <= st < 7.6)} "
       f"from 7.14 s, the line's words said over the card left to the card)" + (f" - missing {miss}" if miss else ""))
    ok(pages["p_card"].count(HB.CAP_FIT) == 1, "  and the fit script")
if part_plans:
    ok(all(pp.get("caption_words") == "sentence" for pp in part_plans),
       "a long render's parts (studio.slice) keep the key in their own plan.json")
    p = pages.get("_cw_parts_p1", "")
    ok([w for _, _, _, w in lines(p)] == [[esc(x["w"]).upper() for x in gg] for gg in CG(part_words, "sentence")]
       and [len(w) for _, _, _, w in lines(p)] == [5, 5] and HB.CAP_WRAP in p,
       "  and a part's page cuts its words the same way (the 10-word sentence: 5 + 5) with the wrap rule")


def part_rows(slug):
    """the lines a sliced project's two parts show, on the whole video's clock: [(start, end, its words, enters, part)]"""
    rows = []
    for k in (1, 2):
        name = f"{slug}_p{k}"
        p, t0 = pages.get(name, ""), part_wd.get(name, {}).get("voice_cut", [0])[0]
        for cid, st, du, w in lines(p):
            rows.append((round(st + t0, 3), round(st + du + t0, 3), w, f'tl.from("#{cid}",' in p, k))
    return rows


def joined(rows):
    """one row a line: the line a join cuts shows at the end of the part before AND, with no entrance, at the start of the next"""
    out = []
    for r in rows:
        if out and not r[3] and r[4] != out[-1][4] and r[2] == out[-1][2]:
            continue
        out.append(r)
    return out


WANT = [[esc(x["w"]).upper() for x in gg] for gg in CG(PW, "sentence")]
SRT_LINES = [x.upper() for x in re.findall(r"\d+\n[\d:,]+ --> [\d:,]+\n(.*)\n", PR.captions(PW, PDUR, plan={"caption_words": "sentence"}) + "\n")]
for slug in ("_cw_parts", "_cw_mid", "_cw_last"):
    rows = part_rows(slug)
    if not rows:
        ok(False, f"the parts of {slug} were built"); continue
    got = [r[2] for r in joined(rows)]
    p1end = part_wd[f"{slug}_p1"]["duration"] + 0.4
    cross = [r for r in rows if r[4] == 2 and not r[3]]
    ok(got == WANT and [" ".join(w) for w in got] == [esc(x) for x in SRT_LINES] and min(len(w) for w in got) >= 2,
       f"a join {SLICED[slug]}: the parts show the whole video's lines - the same as captions.srt, never a 1-word line "
       f"({len(got)} lines)" + ("" if got == WANT else f" - got {[' '.join(w) for w in got]}"))
    if slug != "_cw_parts":
        p1_last = [r for r in rows if r[4] == 1][-1]
        ok(len(cross) == 1 and cross[0][2] == p1_last[2] and abs(cross[0][0] - part_wd[f"{slug}_p2"]["voice_cut"][0]) < 2e-3
           and abs(p1_last[1] - part_wd[f"{slug}_p1"]["voice_cut"][0] - p1end) < 2e-3,
           f"  the line across it ({' '.join(cross[0][2]) if cross else '?'}): the part before shows it to its last frame, the "
           f"part after from its first, with no entrance")
    else:
        ok(not cross, "  a join on a sentence start: no line crosses it")
    cl = part_wd.get(f"{slug}_p2", {}).get("caption_lines") or {}
    ok(cl.get("how") == "sentence" and all(HB.CAP_FIT in pages.get(f"{slug}_p{k}", "") for k in (1, 2)),
       "  each part's words.json carries its lines (\"caption_lines\", cut once in studio/slice.py); each page has the fit script")
rows = part_rows("_cw_plain")
ok(rows and all(set(part_wd.get(f"_cw_plain_p{k}", {"x": 1})) == {"audio", "duration", "words", "voice_cut"} for k in (1, 2))
   and not any(HB.CAP_FIT in pages.get(f"_cw_plain_p{k}", "x") or HB.CAP_WRAP in pages.get(f"_cw_plain_p{k}", "x") for k in (1, 2)),
   "no key: a part's words.json and page as they always were (no caption_lines, no wrap rule, no fit script)")
ok(isinstance(again6, dict) and (again6.get("caption_lines") or {}).get("how") == 6 and isinstance(again0, dict)
   and "caption_lines" not in again0 and set(again0) == {"audio", "duration", "words", "voice_cut"},
   "a part built again with no new cut (render_parts --only): its lines follow the plan it is built with now (6 words; no key: none)")
ok("subtitle lines not cut again" in broken_said, f"  a words.json it cannot read: one line, never a stopped build ({broken_said.strip()[:90]})")
ok(re.search(r"caption_lines_again\(pr, wd\[\"words\"\], plan, t0, t1\)", src("studio", "render_parts.py")) is not None,
   "  render_parts --only (_refresh_parts) cuts them again before it builds a part")
ok((HB.W, HB.H) == (1920, 1080), "hf_build builds 16:9 pages only (1920 x 1080): no 9:16 page of it to check")

JS = r"""// runs each page's timeline script against a stand-in gsap: one JSON line per page (ok / the error / the caption tweens)
const fs = require("fs");
for (const f of process.argv.slice(2)) {
  const m = fs.readFileSync(f, "utf8").match(/<script>\s*([\s\S]*?)<\/script>\s*<\/body>/);
  const res = {page: f, ok: false, error: m ? null : "no timeline script", caps: 0};
  if (m) {
    const calls = [];
    const tl = new Proxy({}, {get: (_, k) => (...a) => { calls.push(a); return tl; }});
    try {
      new Function("window", "gsap", "document", m[1])({}, {timeline: () => tl}, {querySelector: () => ({textContent: ""})});
      res.ok = true;
      res.caps = calls.filter(a => typeof a[0] === "string" && a[0].includes(" .w:nth-child")).length;
    } catch (e) { res.error = e.name + ": " + e.message; }
  }
  console.log(JSON.stringify(res));
}
"""
FIT_JS = r"""// runs a page's fit script (hf_build.CAP_FIT) against a stand-in page: a caption 12 rows tall at 110 px, one 3 rows at 78 px
const fs = require("fs");
const m = fs.readFileSync(process.argv[2], "utf8").match(/<script data-capfit>([\s\S]*?)<\/script>/);
const res = {ok: false};
try {
  if (!m) throw new Error("no fit script");
  function cap(base, rows) {                         // its words' box: 160 px from the left, `rows` rows of 1.2 x its size
    const c = {style: {fontSize: ""}, base: base, offsetLeft: 160, offsetParent: {clientWidth: 1920, clientHeight: 1080}};
    const f = () => parseFloat(c.style.fontSize) || base;
    Object.defineProperty(c, "offsetTop", {get: () => 988 - rows * 1.2 * f()});
    const w = {offsetLeft: 20, offsetTop: 0, offsetWidth: 1560};
    Object.defineProperty(w, "offsetHeight", {get: () => rows * 1.2 * f()});
    c.children = [w];
    return c;
  }
  const big = cap(110, 12), small = cap(78, 3), on = {}, order = [];
  const doc = {querySelectorAll: () => [big, small],
               fonts: {addEventListener: (k, fn) => { on[k] = fn; order.push(k); }, ready: {then: () => null}}};
  const win = {addEventListener: (k, fn) => { on[k] = fn; order.push(k); }};
  const gcs = c => ({fontSize: (c.style.fontSize || c.base + "px")});
  new Function("document", "window", "getComputedStyle", m[1])(doc, win, gcs);
  res.big = parseFloat(big.style.fontSize); res.bigTop = Math.round(big.offsetTop); res.small = small.style.fontSize;
  on.loadingdone();                                  // the fonts came: fitted again from the style's own size
  res.again = parseFloat(big.style.fontSize); res.listens = order; res.ok = true;
} catch (e) { res.error = e.name + ": " + e.message; }
console.log(JSON.stringify(res));
"""
if not NODE:
    print("  skip node is not on this PC: the pages' timeline scripts were not run")
elif pages:
    files = []
    for slug, p in pages.items():
        files.append(os.path.join(WORK, f"{slug}.html"))
        open(files[-1], "w", encoding="utf-8").write(p)
    open(os.path.join(WORK, "jscheck.js"), "w", encoding="utf-8").write(JS)
    r = subprocess.run([NODE, os.path.join(WORK, "jscheck.js"), *files], capture_output=True, text=True, encoding="utf-8")
    res = [json.loads(x) for x in r.stdout.splitlines() if x.startswith("{")]
    badp = [f"{os.path.basename(x['page'])}: {x['error']}" for x in res if not x["ok"]]
    ok(len(res) == len(files) and not badp, f"every page's timeline script runs ({len(res)} pages)" + (f" - {badp}" if badp else ""))
    if pages.get("p_sent"):
        open(os.path.join(WORK, "fitcheck.js"), "w", encoding="utf-8").write(FIT_JS)
        r = subprocess.run([NODE, os.path.join(WORK, "fitcheck.js"), os.path.join(WORK, "p_sent.html")], capture_output=True, text=True,
                           encoding="utf-8")
        fr = next((json.loads(x) for x in r.stdout.splitlines() if x.startswith("{")), {"error": (r.stdout + r.stderr)[-300:]})
        ok(fr.get("ok") and fr["big"] < 110 and fr["bigTop"] >= 24 and fr["small"] == "" and fr["again"] == fr["big"]
           and fr["listens"] == ["loadingdone", "load"],
           f"the fit script (run with a stand-in page): a line 12 rows tall at 110 px is set to {fr.get('big')} px (its top "
           f"{fr.get('bigTop')} px inside the frame), a line that fits is left alone, the same again when the fonts load"
           + ("" if fr.get("ok") else f" - {fr.get('error')}"))
_rm(WORK)

# ------------------------------------------------------------------------------------------------------------------ 4. captions.srt
print("4. captions.srt of the exports (premiere.captions)")
W12W = [{"w": a, "s": b, "e": c} for a, b, c in W12]
SRT12 = ("1\n00:00:00,300 --> 00:00:01,800\nThe Lighthouse of Alexandria\n\n2\n00:00:01,900 --> 00:00:03,400\nstood for 1,600 years.\n\n"
         "3\n00:00:03,700 --> 00:00:05,000\nThen an earthquake hit.\n")
ok(PR.captions(W12W, 5.6) == SRT12, "no plan: the SRT as it has always been (pinned)")
plain = PR.captions(PW, PDUR)
buf = io.StringIO()
with contextlib.redirect_stdout(buf):
    same = [PR.captions(PW, PDUR, plan=pl) == plain for pl in (None, {}, {"shots": []}, {"caption_words": None}, {"caption_words": 4},
                                                                {"caption_words": "4"}, {"caption_words": "long"}, {"caption_words": 13})]
ok(all(same) and not buf.getvalue(), "no key, 4 or a wrong value in the plan: the same SRT, byte for byte, nothing printed")


def srt_rows(s):
    out = []
    for blk in [b for b in s.split("\n\n") if b.strip()]:
        n_, tt, text = blk.split("\n", 2)
        a, b = [int(h) * 3600 + int(m_) * 60 + float(sec.replace(",", ".")) for h, m_, sec in (x.strip().split(":") for x in tt.split("-->"))]
        out.append((a, b, text.strip()))
    return out


for how in ("sentence", 6):
    rows = srt_rows(PR.captions(PW, PDUR, plan={"caption_words": how}))
    gs = CG(PW, how)
    ok([x[2] for x in rows] == [txt(gg) for gg in gs] and all(abs(a - gg[0]["s"]) < 1e-3 for (a, _, _), gg in zip(rows, gs))
       and all(b <= rows[k + 1][0] + 1e-3 for k, (_, b, _) in enumerate(rows[:-1])),
       f"caption_words {how!r}: the SRT's lines are the video's own ({' | '.join(x[2] for x in rows[:2])} ...), each on its first word")


class _Ctx:
    def __init__(self, folder, engine):
        self.engine, self.P = engine, (lambda *a: os.path.join(folder, *a))


TMPC = tempfile.mkdtemp(prefix="caption_words_ctx_")
try:
    json.dump({"caption_words": "sentence", "shots": []}, open(os.path.join(TMPC, "plan.json"), "w", encoding="utf-8"))
    ok(PR.caption_plan(_Ctx(TMPC, "long-form")) == {"caption_words": "sentence", "shots": []}
       and PR.caption_plan(_Ctx(TMPC, "shorts")) is None and PR.caption_plan(_Ctx(TMPC, "podcast clip")) is None
       and PR.caption_plan(_Ctx(os.path.join(TMPC, "nope"), "long-form")) is None,
       "caption_plan: a long-form video's plan.json (its render's subtitles); none for a short, a clip, a missing plan")
finally:
    _rm(TMPC)


ok(re.search(r"captions\(ctx\.words or ctx\.cap_words, ctx\.dur,\s*plan=caption_plan\(ctx\)\)", src("studio", "premiere.py"))
   and re.search(r"PR\.captions\(ctx\.words or ctx\.cap_words, ctx\.dur,\s*plan=PR\.caption_plan\(ctx\)\)", src("studio", "capcut.py"))
   and re.search(r'plan = _j\(P\(slug, "plan\.json"\)\) or \{\}\n(?:.*\n){1,4}.*PR\.captions\(ctx\.words, ctx\.dur, plan=plan\)',
                 src("studio", "fastexport.py").replace("\r\n", "\n")),
   "the three exports pass the plan: Premiere (export), CapCut (its kit - also Fast export's) and Fast export's Premiere folder")

# ------------------------------------------------------------------------------------------------------------------ 5. docs
print("5. the docs and What's new")
mv = src(".claude", "skills", "make-video", "SKILL.md")
qs = next((ln for ln in mv.splitlines() if ln.startswith("- **Quiet subtitles**")), "")
ok(all(w in qs for w in ('`"caption_words"`', '`"sentence"`', "10 words = 5 + 5", "from 2 to 12", "no key or 4", "wraps inside the frame",
                         "captions.srt", "python -m studio.render_parts <slug> --detach", "the sound pass and `app.status done`",
                         "set smaller", "44-52 px", "a catalog style", "whole on both sides", "9 + 7")),
   "the make-video skill's Quiet subtitles: what each value of caption_words does, the wrap and the fit, the parts and the exports, "
   "the size for one row, a catalog style, a finished video (render_parts --detach, the sound pass, app.status done)")
ok('`"caption_words": "sentence"`' in src(".claude", "skills", "video-reaper", "SKILL.md"),
   "the video-reaper skill: a reference with longer subtitle lines sets caption_words in its STYLE plan")
wn = json.load(open(os.path.join(ROOT, "library", "whatsnew.json"), encoding="utf-8"))
ids = [e["id"] for e in wn]
i = ids.index("2026-12-01-subtitle-lines") if "2026-12-01-subtitle-lines" in ids else None
fix0 = next((k for k, x in enumerate(wn) if x["title"].lower().startswith("fix")), len(wn))
e = wn[i] if i is not None else {}
tx = json.dumps(e, ensure_ascii=False)
ok(i is not None and ids.count(e["id"]) == 1 and i < fix0 and not e["title"].startswith("Fix") and len(e.get("items") or []) >= 3
   and "follow the sentence" in e.get("try", "") and e.get("date") == "2026-12-01",
   f"What's new: the entry among the features on top (at {i}, above every Fix at {fix0}), with its try line")
ok(not any(w in tx for w in (".py", "caption_words", "plan.json", "render_parts", "studio.", "BETA", "may not")) and
   not any(ch in tx for ch in "—–‘’“”"),
   "  in plain words and plain punctuation: no file, key or command names, no BETA, no hedging")

# ------------------------------------------------------------------------------------------------------------------ 6. --look
JSNAP = os.path.join(ROOT, "node_modules", "hyperframes", "bin", "hyperframes.mjs")
if not LOOK:
    print("6. real frames: skip (python tools/caption_words_selftest.py --look takes HyperFrames snapshots at 1920x1080)")
elif not (NODE and os.path.exists(JSNAP)):
    print("6. real frames: skip (no node or no HyperFrames in node_modules on this PC)")
else:
    print("6. real frames (HyperFrames snapshot, 1920x1080) - each caption's box measured against the frame")
    from PIL import Image, ImageChops
    from studio import vendor
    OUT = os.path.join(ROOT, "projects", "_caption_words_proof")
    os.makedirs(OUT, exist_ok=True)
    for f in os.listdir(OUT):
        if f.endswith((".png", ".json")):
            os.remove(os.path.join(OUT, f))
    LOOK_TXT = ("The ancient lighthouse guided sailors into Alexandria for sixteen centuries. Then a powerful earthquake shook the "
                "coast, and the great tower slowly collapsed into the harbour below. Archaeologists still search the murky water "
                "for broken statues, columns and the tower's enormous foundation stones.")
    LW = words(LOOK_TXT, gap=0.06, d=0.34)
    LDUR = round(LW[-1]["e"] + 0.6, 3)
    LONG_TXT = ("Archaeologists photographed extraordinary underwater constructions surrounding legendary foundations. Archaeologists "
                "photographed extraordinary underwater constructions surrounding Alexandria's legendary lighthouse foundations "
                "yesterday morning.")                               # long words only: 8 of them, then 12 (the 2026-12-01 review)
    LW2 = words(LONG_TXT, gap=0.06, d=0.34)                         # (on the same page length: the same caption-free frames)
    ONE = [{"id": 1, "start": 0.0, "kind": "image", "overlays": [], "movement": "zoom_in"}]
    BIG = {"motion": True, "theme": "_cw_big"}
    LCASES = {"words10": {"caption_words": 10}, "sentence": {"caption_words": "sentence"}, "words12": {"caption_words": 12},
              "usual4": {}, "sentence_theme96": {**BIG, "caption_words": "sentence"}, "off": {"captions": False},
              "words12_t110": {"motion": True, "theme": "_cw_110", "caption_words": 12},     # a THEME .cap at 110 px, long words
              "sentence_t110": {"motion": True, "theme": "_cw_110", "caption_words": "sentence"},
              "sentence_top96": {"motion": True, "theme": "_cw_top", "caption_words": "sentence"}}   # a THEME .cap from the top
    LONG = {"words12_t110", "sentence_t110", "sentence_top96"}
    NOFIT = {"words12_t110_nofit": ("words12_t110", 1, "top"), "sentence_top96_nofit": ("sentence_top96", 1, "bottom")}
    LW_ = tempfile.mkdtemp(prefix="caption_words_look_")
    old_env2 = os.environ.get("YTA_NO_AUTO_SFX")

    def snap(hf, ts, od):
        """HyperFrames' own still tool (as studio/reapborrow.py uses it): one PNG per time -> {time: path}"""
        r = subprocess.run(["node", JSNAP, "snapshot", hf, "--at", ",".join(f"{t:.2f}" for t in ts), "--no-end", "-o", od,
                            "--describe", "false"], cwd=ROOT, capture_output=True, text=True, errors="replace", timeout=600)
        fs = sorted((f for f in os.listdir(od) if re.match(r"frame-\d+-at-.*\.png$", f)),
                    key=lambda f: int(re.match(r"frame-(\d+)", f).group(1))) if os.path.isdir(od) else []
        if len(fs) != len(ts):
            print("    snapshot said: " + " | ".join((r.stdout + r.stderr).strip().splitlines()[-4:]))
        return {t: os.path.join(od, f) for t, f in zip(ts, fs)} if len(fs) == len(ts) else {}

    def box(mask_img):
        b = mask_img.getbbox()
        return None if not b else (b[0], b[1], b[2] - 1, b[3] - 1)  # left, top, right, bottom - the last pixels, inclusive

    def maxch(img):
        r_, g_, b_ = img.convert("RGB").split()
        return ImageChops.lighter(ImageChops.lighter(r_, g_), b_)

    rows_out = []
    try:
        M.THEMES["_cw_big"] = {"accent": ACC, "faces": [], "css": ".cap{font-size:96px;letter-spacing:.02em}"}
        M.THEMES["_cw_110"] = {"accent": ACC, "faces": [], "css": ".cap{font-size:110px;letter-spacing:.04em}"}
        M.THEMES["_cw_top"] = {"accent": ACC, "faces": [], "css": ".cap{font-size:96px;top:700px;bottom:auto}"}
        os.environ["YTA_NO_AUTO_SFX"] = "1"
        BASE_SHOTS = BASE["shots"]
        BASE["shots"] = ONE
        for slug, extra in LCASES.items():
            make(LW_, slug, extra, LW2 if slug in LONG else LW, LDUR, colour=(32, 58, 96))
            build(LW_, slug)
            vendor.localize(os.path.join(LW_, "projects", slug, "hf"))
        BASE["shots"] = BASE_SHOTS
        hfs = {slug: os.path.join(LW_, "projects", slug, "hf") for slug in LCASES}
        want = {}
        for slug in LCASES:
            if slug != "off":
                page = open(os.path.join(hfs[slug], "index.html"), encoding="utf-8").read()
                want[slug] = [(cid, round(st + du / 2, 2), len(w), " ".join(w)) for cid, st, du, w in lines(page)]
        nw = os.path.join(LW_, "nowrap_hf")                         # the 10-word line WITHOUT the wrap rule and the fit (the page
        shutil.copytree(hfs["words10"], nw)                         # before them): the measure has to see it leave the frame
        pg = open(os.path.join(nw, "index.html"), encoding="utf-8").read()
        open(os.path.join(nw, "index.html"), "w", encoding="utf-8").write(pg.replace(HB.CAP_WRAP, "").replace(HB.CAP_FIT, ""))
        hfs["words10_nowrap"], want["words10_nowrap"] = nw, want["words10"][:1]
        for slug, (src_, n_, _) in NOFIT.items():                   # a big THEME's long words WITHOUT the fit: they leave the frame
            nf = os.path.join(LW_, f"{slug}_hf")
            shutil.copytree(hfs[src_], nf)
            pg = open(os.path.join(nf, "index.html"), encoding="utf-8").read()
            open(os.path.join(nf, "index.html"), "w", encoding="utf-8").write(pg.replace(HB.CAP_FIT, ""))
            hfs[slug], want[slug] = nf, want[src_][:n_]
        all_t = sorted({t for v in want.values() for _, t, _, _ in v})
        offs = snap(hfs["off"], all_t, os.path.join(LW_, "snap_off"))
        ok(len(offs) == len(all_t), f"the caption-free frames ({len(all_t)} moments) - the reference each caption is measured on")
        for slug, rows in want.items():
            shots_ = snap(hfs[slug], [t for _, t, _, _ in rows], os.path.join(LW_, f"snap_{slug}"))
            for cid, t, nwords, text in rows:
                f, f0 = shots_.get(t), offs.get(t)
                if not (f and f0):
                    ok(False, f"{slug} {cid}: no frame at {t:.2f} s"); continue
                a, b = Image.open(f).convert("RGB"), Image.open(f0).convert("RGB")
                diff = maxch(ImageChops.difference(a, b)).point(lambda v: 255 if v > 40 else 0)
                full = box(diff)                                                                    # fill + outline + shadow
                ink = box(ImageChops.multiply(diff, maxch(a).point(lambda v: 255 if v > 150 else 0)))   # the letters themselves
                name = f"{slug}_{cid}_{nwords}words_{t:.2f}s.png"
                shutil.copyfile(f, os.path.join(OUT, name))
                rows_out.append({"page": slug, "line": cid, "words": nwords, "text": text, "at": t, "frame": [a.width, a.height],
                                 "box": full, "letters": ink, "png": name})
                fw, fh = a.width, a.height
                if slug == "words10_nowrap":
                    ok(full is not None and (full[0] == 0 or full[2] == fw - 1),
                       f"control - the {nwords}-word line WITHOUT the wrap rule leaves the frame: box x {full[0]}..{full[2]} of "
                       f"0..{fw - 1} (the measure sees it)" if full else "control: no caption found")
                    continue
                if slug in NOFIT:
                    edge = NOFIT[slug][2]
                    ok(full is not None and (full[1] == 0 if edge == "top" else full[3] == fh - 1),
                       f"control - {NOFIT[slug][0]} {cid} WITHOUT the fit script leaves the frame at its {edge}: box y "
                       f"{full[1]}..{full[3]} of 0..{fh - 1} (the measure sees it)" if full else f"control {slug}: no caption found")
                    continue
                if slug == "usual4":                                # (no key = the page as before, byte for byte: shown, not judged)
                    print(f"  info usual4 {cid} ({nwords} words, {t:.2f} s): box x {full[0] if full else '?'}..{full[2] if full else '?'}"
                          f" y {full[1] if full else '?'}..{full[3] if full else '?'} - the usual line, as before ({text[:48]})")
                    continue
                inside = (full is not None and ink is not None and (fw, fh) == (1920, 1080) and full[0] >= 1 and full[1] >= 1
                          and full[2] <= fw - 2 and full[3] <= fh - 2 and ink[0] >= 100 and ink[2] <= fw - 101)
                ok(inside, f"{slug} {cid} ({nwords} words, {t:.2f} s): box x {full[0] if full else '?'}..{full[2] if full else '?'} "
                           f"y {full[1] if full else '?'}..{full[3] if full else '?'} of {fw}x{fh}; letters x "
                           f"{ink[0] if ink else '?'}..{ink[2] if ink else '?'} - inside the frame ({text[:48]})")
        json.dump(rows_out, open(os.path.join(OUT, "measure.json"), "w", encoding="utf-8"), indent=1, ensure_ascii=False)
        print(f"    {len(rows_out)} frames + measure.json in {OUT}")
    except Exception as e2:                                         # noqa: BLE001
        ok(False, f"the real frames: {type(e2).__name__}: {e2}")
    finally:
        for th_ in ("_cw_big", "_cw_110", "_cw_top"):
            M.THEMES.pop(th_, None)
        os.environ.pop("YTA_NO_AUTO_SFX") if old_env2 is None else os.environ.__setitem__("YTA_NO_AUTO_SFX", old_env2)
        _rm(LW_)

print(f"\nALL OK ({N['ok']} checks)" if not N["bad"] else f"\n{N['ok']} ok, {N['bad']} FAILED")
sys.exit(1 if N["bad"] else 0)
