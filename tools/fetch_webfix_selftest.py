"""Selftest: the web fixes of members' reports (studio/fetch.py, 2026-11-07, 2026-11-09 + 2026-11-12) - a dry run, nothing leaves this PC.

    .venv\\Scripts\\python.exe tools\\fetch_webfix_selftest.py        -> "ALL OK (N checks)" or the first failed check

W0 website screenshots find the studio's headless Chrome on a Mac too (a member's report, 2026-11-09): fetch.CHROME's own line,
   run under a Mac's path rules (posixpath), is HyperFrames' Chrome folder - the old Windows-style one (backslashes after the ~)
   is never expanded there, so no website screenshot ever worked on a Mac and each one quietly became a picture search. On a
   model of a Mac's disk (HyperFrames' Apple Silicon build, no .exe) the real web_screenshot finds that Chrome and starts it,
   both ways with --use-mock-keychain (as HyperFrames' renders do: a Mac never asks for the keychain); no Chrome on a PC = no
   screenshot and no request, said once a run (never silently a photo instead); W2 fails - never skips - when the Chrome
   studio.preflight sees is not the one website screenshots use. W0 never starts a real Chrome.
W1 web_image never takes ANOTHER part of a numbered work: the GTA 5 cover for a GTA 6 line (its title / page / url says gta 5,
   gta-5, gta5, gtav, grand-theft-auto-v or Grand_Theft_Auto_V.png) is refused - also as the first (publisher-sorted) hit and as
   the only one - and named through log() (rejected.jsonl); GTA VI = GTA 6 = Grand Theft Auto VI pass. "Spider-Man" with NO
   number passes for "Spider-Man 2" (no number is not another number: the work's own page often leaves it out, and the old
   name-word rule still has to pass - for a name + number it asks for that number somewhere in the result), "Spider-Man 3" never.
   Episode IV / Part Two / Vol 1 5 (a comic database's issue 5) are part numbers; years (1900-2099), sizes (1080, 720, 4K,
   1920x1080) and a trailer's number never; a query naming no number refuses nothing. The Bing page and the picture are fakes.
W2 web_screenshot hides a site's cookie / consent notices before the capture - never a click on Accept / Reject - and lets a page
   the consent wall locked scroll again: a local page (127.0.0.1) with a consent tool's own banner (OneTrust's box), a
   Sourcepoint-style frame, an unnamed cookie dialog that comes a moment after the load, its dimming veil and overflow: hidden on
   html / body, rendered by the real web_screenshot in the studio's headless Chrome and its pixels counted; the page's own sticky
   header, its content, a cookie RECIPE, a sticky section whose aria-label names a consent vendor (onetrust.com's own product
   frame - hidden by a first version of the script, seen on the live site) and a sticky "most read" list whose headlines say
   consent stay. The plain way (no DevTools socket) still works - the notice shows there, which proves the page - and says so
   once; a page Chrome cannot open gives no screenshot (never its error page).
W3 web_screenshot waits until a page its scripts build SHOWS its content (bug report mwd4we5l, 2026-11-12: Rockstar's newswire
   through a member's proxies came out blank - its load event fires on an empty shell - and the shot got a photo): local pages
   (127.0.0.1) rendered by the real web_screenshot, their pixels counted, the wait's own end and time noted (never the whole
   shot's time: Chrome's start alone took 10-23 s on a busy PC). A shell that writes its article (500+ characters + a picture
   that comes 1.5 s later) 4.5 s after its load event is on the screenshot - its cookie banner's text is no content of the page;
   without the wait (the old way) the empty shell gave none; a plain page passes at its first look (a consent tool's box that is
   not shown takes nothing off its text); a picture page with little text is taken once its picture shows ("still"), long
   before the cap; a shell that never fills stops the wait at SHOT_CONTENT_S ("cap") and gives no screenshot; a newswire-like
   page (its menus first, its post a moment later, shown only once its big CSS background picture came 8 s after that - the
   live newswire does so) is taken WITH that picture (the wait ended on "text" 8+ s in: a wait without the big-picture rule
   captures before it); the same page through a lane slower than the wait (its picture 60 s late, its sidebar shows) gives NO
   screenshot - never the bars over an empty post; the site's header and menus there at the load event are no content (its
   article 6 s later is on the screenshot); menus in no header / nav and a post from a data request that answers 7 s late: the
   wait lets that request finish; a page under a loading screen that fades 6 s after the load event is taken without it; the
   site's bars over an empty screen (300+ KB: over the old 20 KB check) is no screenshot and its capture is not kept. W2's page
   (a see-through veil over it all) passes the wait at its first look. The look at the page only reads it (no click, no input
   event, nothing added to the page). The rechecks of 2026-11-12: a short page with its content on top (info.cern.ch's way: a
   heading, a line and 4 links - little detail) is kept, its whole page is on it; a bot check's page of the same shape
   (Cloudflare's challenge ids) is not; a page there at its load event whose big first-screen picture never answers is taken
   as it is after SHOT_PICS_PLAIN_S (never the cap, never dropped); a page whose own script opens a long poll after its article
   is taken SHOT_CALM_S after its text (never held until the poll ages out); a worker started from a blob (its requests' end
   never reaches the page) never holds the wait.
"""
import contextlib, functools, html as _html, http.server, inspect, io, json, os, shutil, socket, sys, tempfile, threading, time
import urllib.parse

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
os.chdir(ROOT)
for k in ("YTA_PROXY", "YTA_PROXIES", "http_proxy", "HTTP_PROXY", "https_proxy", "HTTPS_PROXY", "all_proxy", "ALL_PROXY"):
    os.environ.pop(k, None)                                     # the member's own settings never leak into the dry run
os.environ["NO_PROXY"] = os.environ["no_proxy"] = "127.0.0.1,localhost"   # (the local page: never through a system proxy)
os.environ["YTA_NO_GATE"] = "1"                                 # no SigLIP here
TMP = tempfile.mkdtemp(prefix="fetch_webfix_selftest_")
N = [0]


def ok(cond, what):
    N[0] += 1
    if not cond:
        raise SystemExit(f"FAILED: {what}")
    print(f"  ok  {what}")


from studio import commentary as CM, fetch, netproxy   # noqa: E402

netproxy.ENV_FILE, netproxy.LANE_DIR, netproxy.ROOT = os.path.join(TMP, ".env"), os.path.join(TMP, ".lanes"), TMP
open(netproxy.ENV_FILE, "w", encoding="utf-8").write("\n")


