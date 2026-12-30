"""studio/vlang.py: the video's own language (2026-11-15, bug mwdmfoyt: a member's French video showed its counters the American way,
"2,243" - the templates write numbers en-US and a member's generated style copied that - and the French words "plus" / "tout"
anchored its templates: the timing's common words were English only).
  1. video_lang: words.json's own "language" first; else the share of English function words the narrator says: an English
     narration -> "en"; less -> the language whose common words it says most (fr, es, de, pt, it), "" for one it has no words for
     (Russian: not English, its page stays English); a render part reads its main project; too few words -> "en" (the old
     behaviour). hf_build's decorator sets the page's language while it builds, per thread, and puts the one before back after.
  2. numbers: locale / seps / num - each language's thousands separator and decimal mark, as the browser writes them.
  3. the page: hf_build's rewrite of every English number format in the timeline code (shipped templates and a member's own style:
     toLocaleString("en-US"), Intl.NumberFormat, a bare toLocaleString(), the copied thousands regex) - an English page untouched.
  4. the shipped templates that write a number themselves (Python-side: Flight Test's big number, Deep Wild, Footy Narrative, the GTA
     packs) follow the page's language; English byte for byte as before.
   python tools/vlang_selftest.py      (no network; a throwaway project folder, removed at the end)"""
import json, os, shutil, sys, tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
os.chdir(ROOT)
N = {"ok": 0, "bad": 0}


def ok(cond, what):
    N["ok" if cond else "bad"] += 1
    print(("  ok   " if cond else "  FAIL ") + what, flush=True)


try:
    from studio import vlang as VL
except ImportError as e:                                          # (the code before the fix: no studio/vlang.py)
    ok(False, f"studio/vlang.py: {e}")
    print(f"\n{N['ok']} ok, {N['bad']} failed")
    sys.exit(1)


def W(text, step=0.3):
    return [{"w": w, "s": round(i * step, 3), "e": round(i * step + 0.25, 3)} for i, w in enumerate(text.split())]


TXT = {
    "en": "The mine sits high in the mountains and last year it made more money than any other mine in the world, but the people "
          "who work there say that the price of copper is not what it was when they first came to the valley",
    "fr": "Regardez bien le corps de cet insecte : il se divise en trois parties, la tête, le thorax et l'abdomen, puis il a six "
          "pattes qui sont toutes reliées au thorax, et c'est ce qui fait de lui un insecte et pas une araignée",
    "es": "Mira bien el cuerpo de este insecto: se divide en tres partes, la cabeza, el tórax y el abdomen, y tiene seis patas que "
          "están unidas al tórax, y eso es lo que lo hace un insecto y no una araña, porque las arañas tienen ocho",
    "de": "Schau dir den Körper dieses Insekts genau an: er ist in drei Teile geteilt, den Kopf, die Brust und den Hinterleib, und "
          "es hat sechs Beine, die alle mit der Brust verbunden sind, und das ist es, was es zu einem Insekt und nicht zu einer Spinne macht",
    "pt": "Olhe bem para o corpo deste inseto: ele se divide em três partes, a cabeça, o tórax e o abdômen, e tem seis patas que "
          "estão todas ligadas ao tórax, e é isso que faz dele um inseto e não uma aranha, porque as aranhas têm oito",
    "it": "Guarda bene il corpo di questo insetto: si divide in tre parti, la testa, il torace e l'addome, e ha sei zampe che sono "
          "tutte attaccate al torace, ed è questo che lo rende un insetto e non un ragno, perché i ragni ne hanno otto",
}

print("1. the video's language:")
got = {k: VL.video_lang(W(t)) for k, t in TXT.items()}
ok(got == {k: k for k in TXT}, f"from what the narrator says: {got}")
ok(VL.video_lang({"words": W(TXT["fr"])}) == "fr" and VL.video_lang({"duration": 9.0, "words": W(TXT["de"])}) == "de",
   "a words.json dict the same way")
ok(VL.video_lang({"language": "fr", "words": W(TXT["en"])}) == "fr", 'words.json\'s own "language" wins over the words')
ok([VL.video_lang({"language": x, "words": []}) for x in ("French", "pt-BR", "ES", "it_IT", "deutsch")] == ["fr", "pt", "es", "it", "de"],
   "  written as a name, a region tag or in capitals")
ok(VL.video_lang(W("so we go on it is as to " * 6)) == "en" and VL.video_lang(W(TXT["en"] + " la tête le thorax et l'abdomen")) == "en",
   "filler English words, an English narration that quotes a few French words: English")
RU = ("Посмотрите внимательно на тело этого насекомого: оно делится на три части, голову, грудь и брюшко, и у него шесть ног, которые "
      "все прикреплены к груди, и именно это делает его насекомым")
