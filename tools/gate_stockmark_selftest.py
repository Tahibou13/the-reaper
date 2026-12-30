"""Stock-site preview watermarks and text-only screens are refused (bug mwi43ab8-ccd1bd1b1e8f, 2026-11-15).

A member's finished video held (1) a stock clip with a visible "videohive" preview watermark over a blue network graphic, (2) a
"to download this video click the link below" text screen and (3) a black screen of plain text - a book / chapter list. The gate
refused stock sellers only by their CHANNEL (gate.channel_reason): a re-upload of a seller's preview from any other channel, its
see-through word across the middle, passed (no pixel test reads it). A text screen of 1-2 lines is no slide (the slide test needs
3+ lines), and a line about a book kept the typed list (gate.DOC_WORDS). Now:

    .venv\\Scripts\\python.exe tools\\gate_stockmark_selftest.py      -> "ALL OK (N checks)" or the first failed check

1. titles: a title naming a stock site (videohive, envato, pond5, shutterstock, storyblocks, motion array, adobe stock,
   depositphotos, istock, alamy, dreamstime, 123rf, getty images ...) is a watermarked stock-site preview (gate.title_reason, every
   caller: the fetch's search hits, the subject films, the redo's own checks) - in a commentary video too; a line that names the
   site keeps it; controls: the Getty Center, a pond, "stock market", free-footage channels' titles
2. descriptions: a link to a stock site's sale page (videohive.net/item/..., elements.envato.com/..., shutterstock.com/video/...)
   refuses the upload before any byte (gate.reupload_desc_reason); a plain credit ("Footage: Getty Images") does not
3. text-only screens, synthetic frames (gate.slide_reason - refused like a slide, "slide / text screen"): the download screen
   (2 lines + an arrow), the chapter list on black - on a neutral line and on a line about a book (a list typed on black is no
   filmed book); kept: a code screen on a hacker line, a light page on a letter line (a scanned letter), a sign in a textured
   street, the shipped library's plain clips
4. the review and its redo: a reviewer's "videohive" / "a list of chapter titles" problem is an overlay / a slide verdict
   (review._miss_kinds), a stock-site mark bans its channel for every shot at once (review._mark_chans), the reviewers' rules
   and the studio's AI check name both kinds, and the redo refuses a new clip whose title names a stock site (its old clip back,
   the channel banned) or a new clip that is a text screen on a shot refused for one (review._redo_check)
The review of 2026-11-15 (findings 10-15), each part checked against the code before it:
5. a text-only screen keeps its exemption only from the LINE (gate.LineWords.said - what is said over the shot), never from the
   video's subject or its searches, and only for on-screen content (code, a website, a slide ...): the bug's own download screen
   (moving) and chapter list are refused for the subjects "online gambling" / "the internet" and on a line that says "app"; a 1-2
   line card on any line (finding 10)
6. a stock site in a title counts only as its source - a part of its own ("... | Videohive"), a preview word / an item number next
   to it, "royalty free" / "stock footage": news about the companies passes ("Adobe Stock Falls 14% After Earnings Report", "Getty
   Images loses High Court case ... | BBC News", "Adobe Stock: Buy or Sell?"); a description link refuses only an item page - a
   filmmaker's portfolio, a credit, an affiliate or home link never - and a refused one costs no try (findings 11 + 15)
7. a stock site in a reviewer's verdict is a mark only next to mark wording ("VIDEOHIVE across the middle", "Shutterstock
   watermark"): a "Getty Images" photo credit, a "Getty Images still", "Shutterstock-style" b-roll ban no channel from every shot
   and retire no subject film; a news channel's one stock watermark waits for MARK_SHOTS like any mark (finding 12); a title /
   end card verdict is a "screen" verdict, not a slide one (finding 13)
8. the redo: a title refusal bans its channel from that shot only (a clean upload of it on the next redo shot is kept), the
   title rule reads the fetch's own line words (its searches too), a Getty credit on one shot keeps the channel's clips on the
   others, a code screen is kept after a "title card" verdict on a line about code - a 1-2 line card is not (findings 11-13)
9. (2026-11-15 review 3) a light text screen of 3+ lines (a white "THANKS FOR WATCHING / NEW VIDEOS EVERY FRIDAY / SUBSCRIBE FOR
   MORE" end screen, a chapter list typed dark on a light page) keeps its exemption only on a line that names the page itself (a
   letter, a book, a newspaper ...) - never on a topic word ("He downloaded the app ...", "... gambling online ..."), in the fetch
   and in the redo after a "title card" / "end card" verdict (a code screen on a line about code is still kept there); a stock
   re-upload's title with no separator ("Videohive Abstract Technology Background 4K", "Storyblocks Blue Network Loop 4K") is
   refused while news about the companies passes; "VIDEOHIVE written across the frame", "... stamped over the footage", "...
   repeated across the screen", "in large grey letters", "a faint videohive overlay" are a stock mark (the re-uploader banned at
   once, a subject film retired) - a Getty photo credit still is not
10. (2026-11-16 review 4) a Getty credit written / burnt in / in small letters in a corner or under the photo ("'Getty Images'
   burnt into the lower right corner of the still", "photo credit 'AFP / Getty Images' written below the picture") is no stock
   mark - no channel banned from every shot, no subject film retired - while a stock mark across the picture still
   bans its re-uploader at once; a news outlet's / agency's channel (Associated Press, Bloomberg Television, CNN, Reuters ...) is a
   news channel (one watermark verdict waits for MARK_SHOTS, its clean clip on another redo shot is kept); the bug's download
   screen in bold fonts (Montserrat Bold, Poppins Bold, Arial Bold, Impact - 4-6 counted lines, 2 rows) is refused on a line about
   code and, light, on a line about letters; a light report page is kept on "The leaked report showed ..." / "The full text of the
   agreement ..." and still refused on the 'app' line
11. the real shot loop (a fake search + download): the subject's topic word keeps no text screen; a text screen in ONE of the 3
   frames (a chapter card dissolving in) is that moment's - another moment of the same video, on every shot - and a 2nd such moment
   for one shot leaves the video for that shot (findings 10 + 14)
No network, no picture-check model (YTA_NO_GATE=1): temp folders, ffmpeg makes the clips."""
import os as _yo, sys as _ys; _ys.path.insert(0, _yo.path.dirname(_yo.path.dirname(_yo.path.abspath(__file__))))  # licence: also when run by path
from yta_license import require as _yta_require; _yta_require()
import contextlib, io, json, os, re, shutil, socket, subprocess, sys, tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
os.environ["YTA_NO_GATE"] = "1"                                   # (no picture-check model: titles, OpenCV and the redo's rules)
TMP = tempfile.mkdtemp(prefix="yta_stockmark_selftest_")


def _no_net(*a, **k):
    raise RuntimeError("a network call in the stock-mark selftest")


socket.socket.connect = _no_net
from studio import gate as G, review as R                         # noqa: E402

N = [0]


def ok(cond, what, more=""):
    N[0] += 1
    if not cond:
        shutil.rmtree(TMP, ignore_errors=True)
        raise SystemExit(f"FAILED: {what}" + (f"\n{more}" if more else ""))
    print(f"  ok  {what}")


