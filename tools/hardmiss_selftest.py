"""Selftest: the hard-miss step as commands (studio.review hard_misses / hardmiss / cards).

    .venv\\Scripts\\python.exe tools\\hardmiss_selftest.py      -> "ALL OK (N checks)"

Test 3 (2026-11-01) did this by hand: 44 hard misses after the review's 2nd look -> review fill placed 17 -> two card agents wrote
26 cards into plan.json. Now: `review hardmiss <slug>` collects the hard misses still wrong (the 2nd look's hard rows, the 1st
round's hard misses a redo left with their old clip - never a plan card, a redo's unseen new clip or a shot fixed by hand), runs
fill, and writes cards.todo.json + cards.prompt.md for the rest; `review cards <slug>` checks every card row (a known type, short
text, a stat's whole number said over that shot) and turns its shot into a plan card - which the render doctor never takes for
footage. Footage round 3, gap 24: films in pool/ with no catalog sheet yet - hardmiss names `python -m studio.rushes catalog <slug>`
(every usable film; a subject film only in an all-licence plan; never a film catalog scanned and found no take in) instead of
the generic download line, and never runs it. Footage round 3, gap 32 with C gap 6: a HARD miss on an extinct animal's line
(plan "nofilm_name") is routed "hardmiss" - merge says so, the redo and the assembly line's part review leave it out, hard_misses
takes it at once, cards.todo.json says why no film exists; a SOFT one keeps the redo (critic C), and so does a deep-time line alone,
hard or soft (often filmed today: a living shark, a canyon); _empty_searches gives an extinct animal's fossil / reconstruction
searches.
A temp project; fill is faked (no media).
"""
import contextlib, io, json, os, shutil, sys, tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from studio import review as R, renderdoctor as RD

N = [0]
SLUG = "hm"


def ok(cond, what):
    N[0] += 1
    print(("  ok  " if cond else "FAILED: ") + what)
    if not cond:
        sys.exit(1)


def quiet(fn, *a):
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        r = fn(*a)
    return r, out.getvalue()


def words(text, t0, step=0.4):
    return [{"w": w, "s": round(t0 + k * step, 2), "e": round(t0 + k * step + 0.3, 2)} for k, w in enumerate(text.split())]


