"""Download proxies -> a proxy's own YouTube login dropped by the member on the page (app/proxy_login_api.py -> netproxy.attach_cookies).
Why (2026-10-31): a member's Claude left that step to him ("you can do it in the studio") while the page only said "Give it to Claude".
2026-11-07 (Papa Tahibou TALL: "is there a box of cookies for each line?"): one box per proxy, numbered like the list, each with its own drop
zone, its own Test and its last test; an AdsPower proxy takes a dropped file too; the bell names the proxies still without a login.

  .venv\\Scripts\\python.exe tools\\proxy_login_selftest.py        -> "ALL OK (N checks)" or the first failed check

Everything runs in a temp folder: netproxy.ENV_FILE / LANE_DIR and the home cookies.txt are pointed there - the real .env, .lanes/ and
cookies.txt are never read for the lanes nor written. No network."""
import os as _yo, sys as _ys; _ys.path.insert(0, _yo.path.dirname(_yo.path.dirname(_yo.path.abspath(__file__))))  # licence: also when run by path
from yta_license import require as _yta_require; _yta_require()
import io, json, os, re, shutil, sys, tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
for k_ in ("YTA_PROXY", "YTA_PROXIES", "YTA_LANES_DIRECT", "YTA_MAX_LANES"):
    os.environ.pop(k_, None)                                           # only the temp .env below counts
TMP = tempfile.mkdtemp(prefix="yta_pxlogin_selftest_")
from studio import netproxy as NP                                      # noqa: E402
NP.ENV_FILE = os.path.join(TMP, ".env")
NP.LANE_DIR = os.path.join(TMP, ".lanes")
HOME = os.path.join(TMP, "cookies.txt")
NP.home_cookies = lambda: [HOME]
N = [0]


def ok(cond, what):
    N[0] += 1
    if not cond:
        shutil.rmtree(TMP, ignore_errors=True)
        raise SystemExit(f"FAILED: {what}")
    print(f"  ok  {what}")


def cookies(sid):
    return f"# Netscape HTTP Cookie File\n.youtube.com\tTRUE\t/\tTRUE\t0\tSID\t{sid}\n.youtube.com\tTRUE\t/\tTRUE\t0\t__Secure-3PSID\t{sid}x\n"


open(HOME, "w").write(cookies("homehomehome"))
open(NP.ENV_FILE, "w").write("YTA_PROXIES=http://alice:pw1@127.0.0.1:9101\nYTA_PROXIES=http://bob:pw2@127.0.0.1:9102\n"
                             "YTA_PROXIES=http://carol:pw3@127.0.0.1:9101\n")
from flask import Flask                                                # noqa: E402
from app import proxy_login_api as PL                                  # noqa: E402
fa = Flask("pxlogin_selftest")
fa.register_blueprint(PL.bp)
cl = fa.test_client()
H = {"X-Studio": "1"}


def key(n):
    return next((l["id"] for l in NP.lanes(every=True) if str(l["n"]) == str(n)), "")


def post(data, headers=H, with_key=True):
    if with_key and "key" not in data and str(data.get("lane", "")).isdigit():
        data = dict(data, key=key(data["lane"]))
    rv = cl.post("/api/proxy/login", data=data, headers=headers, content_type="multipart/form-data")
    return rv.status_code, (rv.get_json(silent=True) or {})


def lane(s, n):
    return next((l for l in s.get("lanes") or [] if str(l["n"]) == str(n)), {})