ok(VL.video_lang(W(RU)) == "" and VL.video_lang(W("alpha beta gamma delta " * 10)) == "",
   'not English, in a language it has no words for (Russian): "" - never "en" (few English function words); its page stays English')
ok(VL.video_lang(W("la tête le thorax et l'abdomen")) == "en" and VL.video_lang([]) == "en" and VL.video_lang(None) == "en",
   "too few words, none, nothing: English")
TMP = os.path.join(ROOT, "projects", "_vlang_selftest")
try:
    for d in (TMP, TMP + "_p2"):
        shutil.rmtree(d, ignore_errors=True)
        os.makedirs(d)
    json.dump({"duration": 20.0, "words": W(TXT["fr"])}, open(os.path.join(TMP, "words.json"), "w", encoding="utf-8"))
    json.dump({"duration": 3.0, "words": W("the end of it")}, open(os.path.join(TMP + "_p2", "words.json"), "w", encoding="utf-8"))
    rel = os.path.relpath(TMP, ROOT)
    ok(VL.video_lang(TMP) == "fr" and VL.video_lang(rel) == "fr" and VL.video_lang(os.path.join(TMP, "words.json")) == "fr",
       "a project folder (as hf_build names it: projects/<slug>) or its words.json path")
    ok(VL.video_lang(TMP + "_p2") == "fr", "a render part reads its main project's words.json (every part of a video: one language)")

    @VL.for_page
    def page_lang(slug):
        return VL.current()

    @VL.for_page
    def page_fails(slug):
        raise ValueError("a build that stops")
    VL.use("de")
    seen = [page_lang("_vlang_selftest"), page_lang("_vlang_selftest_p2"), VL.current()]
    try:
        page_fails("_vlang_selftest")
    except ValueError:
        seen.append(VL.current())
    VL.use(None)
    ok(seen == ["fr", "fr", "de", "de"], f"hf_build's decorator: the page's language while it builds (a part's = its video's), the "
                                         f"one before back after - also when the build stops ({seen})")
    shutil.rmtree(TMP, ignore_errors=True)
    ok(VL.video_lang(TMP + "_p2") == "en", "  ... its own when the main project is gone")
    ok(VL.video_lang(os.path.join(ROOT, "projects", "_vlang_nothing_here")) == "en", "no words.json at all: English")
finally:
    for d in (TMP, TMP + "_p2"):
        shutil.rmtree(d, ignore_errors=True)

print("2. numbers the way the video's language writes them:")
NB = "\u202f"
ok([VL.locale(x) for x in ("en", "fr", "es", "de", "pt", "it", "", None, "nl")] ==
   ["en-US", "fr-FR", "es-ES", "de-DE", "pt-BR", "it-IT", "en-US", "en-US", "en-US"],
   "the page's locale per language (one with no table here: en-US, as its Python-side numbers)")
ok(VL.seps("fr") == (NB, ",") and VL.seps("de") == (".", ",") and VL.seps("en") == (",", ".") and VL.seps("vi") == (",", "."),
   f"French: a narrow no-break space and a decimal comma ({VL.seps('fr')!r}); one it has no table for: as English")
cases = [((2243, 0, "en"), "2,243"), ((2243, 0, "fr"), f"2{NB}243"), ((2243.5, 1, "fr"), f"2{NB}243,5"), ((2243, 0, "de"), "2.243"),
         ((2243, 0, "es"), "2243"), ((22430, 0, "es"), "22.430"), ((-1234567.891, 2, "it"), "-1.234.567,89"), ((0, 2, "fr"), "0,00"),
         ((2500000, 0, "pt"), "2.500.000"), ((1234.5, 2, "en"), "1,234.50"), ((7, 0, "fr"), "7")]
bad = [(a, VL.num(*a), want) for a, want in cases if VL.num(*a) != want]
ok(not bad, f"num(): every case as the browser writes it ({bad or 'all'})")
ok(all(VL.num(v, d, "en") == f"{v:,.{d}f}" for v, d in ((2243, 0), (1234.567, 2), (-98765.4, 1), (0, 0), (10 ** 9, 0))),
   "  English = Python's own en-US format, byte for byte")
import threading                                                   # noqa: E402
VL.use("fr")
other = []
th = threading.Thread(target=lambda: other.append((VL.current(), VL.num(2243))))
th.start()
th.join()
fr_now = (VL.current(), VL.num(2243), VL.seps(), VL.locale())
VL.use(None)
ok(fr_now == ("fr", f"2{NB}243", (NB, ","), "fr-FR") and (VL.current(), VL.num(2243)) == ("en", "2,243"),
   f"the page being built (hf_build: use(lang) while it builds, use(None) after): {fr_now!r}, then English again")