# ---------------------------------------------------------------------------------------------------- W0 Chrome on a Mac
def w0():
    print("W0 website screenshots find the studio's headless Chrome on a Mac too (bug report mw8uekgr, 2026-11-09)")
    import ast, posixpath, types
    src = inspect.getsource(fetch)
    line = next((ast.get_source_segment(src, n) for n in ast.parse(src).body if isinstance(n, ast.Assign)
                 and any(getattr(t, "id", None) == "CHROME" for t in n.targets)), None)
    ok(bool(line), "fetch.CHROME is set by a line of its own (run under a Mac's path rules below)")

    def on_a_mac(home):                                         # that line under a Mac's path rules, in a Mac member's home
        old = os.environ.get("HOME")
        os.environ["HOME"] = home                               # (a Mac's expanduser reads HOME)
        try:
            ns = {"os": types.SimpleNamespace(path=posixpath, sep="/", environ=os.environ)}
            exec(line, ns)
            return ns["CHROME"]
        finally:
            if old is None:
                os.environ.pop("HOME", None)
            else:
                os.environ["HOME"] = old
    mac = on_a_mac("/Users/member")
    ok(mac == "/Users/member/.cache/hyperframes/chrome/chrome-headless-shell",
       f"on a Mac fetch.CHROME is HyperFrames' own Chrome folder ({mac!r}) - never a '~\\...' name a Mac never expands")
    here = os.path.join(os.path.expanduser("~"), ".cache", "hyperframes", "chrome", "chrome-headless-shell")
    ok(os.path.normpath(fetch.CHROME) == os.path.normpath(here), f"on this PC too ({fetch.CHROME}: the folder studio.preflight checks)")

    home = os.path.join(TMP, "mac_home")                        # a Mac's disk: HyperFrames' Apple Silicon build (no .exe)
    exe = os.path.join(home, ".cache", "hyperframes", "chrome", "chrome-headless-shell", "mac_arm-152.0.7928.2",
                       "chrome-headless-shell-mac-arm64", "chrome-headless-shell")
    os.makedirs(os.path.dirname(exe))
    open(exe, "wb").close()
    started, asked, said = [], [], io.StringIO()

    def popen(argv, **k):                                       # the DevTools way's Chrome: noted - it "does not start" here
        started.append(list(argv))
        raise OSError("no Chrome in the dry run")

    def run(argv, **k):                                         # the plain way's Chrome: noted - it "writes" the screenshot (a
        started.append(list(argv))                              # picture with detail: web_screenshot looks at what it shows;
        import numpy as np                                      # a noisy strip: over the old 20 KB rule too)
        from PIL import Image
        px = (np.indices((1080, 1920)).sum(axis=0) // 20 % 2 * 255).astype("uint8")
        px[-40:] = np.random.randint(0, 256, (40, 1920), dtype="uint8")
        Image.fromarray(px).save(next(a for a in argv if a.startswith("--screenshot=")).split("=", 1)[1], "PNG")

    def get(url, **k):                                          # the page check before Chrome: noted, the page "is there"
        asked.append(url)
        return types.SimpleNamespace(status_code=200)
    keep = fetch.CHROME, fetch.requests.get, fetch.subprocess.Popen, fetch.subprocess.run
    fetch._SHOT_PLAIN.clear()
    try:
        fetch.CHROME, fetch.requests.get = on_a_mac(home), get
        fetch.subprocess.Popen, fetch.subprocess.run = popen, run
        with contextlib.redirect_stdout(said):
            meta = fetch.web_screenshot("https://en.wikipedia.org/wiki/Grand_Theft_Auto_VI", os.path.join(TMP, "mac.png"))
    finally:
        fetch.CHROME, fetch.requests.get, fetch.subprocess.Popen, fetch.subprocess.run = keep
        fetch._SHOT_PLAIN.clear()
    ok(bool(meta) and len(started) == 2 and all(os.path.normpath(a[0]) == os.path.normpath(exe) for a in started)
       and "no headless Chrome" not in said.getvalue(),
       "a Mac's disk (HyperFrames' Apple Silicon build, no .exe): the real web_screenshot finds that Chrome and takes the shot "
       "with it (the DevTools way, then the plain way)")
    ok(all("--use-mock-keychain" in a for a in started),
       "both ways start it with --use-mock-keychain, as HyperFrames' renders do: Chrome never asks a Mac member for the keychain")

    asked, said = [], io.StringIO()
    keep = fetch.CHROME, fetch.requests.get
    fetch._SHOT_NOCHROME.clear()
    try:
        fetch.CHROME, fetch.requests.get = os.path.join(TMP, "no-chrome-here"), get
        with contextlib.redirect_stdout(said):
            r1 = fetch.web_screenshot("https://en.wikipedia.org/wiki/Vice_City", os.path.join(TMP, "x.png"))
            r2 = fetch.web_screenshot("https://en.wikipedia.org/wiki/Leonida", os.path.join(TMP, "y.png"))
    finally:
        fetch.CHROME, fetch.requests.get = keep
        fetch._SHOT_NOCHROME.clear()
    ok(r1 is None and r2 is None and not asked and said.getvalue().count("no headless Chrome") == 1,
       "no Chrome on the PC: no screenshot and no request, said once a run (never silently a photo instead)")


# ---------------------------------------------------------------------------------------------------- W1 part numbers
def w1():
    print("W1 web_image: another part of a numbered work is refused")
    gta6 = "gta 5 (the search: gta 6)"
    for q, text, want in (
            ("GTA 6 cover art", "Grand Theft Auto V - Wikipedia https://en.wikipedia.org/wiki/Grand_Theft_Auto_V "
                                "https://upload.wikimedia.org/wikipedia/en/a/a5/Grand_Theft_Auto_V.png", gta6),
            ("GTA 6 cover art", "GTA 6 cover art https://www.example.com/gta-6/ https://cdn.example.com/gta-5-cover.jpg", gta6),
            ("GTA 6 cover art", "gtav-cover.jpg", gta6), ("GTA 6 cover art", "https://www.gta5-mods.com/x", gta6),
            ("GTA 6 cover art", "https://example.com/grand-theft-auto-v-cover", gta6),
            ("GTA 6 cover art", "https://example.com/Grand%20Theft%20Auto%20V.jpg", gta6),
            ("GTA 6 cover art", "GTA 6 vs GTA 5 graphics", gta6),
            ("GTA 6 cover art", "GTA IV box art", "gta 4 (the search: gta 6)"),
            ("Grand Theft Auto VI official screenshot", "GTA V Los Santos", gta6),
            ("GTA 6 cover art", "Grand Theft Auto VI cover https://www.rockstargames.com/VI", None),
            ("GTA VI cover art", "GTA 6 cover", None), ("Grand Theft Auto VI cover", "gta6-cover.jpg", None),
            ("GTA 6 cover art", "GTA 6 cover 2026 1080 720 1080p 4K https://example.com/gta-6-1920x1080.jpg", None),
            ("GTA 6 cover art", "GTA 6 Trailer 2 screenshot", None), ("GTA 6 cover art", "gtavice.net gtabase.com/gta-6", None),
            ("GTA 6 cover art", "GTA 1920 x 1080 wallpaper", None), ("GTA 6 cover art", "gta-01.jpg", None),
            ("GTA cover art", "GTA 5 cover", None), ("Vice City cover art", "GTA V Vice City", None),
            ("Spider-Man 2 game cover", "Marvel's Spider-Man cover", None),
            ("Spider-Man 2 game cover", "Marvel's Spider-Man 2 (PS5) https://example.com/spiderman2-cover.jpg", None),
            ("Spider-Man 2 game cover", "Spider-Man 3 (2007) poster", "spiderman 3 (the search: spiderman 2)"),
            ("Spider-Man 2 game cover", "https://example.com/spider-man-3-poster.jpg", "spiderman 3 (the search: spiderman 2)"),
            ("Spider-Man 2 game cover", "Spider-Man (2002) still", None),
            ("Star Wars Episode IV still", "Star Wars Episode V The Empire Strikes Back", "wars 5 (the search: wars 4)"),
            ("Star Wars Episode IV still", "Star Wars: Episode IV - A New Hope (1977)", None),
            ("Dune Part Two still", "Dune: Part One", "dune 1 (the search: dune 2)"), ("Dune Part 2 still", "Dune: Part Two", None),
            ("Fantastic Four #5 cover", "https://marvel.fandom.com/wiki/Fantastic_Four_Vol_1_5", None),
            ("Fantastic Four #5 cover", "Fantastic_Four_Vol_1_1.jpg", "four 1 (the search: four 5)"),
            ("Toy Story 5 teaser still", "Toy Story 4 still", "story 4 (the search: story 5)"),
            ("Detective Comics 27 cover", "Detective Comics #1000 cover", None),
            ("Detective Comics 27 cover", "https://dc.fandom.com/wiki/Detective_Comics_Vol_1_38", "comics 38 (the search: comics 27)"),
            ("Final Fantasy VII Rebirth still", "Final Fantasy XVI", "fantasy 16 (the search: fantasy 7)"),
            ("Kingdom Hearts 4 official trailer", "Kingdom Hearts IV - Sora's Journey", None)):
        ok(CM.other_part(q, text) == want, f"other_part({q!r}, {text[:60]!r}) = {want!r}")
    ok(CM.parts("GTA 6 Trailer 2 | Grand Theft Auto VI", {"gta"}) == {"gta": {6}}
       and CM.parts("Fantastic_Four_Vol_1_5", {"four"}) == {"four": {5}} and CM.parts("Dune 2021", {"dune"}) == {},
       "parts: only the number right after the name (Trailer 2 is no part), Vol 1 5 = issue 5, a year is never one")

    import numpy as np
    from PIL import Image
    buf = io.BytesIO()
    Image.fromarray((np.random.rand(900, 1400, 3) * 255).astype("uint8")).save(buf, "JPEG", quality=90)

    class _R:
        def __init__(self, text="", content=b""):
            self.text, self.content, self.status_code = text, content, 200

    _get, _gap = fetch.requests.get, fetch.BING_GAP_S
    fetch.BING_GAP_S = 0

    def wimg(query, hits, words=True, subject=None, log=None):
        fetch._BING["cache"].clear()
        pg = "".join('<a m="%s"></a>' % _html.escape(json.dumps({"murl": u, "t": t, "purl": p}), quote=True) for t, p, u in hits)
        fetch.requests.get = lambda url, params=None, headers=None, timeout=None: _R(text=pg) if "bing.com" in url else _R(content=buf.getvalue())
        m = fetch.web_image(query, os.path.join(TMP, "w.jpg"), subject=subject, words=CM.name_words(query) if words else None,
                            portrait=True, log=log)
        return m and m["url"]
    try:
        q = "GTA 6 cover art"
        v5 = ("Grand Theft Auto VI cover art", "https://en.wikipedia.org/wiki/Grand_Theft_Auto_VI",
              "https://upload.wikimedia.org/wikipedia/en/a/a5/Grand_Theft_Auto_V.png")
        v6 = ("Grand Theft Auto VI official cover art", "https://www.rockstargames.com/VI",
              "https://media-rockstargames-com.akamaized.net/gta6/cover-art.jpg")
        real = fetch.CM.other_part
        try:
            fetch.CM.other_part = lambda query, text: None
            ok(wimg(q, [v5, v6]) == v5[2], "(control) without the fix the GTA V cover - the first publisher-sorted hit - was taken")
        finally:
            fetch.CM.other_part = real
        rej = []
        ok(wimg(q, [v5, v6], log=lambda src, why: rej.append((src, why))) == v6[2]
           and rej == [(f"{v5[0]} [{v5[1]}]", "web image of another part of the series: gta 5 (the search: gta 6)")],
           "the GTA V cover (Grand_Theft_Auto_V.png) is refused, GTA VI's own cover taken; log() names the refusal")
        ok(wimg(q, [v5]) is None, "the GTA V cover is refused even when it is the only result (a wrong game is never a picture)")
        for u in ("https://cdn.example.com/gta-5-cover.jpg", "https://cdn.example.com/gta5-cover.jpg",
                  "https://cdn.example.com/gtav-cover.jpg", "https://cdn.example.com/grand-theft-auto-v-cover.jpg"):
            ok(wimg(q, [("GTA 6 cover art", "https://news.example.com/gta-6-cover-art", u)]) is None,
               f"a GTA 6 page whose picture is GTA 5 by its url: {u.rsplit('/', 1)[1]}")
        ok(wimg(q, [("GTA VI cover art 2026 4K", "https://news.example.com/gta-vi", "https://cdn.example.com/gta-vi-1920x1080.jpg")])
           and wimg("Grand Theft Auto VI cover art", [("GTA 6 cover art", "https://news.example.com/gta-6", "https://cdn.example.com/gta6.jpg")]),
           "GTA VI = GTA 6 = Grand Theft Auto VI = gta6 pass (a year and sizes are no part numbers)")
        sq = "Spider-Man 2 game cover"
        ok(wimg(sq, [("Marvel's Spider-Man cover art", "https://www.playstation.com/games/marvels-spider-man-2/",
                      "https://cdn.example.com/spider-man-cover.jpg")])
           and wimg(sq, [("Marvel's Spider-Man 3 cover art", "https://www.example.com/after-spider-man-2",
                          "https://cdn.example.com/spider-man-3-cover.jpg")]) is None
           and CM.names_in(CM.name_words(sq), "Marvel's Spider-Man 3 cover art https://www.example.com/after-spider-man-2"),
           "Spider-Man 2: a result with no number passes (its page names the 2), Spider-Man 3 never - also when the old "
           "name-word rule lets it through (its page says 2)")
        ok(wimg("GTA cover art", [("Grand Theft Auto V cover art", "https://en.wikipedia.org/wiki/Grand_Theft_Auto_V",
                                   "https://upload.wikimedia.org/wikipedia/en/a/a5/Grand_Theft_Auto_V.png")]),
           "a query naming no number refuses nothing (GTA alone takes GTA V)")
        ok(wimg("GTA 6 Vice City beach photo", [("GTA V Vespucci Beach", "https://example.com/gta-5-beach", "https://example.com/gta-v-beach.jpg"),
                                                ("GTA 6 Vice City beach", "https://example.com/gta-6-beach", "https://example.com/gta-6-beach.jpg")],
                words=False, subject="GTA 6") == "https://example.com/gta-6-beach.jpg",
           "the any-licence web photo (no commentary) refuses it too: its subject test only asked for 'gta'")
    finally:
        fetch.requests.get, fetch.BING_GAP_S = _get, _gap
    src = inspect.getsource(fetch)
    # (every web_image call: the commentary pick (cx.slug) + the any-licence searches - the shot's own, the subject photo and,
    # since Smart finder stage 5 (66bf5c7, 2026-11-16), the photo step's named_photo: this check counted 2 and failed from there)
    calls, logs = src.count("web_image(") - src.count("def web_image("), src.count("log=lambda src, why: G.log(slug, sid, src, why)")
    ok("log=lambda src, why: G.log(cx.slug, sid, src, why)" in inspect.getsource(fetch._web_pick)
       and logs >= 2 and logs + 1 == calls,
       f"wired in: the commentary pick and every any-licence web photo search ({logs} of {calls - 1}) name every refusal in "
       f"rejected.jsonl")


# ---------------------------------------------------------------------------------------------------- W2 consent notices
PAGE = """<!doctype html>
<html><head><meta charset="utf-8"><title>Local news</title>
<style>
  html, body { margin: 0; overflow: hidden; }               /* the consent wall's scroll lock */
  body { font: 18px Arial, sans-serif; background: #fff; color: #000; }
  #top { position: fixed; top: 0; left: 0; right: 0; height: 70px; background: rgb(20, 40, 160); color: #fff; z-index: 10; }
  main { display: grid; grid-template-columns: 1fr 300px; padding-top: 70px; }
  #hero { height: 330px; background: rgb(0, 200, 0); }
  .cookie-recipe-card { margin: 10px 0; height: 120px; background: rgb(255, 214, 0); }
  #flag, #choice { position: relative; z-index: 2147483647; width: 260px; height: 120px; margin: 20px; }
  #flag { background: rgb(255, 136, 0); }
  #choice { background: rgb(255, 255, 255); }
  .product-shell { position: sticky; top: 70px; height: 150px; background: rgb(0, 128, 128); color: #fff; }
  .most-read { position: sticky; top: 80px; margin: 20px; height: 300px; background: rgb(128, 64, 0); color: #fff; }
  .most-read a { color: #fff; }
  #onetrust-banner-sdk { position: fixed; left: 0; right: 0; bottom: 0; height: 200px; background: rgb(255, 0, 0); z-index: 1002; }
  #sp_message_container_778899 { position: fixed; top: 100px; right: 330px; width: 380px; height: 240px; z-index: 1003; }
  #sp_message_container_778899 iframe { width: 100%; height: 100%; border: 0; }
  .x7f2q { position: fixed; top: 300px; left: 560px; width: 560px; height: 300px; background: rgb(255, 0, 255); z-index: 1004; }
  .q9w8e { position: fixed; inset: 0; background: rgba(0, 0, 0, .55); z-index: 1000; }
</style></head>
<body>
<div id="top">Home &nbsp; News &nbsp; Sport &nbsp; Weather &nbsp; Privacy policy</div>
<main>
  <div>
    <div id="hero"><h1>Big news today</h1></div>
    <article>
      <p>The council approved the new bridge on Tuesday. Work starts in spring and should take two years.</p>
      <div class="cookie-recipe-card">Chocolate chip cookies: 12 cookies, bake 12 minutes, allow to cool.</div>
      <canvas id="noise" width="700" height="250"></canvas>
      <section class="product-shell" aria-label="OneTrust product frame with workflow animation">AI use case workflow - new data
        has been linked to the project. Review the project for new risks.</section>
    </article>
  </div>
  <div><div id="flag"></div><div id="choice"></div>
    <aside class="most-read"><b>Most read</b><ol><li><a href="#">Court rules on consent law</a></li><li><a href="#">Unions agree
      pay deal</a></li><li><a href="#">EU fines firm over personal data</a></li><li><a href="#">Talks close to a deal</a></li></ol></aside></div>
</main>
<div class="q9w8e"></div>
<div id="onetrust-banner-sdk">We value your privacy. We and our partners store and access information on a device.
  <button onclick="choose('rgb(136,0,255)')">Accept All Cookies</button> <button onclick="choose('rgb(0,255,255)')">Reject All</button></div>
<div id="sp_message_container_778899"><iframe srcdoc="<body style='margin:0;background:rgb(255,0,0)'>Your privacy choices</body>"></iframe></div>
<script>
  function choose(c) { document.getElementById('choice').style.background = c; }
  const cv = document.getElementById('noise'), g = cv.getContext('2d'), im = g.createImageData(cv.width, cv.height);
  for (let i = 0; i < im.data.length; i += 4) { const v = Math.random() * 256 | 0; im.data[i] = im.data[i + 1] = im.data[i + 2] = v; im.data[i + 3] = 255; }
  g.putImageData(im, 0, 0);
  addEventListener('load', () => setTimeout(() => {        // like a real consent tool: its dialog comes a moment after the load
    const d = document.createElement('div');
    d.className = 'x7f2q'; d.setAttribute('role', 'dialog');
    d.innerHTML = 'This site uses cookies to improve your experience. <button onclick="choose(&quot;rgb(136,0,255)&quot;)">Accept</button>'
                + ' <button onclick="choose(&quot;rgb(0,255,255)&quot;)">Reject</button>';
    document.body.appendChild(d);
  }, 300));
  setInterval(() => {                                       // lime once the page scrolls again, orange while it is locked
    const locked = [document.documentElement, document.body].some(e => /hidden|clip/.test(getComputedStyle(e).overflowY));
    document.getElementById('flag').style.background = locked ? 'rgb(255,136,0)' : 'rgb(0,255,0)';
  }, 50);
</script>
</body></html>
"""
COL = {"red": (255, 0, 0), "magenta": (255, 0, 255), "green": (0, 200, 0), "blue": (20, 40, 160), "yellow": (255, 214, 0),
       "lime": (0, 255, 0), "orange": (255, 136, 0), "purple": (136, 0, 255), "cyan": (0, 255, 255), "teal": (0, 128, 128),
       "brown": (128, 64, 0)}


def counts(png, col=COL):
    import numpy as np
    from PIL import Image
    with Image.open(png) as im:
        a = np.asarray(im.convert("RGB")).astype(int)
    return {k: int((np.abs(a - np.array(c)).max(axis=2) <= 8).sum()) for k, c in col.items()}, a.shape


def w2():
    print("W2 web_screenshot: cookie / consent notices hidden, never clicked")
    import glob
    exe = (glob.glob(os.path.join(fetch.CHROME, "*", "*", "chrome-headless-shell.exe"))
           or glob.glob(os.path.join(fetch.CHROME, "*", "*", "chrome-headless-shell")) or [None])[0]
    seen = glob.glob(os.path.join(os.path.expanduser("~"), ".cache", "hyperframes", "chrome", "chrome-headless-shell", "*", "*",
                                  "chrome-headless-shell*"))     # (studio.preflight's own Chrome check)
    ok(bool(exe) or not seen, f"website screenshots use the Chrome studio.preflight sees ({seen[:1]}) - never a skip on a Mac")
    if not exe:
        print("  skip  W2: the studio's headless Chrome is not on this PC (HyperFrames setup installs it)")
        return
    js = fetch._CONSENT_JS
    ok(not any(w in js for w in (".click(", "dispatchEvent", "submit(")) and "Input.dispatch" not in inspect.getsource(fetch._shot_cdp),
       "the hiding script never clicks, submits or sends an input event (no Accept / Reject on the member's behalf)")
    site = os.path.join(TMP, "site")
    os.makedirs(site)
    open(os.path.join(site, "news.html"), "w", encoding="utf-8").write(PAGE)
    handler = functools.partial(type("Quiet", (http.server.SimpleHTTPRequestHandler,), {"log_message": lambda *a: None}), directory=site)
    srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), handler)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    url = f"http://127.0.0.1:{srv.server_address[1]}/news.html"
    real, ends = getattr(fetch, "_shot_wait", None), []

    def timed(*a, **k):                                         # (W3's wait, noted: why it ended and how long it took)
        t0 = time.time()
        res = real(*a, **k)
        ends.append((res[0], time.time() - t0))
        return res
    try:
        dest = os.path.join(TMP, "shot.png")
        if real:
            fetch._shot_wait = timed
        try:
            meta = fetch.web_screenshot(url, dest)
        finally:
            if real:
                fetch._shot_wait = real
        ok(bool(meta) and meta["url"] == url and os.path.getsize(dest) > 20000, "the real web_screenshot made the screenshot")
        ok(not real or (ends and ends[0][0] == "text" and ends[0][1] < 1),
           "its see-through dimming veil over the whole page and the consent notices are no loading screen: the wait (W3) ended at "
           "its first look (" + (f"{ends[0][0]}, {ends[0][1]:.2f} s" if ends else "-") + ")")
        c, shape = counts(dest)
        ok(shape[:2] == (1080, 1920), f"Full HD, as before ({shape[1]}x{shape[0]})")
        ok(c["red"] == 0, f"the consent tool's own banner (OneTrust's box) and the Sourcepoint-style frame are gone (red px {c['red']})")
        ok(c["magenta"] == 0, f"the unnamed cookie dialog that came after the load is gone (magenta px {c['magenta']})")
        ok(c["green"] > 300000, f"its dimming veil is gone: the page's content shows at full colour (green px {c['green']})")
        ok(c["blue"] > 100000 and c["yellow"] > 100000,
           f"the page's own sticky header ('Privacy policy' link) and the cookie RECIPE stay (blue {c['blue']}, yellow {c['yellow']})")
        ok(c["teal"] > 100000 and c["brown"] > 40000,
           f"a sticky section whose aria-label names a consent vendor (onetrust.com's own product frame) and a sticky 'most read' "
           f"list whose headlines say consent / personal data / agree / close stay (teal {c['teal']}, brown {c['brown']})")
        ok(c["lime"] > 25000 and c["orange"] == 0, f"the page scrolls again: overflow hidden on html / body undone (lime {c['lime']})")
        ok(c["purple"] == 0 and c["cyan"] == 0, "nobody clicked Accept or Reject (the page's choice box stayed white)")
        dead = socket.socket()
        dead.bind(("127.0.0.1", 0))
        port = dead.getsockname()[1]
        dead.close()
        d2 = os.path.join(TMP, "dead.png")
        ok(fetch._shot_cdp(exe, f"http://127.0.0.1:{port}/", d2, 1080) is False and not os.path.exists(d2),
           "a page Chrome cannot open: no screenshot (never Chrome's error page as a shot)")
        real = fetch._shot_cdp
        fetch._SHOT_PLAIN.clear()
        out = io.StringIO()
        try:
            fetch._shot_cdp = lambda *a, **k: None               # no DevTools socket on this PC
            with contextlib.redirect_stdout(out):
                d3, d4 = os.path.join(TMP, "plain.png"), os.path.join(TMP, "plain2.png")
                m3, m4 = fetch.web_screenshot(url, d3), fetch.web_screenshot(url, d4)
        finally:
            fetch._shot_cdp = real
        c3, _ = counts(d3)
        ok(bool(m3) and bool(m4) and c3["red"] > 50000 and c3["magenta"] > 50000 and c3["green"] < 1000 and c3["orange"] > 25000,
           f"(control) the plain way still makes the screenshot - with the notices, the veil and the lock: the page is a real test "
           f"(red {c3['red']}, magenta {c3['magenta']}, green {c3['green']})")
        ok(out.getvalue().count("DevTools connection did not work") == 1, "the plain way is said once a run, in plain words")
    finally:
        srv.shutdown()
        srv.server_close()


