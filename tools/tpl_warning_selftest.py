"""Selftest: a style whose planner names none of its own templates is said, never silent (handoffs/2026-11-22-channel-workflow-test.md
item 4 - the owner's Signal had "planner": "": plan_gemini / plan_agents offered 0 of its templates and every video came out footage +
generic overlays only). Offline, fakes only: a fake house module and a fake member style; nothing of this PC's styles is changed.

    .venv\\Scripts\\python.exe tools\\tpl_warning_selftest.py      -> "ALL OK (N checks)"

  OWN      own_templates: a private house module's template functions (its TEMPLATES list empty, as Signal's), a member style's
           theme.py TEMPLATES; a built-in style, an Animation Builder style (its wrappers) and no style -> none
  WARN     tpl_warning: templates + an empty planner -> the [plan] WARNING line; the planner naming them -> none; plan_gemini's
           prepare (so plan_agents split) and plan_agents graphics say it
  REAPER   app.reaper check (so `done`) refuses a style whose planner names none of its TEMPLATES; naming one passes that check; an
           Animation Builder style never gets that refusal (studio/animbuilder.py check judges its planner)
"""
import os as _yo, sys as _ys; _ys.path.insert(0, _yo.path.dirname(_yo.path.dirname(_yo.path.abspath(__file__))))  # licence: also when run by path
from yta_license import require as _yta_require; _yta_require()
import inspect, os, sys, types  # noqa: E402

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
os.environ.setdefault("YTA_NO_AUTOPILOT", "1")
from studio import motion as M, plan_agents as PA, plan_gemini as PG, styles as S, user_styles as US  # noqa: E402

N = [0, 0]
HOUSE, SID, MID = "studio.motion_zz_selftest", "zzhouse", "zzm"
WARN = f"[plan] WARNING: style {SID} names no template in its planner text - its own graphics will not be used"


def ok(cond, what):
    N[0 if cond else 1] += 1
    print(("  ok   " if cond else "  FAIL ") + what, flush=True)


def tpl(name, module):
    def f(ctx, t0, dur, title="", **k):
        """a fake card"""
        return None
    f.__name__ = f.__qualname__ = name
    f.__module__ = module
    return f


def house(planner):
    """a private house module as Signal is one: its templates on studio.motion (import *), its TEMPLATES list empty, a STYLE dict"""
    mod = types.ModuleType(HOUSE)
    for n in ("zzh_card", "zzh_map"):
        f = tpl(n, HOUSE if n == "zzh_card" else HOUSE + "2")   # (Signal: its templates come from motion_signal2 / 3)
        setattr(mod, n, f)
        setattr(M, n, f)

    def helper(x, y):                                  # a helper the notes may name: never a template
        return x
    helper.__module__ = HOUSE
    mod.helper, mod.TEMPLATES = helper, []
    mod.STYLE = {"id": SID, "name": "ZZ House", "niche": "test", "planner": planner}
    sys.modules[HOUSE] = mod
    return dict(mod.STYLE)


def member(planner):
    """a member's reaped style: user_styles/<id>/theme.py with THEME / TEMPLATES / STYLE / demo (faked: never this PC's folder)"""
    mod = types.ModuleType("user_style_" + MID)
    f = tpl(MID + "_card", mod.__name__)
    setattr(M, f.__name__, f)
    mod.THEME, mod.TEMPLATES, mod.demo = {}, [f], (lambda: None)
    mod.STYLE = {"id": MID, "name": "ZZ Mine", "niche": "test", "tagline": "t", "description": "d", "templates": [f.__name__],
                 "plan": {}, "shot_len": 4, "planner": planner}
    return mod


