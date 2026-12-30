"""LINE KINDS (Reaper Intelligence 2a, 2026-11-23): studio/linekinds.py - what one line says (numbers, places, dates, quotes,
comparisons, documents, lists), ONE classifier for the niche's captions and the member's script. No network.

    .venv\\Scripts\\python.exe tools\\linekinds_selftest.py      -> "ALL OK (N checks)" or the failed checks

1. fixed English lines per kind (and a plain line with none); a year alone is a date, never a number; "the 1940s"; a number of 2+
   in words is a number, "one" alone is not; a year said in words is a date
2. places: countries, states and towns as whole words; an everyday town name (Reading, Nice, Mobile) is no place; a namesake the
   gazetteer skips (Georgia, Jordan, Turkey) is none
3. a non-English line gives numbers / dates / places only
4. spans(): 1-3 s auto-caption cues merge into ~5 s spans; a long silence ends a span; the target follows the member's sentences
5. LABEL_KIND covers every label of reapchannel.GRAPHIC_P (a new label fails here) and names animkinds kinds only; ANIM names only
   animkinds.KINDS; NEVER_PICK labels are "other"
"""
import os as _yo, sys as _ys; _ys.path.insert(0, _yo.path.dirname(_yo.path.dirname(_yo.path.abspath(__file__))))  # licence: also when run by path
from yta_license import require as _yta_require; _yta_require()
import os, statistics, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
os.chdir(ROOT)
from studio import linekinds as LK                                     # noqa: E402

N, FAILED = [0], []


def ok(cond, what):
    N[0] += 1
    print(("  ok   " if cond else "  FAIL ") + what)
    if not cond:
        FAILED.append(what)


def K(line, lang=None):
    return LK.kinds(line, lang)


print("1. English lines, one kind each")
CASES = [
    ("The ship carried 45,000 tons of steel.", "numbers"),
    ("It cost $3 million to build.", "numbers"),
    ("Prices rose by 12% that winter.", "numbers"),
    ("Forty-five thousand men waited on the beach.", "numbers"),
    ("They landed in France at dawn.", "places"),
    ("The convoy left Texas for good.", "places"),
    ("By 1945 the war was over.", "dates"),
    ("In the 1940s nobody knew.", "dates"),
    ("It happened on June 6th.", "dates"),
    ("The castle was built in the 12th century.", "dates"),
    ('He wrote "we will never surrender to them" in his diary.', "quotes"),
    ("According to the captain, the hull held.", "quotes"),
    ("The new engine was faster than the old one.", "comparisons"),
    ("It was three times bigger than the original.", "comparisons"),
    ("The tank was as heavy as a house.", "comparisons"),
    ("A secret memo reached the president.", "documents"),
    ("The newspaper headline said nothing.", "documents"),
    ("Number one on our list is the Tiger.", "lists"),
    ("First, the engine had to be rebuilt.", "lists"),
    ("Reason 2 is even stranger.", "lists"),
]
for line, kind in CASES:
    got = K(line)
    ok(kind in got, f"{kind:11s} <- {line!r} ({sorted(got)})")
plain = K("Nobody expected what happened next in the dark.")
ok(not plain, f"a plain line has no kind ({sorted(plain)})")
y = K("In 1944 everything changed.")
ok("dates" in y and "numbers" not in y, f"a year alone is a date, never a number ({sorted(y)})")
ok("numbers" in K("It weighed 1,944 kilograms."), "a number with a thousands comma is a number, not a year")
ok("numbers" in K("He paid $1945 for it."), "a dollar amount is a number, not a year")
d = K("The 1940s were brutal.")
ok("dates" in d and "numbers" not in d, f"'the 1940s' is a date ({sorted(d)})")
for line in ("It happened on June 6th.", "The castle was built in the 12th century.", "On the 4th of July they sailed."):
    got = K(line)
    ok("dates" in got and "numbers" not in got, f"a date's own digits are no number: {line!r} ({sorted(got)})")
