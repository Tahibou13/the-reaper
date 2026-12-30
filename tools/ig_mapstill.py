"""Map stills for the Instagram style "Relief Map Explainer" (ig_map_explain): a 9:16 crop of NASA Blue Marble (public domain,
library/maps/bluemarble_bathy_21600.jpg) with countries from library/maps/geo/countries50m.geojson filled in flat semi-opaque colours +
thin white outlines, every other border faint - one still per beat, used as a shot (still_zoom gives the slow camera).

  python tools/ig_mapstill.py <out.png> --center LON LAT --width DEG [--fill "France=#2E6BE0" "Germany=#E0A21E" ...]
                              [--route="LON,LAT;LON,LAT;..."] [--px 1080x1920] [--alpha 0.55] [--dashed]
  --route draws a solid yellow line (dashed white with --dashed) through the points (the shorts "drawline" device animates one instead).
Prints the pixel x / y of every --route point and the centre of every filled country (for maplabel / slam device positions).
"""
import argparse, json, os, sys

from PIL import Image, ImageDraw, ImageFilter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BM = os.path.join(ROOT, "library", "maps", "bluemarble_bathy_21600.jpg")
GEO = os.path.join(ROOT, "library", "maps", "geo", "countries50m.geojson")
Image.MAX_IMAGE_PIXELS = None


def _polys(geom):
    if geom["type"] == "Polygon":
        return [geom["coordinates"]]
    if geom["type"] == "MultiPolygon":
        return geom["coordinates"]
    return []


def _outline(dl, coords, ring, col, w):
    """the ring's outline segment by segment, skipping the antimeridian seam (lon +-180) and wrap jumps"""
    n = len(ring)
    for i in range(n):
        j = (i + 1) % n
        (lo1, _), (lo2, _) = coords[i][:2], coords[j][:2]
        if abs(lo1) > 179.9 and abs(lo2) > 179.9 or abs(lo1 - lo2) > 180 or abs(ring[i][0] - ring[j][0]) > 2000:
            continue
        dl.line([ring[i], ring[j]], fill=col, width=w)


def make(out, cx, cy, wdeg, fills=None, route=None, px=(1080, 1920), alpha=0.55, dashed=False):
    W, H = px
    hdeg = wdeg * H / W
    x0, y0 = cx - wdeg / 2, cy + hdeg / 2                       # top-left lon / lat
    src = Image.open(BM)
    SW, SH = src.size
    need = W / (wdeg / 360 * SW)                                # output px per source px
    scale = 1
    for s in (8, 4, 2):
        if need * s <= 1.0:
            scale = s; break
    if scale > 1:
        src.draft("RGB", (SW // scale, SH // scale))
    SW2, SH2 = src.size
    l = (x0 + 180) / 360 * SW2; t = (90 - y0) / 180 * SH2
    r = (x0 + wdeg + 180) / 360 * SW2; b = (90 - (y0 - hdeg)) / 180 * SH2
    if l < 0:                                                   # the view crosses the antimeridian: wrap the picture
        a_ = src.crop((int(SW2 + l), int(t), SW2, int(b))); b_ = src.crop((0, int(t), int(r), int(b)))
        crop = Image.new("RGB", (a_.width + b_.width, a_.height)); crop.paste(a_, (0, 0)); crop.paste(b_, (a_.width, 0))
    elif r > SW2:
        a_ = src.crop((int(l), int(t), SW2, int(b))); b_ = src.crop((0, int(t), int(r - SW2), int(b)))
        crop = Image.new("RGB", (a_.width + b_.width, a_.height)); crop.paste(a_, (0, 0)); crop.paste(b_, (a_.width, 0))
    else:
        crop = src.crop((int(l), int(t), int(r), int(b)))
    img = crop.resize((W, H), Image.LANCZOS).convert("RGB")

    def P(lon, lat):
        if x0 < -180 and lon > 0:
            lon -= 360
        elif x0 + wdeg > 180 and lon < 0:
            lon += 360
        return ((lon - x0) / wdeg * W, (y0 - lat) / hdeg * H)

    feats = json.load(open(GEO, encoding="utf-8"))["features"]
    fills = fills or {}
    over = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(over)
    lines = Image.new("RGBA", (W, H), (0, 0, 0, 0)); dl = ImageDraw.Draw(lines)
    centres = {}
    for f in feats:
        name = f["properties"].get("ADMIN") or f["properties"].get("NAME")
        col = fills.get(name)
        pts_all = []
        for poly in _polys(f["geometry"]):
            ring = [P(*c[:2]) for c in poly[0]]
            if max(x for x, _ in ring) < -50 or min(x for x, _ in ring) > W + 50 or max(y for _, y in ring) < -50 or min(y for _, y in ring) > H + 50:
                continue
            if col:
                c = col.lstrip("#"); rgb = tuple(int(c[i:i + 2], 16) for i in (0, 2, 4))
                d.polygon(ring, fill=rgb + (int(255 * alpha),))
                _outline(dl, poly[0], ring, (255, 255, 255, 235), 3)
                pts_all += ring
            else:
                _outline(dl, poly[0], ring, (255, 255, 255, 70), 1)
        if col and pts_all:
            big = max(_polys(f["geometry"]), key=lambda p: len(p[0]))
            ring = [P(*c[:2]) for c in big[0]]
            centres[name] = (int(sum(x for x, _ in ring) / len(ring)), int(sum(y for _, y in ring) / len(ring)))
    img = Image.alpha_composite(img.convert("RGBA"), over)
    sh = lines.filter(ImageFilter.GaussianBlur(2))
    img = Image.alpha_composite(img, sh); img = Image.alpha_composite(img, lines)
    rp = []
    if route:
        rp = [P(lo, la) for lo, la in route]
        rl = Image.new("RGBA", (W, H), (0, 0, 0, 0)); dr = ImageDraw.Draw(rl)
        if dashed:
            for (ax, ay), (bx, by) in zip(rp, rp[1:]):
                n = int(((bx - ax) ** 2 + (by - ay) ** 2) ** .5 / 26) + 1
                for i in range(0, n, 2):
                    dr.line([(ax + (bx - ax) * i / n, ay + (by - ay) * i / n), (ax + (bx - ax) * (i + 1) / n, ay + (by - ay) * (i + 1) / n)],
                            fill=(255, 255, 255, 240), width=7)
        else:
            dr.line(rp, fill=(245, 240, 0, 255), width=12, joint="curve")
        img = Image.alpha_composite(img, rl)
    img.convert("RGB").save(out)
    return {"route": [(int(x), int(y)) for x, y in rp], "centres": centres}


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("out"); ap.add_argument("--center", nargs=2, type=float, required=True); ap.add_argument("--width", type=float, required=True)
    ap.add_argument("--fill", nargs="*", default=[]); ap.add_argument("--route", default="")
    ap.add_argument("--px", default="1080x1920"); ap.add_argument("--alpha", type=float, default=0.55); ap.add_argument("--dashed", action="store_true")
    a = ap.parse_args(argv)
    fills = dict(x.split("=", 1) for x in a.fill)
    route = [tuple(map(float, x.split(","))) for x in a.route.split(";") if x.strip()]
    W, H = map(int, a.px.lower().split("x"))
    info = make(a.out, a.center[0], a.center[1], a.width, fills, route, (W, H), a.alpha, a.dashed)
    print(a.out, json.dumps(info))


if __name__ == "__main__":
    main()
