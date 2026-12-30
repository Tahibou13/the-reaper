"""Checks for the footage gate's changes from the member report 2026-11-10 (an AI data-center video and an Ediacaran video "mostly
show random footage over the voice-over": drone-company and channel watermarks, a news ticker, a chart, captions, a captioned
drawing, stock-footage previews, a namesake anime):
  1. stock-footage sellers' watermarked previews are refused by channel (gate.channel_reason)
  1b. footage round 3, gaps 10 and 13: a broadcaster's / its show's title on someone else's channel is a re-upload
     (gate.reupload_reason - never on its own channel, never a news station - its news brands, regions and programmes, a news
     channel's own upload - or a generic word; on any line: a line naming the broadcaster keeping it is Papa Tahibou TALL's call), and so is a
     description saying the uploader does not own it (gate.reupload_desc_reason - never an owner's own "All rights reserved." /
     "... reserved to me", a music-only disclaimer - "the music in this video" too -, another thing the owner lacks ("a drone"), a
     music credit's "All rights go to the artist", a law's "Section 107", a credit to a name outside the broadcaster table, nor a
     broadcaster named after the credited name: "Video by me - as seen on BBC")
  2. a namesake anime / manga upload is refused by title (gate.title_reason: ANIME) - never in a commentary video
  3. topic words that put no text in the picture no longer turn the overlay / slide checks off (gate.DOC_WORDS)
  4. a drawing / figure with text on a plain page is refused as a picture (gate.graphic_reason) - synthetic, no network; footage
     round 3, gap 32: also on an extinct animal's line (fetch.NOFILM_PIC: text_only - its flat paleo-art keeps, its caption not)
  5. the shipped library's plain clips still pass the overlay check (no new false alarm)
  6. the report's reproduced clips and pictures, when this PC has them - third-party, never shipped: research/qa/footage_1110 and its
     fixtures/ (the samples as these checks were written on them, pinned by md5 in fixtures/manifest.json - the live
     projects/zz-fl-* were remade by a later run); each is skipped when it is absent, a FAIL when it is there but changed
The overlay check's synthetic clips are in tools/overlay_selftest.py. The last line says ALL OK only when nothing was skipped.
    python tools/gate_member_report_selftest.py"""
import hashlib, json, os, sys, tempfile
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
os.chdir(ROOT)
os.environ["YTA_NO_GATE"] = "1"            # (no picture-check model: every check below is a title rule or OpenCV)
from studio import gate as G

ok = bad = skipped = 0


def check(name, cond):
    global ok, bad
    ok, bad = (ok + 1, bad) if cond else (ok, bad + 1)
    print(("  ok   " if cond else "  FAIL ") + name)


FIXQA = os.path.join(ROOT, "research", "qa", "footage_1110")
try:
    PINS = json.load(open(os.path.join(FIXQA, "fixtures", "manifest.json"), encoding="utf-8"))["files"]
except (OSError, ValueError, KeyError):
    PINS = {}


def have(path, size):
    """the reproduced file is on this PC -> its path; absent -> skipped; there but not the file the report measured (its size, its
    md5 pinned in research/qa/footage_1110/fixtures/manifest.json) -> a FAIL, never a quiet skip"""
    global skipped
    p = os.path.join(ROOT, path)
    if not os.path.exists(p):
        skipped += 1
        print(f"  skip {path} (not on this PC)")
        return None
    h = hashlib.md5()
    with open(p, "rb") as fh:
        for b in iter(lambda: fh.read(1 << 20), b""):
            h.update(b)
    pin = PINS.get(os.path.relpath(p, FIXQA).replace(os.sep, "/"))
    if os.path.getsize(p) != size or pin != h.hexdigest():
        check(f"{path} is the pinned file the report measured (size {os.path.getsize(p)} / {size}, md5 {h.hexdigest()} / {pin})", False)
        return None
    return p