ok(K("On June 6th, 156,000 men landed.") >= {"dates", "numbers"}, "a date and a number in one line: both")
one = K("One of them never came back.")
ok("numbers" not in one, f"'one' alone is no number line ({sorted(one)})")
two = K("Two of them never came back.")
ok("numbers" in two, f"a number word of 2+ is a number ({sorted(two)})")
ws = K("It was nineteen forty five when they came.")
ok("dates" in ws, f"a year said in words is a date ({sorted(ws)})")
ok("documents" not in K("The post-war years were quiet."), "'post-war' is no post (documents)")
ok("comparisons" not in K("As well as the guns, they had food."), "'as well as' is no comparison")
ok("lists" not in K("For the first time in years they rested."), "'the first time' is no list word")

print("2. places")
for line in ("He was born in Germany.", "The fleet sailed from Japan.", "A storm hit Florida that night.",
             "The British pulled out.", "They met in Berlin.", "Guinea-Bissau declared independence."):
    ok("places" in K(line), f"a place: {line!r}")
from studio import subjectpool as SP                                   # noqa: E402
g = SP.gazetteer()
ev = set(g.get("everyday") or ())
every = [w for w in ("reading", "nice", "mobile", "split", "bath", "march") if w in ev]
ok(len(every) >= 3, f"the gazetteer knows its everyday town names ({every})")
for w in every:
    line = f"{w.capitalize()} was what she loved most."
    ok("places" not in K(line), f"an everyday town name is no place: {line!r}")
for w in ("georgia", "jordan", "turkey"):
    ok("places" not in K(f"{w.capitalize()} smiled at the crowd."), f"a namesake the gazetteer skips is no place: {w}")
ok("places" not in K("Reading the report took us all night."), "'Reading the report' names no place")
for line in ("The boat sat in the marina for two years.", "Mary bought her in 2012.", "Aurora left the dock early.",
             "Papa Tahibou TALL and Linda sailed her home.", "They polish the hull every spring.", "She spoke English with the crew.",
             "Phoenix was the name on her stern."):
    ok("places" not in K(line), f"a town name as a bare word (a person, a boat, a common word) is no place: {line!r} ({sorted(K(line))})")
for line in ("They sailed to Key West.", "She was built in Taiwan and delivered to Seattle.", "They anchored off Monterey."):
    ok("places" in K(line), f"a town right after in / from / to / near / off / at is a place: {line!r}")
print("2b. the rules the L1 review fixed")
for line, has, hasnt in (
        ("In 2012, Mary bought her.", set(), {"places"}),
        ("In 1999 Aurora was launched.", set(), {"places"}),
        ("According to Mary, the hull held.", set(), {"places"}),
        ("At the peak of the storm, she rolled hard.", set(), {"places"}),
        ("They crossed the English Channel at night.", {"places"}, set()),
        ("In 1944, people were starving.", {"dates"}, {"numbers"}),
        ("By 1990 yachts were bigger.", {"dates"}, {"numbers"}),
        ("They sailed 2000 nautical miles.", {"numbers"}, {"dates"}),
        ("On May 5, the boat left.", {"dates"}, set()),
        ("They left on May fifth.", {"dates"}, set()),
        ("They march 1500 miles.", set(), {"dates"}),
        ("For the 3rd time, it failed.", set(), {"numbers"}),
        ("It was his 2nd boat.", set(), {"numbers"}),
        ("Gusts reached the 50s.", {"numbers"}, {"dates"}),
        ("It cost more than forty-five thousand dollars.", {"numbers"}, {"comparisons"}),
        ("More than a dozen boats sank.", set(), {"comparisons"}),
        ("Waves as high as 40 feet hit her.", {"numbers"}, {"comparisons"}),
        ("She was bigger than", set(), {"comparisons"})):
    got = K(line)
    ok(has <= got and not (hasnt & got), f"round 3: {line!r}: has {sorted(has)}, never {sorted(hasnt)} ({sorted(got)})")
ok("places" in K("Ils sont arrivés à Marseille.", "fr"), "a non-English line: a town after its own word (à Marseille)")
ok(abs(statistics.median([s["e"] - s["s"] for s in LK.spans([{"s": i, "e": i + 1, "text": "w"} for i in range(30)], float("nan"))][:-1])
       - 5.0) <= 1.0, "spans(): a NaN target reads the default 5 s")