ok(other == [("en", "2,243")], f"  per thread: a page another thread builds meanwhile stays English ({other})")

print("3. the page's timeline code (hf_build):")
JS = ('e.textContent=o.v.toLocaleString("en-US",{minimumFractionDigits:0,maximumFractionDigits:0});'
      "f.textContent=Math.round(o.v).toLocaleString('en-US');g.textContent=new Intl.NumberFormat(\"en-US\").format(x);"
      "h.textContent=y.toLocaleString();k.textContent=z.toLocaleString(undefined,{maximumFractionDigits:1});"
      'd.textContent=t.toLocaleDateString("en-US");'
      'var x=o.v.toFixed(1);var p=x.split(".");p[0]=p[0].replace(/\\B(?=(\\d{3})+(?!\\d))/g,",");x=p.join(".");if(e)e.textContent=x;')
fr = VL.page_numbers(JS, "fr")
ok("en-US" not in fr.replace('toLocaleDateString("en-US")', "") and fr.count('"fr-FR"') == 4 and fr.count("'fr-FR'") == 1,
   "toLocaleString(\"en-US\" / 'en-US'), Intl.NumberFormat(\"en-US\"), a bare toLocaleString() and toLocaleString(undefined): fr-FR")
ok('toLocaleDateString("en-US")' in fr, "  a date's own format is left as written")
ok('/g,"\\u202f");x=p.join(",")' in fr, "  the thousands regex a generated style copies (Deep Wild's): the French separator and comma")
ok(VL.page_numbers(JS, "en") == JS and VL.page_numbers(JS, "") == JS and VL.page_numbers(JS, None) == JS,
   "an English page (or no language): the code exactly as before")
ok(VL.page_numbers(JS, "de").count('"de-DE"') == 4 and '/g,".");x=p.join(",")' in VL.page_numbers(JS, "de"), "German the same way")
ok(VL.page_numbers(JS, "nl") == JS and VL.page_numbers(JS, "ru") == JS and VL.page_numbers(JS, "zz-weird") == JS,
   "a language with no table here (Dutch, Russian - a later words.json may name any): the code exactly as before")

print("4. the shipped templates that write a number themselves follow the page:")
from studio import motion as M   # noqa: E402
HF = tempfile.mkdtemp(prefix="vlang_selftest_")


def drawn(fn, *a, lang="en", theme=None, **k):
    """the page text (elements + timeline) a template call writes, built as `lang`"""
    VL.use(lang)
    try:
        ctx = M.Ctx(HF, theme=theme)
        getattr(M, fn)(ctx, 2.0, 5.0, *a, **k)
        return "\n".join(ctx.els + ctx.js)
    finally:
        VL.use(None)


try:
    rows = [("ft_bignum", (2243, "ESPECES"), {}, f"<b>2{NB}243</b>", "<b>2,243</b>"),
            ("deep_wild_stat", (), {"value": 2243, "count": False}, f">2{NB}243</b>", ">2,243</b>"),
            ("deep_wild_stat", (), {"value": 2243.5}, '/g,"\\u202f");x=p.join(",")', '/g,",");x=p.join(".")'),
            ("fn_gold", ("{n} BUTS",), {"count": (1000, 2243)}, f">1{NB}000</span>", ">1,000</span>"),
            ("gta_atlas_zones", (["vice_city"],), {"value": 2243}, f'"2{NB}243"', '"2,243"'),
            ("gta_doc_number", (2243.5,), {}, f'<span class="n">1{NB}346,1</span>', '<span class="n">1,346.1</span>'),
            ("gta_briefing_stat", (600000,), {}, f'gbs-st">{NB}<', 'gbs-st">,<')]
    for fn, a, k, want_fr, want_en in rows:
        if getattr(M, fn, None) is None:
            ok(False, f"{fn}: not in the template catalog")
            continue
        try:
            f_, e_ = drawn(fn, *a, lang="fr", **k), drawn(fn, *a, lang="en", **k)
        except Exception as e:                                    # noqa: BLE001
            ok(False, f"{fn}: {type(e).__name__}: {e}")
            continue
        ok(want_fr in f_ and (want_en is None or (want_en in e_ and want_en not in f_)),
           f"{fn}: French {want_fr!r} on a French page, {want_en!r} on an English one as before")
    f_, e_ = drawn("gta_reveal_figure", 2243.5, "PRE-ORDERS", lang="fr"), drawn("gta_reveal_figure", 2243.5, "PRE-ORDERS", lang="en")
    ok(f_ == e_ and 'toLocaleString("fr-FR",' in VL.page_numbers(e_, "fr"),
       "gta_reveal_figure (kept byte for byte: the Reveal pack's own guard, tools/gta_devices_reveal_selftest.py): its count is the "
       "page's toLocaleString, which a French page writes the French way")
