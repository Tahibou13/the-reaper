"""Website screenshot cards: where the card's zoom ends (studio/webcard.py - 2026-11-16, bug mwjmxkk5 part 2). A member's shot 38, a
clean 1920x1080 Wikipedia capture: the card zoomed to "80% 26%" x1.75 ("the infobox side"), so on today's Wikipedia skin every line
was cut mid-word at the card's left edge and the right ~29 % of the card stayed white. On 4d144f9 68 of its 76 checks FAIL - every
numbered part but 5 (the exports follow the page by construction: those checks pin it) - and none crashes (no studio/webcard.py
there: its import error is a FAIL); on 8b8b489 15 do (R1-R6 below and part 1's 1.3 s web shot); on 650f974 9 of its 83 do (the 2nd
review's: R2's two windows at their bottom edge, R7, part 7's paragraph and try line, part 8's second check); on e937555 1 of its 84
(R6's rule naming the bottom edge - the final check, 2026-11-17).

   .venv\\Scripts\\python.exe tools\\web_card_selftest.py    -> "ALL OK (N checks)" or every failed check (exit 1)
   WCST_KEEP=1  keep the temp folder (the drawn captures, the projects, the line-check sheet)

No network, no Chrome: every capture is drawn with PIL in a temp folder with its exact text mask - the checks judge the windows on
those masks, never on the module's own reading -, and the projects live in that folder too.
1. THE BUG ON THE PAGE: hf_build's page (a wiki capture, one without infobox, a news page): each card's end window - its
   transform-origin + its tween's end scale, drawn as the browser draws the card - has no letter on its left / right edge, <= 15 %
   white beside the content per side, the wiki windows hold the whole article column at 1.75; through the last 30 % of the zoom's
   time no letter sits on a side edge either; every zoom ends >= 0.3 s before its clip; a 1.0 s and a 1.3 s web shot (R5) and a
   blank page: no zoom tween, no keyboard sound, "web card not zoomed" in the log; a shot's own "80% 26%" x1.75: the page carries the
   rule's answer and the log says so (critic 8, 15).
2. THE RULE on every drawn capture: no letter on an inside edge, the top edge on no line, >= 60 % of the window rows' text, z 1.0-2.2;
   wiki / no infobox: 1.75, centred; news: under the masthead; key art + headline panel: the headline whole; a headline over a photo:
   whole - the design's own fixture too (critic MUST 1); blank: 1.0; a tall full-page capture: the wiki's x window; 4:3: inside its
   shown top; corrupt: 1.0 (an own focus + zoom: those); a full-width ticker / a bottom bar: zoomed, the window above / under it
   (critic 5); a pinned Contents sidebar: centred on the article (critic 7); a narrow page: raised to 2.2 at 1920 px, never past 1.65
   card px per capture px at 1280 px (critic 14); a 3840 px capture: the 1920 one's window (box-averaged - critic 16).
3. A SHOT'S OWN VALUES: a clean one kept; "80% 26%" x1.75 on the wiki: centred; 2.6: lowered until the column fits; invalid ones: the
   default answer + a note; an own focus on the infobox ("85% 30%" x2.5, "90% 30%" x3.0): its zoom kept, the infobox's text whole
   (critic 6); CSS keyword pairs read by axis - "top right" = 100% 0% (critic MUST 2).
4. memo + speed: two calls = one Image.open, a touched file is measured again; the time printed (bound 2 s: a throttled PC - critic 11).
5. THE EXPORTS FOLLOW THE PAGE: premiere.pic_longform takes each web card from the finished video (a V1 slice + a "web card" V2
   window, never a still with a camera); fastx's graphics page keeps each card's transform-origin + tween byte for byte.
6. WIRING: CARD_W x CARD_H = the <img> box hf_build's CSS gives (.icard 1440x810, a 2 px border, box-sizing border-box - critic 12);
   the web card's object-position "50% top" (what measure() assumes); a portrait inset and a non-web "layout": "inset" picture keep
   "50% 50%" and no zoom tween (critic 17); a web shot with its own "layout": "full" gets no card.
7. WHAT'S NEW: a Fix entry below every feature entry and above the older Fix entries - by meaning: another branch's same-day Fix may
   land next to it (critic MUST 4) -, in plain words.
8. DOCS: the make-video skill's renderer line: the zoom goes onto the page's own text and never ends on a cut word ("zoom into the
   data" gone).
9. CLOUD RENDER builds an edit with a website card again (cloud.inputs_sig carries webcard.REV: its parts were reused with the old
   cards - critic MUST 3); every other edit keeps its signature (no new paid render).
10. THE LINE CHECK: a website card's 3rd tile is what the card shows at the end of its zoom (critic 9: shot 38's cut words were on no
   sheet - the whole page was, three times).
THE 2026-11-16 REVIEW of 8b8b489 (bug mwjmxkk5 part 2) - each finding has its checks, all FAIL on 8b8b489:
R1 (part 2) a top edge is judged on the window's OWN columns and never taken on a line while another top keeps it clear: a shot's own
   "10% 50%" x2 on the news page (the rail beside it held letters on every top's rows: the top went through a line, nothing tried
   after it); a clean own top beside a dense value column is kept as written, no note (it was moved and "would cut" logged).
R2 (part 2) the fallback takes a CLEAN window over one whose top edge crosses a line (that cost 1.0, under a quarter of an own zoom's
   change) and looks at every top of a zoom (the first that placed hid the clean ones): a ticker under the masthead + a dense column.
R3 (part 2) heavy logo letters on key art (filling 0.91-0.94 of their box, like the GTA logo) are letters - whole or left out -, a
   solid box (its rows / columns spanning it) still is not.
R4 (part 3) a clean own focus is kept as written (a page that fitted was centred), and a note never claims a cut that is not there.
R5 (after 10) the render and the line check decide alike whether a card zooms - on its span on the whole video's clock: a style's 1 s
   dissolve, a render part's first shot (no lead-in) disagreed with the tile. (part 1: a 1.3 s web shot no longer zooms.)
R6 (after R5) TEAM REVIEW - review split, the make-video skill's line check, the page's `review agents`, the assembly line - deals a
   website card with the end of its zoom on its sheet, its batch told to judge only that - a word cut at any edge, the bottom one too
   (the final check, 2026-11-17) -; a refused one's zoom is turned off (no redo: the same page would come back), never a misses.json
   row; a web page drawn full-frame stays out.
THE 2nd 2026-11-16 REVIEW of 650f974 - each finding has its checks, all FAIL on 650f974 (rule()'s new bottom edge test passed there):
R7 (item 8) the BOTTOM edge too: no card ends on a line cut across its top or bottom edge (a letter in the 2 rows above and the 2
   under it, in one column - a line flush against it is whole): an own zoom 3.0 on the wiki (x3 ended across a whole line), an own
   focus on the infobox ("85% 50%" x2 ended across an infobox row - the skill keeps a focus "only where they cut no word"), 9 drawn
   pages x 28 values, R2's ticker column (x1.55 and x3 ended across its dense lines); a page where no edge can sit between two lines:
   no zoom (its "last resort" zoomed it, the bottom edge across the lines); every rule() window of parts 2 / 3 is judged at its bottom.
   Part 7: its paragraph says so (the top and bottom edges; a page no zoom keeps whole stays still); part 8: the skill's line too.
(item 7) part 7's try line: a video already rendered gets the new cards only by rendering it again on the PC - Fast export and Cloud
   render refuse it ("already rendered", --force too: fastexport.readiness in both modes, on a drawn project) and their refusal hands
   over the old render, so the line never names them as a way to the new cards (it did: "on your PC, with Cloud render or with Fast
   export")."""
import contextlib, hashlib, inspect, io, json, os, random, re, shutil, struct, sys, tempfile, time, types, wave

sys.dont_write_bytecode = True
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
import numpy as np                                                                                            # noqa: E402
from PIL import Image, ImageDraw, ImageFilter, ImageFont                                                      # noqa: E402
with contextlib.redirect_stdout(io.StringIO()):
    from studio import hf_build as HB, premiere as PR, fastx as FX, review as RV                             # noqa: E402
    from studio import cloud as CL                                                                            # noqa: E402
    from studio import fastexport as FE, render_parts as RP                                                   # noqa: E402
try:
    from studio import webcard as WC
except ImportError:                                    # 4d144f9: no studio/webcard.py - every check that needs it FAILS
    WC = None

N, BAD = [0], []
KEEP = os.environ.get("WCST_KEEP") == "1"
TMP = tempfile.mkdtemp(prefix="web_card_")
HERE = os.getcwd()


def ok(cond, what):
    N[0] += 1
    if not cond:
        BAD.append(what)
    print(("  ok   " if cond else "  FAIL ") + what, flush=True)
    return bool(cond)


def ok_try(fn, what):
    """a check that may not even run on the code before (no studio/webcard.py): its error is the FAIL"""
    try:
        cond = bool(fn())
    except Exception as e:                             # noqa: BLE001
        cond, what = False, f"{what} ({e.__class__.__name__}: {str(e)[:160]})"
    return ok(cond, what)


# ------------------------------------------------------------------ the card as the browser draws it (from hf_build's own CSS)
def img_box():
    """the web card's <img> box from HB.CSS: .icard's width / height, minus its border on both sides when every box is
    border-box (the * rule) - the img is width / height 100 % of that content box"""
    css = HB.CSS
    body = re.search(r"\.icard\{([^}]*)\}", css).group(1)
    w, h = int(re.search(r"(?<![-\w])width:(\d+)px", body).group(1)), int(re.search(r"(?<![-\w])height:(\d+)px", body).group(1))
    bw = re.search(r"(?<![-\w])border:(\d+)px", body)
    bb = "box-sizing:border-box" in (re.search(r"\*\{([^}]*)\}", css) or [None, ""])[1]
    img = re.search(r"\.icard img\{([^}]*)\}", css).group(1)
    assert "width:100%" in img and "height:100%" in img and "object-fit:cover" in img
    b = int(bw.group(1)) if bw else 0
    return (w - 2 * b, h - 2 * b) if bb else (w, h)


IW, IH = img_box()


def win_px(origin, z, W, H):
    """the part of a W x H capture the card shows at scale z about transform-origin "X% Y%" (object-fit cover, object-position 50%
    top) -> (x0, y0, x1, y1) capture px"""
    ox, oy = [float(v.rstrip("%")) / 100 for v in str(origin).split()]
    k0 = max(IW / W, IH / H)
    xo = (W - IW / k0) / 2
    fx0, fy0 = ox * (1 - 1 / z), oy * (1 - 1 / z)
    return (xo + fx0 * IW / k0, fy0 * IH / k0, xo + (fx0 + 1 / z) * IW / k0, (fy0 + 1 / z) * IH / k0)


def ri(win):
    return [int(round(v)) for v in win]


def edge_ink(mask, win, band=2):
    """letter px within +-band columns of the window's left / right edge, over its rows (an edge on the page's own border: 0)"""
    H, W = mask.shape
    x0, y0, x1, y1 = ri(win)
    rows = mask[max(0, y0):min(H, y1)]

    def at(x):
        return 0 if x <= band or x >= W - 1 - band else int(rows[:, x - band:x + band + 1].sum())
    return at(x0), at(x1 - 1)


def top_ink(mask, win):
    """letter px on the window's top edge (its first row and the one above, inside its columns): a line cut across"""
    x0, y0, x1, _ = ri(win)
    return 0 if y0 <= 0 else int(mask[y0 - 1:y0 + 1, max(0, x0):x1].sum())


def cross(mask, win, edge, n=2):
    """the window's columns with a drawn letter px both in the n rows above and the n rows under its top / bottom edge: a line cut
    across it (one flush against it is whole; an edge on the page's own border: 0)"""
    H, W = mask.shape
    x0, y0, x1, y1 = ri(win)
    y = y0 if edge == "top" else y1
    if y <= n or y >= H - 1:
        return 0
    cs = slice(max(0, x0), min(W, x1))
    return int((mask[y - n:y, cs].any(axis=0) & mask[y:y + n, cs].any(axis=0)).sum())


def top_band(mask, win, clear=8):
    """letter px within 2 rows above / `clear` rows under the window's top edge, inside its columns: the module's own rule (TOPCLEAR -
    a line never starts flush under the card's top) on the drawn letters"""
    x0, y0, x1, _ = ri(win)
    return 0 if y0 <= 0 else int(mask[max(0, y0 - 2):y0 + clear, max(0, x0):x1].sum())


