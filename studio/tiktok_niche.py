# The Reaper (Auto B-Roll Studio) - (c) 2026 Papa Tahibou TALL, Griovo. Proprietary software; see LICENSE.
"""TikTok niche research + TikTok style reaping (2026-12-15) - made FOR TikTok: TikTok's own numbers, never YouTube's.

  python -m studio.tiktok_niche scan @a @b @c ... [--topic "..."] [--n 60] [--slug S] [--min-x 3]
        reads every creator's recent videos -> OUTLIERS (views >= min-x x that creator's median: the idea beat the account)
        -> the niche's numbers: outlier length (median + middle half), share of outliers >= 60 s (Creator Rewards),
        save / share / comment rates (TikTok pushes saves + shares), posting cadence, the outliers' best hours (UTC),
        their hashtags + title words. -> library/tiktok/niche/<run>/report.json + report.md
        --slug writes the measured target into projects/<S>/shorts.json ("platform": "tiktok", target_s, tiktok_niche,
        tiktok_rewards = true only when the niche's own outliers mostly run >= 60 s).
  python -m studio.tiktok_niche reap @creator [--top 5] [--slug S] [--no-transcript]
        downloads the creator's top outliers (private reference, never reused as footage) and MEASURES their style:
        length, cuts per minute, first cut, motion + loudness of second 1, words / s, the hook words (first 3 s).
        -> library/tiktok/reap/<creator>/style.json (+ shorts.json "tiktok_style" with --slug)

Creators come from the member, from TikTok's Creative Center (Claude reads it in the browser:
ads.tiktok.com/business/creativecenter -> Trends: hashtags / creators / songs, filter the country) or from a reap.
"""
import os as _yo, sys as _ys; _ys.path.insert(0, _yo.path.dirname(_yo.path.dirname(_yo.path.abspath(__file__))))  # licence: also when run by path
from yta_license import require as _yta_require; _yta_require()
import argparse, json, os, re, statistics as st, sys, time
from collections import Counter
from studio import tiktok_data as TD

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LIB = os.path.join(ROOT, "library", "tiktok")
STOP = set("""the a an and or of to in on for with is are was it this that my your you i we they he she at by from be as not no
le la les un une des de du et ou en au aux pour par sur dans est sont ce cette ces mon ma mes ton ta tes son sa ses que qui
il elle on nous vous ils je tu a y fyp foryou pourtoi viral trend tiktok""".split())


def _q(xs, p):
    xs = sorted(xs)
    if not xs:
        return 0.0
    k = (len(xs) - 1) * p
    lo = int(k)
    return xs[lo] + (xs[min(lo + 1, len(xs) - 1)] - xs[lo]) * (k - lo)


def outliers(rows, min_x=3.0, min_views=0):
    """rows of ONE creator -> rows with "x" (views / the creator's median) sorted by x; outliers = x >= min_x"""
    med = st.median([r["views"] for r in rows]) if rows else 0
    for r in rows:
        r["x"] = round(r["views"] / med, 2) if med else 0.0
        r["median"] = med
    return sorted([r for r in rows if r["x"] >= min_x and r["views"] >= min_views], key=lambda r: -r["x"])


def _rate(r, k):
    return r[k] / r["views"] if r["views"] else 0.0