finally:
    VL.use(None)
    shutil.rmtree(HF, ignore_errors=True)

# 2026-11-15 review: Spanish writes 2243 but 22.430 (no separator under 10 000 - the browser's es-ES, VL.num), yet Deep Wild's counter
# and a member style's copy of its regex (rewritten by page_numbers) grouped every 4-digit number: "2.243" next to "2243" on one page
print("5. a counter's own thousands regex groups the way the page's language does (run in node, as the page's timeline runs it):")
import subprocess                                                  # noqa: E402
NODE_RUN = r"""
const out = {}, cases = JSON.parse(require("fs").readFileSync(process.argv[2], "utf8"));
for (const [name, js] of Object.entries(cases)) {
  const els = {}, tweens = [];
  const document = {querySelector: (s) => (els[s] = els[s] || {textContent: ""})};
  const tl = {fromTo: (o, a, b) => tweens.push([o, b])};
  try { new Function("document", "tl", js)(document, tl); } catch (e) { out[name] = "ERROR " + e.message; continue; }
  for (const [o, b] of tweens) { if (o && typeof o === "object" && b && b.onUpdate) { o.v = b.v; b.onUpdate(); } }
  out[name] = Object.values(els).map((e) => e.textContent).join("|");
}
console.log(JSON.stringify(out));
"""
VALS = [(2243, 0), (2243.5, 1), (22430, 0), (-2243, 0), (2243000, 0), (999, 0), (10000, 0)]
COPY = ('(function(){{var e=document.querySelector("#c");var o={{v:0}};tl.fromTo(o,{{v:0}},{{v:{v},duration:1,onUpdate:function(){{'
        'var x=o.v.toFixed({d});var p=x.split(".");p[0]=p[0].replace(/\\B(?=(\\d{{3}})+(?!\\d))/g,",");x=p.join(".");'
        'if(e)e.textContent=x;}}}},0);}})();')        # (a member style's copy of Deep Wild's old counter, as page_numbers finds it)
nodeexe = shutil.which("node")
dwm = sys.modules.get(getattr(getattr(M, "deep_wild_stat", None), "__module__", "") or "")
cnt = getattr(dwm, "_count_js", None)
ok(bool(nodeexe) and cnt is not None, f"node is installed (HyperFrames runs on it) and Deep Wild's counter is there ({nodeexe}, {cnt})")
if nodeexe and cnt is not None:
    NT = tempfile.mkdtemp(prefix="vlang_node_")
    try:
        cases, want = {}, {}
        for lang in ("es", "fr", "de", "en"):
            VL.use(lang)
            try:
                for v, d in VALS:
                    cases[f"{lang} deep_wild {v}"] = cnt("#c", 0, v, 1.0, 1.0, dec=d)
                    cases[f"{lang} copy {v}"] = VL.page_numbers(COPY.format(v=v, d=d), lang)
                    want[f"{lang} deep_wild {v}"] = want[f"{lang} copy {v}"] = VL.num(v, d)
            finally:
                VL.use(None)
        cf, jf = os.path.join(NT, "cases.json"), os.path.join(NT, "run.js")
        json.dump(cases, open(cf, "w", encoding="utf-8"))
        open(jf, "w", encoding="utf-8").write(NODE_RUN)
        r = subprocess.run([nodeexe, jf, cf], capture_output=True, text=True, encoding="utf-8")
        got = json.loads(r.stdout or "{}") if r.returncode == 0 else {}
        bad = {k: (got.get(k), w) for k, w in want.items() if got.get(k) != w}
        es_bad = {k: v for k, v in bad.items() if k.startswith("es ")}
        other = {k: v for k, v in bad.items() if not k.startswith("es ")}
        ok(r.returncode == 0 and not es_bad,
           f"Spanish: Deep Wild's counter and a member's copy of its regex end on 2243 / 2243,5 / -2243 / 999 but 22.430 / 2.243.000 / "
           f"10.000 - as VL.num and the browser's es-ES write them ({es_bad or 'all as wanted'}{'; ' + r.stderr[:200] if r.returncode else ''})")
        ok(r.returncode == 0 and not other, f"  French, German and English as before: every counter = VL.num ({other or 'all as wanted'})")
    finally:
        shutil.rmtree(NT, ignore_errors=True)

print(f"\n{N['ok']} ok, {N['bad']} failed")
sys.exit(1 if N["bad"] else 0)
