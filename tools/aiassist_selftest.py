"""Selftest: the AI assistant tab (BETA - ON for every member since 2026-11-25; studio/aiassist.py, studio/studiotables.py, app/aiassist_api.py,
app/static/assistant.html + aichannel.html + aipost.html, the Thumbnail area's ChatGPT first). No network, no browser, no YouTube: fakes in
a temp folder (this PC's own Autopilot, projects and feeds are never read or written).

    .venv\\Scripts\\python.exe tools\\aiassist_selftest.py      -> "ALL OK (N checks)"

  SWITCH   on as shipped (ASSISTANT_DEFAULT, the owner's release 2026-11-25): no tab button in any tab bar - Reaper Intelligence's AI
           assistant card opens it while GET /api/ri says flags.assistant; YTA_ASSISTANT=0 turns it off on one PC: /assistant* and
           /api/assistant* answer 404, no lesson written, nothing in the scripts' brief or notes.md; YTA_ASSISTANT=1 keeps it on (GET
           /api/flags says so)
  TABLES   Studio's other tables from their own export: traffic sources, countries, age, gender, devices, subscribed or not (the ZIP's
           table, never its per-day Chart data), Studio's "(%)" share columns, a share worked out when Studio gives views only, French /
           German headers, the row keys; a Content table goes to Autopilot's own import; anything else is refused in words
  IMPORT   one export -> studio.json (Content) or tables.json; the newest export of a table wins; forget; import --latest = the newest
           file of each table in the Downloads folder (the last 2 h), other downloads skipped (a 21 MB ZIP never read, a CRC error
           skipped - the scan goes on), none = what to do
  SUMMARY  the week's views from the snapshots (uploads the tracker no longer reads left out, never a gap), the uploads, the
           subscribers once a day (+ the change over 7 days), watch hours and subscribers from the Studio export, each recent upload
           against the channel's own usual CTR / % viewed
  PROPOSE  Autopilot's next pick + its reason; the ONE change after the newest measured upload (keep / CTR / retention / reach /
           normal / none yet)
  LESSONS  +24 h and +7 d, once each, with that moment's numbers (never rewritten); what worked / didn't from the why-lists; what
           Claude doubles down on; Claude's own words; the member's x (hide / undo); at most 4 due; the brief + notes.md read them
  INSIGHT  what each table changes (search / browse / TV / phones / country / age / men / few subscriber views / returning viewers)
  POSTING  the ready Autopilot videos, the upload queue read only (the page never puts a video on it; a yes the posting switch
           gave only while it still counts - videopost._auto_yes, 2026-11-23), what was posted
  API      the routes with the tab on (the view, an import, a table removed, a lesson taken away and back, posting); 404 while off
  CLI      python -m studio.aiassist status / view / lessons / lesson / hide / import; off = one line, never how to turn it on
  PAGE     the tab (3 steps in a frame, the Ideation tab's way; Reaper Intelligence marked current in its bar, no AI assistant tab
           button), Your channel (the Link card as one line, the summary, the proposal, the lessons, the data + its drop zone), Posting
           (the switch, the queue, ThumbBox + PostBox per ready video); ChatGPT first in the Thumbnail area only while the tab is on;
           every assist.* word in the 7 languages
  DOCS     the autopilot-link skill's section ("learn from my uploads", the extra tables, status first; Find my next video never
           starts a video by itself, a Google Sheet only with a yes), the thumbnails skill's sentence; What's new: the release entry
           and V6's line
  NOPOST   the new code drives no browser, uploads nothing, calls no web site
"""
import os as _yo, sys as _ys; _ys.path.insert(0, _yo.path.dirname(_yo.path.dirname(_yo.path.abspath(__file__))))  # licence: also when run by path
from yta_license import require as _yta_require; _yta_require()
import contextlib, io, json, os, re, shutil, sys, tempfile, time, zipfile  # noqa: E402

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
TMP = tempfile.mkdtemp(prefix="yta_aiassist_")
os.environ.update(YTA_AUTOPILOT_DIR=os.path.join(TMP, "autopilot"), YTA_VIDEOPOST_DIR=os.path.join(TMP, "videopost"), YTA_NO_AUTOPILOT="1",
                  YTA_NO_YT_LOCK="1")
os.environ.pop("YTA_ASSISTANT", None)
os.makedirs(os.environ["YTA_AUTOPILOT_DIR"], exist_ok=True)
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from studio import autopilot as AP, videopost as VP, aiassist as AIA, studiotables as STB, nichefeed as NFD, flags as FL  # noqa: E402

N = [0]
DAY = 86400.0
NOW = time.time()
CID = "UC" + "a" * 22
D = os.environ["YTA_AUTOPILOT_DIR"]


def ok(cond, what):
    N[0] += 1
    print(("  ok  " if cond else "FAILED: ") + what)
    if not cond:
        shutil.rmtree(TMP, ignore_errors=True)
        sys.exit(1)


def section(name):
    print(f"[{name}]")


def read(*p):
    return open(os.path.join(ROOT, *p), encoding="utf-8").read()


def raises(fn, kind, code=None):
    try:
        fn()
    except kind as e:
        return code is None or str(e) == code
    except Exception:                                  # noqa: BLE001
        return False
    return False


def tab(on=True):
    """on: YTA_ASSISTANT=1; off: YTA_ASSISTANT=0 - the one-PC off switch (ON as shipped since the owner's release, 2026-11-25)"""
    os.environ["YTA_ASSISTANT"] = "1" if on else "0"


def zipped(files):
    b = io.BytesIO()
    with zipfile.ZipFile(b, "w") as z:
        for n, t in files.items():
            z.writestr(n, t)
    return b.getvalue()


# ------------------------------------------------------------------ fakes (no YouTube, nothing of this PC)
PROJ = os.path.join(TMP, "projects")
os.makedirs(PROJ)
AP.PROJ = VP.PROJ = PROJ
WINNERS = [{"id": "w1", "title": "The Airship That Burned in 37 Seconds", "channel": "Megaprojects", "cid": "UC" + "m" * 22, "xn": 9.0,
            "vph": 400, "age_days": 12, "short": False, "secs": 840},
           {"id": "w2", "title": "The Rise and Fall of the Hindenburg", "channel": "Ocean Docs", "cid": "UC" + "o" * 22, "xn": 5.2,
            "vph": 150, "age_days": 20, "short": False, "secs": 900},
           {"id": "w3", "title": "The Rise and Fall of the Concorde Jet", "channel": "Megaprojects", "cid": "UC" + "m" * 22, "xn": 2.4,
            "vph": 90, "age_days": 30, "short": False, "secs": 800}]
AP.niche_winners = lambda exclude_cid=None, n=60, short=False, hide=True, rep=None: [dict(w) for w in WINNERS] if not short else []
NFD.sections = lambda strict=False: [{"id": "s1", "name": "My niche", "refreshed": NOW - 3600}]
TITLES = {"aaaaaaaaaa1": ("The Rise and Fall of the Concorde", 40, 90000), "aaaaaaaaaa2": ("Why Zeppelins Vanished", 33, 20000),
          "aaaaaaaaaa3": ("The Lost City Under the Lake", 26, 25000), "aaaaaaaaaa4": ("How the Hoover Dam Was Built", 19, 30000),
          "aaaaaaaaaa5": ("The Ghost Ship of the Arctic", 12, 18000), "aaaaaaaaaa6": ("The Rise and Fall of Pan Am", 8, 70000),
          "aaaaaaaaaa7": ("Why Airships Burned", 1.2, 5000), "aaaaaaaaaa8": ("The Newest One", 0.5, 900),
          "aaaaaaaaaa9": ("An Old Upload", 90, 40000)}


def upload(vid, title, age_d, final, dur=800):
    pub = NOW - age_d * DAY
    snaps = [[pub + h * 3600, int(final * min(1, (h / 168) ** 0.6))] for h in (2, 6, 12, 24, 36, 48, 72, 120, 168, 240, 336, 480, 720,
                                                                                 1000, 1440, 2000) if h <= age_d * 24]
    snaps.append([NOW, final])
    return {"id": vid, "title": title, "ts": pub, "ts_exact": True, "dur": dur, "snaps": snaps, "first_seen": pub}


def reset(channel=True):
    tab(False)
    for d in (D, os.environ["YTA_VIDEOPOST_DIR"]):
        shutil.rmtree(d, ignore_errors=True)
    os.makedirs(D, exist_ok=True)
    for x in os.listdir(PROJ):
        shutil.rmtree(os.path.join(PROJ, x), ignore_errors=True)
    if not channel:
        return
    st = {"channel": {"link": "https://youtube.com/@megastories", "cid": CID, "name": "Mega Stories", "subs": 12000, "handle": "@megastories"},
          "mode": "tracker", "on": False, "tracking": True, "created": NOW - 100 * DAY}
    json.dump(st, open(os.path.join(D, "state.json"), "w"))
    vids = {v: upload(v, t, a, f) for v, (t, a, f) in TITLES.items()}
    json.dump({"videos": vids, "fetched": NOW, "subs": 12500}, open(os.path.join(D, "track.json"), "w"))


