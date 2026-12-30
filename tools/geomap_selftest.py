"""geomap (RI3 SC3): places by NAME for the Reaper's place scenes, the place frame, the cache looked up without decoding, the
picture's draft decode - offline, no network, no real map decode (a small synthetic world picture in a temp folder).

    .venv\\Scripts\\python.exe tools\\geomap_selftest.py      -> "ALL OK (N checks)" or the failed checks

1. the cache signature of an existing map is unchanged (scale 1); a draft scale is its own name
2. countries by name and spoken form, never by an ISO code ('in', 'it', 'us' are words); regions by name, never a postal code; a
   region only inside one of the scene's countries; every kept region's label point inside its own country
3. the place frame: the main land (never Alaska / French Guiana), 30-90 degrees, a giant country on its label point, two countries
   too far apart refused
4. cached() never decodes; the draft decode halves the picture and puts Pillow's bomb cap back; an RGB picture is used as decoded
   (the same pixels as the old .convert copy); render writes no half file
"""
import os as _yo, sys as _ys; _ys.path.insert(0, _yo.path.dirname(_yo.path.dirname(_yo.path.abspath(__file__))))  # licence: also when run by path
from yta_license import require as _yta_require; _yta_require()
import hashlib, json, os, shutil, sys, tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
os.chdir(ROOT)
sys.dont_write_bytecode = True
from studio import geomap as G   # noqa: E402

N, FAILED = [0], []


def ok(cond, what):
    N[0] += 1
    print(("  ok   " if cond else "  FAIL ") + what)
    if not cond:
        FAILED.append(what)


def raises(fn, exc):
    try:
        fn()
    except exc:
        return True
    except Exception:                                    # noqa: BLE001
        return False
    return False


# ---- 1. the cache signature
old = lambda *a: hashlib.md5(json.dumps(["aug", *a], sort_keys=True).encode()).hexdigest()[:10]   # noqa: E731
cases = [(["Australia"], (134, -27), 48, "native", 0.30, 1920, 1080, None),
         (["Ukraine", "Russia"], [36.0, 49.5], 22.5, "red", 0.35, 1920, 1080, [["Poland", "gold", 0.5]]),
         (["United States of America"], (-97.0, 38.0), 70, "blue", 0.3, 1280, 720, None)]
ok(all(G._sig(*c) == old(*c) for c in cases), "1. an existing map keeps its cache name (scale 1 = the old signature)")
ok(G._sig(*cases[0], scale=2) == old(*cases[0]) + "s2" and G._sig(*cases[0], scale=2) != G._sig(*cases[0]),
   "   a draft scale is its own picture ('<sig>s2')")

# ---- 2. names
got = {x: G.resolve_country(x) for x in ("usa", "U.S.", "America", "United States", "the United Kingdom", "Britain", "England",
                                        "Bahamas", "The Bahamas", "Turkiye", "Burma", "Serbia", "Côte d'Ivoire")}
ok(got["usa"] == got["U.S."] == got["America"] == got["United States"] == "United States of America"
   and got["the United Kingdom"] == got["Britain"] == got["England"] == "United Kingdom" and got["Bahamas"] == got["The Bahamas"]
   == "The Bahamas" and got["Turkiye"] == "Turkey" and got["Burma"] == "Myanmar" and got["Serbia"] == "Republic of Serbia"
   and got["Côte d'Ivoire"] == "Ivory Coast", f"2. a country by its name or spoken form ({got})")
ok(all(raises(lambda x=x: G.resolve_country(x), KeyError) for x in ("us", "in", "it", "be", "GB", "Atlantis", "")),
   "   never an ISO code ('us', 'in', 'it', 'be', 'GB' are no country here), never an unknown name")
bad_alias = [a for a, t in G.ALIASES.items() if G._names().get(G._key(a), (None,))[0] != t]
ok(not bad_alias, f"   every spoken form names a country of the map ({bad_alias})")
tx = G.resolve_pin("Texas", ["United States of America"])
ok(tx and tx["name"] == "Texas" and abs(tx["lon"] + 98.76) < 0.1 and abs(tx["lat"] - 31.13) < 0.1 and tx["country"] == "USA",
   f"   a region by name inside a scene country: its label point ({tx})")
ok(G.resolve_pin("Texas", ["The Bahamas"]) is None and G.resolve_pin("Georgia", ["Georgia"]) is None
   and (G.resolve_pin("Georgia", ["usa"]) or {}).get("country") == "USA",
   "   never a region of another country (Texas with only the Bahamas; Georgia the state only with the USA)")
ok(G.resolve_pin("OR", ["usa"]) is None and G.resolve_pin("IN", ["usa", "India"]) is None and G.resolve_pin("ME", ["usa"]) is None
   and (G.resolve_pin("Oregon", ["usa"]) or {}).get("name") == "Oregon",
   "   never by a postal code (OR / IN / ME are words a narrator says) - by its name only")