def niche_numbers(allrows, outs):
    L = [r["duration"] for r in outs if r["duration"]]
    hours = Counter(time.gmtime(r["ts"]).tm_hour for r in outs if r["ts"])
    days = Counter(time.strftime("%a", time.gmtime(r["ts"])) for r in outs if r["ts"])
    tags = Counter(t for r in outs for t in r["hashtags"] if t not in STOP)
    words = Counter(w for r in outs for w in re.findall(r"[a-zA-ZÀ-ɏ0-9]{3,}", re.sub(r"#\S+", " ", r["title"].lower()))
                    if w not in STOP)
    per_creator = {}
    for r in allrows:
        per_creator.setdefault(r["creator"], []).append(r["ts"])
    cad = {}
    for c, ts in per_creator.items():
        ts = sorted(t for t in ts if t)
        if len(ts) >= 5 and ts[-1] - ts[0] >= 2 * 86400:     # a cadence needs a few posts over a few days
            cad[c] = round((len(ts) - 1) / ((ts[-1] - ts[0]) / 604800), 1)
    med = lambda k, rows: round(st.median([_rate(r, k) for r in rows]) * 100, 2) if rows else 0.0
    return {
        "videos": len(allrows), "outliers": len(outs),
        "length": {"median": round(st.median(L), 1) if L else None, "p25": round(_q(L, .25), 1) if L else None,
                   "p75": round(_q(L, .75), 1) if L else None, "all_median": round(st.median([r["duration"] for r in allrows if r["duration"]]), 1)
                   if allrows else None},
        "rewards_share": round(sum(1 for x in L if x >= 60) / len(L), 2) if L else 0.0,
        "rates_pct": {"outliers": {k: med(k, outs) for k in ("likes", "comments", "shares", "saves")},
                      "all": {k: med(k, allrows) for k in ("likes", "comments", "shares", "saves")}},
        "posts_per_week": cad, "best_hours_utc": [h for h, _ in hours.most_common(4)], "best_days": [d for d, _ in days.most_common(3)],
        "hashtags": [t for t, _ in tags.most_common(12)], "title_words": [w for w, _ in words.most_common(15)],
    }