inside = LK.spans([{"s": 0, "e": 3.0, "text": "a"}, {"s": 3.0, "e": 3.0, "text": "b"}, {"s": 3.0, "e": 4.5, "text": "c"}], 5.0)
ok(len(inside) == 1, f"spans(): a cue that does not lengthen a span never closes it ({inside})")
ok([s["text"] for s in LK.spans([{"s": 0, "e": "x", "text": "kept"}], 5.0)] == ["kept"], "spans(): a bad end reads its start")
for line, has, hasnt in (
        ("For the third time, the engine failed.", set(), {"numbers"}),
        ("It cost more than $2 million.", {"numbers"}, {"comparisons"}),
        ("She was faster than the old boat.", {"comparisons"}, set()),
        ("Rather than wait, they left.", set(), {"comparisons"}),
        ("As many as 40 may have died.", {"numbers"}, {"dates"}),
        ("The first may have been a mistake.", set(), {"dates"}),
        ("They left on May 5th, 1944.", {"dates"}, set()),
        ("The fifth of March was cold.", {"dates"}, set()),
        ("The engines have 1800 hours on them.", {"numbers"}, {"dates"}),
        ("In the 90s, sales boomed.", {"dates"}, {"numbers"}),
        ("In the early 90s they moved.", {"dates"}, set()),
        ("They made a record crossing.", set(), {"documents"}),
        ("The court records were sealed.", {"documents"}, set()),
        ("Finally, the rescue boat arrived.", set(), {"lists"}),
        ("Next, they sailed north.", set(), {"lists"})):
    got = K(line)
    ok(has <= got and not (hasnt & got), f"{line!r}: has {sorted(has)}, never {sorted(hasnt)} ({sorted(got)})")
q = 'He wrote "we will never surrender to them" in his diary.'
ok("quotes" in K(q) and "quotes" in LK.kinds(q, bare=True), "bare=True: a quote with its verb is still read")
ok("quotes" in K('"We will never make it to shore" was all we heard.') and "quotes" not in LK.kinds(
    '"We will never make it to shore" was all we heard.', bare=True),
   "bare=True reads a line as a caption span is read: quote marks alone say nothing (their captions have none)")
ok("lists" in K("First, the engine had to be rebuilt.") and "lists" not in LK.kinds("First, the engine had to be rebuilt.", bare=True),
   "bare=True: a list's 'First,' needs its comma (captions have none) - number one / top 10 still read")
ok("numbers" in LK.kinds("It carried 45,000 tons.", bare=True), "bare=True keeps a number's own comma (45,000 is one number)")

print("3. a non-English line")
fr = K("En 1944, 45 000 soldats ont débarqué en France, a dit le rapport plus grand que tout.", "fr")
ok({"dates", "numbers", "places"} <= fr and not fr - {"dates", "numbers", "places"},
   f"French: numbers / dates / places only ({sorted(fr)})")
es = K('Según el informe, "nunca nos rendiremos jamás", dijo, más que nunca.', "es")
ok(not es & {"quotes", "comparisons", "documents", "lists"}, f"Spanish: no quotes / comparisons / documents / lists ({sorted(es)})")
ok(K("Il a coûté trois millions d'euros.", "fr") >= {"numbers"}, "French: a million is a number (its word, no digit)")
un = K("Han pasado 3 años en Madrid.", "")
ok(un <= {"numbers", "dates", "places"} and "numbers" in un, f"an unknown non-English language ('') reads numbers / dates / places ({sorted(un)})")

print("4. spans()")
cues, t = [], 0.0
import random                                                          # noqa: E402
rnd = random.Random(7)
for i in range(60):
    d = rnd.uniform(1.0, 3.0)
    cues.append({"s": round(t, 2), "e": round(t + d, 2), "text": f"word{i} and more words"})
    t += d
sp = LK.spans(cues, 5.0)
lens = [s["e"] - s["s"] for s in sp]
ok(len(sp) < len(cues) and 3.5 <= statistics.median(lens) <= 6.5, f"1-3 s cues merge into ~5 s spans ({len(cues)} cues -> {len(sp)} "
   f"spans, median {statistics.median(lens):.1f} s)")
