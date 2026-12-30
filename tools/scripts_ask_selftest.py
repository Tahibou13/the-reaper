"""Script Reaper: My voices -> Delete deletes the voice again (found in passing on 2026-11-10, next to the GTA 6 Farm's boxes -
tools/gta6_footage_selftest.py).

app/static/scripts.html (the Script Reaper, also /ideation#scripts) had a global function ask(title, body, okText, onOk) of its
own - its #dlg box with a form - and did not load app/static/ask.js. app/static/myvoices.js, which the page loads, calls ask.js's
ask(text, {ok, danger}) and say(text): so on that page My voices -> Delete (and "Remove from Fish") opened the Script Reaper's
box - behind the My voices window - with the question as its title and "[object Object]" as its text, its OK threw (onOk is not
a function), ask() answered undefined and the voice was never deleted; say() did not exist there. The page's own box is
dlgAsk() now, and the page loads ask.js before myvoices.js.

  .venv\\Scripts\\python.exe tools\\scripts_ask_selftest.py      -> "ALL OK (N checks)" or the first failed check
  SAK_ALL=1 ...                                                 report every failed check instead of stopping at the first

No browser, no studio, no network: it reads the files with a small JavaScript reader of its own (strings, template literals with
their ${...}, regular expressions, comments).
  0. the reader: a call's arguments counted right on tricky samples; every script of the files below read to its end
  1. scripts.html: the page's own box is function dlgAsk(title, body, okText, onOk), once, at the top of its script; none of its
     scripts declares ask / say / askInput (at the top of a script, or window.<name> = ...) - that would replace ask.js's; no
     script the page loads uses the name dlgAsk; ask.js gives ask(text, opts), say() and askInput()
  2. its scripts: /static/ask.js once, before /static/myvoices.js (neither of them async / defer)
  3. the calls: no ask( on the page - its scripts, the texts they draw (onclick='...') and its markup - passes more than ask.js's
     2 arguments (text, opts): the old box took 4 (title, body, OK label, onOk); the page's own boxes - Remove a format, Remove a
     script, the write box, counter(), askLine(), addStyle() - open dlgAsk( with its 4, the last one a function; myvoices.js
     calls ask(text, {...}) and say(text) only (ask.js's)
  4. the page as it was (its own ask, no ask.js - rebuilt in memory from today's file) fails checks 1-3: they catch the bug
  5. every other page that loads myvoices.js (the home page, My voices) loads ask.js too and declares no ask / say / askInput"""
import os as _yo, sys as _ys; _ys.path.insert(0, _yo.path.dirname(_yo.path.dirname(_yo.path.abspath(__file__))))  # licence: also when run by path
from yta_license import require as _yta_require; _yta_require()
import os, re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
STATIC = os.path.join(ROOT, "app", "static")
KEEP_GOING = os.environ.get("SAK_ALL") == "1"
N, FAILED = [0], []
ASK_JS, MV_JS = "/static/ask.js", "/static/myvoices.js"
NAMES = ("ask", "say", "askInput")                                       # ask.js's globals: no page may declare them
CALLERS = ("removeCat", "removeScr", "writeFrom", "counter", "askLine", "addStyle")   # scripts.html's own boxes (dlgAsk)


def ok(cond, what):
    N[0] += 1
    if not cond:
        if KEEP_GOING:
            FAILED.append(what); print(f"  FAIL {what}"); return False
        raise SystemExit(f"FAILED: {what}")
    print(f"  ok  {what}")
    return True


def read(name):
    with open(os.path.join(STATIC, name), encoding="utf-8") as f:
        return f.read()


def more(lines):
    return "".join("\n         " + x for x in lines)


# ---------------------------------------------------------------------------------------- a small JavaScript reader
ID = re.compile(r"[A-Za-z_$\u0080-\uffff][\w$\u0080-\uffff]*")
NUM = re.compile(r"\.?\d[\w.]*")
PUNCT = sorted(("===", "!==", "...", "**=", "<<=", ">>=", "&&=", "||=", "??=", "=>", "==", "!=", "<=", ">=", "&&", "||", "??",
                "?.", "++", "--", "+=", "-=", "*=", "/=", "%=", "&=", "|=", "^=", "**", "<<", ">>"), key=len, reverse=True)
