# The Reaper (Auto B-Roll Studio) - (c) 2026 Papa Tahibou TALL, Griovo. Proprietary software; see LICENSE.
"""TikTok data (2026-12-15): public TikTok profiles read through yt-dlp - no account, no API key, nothing posted.

  python -m studio.tiktok_data profile @handle [--n 60] [--fresh]    a creator's recent videos with their numbers
  python -m studio.tiktok_data video <url>                           one video's numbers

Each row: id, url, creator, title, desc, duration (s), views, likes, comments, shares, saves, ts (unix), hashtags.
Profiles are cached 6 h in library/tiktok/profiles/<handle>.json. yt-dlp reads ~half of a profile without its
"impersonate" extra (pip curl_cffi): the rows it returns are real, the count printed says how many came back.
TikTok's hashtag pages are broken in yt-dlp (2026-12): trends come from TikTok's Creative Center (read in the browser).
"""
import os as _yo, sys as _ys; _ys.path.insert(0, _yo.path.dirname(_yo.path.dirname(_yo.path.abspath(__file__))))  # licence: also when run by path
from yta_license import require as _yta_require; _yta_require()
import argparse, json, os, re, sys, time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CACHE = os.path.join(ROOT, "library", "tiktok", "profiles")
TTL = 6 * 3600
TAG_RE = re.compile(r"#([\wÀ-ɏ]+)", re.U)


def handle_of(h):
    h = str(h).strip()
    m = re.search(r"tiktok\.com/@([\w.\-]+)", h)
    return (m.group(1) if m else h.lstrip("@")).strip("/")


def _ydl(opts=None):
    import yt_dlp
    o = {"quiet": True, "no_warnings": True, "skip_download": True, "ignoreerrors": True, "socket_timeout": 30}
    o.update(opts or {})
    return yt_dlp.YoutubeDL(o)


def row(e, creator=None):
    """a yt-dlp TikTok entry -> our row (None when it carries no numbers)"""
    if not e or not e.get("id"):
        return None
    desc = e.get("description") or e.get("title") or ""
    cr = creator or e.get("uploader") or handle_of(e.get("uploader_url") or "")
    return {"id": str(e["id"]), "url": e.get("webpage_url") or f"https://www.tiktok.com/@{cr}/video/{e['id']}",
            "creator": cr, "title": (e.get("title") or desc)[:140], "desc": desc,
            "duration": float(e.get("duration") or 0), "views": int(e.get("view_count") or 0),
            "likes": int(e.get("like_count") or 0), "comments": int(e.get("comment_count") or 0),
            "shares": int(e.get("repost_count") or 0), "saves": int(e.get("save_count") or 0),
            "ts": int(e.get("timestamp") or 0), "hashtags": [t.lower() for t in TAG_RE.findall(desc)],
            "sound": e.get("track") or ""}


def profile(handle, n=60, fresh=False, quiet=False):
    """a creator's recent videos (newest first) -> rows; cached 6 h"""
    h = handle_of(handle)
    os.makedirs(CACHE, exist_ok=True)
    cf = os.path.join(CACHE, f"{h}.json")
    if not fresh and os.path.isfile(cf) and time.time() - os.path.getmtime(cf) < TTL:
        d = json.load(open(cf, encoding="utf-8"))
        if len(d.get("rows") or []) >= min(n, d.get("asked", n)) or d.get("asked", 0) >= n:
            return d["rows"][:n]
    info = {}
    for attempt in range(3):                         # TikTok sometimes answers a profile with nothing: wait, ask again
        with _ydl({"extract_flat": True, "playlistend": n}) as y:
            info = y.extract_info(f"https://www.tiktok.com/@{h}", download=False) or {}
        if [e for e in info.get("entries") or [] if e]:
            break
        time.sleep(8 * (attempt + 1))
    rows = [r for r in (row(e, h) for e in info.get("entries") or []) if r and r["views"]]
    json.dump({"handle": h, "asked": n, "at": int(time.time()), "rows": rows}, open(cf, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    if not quiet:
        print(f"[tiktok] @{h}: {len(rows)} videos read (asked {n})" + ("" if len(rows) >= n * 0.8 else
              " - yt-dlp reads part of a profile without its impersonate extra (curl_cffi); the numbers below come from these"))
    return rows


def video(url):
    with _ydl() as y:
        return row(y.extract_info(url, download=False))


KINDS = os.path.join(ROOT, "library", "tiktok", "kinds.json")


def kind(url):
    """"video" or "photo" (TikTok Photo Mode: a carousel of pictures on a sound - yt-dlp offers its audio only; Creator Rewards
    never pays photo posts). Cached in library/tiktok/kinds.json"""
    vid = re.search(r"/(?:video|photo)/(\d+)", url)
    key = vid.group(1) if vid else url
    memo = json.load(open(KINDS, encoding="utf-8")) if os.path.isfile(KINDS) else {}
    if key in memo:
        return memo[key]
    if "/photo/" in url:
        k = "photo"
    else:
        with _ydl() as y:
            info = y.extract_info(url, download=False) or {}
        fm = info.get("formats") or []
        k = "video" if any((f.get("vcodec") or "none") != "none" for f in fm) else ("photo" if fm else "unknown")
    if k != "unknown":
        memo[key] = k
        os.makedirs(os.path.dirname(KINDS), exist_ok=True)
        json.dump(memo, open(KINDS, "w", encoding="utf-8"), indent=0)
    return k


def download(url, out):
    """one TikTok video -> out (mp4, h264 when TikTok offers it); returns out or None"""
    os.makedirs(os.path.dirname(out), exist_ok=True)
    base = os.path.splitext(out)[0]
    if kind(url) == "photo":
        return None                                  # a photo carousel: nothing to measure as a video
    with _ydl({"skip_download": False, "noprogress": True, "outtmpl": base + ".%(ext)s",
               "format": "b[vcodec^=h264]/bv*[vcodec^=h264]+ba/b[vcodec!=none]/bv*+ba", "merge_output_format": "mp4"}) as y:
        y.download([url])
    for ext in (".mp4", ".mkv", ".webm", ".mov"):
        if os.path.isfile(base + ext):
            if base + ext != out:
                os.replace(base + ext, out)
            return out
    return None


def main(argv=None):
    ap = argparse.ArgumentParser(prog="python -m studio.tiktok_data", description=__doc__.split("\n")[0])
    sp = ap.add_subparsers(dest="cmd")
    a = sp.add_parser("profile"); a.add_argument("handle"); a.add_argument("--n", type=int, default=60); a.add_argument("--fresh", action="store_true")
    a = sp.add_parser("video"); a.add_argument("url")
    o = ap.parse_args(argv)
    if o.cmd == "profile":
        for r in profile(o.handle, o.n, o.fresh):
            print(f"{r['views']:>11,}  {r['duration']:>5.0f}s  saves {r['saves']:>8,}  {r['title'][:70]}")
    elif o.cmd == "video":
        print(json.dumps(video(o.url), ensure_ascii=False, indent=1))
    else:
        ap.print_help()


if __name__ == "__main__":
    from studio.progress import live_output
    live_output()
    main()
