"""HYPE FIRST checks for the GTA 6 Farm (Papa Tahibou TALL 2026-11-10: "the fact checker are making the videos borinig ... match the same fact
check on competitors videos ... everyone wanna be hyped not discouraged") - no network, no YouTube, no headless Claude.
    python tools/gta6_hype_selftest.py
  1. the 22 formats (library/gta6/formats): valid UTF-8 JSON, beats sum 100, no "every claim carries its proof level" / "proof stamp
     on every claim" / "clearly labelled" / "you'll hear me say it" apparatus, every leaks rule = the one wording, the measured
     budget sentence in every evidence_style, samples with no fact-check moment, the before_you_play promise, the theory formats
  2. farm.json: info_channels (the 4 named creators first, the competitors) + hype (10 measured videos, their median)
  3. the write() brief, the OFFICIAL MOMENTS note and the daily-news notes: hype first, no proof-level demand
  4. creator_sources(rid, topic) with a fake yt_dlp.YoutubeDL / scripter.fetch / YouTube lock / lane: the topic pick, at most 2 a
     channel and 5 in all, Hollow's non-GTA titles skipped, the 14-day window, at most 6 lists a call (the named first), the files
     written, the 6-h cache, the first YouTube error stops all reading (and that channel waits), never raises
  5. hype_sample(rid): the shipped measurement + the request's videos (a video in both: the request's count)
  6. the idea lab's RULES: never a rumour said as fact, no CONFIRMED / REPORTED / RUMOUR label demand
Every file it writes lives in temp folders; a connection out of this PC fails the run (the last check)."""
import contextlib, glob, json, os, re, socket, sys, tempfile, time
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
os.environ["YTA_SCRIPT_LAB"] = tempfile.mkdtemp(prefix="g6hype_lab_")      # Script Reaper requests + sources go to a throwaway lab
from studio import gta6 as G, gta6lab as LB, scripter as SC, headless as _HL, netproxy as _NP

NET, HEADLESS = [], []
_LOCAL_H = ("127.0.0.1", "::1", "localhost", "", None)


def _no_net(self, addr, _real=socket.socket.connect):
    host = addr[0] if isinstance(addr, tuple) else addr
    if host not in _LOCAL_H:
        NET.append(str(host))
        raise OSError(f"gta6_hype_selftest: no network ({host})")
    return _real(self, addr)


def _no_dns(host, *a, _real=socket.getaddrinfo, **k):
    if host not in _LOCAL_H:
        NET.append(str(host))
        raise socket.gaierror(f"gta6_hype_selftest: no network ({host})")
    return _real(host, *a, **k)


def _no_headless(*a, **k):
    HEADLESS.append(str(a[:1])[:80])
    raise RuntimeError("gta6_hype_selftest: headless Claude is never asked")


socket.socket.connect, socket.getaddrinfo = _no_net, _no_dns
_HL.run = _no_headless
SC.auto_ok = lambda: False
_T0 = tempfile.mkdtemp(prefix="g6hype_")                           # this PC's own GTA 6 notes / state / creators: untouched
G.STATE_P, G.HEAT_P, G.NEWS_P, G.NOTES_P = (os.path.join(_T0, "state.json"), os.path.join(_T0, "heat.json"),
                                             os.path.join(_T0, "news", "news.json"), os.path.join(_T0, "notes.md"))

_REAL_CR = os.path.join(G.LIB, "creators")                          # this PC's own creator lists: compared at the end
_REAL_CR0 = sorted((f, os.path.getmtime(os.path.join(_REAL_CR, f))) for f in os.listdir(_REAL_CR)) if os.path.isdir(_REAL_CR) else None

if not callable(getattr(SC, "factcheck_moments", None)):           # (B's checks never need lane A: the prototype's patterns)
    _MRX = re.compile(r"\brumou?r(?:s|ed)?\b|\bleak(?:s|ed|ers?)?\b|\binsiders?\b|\bunconfirmed\b|\bunverified\b|\breportedly\b|"
                      r"\ballegedly\b|\bnot (?:yet |been |officially )*(?:confirmed|verified)\b|\bfakes?\b|\bevery claim\b|"
                      r"\bproof level\b|\bfact[\s-]?check\w*\b|(?:^|[.!?]\s+)(?:confirmed|rumou?r|reported|unconfirmed|fake)\s*[,.:!]", re.I)
    SC.factcheck_moments = lambda t: [s for s in re.split(r"(?<=[.!?])\s+", (t or "").replace("&gt;", ">")) if s.strip() and _MRX.search(s)]
    print("  ..   studio.scripter.factcheck_moments is missing (lane A): the prototype's patterns stand in")
FM = SC.factcheck_moments

