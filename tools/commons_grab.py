"""Grab freely licensed images / videos from Wikimedia Commons for a topic.
python tools/commons_grab.py <out_dir> "<query>" [n] [image|video]
Writes <out_dir>/<slug>_<k>.<ext> + credits.json (title, author, licence, url)."""
import os as _yo, sys as _ys; _ys.path.insert(0, _yo.path.dirname(_yo.path.dirname(_yo.path.abspath(__file__))))  # licence: also when run by path
from yta_license import require as _yta_require; _yta_require()
import json, os, re, sys, time
import truststore; truststore.inject_into_ssl()
import requests

API = "https://commons.wikimedia.org/w/api.php"
H = {"User-Agent": "AutoBRollStudio/1.0 (Griovo; contact via github)"}


def search(q, n=8, kind="image"):
    ft = "filetype:bitmap" if kind == "image" else "filetype:video"
    r = requests.get(API, params={"action": "query", "format": "json", "generator": "search", "gsrsearch": f"{q} {ft}", "gsrnamespace": 6,
                                  "gsrlimit": n * 2, "prop": "imageinfo", "iiprop": "url|size|mime|extmetadata", "iiurlwidth": 1920}, headers=H, timeout=30)
    pages = (r.json().get("query") or {}).get("pages", {})
    out = []
    for p in sorted(pages.values(), key=lambda p: p.get("index", 0)):
        ii = (p.get("imageinfo") or [{}])[0]
        if kind == "image" and (ii.get("width", 0) < 900 or "svg" in ii.get("mime", "")):
            continue
        md = ii.get("extmetadata", {})
        lic = md.get("LicenseShortName", {}).get("value", "")
        out.append({"title": p["title"], "url": ii.get("thumburl") if kind == "image" else ii.get("url"), "orig": ii.get("descriptionurl"),
                    "author": re.sub("<[^>]+>", "", md.get("Artist", {}).get("value", ""))[:80], "license": lic, "mime": ii.get("mime")})
    return out[:n]


def main():
    out, q = sys.argv[1], sys.argv[2]
    n = int(sys.argv[3]) if len(sys.argv) > 3 else 8
    kind = sys.argv[4] if len(sys.argv) > 4 else "image"
    os.makedirs(out, exist_ok=True)
    slug = re.sub(r"[^a-z0-9]+", "_", q.lower()).strip("_")[:24]
    cred_p = os.path.join(out, "credits.json")
    cred = json.load(open(cred_p, encoding="utf-8")) if os.path.exists(cred_p) else {}
    for k, it in enumerate(search(q, n, kind)):
        ext = ".jpg" if kind == "image" else os.path.splitext(it["url"])[1]
        f = os.path.join(out, f"{slug}_{k}{ext}")
        if not os.path.exists(f):
            ok = False
            for attempt in range(4):
                try:
                    r = requests.get(it["url"], headers=H, timeout=120)
                    if r.status_code == 200 and r.headers.get("content-type", "").startswith(("image", "video", "application/ogg")):
                        open(f, "wb").write(r.content); ok = True; break
                except Exception:
                    pass
                time.sleep(6 * (attempt + 1))
            if not ok:
                print("fail", it["title"]); continue
            time.sleep(3.0)
        cred[os.path.basename(f)] = it
        print(os.path.basename(f), "|", it["title"][:70], "|", it["license"])
    json.dump(cred, open(cred_p, "w", encoding="utf-8"), indent=1, ensure_ascii=False)


if __name__ == "__main__":
    main()