def row_share(mask, win):
    """the share of the window rows' letter px that are inside its columns"""
    x0, y0, x1, y1 = ri(win)
    rows = mask[max(0, y0):y1]
    tot = int(rows.sum())
    return 1.0 if not tot else float(rows[:, max(0, x0):x1].sum()) / tot


def white(content, win):
    """(white left, white right) beside the content in the window, as shares of its width"""
    x0, y0, x1, y1 = ri(win)
    cols = np.flatnonzero(content[max(0, y0):y1, max(0, x0):x1].any(axis=0))
    w = x1 - max(0, x0)
    return (1.0, 1.0) if not len(cols) else (cols[0] / w, (w - 1 - cols[-1]) / w)


def inside(box, win, tol=0):
    """a box (x0, y0, x1, y1) wholly inside the window"""
    return box[0] >= win[0] - tol and box[1] >= win[1] - tol and box[2] <= win[2] + tol and box[3] <= win[3] + tol


def ease(p):
    return 2 * p * p if p < 0.5 else 1 - 2 * (1 - p) ** 2


def sweep_ink(mask, origin, z, W, H, t_from=0.7):
    """the most letter px on a side edge while the zoom runs its last (1 - t_from) of its time (power2.inOut: the slow end)"""
    worst = 0
    for i in range(13):
        s = 1 + (z - 1) * ease(t_from + (1 - t_from) * i / 12)
        worst = max(worst, *edge_ink(mask, win_px(origin, s, W, H), band=1))
    return worst


# ------------------------------------------------------------------ the drawn captures (each with its exact text mask)
FD = os.path.join(ROOT, "library", "fonts")
_F = {}


def F(name, size):
    if (name, size) not in _F:
        _F[(name, size)] = ImageFont.truetype(os.path.join(FD, name), size)
    return _F[(name, size)]


WORDS = ("the of and a to in is was for on that by with as it from at his an were are which this be or has had first one their its "
         "new after who they two her she been other when there all during into school time may years more most only over city some "
         "world would where later up such used many can state about national out known university united then made").split()


class Cap:
    """a capture being drawn: the picture + the mask of its letters (+ the box of each tagged text)"""

    def __init__(self, W, H, bg=(255, 255, 255)):
        self.W, self.H = W, H
        self.im = Image.new("RGB", (W, H), bg)
        self.d = ImageDraw.Draw(self.im)
        self.mk = Image.new("L", (W, H), 0)
        self.dm = ImageDraw.Draw(self.mk)
        self.boxes = {}

    def text(self, xy, s, fill, font, tag=None):
        self.d.text(xy, s, fill=fill, font=font)
        self.dm.text(xy, s, fill=255, font=font)
        if tag:
            b = self.d.textbbox(xy, s, font=font)
            o = self.boxes.get(tag)
            self.boxes[tag] = b if not o else (min(o[0], b[0]), min(o[1], b[1]), max(o[2], b[2]), max(o[3], b[3]))

    def picture(self, im, xy):
        self.im.paste(im, xy)
        self.d = ImageDraw.Draw(self.im)

    def mask(self):
        return np.asarray(self.mk) > 96

    def save(self, name):
        p = os.path.join(TMP, "caps", name + ".png")
        os.makedirs(os.path.dirname(p), exist_ok=True)
        self.im.save(p)
        return p


def para(c, x0, x1, y, lines, font, lh, rnd, fill=(32, 33, 34), tag=None):
    for _ in range(lines):
        x = x0
        while True:
            w = rnd.choice(WORDS)
            tw = c.d.textlength(w + " ", font=font)
            if x + tw > x1:
                break
            c.text((x, y), w, fill if rnd.random() > 0.15 else (51, 102, 204), font, tag)
            x += tw
        y += lh
    return y


