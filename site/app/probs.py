"""Move the written practice items out of the reviewer (used by build.py).

1. An h3/h4 whose title says "drill" or "Application problems" is a drill block (to the next heading of the same
   or higher level). Its written items move; if it also holds visuals, tables or notes, those stay under it.
2. Every other written Q&A box (<div class="ex">: a question and its answer) moves too, remembered under the
   heading it sat below. A heading left with nothing under it is dropped.
pull(html) returns the reviewer without them and [(heading, html)] groups. The source files keep everything;
the Quiz tab shows the groups under "Written problems" (study.js)."""
import re

TITLE = re.compile(r"drill|application problems", re.I)
EX = re.compile(r'\s*<div class="ex">.*?</div>', re.S)
HEAD = re.compile(r"<h([34])\b[^>]*>(.*?)</h\1>", re.S)


def _title(h):
    return re.sub(r"<[^>]+>", "", h).strip()


def _drills(html):
    out, blocks, pos = [], [], 0
    heads = list(HEAD.finditer(html))
    i = 0
    while i < len(heads):
        h = heads[i]
        lvl, title = int(h.group(1)), _title(h.group(2))
        if not TITLE.search(title):
            i += 1
            continue
        end = next((n.start() for n in heads[i + 1:] if int(n.group(1)) <= lvl), None)
        sec_end = html.find("</section>", h.end())
        end = min(x for x in (end, sec_end) if x is not None and x >= 0)
        body = html[h.end():end]
        exs = [m.group(0).strip() for m in EX.finditer(body)]
        rest = EX.sub("", body) if exs else ""
        if exs and re.search(r'class="(?:viz|tw|note[^"]*)"|<table', rest):
            out.append(html[pos:h.end()] + rest)
            blocks.append((title, "\n".join(exs)))
        else:
            out.append(html[pos:h.start()])
            blocks.append((title, body.strip()))
        pos = end
        while i < len(heads) and heads[i].start() < end:
            i += 1
    out.append(html[pos:])
    return "".join(out), blocks


def _scattered(html, keep=False):
    groups, last = [], None
    def under(pos):
        hs = list(HEAD.finditer(html, 0, pos))
        return _title(hs[-1].group(2)) if hs else ""
    for m in EX.finditer(html):
        t = under(m.start())
        if groups and groups[-1][0] == t and last == t:
            groups[-1][1].append(m.group(0).strip())
        else:
            groups.append((t, [m.group(0).strip()]))
        last = t
    if not keep:
        html = EX.sub("", html)
    # drop h4 headings left empty (only whitespace before the next heading or the end of the section)
    html = re.sub(r"<h4\b[^>]*>(?:(?!</h4>).)*</h4>\s*(?=<h[34]\b|</section>)", "", html, flags=re.S)
    html = re.sub(r"<h3\b[^>]*>(?:(?!</h3>).)*</h3>\s*(?=<h3\b|</section>)", "", html, flags=re.S)
    return html, [(t, "\n".join(x)) for t, x in groups]


def pull(html, keep_scattered=False):
    """keep_scattered: single Q&A boxes also stay in the reviewer (shown there as folded "Try it" panels)."""
    html, a = _drills(html)
    html, b = _scattered(html, keep_scattered)
    return html, a + b


def template(files_html, link):
    """<div class="pb-sec" data-sec=id> groups </div> per section; link(html, file) adds article links."""
    out = []
    for f, (src, groups) in files_html:
        if not groups:
            continue
        sid = re.search(r'<section class="rv" id="([^"]+)"', src).group(1)
        body = "".join(f'<div class="pb-g"><h4>{t}</h4>{h}</div>' for t, h in groups)
        out.append(f'<div class="pb-sec" data-sec="{sid}">{link(body, f)}</div>')
    return "\n".join(out)
