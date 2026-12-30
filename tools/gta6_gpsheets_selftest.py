"""GAMEPLAY DESCRIBED FROM SHEETS (studio/gta6.py gameplay_sheets / gameplay_merge, the GTA 6 gameplay section step 5, 2026-11-11):
the member's whole recording in sheets (a frame every 2 s) + one prompt per ~4-min part listing its moments by id -> the agents'
rows -> tags.json in the official pack's layout (d + on-screen text, tags, place, who, text, HUD, action, violence) -> `shots` /
`place` find the moment by the place / the character / the text on screen. SigLIP's first pass stays for the moments not described.
    .venv\\Scripts\\python.exe tools\\gta6_gpsheets_selftest.py      -> "ALL OK (N checks)" or the failed checks (exit 1)
Temp folders only, a test clip made with the local ffmpeg, no network, no agent (their rows are written here)."""
import contextlib, io, json, os, shutil, socket, subprocess, sys, tempfile
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from studio import gta6 as G

NET = []


def _no_net(self, addr, _real=socket.socket.connect):
    host = addr[0] if isinstance(addr, tuple) else addr
    if host not in ("127.0.0.1", "::1", "localhost", "", None):
        NET.append(str(host)); raise OSError(f"gta6_gpsheets_selftest: no network ({host})")
    return _real(self, addr)


socket.socket.connect = _no_net
N, BAD = [0], []


def ok(cond, what):
    N[0] += 1
    if not cond:
        BAD.append(what); print("FAIL", what)


def quiet(fn, *a, **k):
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        r = fn(*a, **k)
    return r, buf.getvalue()


TMP = tempfile.mkdtemp(prefix="g6gps_")
keep = (G.ROOT, G.GP_D)
try:
    G.ROOT, G.GP_D = TMP, os.path.join(TMP, "library", "gta6", "gameplay")
    ok(G.MOMENTS_MAX >= 2400, "a recording is tagged in up to 2400 moments (~4 h), no longer a silent 600")
    clip = os.path.join(TMP, "rec.mp4")
    r = subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "testsrc2=s=160x90:r=5:d=300", "-c:v", "libx264", "-pix_fmt",
                        "yuv420p", clip], capture_output=True)
    if r.returncode or not os.path.exists(clip):
        print("(no ffmpeg here: the sheet checks are skipped)")
    else:
        gid = G.gameplay_add(clip, name="my session")
        try:
            quiet(G.gameplay_sheets, gid); code = 0
        except SystemExit as e:
            code = e.code
        ok(code and "not tagged yet" in str(code), "sheets: a recording not tagged yet is said (its moments come first)")
        moments = [{"a": i * 6.0 + 0.15, "b": i * 6.0 + 5.9, "d": "a car driving through a city street; a highway", "tags": ["street", "highway"],
                    "violence": 1 if i == 3 else 0, "dark": False} for i in range(50)]
        json.dump({"shots": moments, "by": "siglip"}, open(os.path.join(G.GP_D, gid, "tags.json"), "w"))
        parts, out = quiet(G.gameplay_sheets, gid)
        sd = os.path.join(G.GP_D, gid, "sheets")
        sheets = sorted(f for f in os.listdir(sd) if f.endswith(".jpg"))
        ok(len(parts) == 2 and [p["moments"] for p in parts] == [25, 25] and sheets[:1] == ["gp_1_01.jpg"] and any(s.startswith("gp_2_") for s in sheets),
           f"sheets: the whole 5-min recording in 2 parts, every moment in one ({parts}, {sheets})")
        p1 = open(os.path.join(sd, "describe_1.prompt.md"), encoding="utf-8").read()
        ok(p1.startswith("# Describe gameplay, part 1 of 2") and "STOP" in p1 and "`id | description | tags | place | who | text on screen | HUD | action | violence`" in p1
           and "\n0 | 0:00.1-0:05.9 | a car driving" in p1 and "\n24 | " in p1 and "\n25 | " not in p1 and f"sheets/describe_1.md" in p1
           and "GTA 6" in p1, "a describing prompt: its window, its sheets, ITS moments by id, the row layout, its one output file")
        ok("ONE message with 2 Agent calls" in out and f"gameplay merge {gid}" in out, "sheets prints the launch line")
        open(os.path.join(sd, "describe_1.md"), "w", encoding="utf-8").write(
            f"# Gameplay {gid} part 1: 0:00-2:30\n"
            "| 0 | Franklin walks onto Vespucci Beach at sunset, wide | beach, sunset, franklin, palms, sand | Vespucci Beach | Franklin | "
            "VESPUCCI BEACH / VESPUCCI | minimap only | walking | 0 |\n"
            "3 | a shootout at a gas station | gas station, police, gunfight | Davis | - | - | on | aiming | 2\n"
            "7 | - | - | - | - | - | - | - | -\n"
            "not a row\n")
        open(os.path.join(sd, "describe_2.md"), "w", encoding="utf-8").write(
            "30 | pause map zoomed on Mount Chiliad, a waypoint set | map, waypoint, chiliad | Mount Chiliad | - | MOUNT CHILIAD | "
            "menu / map / phone | in a menu | 0\n")
        (done, total), mo = quiet(G.gameplay_merge, gid)
        tg = json.load(open(os.path.join(G.GP_D, gid, "tags.json"), encoding="utf-8"))
        s0, s3, s7, s30 = (tg["shots"][i] for i in (0, 3, 7, 30))
        ok(done == 3 and total == 50 and tg["by"] == "sheets+siglip" and tg["described"]["n"] == 3,
           f"merge: 3 moments described, the rest keep the first pass ({done}/{total}, {tg.get('by')})")
        ok(s0["d"] == "Franklin walks onto Vespucci Beach at sunset, wide; on screen: VESPUCCI BEACH / VESPUCCI" and s0["place"] == "Vespucci Beach"
           and s0["who"] == ["Franklin"] and s0["hud"] == "minimap only" and s0["tags"][:2] == ["beach", "sunset"] and s0["by"] == "sheets",
           f"...the pack's layout: description + on-screen text, place, who, HUD, tags ({s0})")
        ok(s3["violence"] == 2 and s3["who"] is None and s7["d"].startswith("a car driving") and "by" not in s7,
           "...violence = the higher of the two; a row with no description keeps the first pass")
        ok(s30["place"] == "Mount Chiliad" and s30["text"] == "MOUNT CHILIAD", "...rows from every part's file")
        top = G.shots("Vespucci beach at sunset", n=3)
        ok(top and top[0]["id"] == f"gp_{gid}:{s0['a']:.2f}", f"shots: the described moment is found by its place and words "
                                                               f"({[t['id'] for t in top]})")
        top2 = G.shots("Mount Chiliad waypoint on the map", n=3)
        ok(top2 and top2[0]["id"] == f"gp_{gid}:{s30['a']:.2f}", f"...and a menu moment by its on-screen text ({[t['id'] for t in top2]})")
        try:
            G.gameplay_merge("../etc"); code = 0
        except SystemExit as e:
            code = e.code
        ok(code and "bad gameplay id" in str(code), "a gameplay id that is no id is refused (no path out of the folder)")
    ok(not NET, f"no connection out of this PC ({NET[:3]})")
finally:
    G.ROOT, G.GP_D = keep
    shutil.rmtree(TMP, ignore_errors=True)
print(f"ALL OK ({N[0]} checks)" if not BAD else f"{len(BAD)} FAILED of {N[0]}")
sys.exit(1 if BAD else 0)