def noise(w, h, seed):
    """a smooth photo-like picture (the design's synth.py)"""
    r = np.random.RandomState(seed)
    base = r.randint(40, 200, (h // 8 + 1, w // 8 + 1, 3)).astype(np.uint8)
    a = np.asarray(Image.fromarray(base).resize((w, h), Image.BILINEAR)).astype(np.int16) + r.randint(-25, 25, (h, w, 3))
    return Image.fromarray(a.clip(0, 255).astype(np.uint8))


def texture(w, h, seed):
    """a busy photo (key art): blocks of colour + grain"""
    r = np.random.RandomState(seed)
    base = r.randint(30, 210, (h // 4 + 1, w // 4 + 1, 3)).astype(np.uint8)
    a = np.asarray(Image.fromarray(base).resize((w, h), Image.NEAREST)).astype(np.int16) + r.randint(-30, 30, (h, w, 3))
    return Image.fromarray(a.clip(0, 219).astype(np.uint8))


def wiki(infobox=True, H=1080, toc=False, ticker=False, seed=11):
    """today's Wikipedia skin: the page frame 162..1758, the article 486..1433 (title, a column, an infobox 1124..1433)"""
    rnd = random.Random(seed)
    c = Cap(1920, H)
    d = c.d
    d.rectangle([0, 0, 161, H], fill=(248, 249, 250)); d.rectangle([1758, 0, 1919, H], fill=(248, 249, 250))
    c.text((254, 14), "WIKIPEDIA", (0, 0, 0), F("Montserrat-Bold.ttf", 22))
    d.rectangle([488, 17, 962, 48], outline=(162, 169, 177), width=1)
    c.text((523, 24), "Search Wikipedia", (114, 119, 125), F("Montserrat-Medium.ttf", 15))
    c.text((1508, 24), "Donate  Create account  Log in", (51, 102, 204), F("Montserrat-Medium.ttf", 15))
    c.text((486, 92), "Synthetic Article Title", (0, 0, 0), F("Montserrat-Bold.ttf", 30), tag="title")
    d.line([486, 129, 1433, 129], fill=(162, 169, 177))
    right = 1100 if infobox else 1433
    y = 210
    while y < H - 40:
        y = para(c, 486, right, y, rnd.randint(4, 7), F("Montserrat-Medium.ttf", 16), 26, rnd, tag="column") + 16
    if infobox:
        d.rectangle([1124, 216, 1433, 925], fill=(248, 249, 250), outline=(162, 169, 177))
        c.text((1180, 226), "Infobox title", (0, 0, 0), F("Montserrat-Bold.ttf", 18), tag="infobox")
        c.picture(noise(250, 312, 3), (1154, 251))
        yy = 578
        for _ in range(12):
            c.text((1132, yy), rnd.choice(["Developer", "Publisher", "Engine", "Release", "Genre"]), (51, 102, 204),
                   F("Montserrat-Bold.ttf", 14), tag="infobox")
            c.text((1251, yy), " ".join(rnd.choice(WORDS) for _ in range(2)), (32, 33, 34), F("Montserrat-Medium.ttf", 14), tag="infobox")
            yy += 26
    if toc:                                            # a pinned Contents sidebar left of the article (critic 7)
        y = 110
        for t in ["Contents", "(Top)", "Development", "Marketing", "Gameplay", "Plot", "Release", "Reception", "Controversies",
                  "See also", "Notes", "References", "External links"]:
            c.text((190, y), t, (32, 33, 34) if y == 110 else (51, 102, 204), F("Montserrat-Medium.ttf", 15), tag="toc")
            y += 30
    if ticker:                                         # a full-width line of text across the window's rows (critic 5)
        d.rectangle([0, 380, 1919, 418], fill=(255, 236, 160))
        c.dm.rectangle([0, 380, 1919, 418], fill=0)
        x = 10
        while x < 1900:
            c.text((x, 390), "BREAKING: something happened", (20, 20, 20), F("Montserrat-Medium.ttf", 15), tag="ticker")
            x += 240
    return c


def news(bar=False):
    """a news article: a flat masthead panel 0..150, a meta column, the article (headline, standfirst, photo, text), a right rail"""
    rnd = random.Random(23)
    c = Cap(1920, 1080)
    d = c.d
    d.rectangle([0, 0, 1919, 150], fill=(5, 41, 98))
    c.text((1500, 40), "The Daily Synthetic", (255, 255, 255), F("Montserrat-Bold.ttf", 34), tag="masthead")
    x = 160
    for w in ("News", "Opinion", "Sport", "Culture", "Lifestyle", "Games", "Tech", "Money"):
        c.text((x, 112), w, (255, 255, 255), F("Montserrat-Bold.ttf", 18), tag="masthead"); x += 130
    para(c, 160, 330, 200, 6, F("Montserrat-Medium.ttf", 14), 20, rnd, fill=(90, 90, 90), tag="meta")
    c.text((400, 190), "A headline that runs over", (10, 10, 10), F("Montserrat-Bold.ttf", 40), tag="headline")
    c.text((400, 240), "two lines of the column", (10, 10, 10), F("Montserrat-Bold.ttf", 40), tag="headline")
    para(c, 400, 1040, 305, 3, F("Montserrat-Medium.ttf", 20), 30, rnd, fill=(60, 60, 60), tag="article")
    c.picture(noise(640, 300, 5), (400, 410))
    para(c, 400, 1040, 730, 12, F("Montserrat-Medium.ttf", 17), 27, rnd, tag="article")
    c.text((1120, 190), "Most viewed", (199, 0, 0), F("Montserrat-Bold.ttf", 22), tag="rail")
    y = 235
    for i in range(8):
        c.text((1120, y), str(i + 1), (199, 0, 0), F("Montserrat-Bold.ttf", 34), tag="rail")
        para(c, 1170, 1420, y + 4, 2, F("Montserrat-Bold.ttf", 15), 22, rnd, tag="rail")
        d.line([1120, y + 92, 1420, y + 92], fill=(220, 220, 220))
        y += 100
    if bar:                                            # a reader-support bar the consent hider missed, along the bottom (critic 5)
        support_bar(c)
    return c


def news_deep(bar=False):
    """a news page with a deep header (an empty ad slot, then a masthead down to 530 px) over its article: the zoom goes further so the
    window starts under it - and so runs to the page's bottom, where a reader-support bar lands in it (critic 5: the Guardian + its
    bar gave no zoom at all)"""
    rnd = random.Random(29)
    c = Cap(1920, 1080, bg=(246, 246, 246))
    d = c.d
    d.rectangle([475, 24, 1445, 273], fill=(236, 236, 236))
    d.rectangle([0, 295, 1919, 530], fill=(5, 41, 98))
    c.text((1268, 316), "Print subscriptions   Sign in", (255, 255, 255), F("Montserrat-Bold.ttf", 16), tag="masthead")
    c.text((1185, 370), "The Synthetic", (255, 255, 255), F("Montserrat-Bold.ttf", 54), tag="masthead")
    x = 330
    for w in ("News", "Opinion", "Sport", "Culture", "Lifestyle"):
        c.text((x, 435), w, (255, 255, 255), F("Montserrat-Bold.ttf", 24), tag="masthead"); x += 140
    x = 330
    for w in ("Books", "Music", "TV & radio", "Art & design", "Film", "Games"):
        c.text((x, 500), w, (255, 255, 255), F("Montserrat-Medium.ttf", 13), tag="masthead"); x += 100
    d.rectangle([0, 531, 1919, 1079], fill=(255, 255, 255))
    c.text((330, 545), "Section name", (110, 80, 50), F("Montserrat-Bold.ttf", 20), tag="meta")
    para(c, 330, 550, 660, 3, F("Montserrat-Medium.ttf", 13), 20, rnd, fill=(90, 90, 90), tag="meta")
    c.text((570, 540), "A long headline across", (60, 50, 40), F("Montserrat-Bold.ttf", 36), tag="headline")
    c.text((570, 584), "the article's column", (60, 50, 40), F("Montserrat-Bold.ttf", 36), tag="headline")
    c.picture(texture(1020, 432, 51), (570, 648))
    if bar:
        support_bar(c)
    return c


def support_bar(c):
    """a reader-support bar along the bottom: one line of words across the whole width (no gap a window edge could take)"""
    c.d.rectangle([0, 960, 1919, 1079], fill=(5, 41, 98))
    c.dm.rectangle([0, 960, 1919, 1079], fill=0)
    x, ws, i = 40, "Support independent journalism - every reader counts -".split(), 0
    while True:
        w = ws[i % len(ws)]
        tw = c.d.textlength(w + " ", font=F("Montserrat-Medium.ttf", 22))
        if x + tw > 1880:
            break
        c.text((x, 1005), w, (255, 255, 255), F("Montserrat-Medium.ttf", 22), tag="bar")
        x, i = x + tw, i + 1


def keyart():
    """a game site: a menu row, key art with the game's logo letters on its left 2/3, a headline panel on the right"""
    c = Cap(1920, 1080, bg=(0, 0, 0))
    x = 300
    for w in ("GAMES", "NEWSWIRE", "VIDEOS", "DOWNLOADS", "STORE", "SUPPORT"):
        c.text((x, 88), w, (255, 255, 255), F("Montserrat-Bold.ttf", 14), tag="menu"); x += 130
    c.picture(texture(1248, 704, 21), (0, 160))
    c.text((60, 300), "NEON", (255, 255, 255), F("Montserrat-Bold.ttf", 120), tag="logo")
    c.text((60, 430), "CITY", (255, 255, 255), F("Montserrat-Bold.ttf", 120), tag="logo")
    c.text((1336, 290), "Neon City   November 10, 2026", (200, 200, 200), F("Montserrat-Medium.ttf", 16), tag="kicker")
    c.text((1336, 330), "Pre-Load Neon", (255, 255, 255), F("Montserrat-Bold.ttf", 52), tag="headline")
    c.text((1336, 400), "City Now", (255, 255, 255), F("Montserrat-Bold.ttf", 52), tag="headline")
    for i, x0 in enumerate((44, 680, 1316)):
        c.picture(texture(560, 160, 30 + i), (x0, 920))
    return c


def fullbleed_design():
    """the design's own fixture (cropbug p2/synth/synth_fullbleed.png, synth.py): a smooth photo over the whole page, a dark
    gradient behind a white headline at 121..1154 px - the prototype's window 0..1097 ended on "pictu|re" (critic MUST 1)"""
    im = noise(1920, 1080, 9).filter(ImageFilter.GaussianBlur(6))
    a = np.asarray(im).astype(np.float32)
    g = np.clip((np.arange(1080) - 560) / 300.0, 0, 1)[:, None, None]
    c = Cap(1920, 1080)
    c.picture(Image.fromarray((a * (1 - 0.85 * g)).clip(0, 255).astype(np.uint8)), (0, 0))
    c.d.rectangle([0, 0, 1919, 70], fill=(0, 0, 0))
    c.text((60, 18), "NEWSWIRE", (255, 255, 255), F("Montserrat-Bold.ttf", 26))
    c.text((120, 760), "A big headline over the picture", (255, 255, 255), F("Montserrat-Bold.ttf", 64), tag="headline")
    c.text((120, 850), "and its smaller line under it", (255, 255, 255), F("Montserrat-Medium.ttf", 30), tag="sub")
    return c


def fullbleed_busy():
    """a busy photo over the whole page (surely a picture to the rule), its headline drawn on it"""
    a = np.asarray(texture(1920, 1080, 41)).astype(np.float32)
    g = np.clip((np.arange(1080) - 600) / 300.0, 0, 1)[:, None, None]
    c = Cap(1920, 1080)
    c.picture(Image.fromarray((a * (1 - 0.8 * g)).clip(0, 255).astype(np.uint8)), (0, 0))
    c.text((120, 760), "A big headline over the picture", (255, 255, 255), F("Montserrat-Bold.ttf", 64), tag="headline")
    c.text((120, 850), "and its smaller line under it", (255, 255, 255), F("Montserrat-Medium.ttf", 30), tag="sub")
    return c


def small43():
    rnd = random.Random(5)
    c = Cap(800, 600)
    c.text((100, 40), "A small page title", (0, 0, 0), F("Montserrat-Bold.ttf", 24), tag="title")
    y = 100
    while y < 560:
        y = para(c, 100, 700, y, 4, F("Montserrat-Medium.ttf", 14), 22, rnd, tag="column") + 12
    return c


def narrow():
    rnd = random.Random(7)
    c = Cap(1920, 1080)
    c.text((610, 60), "A narrow page", (0, 0, 0), F("Montserrat-Bold.ttf", 30), tag="title")
    y = 130
    while y < 1040:
        y = para(c, 610, 1310, y, rnd.randint(4, 7), F("Montserrat-Medium.ttf", 16), 26, rnd, tag="column") + 16
    return c


def dense_side(seed=37):
    """R1: an article column - paragraphs of 5 lines every 180 px, a 50 px break: a top edge and the bottom edge 539 px under it both
    clear in one - beside a dense value column (small lines every 12 px: letters in every top edge's rows across the whole width), one
    gap in it under the bottom edge of a top 6-10 px below the shot's own (counted across the whole width, that top won)"""
    rnd = random.Random(seed)
    c = Cap(1920, 1080)
    c.text((300, 40), "A synthetic article", (0, 0, 0), F("Montserrat-Bold.ttf", 30), tag="title")
    for i in range(6):
        para(c, 300, 1000, 110 + 180 * i, 5, F("Montserrat-Medium.ttf", 16), 26, rnd, tag="column")
    for y in range(60, 1067, 12):
        if 973 <= y <= 997:
            continue
        c.text((1300, y), "Value", (51, 102, 204), F("Montserrat-Medium.ttf", 11), tag="side")
        c.text((1400, y), " ".join(rnd.choice(WORDS) for _ in range(4)), (32, 33, 34), F("Montserrat-Medium.ttf", 11), tag="side")
    return c


def ticker_column(quote=True, seed=31):
    """R2: a ticker right under the masthead (the body's top: the wanted top edge is on it), a dense column under it (4 px between its
    lines: no clean top edge anywhere in it), one paragraph break (a 30 px gap) and - quote - a pull quote wider than a x1.6 window
    under it (a window from the break holds it only zoomed less)"""
    rnd = random.Random(seed)
    c = Cap(1920, 1080)
    c.d.rectangle([0, 0, 1919, 59], fill=(5, 41, 98))
    x = 10
    while x < 1880:
        c.text((x, 64), "BREAKING: markets move", (20, 20, 20), F("Montserrat-Medium.ttf", 15), tag="ticker")
        x += 235
    f14 = F("Montserrat-Medium.ttf", 14)
    y = para(c, 640, 1200, 82, 11, f14, 18, rnd, tag="column")
    y = para(c, 640, 1200, y + 26, 16, f14, 18, rnd, tag="column")
    if quote:
        y = para(c, 300, 1500, y + 4, 1, F("Montserrat-Bold.ttf", 18), 26, rnd, tag="quote")
    para(c, 640, 1200, y + 2, 40, f14, 18, rnd, tag="column")
    return c


def heavy_logo(boxes=False):
    """R3: key art with a heavy logo - blocky letters filling 0.91-0.94 of their box (the GTA logo's: 0.90-0.91), each with a counter /
    a slot / a notch - beside its headline panel; boxes: + 3 solid white boxes side by side on the art (buttons: no letters)"""
    c = Cap(1920, 1080, bg=(0, 0, 0))
    x = 300
    for w in ("GAMES", "NEWSWIRE", "VIDEOS", "DOWNLOADS", "STORE", "SUPPORT"):
        c.text((x, 88), w, (255, 255, 255), F("Montserrat-Bold.ttf", 14), tag="menu"); x += 130
    c.picture(texture(1248, 704, 21), (0, 160))

    def glyph(x0, y0, w, h, cut):
        for dd, on, off in ((c.d, (255, 255, 255), (0, 0, 0)), (c.dm, 255, 0)):
            dd.rounded_rectangle([x0, y0, x0 + w - 1, y0 + h - 1], radius=6, fill=on)
            if cut == "slot":                          # an n / h
                dd.rectangle([x0 + w // 2 - 5, y0 + h // 2, x0 + w // 2 + 5, y0 + h - 1], fill=off)
            elif cut == "hole":                        # an o / a / d
                dd.rectangle([x0 + w // 2 - 6, y0 + h // 3, x0 + w // 2 + 6, y0 + 2 * h // 3], fill=off)
            else:                                      # an r / t: a notch on its right
                dd.rectangle([x0 + w - 15, y0 + h // 2, x0 + w - 1, y0 + h - 18], fill=off)
        o = c.boxes.get("logo")
        c.boxes["logo"] = (x0, y0, x0 + w, y0 + h) if not o else (min(o[0], x0), min(o[1], y0), max(o[2], x0 + w), max(o[3], y0 + h))
    cuts = ["hole", "notch", "hole", "slot", "hole"]
    for row, y0 in enumerate((250, 365, 465)):
        x0 = 90 + 20 * row
        for i in range(5 - row):
            glyph(x0, y0, 64, 93, cuts[(i + row) % 5]); x0 += 71
    if boxes:
        for i in range(3):
            c.d.rectangle([700 + i * 90, 640, 760 + i * 90, 700], fill=(255, 255, 255))
        c.boxes["buttons"] = (700, 640, 941, 701)
    c.text((1336, 290), "Neon City   November 10, 2026", (200, 200, 200), F("Montserrat-Medium.ttf", 16), tag="kicker")
    c.text((1336, 330), "Pre-Load Neon", (255, 255, 255), F("Montserrat-Bold.ttf", 52), tag="headline")
    c.text((1336, 400), "City Now", (255, 255, 255), F("Montserrat-Bold.ttf", 52), tag="headline")
    for i, x0 in enumerate((44, 680, 1316)):
        c.picture(texture(560, 160, 30 + i), (x0, 920))
    return c


def overlapped(seed=43):
    """R7 (the last resort): lines of 16 px letters every 12 px - each overlaps the next - down the article column, top to bottom:
    no top or bottom edge can sit between two lines anywhere"""
    rnd = random.Random(seed)
    c = Cap(1920, 1080)
    para(c, 400, 1500, 40, 86, F("Montserrat-Medium.ttf", 16), 12, rnd, tag="column")
    return c


def scaled(c, W, H, how):
    o = Cap(W, H)
    o.im = c.im.resize((W, H), how)
    o.mk = c.mk.resize((W, H), Image.NEAREST if how == Image.NEAREST else Image.BILINEAR)
    sx, sy = W / c.W, H / c.H
    o.boxes = {k: (b[0] * sx, b[1] * sy, b[2] * sx, b[3] * sy) for k, b in c.boxes.items()}
    return o


def content_of(c):
    """what is not the page's own white (a picture, a panel, a letter)"""
    return np.asarray(c.im.convert("L")) < 236


print("drawing the captures ...", flush=True)
CAPS = {}
for name, c in (("wiki", wiki()), ("wiki_noinfobox", wiki(infobox=False)), ("news", news()), ("news_bar", news(bar=True)),
                ("news_deep", news_deep()), ("news_deep_bar", news_deep(bar=True)),
                ("keyart", keyart()), ("fullbleed_design", fullbleed_design()), ("fullbleed_busy", fullbleed_busy()),
                ("blank", Cap(1920, 1080)), ("tall", wiki(H=3000)), ("small43", small43()), ("ticker", wiki(ticker=True)),
                ("toc", wiki(toc=True)), ("narrow", narrow()), ("dense_side", dense_side()), ("ticker_column", ticker_column()),
                ("ticker_column_noquote", ticker_column(quote=False)), ("heavy_logo", heavy_logo()),
                ("heavy_logo_boxes", heavy_logo(boxes=True)), ("overlapped", overlapped())):
    CAPS[name] = c
CAPS["narrow1280"] = scaled(CAPS["narrow"], 1280, 720, Image.LANCZOS)
CAPS["wide3840"] = scaled(CAPS["wiki"], 3840, 2160, Image.NEAREST)
PATHS = {n: c.save(n) for n, c in CAPS.items()}
MASKS = {n: c.mask() for n, c in CAPS.items()}
CORRUPT = os.path.join(TMP, "caps", "corrupt.png")
open(CORRUPT, "wb").write(b"\x89PNG\r\n\x1a\n" + bytes(range(256)) * 4)
COLUMN = (486, 1434)                                   # the wiki article's x range (title rule, column, infobox)


# ------------------------------------------------------------------ the page project (hf_build) - parts 1, 5, 6
def make_project(slug, specs, step_end):
    """projects/<slug> in the temp folder: one shot per spec (cap name / "card" / a non-web picture) -> its folder"""
    pdir = os.path.join("projects", slug)
    shutil.rmtree(pdir, ignore_errors=True)
    os.makedirs(os.path.join(pdir, "media"))
    wav = os.path.join(pdir, "voice.wav")
    with wave.open(wav, "w") as w_:
        w_.setnchannels(1); w_.setsampwidth(2); w_.setframerate(16000)
        w_.writeframes(struct.pack("<h", 0) * int(16000 * (step_end + 1)))
    shots, reg = [], {}
    for i, sp in enumerate(specs, 1):
        s = {"id": i, "start": sp["start"], "queries": ["x"], "must_show": "x", "overlays": []}
        for k_ in ("focus", "zoom", "layout"):
            if k_ in sp:
                s[k_] = sp[k_]
        if sp.get("cap") == "card":
            s.update(kind="card", card={"text": f"CARD {i}"})
        elif sp.get("cap") in PATHS:
            f = f"media/shot_{i}.png"
            shutil.copy(PATHS[sp["cap"]], os.path.join(pdir, f))
            s["kind"] = "screenshot"
            s.setdefault("layout", "inset")
            reg[str(i)] = {"platform": "web", "title": sp["cap"], "url": "https://example.org/" + sp["cap"], "license": "web screenshot",
                           "author": "", "file": f, "from": 0, "to": 0, "kind": "image", "query": "x"}
        else:                                          # a non-web picture: a portrait cover (flagged) / a document page
            f = f"media/shot_{i}.png"
            Image.new("RGB", sp["size"], (120, 110, 100)).save(os.path.join(pdir, f))
            s["kind"] = "image"
            reg[str(i)] = {"platform": "wikimedia", "title": "t", "file": f, "kind": "image", **sp.get("reg", {})}
        shots.append(s)
    words = [{"w": f"w{j}", "s": round(j * 0.5, 2), "e": round(j * 0.5 + 0.4, 2)} for j in range(int(step_end / 0.5) - 1)]
    json.dump({"subject": "web cards", "da": {"accent": "#2EC4F1", "background": "#0A1220", "text": "#FFFFFF"}, "captions": False,
               "motion": False, "wipes": 0, "glitch": False, "burns": 0, "icons": False, "money_rain": False, "cuts_only": True,
               "shots": shots}, open(os.path.join(pdir, "plan.json"), "w", encoding="utf-8"))
    json.dump(reg, open(os.path.join(pdir, "sources.json"), "w", encoding="utf-8"))
    json.dump({"words": words, "duration": step_end, "audio": wav}, open(os.path.join(pdir, "words.json"), "w", encoding="utf-8"))
    return pdir


def build(slug):
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        HB.build(slug)
    return open(os.path.join("projects", slug, "hf", "index.html"), encoding="utf-8").read(), buf.getvalue()


def page_cards(page):
    """{shot id: {pos, origin, z, dur, t, start, len}} of every inset card on the page"""
    out = {}
    for sid, pos, org in re.findall(r'<div id="s(\d+)c" class="icard"><img src="media/s\d+\.\w+" style="object-position:50% (\w+);'
                                    r'transform-origin:([^"]+)" /></div>', page):
        out[int(sid)] = {"pos": pos, "origin": org}
    for sid, z, d, t in re.findall(r'tl\.fromTo\("#s(\d+)c img",\{scale:1\.0\},\{scale:([\d.]+),duration:([\d.]+),'
                                   r'ease:"power2\.inOut"\},([\d.]+)\);', page):
        out.setdefault(int(sid), {}).update(z=float(z), dur=float(d), t=float(t))
    for sid, a, ln in re.findall(r'id="s(\d+)" class="clip[^"]*" data-start="([\d.]+)" data-duration="([\d.]+)"', page):
        if int(sid) in out:
            out[int(sid)].update(start=float(a), len=float(ln))
    return out


SPECS = [{"cap": "wiki", "start": 0.0}, {"cap": "card", "start": 6.0},
         {"cap": "wiki_noinfobox", "start": 8.0}, {"cap": "card", "start": 14.0},
         {"cap": "news", "start": 16.0}, {"cap": "card", "start": 22.0},
         {"cap": "wiki", "start": 24.0, "focus": "80% 26%", "zoom": 1.75}, {"cap": "card", "start": 30.0},
         {"cap": "wiki", "start": 32.0}, {"cap": "card", "start": 33.0},                       # 9: a 1.0 s web shot
         {"cap": "blank", "start": 35.0}, {"cap": "card", "start": 41.0},                      # 11: a blank page
         {"cap": "wiki_noinfobox", "start": 43.0}, {"cap": "card", "start": 44.3},             # 13: a 1.3 s web shot
         {"size": (1080, 1600), "reg": {"portrait": True}, "start": 46.0},                    # 15: a portrait cover (inset)
         {"size": (1600, 1000), "layout": "inset", "start": 50.0},                            # 16: a document, its own inset
         {"cap": "wiki", "layout": "full", "start": 54.0},                                    # 17: a web shot drawn full-frame
         {"cap": "card", "start": 58.0}]
WEB = {1: "wiki", 3: "wiki_noinfobox", 5: "news", 7: "wiki", 9: "wiki", 11: "blank", 13: "wiki_noinfobox"}

old_sfx = os.environ.pop("YTA_NO_AUTO_SFX", None)     # (the engine's own sounds ARE checked here: the keyboard clicks)
try:
    os.chdir(TMP)
    make_project("_wcst", SPECS, 60.0)
    t0_ = time.time()
    PAGE, LOG = build("_wcst")
    print(f"  --  the page: {time.time() - t0_:.1f} s", flush=True)
    CARDS = page_cards(PAGE)
    TYPES = [float(t) for t in re.findall(r'<audio id="fx\d+" class="clip" data-start="([\d.]+)"[^>]*src="audio/type-', PAGE)]

    # ============================================================== 1. the bug, on the page
    print("1. THE BUG ON THE PAGE: hf_build's web cards end on the page's text (shot 38: every line cut at the left edge)")
    for sid, name, wantz in ((1, "wiki", 1.75), (3, "wiki_noinfobox", 1.75), (5, "news", None)):
        cd = CARDS.get(sid, {})
        c, m = CAPS[name], MASKS[name]
        if "z" not in cd:
            ok(False, f"shot {sid} ({name}): a zoom tween on the page ({cd})")
            continue
        win = win_px(cd["origin"], cd["z"], c.W, c.H)
        L, R = edge_ink(m, win)
        wl, wr = white(content_of(c), win)
        ok(L == 0 and R == 0 and wl <= 0.15 and wr <= 0.15,
           f"shot {sid} ({name}): origin {cd['origin']} x{cd['z']:g} -> window {ri(win)}: letters on the left / right edge {L} / {R}, "
           f"white beside the content {wl * 100:.1f} / {wr * 100:.1f} % (4d144f9: 80% 26% cut the column's first letters, ~29 % white "
           f"on the right)")
        if wantz:
            ok(cd["z"] == wantz and win[0] <= COLUMN[0] and win[2] >= COLUMN[1],
               f"  ... the wiki window holds the whole article column {COLUMN} at 1.75 (got x{cd['z']:g}, {ri(win)[0]}..{ri(win)[2]})")
        sw = sweep_ink(m, cd["origin"], cd["z"], c.W, c.H)
        ok(sw == 0, f"  ... and through the last 30 % of the zoom's time no letter on a side edge either ({sw} px at worst - "
                    f"power2.inOut ends slowly: critic 15)")
    ends = {sid: (cd["t"] + cd["dur"], cd["start"] + cd["len"]) for sid, cd in CARDS.items() if "z" in cd and "start" in cd}
    ok(ends and all(e <= c_ - 0.3 + 1e-6 for e, c_ in ends.values()),
       f"every zoom ends >= 0.3 s before its clip does (zoom end / clip end: "
       f"{ {k: (round(a, 2), round(b, 2)) for k, a, b in ((k, *v) for k, v in ends.items())} })")
    for sid, what in ((9, "a 1.0 s web shot (too short to end its zoom before the cut)"), (11, "a blank page (no window keeps text)"),
                      (13, "a 1.3 s web shot (R5: decided on its span - its cut to the next -, under 1.7 s: 8b8b489 zoomed it 0.52 s "
                           "after a 0.42 s lead-in, never in a render part it opens - none there - and the line check disagreed)")):
        cd = CARDS.get(sid, {})
        zt = cd.get("start", 0) + 0.9 if cd.get("start") is not None else None
        ok(cd and "z" not in cd and zt is not None and not any(abs(t - zt) < 0.05 for t in TYPES)
           and re.search(rf"\[build\] shot {sid}: web card not zoomed", LOG) is not None,
           f"{what}: no zoom tween, no keyboard sound ('while the camera zooms'), 'web card not zoomed' in the log (critic 8)")
    zoomed = [sid for sid, cd in CARDS.items() if "z" in cd]
    ok(zoomed and all(any(abs(t - CARDS[sid]["t"]) < 0.01 for t in TYPES) for sid in zoomed),
       f"every zoomed web card keeps its keyboard clicks on the zoom's start (shots {zoomed})")
    c7 = CARDS.get(7, {})
    ok_try(lambda: c7.get("origin") == WC.card_zoom(os.path.join("projects", "_wcst", "media", "shot_7.png"), "80% 26%", 1.75)["origin"]
           and c7["origin"] != "80% 26%" and re.search(r"\[build\] shot 7: its own web zoom \(80% 26% x1\.75\) would cut the page's text",
                                                      LOG) is not None,
           f"a shot's own \"80% 26%\" x1.75: the page carries the rule's answer ({c7.get('origin')}), the log names it")

    # ============================================================== 6. wiring (from the same page)
    print("6. WIRING: the card's <img> box, its object-position, the insets that are no web card")
    ok_try(lambda: (WC.CARD_W, WC.CARD_H) == (IW, IH) == (1436, 806),
           f"webcard.CARD_W x CARD_H = the <img> box of hf_build's CSS: .icard 1440x810 minus its 2 px border on each side "
           f"(box-sizing: border-box) = {IW}x{IH} (critic 12: 1440x810 was 3 px off)")
    ok(all(CARDS.get(s_, {}).get("pos") == "top" for s_ in WEB), "every web card's <img> is object-position:50% top (what measure() "
       "assumes: a tall full-page capture shows its top)")
    for sid, what in ((15, "a portrait cover (inset)"), (16, 'a document with its own "layout": "inset"')):
        cd = CARDS.get(sid, {})
        ok(cd.get("origin") == "50% 50%" and cd.get("pos") == "center" and "z" not in cd
           and f'tl.fromTo("#s{sid}c img"' not in PAGE,
           f"{what}: transform-origin 50% 50%, object-position center, no zoom tween - not a web card (critic 17)")
    ok('id="s17c" class="icard"' not in PAGE and re.search(r'<img id="s17" class="clip media"', PAGE) is not None,
       'a web shot with its own "layout": "full": a full-frame still, no card')

    # ============================================================== 5. the exports follow the page
    print("5. THE EXPORTS FOLLOW THE PAGE (Premiere / CapCut take the card from the finished video, Fast export from the page)")
    pdir = os.path.abspath(os.path.join("projects", "_wcst"))
    real_extras = PR._lf_extras
    PR._lf_extras = lambda *a, **k: []
    try:
        with contextlib.redirect_stdout(io.StringIO()):
            v1, v2 = PR.pic_longform(types.SimpleNamespace(
                job=types.SimpleNamespace(slug="_wcst", P=lambda *a: os.path.join(pdir, *a)), words=[], dur=60.0, notes=[], plain=[],
                fps=30, w=1920, h=1080, slice=lambda a, b, n: {"name": n, "rendered": True, "t0": a, "t1": b, "src": "", "a": a},
                S=types.SimpleNamespace(_txt=lambda o: "")))
    finally:
        PR._lf_extras = real_extras
    byname = {c_["name"].split(" ")[0] + " " + c_["name"].split(" ")[1]: c_ for c_ in v1 if c_.get("name", "").startswith("shot ")}
    webs = [s_ for s_ in WEB]
    ok(all(byname.get(f"shot {s_}", {}).get("rendered") and not byname[f"shot {s_}"].get("still") and not byname[f"shot {s_}"].get("cam")
           for s_ in webs)
       and all(any(lab == "web card" and a <= SPECS[s_ - 1]["start"] + 0.01 and b >= SPECS[s_]["start"] - 0.01 for a, b, lab in v2)
               for s_ in webs),
       f"Premiere / CapCut (premiere.pic_longform): every web card is a slice of the finished video on V1 (never the capture as a "
       f"still with a camera of its own) under a 'web card' V2 window - the render's zoom, whatever it is ({len(webs)} cards)")
    part = os.path.join("projects", "_wcst_p1")
    shutil.copytree(os.path.join("projects", "_wcst"), part, ignore=shutil.ignore_patterns("hf"))
    PAGE1, _ = build("_wcst_p1")
    proj0 = FX.PROJ
    FX.PROJ = os.path.abspath("projects")
    try:
        with contextlib.redirect_stdout(io.StringIO()):
            FX.gfx_page("_wcst", 1)
        GFX = open(os.path.join(part, "hf", "gfx.html"), encoding="utf-8").read()
    except Exception as e:                             # noqa: BLE001
        GFX = f"(gfx_page failed: {e.__class__.__name__}: {e})"
    finally:
        FX.PROJ = proj0
    keep = []
    for s_ in webs:
        a = re.search(rf'<div id="s{s_}c" class="icard"><img [^>]*transform-origin:[^"]+" />', PAGE1)
        b = re.search(rf'tl\.fromTo\("#s{s_}c img",[^;]*;', PAGE1)
        keep.append(bool(a) and a.group(0) in GFX and (b is None or b.group(0) in GFX))
    ok(all(keep) and len(keep) == len(webs),
       f"Fast export (fastx's graphics page of a render part): every web card's transform-origin + zoom tween byte for byte {keep}")

    # ============================================================== 2. the rule on every drawn capture
    print("2. THE RULE on every drawn capture (judged on the drawn letters)")

    def judge(name, focus=None, zoom=None, path=None, art=()):
        """-> (answer, window px, a list of what is wrong) - the general checks (art = tags of letters drawn ON a picture: never
        cut, but not the page's words - a logo on key art - so not in the share of the rows' text)"""
        c, m = CAPS.get(name), MASKS.get(name)
        r = WC.card_zoom(path or PATHS[name], focus, zoom)
        win = win_px(r["origin"], r["z"], c.W, c.H)
        bad = []
        L, R = edge_ink(m, win)
        if L or R:
            bad.append(f"letters on the edges {L}/{R}")
        if r["z"] > 1.0 and top_ink(m, win):
            bad.append(f"the top edge across a line ({top_ink(m, win)} px)")
        if r["z"] > 1.0 and cross(m, win, "bottom"):
            bad.append(f"the bottom edge across a line ({cross(m, win, 'bottom')} columns)")
        words = m.copy()
        for t_ in art:
            b_ = [int(round(v)) for v in c.boxes[t_]]
            words[b_[1]:b_[3] + 1, b_[0]:b_[2] + 1] = False
        if r["z"] > 1.0 and focus is None and row_share(words, win) < 0.6:
            bad.append(f"{row_share(words, win) * 100:.0f} % of its rows' text")
        if not 1.0 <= r["z"] <= (3.0 if zoom else 2.2):
            bad.append(f"z {r['z']}")
        return r, win, bad

    def rule(name, extra, what, **kw):
        def go():
            r, win, bad = judge(name, **kw)
            more = extra(r, win)
            print(f"        {name}: {r['origin']} x{r['z']:g} -> {ri(win)} {r.get('why', '')}", flush=True)
            if bad:
                raise AssertionError("; ".join(bad))
            return more
        ok_try(go, what)

    cw = lambda c: CAPS[c]
    rule("wiki", lambda r, w: r["z"] == 1.75 and w[0] <= COLUMN[0] and w[2] >= COLUMN[1]
         and abs(white(content_of(cw("wiki")), w)[0] - white(content_of(cw("wiki")), w)[1]) <= 0.02,
         "wiki (infobox): 1.75, the whole article, centred (white left / right within 2 %), no letter cut, top edge on no line")
    rule("wiki_noinfobox", lambda r, w: r["z"] == 1.75 and w[0] <= COLUMN[0] and w[2] >= COLUMN[1]
         and abs(white(content_of(cw("wiki_noinfobox")), w)[0] - white(content_of(cw("wiki_noinfobox")), w)[1]) <= 0.02,
         "wiki without infobox: the same - centred, never the empty half the old zoom showed")
    rule("news", lambda r, w: w[1] >= 150 and inside(cw("news").boxes["headline"], w) and r["z"] >= 1.5,
         "news: the window starts under the masthead panel, the headline whole, the rail never cut")
    rule("keyart", lambda r, w: inside(cw("keyart").boxes["headline"], w) and inside(cw("keyart").boxes["kicker"], w)
         and (inside(cw("keyart").boxes["logo"], w) or cw("keyart").boxes["logo"][2] <= w[0] or cw("keyart").boxes["logo"][0] >= w[2]),
         "key art + headline panel: the headline whole; the logo letters drawn on the art whole or left out (the art itself may be cut)",
         art=("logo",))
    for nm in ("fullbleed_design", "fullbleed_busy"):
        rule(nm, lambda r, w, nm=nm: r["z"] > 1.0 and inside(cw(nm).boxes["headline"], w),
             f"{nm}: a headline drawn over a photo is whole (critic MUST 1: the prototype ended on 'pictu|re' - text on a picture was "
             f"not protected)")
    rule("blank", lambda r, w: r["z"] == 1.0, "a blank page: no zoom (z 1.0)")
    ok_try(lambda: ri(win_px(WC.card_zoom(PATHS["tall"])["origin"], WC.card_zoom(PATHS["tall"])["z"], 1920, 3000))[0]
           in range(ri(win_px(WC.card_zoom(PATHS["wiki"])["origin"], WC.card_zoom(PATHS["wiki"])["z"], 1920, 1080))[0] - 1,
                    ri(win_px(WC.card_zoom(PATHS["wiki"])["origin"], WC.card_zoom(PATHS["wiki"])["z"], 1920, 1080))[0] + 2)
           and win_px(WC.card_zoom(PATHS["tall"])["origin"], WC.card_zoom(PATHS["tall"])["z"], 1920, 3000)[3] <= 1080,
           "a tall full-page capture (1920x3000): the wiki's x window (+-1 px), inside the top 1080 rows the card shows")
    rule("small43", lambda r, w: w[3] <= 450.5 and w[2] <= 800.5, "a 4:3 capture (800x600): the window inside the 800x450 the card shows")
    ok_try(lambda: WC.card_zoom(CORRUPT)["z"] == 1.0 and WC.card_zoom(CORRUPT, "30% 40%", 1.6)["z"] == 1.6
           and WC.card_zoom(CORRUPT, "30% 40%", 1.6)["origin"] == "30.00% 40.00%",
           "a corrupt file: no zoom, no exception; with a valid own focus + zoom: those")
    rule("ticker", lambda r, w: r["z"] >= 1.5 and (w[1] >= cw("ticker").boxes["ticker"][3] or w[3] <= cw("ticker").boxes["ticker"][1]),
         "a full-width ticker across the window's rows: still zoomed, the window above / under it (critic 5: the prototype gave 1.0)")
    rule("news_bar", lambda r, w: r["z"] >= 1.5 and w[3] <= cw("news_bar").boxes["bar"][1] and inside(cw("news_bar").boxes["headline"], w),
         "a reader-support bar along the bottom of a shallow news page: the window above it, the headline whole")
    rule("news_deep", lambda r, w: r["z"] > 1.75 and w[1] >= 525 and inside(cw("news_deep").boxes["headline"], w),
         "a deep header (an ad slot + a masthead to 530 px): zoomed further, the window starts under the masthead, the headline whole")
    rule("news_deep_bar", lambda r, w: r["z"] >= 1.5 and w[3] <= cw("news_deep_bar").boxes["bar"][1]
         and inside(cw("news_deep_bar").boxes["headline"], w),
         "... + a reader-support bar along its bottom, in that window's rows: still zoomed, the window ends above the bar's text, the "
         "headline whole (critic 5: the Guardian + its bar gave no zoom at all)")
    rule("toc", lambda r, w: w[0] <= COLUMN[0] and w[2] >= COLUMN[1]
         and abs((COLUMN[0] - w[0]) - (w[2] - COLUMN[1])) <= 0.02 * (w[2] - w[0]),
         "a pinned Contents sidebar left of the article: the window is centred on the article it holds (critic 7: the prototype "
         "centred on all the rows' text - 132 px white on the left, 18 on the right)")
    k1920 = 1436 / 1920
    rule("narrow", lambda r, w: r["z"] == 2.2 and r["z"] * k1920 <= 1.65 + 1e-9,
         "a narrow page (a 700 px column) at 1920 px: raised to 2.2 so it fills the card (1.65 card px per capture px)")
    rule("narrow1280", lambda r, w: r["z"] == 1.75,
         "the same page at 1280x720: no raise (1.75 already shows a capture px 1.96 card px wide - critic 14)")
    ok_try(lambda: max(abs(a / 2 - b) for a, b in zip(win_px(WC.card_zoom(PATHS["wide3840"])["origin"], WC.card_zoom(PATHS["wide3840"])["z"],
                                                              3840, 2160),
                                                       win_px(WC.card_zoom(PATHS["wiki"])["origin"], WC.card_zoom(PATHS["wiki"])["z"], 1920,
                                                              1080))) <= 1.0
           and WC.card_zoom(PATHS["wide3840"])["z"] == 1.75,
           "a 3840x2160 capture of the same page: the 1920 one's window, exactly (measured box-averaged by a whole factor - no "
           "resampler, the same numbers with any Pillow: critic 16)")

    # ---------------------------------------------------------------- the 2026-11-16 review: R1, R2, R3 (judged on the drawn letters)
    def judged(name, focus=None, zoom=None):
        """-> (answer, window px, letters in its top edge band, letters on its side edges, columns a line crosses its bottom edge)"""
        c, m = CAPS[name], MASKS[name]
        r = WC.card_zoom(PATHS[name], focus, zoom)
        win = win_px(r["origin"], r["z"], c.W, c.H)
        L, R = edge_ink(m, win)
        B = cross(m, win, "bottom") if r["z"] > 1.0 else 0
        print(f"        {name} {focus or '-'} x{zoom or '-'}: {r['origin']} x{r['z']:g} -> {ri(win)} top band {top_band(m, win)} (edge "
              f"rows {top_ink(m, win)}), sides {L}/{R}, bottom edge across a line in {B} columns | {r.get('why', '')} | "
              f"{r.get('notes')}", flush=True)
        return r, win, top_band(m, win), L + R, B

    def same_origin(r, fo, tol=0.05):
        return all(abs(float(a.rstrip("%")) - float(b.rstrip("%"))) <= tol for a, b in zip(r["origin"].split(), fo.split()))

    ok_try(lambda: (lambda r: r[0]["z"] == 2.0 and r[0]["origin"].startswith("10.00% ") and r[2] == 0 and r[3] == 0)(
               judged("news", "10% 50%", 2.0)),
           'R1: a shot\'s own "10% 50%" x2 on the news page - the rail beside the window has letters in every top edge\'s rows across '
           'the whole width: its zoom and x kept, its top edge on no line of the window, judged on its own columns (8b8b489: through a '
           'line, 569 letter px on its edge rows - the wanted range held no top clean across the whole width, nothing was tried after it)')
    fo_d = "20.83% 81.66%"                             # (dense_side: x 200..1160, the top edge at 440 mid-break, its bottom mid-break)
    ok_try(lambda: (lambda r: r[0]["z"] == 2.0 and same_origin(r[0], fo_d) and r[2] == 0 and r[3] == 0 and not r[0]["notes"])(
               judged("dense_side", fo_d, 2.0)),
           f'R1: a shot\'s own "{fo_d}" x2 whose window is clean in its own columns, a dense value column beside it: kept as written, no '
           f'note (8b8b489: moved onto the top whose bottom edge met the value column\'s one gap, and "would cut the page\'s text" logged)')
    ok_try(lambda: all([(lambda r: 1.0 < r[0]["z"] < 2.0 and r[2] == 0 and r[3] == 0 and r[4] == 0
                         and r[1][1] >= CAPS["ticker_column"].boxes["ticker"][3])(judged("ticker_column", None, zo)) for zo in (None, 3.0)]),
           "R2: a ticker right under the masthead, a dense column (no clean top edge in it), a pull quote under its paragraph break - the "
           "page's own window and an own zoom 3.0: the clean window, its top edge in the break, zoomed less - never a top edge across a "
           "line (8b8b489: x2.05 through the ticker, 724 letter px on its edge rows; x3 with a line flush under its top - a cut cost 1.0, "
           "under a quarter of an own zoom's change) - nor a bottom edge (2nd review, 650f974: x1.55 ended across a line of the column, "
           "192 columns)")
    ok_try(lambda: (lambda r: 2.88 - 1e-9 <= r[0]["z"] <= 3.0 and r[2] == 0 and r[3] == 0 and r[4] == 0
                    and r[1][1] >= CAPS["ticker_column_noquote"].boxes["ticker"][3])(judged("ticker_column_noquote", None, 3.0)),
           "R2: ... the same page without the quote, an own zoom 3.0: kept - the clean top edge in the break at that zoom (8b8b489: the "
           "first top that placed at x3, a line flush under it, hid it) - but never ending across a line of the dense column: at most "
           "4 % lower so its bottom edge lands between two lines, its top kept (2nd review, 650f974: x3 exactly, its bottom edge across a "
           "line in 201 columns)")
    lgm = np.zeros_like(MASKS["heavy_logo"])
    lgb = [int(round(v)) for v in CAPS["heavy_logo"].boxes["logo"]]
    lgm[lgb[1]:lgb[3], lgb[0]:lgb[2]] = MASKS["heavy_logo"][lgb[1]:lgb[3], lgb[0]:lgb[2]]

    def logo_whole(fo, zo):
        c = CAPS["heavy_logo"]
        r = WC.card_zoom(PATHS["heavy_logo"], fo, zo)
        w = win_px(r["origin"], r["z"], c.W, c.H)
        x0, y0, x1, y1 = ri(w)
        L, R = edge_ink(lgm, w)
        B = int(lgm[max(0, y1 - 2):y1 + 1, max(0, x0):x1].sum()) if y1 < c.H - 1 else 0
        print(f"        heavy_logo {fo or '-'} x{zo or '-'}: {r['origin']} x{r['z']:g} -> {ri(w)} logo px on its edges L/R/T/B "
              f"{L}/{R}/{top_band(lgm, w)}/{B}", flush=True)
        return r["z"] > 1.0 and L == 0 and R == 0 and B == 0 and top_band(lgm, w) == 0
    ok_try(lambda: all([logo_whole(fo, zo) for fo, zo in (("50% 0%", 2), (None, None), ("50% 100%", None), ("40% 20%", 2.5))]),
           "R3: heavy logo letters on key art (filling 0.91-0.94 of their box, like the GTA logo's 0.90-0.91): whole or left out at every "
           "edge - an own \"50% 0%\" x2, the page's own window, \"50% 100%\", \"40% 20%\" x2.5 (8b8b489: dropped as 'solid rectangles', "
           "\"50% 0%\" x2's left edge went through them - 726 logo px on it)")

    def logo_lines():
        ls = WC.measure(PATHS["heavy_logo"])["art_lines"]
        rows = [all(any(l[0] <= x + 2 and l[2] >= x + 62 and l[1] <= y0 + 2 and l[3] >= y0 + 91 for l in ls)
                    for x in range(90 + 20 * i, 90 + 20 * i + 71 * (5 - i), 71)) for i, y0 in enumerate((250, 365, 465))]
        bx = CAPS["heavy_logo_boxes"].boxes["buttons"]
        lb = WC.measure(PATHS["heavy_logo_boxes"])["art_lines"]
        print(f"        heavy_logo art lines {ls} (logo rows covered: {rows}); with 3 white boxes: {lb}", flush=True)
        return all(rows) and not any(l[0] < bx[2] and l[2] > bx[0] and l[1] < bx[3] and l[3] > bx[1] for l in lb)
    ok_try(logo_lines, "R3: ... every letter of the logo's 3 rows is in a line drawn on art (measure's art_lines); 3 solid white boxes "
                       "side by side on the art are still no line - a box's rows and columns all span it, a letter's never do")

    # ---------------------------------------------------------------- the 2nd 2026-11-16 review (650f974): R7 (judged on the drawn letters)
    print("R7. THE BOTTOM EDGE TOO: no card ends on a line cut across its top or bottom edge; none such: no zoom")
    ok_try(lambda: (lambda r: 2.88 - 1e-9 <= r[0]["z"] <= 3.0 and r[2] == 0 and r[3] == 0 and r[4] == 0
                    and any("would cut the page's text" in n_ for n_ in r[0]["notes"]))(judged("wiki", None, 3.0)),
           "R7: an own zoom 3.0 on the wiki: at most 4 % lower (never raised) so its bottom edge lands between two lines, its note says "
           "x3 would cut the page's text (650f974: x3 exactly, its bottom edge across a whole line of the column - 160 columns - and no "
           "note: the bottom edge was only a wish)")
    ok_try(lambda: (lambda r: 1.0 < r[0]["z"] <= 2.0 and r[2] == 0 and r[3] == 0 and r[4] == 0
                    and any("would cut the page's text" in n_ for n_ in r[0]["notes"]))(judged("wiki", "85% 50%", 2.0)),
           'R7: a shot\'s own focus on the infobox, "85% 50%" x2 - a hand plan, as the make-video skill allows -: a window whose bottom '
           'edge crosses no infobox row, its note says the own one would cut the page\'s text (650f974: its bottom edge across an '
           'infobox row, 53 columns, while the skill keeps a focus "only where they cut no word")')

    def edges_sweep():
        grid = [(None, None)] + [(f"{fx}% {fy}%", zo) for fx in (20, 50, 85) for fy in (10, 40, 70) for zo in (None, 2.0, 2.6)]
        pages = ("wiki", "wiki_noinfobox", "news", "news_deep_bar", "ticker", "toc", "dense_side", "ticker_column", "narrow")
        bad_, n_ = [], 0
        for name in pages:
            c, m = CAPS[name], MASKS[name]
            for fo, zo in grid:
                r = WC.card_zoom(PATHS[name], fo, zo)
                if r["z"] <= 1.0:
                    continue
                n_ += 1
                w = win_px(r["origin"], r["z"], c.W, c.H)
                T, B = cross(m, w, "top"), cross(m, w, "bottom")
                if T or B:
                    bad_.append(f"{name} {fo or '-'} x{zo or '-'}: {r['origin']} x{r['z']:g} top / bottom {T} / {B}")
        print(f"        {n_} zoomed windows of {len(pages)} pages x {len(grid)} values: {len(bad_)} with a line cut across the top / "
              f"bottom edge {bad_[:5]}", flush=True)
        return n_ >= 150 and not bad_
    ok_try(edges_sweep, "R7: 9 drawn pages x 28 values (the page's own window; an own focus 20 / 50 / 85 % x 10 / 40 / 70 % with no zoom "
                        "of its own, 2.0, 2.6): no zoomed card ends on a line cut across its top or bottom edge (650f974: 24 of 252 did - "
                        "the wiki's own 2.6 at 40 %, the news page's own 20% 70%, the ticker column's own window)")
    ok_try(lambda: (lambda a, b: a["z"] == 1.0 and "no window of the page keeps its text whole" in a["why"] and b["z"] == 1.0
                    and any("would cut the page's text" in n_ for n_ in b["notes"]))(
               WC.card_zoom(PATHS["overlapped"]), WC.card_zoom(PATHS["overlapped"], None, 2.5)),
           "R7: a page where no edge can sit between two lines (lines of letters overlapping, top to bottom): no zoom - the whole page, "
           "nothing cut - for the page's own window and for an own zoom 2.5, whose note says it would cut the page's text (650f974: "
           "zoomed, its bottom edge across the lines - the 'last resort' the skill's \"a page with no such window is not zoomed\" "
           "never had)")

    # ============================================================== 3. a shot's own values
    print("3. A SHOT'S OWN \"focus\" / \"zoom\"")
    k_ = 1436 / 1920
    zo, x0o, y0o = 2.05, 130, 170                      # a clean window of the news page: the meta + article columns, under the masthead
    fo = f"{x0o / (1920 * (1 - 1 / zo)) * 100:.2f}% {y0o * k_ / 806 / (1 - 1 / zo) * 100:.2f}%"
    ok_try(lambda: WC.card_zoom(PATHS["news"], fo, zo)["z"] == zo
           and all(abs(float(a.rstrip("%")) - float(b.rstrip("%"))) <= 0.05
                   for a, b in zip(WC.card_zoom(PATHS["news"], fo, zo)["origin"].split(), fo.split()))
           and not WC.card_zoom(PATHS["news"], fo, zo)["notes"],
           f"a shot's own focus + zoom whose window is already clean ({fo} x{zo} on the news page): kept as written, no note")
    rule("wiki", lambda r, w: r["z"] == 1.75 and abs(white(content_of(cw("wiki")), w)[0] - white(content_of(cw("wiki")), w)[1]) <= 0.02
         and r["notes"], 'an own "80% 26%" x1.75 that cuts the article: the article centred instead (the page fits: never an empty '
         'half), a note says so', focus="80% 26%", zoom=1.75)
    rule("wiki_noinfobox", lambda r, w: r["z"] <= 2.02 and w[0] <= COLUMN[0] and w[2] >= COLUMN[1] and r["notes"],
         "an own zoom 2.6 on a 947 px article with no gap in it: lowered until the article fits (<= 2.02), a note says so", zoom=2.6)
    rule("wiki", lambda r, w: r["z"] == 2.6 and w[0] <= COLUMN[0] and w[2] >= 1100,
         "... the same 2.6 beside an infobox: kept - its window holds the whole text column (the infobox's picture may be cut, never a "
         "letter)", zoom=2.6)
    base = WC.card_zoom(PATHS["wiki"]) if WC else {}
    for bad_f, bad_z in (("150% 20%", None), ("abc", None), (None, 0.8), (None, 9), (None, True), (None, float("nan")),
                         ("left right", None), ({"x": 1}, "2x")):
        ok_try(lambda bad_f=bad_f, bad_z=bad_z: {k: v for k, v in WC.card_zoom(PATHS["wiki"], bad_f, bad_z).items() if k in ("z", "origin")}
               == {k: base[k] for k in ("z", "origin")} and WC.card_zoom(PATHS["wiki"], bad_f, bad_z)["notes"],
               f"an invalid own value (focus {bad_f!r}, zoom {bad_z!r}): ignored - the page's own window - and a note")
    ib = MASKS["wiki"].copy()
    ib[:, :1124] = False                               # the infobox's letters only

    def infobox_whole(r, w):
        x0, y0, x1, y1 = ri(w)
        rows = ib[max(0, y0):y1]
        return int(rows.sum()) > 0 and int(rows[:, max(0, x0):x1].sum()) == int(rows.sum())
    for f_, z_ in (("85% 30%", 2.5), ("90% 30%", 3.0)):
        rule("wiki", lambda r, w, z_=z_: r["z"] == z_ and infobox_whole(r, w),
             f"an own focus on the infobox (\"{f_}\" x{z_:g}): its zoom kept, the infobox's text whole (critic 6: the 19 px gutter "
             f"beside it could never take a 33 px clear edge - lowered to 2.1 / 2.85 and the infobox chopped)", focus=f_, zoom=z_)
    pf = [("top right", (1.0, 0.0)), ("bottom left", (0.0, 1.0)), ("top center", (0.5, 0.0)), ("center", (0.5, 0.5)),
          ("right top", (1.0, 0.0)), ("center top", (0.5, 0.0)), ("left 30%", (0.0, 0.3)), ("30% top", (0.3, 0.0)),
          ("20% 75%", (0.2, 0.75)), ("left", (0.0, 0.5)), ("top", (0.5, 0.0)), ("left right", None), ("top bottom", None),
          ("150% 20%", None), ("abc", None), ("", None), ("10% 20% 30%", None), (None, None)]
    wrong = [(a, WC.parse_focus(a)) for a, b in pf if WC.parse_focus(a) != b] if WC else "no studio/webcard.py"
    ok_try(lambda: all(WC.parse_focus(a) == b for a, b in pf),
           "CSS's own reading of a focus: a keyword pair by axis - \"top right\" = 100% 0%, \"bottom left\" = 0% 100%, \"top center\" = "
           "50% 0% -, \"center\" = 50% 50%, one keyword centres the other axis; two of one axis / out of range / junk = invalid (critic "
           f"MUST 2: the prototype read \"top right\" as 0% 100%) {wrong or ''}")
    ok_try(lambda: WC.parse_zoom("1.5") == 1.5 and WC.parse_zoom(2) == 2.0 and all(WC.parse_zoom(v) is None
                                                                                    for v in (0.8, 9, True, float("nan"), "x", None)),
           "an own zoom: a number or numeric string 1.0-3.0 (not a bool, not NaN)")

    def r4_kept():
        out = []
        for f_ in ("45% 19.49%", "55% 19.49%"):
            r = WC.card_zoom(PATHS["wiki"], f_, 1.75)
            print(f"        wiki {f_} x1.75: {r['origin']} x{r['z']:g} | {r['notes']}", flush=True)
            out.append(r["z"] == 1.75 and same_origin(r, f_) and not r["notes"])
        return all(out)
    ok_try(r4_kept, 'R4: a shot\'s own "45% 19.49%" / "55% 19.49%" x1.75 on the wiki - a clean window that holds the whole page\'s text: '
                    'kept as written, no note (8b8b489: centred on the text, and "would cut the page\'s text" logged - the make-video '
                    'skill keeps a focus "where it cuts no word")')
    ok_try(lambda: (lambda n: len(n) == 1 and "would show none of the page's text" in n[0] and "cut" not in n[0])(
               WC.card_zoom(PATHS["blank"], "30% 40%", 1.6)["notes"]),
           'R4: a note names what is wrong with the own window - on a blank page "30% 40%" x1.6 "would show none of the page\'s text", '
           'never "would cut" it (8b8b489: "would cut the page\'s text" for every move)')

    # ============================================================== 4. memo + speed
    print("4. MEMO + SPEED")

    def memo_check():
        p = os.path.join(TMP, "caps", "memo.png")
        shutil.copy(PATHS["wiki"], p)
        opened, real = [0], Image.open

        def counting(*a, **k):
            opened[0] += 1
            return real(*a, **k)
        Image.open = counting
        try:
            WC._memo.clear(); WC._answers.clear()
            t = time.time()
            WC.card_zoom(p)
            dt = time.time() - t
            WC.card_zoom(p)
            WC._answers.clear()
            WC.card_zoom(p)                             # (the answers forgotten: the layout's own memo)
            n1 = opened[0]
            st = os.stat(p)
            os.utime(p, ns=(st.st_atime_ns, st.st_mtime_ns + 5_000_000_000))
            WC.card_zoom(p)
            n2 = opened[0]
        finally:
            Image.open = real
        print(f"        one 1920x1080 capture measured + its window in {dt * 1000:.0f} ms", flush=True)
        return n1 == 1 and n2 == 2 and dt < 2.0
    ok_try(memo_check, "the same capture twice / its layout again: ONE Image.open; touched (a new mtime): measured again; < 2 s")

    # ============================================================== 7. What's new
    print("7. WHAT'S NEW")
    wn = json.load(open(os.path.join(ROOT, "library", "whatsnew.json"), encoding="utf-8"))
    ids = [e_.get("id") for e_ in wn]
    isfix = lambda x: str(x.get("title", "")).startswith(("Fix:", "Fixes:"))
    e_ = next((x for x in wn if x.get("id") == "2026-11-16-web-card-zoom"), None)
    i_ = ids.index(e_["id"]) if e_ else -1
    feats = [j for j, x in enumerate(wn[:max(i_, 0)]) if not isfix(x)]
    older = [j for j, x in enumerate(wn) if isfix(x) and str(x.get("date", "")) < "2026-11-16"]
    tx = json.dumps(e_ or {}, ensure_ascii=False)
    ok(bool(e_) and isfix(e_) and e_.get("date") == "2026-11-16" and len(e_.get("items") or []) == 1 and e_.get("try") and feats
       and all(isfix(x) and str(x.get("date", "")) >= "2026-11-16" for x in wn[max(feats) + 1:i_])
       and all(j > i_ for j in older) and len(set(ids)) == len(ids),
       "What's new: a Fix entry under every feature entry, above every older Fix entry (only same-day Fix entries may sit above it - "
       "checked by meaning, never by a neighbour's id: critic MUST 4), one paragraph + a try line, no duplicate id")
    ok(bool(e_) and "website" in tx.lower() and "Wikipedia" in tx and not any(x in tx for x in (".py", "studio.", "transform", "origin",
                                                                                             "%", "px")),
       "  ... it names website cards in plain words (no file names, no CSS words, no numbers in % or px)")
    it_ = " ".join(map(str, (e_ or {}).get("items") or []))
    ok("every word at the card's edges whole" in it_ and re.search(r"no zoom[^.:;]* keep[^.:;]* every word[^.:;]* stays still", it_),
       "  ... every word at the card's edges stays whole - the top and bottom ones too now (R7) - and a page where no zoom can keep "
       "them so stays still: said so (2nd review: a card could end on a line cut across its bottom edge)")

    def try_line():                                    # (the 2nd review: the line sent a rendered video to Fast export / Cloud render)
        tr = str((e_ or {}).get("try", ""))
        proj0 = FE.PROJ
        FE.PROJ = os.path.join(TMP, "fe_projects")
        try:
            slug = "_wcst_done"                        # a video rendered before the update, its edit untouched since
            d_ = os.path.join(FE.PROJ, slug)
            os.makedirs(os.path.join(d_, "media"), exist_ok=True)
            os.makedirs(os.path.join(d_, "out"), exist_ok=True)
            shutil.copy(PATHS["wiki"], os.path.join(d_, "media", "shot_1.png"))
            json.dump({"shots": [{"id": 1, "start": 0.0, "kind": "screenshot", "layout": "inset", "queries": ["x"], "must_show": "x"}]},
                      open(os.path.join(d_, "plan.json"), "w", encoding="utf-8"))
            json.dump({"1": {"platform": "web", "file": "media/shot_1.png", "kind": "image", "from": 0, "to": 0}},
                      open(os.path.join(d_, "sources.json"), "w", encoding="utf-8"))
            json.dump({"words": [], "duration": 6.0, "audio": "voice.wav"}, open(os.path.join(d_, "words.json"), "w", encoding="utf-8"))
            json.dump({"options": {"runner": "claude", "sfx": False}}, open(os.path.join(d_, "job.json"), "w", encoding="utf-8"))
            json.dump({"steps": {"linecheck": {"pct": 100}}}, open(os.path.join(d_, "progress.json"), "w", encoding="utf-8"))
            t_ = time.time() - 3 * 86400
            for n_ in ("plan.json", "sources.json", "words.json", "job.json", "progress.json"):
                os.utime(os.path.join(d_, n_), (t_, t_))
            fin = os.path.join(d_, "out", slug + ".mp4")
            open(fin, "wb").write(b"\0" * 64)
            os.utime(fin, (t_ + 86400, t_ + 86400))
            refused = {}
            with contextlib.redirect_stdout(io.StringIO()):
                for mode in ("fast", "render"):        # (mode "render": Cloud render's own check - cloud.readiness calls it)
                    ok_, why_, _f = FE.readiness(slug, force=True, auto_sound=True, mode=mode)
                    refused[mode] = not ok_ and any("already rendered" in w_ for w_ in why_)
        finally:
            FE.PROJ = proj0
        routes = re.findall(r"\b(?:with|on|by|through|in|use|try) (Cloud render|Fast export)\b", tr)
        print(f"        try line {tr!r} | a rendered video refused (--force too) by Fast export / Cloud render: {refused} | named as a "
              f"way to the new cards: {routes}", flush=True)
        return (all(refused.values()) and 'FE.readiness(slug, mode="render")' in inspect.getsource(CL.readiness)
                and "render_busy" not in inspect.getsource(RP) and not routes and re.search(r"\brender it again\b", tr)
                and "your PC" in tr)
    ok_try(try_line, "  ... its try line sends a video already rendered to the one way to the new cards - render it again on the PC "
                     "(studio.render_parts never refuses one) -, never to Fast export or Cloud render: both refuse it ('already "
                     "rendered', --force too) and their refusal hands over the old render (2nd review: 'rendered again - on your PC, "
                     "with Cloud render or with Fast export')")

    # ============================================================== 8. docs
    print("8. DOCS")
    sk = open(os.path.join(ROOT, ".claude", "skills", "make-video", "SKILL.md"), encoding="utf-8").read()
    ln = next((x for x in sk.splitlines() if "screenshot cards pop in" in x), "")
    ok("zoom into the data" not in sk and "page's own text" in ln and "never end on a word cut" in ln and "studio/webcard.py" in ln,
       "the make-video skill's renderer line: the card zooms onto the page's own text and never ends on a cut word ('zoom into the "
       "data' gone)")
    ok(re.search(r"never end on a word cut at any of the card's edges[^;]*bottom", ln) is not None
       and "kept only where they cut no word" in ln and "a page with no such window is not zoomed" in ln
       and re.search(r"else[^.]*(nearest|closest)[^.]*window", ln) is not None,
       "  ... at every edge, the bottom one too; a hand plan's focus / zoom kept only where they cut no word, else the nearest window "
       "that cuts none is used - and a page with no such window is not zoomed (2nd review: the bottom edge was only a wish, and a "
       "'last resort' zoomed a page whose every window cut a line)")

    # ============================================================== 9. cloud render
    print("9. CLOUD RENDER: an edit with a website card is built again once")

    def old_sig(slug):                                 # 4d144f9's cloud.inputs_sig, verbatim
        h = hashlib.sha256()
        for n in ("plan.json", "words.json", "sources.json"):
            try:
                h.update(open(CL.P(slug, n), "rb").read())
            except OSError:
                h.update(b"-")
        o = ((CL._j(CL.P(slug, "job.json"), {}) or {}).get("options") or {})
        h.update(json.dumps({k: o.get(k) for k in ("runner", "sound_pass", "autopilot", "sfx")}, sort_keys=True).encode())
        return h.hexdigest()[:32]
    proj_cl = CL.PROJ
    CL.PROJ = os.path.join(TMP, "cloud_projects")
    try:
        for slug, plat in (("_c_web", "web"), ("_c_plain", "youtube")):
            os.makedirs(os.path.join(CL.PROJ, slug), exist_ok=True)
            json.dump({"shots": [{"id": 1, "start": 0}]}, open(CL.P(slug, "plan.json"), "w"))
            json.dump({"words": [], "duration": 4.0}, open(CL.P(slug, "words.json"), "w"))
            json.dump({"1": {"platform": plat, "file": "media/shot_1.png", "kind": "image"}}, open(CL.P(slug, "sources.json"), "w"))
            json.dump({"options": {"runner": "cloud"}}, open(CL.P(slug, "job.json"), "w"))
        s_web, s_plain = CL.inputs_sig("_c_web"), CL.inputs_sig("_c_plain")
        rev0 = WC.REV if WC else None
        try:
            if WC:
                WC.REV = "test-next-rule"
            s_web2, s_plain2 = CL.inputs_sig("_c_web"), CL.inputs_sig("_c_plain")
        finally:
            if WC:
                WC.REV = rev0
        src = inspect.getsource(CL.Run.build)
        ok(s_plain == old_sig("_c_plain") == s_plain2,
           "an edit with no website card keeps its cloud signature (its built and paid parts stay reused - no new render)")
        ok(s_web != old_sig("_c_web") and s_web2 != s_web and "inputs_sig(self.slug)" in src and 'self.lg.get("inputs") == sig' in src,
           "an edit with a website card: its signature carries the card rule's revision - the ledger's old one no longer matches, so "
           "Run.build builds its parts again (they held the 80% 26% cards) - and a later rule change does it again (critic MUST 3)")
    finally:
        CL.PROJ = proj_cl

    # ============================================================== 10. the line check
    print("10. THE LINE CHECK: a website card's 3rd tile = the end of its zoom")
    make_project("_wcst_lc", [{"cap": "wiki", "start": 0.0}, {"cap": "card", "start": 6.0}], 8.0)
    sc0, red0 = RV._scorer, RV._red
    RV._scorer = lambda root: (lambda s, e, f: None)  # (no picture-check model here)
    RV._red = lambda plan, slug: 0.0
    try:
        with contextlib.redirect_stdout(io.StringIO()):
            RV.lines("_wcst_lc", prefix="wclc", order={})
    finally:
        RV._scorer, RV._red = sc0, red0
    sheet = Image.open(os.path.join("projects", "_wcst_lc", "wclc_1.jpg")).convert("RGB")
    tile = lambda j: np.asarray(sheet.crop((j * 300, 0, j * 300 + 300, 169))).astype(np.int16)
    whole = np.asarray(Image.open(PATHS["wiki"]).convert("RGB").resize((300, 169))).astype(np.int16)

    def lc_check():
        box = WC.end_box(PATHS["wiki"], None, None, 6.0)
        end = np.asarray(Image.open(PATHS["wiki"]).convert("RGB").crop(box).resize((300, 169))).astype(np.int16)
        d0, d2, d2w = (float(np.abs(tile(0) - whole).mean()), float(np.abs(tile(2) - end).mean()),
                       float(np.abs(tile(2) - whole).mean()))
        print(f"        tile 1 vs the whole page {d0:.1f}, tile 3 vs the end of the zoom {d2:.1f} (vs the whole page {d2w:.1f})", flush=True)
        return box and d0 < 10 and d2 < 10 and d2w > d2 + 5
    ok_try(lc_check, "the line check's sheet: the 1st tile the whole capture, the 3rd what the card shows at the end of its zoom "
                     "(4d144f9: the whole capture three times - a cut word was on no sheet)")

    # ============================================================== R5: the page and the line check decide alike whether a card zooms
    print("R5. ZOOM OR NOT: the page (a whole build, a render part) and the line check's 3rd tile decide alike")
    d5 = make_project("_wcst5", [{"cap": "card", "start": 0.0}, {"cap": "wiki", "start": 2.0}, {"cap": "card", "start": 3.0},
                                 {"cap": "wiki", "start": 5.0}, {"cap": "card", "start": 6.5}, {"cap": "wiki", "start": 9.0},
                                 {"cap": "card", "start": 10.8}], 13.0)
    pl5 = json.load(open(os.path.join(d5, "plan.json"), encoding="utf-8"))
    pl5.update({"cut_mix": "dissolves", "dissolve_len": 1.0})      # (a style's 1 s dissolves: shot 2's clip runs 1 s before its cut)
    json.dump(pl5, open(os.path.join(d5, "plan.json"), "w", encoding="utf-8"))
    PAGE5, _ = build("_wcst5")
    p5 = os.path.join("projects", "_wcst5_p2")                     # a render part opening on shot 4, laid out as studio.slice does
    shutil.rmtree(p5, ignore_errors=True)
    shutil.copytree(d5, p5, ignore=shutil.ignore_patterns("hf"))
    json.dump(dict(pl5, shots=[dict(s, start=round(s["start"] - 5.0, 3)) for s in pl5["shots"] if s["start"] >= 5.0]),
              open(os.path.join(p5, "plan.json"), "w", encoding="utf-8"))
    reg5 = json.load(open(os.path.join(d5, "sources.json"), encoding="utf-8"))
    json.dump({k: v for k, v in reg5.items() if int(k) >= 4}, open(os.path.join(p5, "sources.json"), "w", encoding="utf-8"))
    w5 = json.load(open(os.path.join(d5, "words.json"), encoding="utf-8"))
    json.dump(dict(w5, duration=w5["duration"] - 5.0, words=[dict(x, s=round(x["s"] - 5.0, 2), e=round(x["e"] - 5.0, 2))
                                                             for x in w5["words"] if x["s"] >= 5.0]),
              open(os.path.join(p5, "words.json"), "w", encoding="utf-8"))
    PAGE5P, _ = build("_wcst5_p2")
    C5, C5P, TILES = page_cards(PAGE5), page_cards(PAGE5P), {}
    eb0 = getattr(WC, "end_box", None)

    def eb_rec(path, focus=None, zoom=None, *a, **k):              # the line check's 3rd tile: zoomed in (a window under 97 % of
        b = eb0(path, focus, zoom, *a, **k)                         # the capture's width: a zoom >= 1.05) or the whole card
        with Image.open(path) as im_:
            TILES[os.path.basename(path)] = b is not None and (b[2] - b[0]) < 0.97 * im_.size[0]
        return b
    sc0, red0 = RV._scorer, RV._red
    RV._scorer = lambda root: (lambda s, e, f: None)
    RV._red = lambda plan, slug: 0.0
    if eb0:
        WC.end_box = eb_rec
    try:
        with contextlib.redirect_stdout(io.StringIO()):
            RV.lines("_wcst5", prefix="wc5", order={})
    finally:
        RV._scorer, RV._red = sc0, red0
        if eb0:
            WC.end_box = eb0
    z5 = {s_: "z" in C5.get(s_, {}) for s_ in (2, 4, 6)}
    z5p = {s_: "z" in C5P.get(s_, {}) for s_ in (4, 6)}
    t5 = {s_: TILES.get(f"shot_{s_}.png") for s_ in (2, 4, 6)}
    print(f"        the whole page zooms {z5}, the part opening on shot 4 {z5p}, the line check's tile {t5}", flush=True)
    ok(z5 == t5 and all(z5p[s_] == t5[s_] for s_ in z5p),
       "R5: a style's 1 s dissolves - a 1.0 s web shot's clip is 2 s long - and a render part opening on a 1.5 s web shot (no lead-in "
       "there): the page and the line check's 3rd tile agree on every card (8b8b489: the page zoomed shot 2, its tile showed the whole "
       "page; the part did not zoom shot 4, its tile showed a zoomed window - the tile took a 0.42 s lead the page did not)")
    ok_try(lambda: z5 == {2: False, 4: False, 6: True} and z5p == {4: False, 6: True}
           and [WC.zooms(sp_) for sp_ in (1.0, 1.5, 1.69, 1.7, 1.8)] == [False, False, False, True, True]
           and WC.spans(p5, [], 0) == WC.spans(d5, json.load(open(os.path.join(d5, "plan.json"), encoding="utf-8"))["shots"], 13.4),
           "R5: ... decided on the card's span - its cut to the next, on the WHOLE video's clock (a part reads its main project's): "
           "zooms(span) = zoom_len(span) >= 0.5 s (from 1.7 s) - 1.0 and 1.5 s shots never zoom, a 1.8 s one does, in a part too")

    # ============================================================== R6: TEAM REVIEW shows a website card's end of zoom
    print("R6. TEAM REVIEW: a website card is dealt with the end of its zoom on its sheet; a refused one's zoom turned off")
    d6 = make_project("_wcst6", [{"size": (1600, 900), "start": 0.0}, {"size": (1600, 900), "start": 6.0},
                                 {"size": (1600, 900), "start": 12.0}, {"cap": "wiki", "start": 18.0},
                                 {"cap": "wiki", "layout": "full", "start": 24.0}, {"size": (1600, 900), "start": 30.0}], 36.0)
    rv6 = os.path.join(d6, "review")

    class Red:                                         # (a picture check that calls every row a likely miss - a page of text
        def __call__(self, s, e, f):                   #  would be one: a website card shows no score)
            return 0.01

        def need(self, *a):
            return False
    sc0, red0 = RV._scorer, RV._red
    RV._scorer = lambda root: Red()
    RV._red = lambda plan, slug: 0.2
    from studio import headless as HL
    rm0 = HL.run_many
    try:
        with contextlib.redirect_stdout(io.StringIO()):
            made6 = RV.split("_wcst6", quiet=True)
        inb = {n: json.load(open(os.path.join(rv6, n + ".json"), encoding="utf-8")) for n, _ in made6}
        b4 = next((n for n, rows in inb.items() if "4" in rows), None)
        pr4 = open(os.path.join(rv6, b4 + ".prompt.md"), encoding="utf-8").read() if b4 else ""
        print(f"        batches {({n: sorted(map(int, r)) for n, r in inb.items()})}, shot 4 in {b4}", flush=True)
        ok(b4 is not None and not any("5" in rows for rows in inb.values()) and "Shots 4 are WEBSITE CARDS" in pr4
           and "END of its zoom" in pr4 and inb[b4]["4"]["score"] is None
           and all(r["score"] is not None for n, rows in inb.items() for i, r in rows.items() if i != "4"),
           "R6: review split (TEAM REVIEW: the make-video skill's line check, the page's `review agents`, the assembly line) deals the "
           "website card into a batch whose prompt names it a WEBSITE CARD, judged on the END of its zoom only, with no picture-check "
           "score (a page of text is no likely miss); the web page drawn full-frame stays out (8b8b489: every planned website "
           "screenshot was left out - the end-of-zoom tile was on no sheet the agents read)")
        ok(re.search(r"a word or a line of text cut at its left, right, top or\s+bottom edge", pr4) is not None,
           "R6: ... its rule names every edge, the bottom one too - a line cut across it is a cut like the others since R7 (e937555: "
           "'left, right or top' - its reviewer passed a card ending on a line cut across its bottom edge)")

        def tile_ok():
            rows = [int(i) for i in inb[b4]]           # (the sheet's rows = its batch json's order: likely misses first, the card
            #                                            last - 2026-11-28: ONE batch of the 5 shots, no longer the ids' order)
            sh = Image.open(os.path.join(rv6, f"{b4}_1.jpg")).convert("RGB")
            y = rows.index(4) * (169 + 6)
            t3 = np.asarray(sh.crop((600, y, 900, y + 169))).astype(np.int16)
            p4 = os.path.join(d6, "media", "shot_4.png")
            end = np.asarray(Image.open(p4).convert("RGB").crop(WC.end_box(p4, None, None, 6.0)).resize((300, 169))).astype(np.int16)
            whole_ = np.asarray(Image.open(p4).convert("RGB").resize((300, 169))).astype(np.int16)
            d_end, d_whole = float(np.abs(t3 - end).mean()), float(np.abs(t3 - whole_).mean())
            print(f"        shot 4's 3rd tile vs the end of its zoom {d_end:.1f}, vs the whole page {d_whole:.1f}", flush=True)
            return d_end < 10 and d_whole > d_end + 5
        ok_try(tile_ok, "R6: ... its row's 3rd tile on that batch's sheet is what the card shows at the end of its zoom")
        for n, rows in inb.items():                    # the agents: every row ok, the website card refused (a word cut at its edge)
            json.dump([{"id": int(i), "ok": i != "4", "severity": "" if i != "4" else "hard",
                        "problem": "" if i != "4" else "card zoom: a word cut at the left edge", "queries": []} for i in rows],
                      open(os.path.join(rv6, n + ".result.json"), "w", encoding="utf-8"))
        buf6 = io.StringIO()
        with contextlib.redirect_stdout(buf6):
            bad6 = RV.merge("_wcst6")
        sh6 = {s_["id"]: s_ for s_ in json.load(open(os.path.join(d6, "plan.json"), encoding="utf-8"))["shots"]}
        ms6 = json.load(open(os.path.join(rv6, "misses.json"), encoding="utf-8"))
        print(f"        merge: {[l for l in buf6.getvalue().splitlines() if 'website card' in l]} misses {[m['id'] for m in ms6]}", flush=True)
        ok(sh6[4].get("zoom") == 1.0 and not any(m["id"] == 4 for m in ms6 + list(bad6 or []))
           and "website card(s) 4" in buf6.getvalue() and all("zoom" not in sh6[i] for i in (1, 2, 3, 6))
           and WC.card_zoom(os.path.join(d6, "media", "shot_4.png"), None, 1.0)["z"] == 1.0,
           "R6: merge: the website card its agent refused gets \"zoom\": 1.0 (the whole page, nothing cut) and says so - no misses.json "
           "row (a redo would bring the same page back, `review hardmiss` would replace the page itself); the other shots untouched")
        json.dump(dict(json.load(open(os.path.join(d6, "plan.json"), encoding="utf-8")),
                       shots=[dict(s_, zoom=None) if s_["id"] == 4 else s_ for s_ in sh6.values()]),
                  open(os.path.join(d6, "plan.json"), "w", encoding="utf-8"))
        seen6 = []

        def fake_run_many(jobs, parallel=None, log=print):  # the page's headless agents: shot 4 refused again
            out = {}
            for j in jobs:
                ids = [int(x) for x in re.search(r"ids ([\d,]+)\)", j["prompt"]).group(1).split(",")]
                seen6.append((ids, "Shots 4 are WEBSITE CARDS" in j["prompt"]))
                out[j["name"]] = json.dumps([{"id": i, "ok": i != 4, "severity": "hard" if i == 4 else "",
                                              "problem": "card zoom: a word cut" if i == 4 else ""} for i in ids])
            return out
        HL.run_many = fake_run_many
        buf6 = io.StringIO()
        with contextlib.redirect_stdout(buf6):
            res6 = RV.agents("_wcst6")
        sh6 = {s_["id"]: s_ for s_ in json.load(open(os.path.join(d6, "plan.json"), encoding="utf-8"))["shots"]}
        print(f"        review agents: {seen6} -> QCRESULT {res6}", flush=True)
        ok(any(4 in ids and named for ids, named in seen6) and res6 is not None and "4" not in res6 and sh6[4].get("zoom") == 1.0,
           "R6: the page's `review agents`: its headless agent gets the card with the website-card rule; refused, its zoom is turned "
           "off - never a QCRESULT row (the page's only fix there is a fetch of the same page)")
    finally:
        RV._scorer, RV._red = sc0, red0
        HL.run_many = rm0
finally:
    os.chdir(HERE)
    if old_sfx is not None:
        os.environ["YTA_NO_AUTO_SFX"] = old_sfx
    if not KEEP:
        for _ in range(5):                             # (Windows: a file a scanner still holds - try again)
            shutil.rmtree(TMP, ignore_errors=True)
            if not os.path.exists(TMP):
                break
            time.sleep(0.5)
    else:
        print(f"kept: {TMP}")

print(f"\n{'ALL OK' if not BAD else 'FAILED: ' + str(len(BAD)) + ' of'} ({N[0]} checks)")
if BAD:
    print("failed:\n  - " + "\n  - ".join(BAD))
sys.exit(1 if BAD else 0)