print("1. stock-footage sellers' previews (a see-through logo / PREVIEW across the middle - no pixel test sees it)")
for ch in ("Media Whale Stock", "Motion Array", "Storyblocks", "Pond5", "Shutterstock", "iStock by Getty Images", "Getty Images",
           "Adobe Stock", "Envato Elements", "VideoHive", "Artgrid", "Depositphotos", "Dreamstime", "Alamy", "123RF", "Videoblocks"):
    r = G.channel_reason(ch)
    check(f"'{ch}' refused ({r})", bool(r) and "stock-footage preview" in r)
check("the archive sellers keep their own reason", "archive preview" in (G.channel_reason("Critical Past") or "")
      and "archive preview" in (G.channel_reason("footagefarm") or ""))
for ch in ("HD Video Library - No Copyright Footage", "Satellite Black", "Free Stock Footage 4K", "Isle of Wight Stock",
           "Stockroll: Royalty-Free Stock Footage", "Dronestock Library", "INSTOCK", "British Pathé", None, ""):
    check(f"...a free-stock / ordinary channel is not: {ch!r}", G.channel_reason(ch) is None)

print("1b. re-uploads (footage round 3, gaps 10 and 13 - a shark documentary got Discovery / BBC logos from other channels' uploads)")
for t in ("Great white shark breaching in slow motion | BBC Earth", "Incredible Great White Shark Breach | Planet Earth II | BBC Earth",
          "Great White Shark Attack - National Geographic", "Air Jaws: Great White Breach", "Shark Week | Discovery",
          "Great white hunting seals - Nat Geo WILD", "River Monsters: the bull shark", "Great whites of Guadalupe | PBS Nature",
          "Blue Planet II - the great white"):
    r = G.reupload_reason(t, "Shark Clips HD")
    check(f"a broadcaster's / its show's title on another channel is a re-upload: '{t}' ({r})", bool(r) and r.startswith("a re-upload"))
for t, ch in (("Great white shark breaching in slow motion | BBC Earth", "BBC Earth"),
              ("Incredible Great White Shark Breach | Planet Earth II | BBC Earth", "BBC Earth"),
              ("Great White Shark Attack - National Geographic", "National Geographic"), ("Air Jaws: Great White Breach", "Discovery"),
              ("Great white hunting seals - Nat Geo WILD", "Nat Geo WILD"), ("Shark Week | Discovery", "Shark Week")):
    check(f"...never on its own channel: '{t}' on '{ch}'", G.reupload_reason(t, ch) is None)
for t in ("BBC News: shark attack in Australia", "Shark sighting closes beaches | BBC Newsnight", "PBS NewsHour: ocean warming",
          "discovery of a new shark species", "Nova Scotia shark tagging", "The Blue Planet from space", "Planet Earth from the ISS 4K",
          "Great white shark breaching off Seal Island 4K", "Abilene Texas from above | KTXS News",
          # (a news brand / region / programme: "never a news station" - not only its exact "BBC News" / "PBS NewsHour" spelling)
          "PBS News Hour: ocean warming", "PBS News: shark attack", "BBC World News: shark attack", "BBC Look North: Hull floods 2007",
          "Storm Babet flooding in Brechin | BBC Scotland", "Tewkesbury floods BBC Points West report",
          "Shark attack closes Sydney beaches | BBC World News", "Abilene tornado damage - BBC London", "Storm | PBS News Weekend"):
    check(f"...never a news station or a generic word: '{t}'", G.reupload_reason(t, "Shark Clips HD") is None)
for t, ch in (("Trump sues BBC for $10bn over Panorama edit", "Guardian News"), ("BBC journalist detained in Istanbul", "Sky News"),
              ("PBS documentary crew films the Abilene tornado", "KTXS News")):
    check(f"...nor a news channel's own upload about the broadcaster: '{t}' on '{ch}'", G.reupload_reason(t, ch) is None)
check("...a news exclusion never frees the nature brands: 'PBS Nature', 'BBC Earth', 'BBC Worldwide', 'BBC One' on another channel",
      all(G.reupload_reason(t, "Shark Clips HD") for t in ("Great whites of Guadalupe | PBS Nature", "Great white | BBC Earth",
                                                         "Great white | BBC Worldwide", "Great white | BBC One")))
check("...nor an upload whose channel is not known (someone else's channel not shown)",
      G.reupload_reason("Great white | BBC Earth", "") is None and G.reupload_reason("Great white | BBC Earth", None) is None)