CONTENT = ("Content,Video title,Video publish time,Duration,Views,Watch time (hours),Subscribers,Impressions,Impressions click-through rate (%),"
           "Average view duration,Average percentage viewed (%)\n"
           + "".join(f"{v},{TITLES[v][0]},Oct 1 2026,800,{TITLES[v][2]},{TITLES[v][2] / 10:.1f},{20 + i},{TITLES[v][2] * 20},{c},0:0{p // 10}:00,{p}\n"
                     for i, (v, c, p) in enumerate([("aaaaaaaaaa1", 7.1, 48), ("aaaaaaaaaa2", 3.0, 30), ("aaaaaaaaaa3", 4.0, 41),
                                                    ("aaaaaaaaaa4", 4.2, 43), ("aaaaaaaaaa5", 2.1, 44), ("aaaaaaaaaa6", 6.5, 47),
                                                    ("aaaaaaaaaa7", 5.0, 45)])))
TRAFFIC = ("Traffic source,Views,Watch time (hours),Average view duration,Impressions,Impressions click-through rate (%)\n"
           "Total,1000,80.5,0:04:50,20000,4.1\nBrowse features,520,40.1,0:04:38,15000,3.9\nSuggested videos,250,22,0:05:16,3000,5.2\n"
           "YouTube search,150,12,0:04:48,2000,6.0\nExternal,80,6.4,0:04:48,,\n")
AGE = ("Viewer age,Views (%),Average view duration,Average percentage viewed (%),Watch time (hours) (%)\nAge 13–17,1.2,0:02:10,20.1,0.8\n"
       "Age 18–24,10.5,0:03:10,30.2,8.0\nAge 25–34,30.3,0:04:10,35.0,28.0\nAge 65+,12.0,0:06:00,44.0,18.0\n")
DEVICE_FR = "Type d'appareil,Vues,Durée de visionnage (heures),Durée moyenne de visionnage\nTéléviseur,400,50,0:07:30\nTéléphone mobile,500,25,0:03:00\nOrdinateur,100,5.5,0:03:18\n"
SUBS = "Subscription status,Views,Watch time (hours)\nNot subscribed,920,70\nSubscribed,80,10\n"
GEO = "Geography,Views,Watch time (hours)\nUnited States,600,50\nUnited Kingdom,150,12\nCanada,90,7\n"
GENDER = "Viewer gender,Views (%),Average view duration\nMale,82.1,0:05:00\nFemale,17.9,0:04:00\n"


# ================================================================== SWITCH
def test_switch():
    section("SWITCH")
    reset()
    os.environ.pop("YTA_ASSISTANT", None)
    ok(FL.ASSISTANT_DEFAULT is True and FL.assistant() and AIA.on(), "on as shipped: ASSISTANT_DEFAULT True (the owner's release, "
       "2026-11-25), no YTA_ASSISTANT")
    tab(True)
    ok(FL.assistant() and AIA.on(), "YTA_ASSISTANT=1: on for this PC")
    for v in ("0", "off", "no"):
        os.environ["YTA_ASSISTANT"] = v
        ok(not FL.assistant(), f"YTA_ASSISTANT={v}: off on this PC")
    tab(False)
    ok(AIA.update() == 0 and not os.path.exists(os.path.join(D, "lessons.json")), "off on this PC (YTA_ASSISTANT=0): no lesson is written")
    ok(AIA.brief_lines() == "" and AIA.md_lines() == [], "off on this PC: nothing in the scripts' brief or in notes.md")
    srv = read("app", "server.py")
    ok("assistant=assistant()" in srv and "_aiassist_bp" in srv, "GET /api/flags says assistant; the routes are registered")
    for f in ("index.html", "ideation.html", "gta6.html", "assistant.html"):     # (2026-11-25: the hidden tab button retired)
        s = read("app", "static", f)
        ok('data-f="assist"' not in s and "[data-assist]" not in s,
           f"{f}: no AI assistant tab button in its tab bar, and no line that would show one")
    idx, rj, ra = read("app", "static", "index.html"), read("app", "static", "ri.js"), read("app", "ri_api.py")
    ok("function goAssist(h)" in idx and "fl.assistant" in rj and 'data-act="assist"' in rj and "goAssist(" in rj
       and '"assistant": bool(FL.assistant())' in ra,
       "Reaper Intelligence's AI assistant card opens it: drawn only while GET /api/ri says flags.assistant, each of its 3 steps "
       "through HOME's goAssist(h) (/assistant#<step>)")