kept = sorted({r[0] for v in G._adm1().values() for r in v})
by_a3 = {}
for r in G._names().values():
    by_a3.setdefault(r[1], r[0])
outside = [r[0] for v in G._adm1().values() for r in v
           if not G._in_rings(r[2], r[3], list(G._rings(G.country_geom(by_a3[r[1]]))))]
ok(len(kept) >= 280 and not outside, f"   {len(kept)} regions kept, each label point inside its own country ({outside[:3]})")

# (its review) accents folded, ambiguous names never guessed, a region by its own name first, then the smaller one
ok(G.resolve_country("Curacao") == G.resolve_country("Curaçao") and (G.resolve_pin("Sao Paulo", ["Brazil"]) or {}).get("name")
   == (G.resolve_pin("São Paulo", ["Brazil"]) or {}).get("name") and G.resolve_pin("Sao Paulo", ["Brazil"]) is not None,
   "   accents folded: Curacao = Curaçao, Sao Paulo = São Paulo")
ok([G.resolve_country(x) for x in ("macau", "Cape Verde", "Bosnia", "Viet Nam", "Eire")]
   == ["Macao S.A.R", "Cabo Verde", "Bosnia and Herzegovina", "Vietnam", "Ireland"], "   more spoken forms (Macau, Cape Verde ...)")
ok(all(raises(lambda x=x: G.resolve_country(x), KeyError) for x in ("Congo", "the Congo", "Korea"))
   and G.resolve_country("South Korea") == "South Korea" and G.resolve_country("Democratic Republic of the Congo")
   == "Democratic Republic of the Congo" and G.resolve_country("Republic of the Congo") == "Republic of the Congo",
   "   'Congo' / 'Korea' name two countries: never a guess (the full names resolve)")
wa, mo = G.resolve_pin("Washington", ["usa"]), G.resolve_pin("Moscow", ["Russia"])
ok(wa and wa["name"] == "Washington" and wa["lon"] < -115 and mo and mo["name"] == "Moskva",
   f"   a region by its own name first (Washington the state, never DC), else the smaller one (Moscow the city) ({wa}, {mo})")

# ---- 3. the place frame
v_us = G.place_view(["United States of America"])
v_ru = G.place_view(["Russia"])
v_fr = G.place_view(["France"])
v_mt = G.place_view(["Malta"])
v_bs = G.place_view(["The Bahamas"])
v_ub = G.place_view(["United States of America", "The Bahamas"])
ok(-110 < v_us[0][0] < -85 and 30 < v_us[0][1] < 45 and 30 <= v_us[1] <= 90,
   f"3. the USA framed on its main land - never Alaska / Hawaii ({v_us})")
ok(v_ru[1] == 90 and abs(v_ru[0][0] - 44.69) < 0.1, f"   Russia (too wide) framed on its own label point, 90 degrees ({v_ru})")
ok(-5 < v_fr[0][0] < 10 and 40 < v_fr[0][1] < 53 and 30 <= v_fr[1] <= 45, f"   France on its main land - never French Guiana ({v_fr})")
ok(v_mt[1] == 30 and abs(v_mt[0][0] - 14.4) < 1 and v_bs[1] == 30, f"   a tiny country sits in its region: 30 degrees ({v_mt}, {v_bs})")
ok(30 <= v_ub[1] <= 90 and -100 < v_ub[0][0] < -75, f"   the USA and the Bahamas share one frame ({v_ub})")
ok(raises(lambda: G.place_view(["United States of America", "Japan"]), ValueError) and raises(lambda: G.place_view([]), ValueError),
   "   two countries too far apart (the USA and Japan) or none: refused")
pairs = {p: G.place_view([G.resolve_country(x) for x in p]) for p in (("usa", "Mexico"), ("Russia", "Ukraine"), ("usa", "Canada"),
                                                                     ("Chile", "Argentina"), ("China", "India"))}
ok(all(30 <= v[1] <= 150 for v in pairs.values()) and all(G.in_view(float(G._names()[G._key(G.resolve_country(c))][2]),
                                                                    float(G._names()[G._key(G.resolve_country(c))][3]), v[0], v[1])
                                                          for p, v in pairs.items() for c in p),
   f"   neighbours share one frame, each one's label point inside it ({ {' + '.join(p): v[1] for p, v in pairs.items()} })")
us = G.place_view(["United States of America"])
ru = G.place_view(["Russia"])
pin = lambda n, c: G.resolve_pin(n, [c])                           # noqa: E731
ok(G.in_view(pin("Texas", "usa")["lon"], pin("Texas", "usa")["lat"], *us) and not G.in_view(pin("Alaska", "usa")["lon"],
   pin("Alaska", "usa")["lat"], *us) and not G.in_view(pin("Hawaii", "usa")["lon"], pin("Hawaii", "usa")["lat"], *us)
   and (pin("Kamchatka", "Russia") is None or not G.in_view(pin("Kamchatka", "Russia")["lon"], pin("Kamchatka", "Russia")["lat"], *ru)),
   "   in_view: Texas inside the USA's frame; Alaska, Hawaii, Kamchatka (Russia's) off it")