for d, ch in (("Copyright Disclaimer Under Section 107 of the Copyright Act 1976, allowance is made for fair use", "Shark Clips HD"),
              ("I don't own this video, all rights go to the owners", "Shark Clips HD"), ("I do not own anything.", "Shark Clips HD"),
              ("I don’t own the footage. Please subscribe", "Shark Clips HD"), ("All rights belong to BBC", "Shark Clips HD"),
              ("All credits go to the original creators", "Shark Clips HD"), ("Credit: BBC Earth", "Shark Clips HD"),
              ("Footage courtesy of National Geographic", "Shark Clips HD"), ("Great whites!\nVideo by Discovery Channel", "Shark Clips HD"),
              ("I do not own this video or the music", "Shark Clips HD"), ("I don't own this, all credit to the owners", "Shark Clips HD"),
              ("I do not own the rights.", "Shark Clips HD"), ("Credit to the BBC", "Shark Clips HD"), ("Credit - @NatGeo", "Shark Clips HD"),
              ("Credits: National Geographic / BBC", "Shark Clips HD"), ("Video courtesy of the BBC Natural History Unit", "Shark Clips HD"),
              ("Fair use disclaimer: under Section 107 of the Copyright Act", "Shark Clips HD"),
              ("All rights belong to Shark Week Productions", "Shark Clips HD")):     # (the channel's first word, but a show)
    r = G.reupload_desc_reason(d, ch)
    check(f"a re-upload by its description: {d[:50]!r} ({r})", bool(r) and r.startswith("a re-upload (") and "403" not in r)
for d, ch in (("I do not own the music. Filmed by me with my drone", "Drone Joe"), ("(c) 2024 Ocean Films. All rights reserved.", "Ocean Films"),
              ("All rights belong to Ocean Films", "Ocean Films"), ("Credit: BBC Earth", "BBC Earth"), ("Music credit: Epidemic Sound", "Drone Joe"),
              ("Video credit: KTXS News", "Abilene Daily"), ("Credit: BBC News", "Shark Clips HD"), ("", "Drone Joe"), (None, "Drone Joe"),
              ("Great white sharks off Seal Island, filmed in 4K by our crew", "Ocean Films"),
              # (a music-only disclaimer that names the music first - "in this video" after it; another thing the owner lacks)
              ("I do not own the music in this video.", "Drone Joe"), ("Disclaimer: I don't own the song used in this clip", "Drone Joe"),
              ("Drone footage by me (I do not own the music in this video)", "Drone Joe"),
              ("I don't own a drone so this was filmed from the boat", "Drone Joe"), ("I did not own a GoPro back then", "Drone Joe"),
              ("Full disclosure: I don't own this car - Ford loaned it to me", "Car Guy"),
              # (a broadcaster named AFTER the credited name / in another sentence - "as seen on", "vibes", "not affiliated")
              ("Video by me. As featured on National Geographic's Instagram!", "Drone Joe"),
              ("Our footage - as featured on Shark Week!", "Ocean Films"),
              ("Share this video to anyone who loves National Geographic", "Ocean Films"),
              ("Watch the full video to see the breach! Shark Week vibes", "Ocean Cam"),
              ("Footage by me. Not affiliated with National Geographic.", "Ocean Cam"),
              ("Video: great white breach filmed in Mossel Bay during Shark Week 2024", "Cape Shark Divers"),
              ("All footage by our skipper (featured on BBC, Discovery and National Geographic)", "Cape Shark Divers"),
              ("Drone video by Abilene Aerials - as seen on BBC Click", "Abilene Aerials"),
              # (the owner's / a music credit's "all rights ... to", a law's "Section 107")
              ("Music: Alan Walker - Faded. All rights go to the artist.", "SkyHigh Drone"),
              ("Drone video by me. Song: Faded. All rights belong to their respective owners.", "Abilene Aerials"),
              ("All rights reserved to me. Do not reupload.", "Drone Joe"),
              ("All rights reserved to Skyline Aerial Media LLC", "Skyline Aerials"), ("All rights reserved to KTXS-TV", "KTXS News"),
              ("All credit goes to God for this amazing encounter!", "Drone Joe"),
              ("Police booked 20 people under Section 107 and 151 CrPC", "City Live"),
              ("Members debate Section 107 of the Water Resources Development Act", "C-SPAN")):
    check(f"...an owner's own words are not: {d!r} on '{ch}'", G.reupload_desc_reason(d, ch) is None)

