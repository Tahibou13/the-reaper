"""Every value an inline handler carries goes through js(), and every esc() escapes the apostrophe (security report 1, H-04, the S part
- 2026-11-23).

An attribute decodes &#39; / &quot; / &amp; BEFORE its handler runs: onclick="rkOpen('${esc(name)}')" with a name holding an
apostrophe ended the string there (a dead button), and a crafted name - a style, a channel, a comment from YouTube, a shared add-on -
ran its own code inside the studio's page. Now each handler writes its value with js() - niche.html's own: esc(JSON.stringify(v)), a
JS literal escaped for the attribute, which the attribute decodes back to exactly that literal -, a number through Number(), and
every page's esc() escapes ' as &#39; too. (The script CSP - moving the ~258 inline handlers into .js files - is the later, larger
step of H-04.)

    .venv\\Scripts\\python.exe tools\\escape_handlers_selftest.py      -> "ALL OK (N checks)" or the failed checks (exit 1)

1. every escaper in app/static (.html and .js: esc= and E= helpers, i18n.js's ESC table - 27 of them) escapes & < > " and ' -
   run in node on '&<>"\\'
2. no inline handler in app/static writes a value except through js( / Number( - and the four that write a function name the page
   itself chose (index.html's t.o.useFn and pcard's fn, niche.html's ROPEN lookup - own keys only) or a loop index. The whole file is
   read: an attribute ends at its quote only outside ${...}; a value inside the handler's own JS string (a quote or an entity), a
   handler over two lines or a value joined in with + is flagged; the scan is tested on the review's snippets; no Object.hasOwn
3. js() in both attribute quotings, with hostile values (an apostrophe, a double quote, an entity, a closing script tag, a backslash,
   a line break, U+2028, a template ${...}, a long name): Python's html.parser decodes the attribute the way a browser does, node runs
   the handler, and the function gets exactly the value - nothing else runs
4. every page that writes ${js( defines js as niche.html does
Needs node (skipped without it, like tools/scripts_chips_selftest.py)."""
import os as _yo, sys as _ys; _ys.path.insert(0, _yo.path.dirname(_yo.path.dirname(_yo.path.abspath(__file__))))  # licence: also when run by path
from yta_license import require as _yta_require; _yta_require()
import json, os, re, shutil, subprocess, sys, tempfile
from html.parser import HTMLParser

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
STATIC = os.path.join(ROOT, "app", "static")
N, BAD = [0], []
try:
    sys.stdout.reconfigure(encoding="utf-8", errors="backslashreplace")
except Exception:                                              # noqa: BLE001
    pass


def ok(cond, what, more=""):
    N[0] += 1
    if cond:
        print(f"  ok  {what}")
    else:
        BAD.append(what)
        print(f"FAIL  {what}" + (f"\n      {more}" if more else ""))


NODE = shutil.which("node")
if not NODE:
    print("SKIPPED: node is not on this PC (the checks run the pages' own esc / js in node)")
    sys.exit(0)
FILES = sorted(f for f in os.listdir(STATIC) if f.endswith((".html", ".js")))
SRC = {f: open(os.path.join(STATIC, f), encoding="utf-8").read() for f in FILES}
TMP = tempfile.mkdtemp(prefix="yta_escape_handlers_")


QUOTE_ENT = re.compile(r"&(?:quot|#34|#x22|apos|#39|#x27);")


def _skip_expr(text, i):
    """i just past '${' -> the index just past its own '}' (nested {} and the expression's own '..' ".." `..` strings - with their
    ${...} - skipped)"""
    depth, n = 1, len(text)
    while i < n:
        c = text[i]
        if c in "'\"":
            j = i + 1
            while j < n and text[j] != c:
                j += 2 if text[j] == "\\" else 1
            i = j + 1
            continue
        if c == "`":
            j = i + 1
            while j < n and text[j] != "`":
                if text[j] == "\\":
                    j += 2
                elif text.startswith("${", j):
                    j = _skip_expr(text, j + 2)
                else:
                    j += 1
            i = j + 1
            continue
        if c == "{":
            depth += 1
        elif c == "}":
            depth -= 1
            if depth == 0:
                return i + 1
        i += 1
    return n


