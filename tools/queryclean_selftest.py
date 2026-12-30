"""Checks for the planner's search cleanup (studio/queryclean.py) on real searches of tests 5-12 - what it must fix and what it
must leave alone. python tools/queryclean_selftest.py"""
import os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from studio.queryclean import clean_query, search_from, fix_typos

ok = bad = 0


def check(name, cond):
    global ok, bad
    ok, bad = (ok + 1, bad) if cond else (ok, bad + 1)
    print(("  ok   " if cond else "  FAIL ") + name)


print("fixed (tests 5-12)")
for q, want in [("Petrol engine then an electric b-roll", "Petrol engine"),               # test 12: 8 tries, no clip
                ("Rossso III b-roll", "Rosso III b-roll"),                                 # the transcript's typo
                ("Rossso III", "Rosso III"),
                ("why Spain stayed out of WWII", "Spain stayed out of WWII"),
                ("Mercury Marine outboard lighter than competitor", "Mercury Marine outboard lighter"),
                ("how solar panels are made", "solar panels are made")]:
    check(f"{q!r} -> {want!r}", clean_query(q) == want)
print("left alone")
for q in ["Winston Churchill May 1940 newsreel", "motorcycle petrol tank close up", "electric motorcycle home charging plug in",
          "Japan nuclear plants shut down 2011", "B-29 crew returning one engine out", "Will Smith Oscars 2022",
          "Savic C-Series Pirelli Diablo Rosso III", "Super Bowl XXX highlights", "Australian car manufacturing factory line",
          "Melbourne", "Hitler 1940", "Puerto de Algeciras grúas", "first expedition super yacht ever designed"]:
    check(f"{q!r} unchanged", clean_query(q) == q)
check("a query it cannot clean comes back (typo fixed): 'then what' stays 2+ words", clean_query("then what") == "then what")
print("a must_show as a search (unlock_queries)")
for m, want in [("Petrol engine, then an electric bike charging", "electric bike charging"),
                ("Oil tanker ship travelling across ocean", "Oil tanker ship travelling across ocean"),
                ("Molten silicon processing furnace", "Molten silicon processing furnace"),
                ("Standard silicon solar panels on a roof", "Standard silicon solar panels roof"),
                ("The founder in his workshop, then the first prototype on the road", "first prototype road"),
                ("Rossso III", "Rosso III"), ("the", "")]:
    check(f"search_from({m!r}) -> {want!r}", search_from(m) == want)
check("typos: lower-case triple letters only (Roman numerals, ZZZ stay)", fix_typos("Rossso XXX ZZZ wooow") == "Rosso XXX ZZZ woow")
print("wired in")
pg = open(os.path.join(ROOT, "studio", "plan_gemini.py"), encoding="utf-8").read()
rv = open(os.path.join(ROOT, "studio", "review.py"), encoding="utf-8").read()
check("the planners' finish cleans every shot's searches", "clean_query(q) for q in qs" in pg)
check("the subject rewrite (unlock_queries) uses the must_show's best clause", "alt = search_from(ms)" in pg)
check("a split piece's spoken names get their typos fixed", "_fix_typos(_span_query(" in pg)
check("the redo's rephrasing (requery) cleans the old searches too", "clean_query(\" \".join(_STOCK_RE.sub(" in rv)
from studio import review as RV
s = {"queries": ["Petrol engine then an electric", "electric motorcycle charging footage"], "kind": "video"}
RV.requery(s)
check("requery on test 12's shot 195: no 'then an electric' in its new searches", not any("then an" in q for q in s["queries"])
      and any(q.startswith("Petrol engine") for q in s["queries"]))

print(f"\n{ok} ok, {bad} failed")
sys.exit(1 if bad else 0)
