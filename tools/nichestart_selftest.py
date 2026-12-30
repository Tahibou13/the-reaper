"""Checks for "Don't know where to start" (studio/nichestart.py) - no network: YouTube's search and channel pages are faked.
    python tools/nichestart_selftest.py"""
import os, sys, json, tempfile
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from studio import nichestart as NS, nichefinder as NF, nichefeed as NFD

ok = bad = 0


def check(name, cond):
    global ok, bad
    ok, bad = (ok + 1, bad) if cond else (ok, bad + 1)
    print(("  ok   " if cond else "  FAIL ") + name)


tmp = tempfile.mkdtemp(prefix="nstart_")
NS.D = tmp
NS.STATE, NS.BOX = os.path.join(tmp, "state.json"), os.path.join(tmp, "box.json")

print("breakout rules")
young = {"subs": 4_000, "median_views": 3_000, "age_months": 4}
old = {"subs": 400_000, "median_views": 900_000, "age_months": 80}
check("a young small channel with a 300K video this week is a breakout", NS.breakout(300_000, young, "long") is not None)
check("...under the view floor it is not", NS.breakout(9_000, young, "long") is None)
check("an established channel's ordinary upload is not news", NS.breakout(1_000_000, old, "long") is None)
check("an established channel at 5x its median is", NS.breakout(4_500_000, old, "long") is not None)
check("young + small scores above old + big at the same views",
      NS.breakout(500_000, young, "long")[0] > NS.breakout(500_000, {"subs": 800_000, "median_views": 50_000, "age_months": 60}, "long")[0])
check("a network channel (over 1M subscribers) is never a beginner's breakout",
      NS.breakout(5_000_000, {"subs": 5_400_000, "median_views": 20_000, "age_months": 239}, "long") is None)
check("Shorts need 200K", NS.breakout(150_000, {"subs": 1000, "median_short_views": 2000, "age_months": 2}, "shorts") is None)

print("find (faked YouTube)")
CH = {  # cid -> (metrics, name)
    "UCaaaaaaaaaaaaaaaaaaaaaa": ({"subs": 5_000, "median_views": 4_000, "age_months": 3, "faceless": {"verdict": "faceless"}}, "Young Hist"),
    "UCbbbbbbbbbbbbbbbbbbbbbb": ({"subs": 9_000, "median_views": 2_000, "age_months": 5, "faceless": {"verdict": "has a host"}}, "Vlogger"),
    "UCcccccccccccccccccccccc": ({"subs": 30_000, "median_views": 20_000, "age_months": 9, "faceless": {"verdict": "faceless"}}, "Space Now"),
}
calls = {"search": 0, "chan": 0}


def fake_search(url, n, cb=None, fresh=False):
    calls["search"] += 1
    if "history" in url and "ancient" not in url and "medieval" not in url:
        return [{"id": "vid000000a1", "title": "The war nobody saw", "views": 410_000, "dur": 900, "cid": "UCaaaaaaaaaaaaaaaaaaaaaa", "short": False},
                {"id": "vid000000b1", "title": "My day", "views": 300_000, "dur": 700, "cid": "UCbbbbbbbbbbbbbbbbbbbbbb", "short": False}]
    if "space" in url or "science" in url:
        return [{"id": "vid000000c1", "title": "What hides past Neptune", "views": 260_000, "dur": 1200, "cid": "UCcccccccccccccccccccccc", "short": False},
                {"id": "vid000000c2", "title": "A short", "views": 900_000, "dur": 40, "cid": "UCcccccccccccccccccccccc", "short": True}]
    return []


def fake_channel(cid, fresh=False, deep=False, cb=None):
    calls["chan"] += 1
    m, name = CH[cid]
    return {"id": cid, "name": name, "url": f"https://www.youtube.com/channel/{cid}", "_m": m}