# ================================================================== TABLES
def test_tables():
    section("TABLES")
    r = STB.parse(zipped({"Table data.csv": TRAFFIC, "Chart data.csv": "Date,Traffic source,Views\n2026-11-01,Browse features,20\n",
                          "Totals.csv": "Date,Views\n2026-11-01,40\n"}), "Traffic source 2026-10-21_2026-11-18 Mega Stories.zip")
    ok(r["kind"] == "traffic" and r["period"] == "2026-10-21 to 2026-11-18" and r["source"] == "zip:Table data.csv",
       "a Traffic source ZIP: its table (never the per-day Chart data), the period from the ZIP's name")
    ok([x["key"] for x in r["rows"]] == ["browse", "suggested", "search", "external"] and r["rows"][0]["share"] == 52.0
       and r["rows"][2]["ctr"] == 6.0 and STB.share(r, "search") == 15.0, "the rows in this tool's words, biggest first; the Total row "
                                                                         "left out; the share of views worked out (520 of 1000 = 52 %)")
    a = STB.parse(AGE.encode("utf-8"), "Table data.csv")
    ok(a["kind"] == "age" and [x["key"] for x in a["rows"]] == ["25-34", "65+", "18-24", "13-17"] and a["rows"][0]["share"] == 30.3
       and a["rows"][0]["watch_share"] == 28.0 and a["rows"][0]["pct"] == 35.0,
       "Viewer age: Studio's own \"Views (%)\" / \"Watch time (hours) (%)\" columns, the age groups with their dash (13–17)")
    d = STB.parse(DEVICE_FR.encode("utf-8-sig"), "x.csv")
    ok(d["kind"] == "device" and {x["key"] for x in d["rows"]} == {"tv", "mobile", "computer"} and STB.share(d, "tv", "watch_share") == 62.1,
       "a French Studio (Type d'appareil, Téléviseur...): the devices, the TV share of the watch time")
    de = STB.parse("Zugriffsquelle,Aufrufe,Wiedergabezeit (Stunden)\nYouTube-Suche,300,20\nVorgeschlagene Videos,700,50\n", "d.csv")
    ok(de["kind"] == "traffic" and STB.share(de, "search") == 30.0 and STB.share(de, "suggested") == 70.0, "a German traffic table")
    # YouTube's own traffic source names in each Studio language this tool reads (support.google.com/youtube/answer/9314355, read
    # 2026-11-21): German browse, Italian / Dutch suggested, Italian external, Spanish / Italian channel pages, Portuguese / Italian
    # direct were read as "" before - their shares never reached the insights
    names = {"search": ["Recherche YouTube", "YouTube-Suche", "Pesquisa do YouTube", "Ricerca di YouTube", "Zoeken op YouTube",
                        "Búsqueda de YouTube", "YouTube search"],
             "browse": ["Fonctionnalités de navigation", "Funktionen zur Auswahl von Inhalten", "Browsing-Funktionen", "Recursos de navegação",
                        "Funzioni di navigazione", "Browsefuncties", "Funciones de exploración", "Browse features"],
             "suggested": ["Suggestions de vidéos", "Vidéos suggérées", "Vorgeschlagene Videos", "Vídeos sugeridos", "Video consigliati",
                           "Video suggeriti", "Aanbevolen video's", "Suggested videos"],
             "shorts": ["Shorts", "Shorts feed"],
             "external": ["Sources externes", "Externe Quellen", "Origens externas", "Sorgenti esterne", "Externe bronnen", "Fuentes externas",
                          "External"],
             "channel": ["Pages de chaîne", "Kanalseiten", "Páginas do canal", "Pagine del canale", "Kanaalpagina's", "Páginas de canal",
                         "Channel pages"],
             "playlists": ["Playlists", "Playlist", "Listas de reproducción"],
             "notifications": ["Notifications", "Benachrichtigungen", "Notificações", "Notifiche", "Meldingen", "Notificaciones"],
             "direct": ["Sources directes ou inconnues", "Direkte Eingabe oder unbekannte Quellen", "Origens diretas ou desconhecidas",
                        "Sorgenti dirette o sconosciute", "Directe of onbekende bronnen", "Fuentes directas o desconocidas", "Direct or unknown"],
             "": ["Autres fonctionnalités YouTube", "Sonstige YouTube-Funktionen", "Outros recursos do YouTube", "Altre funzionalità di YouTube",
                  "Andere YouTube-functies", "Otras funciones de YouTube", "End screens"]}
    miss = [f"{n} -> {STB.row_key('traffic', n)!r}" for k, ns in names.items() for n in ns if STB.row_key("traffic", n) != k]
    ok(not miss, "YouTube's own traffic source names in French, German, Portuguese, Italian, Dutch and Spanish" + (": " + "; ".join(miss) if miss else ""))
    devs = {"mobile": ["Téléphone mobile", "Mobiltelefon", "Telefono cellulare", "Mobiele telefoon", "Celular", "Teléfono móvil", "Mobile phone"],
            "tv": ["Télévision", "Téléviseur", "Fernseher", "TV", "Tv"], "computer": ["Ordinateur", "Computer", "Computador", "Ordenador"],
            "tablet": ["Tablette", "Tablet"], "console": ["Console de jeux", "Spielekonsole", "Console di gioco", "Gameconsole", "Consola de videojuegos"]}
    miss = [f"{n} -> {STB.row_key('device', n)!r}" for k, ns in devs.items() for n in ns if STB.row_key("device", n) != k]
    ok(not miss, "the device names in the same languages (German Mobiltelefon, Italian Telefono cellulare)" + (": " + "; ".join(miss) if miss else ""))
    s = STB.parse(SUBS, "s.csv")
    ok(s["kind"] == "subscribed" and STB.share(s, "yes") == 8.0 and STB.share(s, "no") == 92.0, "Subscription status: subscribed or not")
    g = STB.parse(GEO, "g.csv")
    ok(g["kind"] == "geo" and g["rows"][0]["label"] == "United States" and g["rows"][0]["share"] == 71.4, "Geography: the countries")
    gd = STB.parse(GENDER, "g.csv")
    ok(gd["kind"] == "gender" and STB.share(gd, "male") == 82.1, "Viewer gender")
    ok(raises(lambda: STB.parse(zipped({"Table data.csv": "Content,Video title,Views\nabcdefghijk,Hi,10\n"}), "c.zip"), STB.NotThisTable),
       "a Content table (one row per video): NotThisTable - Autopilot's own import reads it")
    # the REAL 2026 exports (the real-channel test, 2026-11-20 - their headers and label styles, made-up numbers): the Google Sheets
    # route's "Untitled spreadsheet - Table data (N).csv", Geography in country codes, "13–17 years" / "65+ years", extra device columns,
    # a file with no final newline
    rt = STB.parse(b"Traffic source,Views,Watch time (hours),Average view duration,Thumbnail impressions,Thumbnail click-through rate (%)\n"
                   b"Total,1000,80,0:05:00,9000,5.50\nBrowse features,800,60,0:04:40,7000,6.20\nYouTube search,50,3,0:03:30,600,7.10\n",
                   "Untitled spreadsheet - Table data (1).csv")
    ok(rt["kind"] == "traffic" and rt["rows"][0]["ctr"] == 6.2 and rt["rows"][0]["impressions"] == 7000 and rt["period"] is None,
       "a real 2026 traffic export (Thumbnail impressions / click-through rate) from the Sheets route: no period in its name")
    ra = STB.parse("Viewer age,Views (%),Average view duration,Average percentage viewed (%),Watch time (hours) (%)\n13–17 years,0.4,0:03:12,21.07,0.3\n"
                   "55–64 years,26.41,0:05:02,27.18,25.0\n65+ years,47.32,0:06:10,31.44,52.6", "Untitled spreadsheet - Table data (3).csv")
    ok([x["key"] for x in ra["rows"]] == ["65+", "55-64", "13-17"], "real age labels (13–17 years, 65+ years), a file with no final newline")
    rd = STB.parse("Device type,Views,Watch time (hours),Average view duration,Unique reach,Co-view rate\nTV,400,60,0:07:00,300,1.15\n"
                   "Mobile phone,500,20,0:02:30,450,1\n", "x.csv")
    ok(rd["kind"] == "device" and STB.share(rd, "tv", "watch_share") == 75.0, "real device columns (Unique reach, Co-view rate) are ignored")
    rg = STB.parse("Geography,Views,Watch time (hours),Average view duration\nUS,600,50,0:05:00\nGB,150,12,0:05:10\n", "x.csv")
    gi = [i for i in AIA.insights({"geo": rg, "age": ra}) if i["code"] in ("geo", "age")]
    ok(gi[0]["country"] == "US" and gi[1]["share"] == 47.3, "Geography holds country codes (the page names them); shares to one decimal")
    for bad, why in (("Subscription source,Views\nYouTube search,5\n", "Subscription source"), ("Date,Views\n2026-01-01,5\n", "a per-day table"),
                     ("hello", "not a table")):
        ok(raises(lambda: STB.parse(bad, "b.csv"), SystemExit), f"{why}: refused in plain words (never a stack trace)")


# ================================================================== IMPORT
def test_import():
    section("IMPORT")
    reset()
    tab(True)
    r = AIA.import_table(CONTENT.encode(), "Content 2026-01-01_2026-11-20 Mega Stories.zip")
    sd = AP.studio_data()
    ok(r["kind"] == "content" and r["matched"] == 7 and len(sd["videos"]) == 7 and sd["period"] == "2026-01-01 to 2026-11-20",
       "the Content table -> studio.json (Autopilot's own import: matched by video id)")
    r = AIA.import_table(TRAFFIC.encode(), "Traffic source 2026-10-21_2026-11-18 Mega Stories.csv")
    t = AIA.tables()
    ok(r["kind"] == "traffic" and r["rows"] == 4 and t["traffic"]["period"] == "2026-10-21 to 2026-11-18", "a traffic table -> tables.json")
    AIA.import_table("Traffic source,Views\nYouTube search,700\nBrowse features,300\n", "newer.csv")
    ok(STB.share(AIA.tables()["traffic"], "search") == 70.0, "a newer export of the same table replaces it")
    for txt, n in ((DEVICE_FR, "d.csv"), (SUBS, "s.csv"), (GEO, "g.csv"), (AGE, "a.csv"), (GENDER, "gd.csv")):
        AIA.import_table(txt.encode("utf-8"), n)
    ok(sorted(AIA.tables()) == ["age", "device", "gender", "geo", "subscribed", "traffic"], "every table kept")
    AIA.forget_table("gender")
    ok("gender" not in AIA.tables() and raises(lambda: AIA.forget_table("nonsense"), ValueError, "bad_table"),
       "forget one table; an unknown table name is refused")
    ok(raises(lambda: AIA.import_table(b"just some text", "x.csv"), SystemExit), "not a Studio export: refused in words")
    dl = os.path.join(TMP, "Downloads")
    os.makedirs(dl)
    for name, data, age_h in (("Traffic source old.zip", zipped({"Table data.csv": "Traffic source,Views\nYouTube search,1\nExternal,9\n"}), 1.5),
                              ("Traffic source new.zip", zipped({"Table data.csv": "Traffic source,Views\nYouTube search,9\nExternal,1\n"}), 0.2),
                              ("Geography 2026.zip", zipped({"Table data.csv": GEO}), 0.5), ("holiday.csv", b"a,b\n1,2\n", 0.1),
                              ("Content x.zip", zipped({"Table data.csv": CONTENT}), 0.3),
                              ("Device type stale.zip", zipped({"Table data.csv": DEVICE_FR}), 5)):
        p = os.path.join(dl, name)
        open(p, "wb").write(data)
        os.utime(p, (time.time() - age_h * 3600,) * 2)
    big = os.path.join(dl, "Footage pack 4K.zip")        # (2026-11-22 review: one unrelated download could fill the memory or end
    with open(big, "wb") as f:                           # the scan with a traceback - only SystemExit was skipped)
        f.write(b"PK\x03\x04")
        f.truncate(STB.SC.MAX_BYTES + 1024 * 1024)
    bad = os.path.join(dl, "Traffic source broken.zip")
    with zipfile.ZipFile(bad, "w", zipfile.ZIP_STORED) as z:
        z.writestr("Table data.csv", "Traffic source,Views\nYouTube search,5\nExternal,5\n")
    b = bytearray(open(bad, "rb").read())
    b[b.find(b"YouTube search")] ^= 0x20                 # its CRC no longer holds: z.read raises BadZipFile
    open(bad, "wb").write(bytes(b))
    for p in (big, bad):
        os.utime(p, (time.time() - 0.05 * 3600,) * 2)    # the newest files of all
    res = AIA.import_latest(dl)
    kinds = {x["kind"]: x["file"] for x in res}
    ok(kinds.get("traffic") == "Traffic source new.zip" and "geo" in kinds and "content" in kinds and "device" not in kinds
       and len(res) == 3, "import --latest: the newest file of each table from the last 2 h (an older one and a 5-h-old one skipped, "
                          "other downloads ignored; a 21 MB ZIP and a ZIP with a CRC error newer than all of them skipped - the scan goes on)")
    ok(big not in AP.latest_files(dl), "... the 21 MB one is never read (its size on disk decides)")
    for p in (big, bad):
        os.remove(p)
    ok(STB.share(AIA.tables()["traffic"], "search") == 90.0, "... the newest traffic export is the one read")
    ok(raises(lambda: AIA.import_latest(os.path.join(TMP, "empty-folder")), SystemExit), "nothing new in Downloads: says what to do")