ok(sum(len(s["text"].split()) for s in sp) == sum(len(c["text"].split()) for c in cues), "every cue's words are in one span")
gap = LK.spans([{"s": 0, "e": 2, "text": "a b"}, {"s": 6, "e": 7, "text": "c d"}], 5.0)
ok(len(gap) == 2, "a silence over 2 s ends a span")
sp8 = LK.spans(cues, 8.0)
ok(statistics.median([s["e"] - s["s"] for s in sp8]) > statistics.median(lens), "a longer target gives longer spans")
ok(LK.spans([], 5.0) == [] and LK.spans([{"s": 0, "e": 1, "text": "  "}], 5.0) == [], "no cue / an empty cue = no span")
bad = [{"s": "0:01", "e": 2, "text": "a"}, {"s": float("nan"), "e": 3, "text": "b"}, {"e": 4, "text": "c"}, {"s": [1], "text": "d"},
       {"s": 9.0, "e": 10.0, "text": "late"}, {"s": 1.0, "e": 2.0, "text": "early"}, "not a cue", {"s": True, "text": "e"}]
try:
    sb, err = LK.spans(bad, 5.0), None
except Exception as e:                                                  # noqa: BLE001
    sb, err = None, e
ok(err is None and [s["text"] for s in sb] == ["early", "late"], f"bad cue times are left out, the rest sorted - never a crash "
   f"({err!r} {sb})")
for size in (1.0, 2.0):
    cs = [{"s": i * size, "e": (i + 1) * size, "text": "w"} for i in range(int(40 / size))]
    ls = [s["e"] - s["s"] for s in LK.spans(cs, 5.0)]
    ok(all(3.9 <= x <= 6.1 for x in ls[:-1]), f"back-to-back {size:g} s cues: spans stay near the 5 s target ({sorted(set(ls))})")
se = LK.spans([{"s": 0, "e": 1.6, "text": "One sentence ends."}, {"s": 1.6, "e": 3.4, "text": "It ends here."},
               {"s": 3.4, "e": 4.0, "text": "next"}], 5.0)
ok(len(se) == 2 and se[0]["text"].endswith("here."), f"a sentence end past 60 % of the target closes a span ({se})")
big = LK.spans([{"s": i * 0.2, "e": i * 0.2 + 0.2, "text": "word " * 30} for i in range(20)], 5.0)
ok(all(len(s["text"]) <= LK.SPAN_CHARS + 160 for s in big) and len(big) > 1, f"a span's text stays near {LK.SPAN_CHARS} characters "
   f"({[len(s['text']) for s in big][:5]})")
words = []
tt = 0.0
for i in range(30):
    for j in range(8):
        words.append({"w": "word" + ("." if j == 7 else ""), "s": round(tt, 2), "e": round(tt + 0.4, 2)})
        tt += 0.5
ok(abs(LK.median_sentence_s(words) - 3.9) < 0.3, f"the member's median sentence length ({LK.median_sentence_s(words)} s)")
ok(LK.median_sentence_s([]) == LK.SPAN_S, "no words: the default span length")

print("5. the tables")
from studio import reapchannel as RC, animkinds as AK                  # noqa: E402
labels = {lab for lab, _ in RC.GRAPHIC_P}
miss = sorted(labels - set(LK.LABEL_KIND))
ok(not miss, f"LABEL_KIND covers every GRAPHIC_P label ({len(labels)} labels; missing: {miss})")
ok(set(LK.LABEL_KIND.values()) <= set(AK.KINDS), f"LABEL_KIND names animkinds kinds only ({sorted(set(LK.LABEL_KIND.values()) - set(AK.KINDS))})")
ok(all(k in AK.KINDS for v in LK.ANIM.values() for k in v), "ANIM names only animkinds.KINDS")
ok(set(LK.ANIM) == set(LK.KINDS), "ANIM has every line kind")
ok(all(LK.LABEL_KIND[lab] == "other" for lab in LK.NEVER_PICK) and set(LK.NEVER_PICK) <= labels,
   "NEVER_PICK labels are GRAPHIC_P labels, counted as 'other'")

print(f"\n{'ALL OK' if not FAILED else 'FAILED: ' + str(len(FAILED)) + ' of ' + str(N[0])} ({N[0]} checks)")
sys.exit(1 if FAILED else 0)
