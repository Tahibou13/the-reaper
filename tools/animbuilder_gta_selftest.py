"""The Animation Builder with the GTA devices of 2026-11-08 (the two were built side by side and met in the merge): what hf_build /
plan_gemini read off a template function (user_styles.CATALOG_ATTRS: hold_after, hold_max, hand_only, text_params) must reach a
builder style's wrappers, the picks and the owner's publish dry run. Pure Python, read-only: the shipped public.json and the
packs' theme.py - nothing written, no render, no network.

  .venv\\Scripts\\python.exe tools\\animbuilder_gta_selftest.py      -> "ALL OK (N checks)" or the failed checks (exit 1)

What it checks (the 2026-11-08 merge review found each one broken):
1. gta_guide_flow's "nodes" are labels (text_params), not a picture list: its pick has a planner line and no "hand" (it went
   hand-only, so no planner ever used it);
2. gta_reveal_recreate (fn.hand_only: its recreation render is made first) is hand plans only - no planner line, a "hand" note;
   gta_reveal_cards stays hand-only (its shot ids);
3. every wrapper carries its source's CATALOG_ATTRS (hold_max 6 s on the like / subscribe click - without it a held click stayed
   on through 13 cuts; hold_after 0.55 / hold_max 9 on the picture cards; hand_only; text_params), and none it does not have;
4. plan_gemini.check_template drops a builder wrapper of a hand-plan template from an automatic plan, as it drops the source;
5. publish's dry-run recorder keeps a template's attributes (Reveal Radar's demo reads gta_reveal_cards.hold_after - its dry run
   failed with AttributeError, so its animations had no preview window);
6. a text parameter keeps its value in the live sample / reel (the flow's icons got a stock picture's path) and the card of a
   plannable animation is not "Console only" (animkinds.pics), while a hand-plan one is.
The last check of 5 and of 6 read the shipped public.json: after a change, the owner re-runs `animbuilder publish --owner` in main.
"""
import json, os, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from studio import animtext as T, animbuilder_rt as RT, animindex as I, styles as S, user_styles as U   # noqa: E402

N, BAD = [0], []


def ok(cond, what):
    N[0] += 1
    print(("ok   " if cond else "FAIL ") + what)
    if not cond:
        BAD.append(what)


pub = json.load(open(os.path.join(ROOT, "library", "animbuilder", "public.json"), encoding="utf-8"))
A = pub["animations"]
av = {e["id"]: e for e in S.available()}
NEW = ("gta_guide:gta_guide_wanted", "gta_guide:gta_guide_meter", "gta_guide:gta_guide_phone", "gta_guide:gta_guide_flow",
       "gta_countdown:gta_countdown_deck", "gta_countdown:gta_countdown_cta", "gta_atlas:gta_atlas_radar",
       "gta_reveal:gta_reveal_cards", "gta_reveal:gta_reveal_recreate", "gta_recap:gta_recap_gametag")
print("0. the shipped public.json")
ok(all(k in A for k in NEW), f"it lists the 10 GTA devices of 2026-11-08 ({sum(k in A for k in NEW)} of 10)")

taken, P, W, SRC = set(), {}, {}, {}
for k in NEW:
    if k not in A:
        continue
    P[k] = T.pick_record(dict(A[k], key=k), "ab_gtatest", taken, style_entry=av.get(k.split(":")[0]))
    SRC[k] = RT.source(P[k])
    W[k] = RT._wrap("ab_gtatest", P[k], SRC[k])

print("1. text params are no pictures")
f = P.get("gta_guide:gta_guide_flow") or {}
ok(not f.get("hand") and f.get("line") and '"nodes"' in f["line"],
   f"gta_guide_flow: a planner line with its nodes, no hand note (hand={f.get('hand')})")
print("2. hand-plan templates stay out of the planner text")
for k in ("gta_reveal:gta_reveal_recreate", "gta_reveal:gta_reveal_cards"):
    p = P.get(k) or {}
    ok(p.get("hand") and not p.get("line"), f"{k.split(':')[1]}: hand plans only (hand={p.get('hand')}, line empty)")