def main():
    cwd, d = os.getcwd(), tempfile.mkdtemp(prefix="yta_hardmiss_")
    saved_fill = R.fill
    try:
        os.chdir(d)
        P = os.path.join("projects", SLUG)
        os.makedirs(os.path.join(P, "media")); os.makedirs(os.path.join(P, "review"))
        shots = [{"id": k, "start": (k - 1) * 5.0, "kind": "video", "queries": [f"q{k}"], "must_show": f"thing {k}"} for k in range(1, 9)]
        shots[5].update(kind="card", card={"type": "statement", "text": "A CARD"})          # shot 6: a plan card already
        reg = {}
        for k in range(1, 9):
            f = os.path.join(P, "media", f"shot_{k}.mp4")
            open(f, "wb").write(b"x" * (100 + k))
            reg[str(k)] = {"platform": "youtube", "id": f"vid{k}", "kind": "video", "file": f"media/shot_{k}.mp4", "from": 1, "to": 6}
        reg["4"]["kept"] = "2026-11-01 11:40:00"                     # a redo left shot 4 with its old clip
        said = {1: "The refit took years to finish.", 2: "She sailed again.", 3: "A new clip came back.", 4: "Fourteen hundred and eighteen men served aboard her.",
                5: "Fixed by hand later.", 6: "A card already.", 7: "Steel, fuel oil and shells ran out.", 8: "It cost eight point eight million dollars."}
        wl = [w for k in range(1, 9) for w in words(said[k], (k - 1) * 5.0 + 0.2)]
        json.dump({"shots": shots}, open(os.path.join(P, "plan.json"), "w", encoding="utf-8"))
        json.dump(reg, open(os.path.join(P, "sources.json"), "w", encoding="utf-8"))
        json.dump({"duration": 40.0, "words": wl}, open(os.path.join(P, "words.json"), "w", encoding="utf-8"))
        seen = lambda k: R._seen_now(P, reg[str(k)])
        json.dump([{"id": 1, "ok": False, "severity": "hard", "problem": "a game capture", "seen": seen(1)},
                   {"id": 2, "ok": False, "severity": "soft", "problem": "a similar ship", "seen": seen(2)},
                   {"id": 3, "ok": False, "severity": "hard", "problem": "namesake", "redone": "new", "seen": seen(3)},
                   {"id": 5, "ok": False, "severity": "hard", "problem": "lyric video", "seen": ["youtube", "vidOLD5", 1, 6, "media/shot_5.mp4", None]},
                   {"id": 6, "ok": False, "severity": "hard", "problem": "x", "seen": None},
                   {"id": 7, "ok": False, "severity": "hard", "problem": "no footage", "fix": "thing 7"},
                   {"id": 8, "ok": False, "severity": "hard", "problem": "talking head", "seen": seen(8)}],
                  open(os.path.join(P, "review", "misses.json"), "w", encoding="utf-8"))
        json.dump([{"id": 4, "ok": False, "severity": "hard", "problem": "a submarine namesake", "seen": seen(4)},
                   {"id": 2, "ok": False, "severity": "hard", "problem": "x", "seen": seen(2)}],
                  open(os.path.join(P, "review", "misses_before_redo.json"), "w", encoding="utf-8"))

        print("1. which shots are hard misses")
        hm = R.hard_misses(SLUG)
        ok(hm == [1, 7, 8, 4], f"the 2nd look's hard rows + the 1st round's hard miss a redo left with its old clip: {hm}")
        ok(2 not in hm and 3 not in hm and 5 not in hm and 6 not in hm,
           "never a soft miss, a redo's new clip (its 2nd look decides), a shot fixed by hand since, or a plan card")

        print("2. hardmiss: fill first, cards for the rest")
        filled = []

        def fake_fill(slug, targets):
            filled.append(list(targets))
            r = json.load(open(os.path.join(P, "sources.json"), encoding="utf-8"))
            r["1"] = dict(r["2"], reused_from=2)                    # fill finds an on-topic clip for shot 1 only
            json.dump(r, open(os.path.join(P, "sources.json"), "w", encoding="utf-8"))
        R.fill = fake_fill
        open(os.path.join(P, "review", "cards.result.json"), "w").write("[]")   # an older answer
        left, out = quiet(R.hardmiss, SLUG)
        ok(filled == [[1, 7, 8, 4]] and left == [7, 8, 4], f"fill ran on all four, three are left for cards: {left}")
        todo = json.load(open(os.path.join(P, "review", "cards.todo.json"), encoding="utf-8"))
        t4 = next(t for t in todo if t["id"] == 4)
        ok([t["id"] for t in todo] == [7, 8, 4] and t4["said"].startswith("Fourteen hundred and eighteen") and t4["start"] == 15.0 and t4["end"] == 20.0,
           "cards.todo.json: each shot with its time and what is said over it")
        pr = open(os.path.join(P, "review", "cards.prompt.md"), encoding="utf-8").read()
        ok("cards.result.json" in pr and "shot 4 (15.0-20.0 s)" in pr and "WHOLE number" in pr and "python -m studio.review cards hm" in pr,
           "cards.prompt.md: the layout, the rules, every shot, the next command")
        ok("run nothing" in pr and "Then run:" not in pr and "the console applies it" in pr,
           "the card agent runs nothing - the console applies its answer (the effort test 2026-11-13: an agent's `python` was the "
           "system one, its card was written but never applied)")
        ok(not os.path.exists(os.path.join(P, "review", "cards.result.json")), "an older answer is removed (never applied to new shots)")
        ok("LOOK at them" in out and "ONE agent" in out, "the console says to look at the filled shot and how to write the cards")
        ok('subagent_type "card-picker" - Sonnet without CLAUDE.md' in out and 'model "sonnet"' in out,
           "...as the project agent card-picker (2026-11-28: Sonnet without CLAUDE.md; model sonnet where a session does not list it)")

        # footage round 3, gap 24: real-film card picks need `rushes catalog` (pool/cat/segments.json) - the hint was generic
        # ("download / catalog ..."), though the subject films were already in pool/ and their pre-scan is reused
        print("2b. films in pool/ with no catalog sheet yet: hardmiss names `rushes catalog <slug>` (never runs it)")
        pp = os.path.join(P, "plan.json")
        pl0 = json.load(open(pp, encoding="utf-8"))
        os.makedirs(os.path.join(P, "pool"))
        open(os.path.join(P, "pool", "sf_vidX.mp4"), "wb").close()                 # a subject film (standard licence)
        try:
            json.dump(dict(pl0, any_license=True), open(pp, "w", encoding="utf-8"))
            _, out = quiet(R.hardmiss, SLUG)
            ok("python -m studio.rushes catalog hm draws them" in out and "download / catalog" not in out
               and not os.path.exists(os.path.join(P, "pool", "cat", "segments.json")),
               "a subject film in pool/ of an all-licence plan: the hint names `python -m studio.rushes catalog hm` (not the generic "
               "download line) - and catalog is not run")
            json.dump(pl0, open(pp, "w", encoding="utf-8"))
            _, out = quiet(R.hardmiss, SLUG)
            ok("download / catalog" in out and "rushes catalog hm" not in out,
               "...a Creative-Commons-only plan: its standard-licence subject films are no pick - the generic line as before")
            open(os.path.join(P, "pool", "walk.mp4"), "wb").close()                # a hand-downloaded film (rushes download)
            _, out = quiet(R.hardmiss, SLUG)
            ok("python -m studio.rushes catalog hm walk draws them" in out,
               "...a hand film with them: catalog names it alone (catalog rewrites segments.json from the names it gets)")
            # a film whose scan found no take of min_len (a fast-cut montage) never gets a segments.json row: once scanned it is
            # never named again - else the hint loops between catalog and hardmiss
            os.remove(os.path.join(P, "pool", "walk.mp4"))
            json.dump(dict(pl0, any_license=True), open(pp, "w", encoding="utf-8"))
            os.makedirs(os.path.join(P, "pool", "cat"))
            json.dump([], open(os.path.join(P, "pool", "cat", "segments.json"), "w", encoding="utf-8"))
            json.dump({"min_len": 3.2, "takes": []}, open(os.path.join(P, "pool", "cat", "takes_sf_vidX.json"), "w", encoding="utf-8"))
            _, out = quiet(R.hardmiss, SLUG)
            ok("rushes catalog hm" not in out and "no catalog sheet yet" not in out,
               "...a film catalog scanned and found no take in (takes_<film>.json: []) is not named again - no catalog / hardmiss loop")
            os.remove(os.path.join(P, "pool", "cat", "takes_sf_vidX.json"))
            _, out = quiet(R.hardmiss, SLUG)
            ok("python -m studio.rushes catalog hm draws them" in out, "...with no takes file it still is (never scanned)")
            # footage round 3, gap 22 (critic I): a subject film retired for this video (its mark, an essay: "bad" in
            # pool/subject_films.json) is never named for catalog - and a catalogued one is no pick for the card agent
            json.dump({"subject": "x", "films": [{"id": "vidX", "name": "sf_vidX", "bad": "another channel's logo / watermark burnt "
                                                  "in (corner at 1,2 3x4 of 640 px, strokes 0.2)", "bad_by": "fetch"}]},
                      open(os.path.join(P, "pool", "subject_films.json"), "w", encoding="utf-8"))
            _, out = quiet(R.hardmiss, SLUG)
            ok("rushes catalog hm" not in out and "no catalog sheet yet" not in out,
               "...a subject film retired for its mark (pool/subject_films.json 'bad') is not named for catalog")
            open(os.path.join(P, "pool", "walk.mp4"), "wb").close()
            json.dump([{"film": f, "i": k, "a": 1.0, "e": 6.0, "luma": 90, "face": 0, "dup": 0} for k, f in enumerate(("sf_vidX", "walk"))],
                      open(os.path.join(P, "pool", "cat", "segments.json"), "w", encoding="utf-8"))
            pool = R._pool(SLUG, P) or {}
            ok(sorted(pool.get("films") or {}) == ["walk"] and [t["film"] for t in (pool.get("takes") or {}).values()] == ["walk"],
               f"...and its catalogued takes are no card pick (_pool offers the hand film only: {sorted(pool.get('films') or {})})")
        finally:
            json.dump(pl0, open(pp, "w", encoding="utf-8"))
            shutil.rmtree(os.path.join(P, "pool"), ignore_errors=True)

        print("3. every card row is checked")
        T = {t["id"]: t for t in todo}
        for row, good, what in (({"id": 4, "type": "stat", "value": 1418, "unit": "", "label": "men aboard"}, True, "a stat of a number said over the shot"),
                                ({"id": 4, "type": "stat", "value": "1,418", "label": "men aboard"}, True, "...written with a comma"),
                                ({"id": 4, "type": "stat", "value": 1500, "label": "men"}, False, "a stat of a number NOT said there"),
                                ({"id": 8, "type": "stat", "value": 8.8, "unit": "M", "label": "cost"}, False, "a decimal stat (the count-up rounds it)"),
                                ({"id": 8, "type": "statement", "text": "$8.8 MILLION\\nTO REFIT"}, True, "a statement (2 lines, \\n as text)"),
                                ({"id": 8, "type": "statement", "text": "A VERY LONG SENTENCE THAT NEVER ENDS"}, False, "a statement line over 24 characters"),
                                ({"id": 7, "type": "list", "items": ["STEEL", "FUEL OIL", "SHELLS"]}, True, "a list of 3 things the line names"),
                                ({"id": 7, "type": "list", "items": ["STEEL"]}, False, "a list of one item"),
                                ({"id": 7, "type": "chart", "text": "x"}, False, "an unknown type"),
                                ({"id": 2, "type": "statement", "text": "X"}, False, "a shot not in cards.todo.json"),
                                ({"type": "statement", "text": "X"}, False, "no id")):
            card, why = R._card(row, T, wl)
            ok((card is not None) == good, f"{what}: {'kept' if card else 'refused - ' + why}")

        print("4. cards: applied, the rest refused")
        json.dump([{"id": 4, "type": "stat", "value": 1418, "label": "men aboard"}, {"id": 7, "type": "list", "items": ["STEEL", "FUEL OIL", "SHELLS"]},
                   {"id": 8, "type": "stat", "value": 8.8, "label": "cost"}, {"id": 2, "type": "statement", "text": "X"}],
                  open(os.path.join(P, "review", "cards.result.json"), "w", encoding="utf-8"))
        pl0 = json.load(open(os.path.join(P, "plan.json"), encoding="utf-8"))
        for s0 in pl0["shots"]:
            if s0["id"] == 7:
                s0["template"] = {"type": "gta_countdown_entry", "n": 3, "title": "a style template on the rejected footage"}
        json.dump(pl0, open(os.path.join(P, "plan.json"), "w", encoding="utf-8"))
        done, out = quiet(R.cards, SLUG)
        plan = json.load(open(os.path.join(P, "plan.json"), encoding="utf-8")); by = {s["id"]: s for s in plan["shots"]}
        ok("template" not in by[7], "a shot made a card loses its style template too (it drew over the shot's REJECTED clip - GTA test)")
        ok(done == [4, 7] and by[4]["kind"] == "card" and by[4]["card"] == {"type": "stat", "value": 1418, "unit": "", "label": "men aboard"}
           and by[7]["card"]["items"] == ["STEEL", "FUEL OIL", "SHELLS"] and by[8]["kind"] == "video" and by[2]["kind"] == "video",
           f"two cards applied, the decimal stat and the stranger refused - their shots keep what they had ({done})")
        ok("2 card(s) applied (1 list, 1 stat), 2 refused" in out and "no card yet for shot(s) 8" in out, "the console line: " + out.splitlines()[0])
        ok(os.path.exists(os.path.join(P, "plan_before_cards.json")), "plan_before_cards.json kept once")
        r2 = json.load(open(os.path.join(P, "sources.json"), encoding="utf-8"))
        ok(not RD.footage(by[4], r2["4"]) and r2["4"]["file"], "the render doctor never takes the new card for footage (its old clip still in sources.json)")
        R.fill = saved_fill
        _, out = quiet(R.fill, SLUG, [4])
        ok("plan cards - left out" in out and json.load(open(os.path.join(P, "plan.json"), encoding="utf-8"))["shots"][3]["kind"] == "card",
           "and review fill leaves it out (a card is never refilled with a reused clip)")

        # footage round 3, gap 32 with C gap 6 (the C2 shark sample: the megalodon line went miss -> an empty redo shot searching the
        # same YouTube -> card): a HARD miss on an extinct animal's line (plan "nofilm_name") skips the redo - route "hardmiss",
        # straight to this step; a SOFT one keeps the redo (critic C: hard_misses' hard-only filter and the soft-miss policy are
        # untouched), and so does a deep-time line alone, even hard ("Sharks first appeared 450 million years ago": a living shark)
        print("5. gap 32: a hard miss on a line no camera filmed goes to hardmiss at once - no redo")
        S2 = "hmnf"
        P2 = os.path.join("projects", S2)
        os.makedirs(os.path.join(P2, "media")); os.makedirs(os.path.join(P2, "review"))
        nf = {"nofilm": "an extinct animal (megalodon)", "nofilm_name": "megalodon", "ai": True}
        sh2 = [{"id": k, "start": (k - 1) * 5.0, "kind": "video", "queries": [f"q{k}"], "must_show": f"thing {k}"} for k in range(1, 7)]
        sh2[0].update(nf, must_show="The megalodon in a prehistoric sea")     # 1: no footage at all (merge's "no footage" row: hard)
        sh2[1].update(nf, must_show="Megalodon tooth next to a hand")         # 2: a hard miss on its clip (a game's megalodon)
        sh2[2]["nofilm"] = "deep time (twenty million years ago)"            # 3: a SOFT miss - the redo, as before (critic C)
        sh2[5]["nofilm"] = "deep time (450 million years ago)"              # 6: a HARD miss on a deep-time line alone - the redo
        reg2 = {}                                                            # 4: an ordinary hard miss - the redo; 5: ok
        for k in range(2, 7):
            open(os.path.join(P2, "media", f"shot_{k}.mp4"), "wb").write(b"x" * (200 + k))
            reg2[str(k)] = {"platform": "youtube", "id": f"nf{k}", "kind": "video", "file": f"media/shot_{k}.mp4", "from": 1, "to": 6}
        said2 = {1: "Twenty million years ago the megalodon ruled these seas.", 2: "Its teeth were as long as a human hand.",
                 3: "The seas were warmer then.", 4: "Today a great white patrols here.", 5: "It hunts seals.",
                 6: "Sharks first appeared around 450 million years ago."}
        wl2 = [w for k in range(1, 7) for w in words(said2[k], (k - 1) * 5.0 + 0.2)]
        json.dump({"subject": "Great White Shark", "shots": sh2}, open(os.path.join(P2, "plan.json"), "w", encoding="utf-8"))
        json.dump(reg2, open(os.path.join(P2, "sources.json"), "w", encoding="utf-8"))
        json.dump({"duration": 30.0, "words": wl2}, open(os.path.join(P2, "words.json"), "w", encoding="utf-8"))
        rv2 = os.path.join(P2, "review")
        open(os.path.join(rv2, "b1.prompt.md"), "w").write("x")
        json.dump({str(k): {"seen": R._seen_now(P2, reg2[str(k)])} for k in range(2, 7)}, open(os.path.join(rv2, "b1.json"), "w"))
        json.dump([{"id": 2, "ok": False, "severity": "hard", "problem": "a game capture of a megalodon", "fix": "megalodon tooth"},
                   {"id": 3, "ok": False, "severity": "soft", "problem": "a generic sea", "fix": "an ancient sea"},
                   {"id": 4, "ok": False, "severity": "hard", "problem": "a tiger shark", "fix": "a great white"},
                   {"id": 5, "ok": True},
                   {"id": 6, "ok": False, "severity": "hard", "problem": "a shark wreck diver, not the shark", "fix": "a great white"}],
                  open(os.path.join(rv2, "b1.result.json"), "w"))
        json.dump([1], open(os.path.join(rv2, "nofile.json"), "w"))
        bad2, out = quiet(R.merge, S2)
        rt2 = {r["id"]: r["route"] for r in bad2}
        ok(rt2 == {1: "hardmiss", 2: "hardmiss", 3: "redo", 4: "redo", 6: "redo"},
           f"merge routes the hard misses on an extinct animal's lines (no footage / a game's megalodon) to hardmiss; the soft one "
           f"on a deep-time line, the HARD one on a deep-time line alone (a living shark is right there) and an ordinary hard miss "
           f"to the redo ({rt2})")
        ok("no film exists (2 hard miss(es)" in out and "1,2" in out and "python -m studio.review hardmiss hmnf" in out,
           "merge says so and names `review hardmiss` (after the redo's 2nd look: other shots are redone)")
        from studio import assembly as A
        import types
        rec = []
        stub = types.SimpleNamespace(sub=lambda k: R, st={1: {"state": "review", "files": []}}, slug=S2,
                                     set=lambda k, state, **kw: rec.append((state, kw)), log=lambda m: None)
        quiet(A.Line.review, stub, 1)
        ok(rec and rec[0][0] == "reviewed" and sorted(rec[0][1].get("misses") or []) == [3, 4, 6],
           f"the assembly line's part review (critic C2-32(ii)): its redo list leaves the hardmiss rows out on purpose - its hard "
           f"step takes them ({rec})")
        t2, out = quiet(R.redo, S2, None, False)
        hm2 = R.hard_misses(S2)
        ok(t2 == [4, 6, 3] and "not fetched - shots 1,2 are hard misses on lines no camera filmed" in out and {1, 2} <= set(hm2),
           f"redo: the hard / soft redo rows only ({t2}) - shots 1 and 2 left out, and said; hard_misses takes them at once, before "
           f"any redo or 2nd look ({hm2}: its hard-only filter untouched)")
        pl2 = json.load(open(os.path.join(P2, "plan.json"), encoding="utf-8"))
        es = R._empty_searches(pl2, pl2["shots"][0], wl2, 5.0)
        ok(es == ["megalodon fossil", "megalodon reconstruction"],
           f"_empty_searches on an extinct animal's line: its fossil and its reconstruction, never its bare name ({es})")
        R.fill = lambda slug, targets: None                                  # (fill finds nothing of the job for them)
        left2, out = quiet(R.hardmiss, S2, [1, 2])
        todo2 = {t["id"]: t for t in json.load(open(os.path.join(rv2, "cards.todo.json"), encoding="utf-8"))}
        pr2 = open(os.path.join(rv2, "cards.prompt.md"), encoding="utf-8").read()
        ok(left2 == [1, 2] and todo2[1].get("no_film") == todo2[2].get("no_film") == "an extinct animal (megalodon)"
           and "[NO FILM EXISTS: an extinct animal (megalodon)" in pr2 and "never a living animal" in pr2,
           "cards.todo.json lists them with why no film exists - the card agent's prompt: never a living animal's moment")
        left6, out = quiet(R.hardmiss, S2, [6])
        todo6 = {t["id"]: t for t in json.load(open(os.path.join(rv2, "cards.todo.json"), encoding="utf-8"))}
        pr6 = open(os.path.join(rv2, "cards.prompt.md"), encoding="utf-8").read()
        ok(left6 == [6] and "no_film" not in todo6[6] and "NO FILM EXISTS" not in pr6,
           "...a deep-time line alone (a living shark is right there) gets no 'no film exists' limit on its card agent's moment")
    finally:
        R.fill = saved_fill
        os.chdir(cwd)
        shutil.rmtree(d, ignore_errors=True)
    print(f"ALL OK ({N[0]} checks)")


if __name__ == "__main__":
    main()