try:
    print("1. a title naming a stock site = a watermarked stock-site preview (its mark is on every frame)")
    for t in ("Network Connection Technology Background | Videohive", "Envato Elements - Abstract Blue Plexus Loop",
              "Pond5 preview: digital data tunnel", "Shutterstock footage - global network 4K", "Storyblocks: Data Center Servers",
              "Motion Array - Tech Background Loop", "Adobe Stock video: blue particles", "Depositphotos - binary code stream",
              "iStock - cyber security animation", "Alamy stock video: city at night", "Dreamstime footage: circuit board",
              "123RF - futuristic HUD", "Getty Images: stock market screens", "VIDEOHIVE - Technology Plexus 4K"):
        r = G.title_reason(t, "The internet connects every server on the planet.")
        ok(bool(r) and r.startswith("watermarked stock-site preview"), f"refused: {t!r} ({r})")
    r = G.title_reason("Videohive - Abstract Network", "the trailer shows a network", work=True)
    ok(bool(r) and "stock-site preview" in r, f"...in a commentary video too ({r})")
    ok(G.title_reason("Shutterstock stock video preview", "Shutterstock's shares fell ten percent after the deal.") is None,
       "a line that names the site keeps it (a video about Shutterstock)")
    for t in ("Getty Center museum walking tour", "A quiet pond at sunset, 5 minutes", "Stock market crash explained live",
              "Free Stock Footage 4K - ocean waves", "Data center servers in 4K", "Network cables in a server room",
              "Koi pond 5 hours of relaxing water", "Islamyat lesson 3"):
        r = G.title_reason(t, "The servers hum all night.")
        ok(r is None or "stock-site" not in r, f"...never a namesake or a free-footage title: {t!r} ({r})")

    print("2. a description linking a stock site's sale page: a preview re-upload, refused before any byte")
    for dsc in ("Download this template: https://videohive.net/item/network-background/12345678",
                "To download this video click the link below\nhttps://elements.envato.com/abstract-network-ABC123",
                "Buy it here: https://www.shutterstock.com/video/clip-1234567-blue-network",
                "Full clip: https://www.pond5.com/stock-footage/item/1234567-data-tunnel",
                "Preview of https://www.gettyimages.com/detail/video/global-network-stock-footage/1234567"):
        r = G.reupload_desc_reason(dsc, "Tech Backgrounds HD")
        ok(bool(r) and "stock-site preview" in r, f"refused: {dsc.splitlines()[0][:60]!r} ({r})")
    for dsc in ("Footage: Getty Images. Music: our own.", "We filmed this ourselves with a drone.", "",
                "Subscribe for more server room b-roll, shot on a Sony A7S III.",
                "Licensing for news use: https://www.gettyimages.com/license-agreement - our own reporting"):
        ok(G.reupload_desc_reason(dsc, "Some Channel") is None, f"...never a credit or a plain description: {dsc[:50]!r}")

    print("3. text-only screens (synthetic frames, refused like a slide)")
    from PIL import Image, ImageDraw, ImageFont
    import numpy as np
    FONT = os.path.join(ROOT, "library", "fonts", "Anton-Regular.ttf")
    MONO = next((p for p in (r"C:\Windows\Fonts\consola.ttf", r"C:\Windows\Fonts\cour.ttf",
                             "/System/Library/Fonts/Menlo.ttc", "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf")
                 if os.path.exists(p)), FONT)

    def clip(name, im, secs=3):
        """a still frame -> a short H.264 clip (the fetch's clips are videos)"""
        png, mp4 = os.path.join(TMP, name + ".png"), os.path.join(TMP, name + ".mp4")
        im.save(png)
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-loop", "1", "-i", png, "-t", str(secs), "-r", "10", "-vf", "scale=1280:720",
                        "-c:v", "libx264", "-preset", "ultrafast", "-pix_fmt", "yuv420p", mp4], check=True)
        return mp4

    def lines_im(rows, bg, fg, font, size, x=None, y0=None, gap=1.5, w=1920, h=1080, extra=None):
        im = Image.new("RGB", (w, h), bg)
        dr = ImageDraw.Draw(im)
        f = ImageFont.truetype(font, size)
        y = y0 if y0 is not None else (h - len(rows) * size * gap) / 2
        for row in rows:
            tw = dr.textlength(row, font=f)
            dr.text((x if x is not None else (w - tw) / 2, y), row, font=f, fill=fg)
            y += size * gap
        if extra:
            extra(dr)
        return im

    arrow = lambda dr: dr.polygon([(910, 820), (1010, 820), (960, 900)], fill=(255, 210, 63))
    DL = clip("download", lines_im(["TO DOWNLOAD THIS VIDEO", "CLICK THE LINK BELOW"], (18, 20, 42), (255, 255, 255), FONT, 96,
                                   extra=arrow))
    BOOK = clip("chapters", lines_im(["Chapter 1: The Long Road North", "Chapter 2: Winter at the Pass", "Chapter 3: The Siege",
                                      "Chapter 4: A Letter from Home", "Chapter 5: The Last March", "Chapter 6: After the War"],
                                     (0, 0, 0), (235, 235, 235), FONT, 64, x=260))
    for path, what in ((DL, "the 'to download this video click the link below' screen"), (BOOK, "the chapter list on black")):
        G.prefetch(path)
        r = G.slide_reason(path, "")
        ok(bool(r) and r.startswith("slide / "), f"{what}: refused on a neutral line ({r})")
    r = G.slide_reason(BOOK, "His book changed how a whole generation saw the war.")
    ok(bool(r) and "text screen" in r, f"...the chapter list on black on a line about a book too - a typed list is no filmed book ({r})")
    r = G.slide_reason(DL, "Her letters were read aloud in court.")
    ok(bool(r) and "text screen" in r, f"...the download screen on a line about letters too ({r})")
    rnd = np.random.default_rng(7)
    code = ["0x7f3a: mov eax, [ebp+8]  ; load key", "if (auth.token == null) { retry(); }", "for i in range(len(buf)): x ^= buf[i]",
            "curl -s http://10.0.0.7/admin --data @dump", "SELECT * FROM users WHERE id = 1 OR 1=1;", "ssh root@192.168.1.4 -p 2222",
            "def crack(h): return brute(h, charset)", "while True: sock.send(payload)", "chmod +x exploit && ./exploit", "echo $PATH"]
    CODE = clip("code", lines_im(code, (5, 8, 5), (40, 255, 90), MONO, 44, x=120, y0=120, gap=1.6))
    ok(G.slide_reason(CODE, "Hackers broke into the bank's servers in under an hour.") is None,
       "kept: a code screen on a line about hackers (a line about screens / code keeps its text screens)")
    PAGE = clip("page", lines_im(["My dearest Anna,", "The winter here is long and the nights are cold.",
                                  "We march again at dawn, and I think of home.", "Kiss the children for me.", "Your loving husband,",
                                  "Thomas"], (238, 232, 218), (40, 34, 30), FONT, 54, x=240))
    ok(G.slide_reason(PAGE, "His last letter reached her a month after the battle.") is None,
       "kept: a light page on a line about a letter (a scanned letter is the letter)")
    street = (rnd.normal(110, 38, (1080, 1920, 3)).clip(0, 255)).astype("uint8")
    sim = Image.fromarray(street)
    ImageDraw.Draw(sim).rectangle([600, 300, 1320, 420], fill=(20, 60, 140))
    ImageDraw.Draw(sim).text((640, 315), "MAIN STREET", font=ImageFont.truetype(FONT, 80), fill=(255, 255, 255))
    SIGN = clip("sign", sim)
    ok(G.slide_reason(SIGN, "") is None, "kept: a street sign in a textured street (real footage has grain and edges)")
    lib = os.path.join(ROOT, "library", "stock")
    names = sorted(f for f in os.listdir(lib) if f.endswith(".mp4")) if os.path.isdir(lib) else []
    hit = []
    for n in names:
        p = os.path.join(lib, n)
        G.prefetch(p)
        r = G.slide_reason(p, "")
        if r and "text screen" in r:
            hit.append(f"{n}: {r}")
    ok(names and not hit, f"none of the {len(names)} shipped library clips is a text screen" + (f": {hit}" if hit else ""))

    print("4. the review and its redo")
    ok("overlay" in R._miss_kinds("VIDEOHIVE across the middle of the network graphic"),
       "a reviewer's 'VIDEOHIVE across the middle' is a burnt-in mark verdict (overlay)")
    ok("overlay" in R._miss_kinds("faint Envato Elements preview mark"), "...and 'Envato Elements preview mark'")
    for p in ("a text-only screen: a list of chapter titles", "'to download this video click the link below' screen",
              "black screen with a book's chapter list", "an end screen with a download link"):   # (2026-11-15 review, finding 13:
        ok("screen" in R._miss_kinds(p), f"a text-screen verdict: {p!r} ({R._miss_kinds(p)})")  # a kind of its own, not "slide")
    plan = {"shots": [{"id": 1, "miss_why": {"kinds": ["overlay"], "problem": "videohive preview watermark across the picture",
                                             "channel": "Tech Loops HD"}},
                      {"id": 2, "miss_why": {"kinds": ["overlay"], "problem": "a channel logo in the corner", "channel": "Drone Co"}}]}
    own, wide = R._mark_chans(plan)
    ok("techloopshd" in wide and "droneco" not in wide,
       f"a stock-site mark bans its channel for every shot at once; one corner logo bans only its shot ({sorted(wide)})")
    for name, txt in (("the reviewers' rules", R.RULES), ("the reviewers' hard misses", R.HARD)):
        ok(re.search(r"videohive", txt, re.I) and re.search(r"stock site", txt, re.I) and re.search(r"text-only screen", txt, re.I)
           and re.search(r"chapter", txt, re.I) and re.search(r"click the link below|download", txt, re.I),
           f"{name} name stock-site preview marks and text-only screens")
    qc = open(os.path.join(ROOT, "studio", "qc_gemini.py"), encoding="utf-8").read()
    qp = qc[qc.find('PROMPT = """'):qc.find('"""', qc.find('PROMPT = """') + 12)]
    ok(re.search(r"videohive", qp, re.I) and re.search(r"text-only screen", qp, re.I),
       "the studio's AI check (qc_gemini) flags them too")

    # the redo: a fake project, the review's verdict on shot 1 / 2, then a "fetch" that brings back the wrong kind again
    cwd = os.getcwd()
    os.chdir(TMP)
    try:
        slug = "sm"
        P = os.path.join("projects", slug)
        os.makedirs(os.path.join(P, "media")); os.makedirs(os.path.join(P, "review"))
        good = clip("good", Image.fromarray((rnd.normal(120, 40, (720, 1280, 3)).clip(0, 255)).astype("uint8")))
        for k in (1, 2):
            shutil.copy(good, os.path.join(P, "media", f"shot_{k}.mp4"))
        shots = [{"id": 1, "start": 0.0, "kind": "video", "queries": ["global network"], "must_show": "a global network",
                  "miss": "hard", "miss_why": {"kinds": ["overlay"], "problem": "videohive watermark", "channel": "Old Chan"}},
                 {"id": 2, "start": 4.0, "kind": "video", "queries": ["old library"], "must_show": "an old library",
                  "miss": "hard", "miss_why": {"kinds": ["slide"], "problem": "a text-only screen: a chapter list"}}]
        reg = {str(k): {"platform": "youtube", "id": f"old{k}xxxxxxx"[:11], "title": f"old clip {k}", "channel": "Old Chan",
                        "kind": "video", "file": f"media/shot_{k}.mp4", "from": 1, "to": 5} for k in (1, 2)}
        json.dump({"shots": shots}, open(os.path.join(P, "plan.json"), "w", encoding="utf-8"))
        json.dump(reg, open(os.path.join(P, "sources.json"), "w", encoding="utf-8"))
        ws = [{"w": w, "s": 0.2 + i * 0.4, "e": 0.5 + i * 0.4} for i, w in enumerate("The network spans the globe".split())]
        ws += [{"w": w, "s": 4.2 + i * 0.4, "e": 4.5 + i * 0.4} for i, w in enumerate("His book sat in the old library".split())]
        json.dump({"duration": 8.0, "words": ws}, open(os.path.join(P, "words.json"), "w", encoding="utf-8"))
        with contextlib.redirect_stdout(io.StringIO()):
            before = R.redo_before(slug, [1, 2])
        shutil.copy(good, os.path.join(P, "media", "shot_1.mp4"))
        shutil.copy(DL, os.path.join(P, "media", "shot_2.mp4"))    # (2 lines: no slide, no burnt-in mark - only the text-screen test)
        new = {"1": dict(reg["1"], id="newvid00001", title="Global Network Plexus Background | Videohive", channel="Loops Daily"),
               "2": dict(reg["2"], id="newvid00002", title="Old library interior", channel="Library Walks")}
        json.dump(new, open(os.path.join(P, "sources.json"), "w", encoding="utf-8"))
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            refused = R._redo_check(slug, [1, 2], before)
        reg2 = json.load(open(os.path.join(P, "sources.json"), encoding="utf-8"))
        pl2 = json.load(open(os.path.join(P, "plan.json"), encoding="utf-8"))
        s1 = next(s for s in pl2["shots"] if s["id"] == 1)
        ok(1 in refused and "stock-site preview" in refused[1][0] and reg2["1"]["id"] == "old1xxxxxxx",
           f"the redo refuses a new clip whose title names a stock site - its old clip is back ({refused.get(1)})", out.getvalue())
        ok("Loops Daily" in (s1.get("avoid_channels") or []) and "newvid00001" in (s1.get("avoid") or []),
           f"...its video avoided, its channel banned for the shot ({s1.get('avoid_channels')}, {s1.get('avoid')})")
        ok(2 in refused and "text screen" in refused[2][0] and reg2["2"]["id"] == "old2xxxxxxx",
           f"a shot refused for a text-only screen: the redo refuses a new text screen (a 2-line card: on any line) ({refused.get(2)})",
           out.getvalue())
    finally:
        os.chdir(cwd)

    # ================================================================== the review of 2026-11-15 (findings 10-15)
    from PIL import ImageFilter
    LW = (lambda words, said: G.LineWords(words, said)) if hasattr(G, "LineWords") else (lambda words, said: words)

    def ffv(*a):
        subprocess.run(["ffmpeg", "-v", "error", "-y", *a], check=True)

    def png(name, im):
        p = os.path.join(TMP, name + ".png")
        im.save(p)
        return p

    ENCV = ("-c:v", "libx264", "-preset", "ultrafast", "-pix_fmt", "yuv420p")
    print("5. a text-only screen keeps its exemption only from the line's own on-screen words (finding 10)")
    DLA = os.path.join(TMP, "dl_anim.mp4")       # the bug's download screen, moving as end screens do (a slow zoom: no still)
    ffv("-i", png("dl_big", lines_im(["TO DOWNLOAD THIS VIDEO", "CLICK THE LINK BELOW"], (18, 20, 42), (255, 255, 255), FONT, 96,
                                     extra=arrow)),
        "-vf", "zoompan=z='1+0.0008*on':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=140:s=1280x720:fps=10", *ENCV, DLA)
    CHA = os.path.join(TMP, "chapters_scroll.mp4")   # the chapter list on black, scrolling slowly
    ffv("-loop", "1", "-framerate", "10", "-i",
        png("ch_tall", lines_im(["Chapter 1: The Long Road North", "Chapter 2: Winter at the Pass", "Chapter 3: The Siege",
                                 "Chapter 4: A Letter from Home", "Chapter 5: The Last March", "Chapter 6: After the War"],
                                (0, 0, 0), (235, 235, 235), FONT, 64, x=260, h=1300)),
        "-t", "14", "-vf", "scale=1280:-2,crop=1280:720:0:'min(ih-720,t*10)'", *ENCV, CHA)
    for p in (DLA, CHA):
        G.prefetch(p)
    ok(G.file_reason(DLA) is None and G.file_reason(CHA) is None, "the moving screens pass the still-picture rule (only the "
                                                                  "text-screen test can refuse them)")
    for path, words, what in (
            (DLA, "The dark side of online gambling Two million people signed up in the first year. crowd signing up phone",
             "the moving download screen, the fetch's words for the subject 'online gambling'"),
            (CHA, "How the internet changed reading His book changed how a whole generation saw the war. old book pages close "
                  "up library shelves", "the scrolling chapter list, the subject 'the internet' on a line about a book"),
            (DL, "Two million people downloaded the app in its first year.", "the download screen on a line that says 'app'"),
            (DL, "The hackers' code ran on every screen in the bank.", "the download screen (2 lines) on a line about code"),
            (CHA, LW("Learn Python coding He lost his house in a single night. empty house at dawn",
                     "He lost his house in a single night."), "the chapter list, 'coding' only in the subject - not the line")):
        r = G.slide_reason(path, words)
        ok(bool(r) and "text screen" in r, f"refused: {what} ({r})")
    ok(G.slide_reason(CODE, LW("Learn Python coding Hackers broke into the bank's servers in under an hour. hacker code",
                               "Hackers broke into the bank's servers in under an hour.")) is None,
       "kept: a code screen on a line about hackers (the line's own words)")
    ok(G.slide_reason(PAGE, LW("The war letters His last letter reached her a month after the battle. old letter",
                               "His last letter reached her a month after the battle.")) is None,
       "kept: a light page on a line about a letter")

    print("6. a stock site in a title counts only as its source; a description link only as an item page (findings 11 + 15)")
    for t, line in (("Adobe Stock Falls 14% After Earnings Report", "Adobe's stock dropped fourteen percent after its earnings report."),
                    ("Getty Images loses High Court case against Stability AI | BBC News", "Getty sued Stability AI in London."),
                    ("Shutterstock and Getty Images complete merger | Reuters", "The two biggest stock photo companies merged."),
                    ("Adobe Stock: Buy or Sell?", "Investors are watching the next quarter."),
                    ("Huge Buying Opportunity? | Adobe Stock", "Investors are watching the next quarter."),
                    ("Shutterstock CEO on the AI licensing deal with OpenAI", "The deal pays photographers for their pictures.")):
        r = G.title_reason(t, line)
        ok(r is None or "stock-site" not in r, f"passes: news about the company - {t!r} ({r})")
    for t in ("Glitch Logo Reveal - After Effects Template (Videohive)", "shutterstock_1084567890", "iStock-1167236458",
              "Videohive 12345678 Epic Trailer", "Corporate Slideshow | Envato Elements", "Data tunnel royalty free stock footage Pond5"):
        r = G.title_reason(t, "The internet connects every server on the planet.")
        ok(bool(r) and r.startswith("watermarked stock-site preview"), f"...a preview still is: {t!r} ({r})")
    for dsc in ("Aerial footage of the Dolomites, shot by me on a DJI Mavic 3 Pro. License this footage: "
                "https://www.pond5.com/artist/skyhighdrone",
                "4K drone footage, filmed and edited by SkyHigh Drone. My stock portfolio: https://www.shutterstock.com/g/skyhighdrone",
                "Some b-roll licensed from Storyblocks (storyblocks.com/video)",
                "Shot on Sony FX3, all footage mine. Get 2 extra months of Artgrid: https://artgrid.io/?ref=skyhigh",
                "Filmed by me in Iceland. Templates I use: https://elements.envato.com/?ref=skyhigh",
                "My own timelapse. Presets I use: https://motionarray.com/?ref=creator",
                "Additional footage licensed via Pond5 (pond5.com).", "Stock footage: https://www.storyblocks.com/"):
        r = G.reupload_desc_reason(dsc, "SkyHigh Drone")
        ok(r is None, f"passes: a portfolio / credit / affiliate / home link - {dsc[-48:]!r} ({r})")
    for dsc in ("Preview: https://www.istockphoto.com/video/aerial-view-of-the-city-gm1167236458-321012345",
                "Licensed clip https://stock.adobe.com/video/blue-particles-loop/123456789",
                "Get it: https://www.storyblocks.com/video/stock/abstract-blue-background-r7ma8eoqgkf0ebkd8",
                "Template: https://motionarray.com/stock-video/aerial-city-1234567/"):
        r = G.reupload_desc_reason(dsc, "Tech Backgrounds HD")
        ok(bool(r) and "stock-site preview" in r, f"...an item page still is: {dsc[:60]!r} ({r})")
    from studio import fetch as F
    why = G.reupload_desc_reason("Download this template: https://videohive.net/item/network-background/12345678", "Loops")
    ok(F._doomed(RuntimeError(why), "loops000001"), f"a refused item link costs no try - no slower way, no 'download failed' ({why})")

    print("7. a stock site in a reviewer's verdict is a mark only next to mark wording; a title card is a screen verdict "
          "(findings 12 + 13)")
    GCRED = "a 'Getty Images' photo credit burnt into the lower right corner of the still"
    for p, want in (("generic Shutterstock-style office b-roll, not the bank's lobby", []),
                     ("a Getty Images still of a different bank, not the one named", []),
                     (GCRED, ["overlay"]),
                     ("REX/Shutterstock credit text on the photo in the corner", ["overlay"]),
                     ("VIDEOHIVE across the middle of the network graphic", ["overlay"]),
                     ("opens on a title card, not the code", ["screen"]),
                     ("an end card asking to subscribe", ["screen"]),
                     ("a title screen with the show's name, not the map", ["screen"]),
                     ("a screen recording, not the hack", ["slide"])):
        ok(R._miss_kinds(p) == want, f"kinds of {p!r}: {R._miss_kinds(p)} (want {want})")
    ok(not F.FILM_RETIRE.search(GCRED) and F.FILM_RETIRE.search("a faint VIDEOHIVE watermark across the middle"),
       "a Getty photo credit retires no subject film (one take's credit); a stock watermark does")
    mk = lambda i, p, ch: {"id": i, "miss_why": {"kinds": R._miss_kinds(p), "problem": p, "channel": ch}}
    own, wide = R._mark_chans({"shots": [mk(3, GCRED, "BBC News")]})
    ok(not wide and own.get(3) == {"bbcnews"}, f"one Getty credit bans its channel from that shot only ({own}, {sorted(wide)})")
    own, wide = R._mark_chans({"shots": [mk(3, "GETTY IMAGES watermark on the archive photo shown in the news report", "BBC News")]})
    ok(not wide, f"...a news channel's one stock watermark too - MARK_SHOTS as any mark ({sorted(wide)})")
    own, wide = R._mark_chans({"shots": [mk(3, "a faint VIDEOHIVE watermark across the middle of the network graphic",
                                            "Tech Loops HD")]})
    ok(wide == {"techloopshd"}, f"...a stock preview mark on a re-uploader's clip still bans it at once ({sorted(wide)})")
    cwd = os.getcwd()
    os.chdir(TMP)
    try:
        root = os.path.join("projects", "film")
        os.makedirs(os.path.join(root, "pool"))
        open(os.path.join(root, "pool", "film1.mp4"), "wb").close()
        json.dump({"subject": "the banking crisis", "films": [{"id": "FILMFILM001", "name": "film1", "title": "The 2008 crash"}]},
                  open(os.path.join(root, "pool", "subject_films.json"), "w", encoding="utf-8"))
        fplan = {"subject": "the banking crisis", "shots": [{"id": 3, "start": 0.0, "text": "The banks fell.", "miss": "hard",
                                                             "queries": ["bank crisis"]}]}
        fe = {"platform": "youtube", "id": "FILMFILM001", "channel": "Channel 4 News", "title": "The 2008 crash", "kind": "video",
              "file": "media/shot_3.mp4", "film": "film1", "take": [10.0, 14.0]}
        with contextlib.redirect_stdout(io.StringIO()):
            R._verdict(fplan, fplan["shots"][0], {"problem": GCRED, "fix": "another clip"}, fe, root)
        st = json.load(open(os.path.join(root, "pool", "subject_films.json"), encoding="utf-8"))
        mw3 = fplan["shots"][0].get("miss_why") or {}
        ok(not st["films"][0].get("bad") and mw3.get("take") == [10.0, 14.0] and not fplan["shots"][0].get("avoid_channels"),
           f"...the subject film's take with a Getty credit: that take only - no retired film, no channel ban "
           f"({st['films'][0].get('bad')}, take {mw3.get('take')}, {fplan['shots'][0].get('avoid_channels')})")
    finally:
        os.chdir(cwd)

    print("8. the redo (findings 11-13)")

    def redo(slug, shots, reg, new, verdicts=(), subject="", files=None):
        """a fake project: the review's verdicts (review._verdict - the real path), redo_before, the redo fetch's new clips (new:
        {id: (entry changes, clip file)}), then review._redo_check -> (refused, plan.json after, sources.json after, console)"""
        P = os.path.join("projects", slug)
        os.makedirs(os.path.join(P, "media")); os.makedirs(os.path.join(P, "review"))
        plan = {"subject": subject, "shots": shots}
        for i, prob in verdicts:
            s = next(x for x in shots if x["id"] == i)
            s["miss"] = "hard"
            with contextlib.redirect_stdout(io.StringIO()):
                R._verdict(plan, s, {"problem": prob, "fix": "show the line"}, reg[str(i)], P)
        for k, e in reg.items():
            shutil.copy((files or {}).get(k, good), os.path.join(P, e["file"]))
        json.dump(plan, open(os.path.join(P, "plan.json"), "w", encoding="utf-8"))
        json.dump(reg, open(os.path.join(P, "sources.json"), "w", encoding="utf-8"))
        ws = []
        for s in shots:
            ws += [{"w": w, "s": s["start"] + 0.2 + j * 0.3, "e": s["start"] + 0.4 + j * 0.3} for j, w in enumerate(s["text"].split())]
        json.dump({"duration": shots[-1]["start"] + 8.0, "words": ws}, open(os.path.join(P, "words.json"), "w", encoding="utf-8"))
        targets = [int(k) for k in new]
        with contextlib.redirect_stdout(io.StringIO()):
            before = R.redo_before(slug, targets)
        now = dict(reg)
        for k, (ch, clipf) in new.items():
            now[k] = dict(reg[k], **ch)
            shutil.copy(clipf, os.path.join(P, now[k]["file"]))
        json.dump(now, open(os.path.join(P, "sources.json"), "w", encoding="utf-8"))
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            refused = R._redo_check(slug, targets, before, again=True)
        return (refused, json.load(open(os.path.join(P, "plan.json"), encoding="utf-8")),
                json.load(open(os.path.join(P, "sources.json"), encoding="utf-8")), out.getvalue())

    yt = lambda k, ch, t="old clip": {"platform": "youtube", "id": f"old{k}xxxxxxx"[:11], "title": t, "channel": ch, "kind": "video",
                                      "file": f"media/shot_{k}.mp4", "from": 1, "to": 5}
    os.chdir(TMP)
    try:
        sh = lambda i, st, text, qs: {"id": i, "start": st, "kind": "video", "text": text, "queries": qs}
        refused, pl, rg, con = redo(
            "titleban", [sh(1, 0.0, "The network spans the globe.", ["global network"]),
                         sh(2, 4.0, "Servers hum in every data center.", ["data center servers"])],
            {"1": yt(1, "Old Chan"), "2": yt(2, "Old Chan")},
            {"1": ({"id": "loops000001", "title": "Global Network Plexus Background | Videohive", "channel": "Loops Daily"}, good),
             "2": ({"id": "loops000002", "title": "Server racks in a data center", "channel": "Loops Daily"}, good)})
        ok(1 in refused and "stock-site preview" in refused[1][0] and 2 not in refused and rg["2"]["id"] == "loops000002",
           f"a stock-site TITLE bans its channel from that shot only: the same channel's clean clip on the next redo shot is kept "
           f"({refused})", con)
        refused, pl, rg, con = redo(
            "fetchwords", [sh(1, 0.0, "Its New York office holds the whole team.", ["Shutterstock office New York"])],
            {"1": yt(1, "Old Chan")},
            {"1": ({"id": "office00001", "title": "New York office tour - Shutterstock", "channel": "Office Tours HD"}, good)},
            subject="the stock photo business")
        ok(not refused and rg["1"]["id"] == "office00001",
           f"the redo's title rule reads the fetch's own line words (its searches name the site: the fetch kept it) ({refused})", con)
        six = [sh(i, 5.0 * (i - 1), f"Line {i}: the banks borrowed more every year.", [f"bank crisis {i}"]) for i in range(1, 7)]
        regb = {str(i): yt(i, "BBC News" if i == 3 else "Some Channel") for i in range(1, 7)}
        refused, pl, rg, con = redo(
            "gettycredit", six, regb,
            {"5": ({"id": "bbcnews0005", "title": "Bank of England statement 2008", "channel": "BBC News"}, good)},
            verdicts=[(3, GCRED)], subject="the 2008 banking crisis")
        ok(not refused and rg["5"]["id"] == "bbcnews0005" and not next(s for s in pl["shots"] if s["id"] == 5).get("avoid_channels"),
           f"one Getty credit on shot 3: BBC News' clean clip on redo shot 5 is kept ({refused})", con)
        refused, pl, rg, con = redo(
            "titlecard", [sh(1, 0.0, "The hackers' code ran on every screen in the bank.", ["hacker code screen"]),
                          sh(2, 6.0, "The raiders drove off before dawn.", ["night road car"])],
            {"1": yt(1, "Heist Stories", "The Bank Job - documentary"), "2": yt(2, "Heist Stories", "The Bank Job - documentary")},
            {"1": ({"id": "codeloop001", "title": "Hacker terminal scrolling code 4K", "channel": "Neon Circuit Visuals"}, CODE),
             "2": ({"id": "dlscreen002", "title": "Night road", "channel": "Roadside Reels"}, DL)},
            verdicts=[(1, "opens on a title card, not the code"), (2, "a title card, not the getaway")])
        ok(1 not in refused and rg["1"]["id"] == "codeloop001" and not pl.get("avoid_channels"),
           f"a 'title card' verdict on a line about code: the redo keeps a code screen, no channel banned ({refused.get(1)})", con)
        ok(2 in refused and "text screen" in refused[2][0],
           f"...a 2-line card after a 'title card' verdict is refused on any line ({refused.get(2)})", con)
    finally:
        os.chdir(cwd)

    print("9. (2026-11-15 review 3) a light text screen on a topic line; stock titles with no separator; more mark wordings")
    # (review 2's checker: the light page's exemption read DOC_WORDS - "app", "online" kept a white end screen of 3 lines and a
    # chapter list typed dark on a light page, in the fetch and in the redo after a card verdict; the preview-context rule passed
    # "Videohive Abstract Technology Background 4K"; "VIDEOHIVE written across the frame" was no mark at all)
    END_L = os.path.join(TMP, "end_light.mp4")     # a white end screen, 3 lines, a slow zoom
    ffv("-i", png("end_light", lines_im(["THANKS FOR WATCHING", "NEW VIDEOS EVERY FRIDAY", "SUBSCRIBE FOR MORE"], (255, 255, 255),
                                        (20, 20, 20), FONT, 96)),
        "-vf", "zoompan=z='1+0.0008*on':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=140:s=1280x720:fps=10", *ENCV, END_L)
    BOOK_L = os.path.join(TMP, "chapters_light.mp4")   # the chapter list typed dark on a light page, scrolling slowly
    ffv("-loop", "1", "-framerate", "10", "-i",
        png("ch_light", lines_im(["Chapter 1: The Long Road North", "Chapter 2: Winter at the Pass", "Chapter 3: The Siege",
                                  "Chapter 4: A Letter from Home", "Chapter 5: The Last March", "Chapter 6: After the War"],
                                 (245, 242, 232), (25, 25, 25), FONT, 64, x=260, h=1300)),
        "-t", "14", "-vf", "scale=1280:-2,crop=1280:720:0:'min(ih-720,t*10)'", *ENCV, BOOK_L)
    for p in (END_L, BOOK_L):
        G.prefetch(p)
    APPL = "He downloaded the app and lost his savings in a week."
    ONLN = "He lost his house gambling online in a single night."
    for path, line, what in ((END_L, APPL, "the white 3-line end screen on a line that says 'app'"),
                             (END_L, ONLN, "...and on a line that says 'online'"),
                             (BOOK_L, APPL, "the chapter list typed dark on a light page on the 'app' line"),
                             (BOOK_L, ONLN, "...and on the 'online' line")):
        r = G.slide_reason(path, LW(f"Gambling apps {line} man on phone at night", line))
        ok(G.file_reason(path) is None and bool(r) and "text screen" in r, f"refused: {what} ({r})")
    ok(G.slide_reason(BOOK_L, LW("War memoirs His book changed how a whole generation saw the war. old book pages",
                                 "His book changed how a whole generation saw the war.")) is None,
       "kept: the light page on a line about the book itself (a scanned page)")
    os.chdir(TMP)
    try:
        refused, pl, rg, con = redo(
            "lightcard", [sh(1, 0.0, APPL, ["man on phone at night"]), sh(2, 6.0, ONLN, ["man losing money at night"]),
                          sh(3, 12.0, "The hackers' code ran on every screen in the bank.", ["hacker code screen"])],
            {"1": yt(1, "Heist Stories", "Gambling app story"), "2": yt(2, "Heist Stories", "Online gambling night"),
             "3": yt(3, "Heist Stories", "The Bank Job - documentary")},
            {"1": ({"id": "endlight001", "title": "Gambling app story", "channel": "Story Clips HD"}, END_L),
             "2": ({"id": "booklight02", "title": "Online gambling night", "channel": "Story Clips HD"}, BOOK_L),
             "3": ({"id": "codeloop003", "title": "Hacker terminal scrolling code 4K", "channel": "Neon Circuit Visuals"}, CODE)},
            verdicts=[(1, "an end card asking to subscribe, not the app"), (2, "a title card, not the gambling"),
                      (3, "opens on a title card, not the code")])
        ok(all("text screen" in (refused.get(i) or ("",))[0] for i in (1, 2)) and rg["1"]["id"] != "endlight001"
           and 3 not in refused and rg["3"]["id"] == "codeloop003",
           f"the redo after 'an end card ... not the app' / 'a title card, not the gambling': the light end screen and the light "
           f"chapter list are refused; a code screen after 'a title card, not the code' is kept ({refused})", con)
    finally:
        os.chdir(cwd)
    LOOSE = ["Videohive Abstract Technology Background 4K", "Blue Network Technology Background Videohive",
             "Plexus Network Background Videohive Free Download", "Storyblocks Blue Network Loop 4K",
             "Abstract digital network background envato elements 2023"]
    NEWS = ["Adobe Stock Falls 14% After Earnings Report", "Getty Images loses High Court case against Stability AI | BBC News",
            "Shutterstock and Getty Images complete merger | Reuters", "Getty Images CEO on AI and copyright | Bloomberg",
            "Adobe Stock contributors are angry about AI training", "Shutterstock adds a 4K AI video generator | Reuters"]
    tr = {t: G.title_reason(t, "The internet connects every server on the planet.") for t in LOOSE + NEWS}
    ok(all(tr[t] and tr[t].startswith("watermarked stock-site preview") for t in LOOSE)
       and all(not tr[t] or "stock-site" not in tr[t] for t in NEWS),
       "a stock re-upload's title with no separator / preview word (the site + a stock clip's words: background, loop, 4K ...) is "
       "refused; news about the companies still passes", "\n".join(f"{t!r}: {tr[t]}" for t in LOOSE + NEWS))
    VH = ["VIDEOHIVE written across the frame of the network graphic", "VIDEOHIVE stamped over the footage",
          "VIDEOHIVE repeated across the screen", "the clip has videohive written on it", "shows 'videohive' in large grey letters",
          "Storyblocks name repeated over the clip", "a faint videohive overlay on the network graphic",
          "VIDEOHIVE burnt in across the middle"]
    rows = [(p, R._miss_kinds(p), R._mark_chans({"shots": [mk(3, p, "Tech Loops HD")]})[1], bool(F.FILM_RETIRE.search(p)))
            for p in VH]
    _, gwide = R._mark_chans({"shots": [mk(3, GCRED, "BBC News")]})
    ok(all("overlay" in k and w == {"techloopshd"} and fr for _, k, w, fr in rows) and not gwide and not F.FILM_RETIRE.search(GCRED),
       "a reviewer's 'VIDEOHIVE written across the frame' / 'stamped over' / 'repeated across' / 'in large grey letters' / 'a faint "
       "videohive overlay' is a stock mark: overlay, the re-uploader banned at once, a subject film retired - a Getty photo credit "
       "still bans no channel from every shot", "\n".join(f"{p!r}: {k} {sorted(w)} retire={fr}" for p, k, w, fr in rows)
       + f"\ngetty credit wide={sorted(gwide)}")

    print("10. (2026-11-16 review 4) a corner credit is no stock mark; a news outlet's channel is a news channel; a 2-line card is 2 "
          "rows in any font; a light report page on a line that names it")
    # (review 3's lens: "'Getty Images' burnt into the lower right corner of the still" banned CNN from every shot after one shot and
    # retired its subject film; one Getty watermark verdict banned Associated Press / Bloomberg Television at once; the bug's own
    # download screen counted 4-9 lines in bold fonts and was kept on a line about code; a light report page was refused on "The
    # leaked report showed ...")
    import types
    GETTY = ["'Getty Images' burnt into the lower right corner of the still",
             "the still has 'Getty Images' written in small type under it",
             "'GETTY IMAGES' in small letters in the bottom corner of the photo",
             "photo credit 'AFP / Getty Images' written below the picture",
             "Getty Images text burnt in at the bottom right",
             "Reuters / Getty Images written under the archive photo",
             "'Getty Images' overlaid in the corner of the still",
             "news photo, 'Getty Images' overlay in the corner"]
    rg4 = [(p, R._miss_kinds(p), R._mark_chans({"shots": [mk(3, p, "CNN")]}), bool(F.FILM_RETIRE.search(p))) for p in GETTY]
    ok(all(not w and not fr and own == ({3: {"cnn"}} if "overlay" in k else {}) for _, k, (own, w), fr in rg4),
       "a Getty credit written / burnt in / in small letters in a corner or under the photo is no stock mark: no channel banned "
       "from every shot, no subject film retired (an overlay verdict bans its channel on that shot only, as before)",
       "\n".join(f"{p!r}: {k} own={own} wide={sorted(w)} retire={fr}" for p, k, (own, w), fr in rg4))
    VH4 = ["a faint VIDEOHIVE watermark across the middle, plus a small channel logo in the corner",
           "VIDEOHIVE written across the frame of the network graphic", "the clip has videohive written on it",
           "shows 'videohive' in large grey letters", "a faint videohive overlay on the network graphic",
           "VIDEOHIVE written in big letters across the frame", "VIDEOHIVE written across the frame, plus a small logo in the corner"]
    _, vw = R._mark_chans({"shots": [mk(3, p, "Tech Loops HD") for p in VH4[:1]]})
    ok(vw == {"techloopshd"} and all(R._mark_chans({"shots": [mk(3, p, "Tech Loops HD")]})[1] == {"techloopshd"} for p in VH4)
       and all(F.FILM_RETIRE.search(p) for p in VH4),
       "...a stock mark across the picture still bans its re-uploader at once and retires a subject film (a logo in the corner "
       "beside it changes nothing)")
    _, cw = R._mark_chans({"shots": [mk(3, "a small Shutterstock watermark in the bottom corner", "Tech Loops HD")]})
    ok(not cw, f"...a small stock watermark in a corner waits for MARK_SHOTS like any mark ({sorted(cw)})")
    NEWSV = "GETTY IMAGES watermark on the archive photo shown in the news report"
    nw = {ch: R._mark_chans({"shots": [mk(3, NEWSV, ch)]})[1] for ch in ("Associated Press", "AP Archive", "Bloomberg Television",
                                                                          "CNN", "Reuters", "The Guardian", "CNBC Television")}
    ok(not any(nw.values()) and R._mark_chans({"shots": [mk(3, NEWSV, "Tech Loops HD")]})[1] == {"techloopshd"},
       "a news outlet's / agency's channel (Associated Press, Bloomberg Television, CNN, Reuters, The Guardian ...) is a news "
       "channel: one stock watermark verdict waits for MARK_SHOTS; a re-uploader is still banned at once", str(nw))
    os.chdir(TMP)
    try:
        root4 = os.path.join("projects", "film4")
        os.makedirs(os.path.join(root4, "pool"))
        open(os.path.join(root4, "pool", "film1.mp4"), "wb").close()
        json.dump({"subject": "Silicon Valley Bank collapse", "films": [{"id": "CNNFILM0001", "name": "film1",
                                                                          "title": "How SVB collapsed | CNN"}]},
                  open(os.path.join(root4, "pool", "subject_films.json"), "w", encoding="utf-8"))
        fplan4 = {"subject": "Silicon Valley Bank collapse",
                  "shots": [{"id": i, "start": 5.0 * i, "text": f"line {i}", "queries": ["silicon valley bank"]} for i in range(1, 7)]}
        fplan4["shots"][2]["miss"] = "hard"
        fe4 = {"platform": "youtube", "id": "CNNFILM0001", "channel": "CNN", "title": "How SVB collapsed | CNN", "kind": "video",
               "file": "media/shot_3.mp4", "film": "film1", "take": [30.0, 36.0]}
        with contextlib.redirect_stdout(io.StringIO()):
            R._verdict(fplan4, fplan4["shots"][2], {"problem": GETTY[0], "fix": "another shot of the bank"}, fe4, root4)
        st4 = json.load(open(os.path.join(root4, "pool", "subject_films.json"), encoding="utf-8"))
        b5 = F._chan_bans(types.SimpleNamespace(plan=fplan4, com=False), fplan4["shots"][4])
        ok(not st4["films"][0].get("bad") and "cnn" not in b5,
           f"...the review's verdict on a CNN subject film's take ('{GETTY[0]}'): the film stays, CNN is not banned on another "
           f"shot ({st4['films'][0].get('bad')}, shot 5 bans {sorted(b5)})")
        for ch, slug4 in (("Associated Press", "newsap"), ("Bloomberg Television", "newsbb")):
            six = [sh(i, 5.0 * (i - 1), f"Line {i}: the banks borrowed more every year.", [f"bank crisis {i}"]) for i in range(1, 7)]
            regn = {str(i): yt(i, ch if i == 3 else "Some Channel") for i in range(1, 7)}
            refused, pl, rg, con = redo(
                slug4, six, regn,
                {"5": ({"id": f"{slug4}00005", "title": "Bank of England statement 2008", "channel": ch}, good)},
                verdicts=[(3, NEWSV)], subject="the 2008 banking crisis")
            ok(not refused and rg["5"]["id"] == f"{slug4}00005"
               and not next(s for s in pl["shots"] if s["id"] == 5).get("avoid_channels"),
               f"one Getty watermark verdict on {ch}'s still (shot 3): its clean clip on redo shot 5 is kept ({refused})", con)
    finally:
        os.chdir(cwd)
    # the bug's own 2-line download screen in bold fonts (2 rows, whatever the font) - on the code line, light on the letter line
    BOLD = [(n, p) for n, p in (("Montserrat Bold", os.path.join(ROOT, "library", "fonts", "Montserrat-Bold.ttf")),
                                ("Poppins Bold", os.path.join(ROOT, "library", "fonts", "Poppins-Bold.ttf")),
                                ("Arial Bold", r"C:\Windows\Fonts\arialbd.ttf"), ("Impact", r"C:\Windows\Fonts\impact.ttf"))
            if os.path.exists(p)]
    CODEL, LETL = "The hackers' code ran on every screen in the bank.", "Her letters were read aloud in court."
    res6 = []
    for name, fp in BOLD:
        for tone, bg, fg in (("dark", (18, 20, 42), (255, 255, 255)), ("light", (250, 250, 248), (18, 20, 42))):
            p6 = clip(f"dl_{name.split()[0].lower()}_{tone}", lines_im(["TO DOWNLOAD THIS VIDEO", "CLICK THE LINK BELOW"], bg, fg, fp,
                                                                       96, extra=arrow))
            G.prefetch(p6)
            res6.append((f"{name} {tone}", G.slide_reason(p6, CODEL), G.slide_reason(p6, LETL)))
    ok(len(BOLD) >= 2 and all(rc and "text screen" in rc and rl and "text screen" in rl for _, rc, rl in res6),
       f"the 2-line download screen in {', '.join(n for n, _ in BOLD)} (dark and light) is refused on a line about code and on a "
       f"line about letters - 2 rows of text, never 4-6 lines", "\n".join(f"{n}: code={rc} | letter={rl}" for n, rc, rl in res6))
    ok(G.slide_reason(CODE, CODEL) is None and G.slide_reason(PAGE, "His last letter reached her a month after the battle.") is None,
       "...a real code screen on that code line and a light letter page on a letter line are still kept")
    # a light report page (20+ lines of a document, scrolling) on a line that names the report / the text of the agreement
    SERIF = next((p for p in (r"C:\Windows\Fonts\times.ttf", os.path.join(ROOT, "library", "fonts", "Inter.ttf")) if os.path.exists(p)))
    DOCP = os.path.join(TMP, "doc_page.mp4")
    dim = Image.new("RGB", (1600, 2000), (252, 252, 250))
    ddr = ImageDraw.Draw(dim)
    ddr.text((140, 120), "CONFIDENTIAL - INTERNAL REVIEW", font=ImageFont.truetype(SERIF, 54), fill=(20, 20, 20))
    ddr.text((140, 200), "Findings of the 2014 component audit", font=ImageFont.truetype(SERIF, 38), fill=(60, 60, 60))
    dws = ("the audit team found that the actuator housing failed under repeated load cycles and that the supplier had been "
           "informed of the defect in march while production continued at the same rate through the summer").split()
    for ln in range(40):
        ddr.text((140, 300 + ln * 42), " ".join(dws[(ln * 9 + j) % len(dws)] for j in range(11))[:78],
                 font=ImageFont.truetype(SERIF, 32), fill=(25, 25, 25))
    ffv("-loop", "1", "-framerate", "10", "-i", png("doc_page", dim), "-t", "6", "-vf",
        "scale=1600:-2,crop=1280:720:'(iw-1280)/2':'min(ih-720,200+t*60)'", *ENCV, DOCP)
    G.prefetch(DOCP)
    dr8 = {line: G.slide_reason(DOCP, LW(f"Boeing 737 defect {line} {qs}", line)) for line, qs in (
        ("The leaked report showed the company knew about the defect since 2014.", "Boeing leaked report Boeing 737 defect"),
        ("The full text of the agreement was never made public.", "Iran nuclear agreement secret agreement document"),
        ("A 2019 internal report showed the company knew about the defect.", "Boeing internal report document"))}
    dapp = G.slide_reason(DOCP, LW(f"Gambling apps {APPL} man on phone at night", APPL))
    ok(not any(dr8.values()) and dapp and "text screen" in dapp,
       "a light report page is kept on a line that names the report / the text of the agreement - and still refused on the 'app' "
       "line", "\n".join(f"{k!r}: {v}" for k, v in dr8.items()) + f"\napp line: {dapp}")

    print("11. the real shot loop: a fake search + download (findings 10 + 14)")
    from studio import netproxy, progress, enc as ENC
    from app import status
    for k in ("YTA_PROXY", "YTA_PROXIES", "YTA_LANES_DIRECT", "YTA_MAX_LANES", "YTA_LANES_COOKIES", "YTA_NO_RANGES", "http_proxy",
              "HTTP_PROXY", "https_proxy", "HTTPS_PROXY", "YTA_GATE_EXP"):
        os.environ.pop(k, None)                            # (the member's own settings never reach the dry run)
    os.environ["YTA_NO_NVENC"] = "1"
    os.environ["YTA_NO_OVERLAY"] = "1"                     # (the overlay checks have suites of their own; here: the text screens)
    os.environ["NO_PROXY"] = os.environ["no_proxy"] = ""
    os.makedirs(os.path.join(TMP, "tmp"), exist_ok=True)
    tempfile.tempdir = os.path.join(TMP, "tmp")
    netproxy.ENV_FILE, netproxy.LANE_DIR, netproxy.ROOT = os.path.join(TMP, ".env"), os.path.join(TMP, ".lanes"), TMP
    open(netproxy.ENV_FILE, "w", encoding="utf-8").write("\n")
    netproxy._STATE.clear()
    ENC._CACHE = os.path.join(TMP, "yta_gpu_probe.json")
    SAID = []
    netproxy.say = lambda *a: SAID.append(" ".join(map(str, a)))
    progress.ROOT, status.PROJ = TMP, os.path.join(TMP, "projects")
    F.web_image = lambda *a, **k: None                     # (no web picture, no library clip: what finds nothing stays empty)
    F.local_stock = lambda *a, **k: None
    F._net_ok = lambda timeout=5.0: True                   # (online as far as the shot loop knows: its searches are faked)
    F.SEARCH_GAP_S = 0

    def scene(seed, w=2600, h=1100):
        """a photo-like scene - sky, terrain, buildings, grain, no letters"""
        r = np.random.default_rng(seed)
        y = np.linspace(0, 1, h)[:, None]
        im = Image.fromarray((np.dstack([90 + 80 * y, 120 + 70 * y, 170 + 40 * y]) * np.ones((h, w, 1))).clip(0, 255).astype("uint8"))
        d = ImageDraw.Draw(im)
        for _ in range(60):
            x0, y0, rr = int(r.integers(0, w)), int(r.integers(h // 2, h)), int(r.integers(40, 220))
            d.ellipse([x0 - rr, y0 - rr // 2, x0 + rr, y0 + rr // 2], fill=tuple(int(c) for c in r.integers(30, 120, 3)))
        for _ in range(25):
            x0, bw, bh = int(r.integers(0, w - 120)), int(r.integers(60, 180)), int(r.integers(120, 420))
            d.rectangle([x0, h // 2 + 100 - bh, x0 + bw, h // 2 + 100], fill=tuple(int(c) for c in r.integers(60, 170, 3)))
        a = np.asarray(im.filter(ImageFilter.GaussianBlur(2.5))).astype(np.float32) + r.normal(0, 9, (h, w, 3))
        return Image.fromarray(a.clip(0, 255).astype("uint8"))

    sp = png("scene", scene(1))
    card = Image.new("RGB", (1280, 720), (40, 40, 40))
    cf = ImageFont.truetype(FONT, 72)
    ImageDraw.Draw(card).text(((1280 - ImageDraw.Draw(card).textlength("CHAPTER THREE", font=cf)) / 2, 320), "CHAPTER THREE",
                              font=cf, fill=(240, 240, 240))
    PAN = "crop=1280:720:x='40+t*85':y='180+t*6'"
    FOOT, TRANS = os.path.join(TMP, "foot.mp4"), os.path.join(TMP, "trans.mp4")
    ffv("-loop", "1", "-framerate", "25", "-i", sp, "-t", "14", "-vf", PAN, *ENCV, FOOT)
    # (the same pan, a 1-line chapter card dissolving in over 1.2 s at 1.4 s, held to 3.8 s, out by 5 s: the 20 % frame (2.8 s) is
    # the card, the 50 / 80 % frames footage; a dissolve is no cut - the clip's cut check passes it)
    ffv("-loop", "1", "-framerate", "25", "-i", sp, "-loop", "1", "-framerate", "25", "-i", png("card", card), "-filter_complex",
        f"[0:v]{PAN}[f];[1:v]format=rgba,fade=in:st=1.4:d=1.2:alpha=1,fade=out:st=3.8:d=1.2:alpha=1[c];[f][c]overlay=0:0[v]",
        "-map", "[v]", "-t", "14", *ENCV, TRANS)
    LIC = "Creative Commons Attribution license (reuse allowed)"

    def dry(slug, shots, hits, files, subject=""):
        """the real shot loop (studio.fetch._fetch): a fake search (hits) and download (files(vid, n) -> the clip of the n-th
        download of vid for its shot) -> (sources.json, what it said, [(vid, shot)])"""
        d = os.path.join(TMP, "projects", slug)
        os.makedirs(d, exist_ok=True)
        json.dump({"subject": subject, "photo_every": 0, "shots": shots}, open(os.path.join(d, "plan.json"), "w", encoding="utf-8"))
        json.dump({"duration": shots[-1]["start"] + 10.0}, open(os.path.join(d, "words.json"), "w", encoding="utf-8"))
        got, titles = [], {h["id"]: h["title"] for h in hits}
        SAID.clear()

        def fake_dl(vid, dest, start, dur, total=0, tell=None):
            shot = re.search(r"shot_(\w+)", os.path.basename(dest)).group(1)
            n = sum(1 for v, s in got if v == vid and s == shot)
            got.append((vid, shot))
            shutil.copy(files(vid, n), dest)
            return {"title": titles[vid], "uploader": "Archive Films", "channel": "Archive Films", "license": LIC}
        F._yt_search = lambda q, limit=8, cc=True, own_login=True: [dict(h) for h in hits]
        F.yt_download = fake_dl
        os.chdir(TMP)
        try:
            with contextlib.redirect_stdout(io.StringIO()):
                F._fetch(slug)
        finally:
            os.chdir(cwd)
        return json.load(open(os.path.join(d, "sources.json"), encoding="utf-8")), list(SAID), got

    one = lambda text, q: [{"id": 1, "kind": "video", "start": 0, "text": text, "queries": [q]}]
    FOOTH = lambda t: {"id": "footage0001", "title": t, "duration": 300}   # (the 2nd hit, on topic too: tried after the screen)
    reg, said, got = dry("online", one("Two million people signed up in the first year.", "crowd signing up phone"),
                         [{"id": "dlscreen001", "title": "Crowd signing up on a phone", "duration": 300},
                          FOOTH("Crowd walking at night")],
                         lambda v, n: DLA if v == "dlscreen001" else FOOT, subject="The dark side of online gambling")
    ok(reg.get("1", {}).get("id") == "footage0001" and ("dlscreen001", "1") in got,
       f"the subject 'online gambling': the moving download screen is downloaded, refused, the footage taken "
       f"({reg.get('1', {}).get('id')}, {got})", "\n".join(said[-25:]))
    reg, said, got = dry("internet", one("His book changed how a whole generation saw the war.", "old book pages close up"),
                         [{"id": "chapters001", "title": "Old book pages close up", "duration": 300},
                          FOOTH("Old book pages turning")],
                         lambda v, n: CHA if v == "chapters001" else FOOT, subject="How the internet changed reading")
    ok(reg.get("1", {}).get("id") == "footage0001" and ("chapters001", "1") in got,
       f"the subject 'the internet': the chapter list on black is refused on the book line ({reg.get('1', {}).get('id')}, {got})",
       "\n".join(said[-25:]))
    DOC = {"id": "doc00000001", "title": "Johnstown Flood 1889 - archival film footage", "duration": 300}
    FLOOD = ["The dam above Johnstown gave way and the flood swept through the valley.", "The water reached the town within the hour."]
    reg, said, got = dry("moment", one(FLOOD[0], "Johnstown flood 1889 footage"), [DOC], lambda v, n: TRANS if n == 0 else FOOT)
    ok(reg.get("1", {}).get("id") == "doc00000001" and got.count(("doc00000001", "1")) == 2
       and any("text screen" in s and "another moment" in s for s in said),
       f"a chapter card in 1 of 3 frames: another moment of the same video, which is taken ({got}, {reg.get('1', {}).get('id')})",
       "\n".join(s for s in said if "text screen" in s or "NOTHING" in s))
    two = [{"id": 1, "kind": "video", "start": 0, "text": FLOOD[0], "queries": ["Johnstown flood 1889 footage"]},
           {"id": 2, "kind": "card", "start": 10, "text": "(a card)"},
           {"id": 3, "kind": "video", "start": 50, "text": FLOOD[1], "queries": ["Johnstown flood 1889 footage"]}]
    reg, said, got = dry("moment2", two, [DOC], lambda v, n: TRANS if n == 0 else FOOT)
    ok(reg.get("1", {}).get("id") == "doc00000001" and reg.get("3", {}).get("id") == "doc00000001",
       f"...on every shot: each shot's first window holds the card, both take the video's next moment - never left for the run "
       f"({got})", "\n".join(s for s in said if "text screen" in s or "left for" in s))
    reg, said, got = dry("moment3", one(FLOOD[0], "Johnstown flood 1889 footage"),
                         [DOC, {"id": "other000001", "title": "Johnstown 1889 flood aftermath film", "duration": 300}],
                         lambda v, n: TRANS if v == "doc00000001" and n < 2 else FOOT)
    ok(got.count(("doc00000001", "1")) == 2 and reg.get("1", {}).get("id") == "other000001"
       and any("2 moments" in s for s in said),
       f"...a 2nd text-screen moment of it for the same shot leaves the video for that shot ({got}, {reg.get('1', {}).get('id')})",
       "\n".join(s for s in said if "text screen" in s or "moments" in s))
finally:
    shutil.rmtree(TMP, ignore_errors=True)
print(f"ALL OK ({N[0]} checks)")
