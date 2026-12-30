"""Download open-licensed (SIL OFL / Apache) fonts from Google Fonts into library/fonts as .ttf.
python tools/get_fonts.py            (skips files already there; licences listed in library/fonts/LICENSES.md)"""
import os as _yo, sys as _ys; _ys.path.insert(0, _yo.path.dirname(_yo.path.dirname(_yo.path.abspath(__file__))))  # licence: also when run by path
from yta_license import require as _yta_require; _yta_require()
import os, re, sys
import truststore; truststore.inject_into_ssl()
import requests

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "library", "fonts")

# family -> weights (ital,wght pairs). Grouped by the look they cover.
FAMILIES = {
    # elegant scripts (stand-ins for "Tempting"-style signature scripts)
    "Great Vibes": "400", "Allura": "400", "Parisienne": "400", "Alex Brush": "400", "Mrs Saint Delafield": "400", "Corinthia": "400,700",
    # high-contrast display serifs (stand-ins for "Salosendo")
    "Bodoni Moda": "400,600,800;ital400,ital600", "Gloock": "400", "Italiana": "400", "Playfair Display": "400,700,900;ital400,ital700",
    "Cormorant": "400,600,700;ital400,ital600", "Rozha One": "400", "Abril Fatface": "400", "Prata": "400",
    # classic Garamond / book serifs (stand-ins for "Apple Garamond")
    "EB Garamond": "400,500,700;ital400,ital500", "Cormorant Garamond": "500,700;ital500", "Libre Caslon Display": "400",
    "Fraunces": "400,700,900;ital400,ital700", "Newsreader": "400,600;ital400",
    # modern sans / UI (glass UI cards, captions)
    "Inter Tight": "400,600,800;ital600,ital800", "Plus Jakarta Sans": "400,600,800", "Manrope": "400,600,800", "Sora": "400,600,800",
    "Urbanist": "400,700,900;ital800", "Figtree": "400,600,800,900", "Bricolage Grotesque": "400,700,800", "Lexend": "400,600,800",
    "Onest": "400,600,800",
    # heavy / wide display (punch words, numbers)
    "Archivo": "400,800,900;ital800,ital900", "Unbounded": "400,700,900", "Syne": "600,800", "Big Shoulders Display": "700,900",
    "Anybody": "400,800,900", "Familjen Grotesk": "500,700",
    # tech / game / futuristic
    "Chakra Petch": "500,700", "Tektur": "500,800", "Orbitron": "600,900", "Rajdhani": "600,700", "Space Mono": "400,700",
    # handwriting / notes
    "Caveat": "500,700", "Kalam": "400,700", "Permanent Marker": "400", "Nanum Pen Script": "400",
    # news / editorial
    "Merriweather": "400,900;ital400", "Source Serif 4": "400,700;ital400", "Roboto Condensed": "400,700,900",
}


def axis(spec):
    ws, it = [], []
    for p in spec.split(";"):
        for w in p.split(","):
            (it if w.startswith("ital") else ws).append(w.replace("ital", ""))
    pairs = [f"0,{w}" for w in ws] + [f"1,{w}" for w in it]
    return "ital,wght@" + ";".join(sorted(set(pairs), key=lambda s: (s[0], int(s.split(",")[1]))))


def main():
    os.makedirs(OUT, exist_ok=True)
    ua = {"User-Agent": "Wget/1.21"}   # a plain client -> Google serves .ttf
    got = 0
    for fam, spec in FAMILIES.items():
        url = f"https://fonts.googleapis.com/css2?family={fam.replace(' ', '+')}:{axis(spec)}&display=swap"
        r = requests.get(url, headers=ua, timeout=30)
        if r.status_code != 200:
            print("  !", fam, r.status_code); continue
        for block in re.findall(r"@font-face\s*{[^}]+}", r.text):
            style = re.search(r"font-style:\s*(\w+)", block).group(1)
            weight = re.search(r"font-weight:\s*(\d+)", block).group(1)
            src = re.search(r"url\((https://[^)]+)\)", block)
            if not src:
                continue
            name = f"{fam.replace(' ', '')}-{weight}{'i' if style == 'italic' else ''}.ttf"
            dst = os.path.join(OUT, name)
            if os.path.exists(dst):
                continue
            data = requests.get(src.group(1), timeout=60).content
            if data[:4] not in (b"\x00\x01\x00\x00", b"OTTO", b"true"):
                print("  ! not a font:", name); continue
            open(dst, "wb").write(data); got += 1
        print("  ok", fam)
    lic = os.path.join(OUT, "LICENSES.md")
    txt = open(lic, encoding="utf-8").read() if os.path.exists(lic) else "# Font licences\n"
    add = [f"- {f}: Google Fonts, SIL Open Font License 1.1 (free for commercial use, embedding and redistribution)" for f in FAMILIES if f not in txt]
    if add and "--write-licences" in sys.argv:              # (owner: the shipped file; on a member's PC a line written here was
        open(lic, "a", encoding="utf-8").write("\n" + "\n".join(add) + "\n")   # their "own edit" - it froze an update for days)
    elif add:
        print("licence lines missing from library/fonts/LICENSES.md (the owner adds them with --write-licences):\n  " + "\n  ".join(add))
    print(f"{got} new font files")


if __name__ == "__main__":
    main()