print("1. only the studio page")
c_, _ = post({"lane": "1", "file": (io.BytesIO(cookies("spare1").encode()), "c.txt")}, headers={})
ok(c_ == 403, "no X-Studio header (a form on another website): refused")
c_, _ = post({"lane": "1", "file": (io.BytesIO(cookies("spare1").encode()), "c.txt")}, headers=dict(H, Origin="https://evil.example"))
ok(c_ == 403, "another website's Origin: refused")
print("2. what is refused, in plain words")
c_, j_ = post({"lane": "x"})
ok(c_ == 400 and "Pick the proxy" in j_.get("error", ""), "no proxy picked")
c_, j_ = post({"lane": "1"})
ok(c_ == 400 and "cookies file" in j_.get("error", ""), "no file")
c_, j_ = post({"lane": "1", "file": (io.BytesIO(b"just some text"), "notes.txt")})
ok(c_ == 400 and "no YouTube login" in j_.get("error", ""), "a file without a YouTube login in it")
c_, j_ = post({"lane": "1", "file": (io.BytesIO(cookies("homehomehome").encode()), "copy_of_home.txt")})
ok(c_ == 400 and "Not added" in j_.get("error", "") and "homehomehome" not in json.dumps(j_), "a copy of the home cookies.txt "
   "(the member's 2 hours of bot checks): refused, and no cookie value in the answer")
c_, j_ = post({"lane": "9", "key": "px-000000000000", "file": (io.BytesIO(cookies("spare1").encode()), "c.txt")})
ok(c_ == 409 and "pick the proxy again" in j_.get("error", "") and j_.get("lanes"), "a proxy that does not exist (any more): "
   "pick again, with the fresh list")
c_, j_ = post({"lane": "1", "file": (io.BytesIO(cookies("spare1").encode()), "c.txt")}, with_key=False)
ok(c_ == 400 and "Pick the proxy" in j_.get("error", ""), "no key (the page always sends the proxy's key): refused")
c_, j_ = post({"lane": "1", "key": key(2), "file": (io.BytesIO(cookies("spare1").encode()), "c.txt")})
ok(c_ == 409 and not lane(j_, 1).get("cookies") and not lane(j_, 2).get("cookies") and len(j_.get("lanes") or []) == 3,
   "a page loaded before the proxies moved (lane 1 now holds another proxy): refused, nothing attached, the fresh list comes back")
c_, j_ = post({"lane": "1", "file": (io.BytesIO(b"x" * (PL.MAX_FILE + 10)), "big.txt")})
ok(c_ == 413 and "too big" in j_.get("error", ""), "a file far bigger than a cookies file")
ok(not [f for f in os.listdir(NP.LANE_DIR) if f.startswith("upload_")] if os.path.isdir(NP.LANE_DIR) else True,
   "a refused upload never stays in .lanes/")
print("3. added, shown, removed")
c_, j_ = post({"lane": "1", "file": (io.BytesIO(cookies("spare1").encode()), "www.youtube.com_cookies.txt")})
env = open(NP.ENV_FILE, encoding="utf-8").read()
kept = [f for f in os.listdir(NP.LANE_DIR) if f.startswith("cookies_")]
ok(c_ == 200 and lane(j_, 1).get("cookies") is True and not lane(j_, 2).get("cookies") and "login:" in env and len(kept) == 1
   and not [f for f in os.listdir(NP.LANE_DIR) if f.startswith("upload_")], "proxy 1 has its own login: copied to .lanes/, marked "
   "in .env, the upload itself gone; proxy 2 untouched")
ok("spare1" not in json.dumps(j_) and "pw1" not in json.dumps(j_) and "pw2" not in json.dumps(j_),
   "the answer holds no cookie value and no proxy password (masked lanes only)")
c_, j_ = post({"lane": "1", "off": "1"})
ok(c_ == 200 and lane(j_, 1).get("cookies") is False and not [f for f in os.listdir(NP.LANE_DIR) if f.startswith("cookies_")],
   "Remove its login: gone from the lane and from .lanes/")
LID = "Lparked0001"
os.makedirs(os.path.join(NP.LANE_DIR, "lost"), exist_ok=True)
open(os.path.join(NP.LANE_DIR, "lost", f"cookies_{LID}.txt"), "w").write(cookies("spare9"))
json.dump({LID: {"hp": NP._hp_text(NP._hp("http://alice:pw1@127.0.0.1:9101")), "was": 1, "at": __import__("time").time()}},
          open(os.path.join(NP.LANE_DIR, "lost", "lost.json"), "w"))