BEFORE_REGEX = {"return", "typeof", "instanceof", "in", "of", "new", "delete", "void", "throw", "case", "do", "else", "yield", "await"}
CLOSE = {")": "(", "]": "[", "}": "{"}


def js_tokens(src, i=0):
    """(kind, text, position, depth) for every token of the script src from position i on: kind id / num / str / tpl (a template
    literal's text up to its ${ or its end; the text after a ${...} starts with its }) / regex / punct; depth = the brackets open
    before the token (a ${...} counts as one), so a call's ( and its ) have the same depth. Comments are skipped. ValueError when
    it cannot follow the code (a string or comment not closed, unbalanced brackets)."""
    n, stack, prev = len(src), [], None

    def tpl(j):                                            # template text from j to its ` or ${ -> (end, the template ended)
        while j < n:
            if src[j] == "\\":
                j += 2; continue
            if src[j] == "`":
                return j + 1, True
            if src.startswith("${", j):
                return j + 2, False
            j += 1
        raise ValueError(f"a template literal is not closed (from {i})")

    while i < n:
        c = src[i]
        if c.isspace() or c == "\ufeff":
            i += 1; continue
        if src.startswith("//", i):
            j = src.find("\n", i); i = n if j < 0 else j; continue
        if src.startswith("/*", i):
            j = src.find("*/", i + 2)
            if j < 0:
                raise ValueError(f"a comment is not closed (at {i})")
            i = j + 2; continue
        if c == "`" or (c == "}" and stack and stack[-1] == "${"):
            if c == "}":
                stack.pop()
            j, ended = tpl(i + 1)
            prev = ("tpl", src[i:j]); yield (*prev, i, len(stack))
            if not ended:
                stack.append("${")
            i = j; continue
        if c in "'\"":
            j = i + 1
            while j < n and src[j] not in (c, "\n"):
                j += 2 if src[j] == "\\" else 1
            if j >= n or src[j] != c:
                raise ValueError(f"a string is not closed on its line (at {i})")
            j += 1; tok = ("str", src[i:j])
        elif c == "/" and (prev is None or (prev[0] == "punct" and prev[1] not in (")", "]", "}", "++", "--"))
                           or (prev[0] == "id" and prev[1] in BEFORE_REGEX) or (prev[0] == "tpl" and prev[1].endswith("${"))):
            j, cls = i + 1, False                          # a regular expression (after an operator, a (, a keyword or a ${)
            while True:
                if j >= n or src[j] == "\n":
                    raise ValueError(f"a regular expression is not closed on its line (at {i})")
                d = src[j]
                if d == "\\":
                    j += 2; continue
                if cls:
                    cls = d != "]"
                elif d == "[":
                    cls = True
                elif d == "/":
                    break
                j += 1
            j += 1
            while j < n and (src[j].isalnum() or src[j] in "_$"):
                j += 1
            tok = ("regex", src[i:j])
        else:
            m = ID.match(src, i) or NUM.match(src, i)
            if m:
                j, tok = m.end(), ("id" if m.re is ID else "num", m.group())
            else:
                p = next((x for x in PUNCT if src.startswith(x, i)), c)
                if p in CLOSE:
                    if not stack or stack[-1] != CLOSE[p]:
                        raise ValueError(f"an unbalanced {p} (at {i})")
                    stack.pop()
                prev = ("punct", p); yield ("punct", p, i, len(stack))
                if p in "([{":
                    stack.append(p)
                i += len(p); continue
        prev = tok; yield (*tok, i, len(stack)); i = j
    if stack:
        raise ValueError(f"{''.join(stack)} still open at the end")


def read_args(toks, d0):
    """toks = the tokens right after a call's ( whose depth is d0 -> ([(start, end) of each argument], the position of its ))"""
    args, first, last = [], None, None
    for kind, text, pos, depth in toks:
        if kind == "punct" and depth == d0 and text == ")":
            if first is not None:
                args.append((first, last))
            return args, pos
        if kind == "punct" and depth == d0 + 1 and text == ",":
            args.append((first, last)); first = None; continue
        if first is None:
            first = pos
        last = pos + len(text)
    raise ValueError("a call is not closed")