# ---------------------------------------------------------------------------------------------------- W3 pages built by scripts
W3_TEXT = ("Grand Theft Auto VI comes to the state of Leonida on November 19: Vice City, its beaches and its swamps, and the "
           "story of Lucia and Jason, two criminals pulled into the biggest job of their lives. ") * 4      # 800+ characters
W3_MENUS = ("GAMES NEWSWIRE VIDEOS DOWNLOADS STORE SUPPORT Get Launcher Sign In - Grand Theft Auto VI, Red Dead Redemption 2, "
            "Grand Theft Auto Online, Red Dead Online - Contact Careers Community Corporate Legal Privacy Policy Cookie Policy "
            "Terms of Use")                                                                           # the menus: 230+ characters
W3COL = {"sky": (190, 230, 255), "pink": (255, 0, 128), "azure": (0, 160, 255), "amber": (255, 120, 0)}
_W3_HEAD = ("<!doctype html><html><head><meta charset='utf-8'><title>Newswire</title><style>"
            "html, body { margin: 0; background: #fff; color: #000; font: 20px Arial, sans-serif; }"
            " .art { display: block; margin: 20px 40px; padding: 20px; background: rgb(190, 230, 255); }"
            " .art img { display: block; width: 480px; height: 270px; } canvas { display: block; }"
            " .bar { margin: 0; padding: 20px 40px; background: #000; color: #fff; }"
            " .hero { width: 1200px; height: 600px; background: center / cover no-repeat; }</style></head><body>")