print("2. a namesake anime / manga upload (\"Snowball Earth\" is also a 2026 mecha anime)")
ICE = "Ediacaran biota  Snowball Earth frozen globe animation Snowball Earth ice covered planet glacier ice sheet aerial footage"
for t in ("Snowball Earth is the UNDERRATED Mecha Anime Gem of 2026!", "[SNOWBALL EARTH] Season 2 Confirmed!",
          "Snowball Earth manga chapter 12 review", "[EN SUB] Snowball Earth opening"):
    r = G.title_reason(t, ICE)
    check(f"refused for a line about the ice age: '{t}' ({r})", bool(r) and r.startswith("entertainment"))
for t in ("Snowball Earth: How The Ice Age Nearly Wiped Out All Of Life", "Hurricane season 2024 drone footage",
          "Mechanical clock close up 4K", "Glacier calving season in Greenland"):
    check(f"...real footage / a documentary title is not: '{t}'", G.title_reason(t, ICE) is None)
check("a line that says 'anime' keeps an anime title", G.title_reason("Akihabara anime shops at night 4K", "anime shops in akihabara") is None)
check("a commentary video's official upload is unaffected (work=True: an anime explainer's 'Season 2' trailer)",
      G.title_reason("Frieren: Beyond Journey's End | Season 2 Official Trailer", "frieren season 2 official trailer", work=True) is None)

print("3. topic words put no text in the picture: the overlay / slide checks run on them (an AI data-center video was exempt)")
for l in ("Stargate Abilene data center buildings", "data center server racks footage", "Nvidia GB200 server rack", "AI chips",
          "OpenAI will train its next artificial intelligence models", "a Learjet 60 charter flight", "Learjet 60 charter jet",
          "the virus spread across Europe", "the rail network", "the algorithm decides", "a database of names",
          # footage round 3, gap 30: 'breach' of a shark / whale / levee is no screen text
          "When a great white breaches, it strikes a Cape fur seal from below", "Great White Shark breach slow motion", "a whale breach",
          "the levee breach flooded the town", "eyewitness accounts of a shark breach"):
    check(f"not exempt: '{l}'", not G.DOC_WORDS.search(l))
for l in ("the hackers broke into the network", "the attackers leaked the files online", "a scam on the internet", "the royal charter",
          "the charter of rights", "a computer virus spread", "a data breach", "the code on the screen", "the stock market ticker",
          "an old map of the city", "the newspaper reported it", "a phishing email",
          "a security breach at the bank", "the breach exposed customer data", "Equifax data breach", "a privacy breach",
          "a breach of patient records"):
    check(f"...still exempt (text on screens / documents): '{l}'", bool(G.DOC_WORDS.search(l)))

print("4. a drawing / figure with text on a plain page (the first fetch AND the redo took a captioned paleo-art drawing)")
import numpy as np
from PIL import Image, ImageDraw, ImageFont
TMP = tempfile.mkdtemp(prefix="gate_report_")
FONT = os.path.join(ROOT, "library", "fonts", "Anton-Regular.ttf")


def creature(w, h, seed):
    """a painted organism: a ribbed, colourful oval - many colours, no flat areas"""
    rng = np.random.default_rng(seed)
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    r = ((x - w / 2) / (0.45 * w)) ** 2 + ((y - h / 2) / (0.42 * h)) ** 2
    ribs = 0.5 + 0.5 * np.sin(x / w * 40)
    body = np.stack([150 + 60 * ribs, 110 + 50 * ribs * (y / h), 80 + 40 * (1 - ribs)], -1) + rng.normal(0, 9, (h, w, 3))
    return body, np.clip((1.0 - r) * 6, 0, 1)[..., None]