def calls(code, toks, name):
    """[(position, [argument texts])] of every name( call in the code (not its literals' texts): never a method (x.name(),
    x?.name()) or its declaration (function name()"""
    out = []
    for k in range(len(toks) - 1):
        if (toks[k][:2] == ("id", name) and toks[k + 1][:2] == ("punct", "(")
                and not (k and toks[k - 1][:2] in (("punct", "."), ("punct", "?."), ("id", "function")))):
            args, _ = read_args(toks[k + 2:], toks[k + 1][3])
            out.append((toks[k][2], [code[a:b] for a, b in args]))
    return out


def literals(toks):
    """(position, text) of every string and template literal - a template's ${...} as X (texts the page draws, e.g. its
    onclick='...' handlers)"""
    out = []
    for k, (kind, text, pos, depth) in enumerate(toks):
        if kind == "str":
            out.append((pos + 1, text[1:-1]))
        elif kind == "tpl" and text.startswith("`"):
            parts_, t, j = [], text[1:], k
            while t.endswith("${"):
                parts_ += [t[:-2], "X"]
                j += 1
                while not (toks[j][0] == "tpl" and toks[j][3] == depth and toks[j][1].startswith("}")):
                    j += 1
                t = toks[j][1][1:]
            out.append((pos + 1, "".join(parts_) + t[:-1]))
    return out


def calls_in_text(text, name):
    """[(position, [argument texts])] of every name( call in a text that holds code here and there (a literal's onclick='...',
    the markup's onclick="..."): each read from the call on, until it is closed"""
    out = []
    for m in re.finditer(rf"(?<![\w$.]){re.escape(name)}\s*\(", text):
        if re.search(r"\bfunction\s*$", text[max(0, m.start() - 20):m.start()]):
            continue
        it = js_tokens(text, m.start())
        next(it); par = next(it)                           # the name, its (
        args, _ = read_args(it, par[3])
        out.append((m.start(), [text[a:b] for a, b in args]))
    return out


SCRIPT = re.compile(r"<script\b([^>]*)>(.*?)</script\s*>", re.S | re.I)


def parts(html):
    """(inline scripts [(offset, code)], script tags [(src, attributes)] in order, the markup with scripts + HTML comments blanked)"""
    inline, srcs = [], []
    for m in SCRIPT.finditer(html):
        s = re.search(r"\bsrc\s*=\s*[\"']([^\"']+)", m.group(1))
        if s:
            srcs.append((s.group(1).split("?")[0], m.group(1)))
        else:
            inline.append((m.start(2), m.group(2)))
    blank = lambda m: re.sub(r"[^\n]", " ", m.group())     # (the line numbers stay)
    markup = re.sub(r"<!--.*?-->", blank, SCRIPT.sub(blank, html), flags=re.S)
    return inline, srcs, markup


def line(text, pos):
    return text.count("\n", 0, pos) + 1


def all_calls(html, name):
    """[(line, [argument texts], where)] of every name( call on a page: its scripts' code, the texts they draw, its markup"""
    inline, _, markup = parts(html)
    out = []
    for off, code in inline:
        toks = list(js_tokens(code))
        out += [(line(html, off + p), a, "script") for p, a in calls(code, toks, name)]
        for lp, text in literals(toks):
            out += [(line(html, off + lp) + text.count("\n", 0, p), a, "a text the script draws") for p, a in calls_in_text(text, name)]
    return out + [(line(html, p), a, "markup") for p, a in calls_in_text(markup, name)]