def scan_handlers(text):
    """every inline handler of a page's source: on<name>=<q> ... <q> - the closing quote only OUTSIDE ${...} (a quote inside a template
    expression is JavaScript's, never the attribute's; review of 2cb53e1: a line-by-line scan ended there and missed 8 values) ->
    [(its line, its text, [(each ${...} value, whether it sits inside one of the handler's own JS strings)], [problems])]"""
    out = []
    for m in re.finditer(r"""\bon[a-z]+=(["'])""", text):
        q, j, n = m.group(1), m.end(), len(text)
        vals, probs, js_q, lit, s_from = [], [], None, [], 0   # js_q: the quote of the handler's own JS string the walk is in;
        while j < n:                                           # lit: the handler's own text, each ${...} as one placeholder
            if text.startswith("${", j):
                k = _skip_expr(text, j + 2)
                vals.append((text[j + 2:k - 1].strip(), js_q is not None))
                lit.append("0")
                j = k
                continue
            c = text[j]
            if c == q:
                break
            lit.append(c)
            if c == "\n" and "a line break inside the handler" not in probs:
                probs.append("a line break inside the handler")
            if c == "\\":
                j += 2
                continue
            ent = QUOTE_ENT.match(text, j)
            if ent or (c in "'\"" and c != q):           # (an entity decodes to a quote before the handler runs)
                ch = c if not ent else ("'" if ent.group(0) in ("&apos;", "&#39;", "&#x27;") else '"')
                if js_q is None:
                    js_q, s_from = ch, len(lit)
                elif js_q == ch:                          # a "string" of the handler that starts or ends with + is the page's own
                    inner = "".join(lit[s_from:]).strip()   # string being joined around a value: '..rkOpen(\''+o.name+'\')..'
                    if (inner.startswith("+") or inner.endswith("+")) and "a value joined into the handler with + (never through js())" not in probs:
                        probs.append("a value joined into the handler with + (never through js())")
                    js_q = None
                j = ent.end() if ent else j + 1
                continue
            j += 1
        body = text[m.end():j]
        out.append((text.count("\n", 0, m.start()) + 1, body, vals, probs))
    return out


def node(code):
    p = os.path.join(TMP, "x.js")
    open(p, "w", encoding="utf-8").write(code)
    r = subprocess.run([NODE, p], capture_output=True, text=True, encoding="utf-8", timeout=60)
    return r.returncode, r.stdout, r.stderr