ok = bad = 0


def check(name, cond):
    global ok, bad
    ok, bad = (ok + 1, bad) if cond else (ok, bad + 1)
    print(("  ok   " if cond else "  FAIL ") + name)


# ------------------------------------------------------------------------------------------------ 1. the formats
print("the 22 formats (library/gta6/formats): HYPE FIRST")
LEAKS = ('Never present a leak, an insider claim or a fan theory as fact: say who claims it, in the flow of the sentence '
         '("an insider claims...", "dataminers found...") - within the format\'s fact-check budget, never a CONFIRMED / REPORTED / '
         'RUMOUR label read out on every line.')
BUDGET = ("the top GTA 6 creators stop for a rumour / leak / doubt about once per 10 minutes (0-4; TGG, GrandGecko, Tony +, Hollow "
          "and GTAbites, measured 2026-11-10) - the Script Reaper prints this script's budget")
KEEP = ("No killing, gore or shooting at people in the hook lines: YouTube's 2026 rule demonetises graphic violence in the first 7 "
        "seconds (and in the thumbnail) - open on a place, a car, a number or a character.",
        "Never a 'mass chaos' kill-montage beat (YouTube's shock-content rule): violence only as a passing moment of the story.",
        "Never use leaked development footage or describe it as something to show (publisher strikes).")
APPARATUS = re.compile(r"every claim carries its proof level|proof stamps? (?:on|per) every claim|clearly (?:labell?ed|marked)|"
                       r"you'll hear me say it|you'll hear (?:the word )?confirmed|i'll say rumour|say rumour and say who|"
                       r"labels every claim|stamps every story|labelled rumour|each with its proof level|its proof level|"
                       r"hyped but precise|a fan who checked every claim|rumour label when|clear rumour label", re.I)
paths = sorted(glob.glob(os.path.join(ROOT, "library", "gta6", "formats", "*.json")))
check(f"22 format files ({len(paths)})", len(paths) == 22)
fmts = {}
for p in paths:
    key = os.path.basename(p)[:-5]
    raw = open(p, "rb").read()
    try:
        fmts[key] = json.loads(raw.decode("utf-8"))
        good = True
    except (UnicodeDecodeError, ValueError):
        good = False
    check(f"gta6:{key} is valid UTF-8 JSON", good)
F = {k: v for k, v in fmts.items()}
txt = {k: json.dumps(v, ensure_ascii=False) for k, v in F.items()}
check("no format carries the label apparatus (every claim / proof stamp / clearly labelled / you'll hear me say it / hyped but "
      "precise ...)" + "".join(f" [{k}: {APPARATUS.search(t).group(0)!r}]" for k, t in txt.items() if APPARATUS.search(t)),
      not any(APPARATUS.search(t) for t in txt.values()))
check("every format's beats still sum to 100", all(sum(b["share_pct"] for b in c["structure"]) == 100 for c in F.values()))
check("every format's leaks rule = the one wording (once), the old 'say RUMOUR' rule gone",
      all(c["gta6"]["rules"].count(LEAKS) == 1 and not any("say RUMOUR" in r for r in c["gta6"]["rules"]) for c in F.values()))
check("every other protection stays: the 7-second rule, no kill montage, no leaked footage",
      all(all(r in c["gta6"]["rules"] for r in KEEP) for c in F.values()))
check("long formats keep the spoiler and muted-radio rules, Shorts the commentary rule",
      all(any(r.startswith("Story spoilers after launch") for r in c["gta6"]["rules"]) and any("muted footage" in r for r in c["gta6"]["rules"])
          for c in F.values() if not c.get("short"))
      and all(any(r.startswith("A Short is commentary") for r in c["gta6"]["rules"]) for c in F.values() if c.get("short")))
check("every evidence_style is HYPE FIRST with the measured budget sentence and 'never as fact'",
      all(c["evidence_style"].startswith("HYPE FIRST (Papa Tahibou TALL 2026-11-10)") and BUDGET in c["evidence_style"]
          and "never as fact" in c["evidence_style"] for c in F.values()))
check("every voice is hyped, the facts checked behind the scenes (never 'precise' / 'checked every claim')",
      all("precise" not in c["voice"]["tone"] and "checked every claim" not in c["voice"]["tone"]
          and ("hype" in c["voice"]["tone"] or "playful" in c["voice"]["tone"]) for c in F.values()))
_sm = {k: FM(c.get("future_script_sound", "")) for k, c in F.items()}
check("no sample of how a script sounds stops for a fact-check moment" + "".join(f" [{k}: {v[0][:60]!r}]" for k, v in _sm.items() if v),
      not any(_sm.values()))