_W3_NOISE = ("function noise() { document.querySelectorAll('canvas').forEach(cv => { const g = cv.getContext('2d'),"
             " im = g.createImageData(cv.width, cv.height); for (let i = 0; i < im.data.length; i += 4) {"
             " const v = Math.random() * 256 | 0; im.data[i] = im.data[i + 1] = im.data[i + 2] = v; im.data[i + 3] = 255; }"
             " g.putImageData(im, 0, 0); }); }\n")
_W3_ART = f"<div class='art'><h1>Newswire</h1><p>{W3_TEXT}</p><img src='/pic.png__D__'><canvas width='600' height='120'></canvas></div>"
W3_CONSENT = ("We value your privacy. We and our partners store and access information on a device, such as cookies, and process "
              "personal data, such as unique identifiers and standard information sent by a device, for personalised advertising "
              "and content, advertising and content measurement, audience research and services development. ")   # 300+
_W3_BANNER = ("<div id='onetrust-consent-sdk'><div id='onetrust-banner-sdk' style='position: fixed; left: 0; right: 0; bottom: 0;"
              f" height: 150px; background: rgb(40, 40, 40); color: #fff'>{W3_CONSENT}<button>Accept All Cookies</button>"
              "<button>Reject All</button></div></div>")               # a consent tool's notice: shown, no content of the page