def page(name, lines=(), sig=False, seed=1, backdrop=None):
    """a drawing on a plain page (light grain, as a scan / JPEG has); backdrop=(r,g,b) + noise: a photo on a studio backdrop"""
    rng = np.random.default_rng(seed + 9)
    W, H = 1800, 1350
    if backdrop is None:
        im = np.zeros((H, W, 3), np.float32) + 251 + rng.normal(0, 2.5, (H, W, 3))
    else:
        y, x = np.mgrid[0:H, 0:W].astype(np.float32)
        im = np.stack([100 + 80 * x / W, 90 + 60 * y / H, 70 + 50 * (x + y) / (W + H)], -1) + rng.normal(0, 7, (H, W, 3))
    b, a = creature(1100, 760, seed)
    im[180:940, 350:1450] = im[180:940, 350:1450] * (1 - a) + b * a
    pic = Image.fromarray(np.clip(im, 0, 255).astype(np.uint8))
    d = ImageDraw.Draw(pic)
    for i, t in enumerate(lines):
        d.text((560, 1000 + i * 90), t, font=ImageFont.truetype(FONT, 64), fill=(20, 20, 20))
    if sig:
        d.text((1250, 1240), "A. Painter  a.painter@example.org", font=ImageFont.truetype(FONT, 34), fill=(60, 60, 60))
    out = os.path.join(TMP, name + ".jpg")
    pic.save(out, quality=92)
    return out


drawn = page("drawing", ("Cephalonega stepanovi", "555 Ma"), sig=True)
r = G.graphic_reason(drawn)
check(f"a drawing with its caption, the artist's signature and email is refused ({r})", bool(r) and "drawing / figure with text" in r)
check("...a line about a drawing keeps it", G.graphic_reason(drawn, "a drawing of the creature") is None)
check("...a line about a document / a page keeps it", G.graphic_reason(drawn, "the document describes it") is None)
check("the same drawing without text passes the text test (not a flat graphic either)", G.graphic_reason(page("blank")) is None)
check("a photo with a '1 cm' scale label passes", G.graphic_reason(page("photo", ("1 cm",), backdrop=True)) is None)
check("the picture test reads letters at the slide test's width",
      hasattr(G, "page_lines") and G.page_lines(Image.open(drawn)) >= G.PAGE_LINES)
# footage round 3, gap 32: an extinct animal's line is ABOUT its drawings - fetch adds NOFILM_PIC ("illustration drawing
# reconstruction") to it for the photo searches, and gate.LOGO_LINE then skipped the WHOLE pixel test: the labelled paleo-art
# plate above passed again (the code review of batches 7+8). Its logo-name and flat-colour tests are excused, the page test is not
import shutil  # noqa: E402
from studio import fetch as F  # noqa: E402
flat = os.path.join(TMP, "flat_reconstruction.png")
fim = Image.new("RGB", (1200, 800), (250, 250, 250))
ImageDraw.Draw(fim).ellipse((250, 150, 950, 650), fill=(70, 90, 120))
ImageDraw.Draw(fim).ellipse((380, 300, 520, 420), fill=(200, 60, 50))
fim.save(flat)
MEG = "Twenty million years ago the megalodon ruled these seas."
cp = lambda src, n: shutil.copy(src, os.path.join(TMP, n)) and os.path.join(TMP, n)
nf_drawn, nf_flat = cp(drawn, "nf_drawn.jpg"), cp(flat, "nf_flat.png")
check(f"gap 32: on an extinct animal's line (NOFILM_PIC) the captioned paleo-art plate is still refused by _no_logo "
      f"({G.graphic_reason(drawn, MEG, text_only=True)})",
      bool(F._no_logo("", MEG + F.NOFILM_PIC, nf_drawn)) and not os.path.exists(nf_drawn))
check(f"...while a flat, uncaptioned reconstruction - refused as a flat graphic on any other line ({G.graphic_reason(flat, MEG)}) - "
      f"passes there", bool(G.graphic_reason(flat, MEG)) and F._no_logo("", MEG + F.NOFILM_PIC, nf_flat) is None
      and os.path.exists(nf_flat))