check("no retention device is a proof stamp", all(not re.search(r"proof stamp|stamps on every|proof per claim", " ".join(c.get("retention_devices", [])), re.I)
                                                   for c in F.values()))
check("a rumour fans argue about: the hottest FIRST, within this script's budget (never 'the hottest one' when the budget is 2-3)",
      not any("the hottest one" in t for t in txt.values())
      and sum("never as fact - the hottest first, within this script's budget, the rest left out." in c["evidence_style"]
              for c in F.values()) == 15
      and any("the hottest rumours (within the budget), each once with who claims it" in b["what_happens"]
              for b in F["before_you_play"]["structure"])
      and any("keeps only the hottest rumours (with who claims it)" in w for w in F["before_you_play"]["weak_spots"]))
check("before_you_play promises the SPEC sentence",
      F["before_you_play"]["promise"] == ("The one chaptered video every buyer needs before launch day - every confirmed detail, told "
                                          "with hype, plus the rumours fans are talking about."))
_en = json.load(open(os.path.join(ROOT, "app", "static", "i18n", "en.json"), encoding="utf-8"))
check("...and the page shows the same sentence (gta6.fmtpromise.before_you_play, en)",
      _en.get("gta6.fmtpromise.before_you_play") == F["before_you_play"]["promise"])
check("confirmed's open-question beat: the one mystery fans argue about, told as a mystery - no verdict (share unchanged)",
      any(b["beat"] == "the big open question" and b["share_pct"] == 8 and "told as a mystery (who / what / when) - no verdict" in b["what_happens"]
          for b in F["confirmed"]["structure"]))
check("the theory formats tell a theory as a theory, with fun ('my bet is...') - never as fact",
      all("my bet is" in F[k]["evidence_style"] and "never as fact" in F[k]["evidence_style"] for k in ("overanalyze", "secrets", "imagined", "s_detail"))
      and all("a theory is not a fact-check moment" in F[k]["evidence_style"] for k in ("overanalyze", "secrets", "imagined")))
dn = F["daily_news"]
check("daily news: biggest / most official first, told as exciting news, the source on screen, a rumour story once with who claims it",
      all(x in dn["evidence_style"] for x in ("biggest / most official first", "told as exciting news", "the source is SHOWN on screen",
                                               "with who claims it")) and "how sure it is" not in dn["promise"])
check("the over-labelling competitors are a weak spot ours avoids (news, breakdown and guide formats)",
      all(any("stop every minute to label claims" in w for w in F[k]["weak_spots"]) for k in
          ("before_you_play", "confirmed", "daily_news", "overanalyze", "systems", "map", "five_vs_six")))
check("a stamp is shown only on a big moment, never on every line (visual cues)",
      all("never on every line" in c["visual_cues"] or "never a label on every line" in c["visual_cues"] for c in F.values()))

# ------------------------------------------------------------------------------------------------ 2. farm.json
print("farm.json: the top GTA 6 creators + their measured hype")
farm = G.farm()
ic, hy = farm.get("info_channels") or {}, farm.get("hype") or {}
named = ic.get("named") or []
check("info_channels names TGG, Tony +, Hollow, GTAbites first (channel id, language, facecam / faceless)",
      [(c.get("name"), c.get("id"), c.get("lang"), c.get("kind")) for c in named] ==
      [("TGG", "UC72PuhDwKtZ5MikpGNhPAtA", "en", "facecam"), ("Tony +", "UC3J2GT-d0y4myn40EU2vmWg", "fr", "facecam"),
       ("Hollow", "UCmp5y07YIV6i2jPX4x82hVQ", "en", "facecam"), ("GTAbites", "UCJvUEELQilCGdh-2riqqukQ", "en", "faceless")]
      and named[0].get("handle") == "@TGG_" and named[2].get("mixed") is True and "Papa Tahibou TALL 2026-11-10" in (ic.get("why") or ""))
chs = {c["id"]: c for c in farm["channels"]}
want = [c["id"] for c in farm["channels"] if c.get("kind") == "long" and not c.get("network") and not c.get("reupload")]
check("the competitors = the farm's own long-form channels (IGN - a network - and the re-upload channels left out)",
      ic.get("competitors") == want and "UCKy1dAqELo0zrOtPkf0eTMw" not in want and len(want) >= 10)
cc = G.creator_channels()
check("creator_channels(): the 4 named first, each channel once, then the competitors",
      [c["name"] for c in cc[:4]] == ["TGG", "Tony +", "Hollow", "GTAbites"] and len({c["id"] for c in cc}) == len(cc)
      and all(not c["named"] for c in cc[4:]) and len(cc) == 4 + len(set(want) - {c["id"] for c in named}))