_W3_HIDDEN = f"<div id='onetrust-consent-sdk' style='display: none'>{W3_CONSENT * 10}</div>"   # its box, not shown (consent given)
_W3_COVER = ("<div id='cover' style='position: fixed; inset: 0; z-index: 9; transition: opacity 1s; background: linear-gradient("
             "rgb(27, 27, 47), rgb(13, 13, 26))'><div style='position: absolute; left: 50%; top: 50%; width: 120px; height: 120px;"
             " margin: -60px 0 0 -60px; border: 3px solid rgb(60, 60, 90)'></div></div>")   # a loading screen: a gradient, a logo
W3_TOP = ("<h1>http://info.example - home of the first website</h1><p>From here you can:</p><ul><li><a href='/first'>Browse the "
          "first website</a></li><li><a href='/line'>Browse the first website using the line-mode browser simulator</a></li><li>"
          "<a href='/birth'>Learn about the birth of the web</a></li><li><a href='/lab'>Learn about the physics laboratory where "
          "the web was born</a></li></ul>")                     # 240+ characters in the top 180 px (info.cern.ch: 253)
W3_WALL = ("<h1>Verify to continue</h1><p>To continue, please confirm that you're a human (and not a spambot).</p><h2 id="
           "'challenge-running'>Checking if the site connection is secure</h2><div id='challenge-stage'></div><p id="
           "'challenge-body-text'>footage.example needs to review the security of your connection before proceeding.</p><p>Ray "
           "ID: 8f2c1a9b7d3e4f50 - Performance and security by a content delivery network</p>")   # 280+ characters, one screen