check("...and a line about drawings keeps both as before (no text_only without NOFILM_PIC)",
      F._no_logo("", "a drawing of the creature", cp(drawn, "nf_drawn2.jpg")) is None)

print("5. the shipped library's plain clips: no new overlay refusal")
PLAIN = ("anthony-shkraba-production-business", "bitcoin-falling-market-clips", "business-real-estate", "cameramen-social-media",
         "circle-friends-emotion", "clock-rotating-business-real", "confused-emotion", "customer-business-real-estate",
         "customer-service-business-real", "discussion-fight-emotion", "dollars-money-stocks", "editing-friends-business-real",
         "focus-picture-green-screen", "group-cheering-each-other", "hiring-business-real-estate", "iphone-recording-social-media",
         "land-broll-business-real", "paying-money-stocks", "planning-business-real-estate", "reach-out-business-real",
         "reading-books-business-real", "scrolling-through-phone-social", "shaking-hand-business-real",
         "technology-broll-social-media", "time-business-real-estate", "time-landscape-social-media")
lost, more, hints, seen = [], [], {}, 0
for n in PLAIN:
    p = os.path.join(ROOT, "library", "stock", n + ".mp4")
    if os.path.exists(p):
        seen += 1
        G.prefetch(p)
        if G.overlay_reason(p, ""):
            lost.append(f"{n}: {G.overlay_reason(p, '')}")
        # footage round 3, batch 9: the redo path's stricter passes (gate.overlay_more - cap1, med3, mark4) and its log-only hints
        # measured 0 new refusals on these 26 (research/qa/footage_r3/picture_exp/REPORT.md, set (b))
        h = []
        r = G.overlay_more(p, "", h) if hasattr(G, "overlay_more") else "(no gate.overlay_more)"
        if r:
            more.append(f"{n}: {r}")
        if h:
            hints[n] = h
check(f"none of the {len(PLAIN)} plain library clips the old check passed is refused now" + (f": {lost}" if lost else ""), not lost)
check(f"...nor by the redo path's stricter passes (gate.overlay_more: one frame's wide line, 3-frame medians, a mark in 4 of 5 "
      f"frames)" + (f": {more}" if more else ""), not more and seen > 0)
check(f"...and none gets a log-only hint (a bottom-left line, text over a flat background, a mark in a bottom corner)"
      + (f": {hints}" if hints else ""), not hints and hasattr(G, "overlay_more") and seen > 0)

print("6. the report's reproduced clips / pictures (skipped when absent)")
QA = "research/qa/footage_1110/gate_probe/dl/"
SG, ED = ("research/qa/footage_1110/fixtures/projects/zz-fl-stargate/media/",
          "research/qa/footage_1110/fixtures/projects/zz-fl-ediacaran/media/")
# (file, size, the line words fetch checked it with: subject + queries, what the reviewers saw)
MISS = ((QA + "sg2r1_clip.mp4", 12148464, "Stargate Abilene  Texas drone footage Texas downtown aerial small Texas city drone footage",
         "a caption across the middle of a drone shot (43-61 % of its height)"),
        (SG + "shot_2.mp4", 6800170, "Stargate Abilene  Abilene Texas downtown aerial Abilene Texas skyline Abilene Texas city",
         "a faint 'JARED BURLESON' name low in the centre of a static drone shot"),
        (QA + "sg5r1_clip.mp4", 11505908, "Stargate Abilene  Stargate Abilene construction drone Stargate Abilene data center "
         "buildings data center construction site drone", "a drone company's logo (Big Country Aerial Imagery) on a moving aerial"),
        (SG + "shot_5.mp4", 4812148, "Stargate Abilene  Stargate Abilene construction aerial Stargate Abilene data center buildings",
         "a Fox Business chyron + ticker (exempt before: 'data' in its searches)"),
        (QA + "sg6r1_clip.mp4", 2300893, "Stargate Abilene  Stargate project White House announcement White House exterior footage",
         "a re-uploader's 'TDG' box on a static press-room shot"),
        (SG + "shot_7.mp4", 4297221, "Stargate Abilene  Stargate Abilene OpenAI Oracle Oracle OpenAI data center Abilene data "
         "center server racks footage", "a Bloomberg chart with its corner logo (exempt before: 'data', 'server')"),
        (ED + "shot_14.mp4", 11294426, "Ediacaran biota  Ediacaran biota first animals reconstruction ancient sea floor underwater "
         "footage", "a 'Credit: Paleobiome' line in a clip that cuts to a painting"),
        (QA + "lecture_w2.mp4", 1627205, "Ediacaran biota first animals reconstruction Ediacaran biota extinction animation",
         "a location title burnt in over grass (a lecture upload's b-roll)"))