def scan(handles, topic=None, n=60, slug=None, min_x=3.0, quiet=False):
    allrows, outs, per = [], [], {}
    for h in handles:
        rows = TD.profile(h, n, quiet=quiet)
        o = outliers(rows, min_x)
        if len(rows) < 6:
            print(f"[tiktok-niche] @{TD.handle_of(h)}: only {len(rows)} videos - its median is weak")
        per[TD.handle_of(h)] = {"videos": len(rows), "median_views": rows[0]["median"] if rows else 0, "outliers": len(o)}
        allrows += rows; outs += o
    if not outs and allrows:                     # nobody beat their own median x3: take each creator's top 15 % so lengths stay measured
        for h in per:
            rs = sorted([r for r in allrows if r["creator"] == h], key=lambda r: -r.get("x", 0))
            outs += rs[:max(1, len(rs) * 15 // 100)]
        print(f"[tiktok-niche] no {min_x}x outliers - using each creator's top 15 % instead (say so in the report)")
    # what the outliers ARE: a video or a photo carousel (Photo Mode) - the top 12 are opened once (cached)
    for r in sorted(outs, key=lambda r: -r["x"])[:12]:
        try:
            r["kind"] = TD.kind(r["url"])
        except Exception:
            r["kind"] = "unknown"
    checked = [r for r in outs if r.get("kind") in ("video", "photo")]
    photo_share = round(sum(r["kind"] == "photo" for r in checked) / len(checked), 2) if checked else 0.0
    vids = [r for r in outs if r.get("kind") != "photo"]
    N = niche_numbers(allrows, vids or outs)
    N["photo_share"] = photo_share; N["checked_kinds"] = len(checked)
    N.update({"topic": topic, "creators": per, "min_x": min_x, "at": time.strftime("%Y-%m-%d %H:%M"),
              "top": [{k: r.get(k) for k in ("url", "creator", "title", "duration", "views", "x", "saves", "shares", "kind")} for r in
                      sorted(outs, key=lambda r: -r["x"])[:15]]})
    run = time.strftime("%Y%m%d-%H%M") + "_" + re.sub(r"[^a-z0-9]+", "-", (topic or "-".join(per))[:40].lower()).strip("-")
    d = os.path.join(LIB, "niche", run); os.makedirs(d, exist_ok=True)
    json.dump(N, open(os.path.join(d, "report.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    md = report_md(N)
    open(os.path.join(d, "report.md"), "w", encoding="utf-8").write(md)
    print(md)
    print(f"[tiktok-niche] {os.path.relpath(d, ROOT)}")
    if slug:
        write_target(slug, N, os.path.relpath(os.path.join(d, "report.json"), ROOT))
    return N


def report_md(N):
    L = N["length"]
    R = N["rates_pct"]
    lines = [f"# TikTok niche{(': ' + N['topic']) if N.get('topic') else ''} ({N['at']})",
             f"{N['videos']} videos of {len(N['creators'])} creators, {N['outliers']} outliers (>= {N['min_x']}x the creator's median)", "",
             f"LENGTH   outliers: median {L['median']} s (middle half {L['p25']}-{L['p75']} s); all videos {L['all_median']} s",
             f"REWARDS  {int(N['rewards_share'] * 100)} % of the outliers run >= 60 s (TikTok Creator Rewards pays only >= 1 min)",
             f"FORMAT   {int(N.get('photo_share', 0) * 100)} % of the {N.get('checked_kinds', 0)} top outliers checked are PHOTO carousels "
             "(Photo Mode: pictures on a sound - reach, but never Creator Rewards); length / rewards above count videos only",
             f"RATES    outliers: saves {R['outliers']['saves']} %, shares {R['outliers']['shares']} %, comments {R['outliers']['comments']} %, "
             f"likes {R['outliers']['likes']} %  (all: saves {R['all']['saves']} %, shares {R['all']['shares']} %)",
             f"POSTING  per week: " + ", ".join(f"@{c} {v}" for c, v in N["posts_per_week"].items()) +
             f"; outliers posted at {', '.join(f'{h}h' for h in N['best_hours_utc'])} UTC, {', '.join(N['best_days'])}",
             f"HASHTAGS {' '.join('#' + t for t in N['hashtags'][:10])}",
             f"WORDS    {', '.join(N['title_words'][:12])}", "", "TOP OUTLIERS"]
    for r in N["top"][:10]:
        lines.append(f"  {r['x']:>5}x {r['views']:>11,} {r['duration']:>4.0f}s {(r.get('kind') or '?')[:5]:<5} @{r['creator']}: "
                     f"{r['title'][:64]}  {r['url']}")
    return "\n".join(lines)


def write_target(slug, N, src):
    from studio.shorts import P, jl
    os.makedirs(P(slug), exist_ok=True)
    p = P(slug, "shorts.json"); cfg = jl(p, {}) or {}
    L = N["length"]
    rewards = N["rewards_share"] >= 0.5
    tgt = L["median"]
    if rewards and tgt and tgt < 61:
        tgt = 61.0                                 # the niche's outliers mostly pass 1 min: land past it, not on it
    cfg.update({"platform": "tiktok", "target_s": tgt, "target_from": f"TikTok niche: {N['outliers']} outliers of "
                + ", ".join("@" + c for c in N["creators"]) + f" (middle half {L['p25']}-{L['p75']} s)", "tiktok_niche": src,
                "tiktok_rewards": rewards, "tiktok_tags": ["#" + t for t in N["hashtags"][:4]]})
    json.dump(cfg, open(p, "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    print(f"[tiktok-niche] projects/{slug}/shorts.json: target {tgt} s, rewards {'ON (>= 61 s)' if rewards else 'off (the niche wins shorter)'}")


def reap(handle, top=5, slug=None, transcribe=True, n=60):
    from studio import shorts as S
    h = TD.handle_of(handle)
    rows = TD.profile(h, n)
    ranked = outliers(rows, 2.0)
    ranked += [r for r in sorted(rows, key=lambda r: -r["views"]) if r not in ranked]   # few outliers: then the next most viewed
    outs, photos = [], 0
    for r in ranked:                                 # videos only: a photo carousel has no cuts / motion to measure
        if len(outs) >= top:
            break
        if TD.kind(r["url"]) == "photo":
            photos += 1; continue
        outs.append(r)
    if photos:
        print(f"[tiktok-reap] @{h}: {photos} of its top posts are PHOTO carousels (Photo Mode) - skipped; " +
              ("ITS FORMAT IS PHOTO POSTS: a slideshow, not a short" if not outs else "measuring its videos"))
    d = os.path.join(LIB, "reap", h); os.makedirs(d, exist_ok=True)
    vids = []
    for r in outs:
        f = os.path.join(d, f"{r['id']}.mp4")
        if not os.path.isfile(f) and not TD.download(r["url"], f):
            print(f"[tiktok-reap] download failed: {r['url']}"); continue
        an = S.clip_analysis(f)
        mo = an["motion"]; lo = an["loud"]
        v = {"url": r["url"], "views": r["views"], "x": r.get("x"), "duration": an["duration"], "cuts": len(an["cuts"]),
             "cuts_per_min": round(len(an["cuts"]) / an["duration"] * 60, 1) if an["duration"] else 0,
             "first_cut": an["cuts"][0] if an["cuts"] else None, "motion_s1": round(sum(mo[:2]) / 2, 2) if mo else 0,
             "motion_avg": round(sum(mo) / len(mo), 2) if mo else 0, "loud_s1": max(lo[:2]) if lo else -60, "file": os.path.relpath(f, ROOT)}
        vids.append(v)
    if transcribe and vids:
        try:
            W = S._whisper_words([os.path.join(ROOT, v["file"]) for v in vids])
            for v in vids:
                ws = (W.get(os.path.join(ROOT, v["file"])) or {}).get("words") or []
                v["words"] = len(ws)
                v["wps"] = round(len(ws) / max(1e-6, (ws[-1]["e"] - ws[0]["s"])), 2) if len(ws) > 3 else 0
                v["hook"] = " ".join(w["w"] for w in ws if w["s"] < 3.0)
                v["first_word"] = round(ws[0]["s"], 2) if ws else None
        except Exception as e:
            print(f"[tiktok-reap] transcript skipped: {e}")
    if not vids:
        sys.exit("[tiktok-reap] nothing downloaded")
    med = lambda k: round(st.median([v[k] for v in vids if v.get(k) not in (None, 0)]), 2) if any(v.get(k) for v in vids) else None
    style = {"creator": h, "videos": len(vids), "length_median": med("duration"), "cuts_per_min": med("cuts_per_min"),
             "first_cut": med("first_cut"), "motion_s1": med("motion_s1"), "motion_avg": med("motion_avg"), "wps": med("wps"),
             "first_word": med("first_word"), "hooks": [v.get("hook") for v in vids if v.get("hook")], "per_video": vids,
             "at": time.strftime("%Y-%m-%d %H:%M"), "note": "private reference: measured, never reused as footage"}
    json.dump(style, open(os.path.join(d, "style.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"[tiktok-reap] @{h}: {len(vids)} outliers measured - length {style['length_median']} s, {style['cuts_per_min']} cuts/min "
          f"(first at {style['first_cut']} s), {style['wps']} words/s, first word at {style['first_word']} s")
    for hk in style["hooks"][:5]:
        print(f"   hook: {hk}")
    if slug:
        from studio.shorts import P, jl
        p = P(slug, "shorts.json"); cfg = jl(p, {}) or {}
        cfg["platform"] = "tiktok"
        cfg["tiktok_style"] = {k: style[k] for k in ("creator", "length_median", "cuts_per_min", "first_cut", "wps", "first_word")}
        os.makedirs(P(slug), exist_ok=True)
        json.dump(cfg, open(p, "w", encoding="utf-8"), indent=1, ensure_ascii=False)
        print(f"[tiktok-reap] projects/{slug}/shorts.json tiktok_style written")
    return style


def main(argv=None):
    ap = argparse.ArgumentParser(prog="python -m studio.tiktok_niche", description=__doc__.split("\n")[0],
                                 formatter_class=argparse.RawDescriptionHelpFormatter, epilog=__doc__)
    sp = ap.add_subparsers(dest="cmd")
    a = sp.add_parser("scan"); a.add_argument("handles", nargs="+"); a.add_argument("--topic"); a.add_argument("--n", type=int, default=60)
    a.add_argument("--slug"); a.add_argument("--min-x", type=float, default=3.0)
    a = sp.add_parser("reap"); a.add_argument("handle"); a.add_argument("--top", type=int, default=5); a.add_argument("--slug")
    a.add_argument("--no-transcript", action="store_true")
    o = ap.parse_args(argv)
    if o.cmd == "scan":
        scan(o.handles, o.topic, o.n, o.slug, o.min_x)
    elif o.cmd == "reap":
        reap(o.handle, o.top, o.slug, not o.no_transcript)
    else:
        ap.print_help()


if __name__ == "__main__":
    from studio.progress import live_output
    live_output()
    main()