def _w3_page(body, script):
    return f"{_W3_HEAD}{body}<script>{_W3_NOISE}{script}</script></body></html>"


def _w3_later(ms, el, inner, then=""):                          # the page's own script writes `inner` into #el ms after its load
    return (f"addEventListener('load', () => setTimeout(() => {{ document.getElementById('{el}').innerHTML = {json.dumps(inner)};"
            f" noise(); {then} }}, {ms}));\n")


def _w3_post(ms):                                               # the newswire's post: its big CSS background picture (ms late),
    pic = f"/hero.png?d={ms}"                                   # its text - shown only once that picture came (the live one does)
    return (f"<div class='hero' style='background-image: url({pic})'></div><p>{W3_TEXT}</p><canvas width='600' height='60'></canvas>",
            f"const im = new Image(); im.onload = () => {{ document.getElementById('post').style.opacity = 1; }}; im.src = '{pic}';")


W3_PAGES = {
    "/plain.html": _w3_page(_W3_ART.replace("__D__", "") + _W3_HIDDEN, "noise();"),   # there at its load event (like Wikipedia)
    "/shell.html": _w3_page(_W3_BANNER + "<div id='app'></div>", _w3_later(4500, "app", _W3_ART.replace("__D__", "?d=1500"))),
    "/gallery.html": _w3_page("<div id='app'></div>", _w3_later(4500, "app", "<figure style='margin: 40px'><img src='/big.png?d=1000'"
                              " width='900' height='500'><canvas width='900' height='80'></canvas><figcaption>Vice City at night"
                              "</figcaption></figure>")),
    "/empty.html": _w3_page("<div id='app'>Loading</div>", ""),                   # its app never comes
    # the newswire's way (seen live 2026-11-12): its menus 1 s after the load event, its post 1.2 s later - shown once its big
    # picture came, 8 s after that (a slow proxy) ...
    "/wire.html": _w3_page("<nav id='nav' class='bar'></nav><div id='post' class='art' style='opacity: 0; transition: opacity .4s'></div>",
                           _w3_later(1000, "nav", W3_MENUS) + _w3_later(2200, "post", *_w3_post(8000))),
    # ... and through a lane slower than the wait: its post's picture never comes in time (its sidebar shows)
    "/wireslow.html": _w3_page("<nav id='nav' class='bar'></nav><div style='display: flex'><div id='post' class='art' style='flex: 1;"
                               " opacity: 0; transition: opacity .4s'></div><aside style='margin: 20px 40px 0 0'><canvas width='400'"
                               " height='600'></canvas></aside></div>",
                               "noise();\n" + _w3_later(1000, "nav", W3_MENUS) + _w3_later(2200, "post", *_w3_post(60000))),
    # the site's bars there at the load event (its header and menus: 230+ characters), its article written 6 s later
    "/navfirst.html": _w3_page(f"<header class='bar'><nav>{W3_MENUS}</nav></header><main id='app'></main>",
                               _w3_later(6000, "app", _W3_ART.replace("__D__", ""))),
    # its menus (no header / nav) 1 s after the load event, its post from a data request that answers 7 s late (a slow proxy)
    "/apifirst.html": _w3_page("<div id='top' class='bar'></div><div id='app'></div>",
                               _w3_later(1000, "top", W3_MENUS) + "fetch('/api/post.json?d=7000').then(r => r.json()).then(p => {"
                               " document.getElementById('app').innerHTML = p.html; noise(); });\n"),
    # the page there at its load event, under a loading screen that fades 6 s later (the GTA VI page's way, seen 2026-11-12)
    "/cover.html": _w3_page(_W3_ART.replace("__D__", "") + _W3_COVER,
                            "noise(); addEventListener('load', () => setTimeout(() => { const c = document.getElementById('cover');"
                            " c.style.opacity = 0; setTimeout(() => c.remove(), 1200); }, 6000));\n"),
    # the site's bars over an empty screen, there at the load event (a noisy strip on top: 300+ KB, far over the old 20 KB check)
    "/bars.html": _w3_page(f"<canvas width='1920' height='60'></canvas><div class='bar'>{W3_MENUS}</div>"
                           "<div style='height: 2000px; background: rgb(13, 13, 13)'></div>", "noise();"),
    # a short page with its content on top, the browser's own look (info.cern.ch's way, 2026-11-12): little detail, all of it
    "/top.html": "<!doctype html><html><head><meta charset='utf-8'><title>Home</title></head><body>" + W3_TOP + "</body></html>",
    # ... and a bot check's page of the same shape (Cloudflare's challenge, seen on vimeo.com): never a screenshot
    "/wall.html": "<!doctype html><html><head><meta charset='utf-8'><title>Just a moment</title></head><body>" + W3_WALL
                  + "</body></html>",
    # a page there at its load event whose big first-screen picture (a CSS background) never answers in time
    "/herohang.html": _w3_page(_W3_ART.replace("__D__", "") + "<div class='hero' style='background-image: url(/hero.png?d=60000)'>"
                               "</div>", "noise();"),
    # its article written 1 s after the load event, then its own long poll (a forum's message bus: answers 60 s later)
    "/poll.html": _w3_page("<div id='app'></div>", _w3_later(1000, "app", _W3_ART.replace("__D__", ""),
                                                             "fetch('/api/poll.json?d=60000').catch(() => 0);")),
    # its article written 1 s after the load event, and a worker started from a blob (a map's way: its end never reaches the page)
    "/worker.html": _w3_page("<div id='app'></div>", "new Worker(URL.createObjectURL(new Blob(['setInterval(() => 0, 1000);'],"
                             " { type: 'text/javascript' })));\n" + _w3_later(1000, "app", _W3_ART.replace("__D__", ""))),
}