ok([x["lid"] for x in NP.lost_logins()] == [LID], "a parked login waits for a proxy on its host:port (lanes 1 and 3 have none)")
c_, j_ = post({"lane": "1", "file": (io.BytesIO(cookies("spare9").encode()), "www.youtube.com_cookies (2).txt")})
ok(c_ == 200 and lane(j_, 1).get("cookies") and not NP.lost_logins() and not j_.get("lost_login")
   and not os.path.isfile(os.path.join(NP.LANE_DIR, "lost", f"cookies_{LID}.txt")), "the same login dropped on the page (another copy "
   "of the file): the parked one is released - no notice asking to put it on proxy 3 as well, no stray copy")
post({"lane": "1", "off": "1"})
print("4. the page, the hints, the docs")
idx = open(os.path.join(ROOT, "app", "static", "index.html"), encoding="utf-8").read()
srv = open(os.path.join(ROOT, "app", "server.py"), encoding="utf-8").read()
ok('id="pxyLog"' in idx and 'id="pxyRows"' in idx and '"X-Studio":"1"' in idx and "/api/proxy/login" in idx and "pxyRows(s)" in idx
   and "from app.proxy_login_api import bp" in srv and "register_blueprint(_pxlogin_bp)" in srv,
   "the page: the proxy boxes under the list, the header, the route is registered")
ok("pxyLane" not in idx and 'l.source==="env"' not in idx and "PXNEXT" not in idx and '${ads?" disabled":""}' not in idx,
   "the old single list + one drop zone is gone (AdsPower proxies are no longer greyed out)")
ok('fd.append("key",key)' in idx and '!await ask(t("idx.pxy.login_remove_confirm"' in idx and '!await ask(t("idx.pxy.login_replace"' in idx
   and not re.search(r"(?<![\w$.])confirm\(", idx)
   and 't("idx.pxy.login_save_first")' in idx and 't("idx.pxy.login_removing")' in idx and "pxyTest1(key,1)" in idx
   and '["dragover","drop"].forEach(k=>document.addEventListener(k' in idx and 'ondrop="pxyLogDrop(event,this)"' in idx
   and 'data-k="${k}"' in idx and "pxyLog(el.dataset.k" in idx,
   "each box: the proxy's key sent, Remove / replace ask first (on the page: ask.js - the Claude app's Browser pane answers the "
   "browser's own confirm() \"no\" at once), an unsaved list is never wiped, its Test runs by itself after a drop, "
   "a file dropped next to a box never opens in the tab")
ok("JSON.stringify({test:true,key})" in idx and 'onclick="pxyTest1(this.dataset.k)"' in idx and 'PXBUSY="*"' in idx
   and 'tn("idx.pxy.test_all_ok"' in idx and 't("idx.pxy.test_all_bad"' in idx and 'th("idx.pxy.row_last"' in idx
   and 'd.get("key")' in srv and "NP.test(say=None, key=k)" in srv and '"missing"' in srv,
   "a Test button on every box (that proxy only) next to Test all; one test at a time; each box shows its last test")
ok('th("idx.pxy.row_proxy",{n})' in idx and 'th("idx.pxy.row_home")' in idx and 'th("idx.pxy.row_lane",{n:r.n})' in idx
   and 'r.used?"":th("idx.pxy.row_unused"' in idx, "boxes numbered like the list (Proxy 1 = its first line); the home internet is "
   "its own box; the lane number shows only when it differs; a proxy past YTA_MAX_LANES says it is not used now")
ok('data-i18n-html="idx.pxy.drop_login_here"' in idx and "give_claude_claude_console" not in idx and "the studio keeps its own copy" in idx
   and "Give a proxy its own YouTube login" not in idx, "the guide's step 5 = the drop on that proxy's own box; step 6: its Test")