# ================================================================== SUMMARY
def test_summary():
    section("SUMMARY")
    reset()
    tab(True)
    tr = {"videos": {"old0000000a": {"id": "old0000000a", "title": "Old", "ts": NOW - 30 * DAY, "ts_exact": True, "dur": 600,
                                      "snaps": [[NOW - 20 * DAY, 1000], [NOW - 7 * DAY, 1500], [NOW, 2000]]},
                     "new0000000b": {"id": "new0000000b", "title": "New", "ts": NOW - 3 * DAY, "ts_exact": True, "dur": 600,
                                      "snaps": [[NOW - 2 * DAY, 300], [NOW, 800]]}}, "fetched": NOW, "subs": 12500}
    json.dump(tr, open(os.path.join(D, "track.json"), "w"))
    json.dump({"subs": [[AP._today(NOW - 7 * DAY), 12000]]}, open(os.path.join(D, "history.json"), "w"))
    AIA.update()
    st, rep, trd, sd = AP.state(), AP.report(), AP.track_data(), AP.studio_data()
    s = AIA.summary(st, rep, trd, sd)
    ok(s["views_7d"] == 1300 and not s["views_7d_about"], "views in 7 days: 500 on the old upload (1,500 -> 2,000) + all 800 of the new one")
    ok(s["uploads"] == 2 and s["uploads_7d"] == 1 and s["subs"] == 12500, "uploads in all / in 7 days, the subscribers")
    h = json.load(open(os.path.join(D, "history.json")))["subs"]
    ok(h[-1] == [AP._today(), 12500] and s["subs_7d"] == 500, "the subscribers once a day (history.json) -> +500 in 7 days")
    AIA.update()
    ok(len(json.load(open(os.path.join(D, "history.json")))["subs"]) == 2, "... one row a day, never two")
    ok(s["watch_h"] is None and s["ctr"] is None, "no Studio export: no watch hours, no CTR (the page asks for the export)")
    tr["videos"]["gap0000000c"] = {"id": "gap0000000c", "title": "Gap", "ts": NOW - 25 * DAY, "ts_exact": True, "dur": 600,
                                    "snaps": [[NOW - 24 * DAY, 100], [NOW, 300]]}
    json.dump(tr, open(os.path.join(D, "track.json"), "w"))
    s2 = AIA.summary(AP.state(), AP.report(), AP.track_data(), sd)
    ok(s2["views_7d"] is None and s2["views_7d_gap"] == 1, "an older upload with no views check a week ago (the checks were off): the "
                                                           "week's views are unknown - never the newest uploads' views alone (real test)")
    # (2026-11-22 review) the tracker re-reads only the newest 50 long uploads (48 Shorts) while setup seeds 60: uploads 51+ and a
    # deleted, private or unlisted one keep frozen snapshots - each counted as a gap, the tile stayed unknown for good on a big channel
    del tr["videos"]["gap0000000c"]
    for i in range(12):                                # seeded at setup 9 days ago, never read again (past the newest 50)
        tr["videos"][f"far{i:07d}x"] = {"id": f"far{i:07d}x", "title": f"Far Back {i}", "ts": NOW - (200 + i) * DAY, "ts_exact": True,
                                        "dur": 600, "snaps": [[NOW - 9 * DAY, 500 + i]]}
    tr["videos"]["gone000000d"] = {"id": "gone000000d", "title": "Made Private", "ts": NOW - 40 * DAY, "ts_exact": True, "dur": 600,
                                   "snaps": [[NOW - 30 * DAY, 100], [NOW - 5 * DAY, 400]]}    # its views checks stopped 5 days ago
    json.dump(tr, open(os.path.join(D, "track.json"), "w"))
    s3 = AIA.summary(AP.state(), AP.report(), AP.track_data(), sd)
    ok(s3["views_7d"] == 1300 and s3["views_7d_gap"] == 0, f"uploads the tracker no longer reads (past its newest 50, made private): left "
                                                            f"out - the week's views stay known ({s3['views_7d']}, gap {s3['views_7d_gap']})")
    reset()
    tab(True)
    AIA.import_table(CONTENT.encode(), "Content 2026-01-01_2026-11-20 Mega Stories.zip")
    st, rep, trd, sd = AP.state(), AP.report(), AP.track_data(), AP.studio_data()
    s = AIA.summary(st, rep, trd, sd)
    ok(s["watch_h"] == round(sum(TITLES[v][2] / 10 for v in list(TITLES)[:7]), 1) and s["subs_studio"] == sum(range(20, 27))
       and s["period"] == "2026-01-01 to 2026-11-20", "the Studio export: watch hours and subscribers from the uploads, its period")
    r5 = next(r for r in s["recent"] if r["id"] == "aaaaaaaaaa5")
    ok(s["ctr"] == 4.2 and r5["ctr"] == 2.1 and r5["ctr_ref"] == 4.2 and r5["pct"] == 44.0 and r5["pct_ref"] is not None,
       "each recent upload: its CTR and % viewed next to the channel's own usual ones")
    ok(len(s["recent"]) == AIA.RECENT and s["recent"][0]["id"] == "aaaaaaaaaa8", "the newest uploads first (6)")


# ================================================================== PROPOSE
def test_propose():
    section("PROPOSE")
    reset()
    tab(True)
    st, rep, trd, sd = AP.state(), AP.report(), AP.track_data(), AP.studio_data()
    p = AIA.proposal(st, rep, sd, trd, AP.niche_winners(CID))
    ok(p["next"] and p["next"]["key"] == "w1" and p["next"]["why"] == {"kind": "niche", "x": 9.0, "channel": "Megaprojects"} and not p["can_make"],
       "the next video = Autopilot's next pick with its reason (a tracker-only channel cannot make it yet: the page says how)")
    rep2 = {"rows": [{"id": "x1", "title": "T1", "perf": 2.4, "verdict": "outlier", "short": False}]}
    ok(AIA.one_change(rep2, [], {}, trd, rows_why={"x1": []})["code"] == "keep", "it worked: keep what worked")
    sd2 = {"videos": {"x1": {"ctr": 2.0, "impressions": 5000}, "y1": {"ctr": 5.0, "impressions": 5000}, "y2": {"ctr": 6.0, "impressions": 5000},
                      "y3": {"ctr": 4.0, "impressions": 5000}}}
    rep3 = {"rows": [{"id": "x1", "title": "T1", "perf": 0.5, "verdict": "flopped", "short": False}]}
    c = AIA.one_change(rep3, [], sd2, trd, rows_why={"x1": [{"k": "clicks", "good": False}, {"k": "length", "good": False}]})
    ok(c["code"] == "ctr" and c["ctr"] == 2.0 and c["ref"] == 4.5, "few clicks first: the title + thumbnail, with its CTR and the usual one")
    c = AIA.one_change(rep3, [], {}, trd, rows_why={"x1": [{"k": "reach", "good": False}]})
    ok(c["code"] == "reach", "shown to few people: a subject the niche already proves")
    c = AIA.one_change(rep3, [], {}, trd, rows_why={"x1": [{"k": "title", "good": None}]})
    ok(c["code"] == "normal", "nothing went wrong: the next pick follows the niche")
    ok(AIA.one_change({"rows": [{"id": "x1", "perf": None, "short": False}]}, [], {}, trd) is None, "no upload measured yet: none")