NF._search_flat, NF.fetch_channel, NF.metrics = fake_search, fake_channel, lambda c, **k: c["_m"]
run = NS.find("long")
names = [n["channels"][0]["name"] for n in run["niches"]]
check("the young faceless history channel is found", "Young Hist" in names)
check("a channel with a host is left out", "Vlogger" not in names)
check("a long-form find ignores this week's Short", all(n["channels"][0]["video"]["id"] != "vid000000c2" for n in run["niches"]))
check("a channel found in two niches is listed once", names.count("Space Now") == 1)
check("strongest first", names[:1] == ["Young Hist"] or run["niches"][0]["score"] >= run["niches"][-1]["score"])
check(f"one search per niche checked ({NS.SCAN})", calls["search"] == NS.SCAN)
check("the result carries the numbers the page needs (views, x, median, subs, age)",
      all(k in run["niches"][0]["channels"][0] for k in ("x", "median", "subs", "age_months", "video")))
first = set(run["searched"])
run2 = NS.find("long")
check("'show 5 more' checks other niches than the first request", not (first & set(run2["searched"])))
check("the shown niches are capped at 5", len(run2["niches"]) <= NS.PER_REQUEST)

print("save: My feeds, or the box when the feeds are full")
NS._w(NS.STATE, {"last": run})
secs, added = [], []
NFD.sections = lambda: secs
NFD.add = lambda link, name=None, kind="both", cb=None: (added.append((link, name, kind)), secs.append({"id": "s1", "cid": "x", "name": name}), secs[-1])[2]
where, x = NS.save(1, name="Histoire")
check("a free section: the niche becomes a feed, named in the member's language", where == "feed" and added[-1][1] == "Histoire" and added[-1][2] == "long")
secs[:] = [{"id": f"s{i}", "cid": f"c{i}"} for i in range(NFD.MAX_SECTIONS)]
where, x = NS.save(1)
check("all sections taken: the best channel goes into the box", where == "box" and NS.box()[0]["cid"] == run["niches"][0]["channels"][0]["cid"])
NS.save(1)
check("saving the same channel twice keeps one box entry", len(NS.box()) == 1)
try:
    NS.box_to_feed(NS.box()[0]["cid"]); full_refused = False
except SystemExit:
    full_refused = True
check("the box cannot make a feed while the sections are full", full_refused)
secs.pop()
cid = NS.box()[0]["cid"]
NS.box_to_feed(cid)
check("a free section: the box channel becomes a feed and leaves the box", not NS.box() and added[-1][0].endswith(cid))
try:
    NS.save(99); bad_n = False
except SystemExit:
    bad_n = True
check("a niche number that is not in the list is refused", bad_n)

print("one find at a time")
NS._LOCK.acquire()
try:
    NS.find("long"); twice = False
except SystemExit:
    twice = True
finally:
    NS._LOCK.release()
check("a second find while one runs is refused", twice)

print("page + languages")
st = open(os.path.join(ROOT, "app", "static", "start.html"), encoding="utf-8").read()
check("start.html loads i18n.js first", st.index("/static/i18n.js") < st.index("<style>"))
langs = {l: json.load(open(os.path.join(ROOT, "app", "static", "i18n", f"{l}.json"), encoding="utf-8"))
         for l in ("en", "de", "es", "pt-BR", "fr", "nl", "ar")}
keys = [k for k in langs["en"] if k.startswith("start.") or k in ("ideation.start_short", "ideation.info.start.what", "ideation.info.start.how", "ideation.hint.start", "ideation.start_title")]
check(f"every start key ({len(keys)}) is in all 7 language files",
      all(k in langs[l] for l in langs for k in keys if not k.endswith((".one", ".other")) or l != "ar" or k in langs[l]))
check("every topic has a name in all 7 languages", all(f"start.topic.{k}" in langs[l] for l in langs for k, *_ in NS.TOPICS))
check("the Ideation page has the new step", 'data-s="start"' in open(os.path.join(ROOT, "app", "static", "ideation.html"), encoding="utf-8").read())

print(f"\n{ok} ok, {bad} failed")
sys.exit(1 if bad else 0)
