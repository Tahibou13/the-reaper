"""RI3 M1-2a - studio/topics.py: nichestart's TOPICS moved there verbatim (the same 30 keys / labels / search words - pinned), the
scene memory's KEYS (the topics + "other"), every topic's words (each word or phrase in ONE topic), and topic_of: whole words and
phrases, the longest first using their words up, specific 1 / broad 0.5, a tie to the one subject or "other", every label read as
its own key, only ever a key of KEYS (never the text it read; never raises). No network, no file read or written.

  .venv\\Scripts\\python.exe tools\\topics_selftest.py      -> "ALL OK (N checks)"
"""
import os as _yo, sys as _ys; _ys.path.insert(0, _yo.path.dirname(_yo.path.dirname(_yo.path.abspath(__file__))))  # licence: also when run by path
from yta_license import require as _yta_require; _yta_require()
import hashlib, json, sys
from collections import Counter

from studio import topics as TP  # noqa: E402

PIN = "1360e356a4ba7bef7549285c3d59a5e45797e8b34b3c43ceac0dd35da063dd63"   # sha256 of nichestart.TOPICS before the move (main b181830)
N = {"ok": 0, "bad": 0}


def ok(cond, what):
    N["ok" if cond else "bad"] += 1
    print(("  ok   " if cond else "  FAIL ") + what)


try:
    print("1. the list moved verbatim; nichestart reads it from here; every topic has its words, each word in one topic")
    h = hashlib.sha256(json.dumps([list(x) for x in TP.TOPICS], ensure_ascii=False).encode("utf-8")).hexdigest()
    ok(len(TP.TOPICS) == 30 and h == PIN, f"TOPICS: the same 30 keys, labels and search words as before the move ({h[:12]})")
    from studio import nichestart as NS
    ok(NS.TOPICS is TP.TOPICS, "nichestart.TOPICS is topics.TOPICS (one list)")
    ok(TP.KEYS == tuple(k for k, *_ in TP.TOPICS) + ("other",) and len(set(TP.KEYS)) == len(TP.KEYS),
       "KEYS: every topic once, then other")
    ok(set(TP.KEYWORDS) == set(TP.KEYS) - {"other"} and TP.SUBJECT <= set(TP.KEYWORDS),
       "every topic has its words - and only the topics; the subjects are topics")
    ok(all(isinstance(w, str) and w and w == w.lower().strip() and "  " not in w and all(c.isalnum() or c == " " for c in w)
           for strong, broad in TP.KEYWORDS.values() for w in strong | broad),
       "every word / phrase: lower case, letters / digits and single spaces (so it can match whole words)")
    dup = [w for w, n in Counter(w for strong, broad in TP.KEYWORDS.values() for w in strong | broad).items() if n > 1]
    ok(not dup, f"each word or phrase belongs to ONE topic, specific or broad - never two ({dup})")

    print("2. topic_of: whole words and phrases, the longest first; specific 1 / broad 0.5; a tie to the one subject, else other")
    lab = [(k, label, TP.topic_of(label)) for k, label, _ in TP.TOPICS]
    ok(all(k == g for k, _, g in lab), f"every topic's own label reads as its own key ({[x for x in lab if x[0] != x[2]]})")
    CASES = [("Nordhavn trawlers", "ships"), ("Ocean Proof", "ships"), ("WW2 history", "wwii"), ("World War II stories", "wwii"),
             ("D-Day", "wwii"), ("History stories", "history"), ("WW1 stories", "history"), ("World War I", "history"),
             ("unsolved mysteries", "mysteries"), ("True crime", "truecrime"), ("plane crashes", "aviation"), ("cooking", "food"),
             ("Artificial Intelligence news", "tech"), ("Self-improvement", "selfimprovement"), ("fighter jets", "military"),
             ("killer whales", "animals"), ("Aviation disasters", "aviation"), ("Titanic disaster", "ships"),
             ("Tesla's story", "cars"), ("Nordhavn's last voyage", "ships"), ("Tesla\u2019s story", "cars"),
             ("Nordhavn\u2019s last voyage", "ships"), ("fighter jets fighter jets", "military"),
             ("fighter jets fighter jets pilot pilot pilot", "military"), ("Tech company", "tech"),
             ("luxury yachts", "other"), ("cars and planes", "other"), ("WW2 planes", "other"), ("Greek food", "other"),
             ("Murder mysteries", "other"), ("Mind map", "other"), ("spaceship", "other"), ("", "other"), (None, "other"),
             ("Zorblax Quentin", "other"), ("Histoire de France", "other"), ("the", "other"), ("world's", "other")]
    bad = [(t, TP.topic_of(t), w) for t, w in CASES if TP.topic_of(t) != w]
    ok(not bad, f"{len(CASES)} niches read as their topic - a phrase uses its words up (fighter jets), a tie goes to the one subject "
                f"(Aviation disasters) or is other (luxury yachts, murder mysteries), a part of a word is nothing (spaceship), a "
                f"possessive is its word ({bad})")

    class _Bad:
        def __str__(self):
            raise ValueError("no text")
    odd = ("x" * 5000, "ships " * 400, "\u0000 \ud800 ships", 12, ["ships"], "SHIPS!!!", "nordhavn" + " x" * 400, _Bad())
    ok(all(TP.topic_of(t) in TP.KEYS for t in odd) and TP.topic_of(_Bad()) == "other",
       "anything at all -> a key of KEYS, never an error (long, odd characters, not a string, a text that cannot be read)")
    ok(TP.topic_of("x " * 200 + "nordhavn") == "other" and TP.topic_of("nordhavn" + " x" * 200) == "ships"
       and TP.topic_of("x " * 148 + "shipping") == "other" and TP.topic_of("x " * 148 + "ship more") == "ships",
       f"only the first {TP.MAX_TEXT} characters are read (a niche's name is a few words) - a word the cut splits is none")
except Exception as e:                                       # noqa: BLE001
    import traceback
    traceback.print_exc()
    ok(False, f"the selftest itself: {type(e).__name__}: {e}")

print(f"\n{'ALL OK' if not N['bad'] else 'FAILED: ' + str(N['bad']) + ' of ' + str(N['ok'] + N['bad'])} ({N['ok'] + N['bad']} checks)")
sys.exit(1 if N["bad"] else 0)