def declared(toks, names):
    """[(position, how)] of every name of names a script declares for the whole page: function / var / let / const / class at
    its top (no bracket open), or window. / self. / globalThis.<name> = anywhere"""
    out = []
    for k, (kind, text, pos, depth) in enumerate(toks[:-1]):
        nxt = toks[k + 1]
        if kind == "id" and depth == 0 and text in ("function", "var", "let", "const", "class") and nxt[0] == "id" and nxt[1] in names:
            out.append((nxt[2], f"{text} {nxt[1]}"))
        if (kind == "id" and text in ("window", "self", "globalThis") and nxt[:2] == ("punct", ".") and k + 3 < len(toks)
                and toks[k + 2][0] == "id" and toks[k + 2][1] in names and toks[k + 3][:2] == ("punct", "=")):
            out.append((pos, f"{text}.{toks[k + 2][1]} ="))
    return out


def functions(toks, name):
    """[(position, [parameter texts], depth, (body start, body end))] of every function name( declaration"""
    out = []
    for k in range(len(toks) - 2):
        if toks[k][:2] == ("id", "function") and toks[k + 1][:2] == ("id", name) and toks[k + 2][:2] == ("punct", "("):
            params, close = read_args(toks[k + 3:], toks[k + 2][3])
            b = next(j for j in range(k + 3, len(toks)) if toks[j][2] > close and toks[j][:2] == ("punct", "{"))
            end = next(t[2] for t in toks[b + 1:] if t[:2] == ("punct", "}") and t[3] == toks[b][3])
            out.append((toks[k][2], params, toks[k][3], (toks[b][2], end)))
    return out


def is_fn(arg):
    return bool(re.match(r"\s*(?:async\s+)?(?:\([^()]*\)\s*=>|[\w$]+\s*=>|function\b)", arg))


# ---------------------------------------------------------------------------------------- the checks (the problems found; [] = fine)
def own_box_problems(html):
    """1. the page's own box is dlgAsk(title, body, okText, onOk), once, at the top; no script of the page declares ask / say /
    askInput"""
    bad, defs = [], []
    for off, code in parts(html)[0]:
        toks = list(js_tokens(code))
        defs += [(line(html, off + p), [code[a:b].strip() for a, b in prm], d) for p, prm, d, _ in functions(toks, "dlgAsk")]
        bad += [f"line {line(html, off + p)}: {how} (ask.js's name)" for p, how in declared(toks, NAMES)]
    if len(defs) != 1:
        bad.append(f"function dlgAsk( is defined {len(defs)} times (want once)")
    elif defs[0][1] != ["title", "body", "okText", "onOk"] or defs[0][2] != 0:
        bad.append(f"line {defs[0][0]}: function dlgAsk({', '.join(defs[0][1])}) - want (title, body, okText, onOk) at the top of its script")
    return bad


def order_problems(html):
    """2. /static/ask.js once, before /static/myvoices.js, neither async / defer"""
    srcs = parts(html)[1]
    names = [s for s, _ in srcs]
    bad = [f"{s} is loaded {names.count(s)} times (want once)" for s in (ASK_JS, MV_JS) if names.count(s) != 1]
    if not bad and names.index(ASK_JS) > names.index(MV_JS):
        bad.append(f"{ASK_JS} is loaded after {MV_JS}")
    return bad + [f"{s}: <script{a}>" for s, a in srcs if s in (ASK_JS, MV_JS) and re.search(r"\b(?:async|defer|module)\b", a)]


def call_problems(html):
    """3. no ask( passes more than ask.js's 2 arguments; every dlgAsk( passes its 4, the last one a function; each of the
    page's own boxes (CALLERS) opens dlgAsk("""
    bad = [f"line {ln} ({where}): ask( with {len(a)} arguments - ask.js's ask takes (text, opts): {', '.join(x[:40] for x in a)}"
           for ln, a, where in all_calls(html, "ask") if len(a) > 2]
    bad += [f"line {ln} ({where}): dlgAsk( with {len(a)} arguments - want (title, body, okText, onOk), the last one a function"
            for ln, a, where in all_calls(html, "dlgAsk") if not (len(a) == 4 and is_fn(a[3]))]
    found = {name: [] for name in CALLERS}
    for off, code in parts(html)[0]:
        toks = list(js_tokens(code))
        dlg = calls(code, toks, "dlgAsk")
        for name in CALLERS:
            for _, _, _, (b0, b1) in functions(toks, name):
                found[name] += [a for p, a in dlg if b0 < p < b1]
    bad += [f"{name}(): {len(f)} dlgAsk( calls (want one, with 4 arguments, the last one a function)"
            for name, f in found.items() if not (len(f) == 1 and len(f[0]) == 4 and is_fn(f[0][3]))]
    return bad