def own():
    print("\n[OWN]")
    ok(PA.own_templates(house("")) == ["zzh_card", "zzh_map"],
       "a house module whose TEMPLATES list is empty (Signal): its template functions on studio.motion (its own files, a sibling "
       "module too), never a helper")
    b = S.STYLES[0]
    ok(PA.own_templates(b) == [] and PA.own_templates(None) == [] and PA.own_templates({}) == [],
       f"a built-in style ({b['id']}), no style: none (their notes give the JSON)")
    keep = US._ids, US._load
    try:
        mod = member("")
        US._ids = lambda: [MID]
        US._load = lambda sid: mod if sid == MID else None
        ok(PA.own_templates({"id": MID, "user": True, "planner": ""}) == [MID + "_card"], "a member's style: its theme.py TEMPLATES")
        ok(PA.own_templates({"id": MID, "user": False, "planner": ""}) == [MID + "_card"], "a style pack (user False): the same")
        ab = member("")                                # (the review: an Animation Builder style's TEMPLATES are its wrappers)
        ab.TEMPLATES[0]._ab_wrapper = True
        US._load = lambda sid: ab if sid == MID else None
        ok(PA.own_templates({"id": MID, "user": True, "planner": ""}) == [] and PA.tpl_warning({"id": MID, "planner": ""}) == "",
           "an Animation Builder style (its wrappers, _ab_wrapper): none, no warning - its own check names every live pick and "
           "forbids naming a hand pick")
    finally:
        US._ids, US._load = keep


def warn():
    print("\n[WARN]")
    w = PA.tpl_warning(house(""))
    ok(w.startswith(WARN) and "zzh_card" in w, f"templates + an empty planner: the warning ({w})")
    ok(PA.tpl_warning(house('A card at each chapter: {"type": "zzh_card", "title": "<2-4 words>"}')) == "",
       "the planner names one: no warning")
    ok(PA.tpl_warning(house("Keep it calm, footage first.")) .startswith(WARN), "prose that names none: the warning")
    ok(PA.tpl_warning(S.STYLES[0]) == "" and PA.tpl_warning(None) == "", "a built-in style, no style: no warning")
    src = inspect.getsource(PG.prepare)
    i = src.find("[plan] style: ")
    ok(i > 0 and "PA.tpl_warning(st)" in src[i:i + 400], "plan_gemini's prepare (so plan_agents split) says it after the style line")
    ok("tpl_warning(st)" in inspect.getsource(PA.graphics), "plan_agents graphics says it too")
    sig = S.get("signal") if any(s.get("id") == "signal" for s in S.available()) else None
    if sig:                                            # (a private house style on this PC only: shown, never a check)
        print(f"  (this PC's own Signal copy: {PA.tpl_warning(sig) or 'no warning'})")


def reaper():
    print("\n[REAPER]")
    from app import reaper as RP
    keep = US._load
    try:
        mod = member("")
        US._load = lambda sid: mod if sid == MID else keep(sid)
        p = RP.check({"id": MID}, need_preview=False)
        ok(any("names none of its TEMPLATES" in x and MID + "_card" in x for x in p), f"check / done: refused ({p})")
        p = RP.check({"id": MID, "anim_builder": {"v": 1, "picks": []}}, need_preview=False)
        ok(not any("names none of its TEMPLATES" in x for x in p),
           f"an Animation Builder style: never that refusal - its own check judges its planner ({p})")
        mod = member(f"{MID}_card: a card at each chapter, its JSON {{\"type\": \"{MID}_card\", \"title\": \"...\"}}")
        p = RP.check({"id": MID}, need_preview=False)
        ok(not any("names none of its TEMPLATES" in x for x in p), f"its planner names it: that check passes ({p})")
    finally:
        US._load = keep


def main():
    try:
        for fn in (own, warn, reaper):
            try:
                fn()
            except Exception as e:                     # noqa: BLE001
                import traceback
                traceback.print_exc()
                ok(False, f"{fn.__name__} crashed: {type(e).__name__}: {e}")
    finally:
        sys.modules.pop(HOUSE, None)
        for n in ("zzh_card", "zzh_map", MID + "_card"):
            if hasattr(M, n):
                delattr(M, n)
    print(f"\n{'ALL OK' if not N[1] else 'FAILED'} ({N[0]} checks{'' if not N[1] else f', {N[1]} failed'})")
    return 1 if N[1] else 0


if __name__ == "__main__":
    from studio.progress import live_output
    live_output()
    sys.exit(main())