ok(all(P[k].get("line") and not P[k].get("hand") for k in P if k.split(":")[1] not in
       ("gta_reveal_recreate", "gta_reveal_cards")), "the 8 others each have a planner line and no hand note")

print("3. the wrappers carry what hf_build / plan_gemini read")
for k, w in W.items():
    src = SRC[k]
    want = {a: getattr(src, a) for a in U.CATALOG_ATTRS if src is not None and hasattr(src, a)}
    got = {a: getattr(w, a) for a in U.CATALOG_ATTRS if hasattr(w, a)}
    ok(got == want, f"{k.split(':')[1]}: wrapper {got or '{}'} = source {want or '{}'}")
cta = W.get("gta_countdown:gta_countdown_cta")
ok(cta is not None and getattr(cta, "hold_max", None) == 6.0, "the like / subscribe click keeps its 6 s limit (hold_max)")
cards = W.get("gta_reveal:gta_reveal_cards")
ok(cards is not None and (getattr(cards, "hold_after", None), getattr(cards, "hold_max", None)) == (0.55, 9.0),
   "the picture cards keep their exit (hold_after 0.55) and their limit (hold_max 9)")

print("4. plan_gemini drops a hand-plan wrapper from an automatic plan")
from studio import motion as M, plan_gemini as PG                 # noqa: E402
rec = W.get("gta_reveal:gta_reveal_recreate")
notes = []
if rec is not None:
    had = hasattr(M, rec.__name__)
    setattr(M, rec.__name__, rec)
    try:
        r = PG.check_template({"type": rec.__name__, "what": "the heist"}, {"id": "ab_gtatest"}, 12.0,
                              lambda kind, msg: notes.append(msg), utpl=(rec.__name__,))
    finally:
        if not had:
            delattr(M, rec.__name__)
    ok(r == (None, None) and any("hand-plan template" in n for n in notes),
       f"the builder's recreation is dropped like the source ({r}, {notes[:1]})")
else:
    ok(False, "the recreation wrapper exists")

print("5. publish's dry-run recorder keeps a template's attributes")
src = SRC.get("gta_reveal:gta_reveal_cards")
w5 = I._Rec([src]).wrap(src) if src is not None else None
ok(w5 is not None and getattr(w5, "hold_after", None) == 0.55 and getattr(w5, "hand_only", None) is True
   and getattr(w5, "__wrapped__", None) is src, "the recorded gta_reveal_cards still has hold_after / hand_only (and wraps the source)")
win = (A.get("gta_reveal:gta_reveal_cards") or {}).get("win")
ok(bool(win), f"the shipped public.json gives the picture cards a preview window ({win})")

print("6. a text parameter keeps its value in the live sample / reel, and its card is not 'Console only'")
from studio import animkinds as K                                  # noqa: E402
fl = "gta_guide:gta_guide_flow"
smp = T.sample_args(dict(A[fl], key=fl), SRC[fl]) if fl in SRC else {}
nodes = smp.get("nodes")
ok(isinstance(nodes, list) and nodes and all(isinstance(n, list) and n and n[0] not in ("<still>", "<clip>") for n in nodes)
   and not any(isinstance(x, str) and ("<still>" in x or "<clip>" in x) for n in nodes for x in n),
   f"the flow's sample nodes are its labels + icons, never stock pictures ({str(nodes)[:90]}) - its icons got a picture path")
ok(SRC.get(fl) is not None and K.pics(SRC[fl]) is False, "the flow's card is plannable (no 'Console only': its nodes are labels)")
ok(all(K.pics(SRC[k]) is True for k in ("gta_reveal:gta_reveal_cards", "gta_reveal:gta_reveal_recreate") if SRC.get(k) is not None),
   "the picture cards and the recreation are 'Console only' (hand plans)")
ok((A.get(fl) or {}).get("pics") is False and (A.get("gta_reveal:gta_reveal_recreate") or {}).get("pics") is True,
   "the shipped public.json says the same (flow plannable, recreation console only)")

print(f"\n{'ALL OK' if not BAD else f'{len(BAD)} FAILED'} ({N[0]} checks)")
sys.exit(1 if BAD else 0)
