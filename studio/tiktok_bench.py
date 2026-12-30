# The Reaper (Auto B-Roll Studio) - (c) 2026 Papa Tahibou TALL, Griovo. Proprietary software; see LICENSE.
"""BENCHMARK of the niche's breakout shorts (2026-12-15, the owner: "le style de montage aussi ainsi que les footage, compare le
aux shorts qui percent" + "téléchargez beaucoup de vidéos de notre niche ... toujours refaire les comparaisons et proposer des
améliorations"): the SAME measures on the niche's outliers (TikTok + YouTube Shorts) and on OUR render, then the gaps.

  python -m studio.tiktok_bench bench <name> [--tt @a @b ...] [--yt "<query>"] [--n 10] [--words]
        downloads the outliers (TikTok: >= 2x the creator's median, videos only; YouTube Shorts: studio.shorts find, best score)
        as PRIVATE references (library/tiktok/bench/<name>/, never footage) and measures each: length, cuts / min, first cut,
        median shot length, motion of second 1 + overall, loudness of second 1 + overall, (--words: words / s, first word).
        -> library/tiktok/bench/<name>.json (per video + the medians per platform) + ref_sheet.jpg (their first seconds)
  python -m studio.tiktok_bench compare <slug> [--bench <name>]
        OUR out/short.mp4 measured the same way vs the bench medians -> the gaps + what to change (out/compare.json);
        studio.tiktok_review gives this to its reasoning agents. shorts.json "bench" remembers the name.
Run it again whenever the niche moves: cached downloads are reused, new outliers are added.
"""
import os as _yo, sys as _ys; _ys.path.insert(0, _yo.path.dirname(_yo.path.dirname(_yo.path.abspath(__file__))))  # licence: also when run by path
from yta_license import require as _yta_require; _yta_require()
import argparse, json, os, re, statistics as st, subprocess, sys, time
from studio import tiktok_data as TD

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BENCH = os.path.join(ROOT, "library", "tiktok", "bench")
KEYS = ("duration", "cuts_per_min", "first_cut", "shot_median", "motion_s1", "motion_avg", "loud_s1", "loud_avg", "wps", "first_word")


def measure(path, words=None):
    """the edit's numbers of one video (the same for theirs and ours)"""
    from studio import shorts as S
    an = S.clip_analysis(path)
    d = an["duration"] or 0.0
    cuts = [c for c in an["cuts"] if 0.2 < c < d - 0.2]
    b = [0.0] + cuts + [d]
    shots = [y - x for x, y in zip(b, b[1:]) if y > x]
    mo, lo = an["motion"], [x for x in an["loud"] if x > -59]
    m = {"duration": round(d, 1), "cuts_per_min": round(len(cuts) / d * 60, 1) if d else 0.0,
         "first_cut": round(cuts[0], 2) if cuts else round(d, 2), "shot_median": round(st.median(shots), 2) if shots else round(d, 2),
         "motion_s1": round(sum(mo[:2]) / max(1, len(mo[:2])), 2), "motion_avg": round(sum(mo) / max(1, len(mo)), 2),
         "loud_s1": max(an["loud"][:2]) if an["loud"] else -60.0, "loud_avg": round(st.median(lo), 1) if lo else -60.0}
    if words:
        m["wps"] = round(len(words) / max(1e-6, words[-1]["e"] - words[0]["s"]), 2) if len(words) > 3 else 0.0
        m["first_word"] = round(words[0]["s"], 2)
    return m


def _med(rows, k):
    xs = [r[k] for r in rows if isinstance(r.get(k), (int, float))]
    return round(st.median(xs), 2) if xs else None