# ================================================================== OWN HITS (real-channel test 2026-11-20 - every title and number below is
# invented: the pick follows the channel's own hits - the tab proposed another channel's "Top 10" list to a channel whose hits are
# single stories of one ship or place, and its lessons told one of its hits to "use the niche's title format")
def test_own_hits():
    section("OWN HITS")
    reset()
    tab(True)
    rows = [{"id": f"h{i}xxxxxxxx", "title": t, "perf": x, "verdict": AIA._verdict(x), "short": False} for i, (t, x) in enumerate([
        ("Inside the Ferry Workshop", 0.9), ("They Left a $4M Ferry Alone in a Typhoon. 9 Days Later", 31.4),
        ("The 60 Foot Ferry That Rolled 50 Degrees", 6.2), ("Why This Lighthouse Dropped From $3.1M to $1.9M", 4.8),
        ("The Oldest Ferry Went Around the Island", 1.1), ("The 9 Tallest Lighthouses on Earth", 0.3)])]
    rep = {"rows": rows, "median": 600}
    w = AIA.own_winners(rep)
    ok([x["x"] for x in w] == [31.4, 6.2, 4.8], "the channel's own hits: 3x+ its usual views, biggest first, 3 of them")
    ok(AIA.own_winners({"rows": rows[:4]}) == [], "fewer than 5 uploads measured: no hits yet (a young channel follows the niche)")
    ok(AIA.own_winners({"rows": [rows[0], rows[1]] + rows[4:] + [dict(rows[0], id="h9xxxxxxxx")]}) == [],
       "one hit alone is luck, not a pattern: no yardstick")
    ok(AIA.own_winners(AP.report()) == [], "(the fake channel here: one 3x upload - the niche's pick as before, below)")
    ok(AIA.fit("Top 10 Dutch-Built Barges That Still Cross Oceans", w) < AIA.FIT_MIN, "a Top-10 list of barges does not look like them")
    ok(AIA.fit("The $9M Ferry They Left Alone in a Storm", w) >= AIA.FIT_MIN, "a ferry left alone at sea does")
    st, trd = AP.state(), AP.track_data()
    sail = [{"id": "s1sail00001", "title": "Top 10 Dutch-Built Barges That Still Cross Oceans", "channel": "Barge Lists",
             "cid": "UC" + "s" * 22, "xn": 2.6, "vph": 70, "age_days": 4, "short": False, "secs": 1500}]
    p = AIA.proposal(st, rep, {}, trd, sail)
    ok(p["next"] is None and p["like"] and p["like"]["passed"].startswith("Top 10") and [x["x"] for x in p["like"]["wins"]] == [31.4, 6.2, 4.8],
       "no niche idea looks like the hits: no pick passed through - \"a story like your best ones\", the hits named, the idea passed over said")
    storm = sail + [{"id": "s2storm0001", "title": "A Ferry Rolled Over in a Pacific Storm", "channel": "Ocean Docs", "cid": "UC" + "o" * 22,
                     "xn": 3.1, "vph": 20, "age_days": 9, "short": False, "secs": 1300}]
    p = AIA.proposal(st, rep, {}, trd, storm)
    ok(p["next"] and p["next"]["key"] == "s2storm0001" and p["like"] is None and p["next"]["fit"] >= AIA.FIT_MIN,
       "a niche winner that looks like the hits is proposed over the higher-scored list")
    ok(AIA.proposal(st, {"rows": rows[:4]}, {}, trd, sail)["next"]["key"] == "s1sail00001", "a channel without hits of its own: the niche's pick as before")
    tab(False)                                         # (2026-11-21) the tab off: no Claude's own pick - the command is the tab's (BETA)
    q0 = list(AP.state().get("queue") or [])
    ok(raises(lambda: AP.add_idea("The Brand-New $12M Ferry That Sank in a Storm"), SystemExit)
       and not AP.state().get("claude_ideas") and list(AP.state().get("queue") or []) == q0,
       "the AI assistant tab off: `autopilot idea` stops in plain words, nothing added to the ideas or the queue")
    tab(True)
    raises_short = raises(lambda: AP.add_idea("Short"), SystemExit)
    ok(raises_short, "Claude's own pick: a working title of 8+ characters")
    k = AP.add_idea("The Brand-New $12M Ferry That Sank in a Storm",
                    why="the channel's 3 hits are ships and lighthouses in danger (31x, 6.2x, 4.8x); the story has 1.4M views on YouTube")
    p = AIA.proposal(st, rep, {}, trd, sail)
    ok(k.startswith("cl-") and p["next"]["key"] == k and p["next"]["kind"] == "claude" and p["next"]["why"]["kind"] == "claude"
       and "1.4M views" in p["next"]["why"]["text"] and p["like"] is None, "Claude's own researched pick: proposed, with the numbers Claude gave")
    ids = AP.ideas(5, rep, sail)
    ok(AP.state()["queue"][0] == k and ids[0]["key"] == k and ids[0]["kind"] == "claude" and ids[0]["ref_channel"] == "Claude",
       "... first on the queue and first in Autopilot's ideas")
    ok("Claude's own pick for this channel" in AP._topic(ids[0]) and "1.4M views" in AP._topic(ids[0]),
       "... the script request says where the subject comes from and why")
    ok(AP.add_idea("The Brand-New $12M Ferry That Sank in a Storm") == k and len(AP.state()["claude_ideas"]) == 1, "the same subject twice: one idea")
    ok(AP.drop_idea(k) and k not in (AP.state().get("queue") or []) and all(i["key"] != k for i in AP.ideas(50, rep, sail)),
       "idea --drop: off the list and the queue")
    k = AP.add_idea("The Brand-New $12M Ferry That Sank in a Storm", why="the channel's 3 hits are ships in danger (31x, 6.2x, 4.8x)")
    AP.unqueue(k)                                      # the Autopilot page's Cancel (DELETE /api/autopilot/idea/<key>/make)
    p = AIA.proposal(AP.state(), rep, {}, trd, sail)
    ok(all(c.get("key") != k for c in AP.state().get("claude_ideas") or []) and (p["next"] or {}).get("key") != k
       and p["like"] and p["like"]["passed"].startswith("Top 10"),
       "the page's Cancel on Claude's pick drops it: no longer proposed (2026-11-23 release blockers: only unqueued, it stayed the "
       "tab's proposal - and Full Autopilot still made it)")
    items = [{"k": "topic", "good": False}]
    d = AIA._double({"id": "h0xxxxxxxx", "title": "Inside the Ferry Workshop"}, items, 0.9, "normal", w)
    ok(d.startswith("Next time: a subject like your best videos (\"They Left a $4M Ferry Alone") and "31x" in d,
       "a lesson points at the channel's own best video, never at the niche's format")
    d = AIA._double({"id": "h3xxxxxxxx", "title": "Why This Lighthouse Dropped"}, [{"k": "title", "good": False}], 4.8, "normal", w)
    ok("They Left a $4M Ferry" in d, "... (a hit's own lesson points at the best OTHER hit)")
    ok(AIA._double({"id": "x"}, [{"k": "title", "good": False}], 0.5, "flopped", []) == "Next time: the title format the niche's winners use.",
       "no hits of the channel's own: the niche's format as before")
    ok(AIA._double({"id": "h1xxxxxxxx", "title": "They Left"}, [], 31.4, "outlier", w).startswith("Double down: more videos like this one"),
       "a hit: more videos like it")
    c = AIA.one_change({"rows": rows}, [], {}, trd, rows_why={"h0xxxxxxxx": [{"k": "reach", "good": False}]}, wins=w)
    ok(c["code"] == "reach" and c["like"].startswith("They Left") and c["like_x"] == 31.4, "the one change names the best hit too")
    real = AP.report
    AP.report = lambda *a, **k: rep
    try:
        b = AIA.brief_lines()
        out = "\n".join(AIA.winners_lines())
    finally:
        AP.report = real
    ok(b.startswith("This channel's own hits (make the next one in their mould): \"They Left a $4M Ferry") and "(31x)" in b,
       "every script's brief starts with the channel's own hits")
    ok("The channel's own hits (6 uploads measured" in out and "31.4x  They Left a $4M Ferry" in out and "Flopped here" in out
       and "The 9 Tallest Lighthouses" in out, "`winners`: the hits, the flops - what Claude reads before it looks for the next story")