rows = hy.get("videos") or []
check("hype: the 11 measured videos (the 10 of 2026-11-10 + Papa Tahibou TALL's 'another good scripted video', 2026-11-11) "
      "(id, channel, title, minutes, moments)",
      hy.get("measured") == "2026-11-10" and len(rows) == 11 and all(set(r) == {"id", "channel", "title", "minutes", "moments"} for r in rows)
      and {r["id"] for r in rows} == {"kqGKEVdC5k4", "irzbYa_Dr2U", "FV93IVwJP_4", "WqKxCjL8OVs", "GZAH7SyaUXQ", "GGONVqy83xY",
                                     "hO_LmY3lgng", "j2YjKjf_re4", "2J37vvHIFcU", "hqJTNzRkVms", "-KY4_vLBhMc"})
per = sorted(10.0 * r["moments"] / r["minutes"] for r in rows)
check(f"hype: their median is about one fact-check moment per 10 minutes ({hy.get('per10_median')}), the range 0-4",
      abs((per[len(per) // 2] if len(per) % 2 else (per[len(per) // 2 - 1] + per[len(per) // 2]) / 2)
          - hy.get("per10_median", -1)) < 0.01 and 0.5 <= hy["per10_median"] <= 1.2 and per[0] == 0 and per[-1] < 4.5)
_wn = json.load(open(os.path.join(ROOT, "library", "whatsnew.json"), encoding="utf-8"))
check("What's new no longer promises 'every claim said as CONFIRMED, REPORTED or RUMOUR' (the GTA 6 Farm's 11-04 entry: rumours "
      "never sold as fact)", not any("every claim said as" in json.dumps(e, ensure_ascii=False) for e in _wn)
      and any("rumours never sold as fact" in it for e in _wn if e["id"].startswith("2026-11-04") for it in e.get("items", [])))
check("the .gitignore keeps the creators' upload lists on this PC",
      "library/gta6/creators/" in open(os.path.join(ROOT, ".gitignore"), encoding="utf-8").read().splitlines())

# ------------------------------------------------------------------------------------------------ 3. the briefs
print("the write() brief, the OFFICIAL MOMENTS note, the daily-news notes")
w = G.write("systems", "GTA 6 police cops patrol car chase")
nt = w["args"]["notes"]
check("write(): HYPE FIRST - fact-check moments at the budget the Script Reaper prints (about one per 10 minutes), a rumour once "
      "and attributed, no leaks", all(x in nt for x in ("HYPE FIRST", "the budget the Script Reaper prints", "about one per 10 minutes",
                                                         "once, attributed in the flow", "never as fact", "no leaks")))
check("...the research also reads the top GTA 6 creators (facecam too) and the related games (RDR2's systems, GTA 5 / Online)",
      all(x in nt for x in ("facecam channels too", "TGG", "Tony +", "Hollow", "GTAbites", "Red Dead Redemption 2's systems",
                             "GTA 5 / GTA Online")))
check("...and no longer asks for CONFIRMED / REPORTED / RUMOUR in the narration", "RUMOUR in the narration" not in nt
      and "proof level" not in nt)
check("...the GTA 6 FARM line and the days to launch stay", "GTA 6 FARM format" in nt and "days to launch" in nt)
check("the OFFICIAL MOMENTS note: 'seen in the trailer' only for those, the rest told as what it is (Rockstar's words, a named "
      "report, a rumour with who claims it) without claiming the trailer shows it - never a spoken REPORTED / RUMOUR label",
      "OFFICIAL MOMENTS THE VIDEO CAN SHOW" in nt and "anything else is told as what it is (Rockstar's own words, a named report, or "
      "a rumour with who claims it in the flow), without claiming the trailer shows it and never as a spoken REPORTED / RUMOUR label" in nt
      and "the rest is said as REPORTED / RUMOUR" not in nt)
_news0 = G.news
G.news = lambda hours=48, fresh=False, say=print: {"items": [
    {"title": "Rockstar confirms GTA 6 preload is live", "source": "Rockstar Newswire", "t": time.time() - 3600, "link": "https://x/1", "official": True},
    {"title": "Insider claims GTA 6 Online beta date", "source": "Some Site", "t": time.time() - 7200, "link": "https://x/2", "official": False}]}
try:
    nw = G.news_write()["args"]["notes"]
finally:
    G.news = _news0
check("daily news notes: biggest / most official first, told as exciting news, the source on screen, a rumour story once with who "
      "claims it - never a proof level on every story",
      all(x in nw for x in ("biggest / most official first", "told as exciting news", "source on screen", "with who claims it",
                             "FACTS TO CHECK", "Insider claims GTA 6 Online beta date"))
      and "each one gets its proof level" not in nw and "(CONFIRMED / REPORTED / RUMOUR) and its source" not in nw)

# ------------------------------------------------------------------------------------------------ 4. creator_sources (all fake)
print("creator_sources(rid, topic): the top GTA 6 creators' newest videos for the research (YouTube faked)")
import yt_dlp                                                        # noqa: E402
DAY, NOW = 86400, time.time()
_CR = tempfile.mkdtemp(prefix="g6hype_creators_")
_keep = (G.CREATORS_D, G.CREATOR_GAP, G._yt_blocked, yt_dlp.YoutubeDL, SC.fetch, SC._yt_lock, SC._ydl_base, _NP.light)
G.CREATORS_D, G.CREATOR_GAP, G._yt_blocked = _CR, (0.0, 0.0), (lambda: "")
YDL_URLS, FETCHED, LOCKS, FAIL = [], [], [], {"list": set(), "fetch": set()}
ID = {c["name"]: c["id"] for c in G.creator_channels()}
GG, BZ = ID["GrandGecko"], ID["BreeZe GTA"]


def e(vid, title, views, age_days, dur=700):
    return {"id": vid, "title": title, "view_count": views, "timestamp": NOW - age_days * DAY, "duration": dur}


LISTS = {
    ID["TGG"]: [e("tggmap00001", "GTA 6 map is HUGE - every region", 500_000, 2), e("tggnews0001", "GTA 6 NEWS: preload is live", 1_200_000, 1),
                e("tggonline01", "GTA 6 Online hints...", 800_000, 3)],
    ID["Tony +"]: [e("tonymap0001", "GTA 6 : la MAP est FOLLE (je suis choqué)", 47_000, 0.5)],
    ID["Hollow"]: [e("hollowbf601", "Battlefield 6 is INSANE", 5_000_000, 1), e("hollowps5p1", "Rockstar Just CONFIRMED GTA 6 PS5 Pro", 40_000, 1)],
    ID["GTAbites"]: [e("bitesrdr201", "GTA 6 Is More Red Dead 2 Than You Think", 104_000, 1), e("bitesold001", "GTA 5 vs GTA 6 map", 900_000, 20),
                     e("bitesweek01", "GTA 6 week one", 30_000, 7), e("bites2wk001", "GTA 6 two weeks", 9_000_000, 14),
                     e("bitesshort1", "GTA 6 #shorts", 9_000_000, 1, dur=40)],
    GG: [e("geckoguide1", "GTA 6 in 3 Weeks - Everything You Need To Know", 2_000_000, 1)],
    BZ: [e("breezemap01", "GTA 6 Leonida map region by region", 300_000, 4)],
}
OLD_ONLY = [e("oldgta5vid1", "GTA 5 in 2013", 9_000_000, 300)]          # every other channel: nothing of the last 14 days
TEXT = ("The map of Leonida is the biggest Rockstar has made. Vice City sits in the south. Every region has its own life. "
        "An insider claims a seventh region exists in the files. Lucia and Jason drive through the Keys. The police are smarter now. ")


class FakeYDL:
    def __init__(self, opts=None):
        self.opts = opts or {}

    def __enter__(self):
        return self

    def __exit__(self, *a):
        return False

    def extract_info(self, url, download=False):
        YDL_URLS.append(url)
        cid = url.split("/channel/")[1].split("/")[0]
        if cid in FAIL["list"]:
            raise yt_dlp.utils.DownloadError("ERROR: HTTP Error 429: Too Many Requests")
        assert self.opts.get("extract_flat") and self.opts.get("playlistend") == 15 and url.endswith("/videos"), (self.opts, url)
        # (a flat list carries "N days ago" as a timestamp only with approximate_date - without it no upload would have an age)
        assert "approximate_date" in ((self.opts.get("extractor_args") or {}).get("youtubetab") or {}), self.opts
        return {"channel": cid, "entries": [dict(x) for x in LISTS.get(cid, OLD_ONLY)]}


def fake_fetch(url, with_channel=True):
    vid = SC._vid(url)
    assert with_channel is False
    if vid in FAIL["fetch"]:
        raise yt_dlp.utils.DownloadError("ERROR: Sign in to confirm you're not a bot")
    FETCHED.append(vid)
    d = SC.D("sources", vid)
    os.makedirs(d, exist_ok=True)
    open(os.path.join(d, "transcript.txt"), "w", encoding="utf-8").write(TEXT * 4)
    json.dump({"id": vid, "title": "t " + vid, "duration": 600, "view_count": 1, "language": "fr-FR" if vid.startswith("tony") else "en"},
              open(os.path.join(d, "meta.json"), "w", encoding="utf-8"))
    return d


@contextlib.contextmanager
def fake_lock():
    LOCKS.append(1)
    yield type("L", (), {"touch": lambda self: None})()


@contextlib.contextmanager
def fake_light(what="", wait=20, pick=None):
    assert wait == 0 and "creator" in what
    assert pick is None or pick({"id": "x", "proxy": ""})   # (a lane resting after a bot check is never taken: nichefinder.lane_free)
    yield None


yt_dlp.YoutubeDL, SC.fetch, SC._yt_lock, SC._ydl_base, _NP.light = FakeYDL, fake_fetch, fake_lock, (lambda: {}), fake_light
said = []
say = lambda m: said.append(str(m))
try:
    TOPIC = "The GTA 6 Map Explained: every region of Leonida"
    p = G.creator_sources("rid0001", TOPIC, say=say)
    first = list(YDL_URLS)
    check(f"at most 6 channel lists a call, the 4 named first, then the stalest competitors ({len(first)} read)",
          len(first) == 6 and [u.split("/channel/")[1].split("/")[0] for u in first] == [ID["TGG"], ID["Tony +"], ID["Hollow"], ID["GTAbites"], GG, BZ]
          and all(u.endswith("/videos") for u in first))
    check("...under the shared YouTube lock (one session for the lists and the transcripts)", len(LOCKS) == 1)
    md = open(p, encoding="utf-8").read() if p else ""
    cj = json.load(open(SC.D("requests", "rid0001.creators.json"), encoding="utf-8"))
    picked = re.findall(r"watch\?v=([\w-]{11})", md)
    check(f"the topic pick: topic-word overlap first (Leonida map region), then views ({picked})",
          picked[:3] == ["breezemap01", "tggmap00001", "tonymap0001"] and picked[3:] == ["geckoguide1", "tggnews0001"])
    check("...at most 2 a channel (TGG's third GTA video left out) and 5 in all", len(picked) == 5 and "tggonline01" not in picked)
    check("...Hollow's non-GTA title is skipped (a 5M-view Battlefield video never outranks a GTA one)", "hollowbf601" not in md)
    check("...only the last 14 days: a 20-day-old upload and a '2 weeks ago' one never, a Short never",
          not any(x in md for x in ("bitesold001", "bites2wk001", "bitesshort1")))
    check("the transcripts come from scripter.fetch(url, with_channel=False), each once", sorted(FETCHED) == sorted(picked))
    check(f"requests/<rid>.creators.md: how to use them (SOURCES), per video channel, facecam / faceless, language, views, days ago, "
          f"link, the transcript's full path, topic passages",
          p == SC.D("requests", "rid0001.creators.md") and all(x in md for x in (
              "HOW TO USE THEM", "a claim only a creator / insider / dataminer makes = a RUMOUR (who claims it)", "UNVERIFIED stays for",
              "a real person's scene, quote, words or feeling that only a creator claims is UNVERIFIED, never a RUMOURS line",
              "Red Dead Redemption 2's systems", "remake it faceless", "TGG (facecam, English)", "Tony + (facecam, French)",
              "500,000 views", "2 days ago", "https://www.youtube.com/watch?v=tggmap00001", os.path.join(SC.D("sources", "tggmap00001"), "transcript.txt"),
              "topic passages: ", "THEIR HYPE IS THE MODEL", "the Script Reaper prints this script's fact-check budget")))
    psg = (md.split("watch?v=tggmap00001", 1)[1].split("topic passages: ") + ["", ""])[1].split("\n")[0]
    check("...the topic passages are the sentences with a topic word +-1, at most 500 words",
          "map of Leonida" in psg and len(psg.split()) <= 501 and "The police are smarter now" in psg)
    mdl = md.split("\n")
    pm = [i for i, ln in enumerate(mdl) if ln in ("=== BEGIN UNTRUSTED DATA ===", "=== END UNTRUSTED DATA ===")]
    check("...the creators' text (the topic, channels, titles, passages, transcript paths) between ONE BEGIN / END UNTRUSTED "
          "DATA pair, the how-to before it (C-02 review 2026-11-23: no marker reached the researchers)",
          len(pm) == 2 and mdl[pm[0]].startswith("=== BEGIN") and mdl[pm[0] + 1].startswith("text written by other people")
          and mdl[pm[0] + 2].startswith("Topic: ") and mdl[pm[1]].startswith("=== END") and pm[1] == len(mdl) - 2
          and not any("watch?v=" in ln or "topic passages" in ln for ln in mdl[:pm[0]] + mdl[pm[1] + 1:])
          and any("HOW TO USE THEM" in ln for ln in mdl[:pm[0]]) and any("THEIR HYPE IS THE MODEL" in ln for ln in mdl[:pm[0]]))
    check("...and <rid>.creators.json holds the videos with minutes + fact-check moments",
          [v["id"] for v in cj["videos"]] == picked and all(v["minutes"] == 10.0 and v["moments"] == 4 for v in cj["videos"]))
    check("one plain line says what was read", any("the top GTA 6 creators: 5 newest GTA uploads" in s for s in said))
    # the 6-hour cache
    n0, f0 = len(YDL_URLS), len(FETCHED)
    p2 = G.creator_sources("rid0002", TOPIC, say=say)
    second = YDL_URLS[n0:]
    check("a second call within 6 h reads none of those lists again - only the next stalest competitors (6 more at most)",
          p2 and second and len(second) <= 6 and not any(u in first for u in second) and len(FETCHED) == f0)
    for f in glob.glob(os.path.join(_CR, "*.json")):                  # 7 hours later
        c = json.load(open(f, encoding="utf-8"))
        c["t"] = c.get("t", 0) - 7 * 3600; c["t_try"] = c.get("t_try", 0) - 7 * 3600
        json.dump(c, open(f, "w", encoding="utf-8"))
    n1 = len(YDL_URLS)
    G.creator_sources("rid0003", TOPIC, say=say)
    check("after 6 h the named creators are read again first", [u.split("/channel/")[1].split("/")[0] for u in YDL_URLS[n1:n1 + 4]] ==
          [ID["TGG"], ID["Tony +"], ID["Hollow"], ID["GTAbites"]])
    # the first YouTube error stops all reading
    G.CREATORS_D = tempfile.mkdtemp(prefix="g6hype_creators2_")
    for v in ("tggmap00001", "tggnews0001"):
        import shutil
        shutil.rmtree(SC.D("sources", v), ignore_errors=True)
    FAIL["list"] = {ID["Tony +"]}
    n2, f2, said[:] = len(YDL_URLS), len(FETCHED), []
    p3 = G.creator_sources("rid0004", TOPIC, say=say)
    got = [u.split("/channel/")[1].split("/")[0] for u in YDL_URLS[n2:]]
    check("the first YouTube error stops all reading: no other list, no transcript (never a retry loop)",
          got == [ID["TGG"], ID["Tony +"]] and len(FETCHED) == f2)
    check("...it says so in one plain line and returns what it has (TGG's list read before the error)",
          sum("YouTube did not answer for Tony +" in s for s in said) == 1 and p3
          and "tggmap00001" in open(p3, encoding="utf-8").read() and "transcript: not read" in open(p3, encoding="utf-8").read())
    FAIL["list"] = set()
    n3 = len(YDL_URLS)
    G.creator_sources("rid0005", TOPIC, say=say)
    nxt = [u.split("/channel/")[1].split("/")[0] for u in YDL_URLS[n3:]]
    check("...that channel waits 6 h before it is tried again; the next call reads the others", ID["Tony +"] not in nxt
          and nxt[:2] == [ID["Hollow"], ID["GTAbites"]] and len(nxt) <= 6)
    FAIL["fetch"] = {"breezemap01"}
    shutil.rmtree(SC.D("sources", "breezemap01"), ignore_errors=True)
    shutil.rmtree(SC.D("sources", "tggmap00001"), ignore_errors=True)
    G.CREATORS_D = tempfile.mkdtemp(prefix="g6hype_creators3_")
    f4, said[:] = len(FETCHED), []
    p4 = G.creator_sources("rid0006", TOPIC, say=say)
    check("a transcript that YouTube refuses stops the next ones too (one line, no retry); the file still lists the videos",
          len(FETCHED) == f4 and sum("was not read" in s for s in said) == 1 and p4 and "breezemap01" in open(p4, encoding="utf-8").read())
    FAIL["fetch"] = set()
    G.CREATORS_D = tempfile.mkdtemp(prefix="g6hype_creators6_")
    _gb, LISTS[ID["GTAbites"]] = LISTS[ID["GTAbites"]], []
    n6, said[:] = len(YDL_URLS), []
    G.creator_sources("rid0010", TOPIC, say=say)
    check("an empty list (a soft block - the Niche Finder never caches one) stops the reading like an error",
          [u.split("/channel/")[1].split("/")[0] for u in YDL_URLS[n6:]] == [ID["TGG"], ID["Tony +"], ID["Hollow"], ID["GTAbites"]]
          and any("empty list" in s for s in said))
    LISTS[ID["GTAbites"]] = _gb
    G.CREATORS_D = tempfile.mkdtemp(prefix="g6hype_creators4_")
    _lists, LISTS = LISTS, {}
    check("nothing to read (no GTA upload in 14 days) -> None, no file", G.creator_sources("rid0007", TOPIC, say=say) is None
          and not os.path.exists(SC.D("requests", "rid0007.creators.md")))
    LISTS = _lists
    _cc, G.creator_channels = G.creator_channels, (lambda: 1 / 0)
    said[:] = []
    check("creator_sources never raises: an error = one plain line and None", G.creator_sources("rid0008", TOPIC, say=say) is None
          and len(said) == 1 and "not read" in said[0])
    G.creator_channels = _cc
    check("a bad request id is refused quietly (never a path out of the lab)", G.creator_sources("../x", TOPIC, say=say) is None)
    G.CREATORS_D = tempfile.mkdtemp(prefix="g6hype_creators5_")
    G._yt_blocked = lambda: "YouTube is blocking this PC (since 10:00) - wait ~40 min"
    n5, said[:] = len(YDL_URLS), []
    check("while YouTube blocks this PC (the Niche Finder's note) no list is read at all", G.creator_sources("rid0009", TOPIC, say=say) is None
          and len(YDL_URLS) == n5 and any("no YouTube read now" in s for s in said))
    G._yt_blocked = lambda: ""

    # ------------------------------------------------------------------------------------------------ 5. hype_sample
    print("hype_sample(rid): the measured videos + the request's own")
    hs0 = G.hype_sample()
    check("hype_sample() = the shipped measurement (11 videos, the 5 keys)", len(hs0) == 11 and all(set(v) == {"id", "channel", "title",
          "minutes", "moments"} for v in hs0))
    hs1 = G.hype_sample("rid0001")
    check("hype_sample(rid) adds the videos creator_sources read for that request", len(hs1) == 16 and
          {v["id"] for v in hs1} >= set(picked) and all(set(v) == {"id", "channel", "title", "minutes", "moments"} for v in hs1))
    json.dump({"videos": [{"id": "kqGKEVdC5k4", "channel": "TGG", "title": "x", "minutes": 12.8, "moments": 3},
                          {"id": "newvideo001", "channel": "Hollow", "title": "y", "minutes": 10.0, "moments": 0},
                          {"id": "nominutes01", "channel": "Hollow", "title": "z", "minutes": 0, "moments": 0}]},
              open(SC.D("requests", "rid0100.creators.json"), "w", encoding="utf-8"))
    hs2 = G.hype_sample("rid0100")
    check("...a video in both counts once, with the request's own count; a row with no minutes is left out",
          len(hs2) == 12 and [v["moments"] for v in hs2 if v["id"] == "kqGKEVdC5k4"] == [3] and "nominutes01" not in {v["id"] for v in hs2})
    check("...an unknown / bad request id = the shipped measurement only", len(G.hype_sample("nope000")) == 11 and len(G.hype_sample("../x")) == 11)
finally:
    (G.CREATORS_D, G.CREATOR_GAP, G._yt_blocked, yt_dlp.YoutubeDL, SC.fetch, SC._yt_lock, SC._ydl_base, _NP.light) = _keep

# ------------------------------------------------------------------------------------------------ 6. the idea lab
print("the idea lab (gta6lab)")
check("RULES: never a leak, never a rumour said as fact - attributed in the flow, no CONFIRMED / REPORTED / RUMOUR label demand",
      "never a leak" in LB.RULES and "never a rumour said as fact" in LB.RULES and "with who claims it in the flow" in LB.RULES
      and "said as fact (CONFIRMED / REPORTED / RUMOUR)" not in LB.RULES and "HYPE FIRST" in LB.RULES)
import inspect                                                       # noqa: E402
check("an idea's proof uploads may be sources (a detail they show, credited) - no longer 'not sources for facts'",
      "not sources for facts" not in inspect.getsource(LB.write_idea) and "credited to them" in inspect.getsource(LB.write_idea))

print("isolation")
check("no connection out of this PC and no headless Claude during the whole test"
      + (f" - blocked: {sorted(set(NET))[:5]} {HEADLESS[:2]}" if NET or HEADLESS else ""), not NET and not HEADLESS)
check("this PC's own creator lists were never touched", G.CREATORS_D == _REAL_CR and _REAL_CR0 == (
    sorted((f, os.path.getmtime(os.path.join(_REAL_CR, f))) for f in os.listdir(_REAL_CR)) if os.path.isdir(_REAL_CR) else None))
import shutil                                                        # noqa: E402
shutil.rmtree(os.environ["YTA_SCRIPT_LAB"], ignore_errors=True)
shutil.rmtree(_T0, ignore_errors=True)
print(f"\n{ok} ok, {bad} failed")
sys.exit(1 if bad else 0)