def _tt_refs(handles, n):
    from studio.tiktok_niche import outliers
    refs = []
    for h in handles:
        rows = TD.profile(h, 60)
        ranked = outliers(rows, 2.0) or sorted(rows, key=lambda r: -r["views"])[:3]
        for r in ranked:
            if len([x for x in refs if x["creator"] == r["creator"]]) >= max(2, n // max(1, len(handles))):
                break
            if TD.kind(r["url"]) == "video":
                refs.append({"platform": "tiktok", "url": r["url"], "creator": r["creator"], "views": r["views"], "x": r.get("x"),
                             "title": r["title"][:90], "id": "tt_" + r["id"]})
    return refs[:n]


def _yt_refs(query, n):
    from studio import shorts as S
    rows = S.find(query, quiet=True) or []
    rows = [e for e in rows if (e.get("duration") or 0) <= 75]
    rows.sort(key=lambda e: -((e.get("score") or 0) * 1e9 + (e.get("view_count") or 0)))
    return [{"platform": "youtube", "url": e["url"], "creator": e.get("channel"), "views": e.get("view_count"),
             "title": (e.get("title") or "")[:90], "id": "yt_" + re.sub(r"\W", "", e["url"].rstrip("/").split("/")[-1])[-11:]}
            for e in rows[:n]]


def _download(ref, d):
    f = os.path.join(d, ref["id"] + ".mp4")
    if os.path.isfile(f):
        return f
    try:
        if ref["platform"] == "tiktok":
            return TD.download(ref["url"], f)
        from studio import linkdl
        linkdl.download(ref["url"], f, max_h=720, max_s=200)
        return f if os.path.isfile(f) else None
    except Exception as e:
        print(f"[bench] skip {ref['url']}: {str(e)[:120]}")
        return None


def ref_sheet(rows, out, per=4):
    """the first seconds of the best references (0, 0.5, 1, 2, 4 s) - what a breakout opening LOOKS like, for the review agent"""
    from PIL import Image
    pick = []
    for plat in ("tiktok", "youtube"):
        pick += [r for r in sorted(rows, key=lambda r: -(r.get("views") or 0)) if r["platform"] == plat and r.get("file")][:per]
    if not pick:
        return None
    ts = (0.0, 0.5, 1.0, 2.0, 4.0)
    W_, H_ = 162, 288
    S_ = Image.new("RGB", (len(ts) * W_, len(pick) * H_), "#111")
    for i, r in enumerate(pick):
        for j, t in enumerate(ts):
            tmp = out + f".{i}_{j}.jpg"
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(t), "-i", os.path.join(ROOT, r["file"]), "-frames:v", "1", "-vf",
                            f"scale={W_}:{H_}:force_original_aspect_ratio=decrease,pad={W_}:{H_}:(ow-iw)/2:(oh-ih)/2", tmp])
            if os.path.isfile(tmp):
                S_.paste(Image.open(tmp), (j * W_, i * H_)); os.remove(tmp)
    S_.save(out, quality=85)
    return out


