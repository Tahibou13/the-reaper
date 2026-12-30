# The Reaper (Auto B-Roll Studio) - (c) 2026 Papa Tahibou TALL, Griovo. Proprietary software; see LICENSE.
"""The TikTok REVIEW AGENT (2026-12-15, the owner: "vérifie plusieurs fois et intègre un agent qui raisonne"): a finished TikTok
short is checked by Claude agents that REASON, in several passes, before it may be called ready. Nothing is posted.

  python -m studio.tiktok_review <slug> [--model opus] [--brief]

  pass 1 SCRIPT   (no tools)  hook in the first second, every claim checkable (doubtful ones listed), story beats, no YouTube
                              call to action, length / pace against the niche's MEASURED numbers (tiktok_niche report + reap style),
                              caption + hashtags of out/tiktok.txt
  pass 2 PICTURE  (Read)      LOOKS at every frame of the sheet (pages of 40), the cuts and the thumbnail test: ANY nudity or
                              suggestive shot = FAIL, other platforms' logos / watermarks, burned-in foreign text, captions readable
                              and clear of TikTok's UI, the picture shows what each line says, third-party footage transformed
                              (our narration over it), never a raw repost
  pass 3 VERDICT  (no tools)  an adversarial last look: passes 1-2 + qc, the strongest case AGAINST posting, then PASS / FIX / FAIL
Every pass answers JSON {"verdict": "PASS"|"FIX"|"FAIL", "reasons": [...], "fixes": [...]}; READY = all three PASS for THIS render
(out/tiktok_review.json keeps the render's size + time; a new render needs a new review).
Runs through studio.headless (this PC's logged-in `claude`, never an API key). Without it, --brief (or the fallback) writes
out/tiktok_review_brief.md: the console's Claude runs the 3 passes with its Agent tool and saves the same JSON.
"""
import os as _yo, sys as _ys; _ys.path.insert(0, _yo.path.dirname(_yo.path.dirname(_yo.path.abspath(__file__))))  # licence: also when run by path
from yta_license import require as _yta_require; _yta_require()
import argparse, json, os, re, shutil, sys, tempfile, time
from studio import shorts as S

PASSES = ("script", "picture", "verdict")
RULES = """You review a TikTok short made by The Reaper before its owner posts it. Be strict and concrete; reason step by step
before deciding, but answer ONLY with one JSON object: {"verdict": "PASS"|"FIX"|"FAIL", "reasons": ["..."], "fixes": ["..."]}.
PASS = nothing to change. FIX = postable after the listed fixes. FAIL = must not be posted as it is.
Hard rules: no nudity and no suggestive shot, ever (FAIL). No YouTube call to action (subscribe / channel / bell / description).
Facts must be checkable: a doubtful or wrong claim is a FIX with the exact sentence. Third-party footage must be transformed by our
own narration / editing (TikTok removes reposts and pays only original content). Judge against the niche's MEASURED numbers given
below, not against general habits."""


def render_key(slug):
    f = S.P(slug, "out", "short.mp4")
    return {"size": os.path.getsize(f), "mtime": int(os.path.getmtime(f))} if os.path.isfile(f) else None


def status(slug):
    """-> (ready?, the saved review or None)"""
    r = S.jl(S.P(slug, "out", "tiktok_review.json"), None)
    ok = bool(r) and r.get("render") == render_key(slug) and r.get("verdict") == "PASS"
    return ok, r


def _niche(cfg):
    out = {}
    if cfg.get("tiktok_niche") and os.path.isfile(os.path.join(S.ROOT, cfg["tiktok_niche"])):
        N = json.load(open(os.path.join(S.ROOT, cfg["tiktok_niche"]), encoding="utf-8"))
        out = {k: N.get(k) for k in ("topic", "length", "rewards_share", "rates_pct", "hashtags", "title_words")}
        out["top_titles"] = [f"{t['x']}x {t['duration']:.0f}s {t['title'][:90]}" for t in (N.get("top") or [])[:8]]
    if cfg.get("tiktok_style"):
        out["reaped_style"] = cfg["tiktok_style"]
    out["target_s"] = cfg.get("target_s"); out["rewards_on"] = cfg.get("tiktok_rewards")
    return out or {"note": "no TikTok niche measured for this short (tiktok_niche scan --slug): say so as a FIX"}


def _timeline(slug, cfg):
    words = S.load_words(slug, cfg) if os.path.isfile(S.P(slug, "words.json")) else []
    if not words:
        return ""
    L, cur, t0 = [], [], None
    for w in words:
        if t0 is None:
            t0 = w["s"]
        cur.append(w["w"])
        if re.search(r"[.?!]$", w["w"]):
            L.append(f"{t0:6.2f}s  {' '.join(cur)}"); cur, t0 = [], None
    if cur:
        L.append(f"{t0:6.2f}s  {' '.join(cur)}")
    return "\n".join(L)