def page_as_it_was(html):
    """scripts.html before the fix, rebuilt in memory: its own box named ask again, no ask.js"""
    old = re.sub(r"[^\n]*<script src=\"/static/ask\.js\"></script>[^\n]*\n", "", html)
    return re.sub(r"(?<![\w$.])dlgAsk(?=\s*\()", "ask", old)


try:
    PAGE, MV, ASK = read("scripts.html"), read("myvoices.js"), read("ask.js")
    OTHERS = [fn for fn in sorted(os.listdir(STATIC)) if fn.endswith(".html") and fn != "scripts.html"
              and MV_JS in [s for s, _ in parts(read(fn))[1]]]
    # ==================================================================================== 0. the reader
    print("0. the reader")
    samples = [
        ('ask("a",{ok:"b",danger:true})', [2]),
        ('ask(th("x"),`<p>${a?`<b>${c},${d}</b>`:""}</p>`,th("y"),()=>{f(1,2)})', [4]),
        ('ask(/[,(]/g, "x")', [2]),
        ("ask(\"a,b\", 'c)d', `e,${f(1, 2)}`)", [3]),
        ("ask(a /* , */, b // ,\n)", [2]),
        ("obj.ask(1,2,3); x?.ask(1,2,3); function ask(a,b,c,d){}; ask()", [0]),
        ("const x=a/b, y=`${ask(1,2,3,4)}`; ask(x/2, {y}, z=>z/2)", [4, 3]),
        ("""y=`${/["'(]/.test(x)?ask(1,2,3):""}`""", [3]),
    ]
    got = [[len(a) for _, a in calls(src, list(js_tokens(src)), "ask")] for src, _ in samples]
    ok(got == [want for _, want in samples], "it counts a call's arguments right: strings, nested templates, regular expressions, "
       f"divisions, comments - methods and declarations are no calls ({got})")
    lit = literals(list(js_tokens("h=`<b onclick='ask(1,2,3,4)'>${x}</b>`+'<i onclick=\"dlgAsk(a,b,c,()=>{f(1,2)})\">'")))
    ok([[len(a) for _, a in calls_in_text(t, n)] for (_, t), n in zip(lit, ("ask", "dlgAsk"))] == [[4], [4]],
       "it finds the calls in the texts a script draws (onclick='...')")
    unread = []
    for fn in ["scripts.html"] + [s[len("/static/"):] for s, _ in parts(PAGE)[1] if s.startswith("/static/")] + OTHERS:
        src = read(fn)
        for off, code in (parts(src)[0] if fn.endswith(".html") else [(0, src)]):
            try:
                list(js_tokens(code))
            except ValueError as e:
                unread.append(f"{fn}:{line(src, off)} {e}")
    ok(not unread, "it reads every script of scripts.html, of the scripts it loads and of " + ", ".join(OTHERS) + " to its end"
       + more(unread))

    # ==================================================================================== 1. the page's own box
    print("1. scripts.html: its own box is dlgAsk(), ask.js's names are left to ask.js")
    p = own_box_problems(PAGE)
    ok(not p, "function dlgAsk(title, body, okText, onOk) is defined once, at the top of its script, and no script of the page "
       "declares ask / say / askInput (function / var / let / const, window.<name> =)" + more(p))
    srcs = [s for s, _ in parts(PAGE)[1]]
    used = [s for s in srcs if s.startswith("/static/") and re.search(r"\bdlgAsk\b", read(s[len("/static/"):]))]
    ok(not used, f"no script the page loads uses the name dlgAsk ({', '.join(srcs)})" + more(used))
    ok(all(re.search(rf"window\.{n}\s*=\s*\(text,\s*opts\)\s*=>", ASK) for n in NAMES),
       "ask.js gives ask(text, opts), say(text, opts) and askInput(text, opts)")

    # ==================================================================================== 2. the scripts' order
    print("2. scripts.html loads ask.js before myvoices.js")
    p = order_problems(PAGE)
    ok(not p, f"{ASK_JS} once, before {MV_JS}, neither async / defer ({' -> '.join(srcs)})" + more(p))

    # ==================================================================================== 3. the calls
    print("3. the calls")
    asks, dlgs = all_calls(PAGE, "ask"), all_calls(PAGE, "dlgAsk")
    p = call_problems(PAGE)
    ok(not p, f"no ask( on the page passes the old box's 4 arguments - ask.js's ask takes (text, opts) ({len(asks)} ask( calls on "
       f"the page); its {len(dlgs)} dlgAsk( calls pass (title, body, OK label, onOk): Remove a format, Remove a script, the write "
       "box, counter(), askLine(), addStyle()" + more(p))
    mv_toks = list(js_tokens(MV))
    mv_ask, mv_say = calls(MV, mv_toks, "ask"), calls(MV, mv_toks, "say")
    mv_lit = [x for _, t in literals(mv_toks) for n in NAMES + ("dlgAsk",) for x in calls_in_text(t, n)]
    wrong = [f"myvoices.js:{line(MV, p0)}: {n}({', '.join(x[:40] for x in a)})" for n, cl, want in (("ask", mv_ask, 2), ("say", mv_say, 1))
             for p0, a in cl if len(a) != want or (n == "ask" and not a[1].lstrip().startswith("{"))]
    ok(len(mv_ask) >= 2 and mv_say and not wrong and not mv_lit and not declared(mv_toks, NAMES + ("dlgAsk",))
       and not calls(MV, mv_toks, "dlgAsk"),
       f"myvoices.js asks with ask.js's ask(text, {{...}}) ({len(mv_ask)} calls: Delete, Remove from Fish) and tells with say(text) "
       f"({len(mv_say)} calls) - never the page's own box, and declares neither" + more(wrong + [str(x) for x in mv_lit]))

    # ==================================================================================== 4. the checks catch the bug
    print("4. the page as it was (its own ask, no ask.js) fails checks 1-3")
    OLD = page_as_it_was(PAGE)
    ok(OLD != PAGE and "function ask(title,body,okText,onOk)" in OLD and ASK_JS not in OLD, "the page as it was, rebuilt in memory")
    p1, p2, p3 = own_box_problems(OLD), order_problems(OLD), call_problems(OLD)
    ok(any("function ask" in x for x in p1), f"check 1 catches its own function ask ({'; '.join(p1[:2])})")
    ok(f"{ASK_JS} is loaded 0 times (want once)" in p2, f"check 2 catches the missing ask.js ({'; '.join(p2[:1])})")
    old4 = [x for x in p3 if "ask( with 4 arguments" in x]
    ok(len(old4) == len(dlgs) == len(CALLERS), f"check 3 catches its {len(old4)} ask( calls with 4 arguments (the {len(CALLERS)} boxes)")

    # ==================================================================================== 5. the other pages with My voices
    print("5. every other page that loads myvoices.js")
    ok({"index.html", "voices.html"} <= set(OTHERS), f"found: {', '.join(OTHERS)}")
    for fn in OTHERS:
        src = read(fn)
        inline, tags, _ = parts(src)
        decl = [f"line {line(src, off + p0)}: {how}" for off, code in inline for p0, how in declared(list(js_tokens(code)), NAMES)]
        lazy = [a for s, a in tags if s == ASK_JS and re.search(r"\b(?:async|defer|module)\b", a)]
        ok([s for s, _ in tags].count(ASK_JS) == 1 and not lazy and not decl,
           f"{fn} loads ask.js (My voices -> Delete asks with it) and declares no ask / say / askInput of its own" + more(decl + lazy))
except ValueError as e:                                     # the reader could not follow a script
    ok(False, f"the reader could not follow a script: {e}")

if FAILED:
    raise SystemExit(f"{len(FAILED)} FAILED:\n  " + "\n  ".join(FAILED))
print(f"ALL OK ({N[0]} checks)")