# ================================================================== LESSONS
def test_lessons():
    section("LESSONS")
    reset()
    tab(True)
    AIA.import_table(CONTENT.encode(), "Content 2026-01-01_2026-11-20 Mega Stories.zip")    # (its learn() wrote the first lessons)
    L = json.load(open(os.path.join(D, "lessons.json")))["items"]
    ok("aaaaaaaaaa7|24h" in L and "aaaaaaaaaa7|7d" not in L, "a 1-day-old upload: its +24 h lesson only")
    ok("aaaaaaaaaa6|7d" in L and "aaaaaaaaaa6|24h" not in L, "an 8-day-old upload: its +7 d lesson (past the 7-day mark: no +24 h one)")
    ok("aaaaaaaaaa8|24h" not in L and not any(k.startswith("aaaaaaaaaa9") for k in L), "a 12-hour-old upload: none yet; a 90-day-old one: "
                                                                                      "history, no lesson")
    tr0 = AP.track_data()
    tr0["videos"]["gapvid00001"] = {"id": "gapvid00001", "title": "Checks Were Off", "ts": NOW - 4 * DAY, "ts_exact": True, "dur": 800,
                                     "snaps": [[NOW - 4 * DAY + 7200, 50], [NOW, 900]]}
    json.dump(tr0, open(os.path.join(D, "track.json"), "w"))
    AIA.update()
    L = json.load(open(os.path.join(D, "lessons.json")))["items"]
    ok(not any(k.startswith("gapvid00001") for k in L), "a 4-day-old upload never checked around +24 h (the checks were off): no +24 h "
                                                       "lesson made up - its +7 d one comes (real test)")
    ok(all(v.get("x") is not None and v.get("verdict") != "too early" for v in L.values()), "every lesson has its measured number")
    l6, l5 = L["aaaaaaaaaa6|7d"], L["aaaaaaaaaa5|7d"]
    ok(l6["verdict"] in ("worked", "outlier") and l6["double"].startswith("Double down:") and "rise and fall" in l6["double"]
       and l6["worked"], "it worked: what worked (the why-list's good items) + Double down on its title family")
    ok(l5["didnt"] and l5["double"].startswith("Next time:") and l6["by"] == "auto", "it didn't: what didn't work + Next time (the one change)")
    tr = AP.track_data()
    tr["videos"]["aaaaaaaaaa6"]["snaps"].append([NOW + 60, 999999])
    json.dump(tr, open(os.path.join(D, "track.json"), "w"))
    ok(AIA.update() == 0 and json.load(open(os.path.join(D, "lessons.json")))["items"]["aaaaaaaaaa6|7d"]["x"] == l6["x"],
       "written once: newer views never rewrite a lesson (its numbers are those of that moment)")
    x = AIA.set_lesson("aaaaaaaaaa6", "7d", worked="The airline story hit nostalgia | 6.5 % CTR", double="Another airline's rise and fall")
    ok(x["by"] == "claude" and x["worked"] == ["The airline story hit nostalgia", "6.5 % CTR"] and x["didnt"] == l6["didnt"]
       and x["double"] == "Another airline's rise and fall", "Claude's own words for a lesson (the parts not given stay)")
    ok(raises(lambda: AIA.set_lesson("aaaaaaaaaa6", "3d"), ValueError, "bad_cp") and raises(lambda: AIA.set_lesson("zzzzzzzzzzz", "7d"),
       ValueError, "unknown_video"), "a wrong checkpoint / an unknown video: refused")
    ok(len(AIA.due()) <= AIA.DUE_MAX and all(v["by"] != "claude" for v in AIA.due()), "at most 4 lessons due for Claude's words, never one "
                                                                                     "it already wrote")
    AIA.hide("aaaaaaaaaa5", "7d")
    ok(all(v["key"] != "aaaaaaaaaa5|7d" for v in AIA.lessons()) and any(v["key"] == "aaaaaaaaaa5|7d" for v in AIA.lessons(hidden=True)),
       "the member's x: the lesson is taken away (kept, hidden)")
    AIA.hide("aaaaaaaaaa5", "7d", undo=True)
    ok(any(v["key"] == "aaaaaaaaaa5|7d" for v in AIA.lessons()), "Undo brings it back")
    ok(raises(lambda: AIA.hide("aaaaaaaaaa5", "24h"), ValueError, "unknown_lesson"), "a lesson that is not there: refused")
    ls = AIA.lessons()
    ok([v["vid"] for v in ls][:1] == ["aaaaaaaaaa7"] and ls[1]["vid"] == "aaaaaaaaaa6", "the newest upload first")
    b = AIA.brief_lines()
    ok("Lessons from the newest uploads: " in b and "Another airline's rise and fall" in b and "Next time: a subject" in b,
       "the brief: the newest lessons' keep / change lines (Claude's words where it wrote them)")
    AIA.import_table(DEVICE_FR.encode("utf-8"), "d.csv")
    b = AIA.brief_lines()
    ok("Audience (the member's YouTube Studio): " in b and "TV" in b, "... + the audience line from the tables (a big TV share)")
    st = AP.state()
    br = AP._brief(st, {}, AP.niche_winners(CID))
    ok("Lessons from the newest uploads" in br and "PUBLISH KIT" in br, "every script's brief (autopilot._brief) carries them - the kit "
                                                                         "rules still at its end")
    AP.learn()
    md = open(os.path.join(D, "notes.md"), encoding="utf-8").read()
    ok("## Lessons from your uploads" in md and md.index("## Lessons from your uploads") < md.index("## Your notes")
       and "[Claude]" in md, "notes.md: the lessons part, before the member's own notes")
    tab(False)
    ok("Lessons from the newest uploads" not in AP._brief(st, {}, AP.niche_winners(CID)), "tab off: nothing in the brief")
    AP.learn()
    ok("## Lessons from your uploads" not in open(os.path.join(D, "notes.md"), encoding="utf-8").read(), "tab off: notes.md without them")


# ================================================================== INSIGHT
def test_insight():
    section("INSIGHT")
    tb = {k: STB.parse(t, "x.csv") for k, t in (("traffic", TRAFFIC), ("device", DEVICE_FR), ("subscribed", SUBS), ("geo", GEO),
                                                 ("age", AGE), ("gender", GENDER))}
    codes = {i["code"]: i for i in AIA.insights(tb)}
    ok(codes["browse"]["share"] == 77.0 and "search" not in codes, "browse + suggested 77 %: the thumbnail and the first 30 s")
    ok(codes["tv"]["share"] == 62.1 and "mobile" not in codes, "62 % of the watch time on a TV: the subscribe ask said for a TV viewer")
    ok(codes["subs_few"]["share"] == 8.0, "8 % of the views from subscribers: one early ask with a reason")
    ok(codes["geo"]["country"] == "United States" and codes["age"]["group"] == "25-34" and codes["men"]["share"] == 82.1,
       "the top country, the biggest age group, men / women")
    tb2 = {"traffic": STB.parse("Traffic source,Views\nYouTube search,400\nBrowse features,600\n", "t.csv"),
           "device": STB.parse("Device type,Views,Watch time (hours)\nMobile phone,800,80\nTV,100,5\n", "d.csv"),
           "returning": STB.parse("New and returning viewers,Views\nReturning viewers,450\nNew viewers,550\n", "r.csv"),
           "subscribed": STB.parse("Subscription status,Views\nSubscribed,500\nNot subscribed,500\n", "s.csv")}
    c2 = {i["code"] for i in AIA.insights(tb2)}
    ok({"search", "mobile", "fans", "subs_many"} <= c2, "search 40 %, phones, 45 % returning viewers, subscribers 50 %")
    ok(all(AIA._ins_en(i) for i in AIA.insights(tb) + AIA.insights(tb2)), "each one has its English line for the brief / notes.md")