def _sheet_pages(slug, d):
    """out/sheet.jpg (10 frames a row, 0.5 s apart) -> pages of 4 rows in d; + cuts + thumb test"""
    from PIL import Image
    files = []
    sp = S.P(slug, "out", "sheet.jpg")
    if os.path.isfile(sp):
        im = Image.open(sp); rows = im.height // 400
        for k in range(0, rows, 4):
            f = os.path.join(d, f"sheet_{k // 4 + 1}.jpg")
            im.crop((0, k * 400, im.width, min(im.height, (k + 4) * 400))).save(f, quality=88); files.append(os.path.basename(f))
    cmp_ = S.jl(S.P(slug, "out", "compare.json"), {}) or {}
    ref = os.path.join(S.ROOT, cmp_.get("ref_sheet") or "-")
    if os.path.isfile(ref):
        shutil.copy2(ref, os.path.join(d, "ref_breakouts.jpg")); files.append("ref_breakouts.jpg")
    for n in ("cuts.jpg", "thumb_test.jpg"):
        if os.path.isfile(S.P(slug, "out", n)):
            shutil.copy2(S.P(slug, "out", n), os.path.join(d, n)); files.append(n)
    return files


def prompts(slug, img_dir=None):
    cfg = S.merged_cfg(S.jl(S.P(slug, "shorts.json"), {}) or {})
    qc = S.jl(S.P(slug, "out", "qc.json"), {}) or {}
    base = slug[:-len("_tiktok")] if slug.endswith("_tiktok") else slug
    cap = ""
    for f in (S.P(slug, "out", "tiktok.txt"), S.P(base, "out", "tiktok.txt")):
        if os.path.isfile(f):
            cap = open(f, encoding="utf-8").read(); break
    niche = json.dumps(_niche(cfg), ensure_ascii=False, indent=1)
    tl = _timeline(slug, cfg)
    dur = qc.get("duration")
    cmp_ = S.jl(S.P(slug, "out", "compare.json"), {}) or {}
    bench = ("EDIT + FOOTAGE vs the niche's BREAKOUT shorts (same measures; gaps = ours outside their middle half; main = this "
             "short's platform):\n" + json.dumps({"ours": cmp_.get("ours"), "medians": cmp_.get("medians"), "gaps": cmp_.get("gaps"),
                                                  "NOT_COMPARED_too_few_refs": cmp_.get("too_few_refs")},
                                                  ensure_ascii=False) if cmp_ else
             "EDIT vs BREAKOUTS: not measured (python -m studio.tiktok_bench bench + compare) - say so as a FIX")
    common = (f"{RULES}\n\nNICHE (measured on TikTok):\n{niche}\n\nSHORT: {dur} s, format {cfg.get('format')}, title "
              f"\"{cfg.get('title') or ''}\"\nSCRIPT (script.txt, exact punctuation):\n{S._script_text(slug)}\n"
              f"\nVOICE TIMELINE (start time of each spoken sentence; the voice engine drops punctuation here - judge spelling / "
              f"punctuation on script.txt above):\n{tl}\n\n{bench}\n")
    p1 = (common + f"\nTIKTOK CAPTION (out/tiktok.txt):\n{cap or '(none yet)'}\n\nPASS 1 - SCRIPT. Check: the hook lands in the first "
          "second and names the subject; a turn at least every ~10 s; the payoff comes late; every factual claim (list each doubtful "
          "one with why); no YouTube call to action; length and words/s against the niche's measured length / reaped style (and "
          ">= 61 s when rewards_on is true); the caption hook + 3-5 hashtags fit the niche's hashtags. JSON only.")
    imgs = ", ".join(_sheet_pages(slug, img_dir)) if img_dir else "(images listed in the brief)"
    p2 = (common + f"\nPASS 2 - PICTURE. Read EVERY image in your working folder ({imgs}): sheet_N.jpg = the short every 0.5 s "
          "(time printed in yellow on each frame), cuts.jpg = 2 frames each side of every cut, thumb_test.jpg = frame 0 and 1 s. "
          "Check each frame: ANY nudity, underwear focus or sexualised / suggestive pose = FAIL (give the time); logos or watermarks "
          "of TikTok / YouTube / other creators; burned-in foreign subtitles; captions readable and above the bottom ~25 % and left "
          "of the right ~180 px (TikTok's UI); the picture shows what the script says at that time; black / frozen / stray frames; "
          "third-party footage carried by our narration, not a raw repost. THEN compare with ref_breakouts.jpg (if present: the first "
          "0 / 0.5 / 1 / 2 / 4 s of the niche's breakout shorts, one row each): their caption style (size, colour, words per screen, "
          "position), effects (zooms, shakes, flashes, emojis, arrows), opening shot and footage quality vs ours - name each concrete "
          "difference that likely costs views, with the numbers of the EDIT block. JSON only.")
    p3 = (common + f"\nQC (automatic checks): {json.dumps({k: qc.get(k) for k in ('problems', 'warnings')}, ensure_ascii=False)}\n"
          "PASS 1 SCRIPT said: {P1}\nPASS 2 PICTURE said: {P2}\n\nPASS 3 - VERDICT. Argue the strongest case AGAINST posting this "
          "on TikTok today (removal risk, a false fact, weak hook versus the niche's top outliers, a nudity doubt, an off-niche length). "
          "Then decide: PASS only if no real problem is left. Merge the fixes of passes 1-2 that still stand, and ADD your own ranked "
          "improvements (biggest expected gain first) from the EDIT gaps - do not wait for the owner to suggest them. JSON only.")
    return p1, p2, p3