KEYS = ["rows_title", "rows_note", "row_proxy", "row_home", "row_lane", "row_home_login", "row_has_login", "row_has_login_plain",
        "row_no_login", "row_same_home", "row_shared", "row_ads", "row_unused", "row_drop", "row_drop_replace", "row_test",
        "row_test_aria", "row_test_home_aria", "row_testing", "row_testing_home", "row_last", "row_untested", "row_moved",
        "login_off", "login_bad_file", "login_sending", "login_added", "login_added_wait", "login_removed", "drop_login_here",
        "login_save_first", "login_none", "login_remove_confirm", "login_replace", "login_removing", "test_all_bad"]
GONE = ["login_title", "login_lane", "login_drop", "login_note", "lane_has_login", "lane_no_login", "lane_adspower", "lane_line", "fix_broken"]
langs = {l_: json.load(open(os.path.join(ROOT, "app", "static", "i18n", f"{l_}.json"), encoding="utf-8"))
         for l_ in ("en", "de", "es", "pt-BR", "fr", "nl", "ar")}
ok(all(f"idx.pxy.{k}" in d and d[f"idx.pxy.{k}"].strip() for d in langs.values() for k in KEYS)
   and all(f"idx.pxy.test_all_ok.{f}" in d and f"bell.no_login_proxies.{f}" in d for d in langs.values() for f in ("one", "other"))
   and not any(f"idx.pxy.{k}" in d for d in langs.values() for k in GONE)
   and all("{n}" in d["idx.pxy.login_added"] and "{n}" in d["idx.pxy.row_drop"] and "{verdict}" in d["idx.pxy.row_last"]
           and "{list}" in d["bell.no_login_proxies.other"] for d in langs.values()),
   "its words in all 7 interface languages (same {n} / {verdict} / {list}); the old list's words are gone everywhere")
hint = NP._get_login(1)
ok("under Download proxies" in hint and "add this login to my proxy lane 1" in hint and "no chat needed" in hint and "Proxy 1's own box" in hint,
   "the hint for a proxy without a login: the drop on its own box first, the Claude console as the other way")
from tools._docs import docs_text                   # noqa: E402  CLAUDE.md + the .claude/skills (this part: the proxies-youtube skill)
cm = docs_text()
ok("proxy's own box" in cm and "one box per line" in cm and "/api/proxy/login" in cm and "never goes through a chat" in cm and "adspower use <id> --cookies" in cm
   and "test <lane n>" in cm, "the docs: each proxy's own box on the page, its own Test; nothing secret ever in a message")
wn = json.load(open(os.path.join(ROOT, "library", "whatsnew.json"), encoding="utf-8"))
e_ = next((e for e in wn if e.get("id") == "2026-10-31-proxy-login-drop"), {})
e2 = next((e for e in wn if e.get("id") == "2026-11-07-proxy-boxes"), {})
ok(e_ and e2 and all(e["title"].startswith(("New:", "Fix:")) and e.get("try") and not any(x in json.dumps(e) for x in (".py", "studio.", "/api/"))
                     for e in (e_, e2)), "What's new: both entries, plain words")

print("5. one box per proxy, its own Test (2026-11-07)")
import time                                                            # noqa: E402
rows = NP.lanes_status()["proxies"]
ok([r["line"] for r in rows] == [1, 2, 3] and [r["n"] for r in rows] == [1, 2, 3] and len({r["key"] for r in rows}) == 3
   and all(r["used"] and not r["cookies"] and r["test"] is None and not r["ads"] for r in rows),
   "one box per saved proxy, numbered like the list, its key; no login, no test yet")
c_, j_ = post({"lane": "2", "file": (io.BytesIO(cookies("spare2").encode()), "www.youtube.com_cookies.txt")})
r_ = {r["line"]: r for r in j_.get("proxies") or []}
ok(c_ == 200 and r_[2]["cookies"] and isinstance(r_[2]["login_at"], int) and abs(r_[2]["login_at"] - time.time()) < 300
   and not r_[1]["cookies"] and not r_[3]["cookies"] and "spare2" not in json.dumps(j_), "a file dropped on Proxy 2's box: its box says "
   "it has its own login and when it was added - the others untouched, no cookie value in the answer")
