"""Selftest: the member's own channel thumbnail recipe (studio/thumbnail.py channel / load_pattern's fallback - the owner, 2026-11-23:
"if you check how my channel thumbnails are made you will know the exact prompt ... add it in the workflow").
  KEY      a channel id (UC + 22) or 'default' is a key; a handle, a path, '' are not (never a path out of the recipes folder)
  SAVE     channel <id> --look ... saves only the five pattern parts (plain words); a part given replaces that part
  USE      a video with no pattern of its own starts from the POSTING channel's recipe, else 'default'; its own scene / title /
           hook stay its own; a project's own pattern wins (the recipe never mixes into it); the prompt carries the recipe's words
  CLEAR    --clear forgets it; the CLI prints, saves, refuses a bad id
No network, no YouTube, no real recipes folder (a temp one); a temp project under projects/ removed at the end."""
import os as _yo, sys as _ys; _ys.path.insert(0, _yo.path.dirname(_yo.path.dirname(_yo.path.abspath(__file__))))  # licence: also when run by path
from yta_license import require as _yta_require; _yta_require()
import contextlib, io, json, os, shutil, sys, tempfile

from studio import thumbnail as TH                                     # noqa: E402

FAILS = []
TMP = tempfile.mkdtemp(prefix="yta_thumbchan_")
SLUG = f"_thumbchan_{os.getpid()}"
CID = "UC" + "a" * 21 + "B"                     # a well-formed channel id (24 characters)


def ok(cond, what):
    print(("  ok   " if cond else "  FAIL ") + what)
    if not cond:
        FAILS.append(what)


def run_cli(*args):
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        try:
            rc = TH.main(list(args))
        except TH.ThumbError as e:
            print("ERROR", e)
            rc = 2
    return rc, out.getvalue()


orig_chan, orig_cid = TH.CHANNELS, TH.posting_cid
TH.CHANNELS = os.path.join(TMP, "channels")
TH.posting_cid = lambda: CID
proj = os.path.join(TH.PROJ, SLUG)
try:
    os.makedirs(os.path.join(proj, "out", "thumbnail"), exist_ok=True)
    with open(os.path.join(proj, "job.json"), "w", encoding="utf-8") as f:
        json.dump({"title": "Why Steel Yachts Cross Oceans", "status": "done", "channel": ""}, f)

    print("KEY")
    ok(TH._chan_key("default") == "default" and TH._chan_key(CID) == CID, "'default' and a channel id are keys")
    ok(all(TH._chan_key(x) is None for x in ("@BarndoCentral", "../x", "", None, "UCshort", "C:\\x", CID + "x")),
       "a handle, a path, an empty / short / long id are not")

    print("SAVE")
    k, rec = TH.save_channel(CID, {"look": 'bright "daylight" marine photo', "text": "huge white caps, the key number in red",
                                   "scene": "never saved here"})
    ok(k == CID and set(rec) == {"look", "text"} and '"' not in rec["look"], "only the pattern parts, plain words (no double quotes)")
    k, rec = TH.save_channel(CID, {"subject": "one yacht, three-quarter front"})
    ok(set(rec) == {"look", "text", "subject"}, "a part given replaces that part, the others stay")
    ok(os.path.isfile(os.path.join(TH.CHANNELS, CID + ".json")), "saved under the recipes folder by its id")
    try:
        TH.save_channel("../../evil", {"look": "x"})
        ok(False, "a bad id is refused")
    except TH.ThumbError:
        ok(True, "a bad id is refused")

    print("USE")
    pat = TH.load_pattern(SLUG)
    ok(pat and pat.get("subject") == "one yacht, three-quarter front" and TH.has_pattern(pat),
       "a video with no pattern starts from the posting channel's recipe")
    TH.save_words(SLUG, title="4,000 MILES", hook="ON ONE TANK", scene="a steel explorer yacht in big swells")
    pat = TH.load_pattern(SLUG)
    ok(pat.get("title") == "4,000 MILES" and pat.get("scene", "").startswith("a steel explorer"), "its own words + scene stay its own")
    pr = TH.make_prompt(SLUG)["prompt"]
    ok("4,000 MILES" in pr and "huge white caps" in pr.lower() and "one yacht, three-quarter front" in pr.lower(),
       "the prompt carries the recipe's parts and the video's words")
    saved = json.load(open(os.path.join(proj, "out", "thumbnail", "pattern.json"), encoding="utf-8"))
    ok(not any(saved.get(k) for k in TH.PATTERN_KEYS), "the recipe is never copied into the video's own pattern.json (it stays live)")
    other = os.path.join(TH.PROJ, SLUG + "_own")
    os.makedirs(os.path.join(other, "out", "thumbnail"), exist_ok=True)
    try:
        TH.save_pattern(SLUG + "_own", {"look": "dark moody illustration"})
        p2 = TH.load_pattern(SLUG + "_own")
        ok(p2.get("look") == "dark moody illustration" and "subject" not in p2 and "text" not in p2,
           "a project's own pattern wins and never mixes with the recipe")
    finally:
        shutil.rmtree(other, ignore_errors=True)
    TH.posting_cid = lambda: ""
    TH.clear_pattern(SLUG)
    ok(TH.load_pattern(SLUG) is None, "no posting channel and no default recipe = nothing (the house look)")
    TH.save_channel("default", {"look": "the default look"})
    ok((TH.load_pattern(SLUG) or {}).get("look") == "the default look", "no posting-channel recipe -> the default one")
    TH.posting_cid = lambda: CID
    ok((TH.load_pattern(SLUG) or {}).get("look") == 'bright \'daylight\' marine photo' or
       (TH.load_pattern(SLUG) or {}).get("look", "").startswith("bright"), "the posting channel's recipe beats the default one")

    print("CLEAR + CLI")
    rc, out = run_cli("channel")
    ok(rc == 0 and "one yacht" in out, "channel (no id) shows the posting channel's recipe")
    rc, out = run_cli("channel", "default", "--light", "bright midday sun")
    ok(rc == 0 and "saved:" in out and (TH.load_channel("default") or {}).get("light") == "bright midday sun", "channel default --light saves")
    rc, out = run_cli("channel", "not-an-id")
    ok(rc != 0 and "channel id" in out, "a bad id on the CLI: a plain refusal")
    rc, out = run_cli("channel", CID, "--clear")
    ok(rc == 0 and "removed" in out and TH.load_channel(CID) is None, "--clear forgets it")
    rc, out = run_cli("channel", CID)
    ok(rc == 0 and "no recipe saved" in out, "a channel with no recipe says so")
finally:
    TH.CHANNELS, TH.posting_cid = orig_chan, orig_cid
    shutil.rmtree(proj, ignore_errors=True)
    shutil.rmtree(TMP, ignore_errors=True)

print("ALL OK" if not FAILS else f"{len(FAILS)} FAILED")
sys.exit(1 if FAILS else 0)