# ================================================================== POSTING
def test_posting():
    section("POSTING")
    reset()
    tab(True)
    os.makedirs(os.path.join(D, "runs"), exist_ok=True)
    for slug in ("ready-one", "queued-one", "posted-one"):
        os.makedirs(os.path.join(PROJ, slug, "out"))
        open(os.path.join(PROJ, slug, "out", "final.mp4"), "wb").write(b"\0" * 64)
    runs = [{"id": "r1", "created": NOW - 3600, "stage": "ready", "video": "ready-one/out/final.mp4", "ready_at": NOW - 600, "kit": {"title": "Ready One"}},
            {"id": "r2", "created": NOW - 7200, "stage": "ready", "video": "queued-one/out/final.mp4", "kit": {"title": "Queued One"}},
            {"id": "r3", "created": NOW - 9000, "stage": "ready", "video": "posted-one/out/final.mp4", "kit": {"title": "Posted One"},
             "posted": {"vid": "abcdefghijk", "title": "Posted One", "at": NOW - 100}},
            {"id": "r4", "created": NOW - 100, "stage": "render", "video": "", "kit": {}}]
    for r in runs:
        json.dump(r, open(os.path.join(D, "runs", r["id"] + ".json"), "w"))
    json.dump({"final.mp4": {"want": {"by": "chat", "at": NOW - 50}}}, open(os.path.join(PROJ, "queued-one", "out", "post.json"), "w"))
    VP.save_answers(kids="no", altered="no", paid="no", auto=True, browser="chrome")
    p = AIA.posting()
    ok([x["title"] for x in p["ready"]] == ["Ready One", "Queued One"] and p["ready"][1]["want"] and not p["ready"][0]["want"],
       "the ready Autopilot videos (newest first), the one on the queue marked; one still rendering is not ready")
    ok([x["title"] for x in p["waiting"]] == ["Queued One"] and p["waiting"][0]["by"] == "chat", "the upload queue (who said yes)")
    ok([x["vid"] for x in p["posted"]] == ["abcdefghijk"] and p["posted"][0]["at"] == NOW - 100, "what was posted")
    tr = json.load(open(os.path.join(D, "track.json")))
    tr["videos"]["abcdefghijk"] = {"id": "abcdefghijk", "title": "Posted One", "ts": NOW - 17 * DAY, "ts_exact": True, "snaps": []}
    json.dump(tr, open(os.path.join(D, "track.json"), "w"))
    ok(AIA.posting()["posted"][0]["at"] == NOW - 17 * DAY, "posted lately: YouTube's publish time once the tracker has the upload "
       "(2026-11-21: a 17-day-old upload the tracker matched that day said \"15 hours ago\")")
    ok(not os.path.exists(os.path.join(PROJ, "ready-one", "out", "post.json")), "read only: the page never puts a video on the queue "
                                                                                "(even with the posting switch on)")
    ok(p["answers"]["auto"] and p["answers"]["missing"] == [] and p["posting_time"] == "17:00", "the switch's answers + the posting time")
    # (2026-11-23, the release check) a yes the posting switch gave is on this list only while it still counts - videopost._auto_yes,
    # the console's queue / plan re-check: one from before the switch last went on, from an older answers file (no auto_at) or with the
    # switch off is not waiting (it was listed while plan() refused it); the page reads, never writes
    auto_at, n_on = VP.answers()["auto_at"], VP.answers().get("auto_n", 0)
    for slug, rid, at in (("auto-old", "r5", auto_at - 100), ("auto-new", "r6", auto_at + 0.001)):
        os.makedirs(os.path.join(PROJ, slug, "out"))
        open(os.path.join(PROJ, slug, "out", "final.mp4"), "wb").write(b"\0" * 64)
        json.dump({"id": rid, "created": NOW - 50, "stage": "ready", "video": f"{slug}/out/final.mp4", "ready_at": auto_at + 0.001,
                   "kit": {"title": slug.replace("-", " ").title()}}, open(os.path.join(D, "runs", rid + ".json"), "w"))
        w_ = {"by": "autopilot", "at": at}             # (the old one: a yes from before 2026-11-23's switch-on count; the new one
        if slug == "auto-new":                         #  given under the setting's last switch-on: its n = auto_n, as queue() writes)
            w_["n"] = n_on
        json.dump({"final.mp4": {"want": w_}}, open(os.path.join(PROJ, slug, "out", "post.json"), "w"))
    waiting = lambda: [x["title"] for x in AIA.posting()["waiting"]]   # noqa: E731
    ok(waiting() == ["Queued One", "Auto New"], f"the switch's yes from before it last went on: not waiting - its yes after it is "
                                                f"({waiting()})")
    up = json.load(open(VP._up_file(), encoding="utf-8"))
    up.pop("auto_at", None)
    json.dump(up, open(VP._up_file(), "w", encoding="utf-8"))
    time.sleep(0.02)                                   # (an older file counts from now: every yes so far is older)
    ok(waiting() == ["Queued One"] and "auto_at" not in json.load(open(VP._up_file(), encoding="utf-8")),
       "an older answers file (no auto_at): none of the switch's yeses waits - and the page writes nothing (the console's queue does)")
    VP.save_answers(auto=False)
    ok(waiting() == ["Queued One"], "the switch off: none of its yeses waits; the member's own yes in chat still does")


# ================================================================== API
def test_api():
    section("API")
    reset()
    from flask import Flask
    from app import aiassist_api as AA
    fa = Flask("aiassist_selftest")
    fa.register_blueprint(AA.bp)
    c = fa.test_client()
    tab(False)
    for m, u in (("get", "/assistant"), ("get", "/assistant/channel"), ("get", "/assistant/posting"), ("get", "/api/assistant"),
                 ("get", "/api/assistant/posting"), ("post", "/api/assistant/import"), ("post", "/api/assistant/lesson"),
                 ("delete", "/api/assistant/table/traffic")):
        ok(getattr(c, m)(u).status_code == 404, f"off: {m.upper()} {u} -> 404")
    tab(True)
    for u, f in (("/assistant", "assistant.html"), ("/assistant/channel", "aichannel.html"), ("/assistant/posting", "aipost.html")):
        r = c.get(u)
        ok(r.status_code == 200 and r.data.decode("utf-8").startswith("<!doctype html>") and f in {"assistant.html", "aichannel.html", "aipost.html"},
           f"on: GET {u} = {f}")
        r.close()
    j = c.get("/api/assistant").get_json()
    ok(j["on"] and j["channel"] and {"summary", "proposal", "lessons", "data", "insights", "due"} <= set(j), "GET /api/assistant: the page")
    r = c.post("/api/assistant/import", data={"file": (io.BytesIO(TRAFFIC.encode()), "Traffic source.csv")}, content_type="multipart/form-data")
    j = r.get_json()
    ok(r.status_code == 200 and j["result"]["kind"] == "traffic" and "traffic" in j["view"]["data"]["tables"], "POST import: a dropped file")
    r = c.post("/api/assistant/import", data={"file": (io.BytesIO(b"nope"), "x.csv")}, content_type="multipart/form-data")
    ok(r.status_code == 400 and r.get_json()["code"] == "not_studio" and "YouTube Studio" in r.get_json()["error"], "... not an export: its words")
    ok(c.post("/api/assistant/import").get_json()["code"] == "nothing", "... nothing sent: nothing")
    j = c.delete("/api/assistant/table/traffic").get_json()
    ok("traffic" not in j["data"]["tables"], "DELETE a table")
    ok(c.delete("/api/assistant/table/bogus").get_json()["code"] == "bad_table", "... an unknown table: bad_table")
    AIA.update()
    k = AIA.lessons()[0]
    j = c.post("/api/assistant/lesson", json={"vid": k["vid"], "cp": k["cp"]}).get_json()
    ok(j["hidden"] == 1 and all(v["key"] != k["key"] for v in j["lessons"]), "POST lesson: taken away")
    j = c.post("/api/assistant/lesson", json={"vid": k["vid"], "cp": k["cp"], "hidden": False}).get_json()
    ok(j["hidden"] == 0, "... and back (Undo)")
    ok(c.post("/api/assistant/lesson", json={"vid": "nothere0000", "cp": "7d"}).get_json()["code"] == "unknown_lesson", "... unknown: refused")
    j = c.get("/api/assistant/posting").get_json()
    ok({"answers", "waiting", "ready", "posted"} <= set(j), "GET /api/assistant/posting")
    reset(channel=False)
    tab(True)
    j = c.get("/api/assistant").get_json()
    ok(j["channel"] is False and j["link_stage"] == "offer" and "summary" not in j and "data" in j, "no channel yet: the Link card's "
                                                                                                  "offer + the data part only")


# ================================================================== CLI
def test_cli():
    section("CLI")
    reset()

    def run(*a):
        b = io.StringIO()
        with contextlib.redirect_stdout(b):
            AIA.main(list(a))
        return b.getvalue()
    off_s, off_v = run("status"), run("view")
    ok(off_s.strip() == "AI assistant tab: off on this PC" == off_v.strip() and "YTA_ASSISTANT" not in off_s + off_v,
       "off on this PC (YTA_ASSISTANT=0): status says so, nothing else runs - and never how to turn it back on (2026-11-22 review: "
       "every member's Claude read the variable; builders: studio/flags.py)")
    ok("YTA_ASSISTANT=1" in read("studio", "flags.py") and "YTA_ASSISTANT" not in read(".claude", "skills", "autopilot-link", "SKILL.md")
       + read(".claude", "skills", "autopilot", "SKILL.md"), "... documented for builders in studio/flags.py only, not in the skills")
    tab(True)
    AIA.import_table(CONTENT.encode(), "Content 2026-01-01_2026-11-20 Mega Stories.zip")
    out = run("status")
    ok("AI assistant tab: ON" in out and "Content table (7 uploads" in out and "missing: traffic" in out and "LESSONS" in out,
       "status: on, the data in, what is missing, the lessons for Claude's words")
    out = run("view")
    ok("Mega Stories: 12,500 subscribers" in out and "Next: The Rise and Fall of the Hindenburg" in out and "1.7x more clicks per impression" in out
       and "Lessons:" in out, "view: the page as text - with the Studio numbers in, the next pick's reason is the channel's own CTR")
    out = run("lessons")
    ok("aaaaaaaaaa6 +7d" in out and "    > Double down:" in out, "lessons: each one with its lines")
    out = run("lesson", "aaaaaaaaaa7", "--cp", "24h", "--worked", "a strong hook", "--double", "Keep the 37-second style hook")
    ok("saved: aaaaaaaaaa7 +24h" in out and AIA.lessons()[0]["by"] == "claude", "lesson: Claude's own words saved")
    out = run("hide", "aaaaaaaaaa7", "--cp", "24h")
    ok("hidden" in out and all(v["key"] != "aaaaaaaaaa7|24h" for v in AIA.lessons()), "hide")
    p = os.path.join(TMP, "Traffic source.csv")
    open(p, "w", encoding="utf-8").write(TRAFFIC)
    ok("traffic: 4 rows" in run("import", p), "import <file>")