for f, size, line, what in MISS:
    p = have(f, size)
    if p:
        G.prefetch(p)
        r = G.overlay_reason(p, line)
        check(f"refused: {what} ({r})", bool(r))
GOOD = ((SG + "shot_1.mp4", 6205204), (SG + "shot_4.mp4", 27843505), (SG + "shot_6.mp4", 8875247), (SG + "shot_9.mp4", 18764624),
        (ED + "shot_1.mp4", 814972), (ED + "shot_3.mp4", 5626356), (ED + "shot_4.mp4", 2791231), (ED + "shot_5.mp4", 22910743),
        (ED + "shot_6.mp4", 13172622), (ED + "shot_10.mp4", 11145246), (ED + "shot_11.mp4", 1314759), (ED + "shot_13.mp4", 18972489),
        (QA + "lecture_w3.mp4", 4368444))
good_more, good_n = [], 0
for f, size in GOOD:
    p = have(f, size)
    if p:
        G.prefetch(p)
        r = G.overlay_reason(p, "") or G.slide_reason(p, "")
        check(f"a clip the reviewers passed still passes: {f} ({r})", r is None)
        good_n += 1
        m = G.overlay_more(p, "") if hasattr(G, "overlay_more") else None
        if m:
            good_more.append(f"{f}: {m}")
if good_n:
    # (footage round 3, batch 9: the stricter redo passes' bar on a clean set before they may run on the first fetch - at most 1
    # new refusal per set, REPORT.md / C2 how-to-test 6; these clips are the main PC's)
    check(f"...the redo path's stricter passes (gate.overlay_more) refuse at most 1 of these {good_n}" + (f": {good_more}" if good_more else ""),
          len(good_more) <= 1)
p = have(ED + "shot_2.jpg", 836601)
if p:
    r = G.graphic_reason(p, "")
    check(f"the captioned Cephalonega drawing is refused ({r})", bool(r) and "drawing / figure with text" in r)
for f, size in ((ED + "shot_7.jpg", 1099717), (ED + "shot_8.jpg", 506996), (SG + "shot_3.jpg", 3789839)):
    p = have(f, size)
    if p:
        check(f"a photo the reviewers passed still passes: {f}", G.graphic_reason(p, "") is None)
POOL = "research/qa/footage_1110/fixtures/projects/zz-fl-ediacaran/pool_photos/"
if have(POOL + "pool.json", 16164) and have(POOL + "p09.jpg", 2835565) and have(POOL + "p33.jpg", 3648458):
    FLAT = {"p26.jpg", "p37.png", "p38.png", "p39.png"}           # flat drawings / renders the colour test refuses already
    got = {f: G.graphic_reason(os.path.join(ROOT, POOL, f), "") for f in sorted(os.listdir(os.path.join(ROOT, POOL)))
           if f.endswith((".jpg", ".png"))}
    check("the subject pool's labelled figures are refused by the text test (a petrography diagram, a labelled reconstruction)",
          all("drawing / figure with text" in (got.get(f) or "") for f in ("p09.jpg", "p33.jpg")))
    new = sorted(f for f, r in got.items() if r and f not in FLAT | {"p09.jpg", "p33.jpg"})
    check(f"...none of its {len(got) - len(FLAT) - 2} real photos (rulers, a museum label, scale bars) is" + (f": {new}" if new else ""),
          not new)

print(f"\n{ok} ok, {bad} failed" + (f", {skipped} SKIPPED (reproduced files not on this PC)" if skipped else
                                    (" - ALL OK" if not bad else "")))
sys.exit(1 if bad else 0)