def bench(name, tt=None, yt=None, n=10, words=False):
    d = os.path.join(BENCH, name); os.makedirs(d, exist_ok=True)
    jf = os.path.join(BENCH, f"{name}.json")
    old = {r["id"]: r for r in (json.load(open(jf, encoding="utf-8")).get("videos") if os.path.isfile(jf) else [])}
    refs = (_tt_refs(tt, n) if tt else []) + (_yt_refs(yt, n) if yt else [])
    rows = list(old.values())
    W = {}
    new = [r for r in refs if r["id"] not in old]
    for r in new:
        f = _download(r, d)
        if f:
            r["file"] = os.path.relpath(f, ROOT); rows.append(r)
    if words and new:
        try:
            from studio import shorts as S
            W = S._whisper_words([os.path.join(ROOT, r["file"]) for r in new if r.get("file")])
        except Exception as e:
            print(f"[bench] words skipped: {e}")
    for r in rows:
        if r.get("file") and "m" not in r:
            r["m"] = measure(os.path.join(ROOT, r["file"]), (W.get(os.path.join(ROOT, r["file"])) or {}).get("words"))
    rows = [r for r in rows if r.get("m")]
    med = {}
    for plat in ("tiktok", "youtube"):
        rs = [r["m"] for r in rows if r["platform"] == plat]
        if rs:
            med[plat] = {"videos": len(rs), **{k: _med(rs, k) for k in KEYS}}
    out = {"name": name, "at": time.strftime("%Y-%m-%d %H:%M"), "tt": tt, "yt": yt, "medians": med, "videos": rows,
           "note": "private references: measured, never reused as footage"}
    json.dump(out, open(jf, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    sh = ref_sheet(rows, os.path.join(d, "ref_sheet.jpg"))
    for plat, m in med.items():
        print(f"[bench] {name} {plat:<7} {m['videos']} videos: length {m['duration']} s, {m['cuts_per_min']} cuts/min (first {m['first_cut']} s, "
              f"shot {m['shot_median']} s), motion s1 {m['motion_s1']} / avg {m['motion_avg']}, loud s1 {m['loud_s1']} dB, "
              f"wps {m['wps']}")
    print(f"[bench] {jf}" + (f"\n[bench] {sh}" if sh else ""))
    return out


# what to change when OUR number sits outside the references' range (direction, plain advice)
ADVICE = {"cuts_per_min": ("cut more often: a new shot every ~{v} s like the breakouts", "fewer cuts: hold shots ~{v} s"),
          "first_cut": ("first cut earlier: ~{v} s", "first cut later: ~{v} s"),
          "shot_median": ("shorter shots (~{v} s)", "longer shots (~{v} s)"),
          "motion_s1": ("open on a MOVING shot (second 1 is stiller than the breakouts)", None),
          "motion_avg": ("more movement overall (action shots, zooms, punch-ins)", None),
          "loud_s1": ("louder first second (sound starts at once)", None),
          "wps": ("speak faster (~{v} words/s)", "speak slower (~{v} words/s)"),
          "first_word": ("first word sooner (~{v} s)", None),
          "duration": ("longer (~{v} s)", "shorter (~{v} s)")}


def compare(slug, name=None):
    from studio import shorts as S
    cfg = S.jl(S.P(slug, "shorts.json"), {}) or {}
    name = name or cfg.get("bench")
    jf = os.path.join(BENCH, f"{name}.json") if name else None
    if not jf or not os.path.isfile(jf):
        print(f"[compare] no bench for {slug}: `python -m studio.tiktok_bench bench <name> --tt @a @b --yt \"<niche>\"` then "
              f"`compare {slug} --bench <name>`")
        return None
    B = json.load(open(jf, encoding="utf-8"))
    if name != cfg.get("bench"):
        cfg["bench"] = name; json.dump(cfg, open(S.P(slug, "shorts.json"), "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    words = S.load_words(slug, S.merged_cfg(cfg)) if os.path.isfile(S.P(slug, "words.json")) else None
    ours = measure(S.P(slug, "out", "short.mp4"), words)
    plat = "tiktok" if S.platform_of(cfg) == "tiktok" else "youtube"
    gaps = []
    for p, M in B["medians"].items():
        refs = [r["m"] for r in B["videos"] if r["platform"] == p]
        for k in KEYS:
            xs = sorted(r[k] for r in refs if isinstance(r.get(k), (int, float)))
            if len(xs) < 3 or not isinstance(ours.get(k), (int, float)):
                continue
            lo, hi, md = xs[len(xs) // 4], xs[(3 * len(xs)) // 4], M[k]
            if ours[k] < lo or ours[k] > hi:
                up = ours[k] < lo
                adv = ADVICE.get(k, (None, None))[0 if up else 1]
                if k == "cuts_per_min" and md:
                    v = round(60 / md, 1) if md else md
                else:
                    v = md
                gaps.append({"platform": p, "key": k, "ours": ours[k], "median": md, "middle_half": [lo, hi], "main": p == plat,
                             "advice": adv.format(v=v) if adv else None})
    out = {"slug": slug, "bench": name, "ours": ours, "medians": B["medians"], "gaps": gaps, "ref_sheet":
           os.path.relpath(os.path.join(BENCH, name, "ref_sheet.jpg"), ROOT), "at": time.strftime("%Y-%m-%d %H:%M")}
    json.dump(out, open(S.P(slug, "out", "compare.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"[compare] {slug} vs bench {name}: ours " + ", ".join(f"{k} {ours[k]}" for k in KEYS if k in ours))
    for g in sorted(gaps, key=lambda g: not g["main"]):
        print(f"   {'*' if g['main'] else ' '} {g['platform']:<7} {g['key']:<13} ours {g['ours']} vs median {g['median']} "
              f"(middle half {g['middle_half'][0]}-{g['middle_half'][1]})" + (f" -> {g['advice']}" if g["advice"] else ""))
    thin = {p: len([r for r in B["videos"] if r["platform"] == p]) for p in ("tiktok", "youtube")}
    thin = {p: n for p, n in thin.items() if n < 3}
    for p, n in thin.items():
        print(f"   {p}: only {n} reference video(s) - NOT compared (bench again: more creators / when YouTube lets this PC in)")
    out["too_few_refs"] = thin
    json.dump(out, open(S.P(slug, "out", "compare.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    if not gaps and len(thin) < 2:
        print("   every compared measure sits inside the breakouts' middle half")
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(prog="python -m studio.tiktok_bench", description=__doc__.split("\n")[0],
                                 formatter_class=argparse.RawDescriptionHelpFormatter, epilog=__doc__)
    sp = ap.add_subparsers(dest="cmd")
    a = sp.add_parser("bench"); a.add_argument("name"); a.add_argument("--tt", nargs="*", default=None); a.add_argument("--yt", default=None)
    a.add_argument("--n", type=int, default=10); a.add_argument("--words", action="store_true")
    a = sp.add_parser("compare"); a.add_argument("slug"); a.add_argument("--bench", default=None)
    o = ap.parse_args(argv)
    if o.cmd == "bench":
        bench(o.name, o.tt, o.yt, o.n, o.words)
    elif o.cmd == "compare":
        compare(o.slug, o.bench)
    else:
        ap.print_help()


if __name__ == "__main__":
    from studio.progress import live_output
    live_output()
    main()