try:
    # ------------------------------------------------------------------------------------------------------------------------
    print("1. every escaper in app/static escapes & < > \" and ' (esc= and E= helpers, i18n.js's ESC table)")
    ESC_RX = re.compile(r"""\b(?:esc|E)\s*=\s*(s\s*=>\s*String\(.*?\)\.replace\(/\[[^\]]*\]/g,\s*c\s*=>\s*\(\{.*?\}\[c\]\)\))""", re.S)
    found = [(f, m.group(1)) for f in FILES for m in ESC_RX.finditer(SRC[f])]
    want = "&amp;&lt;&gt;&quot;&#39;"
    res = []
    for f, fn in found:
        rc, out, err = node(f"const esc={fn};\nprocess.stdout.write(esc('&<>\"\\''));")
        res.append((f, out.strip() if rc == 0 else f"ERROR {err[:120]}"))
    m18 = re.search(r"""const ESC = (\{.*?\});\s*\n\s*const esc = (s => String\(.*?\)\.replace\(/\[[^\]]*\]/g, c => ESC\[c\]\));""",
                    SRC.get("i18n.js", ""), re.S)
    if m18:                                                  # (i18n.js: a table, ESC, and esc = c => ESC[c] - run as written)
        rc, out, err = node(f"const ESC={m18.group(1)};\nconst esc={m18.group(2)};\nprocess.stdout.write(esc('&<>\"\\''));")
        found.append(("i18n.js (ESC)", m18.group(2)))
        res.append(("i18n.js (ESC)", out.strip() if rc == 0 else f"ERROR {err[:120]}"))
    bad1 = [(f, o) for f, o in res if o != want]
    ok(len(found) >= 27 and m18 is not None and not bad1,
       f"{len(found)} escapers (esc= / E= in .html and .js, i18n.js's ESC table) escape all five ({bad1 or 'all'})")

    # ------------------------------------------------------------------------------------------------------------------------
    print("2. no inline handler writes a value except through js( / Number( - the whole file read, ${...} known")
    ALLOWED = {"t.o.useFn",                                          # (index.html: the function name the page chose - a constant)
               'Object.prototype.hasOwnProperty.call(ROPEN,r.kind)?ROPEN[r.kind]:"openAna"',   # (niche.html: own keys only)
               "fn",                                                 # (index.html pcard: "ptoggle" or "srToggle", nothing else)
               "i"}                                                  # (index.html: SR.files.splice(${i},1) - a loop index)
    found2, raw, inside, broken = 0, [], [], []
    for f in FILES:
        for line, body, vals, probs in scan_handlers(SRC[f]):
            broken += [f"{f}:{line}: {p_}" for p_ in probs]
            for v, in_str in vals:
                found2 += 1
                if not (v.startswith("js(") or v.startswith("Number(") or v in ALLOWED):
                    raw.append(f"{f}:{line}: ${{{v}}}")
                elif in_str:
                    inside.append(f"{f}:{line}: ${{{v}}} inside a JS string of the handler")
    ok(found2 >= 131 and not raw and not inside and not broken,     # (131: V6 2026-11-25 took the style dropdown's preview box
    #                                                                     and its 2 handlers - openM / pick, both through js())
       f"{found2} values in inline handlers: every one through js( / Number( or one the page chose itself, never inside a JS string "
       f"of the handler, no handler over two lines, nothing joined in with + ({(raw + inside + broken)[:6] or 'none raw'})")
    ok("'${esc(" not in "".join(b_ for f in FILES for _, b_, _, _ in scan_handlers(SRC[f])),
       "no handler writes '${esc(...)}' (the attribute decodes &#39; back before the handler runs)")
    BAD_SNIPS = ['<a onclick="f(${js(a)},\'${b||""}\')">', '<a onclick="${fn||"x"}(this)">', '<a onclick="f(\'${a?b:"x"}\')">',
                 "h+='<a onclick=\"rkOpen(\\''+o.name+'\\')\">x</a>'", '<a onclick="f(${js(a)},\n${js(b)})">', "<a onclick='f(${x})'>",
                 '<a onclick="f(\'${js(x)}\')">', "<a onclick='f(&quot;${js(x)}&quot;)'>", "<a onclick='f(&#39;${js(x)}&#39;)'>"]

    def flagged(snip):
        for _, _, vals, probs in scan_handlers(snip):
            if probs or any(not (v.startswith("js(") or v.startswith("Number(") or v in ALLOWED) or s_ for v, s_ in vals):
                return True
        return False
    missed = [s_ for s_ in BAD_SNIPS if not flagged(s_)]
    ok(not missed and not flagged('<a onclick="f(${js(a)},${Number(n)||0})">') and len(scan_handlers('<a onclick="f(${js(a)},${Number(n)||0})">')[0][2]) == 2,
       f"the scan itself: a raw value, a value inside the handler's own string (quotes or entities), a + join and a handler over two lines "
       f"are each flagged; f(${{js(a)}},${{Number(n)||0}}) passes ({missed or 'all flagged'})")
    ok(not [f for f in FILES if "Object.hasOwn" in SRC[f]], "no Object.hasOwn in app/static (ES2022: a page on Chrome < 93 / Safari < 15.4 "
                                                          "would throw - Object.prototype.hasOwnProperty.call instead)")

    # ------------------------------------------------------------------------------------------------------------------------
    print("3. js() round trip in both attribute quotings, with hostile values")
    HOSTILE = ["Why nobody's talking about it", 'The "Real" story', "Ships &quot;sink&quot; &#39;here&#39;", "a</script><img src=x "
               "onerror=alert(1)>", "back\\slash \\'", "two\nlines", "sep arator", "tmpl ${alert(1)} `x`", "x" * 300,
               "');alert(1);('", '");alert(1);("', "' onmouseover='alert(1)"]
    niche = SRC["niche.html"]
    js_def = re.search(r"""js=v=>esc\(JSON\.stringify\(v\?\?""\)\)""", niche)
    esc_def = next(fn for f, fn in found if f == "niche.html")
    ok(bool(js_def), "niche.html's js() is the reference: js=v=>esc(JSON.stringify(v??\"\"))")
    rc, out, err = node(f"const esc={esc_def}, js=v=>esc(JSON.stringify(v??\"\"));\n"
                        f"const vals={json.dumps(HOSTILE)};\n"
                        "process.stdout.write(JSON.stringify(vals.map(v=>[`<button onclick=\"f(${js(v)})\">`, `<span onclick='f(${js(v)})'>`])));")
    html_pairs = json.loads(out) if rc == 0 else []

    class P(HTMLParser):
        def __init__(self):
            super().__init__()
            self.attrs = []

        def handle_starttag(self, tag, attrs):
            self.attrs.append((tag, dict(attrs)))
    decoded = []
    for pair in html_pairs:
        row = []
        for h in pair:
            p = P()
            p.feed(h)
            row.append(p.attrs)
        decoded.append(row)
    shapes_ok = all(len(r_) == 1 and set(r_[0][1]) == {"onclick"} for row in decoded for r_ in row)
    ok(len(decoded) == len(HOSTILE) and shapes_ok, f"each value stays inside its own onclick - one element, one attribute "
                                                   f"({sum(1 for row in decoded for r_ in row if not (len(r_) == 1 and set(r_[0][1]) == {'onclick'}))} broken)")
    handlers = [r_[0][1]["onclick"] for row in decoded for r_ in row if r_ and "onclick" in r_[0][1]]
    rc, out, err = node("const got=[]; const f=v=>got.push(v); globalThis.alert=()=>got.push('ALERT RAN');\n"
                        f"const hs={json.dumps(handlers)};\n"
                        "for (const h of hs) { try { new Function('f', h)(f); } catch (e) { got.push('THROW ' + e.message); } }\n"
                        "process.stdout.write(JSON.stringify(got));")
    got = json.loads(out) if rc == 0 else []
    want3 = [v for v in HOSTILE for _ in (0, 1)]
    ok(got == want3, f"node runs each decoded handler: the function gets exactly the value, nothing else runs "
                     f"({len(got)} calls, {sum(1 for a, b in zip(got, want3) if a != b)} wrong)",
       f"first wrong: {next(((a, b) for a, b in zip(got, want3) if a != b), None)}")

    # ------------------------------------------------------------------------------------------------------------------------
    print("4. every page that writes ${js( defines js as niche.html does")
    users = [f for f in FILES if "${js(" in SRC[f]]
    missing = [f for f in users if not re.search(r"""\bjs=v=>esc\(JSON\.stringify\(v\?\?""\)\)""", SRC[f])]
    ok(len(users) >= 6 and not missing, f"{len(users)} files write ${{js(...)}}, each defines js ({missing or 'all'}: {users})")
except Exception as e:                                         # noqa: BLE001
    import traceback
    traceback.print_exc()
    ok(False, f"the selftest itself: {type(e).__name__}: {e}")
finally:
    shutil.rmtree(TMP, ignore_errors=True)

if BAD:
    print(f"{len(BAD)} FAILED of {N[0]} checks:")
    for b in BAD:
        print("  - " + b)
    sys.exit(1)
print(f"ALL OK ({N[0]} checks)")