def _w3_png(w, h, color):       # a picture of one colour with a thin grid (detail, as a photo has: the capture check looks for it)
    import numpy as np          # - a small answer (an antivirus that scans local web traffic held answers of 100 KB 20+ s on the
    from PIL import Image       # test PC, 2026-11-12); the pages' noise canvases give the shots their weight
    a = np.empty((h, w, 3), "uint8")
    a[:] = color
    a[::20] = a[:, ::20] = (40, 40, 40)
    buf = io.BytesIO()
    Image.fromarray(a).save(buf, "PNG")
    return buf.getvalue()


class _W3Site(http.server.BaseHTTPRequestHandler):
    files = {}

    def log_message(self, *a):
        pass

    def do_GET(self):
        path, _, query = self.path.partition("?")
        time.sleep(int(dict(urllib.parse.parse_qsl(query)).get("d", 0)) / 1000)   # ?d=ms: a slow answer (a proxy, a CDN)
        if path not in self.files:
            self.send_error(404)
            return
        body, kind = self.files[path]
        try:
            self.send_response(200)
            self.send_header("Content-Type", kind)
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
        except OSError:                                         # (Chrome left before a slow answer: nobody to answer)
            pass


def w3():
    print("W3 web_screenshot waits until a page its scripts build SHOWS its content (bug report mwd4we5l, 2026-11-12)")
    import glob
    exe = (glob.glob(os.path.join(fetch.CHROME, "*", "*", "chrome-headless-shell.exe"))
           or glob.glob(os.path.join(fetch.CHROME, "*", "*", "chrome-headless-shell")) or [None])[0]
    if not exe:
        print("  skip  W3: the studio's headless Chrome is not on this PC (HyperFrames setup installs it)")
        return
    real, rec = getattr(fetch, "_shot_wait", None), []
    look = getattr(fetch, "_SHOT_READY_JS", "")
    ok(not any(w in look for w in (".click(", "dispatchEvent", "submit(", "appendChild", "setAttribute", "scrollTo", "scrollBy",
                                   ".focus(", "style."))
       and "Input.dispatch" not in inspect.getsource(fetch._shot_cdp) + (inspect.getsource(real) if real else ""),
       "the look at the page only reads it: no click, no input event, nothing added to or changed on the page")
    _W3Site.files = {p: (h.encode("utf-8"), "text/html; charset=utf-8") for p, h in W3_PAGES.items()}
    _W3Site.files.update({"/pic.png": (_w3_png(480, 270, W3COL["pink"]), "image/png"),
                          "/big.png": (_w3_png(900, 500, W3COL["azure"]), "image/png"),
                          "/hero.png": (_w3_png(1200, 600, W3COL["amber"]), "image/png"),
                          "/api/post.json": (json.dumps({"html": _W3_ART.replace("__D__", "")}).encode(), "application/json")})
    srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), _W3Site)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    base = f"http://127.0.0.1:{srv.server_address[1]}"
    cap = getattr(fetch, "SHOT_CONTENT_S", 25)

    def timed(*a, **k):                                         # the real wait, noted: why it ended, how long it took, its last look
        t0 = time.time()
        res = real(*a, **k)
        rec.append((res[0], time.time() - t0, res[1]))
        return res

    def shot(name, wait=True):            # -> (meta, seconds, (why the wait ended, its seconds, its last look), pixels, the file)
        rec.clear()
        fetch._shot_wait = timed if wait and real else (lambda *a, **k: ("off", None))   # off = the old way: no wait at all
        dest = os.path.join(TMP, f"w3_{name}_{time.time_ns()}.png")
        t0 = time.time()
        try:
            meta = fetch.web_screenshot(f"{base}/{name}.html", dest)
        finally:
            if real:
                fetch._shot_wait = real
            else:
                vars(fetch).pop("_shot_wait", None)
        took = time.time() - t0
        return (meta, took, (rec[0] if rec else ("-", 0.0, None)),
                (counts(dest, W3COL)[0] if meta else dict.fromkeys(W3COL, 0)), dest)

    def timing(took, why):
        return f"{took:.1f} s; the wait: {why[0]}, {why[1]:.1f} s"
    try:
        meta, took, why, c, _ = shot("shell")
        ok(bool(meta) and c["sky"] > 300000 and c["pink"] > 100000,
           f"a shell (at first only a cookie banner's 330 characters - no content of the page) that writes its article 4.5 s "
           f"after its load event (800 characters + a picture 1.5 s later) is on the screenshot: article px {c['sky']}, picture "
           f"px {c['pink']} ({timing(took, why)})")
        meta, took, _, _, _ = shot("shell", wait=False)
        ok(not meta, f"(control) without the wait - the old way - the empty shell was taken: no screenshot ({took:.1f} s)")

        runs, seen = [], []
        for wait in (True, True, False):
            meta, took, why, c, _ = shot("plain", wait)
            runs.append((wait, why, bool(meta) and c["sky"] > 300000 and c["pink"] > 100000))
            seen.append(f"{'with' if wait else 'without'}: {'kept' if meta else 'none'} {c['sky']}/{c['pink']} px, {took:.1f} s")
        ok(all(g for *_, g in runs), f"a plain page (there at its load event) is on the screenshot, with the wait and without "
                                     f"({'; '.join(seen)})")
        ok(not real or all(y[0] == "text" and y[1] < 0.5 for w, y, _ in runs if w),
           "a plain page passes the check at its first look (the wait adds no time) - a consent tool's box that is not shown (3000 "
           "characters) takes nothing off its text: " + ", ".join(f"{y[0]} {y[1]:.2f} s" for w, y, _ in runs if w))

        meta, took, why, c, _ = shot("gallery")
        ok(bool(meta) and c["azure"] > 300000 and real and why[0] == "still" and why[1] < cap - 5,
           f"a picture page with little text (18 characters, its picture 4.5 s after the load event) is taken once its picture "
           f"shows and the page stopped changing, long before the {cap} s cap: picture px {c['azure']} ({timing(took, why)})")

        meta, took, why, c, _ = shot("empty")
        ok(not meta and real and why[0] == "cap" and cap - 0.5 <= why[1] <= cap + 6,
           f"a shell that never fills: the wait stops at the {cap} s cap and no screenshot is kept ({timing(took, why)})")

        meta, took, why, c, _ = shot("wire")
        ok(bool(meta) and c["amber"] > 500000 and c["sky"] > 200000 and real and why[0] == "text" and why[1] >= 8,
           f"a newswire-like page (its menus 1 s after the load event, its post 1.2 s later, shown only once its big CSS "
           f"background picture came 8 s after that) is taken WITH that picture - the wait let the picture come: picture px "
           f"{c['amber']}, post px {c['sky']} ({timing(took, why)})")

        meta, took, why, c, _ = shot("wireslow")
        ok(not meta and real and why[0] == "cap" and bool(why[2]) and why[2][5] > 0,
           f"the same page through a lane slower than the wait (its post's picture 60 s late, its sidebar shows): no screenshot "
           f"- the shot gets a photo, never the bars over an empty post ({timing(took, why)}, big pictures still coming: "
           f"{int(why[2][5]) if why[2] else '-'})")

        meta, took, why, c, _ = shot("navfirst")
        ok(bool(meta) and c["sky"] > 300000 and c["pink"] > 100000 and real and why[0] == "text" and why[1] >= 5,
           f"the site's header and menus there at the load event (230+ characters - no content of the page), its article 6 s "
           f"later: the article is on the screenshot: article px {c['sky']}, picture px {c['pink']} ({timing(took, why)})")

        meta, took, why, c, _ = shot("apifirst")
        ok(bool(meta) and c["sky"] > 300000 and real and why[0] == "text" and why[1] >= 5,
           f"its menus (in no header / nav) 1 s after the load event, its post from a data request that answers 7 s late: the "
           f"wait lets that request finish - the post is on the screenshot, never the menus alone: post px {c['sky']} "
           f"({timing(took, why)})")

        meta, took, why, c, _ = shot("cover")
        ok(bool(meta) and c["sky"] > 300000 and c["pink"] > 100000 and real and why[0] == "text" and why[1] >= 5,
           f"a page there at its load event under a loading screen (a gradient and a logo) that fades 6 s later: the page is on "
           f"the screenshot, never the loading screen: article px {c['sky']}, picture px {c['pink']} ({timing(took, why)})")

        meta, took, why, c, dest = shot("bars")
        ok(not meta and not os.path.exists(dest) and real and why[0] == "text",
           f"the site's bars over an empty screen (a noisy strip on top: far over the old 20 KB check), there at the load event: "
           f"its capture shows nothing below its bar - no screenshot, and the capture is not kept ({timing(took, why)})")

        # the rechecks of 2026-11-12: a short page with its content on top (its detail scored before it is judged)
        detail, scored = fetch._shot_detail, []
        fetch._shot_detail = lambda path: scored.append(detail(path)) or scored[-1]
        try:
            meta, took, why, c, dest = shot("top")
            top = (bool(meta), scored[-1] if scored else None, why)
            scored.clear()
            meta, took2, why2, c, dest2 = shot("wall")
            wall = (bool(meta), scored[-1] if scored else None, why2, os.path.exists(dest2))
        finally:
            fetch._shot_detail = detail
        sd, lk = getattr(fetch, "SHOT_DETAIL", 0.08), why[2] or []
        ok(top[0] and top[1] is not None and top[1] < sd and real and why[0] == "text" and len(lk) >= 10 and lk[0] >= 200
           and lk[7] <= 1080 and not lk[9],
           f"a short page with its content on top (info.cern.ch's way: a heading, a line and 4 links in its top 180 px, the "
           f"browser's own look) is kept: little detail ({top[1]}, under {sd}) but its whole page is on it ({timing(took, why)})")
        lk = why2[2] or []
        ok(not wall[0] and not wall[3] and wall[1] is not None and wall[1] < sd and real and len(lk) >= 10 and lk[0] >= 200
           and lk[9] == 1,
           f"a bot check's page of the same shape (Cloudflare's challenge ids, 280+ characters on one screen) is no screenshot "
           f"and its capture is not kept (detail {wall[1]}; {timing(took2, why2)})")

        meta, took, why, c, _ = shot("herohang")
        pp = getattr(fetch, "SHOT_PICS_PLAIN_S", 15)
        ok(bool(meta) and c["sky"] > 300000 and c["pink"] > 100000 and real and why[0] == "text" and pp - 0.5 <= why[1] <= pp + 5,
           f"a page there at its load event whose big first-screen picture never answers is taken as it is {pp} s after its "
           f"first look - never held to the cap and dropped: article px {c['sky']}, picture px {c['pink']} ({timing(took, why)})")

        meta, took, why, c, _ = shot("poll")
        cs, old = getattr(fetch, "SHOT_CALM_S", 8), getattr(fetch, "SHOT_NET_OLD_S", 15)
        ok(bool(meta) and c["sky"] > 300000 and real and why[0] == "text" and cs <= why[1] <= old - 2,
           f"its article 1 s after the load event, then its own long poll (60 s): the poll is waited for, {cs} s after the text "
           f"at most - never until it ages out at {old} s: article px {c['sky']} ({timing(took, why)})")

        meta, took, why, c, _ = shot("worker")
        ok(bool(meta) and c["sky"] > 300000 and real and why[0] == "text" and why[1] < cs - 1,
           f"its article 1 s after the load event and a worker started from a blob (its end never reaches the page): the worker "
           f"never holds the wait: article px {c['sky']} ({timing(took, why)})")
    finally:
        srv.shutdown()
        srv.server_close()


try:
    w0()
    w1()
    w2()
    w3()
finally:
    os.chdir(ROOT)
    shutil.rmtree(TMP, ignore_errors=True)
print(f"ALL OK ({N[0]} checks)")