CALLS, BLOCK_OWN = [], [False]
_ip0, _yt0, _alive0 = NP._ip, NP._yt_check, NP._yt_alive
NP._ip = lambda p, alive=None: ("198.51.100.1" if not p else "203.0.113." + {"alice": "11", "bob": "12", "carol": "13", "dave": "14"}[
    re.search(r"//(\w+):", p).group(1)], 0.05)


def fake_yt(p, ck=""):
    CALLS.append((re.search(r"//(\w+):", p).group(1) if p else "home", bool(ck)))
    if "bob" in p and (not ck or BLOCK_OWN[0]):
        raise RuntimeError("ERROR: [youtube] aqz-KE-bpKQ: Sign in to confirm you're not a bot. Use --cookies-from-browser or --cookies")
    return 1080


NP._yt_check, NP._yt_alive = fake_yt, lambda p: True
try:
    res = NP.test(say=None, key=key(2))
    ok(res["ok"] and CALLS == [("bob", True)] and len(res["lanes"]) == 1 and res["lanes"][0]["key"] == key(2)
       and "(with this lane's own YouTube login)" in res["verdict"] and res["key"] == key(2),
       f"Test on Proxy 2's box: ONE YouTube check, through that proxy only, with its own login: {res['verdict']}")
    r_ = {r["line"]: r for r in NP.lanes_status()["proxies"]}
    ok(r_[2]["test"] and r_[2]["test"]["ok"] and r_[2]["test"]["verdict"] == res["verdict"] and isinstance(r_[2]["test"]["at"], int)
       and r_[1]["test"] is None and r_[3]["test"] is None and "pw2" not in json.dumps(NP._tests_read()),
       "its box keeps that result after a reload (.lanes/tests.json, masked - no password); the other boxes: not tested")
    del CALLS[:]
    miss = NP.test(say=None, key="px-000000000000")
    ok(miss.get("missing") and not miss["ok"] and not CALLS, "a proxy that is not saved any more: said, no YouTube call")
    r3 = NP.test(say=None, n=3)
    ok(r3["ok"] and CALLS == [("carol", False)] and "no YouTube login on this proxy yet" in r3["verdict"],
       "`test 3` (the console): that lane only; a proxy without a login works but is told to get one")
    BLOCK_OWN[0] = True
    r2 = NP.test(say=None, key=key(2))
    ok(not r2["ok"] and "even with its own YouTube login" in r2["verdict"] and "give this proxy its own YouTube login" not in r2["verdict"]
       and NP.is_block(r2["verdict"]), "a bot check on a proxy that HAS its own login: 'it may be logged out / export fresh cookies' - "
       "never 'give it its own login' (what a member saw after adding one)")
    BLOCK_OWN[0] = False
    c_, j_ = post({"lane": "2", "off": "1"})
    r_ = {r["line"]: r for r in j_.get("proxies") or []}
    ok(c_ == 200 and not r_[2]["cookies"] and r_[2]["test"] is None and r_[3]["test"],
       "Remove its login: Proxy 2's old test is forgotten (it tested the old login); Proxy 3's stays")
    r2 = NP.test(say=None, key=key(2))
    ok(not r2["ok"] and "give this proxy its own YouTube login" in r2["verdict"] and "even with" not in r2["verdict"],
       "the same bot check without a login: give it its own login")
    del CALLS[:]
    ra = NP.test(say=None)
    r_ = {r["line"]: r for r in NP.lanes_status()["proxies"]}
    ok(len(ra["lanes"]) == 3 and sorted(CALLS) == [("alice", False), ("bob", False), ("carol", False)]
       and all(r_[i]["test"] and r_[i]["test"]["verdict"] == ra["lanes"][i - 1]["verdict"] for i in (1, 2, 3))
       and [l["key"] for l in ra["lanes"]] == [key(1), key(2), key(3)], "Test all: every proxy once, and every box shows its own result")

    print("   a one-off empty answer from YouTube is no verdict (a member's bug report, 2026-11-07)")
    NP.YT_RETRY_S, ANS = 0, []

    def seq_yt(p, ck=""):
        CALLS.append((re.search(r"//(\w+):", p).group(1) if p else "home", bool(ck)))
        a_ = ANS.pop(0)
        NP._YTW.last = list(a_[1]) if isinstance(a_, tuple) else []
        return a_[0] if isinstance(a_, tuple) else a_
    NP._yt_check = seq_yt
    del CALLS[:]; ANS[:] = [0, 2160]
    r_ = NP.test(say=None, key=key(1))
    ok(r_["ok"] and len(CALLS) == 2 and any("asking once more" in x for x in r_["steps"]) and "datacenter" not in r_["verdict"],
       f"0p once, 2160p right after: it works (YouTube asked once more) - never 'a datacenter proxy': {r_['verdict'][:70]}")
    del CALLS[:]; ANS[:] = [0, 0]
    r_ = NP.test(say=None, key=key(1))
    ok(not r_["ok"] and len(CALLS) == 2 and "no video through this proxy, twice in a row" in r_["verdict"] and "datacenter" not in r_["verdict"]
       and "press Test again" in r_["verdict"] and "give it its own YouTube login" in r_["verdict"],
       "0p twice: an empty answer, 'press Test again' - not a datacenter verdict (no login yet: get one)")
    del CALLS[:]; ANS[:] = [360, 360]
    r_ = NP.test(say=None, key=key(1))
    ok(not r_["ok"] and "only gives 360p through this proxy, twice in a row" in r_["verdict"] and "ISP" in r_["verdict"] and NP.is_block(r_["verdict"]),
       "360p twice: YouTube treats the IP like a datacenter one (ISP proxies too) - still a block (the shared-login hint can follow)")
    del CALLS[:]; ANS[:] = [(0, ["[youtube] aqz-KE-bpKQ: n challenge solving failed: Some formats may be missing."]), 0]
    r_ = NP.test(say=None, key=key(1))
    ok(not r_["ok"] and "player check could not be solved" in r_["verdict"] and "not this proxy" in r_["verdict"],
       "no video because yt-dlp could not solve YouTube's player puzzle: said so - not the proxy's fault")
    NP._yt_check = fake_yt
    print("   the home internet as lane 1 + a proxy past YTA_MAX_LANES")
    env0 = open(NP.ENV_FILE, encoding="utf-8").read()
    open(NP.ENV_FILE, "w", encoding="utf-8").write(env0 + "YTA_LANES_DIRECT=1\nYTA_MAX_LANES=3\n")
    rows = NP.lanes_status()["proxies"]
    ok([(r["line"], r["n"], r["used"]) for r in rows] == [(None, 1, True), (1, 2, True), (2, 3, True), (3, 4, False)]
       and NP.line_of(2) == 1 and NP.line_of(4) == 3 and NP.line_of(1) is None,
       "with the home internet as lane 1 the first proxy is still 'Proxy 1' (lane 2) - Papa Tahibou TALL's 'no box says proxy 1'; the 3rd proxy "
       "is past YTA_MAX_LANES=3: its box is there, marked not used now")
    g3 = NP._get_login(3)
    ok("Proxy 2's own box" in g3 and "add this login to my proxy lane 3" in g3, "the hint names the BOX number for the page and the "
       f"LANE number for the console: {g3[-150:]}")
    c_, j_ = post({"lane": "4", "file": (io.BytesIO(cookies("spare4").encode()), "c.txt")})
    r_ = {r["line"]: r for r in j_.get("proxies") or [] if r["line"]}
    ok(c_ == 200 and r_[3]["cookies"] and not r_[3]["used"], "a login dropped on the proxy past the cap (Proxy 3, lane 4): kept for when it is used")
    del CALLS[:]
    r4 = NP.test(say=None, key=key(4))
    ok(r4["ok"] and CALLS == [("carol", True)], "Test on that box works too (it is saved, just not used now)")
    rh = NP.test(say=None, key="direct")
    ok("lanes" in rh and not rh.get("missing") and CALLS[-1] == ("home", False), "Test on 'Your own internet': the home connection's own check")
    post({"lane": "4", "off": "1"})
    open(NP.ENV_FILE, "w", encoding="utf-8").write(env0)

    print("   an AdsPower proxy takes a dropped file too")
    open(NP.ENV_FILE, "a", encoding="utf-8").write("YTA_PROXIES=http://dave:pw4@127.0.0.1:9104   # adspower:p777\n")
    ads = next(r for r in NP.lanes_status()["proxies"] if r["ads"])
    ok(ads["line"] == 4 and ads["ads"] == "p777" and not ads["cookies"], "the AdsPower proxy has its own box (Proxy 4, from profile p777)")
    c_, j_ = post({"lane": str(ads["n"]), "key": ads["key"], "file": (io.BytesIO(cookies("homehomehome").encode()), "c.txt")})
    ok(c_ == 400 and "Not added" in j_.get("error", ""), "the home account on it: refused as on any proxy")
    c_, j_ = post({"lane": str(ads["n"]), "key": ads["key"], "file": (io.BytesIO(cookies("spare7").encode()), "www.youtube.com_cookies.txt")})
    env = open(NP.ENV_FILE, encoding="utf-8").read()
    a_ = next(r for r in j_.get("proxies") or [] if r["ads"])
    ok(c_ == 200 and a_["cookies"] and "adspower:p777 cookies" in env and os.path.isfile(os.path.join(NP.LANE_DIR, "cookies_p777.txt"))
       and next(l for l in NP.lanes() if l["source"] == "adspower:p777")["cookies"], "dropped on its box: the profile's login file "
       "(the same one `adspower use --cookies` writes), its .env line marked - its downloads use it (before: greyed out, chat only)")
    c_, j_ = post({"lane": str(ads["n"]), "key": ads["key"], "off": "1"})
    env = open(NP.ENV_FILE, encoding="utf-8").read()
    ok(c_ == 200 and not next(r for r in j_.get("proxies") or [] if r["ads"])["cookies"] and "adspower:p777 cookies" not in env
       and "adspower:p777" in env and not os.path.isfile(os.path.join(NP.LANE_DIR, "cookies_p777.txt")),
       "Remove its login: the file and the mark go, the proxy stays an AdsPower lane")

    print("   the bell names the proxies still without a login")
    from studio import autopilot as AP                                 # noqa: E402
    post({"lane": "1", "file": (io.BytesIO(cookies("spare1").encode()), "c.txt")})
    nt = next((x for x in AP.notices() if x["id"] == "notice-proxy-lane-login-2026-10-25"), None)
    ok(nt and nt["proxies"] == [2, 3, 4] and AP._no_login_proxies() == [2, 3, 4] and "own box" in nt["text"],
       f"the reminder says WHICH proxies still need a login ({nt and nt['proxies']}) - Proxy 1 has one now - and points at their boxes")
    bell = open(os.path.join(ROOT, "app", "static", "bell.js"), encoding="utf-8").read()
    ok('tn("bell.no_login_proxies"' in bell and 'idx.pxy.row_proxy' in bell, "the bell shows that list in the member's language")
    post({"lane": "1", "off": "1"})
finally:
    NP._ip, NP._yt_check, NP._yt_alive = _ip0, _yt0, _alive0

shutil.rmtree(TMP, ignore_errors=True)
print(f"ALL OK ({N[0]} checks)")