# ================================================================== PAGE
def test_page():
    section("PAGE")
    sh, ch, po = read("app", "static", "assistant.html"), read("app", "static", "aichannel.html"), read("app", "static", "aipost.html")
    for name, s in (("assistant.html", sh), ("aichannel.html", ch), ("aipost.html", po)):
        ok(s.find("<script") == s.find('<script src="/static/i18n.js"></script>') < s.find("<title"), f"{name}: i18n.js is the first script")
    ok(all(f'"/{p}"' in sh or f'path:"{p}"' in sh for p in ("/assistant/channel", "/autopilot", "/assistant/posting"))
       and sh.count('class="step"') == 3 and 'data-f="ri" href="/#ri" class="on" aria-current="page"' in sh and 'data-f="assist"' not in sh,
       "the tab: 1 Your channel -> 2 Autopilot -> 3 Posting in one frame; Reaper Intelligence marked current in the bar - the "
       "assistant is part of it, no AI assistant tab button (2026-11-25)")
    ok('id="linkCard" data-mode="assist"' in ch and ch.index("videopost.js") < ch.index("linkchannel.js"),
       "Your channel: the Link your channel card on top (one line once linked: data-mode assist), PostBox before it")
    for part in ("summaryHtml", "proposalHtml", "lessonsHtml", "dataHtml", "/api/assistant/import", "/api/autopilot/idea/", "/api/videopost/answers",
                 "PostBox.qs(", "assist.les.undo", 'Intl.DisplayNames([I18N.locale,"en"],{type:"region"})', "assist.sum.views_gap",
                 "assist.les.cp_days", "likeHtml(p.like)", "assist.prop.like_say", 'data-a="say"', "assist.change.like", 'n.kind==="claude"'):
        ok(part in ch, f"Your channel: {part}")
    ok("ThumbBox.slot(x.video)" in po and "PostBox.slot(x.video)" in po and "PostBox.apSwitch(sw,v.answers,load)" in po
       and "ThumbBox.hold(app)" in po, "Posting: the switch, each ready video's Thumbnail area + Post on YouTube box (kept while repainting)")
    th = read("app", "static", "thumbs.js")
    ok("f&&f.assistant" in th and "GPT?gpt+arena:arena+gpt" in th and 'thumbs.gpt_step1' in th and 'where:GPT?"ChatGPT":"Arena"' in th,
       "the Thumbnail area: ChatGPT first (its own steps, the main button) only while the tab is on, else Arena first as always")
    lc = read("app", "static", "linkchannel.js")
    ok('box.dataset.mode === "assist"' in lc and '"/api/link?brief=1"' in lc and "assistHtml(v)" in lc, "the Link card: one line in the tab")
    ok('(v.stage === "linked" || v.has_channel)' in lc and 't("assist.tracked_line")' in lc, "... also for a channel Autopilot already tracks but "
                                                                                          "never linked: one line + Link it, never the whole "
                                                                                          "form (real test)")
    ap = read("app", "static", "autopilot.html")
    ok('["/ideation","/assistant"].includes(window.parent.location.pathname)' in ap, "the Autopilot page knows it is inside the tab (no header)")
    en = json.load(open(os.path.join(ROOT, "app", "static", "i18n", "en.json"), encoding="utf-8"))
    keys = [k for k in en if k.startswith("assist.") or k in ("nav.assistant", "nav.assistant_title") or k.startswith("thumbs.gpt_")
            or k == "thumbs.arena_note"]
    ok(len(keys) >= 140, f"{len(keys)} words of the tab in en.json")
    for L in ("de", "es", "pt-BR", "fr", "nl", "ar"):
        d = json.load(open(os.path.join(ROOT, "app", "static", "i18n", f"{L}.json"), encoding="utf-8"))
        ok(all(d.get(k) for k in keys) and all(("Claude" in d[k]) == ("Claude" in en[k]) for k in keys), f"{L}: every one of them, Claude kept")


# ================================================================== DOCS
def test_docs():
    section("DOCS")
    sk = read(".claude", "skills", "autopilot-link", "SKILL.md")      # (2026-11-22, H: moved out of the autopilot skill's core)
    core = read(".claude", "skills", "autopilot", "SKILL.md")
    ok("## The AI assistant tab (BETA - ON for every member" in sk and "python -m studio.aiassist status" in sk
       and "never mention the tab" in sk and "## The AI assistant tab" not in core and "never mention the AI tab" in core[:2500],
       "the autopilot-link skill: the section (ON for every member since the owner's release), status first, nothing said to a member "
       "whose PC has it off - and the autopilot skill's guard rules say it at its top")
    ok('\\"learn from my uploads\\"' in sk.split("---")[1] and "aiassist lesson <video id>" in sk and "import --latest" in sk
       and "Traffic source, Geography, Viewer age, Viewer gender, Device type, Subscription status" in sk,
       "... \"learn from my uploads\" in its description; the extra tables to export; Claude's own lesson words")
    ok("### Find my next video" in sk and "python -m studio.aiassist winners" in sk and 'python -m studio.autopilot idea "' in sk
       and "never a list for the member to choose from" in sk, "... \"Find my next video\": the hits, the research, ONE pick with its numbers")
    fs = sk[sk.index("### Find my next video"):]
    ok("**It never starts a video by itself**" in fs and "a question or a status line = steps 1-2, the one pick with its numbers, then "
       "\"Make it?\"" in fs and "once their words were the go (a make request, their yes)" in fs,
       "... it never starts a video by itself: a question or a status line = the pick + \"Make it?\" (2026-11-22 review)")
    ok("only with the member's yes" in sk and "Move to trash (the sheet" not in sk + core,
       "... the Google Sheets route only with the member's yes, never trashed by Claude (2026-11-22 review)")
    ok("While the AI assistant tab is on" in read(".claude", "skills", "thumbnails", "SKILL.md"), "the thumbnails skill: ChatGPT first while it is on")
    ok("ASSISTANT (the \"AI assistant\" tab" in read("studio", "flags.py"), "studio/flags.py says how to turn it on for a test")
    wn = json.load(open(os.path.join(ROOT, "library", "whatsnew.json"), encoding="utf-8"))
    ids = [x.get("id") for x in wn]
    ent = next((x for x in wn if x.get("id") == "2026-11-25-ai-assistant"), {})
    tx = json.dumps(ent, ensure_ascii=False)
    v6 = " ".join(next((x for x in wn if x.get("id") == "2026-11-25-v6"), {}).get("items") or [])
    ok(ent and ent.get("items") and ent.get("try") and ids.count(ent["id"]) == 1 and "AI assistant" in v6
       and not any(x in tx for x in (".py", "studio.", "/api/", "--")),
       "What's new: the release entry (2026-11-25-ai-assistant) with its items and a try line, in plain words - and V6's items say it "
       "too (the popup shows one entry; closing it marks every entry seen)")


# ================================================================== NOPOST
def test_nopost():
    section("NOPOST")
    for p in (("studio", "aiassist.py"), ("studio", "studiotables.py"), ("app", "aiassist_api.py"), ("app", "static", "aichannel.html"),
              ("app", "static", "aipost.html"), ("app", "static", "assistant.html")):
        s = read(*p)
        ok(not re.search(r"\b(webbrowser|selenium|playwright|pyautogui|subprocess|googleapiclient|requests\.post|urllib\.request)\b", s),
           f"{'/'.join(p)}: no browser driving, no uploads, no web calls")
        ok("youtube.com/upload" not in s and "studio.youtube.com" not in s, f"{'/'.join(p)}: never opens YouTube Studio or its upload page")


def main():
    t0 = time.time()
    try:
        for fn in (test_switch, test_tables, test_import, test_summary, test_propose, test_own_hits, test_lessons, test_insight, test_posting, test_api,
                   test_cli, test_page, test_docs, test_nopost):
            fn()
    finally:
        os.environ.pop("YTA_ASSISTANT", None)
        shutil.rmtree(TMP, ignore_errors=True)
    print(f"ALL OK ({N[0]} checks, {time.time() - t0:.1f} s)")


if __name__ == "__main__":
    from studio.progress import live_output
    live_output()
    main()