a1, a2 = G.place_args(["The Bahamas", "usa"]), G.place_args(["United States", "Bahamas"])
ok(a1 == a2 and a1["names"] == ["The Bahamas", "United States of America"] and a1["key"] == "place",
   f"   one map for any order or spelling of the same countries ({a1['names']}, {a1['span']})")

# ---- 4. the cache and the picture (a synthetic world in a temp folder)
TMP = tempfile.mkdtemp(prefix="geomap_")
MAPS0, CACHE0, SRC0 = G.MAPS, G.CACHE, dict(G._SRC)
try:
    G._geo()
    G._names()
    G._adm1()                                            # (loaded from the real files first)
    from PIL import Image
    W0, H0 = 720, 360
    world = Image.new("RGB", (W0, H0))
    world.putdata([((x * 255) // W0, (y * 255) // H0, ((x + y) * 7) % 255) for y in range(H0) for x in range(W0)])
    world.save(os.path.join(TMP, "bluemarble_5400.jpg"), quality=95)
    G.MAPS, G.CACHE = TMP, os.path.join(TMP, "cache")
    G._SRC.clear()
    called = []
    real_src = G._src
    G._src = lambda *a, **k: called.append(1) or (_ for _ in ()).throw(AssertionError("decoded"))
    ok(G.cached(["usa"]) is None and not called, "4. cached() on an empty cache: None, and the picture is never decoded")
    G._src = real_src
    keep = Image.MAX_IMAGE_PIXELS
    s1 = G._src(1)
    s2 = G._src(2)
    ref = Image.open(os.path.join(TMP, "bluemarble_5400.jpg")).convert("RGB")
    ok(s1.size == (W0, H0) and s1.mode == "RGB" and s1.tobytes() == ref.tobytes() and s2.size == (W0 // 2, H0 // 2)
       and Image.MAX_IMAGE_PIXELS == keep,
       f"   full size = the old .convert('RGB') pixels, a draft scale halves it, Pillow's bomb cap put back ({s1.size}, {s2.size})")
    a = G.place_args(["Malta"])
    r1 = G.render(a["key"], a["names"], a["center"], a["span"], a["tint"], a["dim"], 640, 360, a["others"], scale=1)
    ok(all(os.path.isfile(p) for p in r1.values()) and not [f for f in os.listdir(G.CACHE) if f.endswith(".tmp")]
       and Image.open(r1["base"]).size == (640, 360) and Image.open(r1["lit"]).mode == "RGBA",
       "   render writes the base / lit / meta whole (no temporary file left)")
    pa = G.place_args(["Malta"])
    G.render(pa["key"], pa["names"], pa["center"], pa["span"], pa["tint"], pa["dim"], pa["w"], pa["h"], pa["others"], scale=2)
    pf = G.place_args(["Fiji", "Tonga"])
    rf = G.render(pf["key"], pf["names"], pf["center"], pf["span"], pf["tint"], pf["dim"], pf["w"], pf["h"], pf["others"])
    mf = json.load(open(rf["meta"]))
    fx, fy = G.xy(mf, 178.0 + round((mf["lon_c"] - 178.0) / 360.0) * 360.0, -17.8)
    lit_f = Image.open(rf["lit"])
    a_f = max(lit_f.getpixel((min(max(fx + dx, 0), pf["w"] - 1), min(max(fy + dy, 0), pf["h"] - 1)))[3]
              for dx in range(-20, 21, 4) for dy in range(-20, 21, 4))
    ok(a_f > 0, f"   a frame across the date line lights its land (Fiji in a Fiji + Tonga frame: alpha {a_f} at its pixels)")
    r3 = G.render("zz", ["Malta"], [14.4, 35.9], 30, "native", 0.3, 320, 180, None, scale=3)
    ok(os.path.basename(r3["base"]) == f"zz_{G._sig(['Malta'], [14.4, 35.9], 30, 'native', 0.3, 320, 180, None)}_base.jpg",
       "   render's scale is checked once: an unknown scale (3) renders and is named as the full size")
    c2 = G.cached(["Malta"])
    ok(c2 is not None and c2["scale"] == 2 and all(os.path.isfile(c2[k]) for k in ("base", "lit", "meta")),
       f"   a map rendered at a draft scale is found by cached() ({c2 and c2['scale']})")
finally:
    G.MAPS, G.CACHE = MAPS0, CACHE0
    G._SRC.clear()
    G._SRC.update(SRC0)
    shutil.rmtree(TMP, ignore_errors=True)

print(f"ALL OK ({N[0]} checks)" if not FAILED else f"FAILED: {len(FAILED)} of {N[0]} ({N[0]} checks)")
sys.exit(1 if FAILED else 0)