def _json(text):
    m = re.search(r"\{.*\}", text or "", re.S)
    try:
        d = json.loads(m.group(0)) if m else {}
    except ValueError:
        d = {}
    v = str(d.get("verdict") or "").upper()
    return {"verdict": v if v in ("PASS", "FIX", "FAIL") else "FAIL", "reasons": d.get("reasons") or ([] if m else ["no JSON answer"]),
            "fixes": d.get("fixes") or []}


def brief(slug):
    if (S.jl(S.P(slug, "shorts.json"), {}) or {}).get("bench"):
        from studio import tiktok_bench as TB
        TB.compare(slug)
    d = S.P(slug, "out", "tiktok_review_imgs"); os.makedirs(d, exist_ok=True)
    p1, p2, p3 = prompts(slug, d)
    f = S.P(slug, "out", "tiktok_review_brief.md")
    open(f, "w", encoding="utf-8").write(
        f"# TikTok review brief - {slug}\nRun 3 agents in order (pass 2 must Read the images in {d}), then save "
        f"out/tiktok_review.json as {{\"render\": {json.dumps(render_key(slug))}, \"passes\": {{\"script\": ..., \"picture\": ..., "
        f"\"verdict\": ...}}, \"verdict\": <pass 3's verdict>}}.\n\n## PASS 1\n{p1}\n\n## PASS 2 (images: {d})\n{p2}\n\n## PASS 3\n{p3}\n")
    print(f"[tiktok-review] brief: {f}")
    return f


def review(slug, model="opus", force_brief=False):
    from studio import headless as H
    if not render_key(slug):
        sys.exit(f"[tiktok-review] no projects/{slug}/out/short.mp4 - make it first")
    if force_brief or not H.available(ask=True):
        brief(slug)
        print("TIKTOK REVIEW: PENDING - headless Claude is not usable here: run the 3 passes of the brief with the Agent tool")
        return None
    if (S.jl(S.P(slug, "shorts.json"), {}) or {}).get("bench"):  # the edit measured against the breakouts, for THIS render
        from studio import tiktok_bench as TB
        TB.compare(slug)
    d = tempfile.mkdtemp(prefix="ttreview_")
    try:
        p1, p2, p3 = prompts(slug, d)
        res = {}
        print(f"[tiktok-review] pass 1/3 script ({model})"); res["script"] = _json(H.run(p1, model=model, count={"slug": slug, "step": "tiktok_review"}))
        print(f"[tiktok-review] pass 2/3 picture ({model}, reads {len(os.listdir(d))} images)")
        res["picture"] = _json(H.run(p2, cwd=d, tools="Read", model=model, count={"slug": slug, "step": "tiktok_review"}))
        p3 = p3.replace("{P1}", json.dumps(res["script"], ensure_ascii=False)).replace("{P2}", json.dumps(res["picture"], ensure_ascii=False))
        print(f"[tiktok-review] pass 3/3 verdict ({model})"); res["verdict"] = _json(H.run(p3, model=model, count={"slug": slug, "step": "tiktok_review"}))
    finally:
        shutil.rmtree(d, ignore_errors=True)
    worst = "FAIL" if any(r["verdict"] == "FAIL" for r in res.values()) else \
            "FIX" if any(r["verdict"] == "FIX" for r in res.values()) else "PASS"
    out = {"render": render_key(slug), "at": time.strftime("%Y-%m-%d %H:%M"), "model": model, "passes": res, "verdict": worst}
    json.dump(out, open(S.P(slug, "out", "tiktok_review.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    for k, r in res.items():
        print(f"[tiktok-review] {k:<8} {r['verdict']}")
        for x in r["reasons"][:6]:
            print(f"     - {x}")
        for x in r["fixes"][:6]:
            print(f"     FIX {x}")
    print(f"TIKTOK REVIEW: {worst}")
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(prog="python -m studio.tiktok_review", description=__doc__.split("\n")[0],
                                 formatter_class=argparse.RawDescriptionHelpFormatter, epilog=__doc__)
    ap.add_argument("slug"); ap.add_argument("--model", default="opus"); ap.add_argument("--brief", action="store_true")
    o = ap.parse_args(argv)
    r = review(o.slug, o.model, o.brief)
    sys.exit(0 if r and r["verdict"] == "PASS" else 1)


if __name__ == "__main__":
    from studio.progress import live_output
    live_output()
    main()
