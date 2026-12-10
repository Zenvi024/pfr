"""Restructure the reviewer's quiz-trap notes for scanning (used by build.py).

A trap note is written as one paragraph: a bold label ("Quiz trap (bank R-22):"), then one or more
claims ("<quoted statement>": FALSE) each followed by the reason. This turns it into
  header  : label + source tag
  list    : one bullet per claim, the verdict as a coloured badge, the reasons as sub-points
  options : MCQ choices "(a) …; (b) …" on their own lines
Notes that are not claim-shaped become one bullet per sentence. The words are not changed."""
import re

ABBR = {"art", "arts", "no", "nos", "sec", "secs", "v", "vs", "e.g", "i.e", "cf", "inc", "co", "jr", "sr", "phil",
        "par", "pars", "p", "pp", "r.a", "p.d", "e.o", "g.r", "mr", "mrs", "ms", "dr", "st", "hon", "atty", "o.g",
        "a.m", "b.p", "c.a", "ca", "et al", "al", "approx", "para", "ibid", "id", "viz", "etc", "ncc", "fc", "rpc",
        "admin", "const", "civ", "proc", "crim", "rev", "sup", "ct", "gaz", "corp", "dept", "gov", "govt", "ord",
        "res", "cir", "mem", "ed", "vol", "ch", "tit", "bk", "supra", "infra", "n.b", "rep", "sen", "gen", "msgr", "fr"}
TAG = re.compile(r"<[^>]+>")
QUOTE_START = re.compile(r'^\s*(?:<(?:em|strong)>)?\s*(?:["“]|\.\.\.|…)')
VERDICT = re.compile(r"<strong>\s*(FALSE|False|false|TRUE|True|true)\s*</strong>")
ONLY_STRONG = re.compile(r"^\s*<strong>[^<]{1,60}</strong>\s*[.:;,]?\s*$")


def _mask(html):
    tags = []
    def sub(m):
        tags.append(m.group(0))
        return f"\x00{len(tags) - 1}\x01"
    return TAG.sub(sub, html), tags


def _unmask(s, tags):
    return re.sub(r"\x00(\d+)\x01", lambda m: tags[int(m.group(1))], s)


def sentences(html):
    """Split at sentence ends outside quotes and parentheses; tags never split."""
    s, tags = _mask(html)
    out, start, dq, cq, par = [], 0, False, 0, 0
    i = 0
    while i < len(s):
        ch = s[i]
        if ch == '"':
            dq = not dq
        elif ch == "“":
            cq += 1
        elif ch == "”":
            cq = max(0, cq - 1)
        elif ch == "(":
            par += 1
        elif ch == ")":
            par = max(0, par - 1)
        elif ch in ".!?" and not dq and not cq and not par:
            j = i + 1
            while j < len(s) and s[j] in "\"”')":
                j += 1
            k = j
            while k < len(s) and s[k] == "\x00":           # closing tags right after the stop
                e = s.index("\x01", k) + 1
                if tags[int(s[k + 1:e - 1])].startswith("</"):
                    k = e
                else:
                    break
            if k < len(s) and s[k] == " ":
                nxt = s[k + 1:k + 3].lstrip("\x00")
                word = re.search(r"([A-Za-z.]+)$", TAG.sub("", _unmask(s[start:i], tags)))
                w = (word.group(1).lower() if word else "")
                abbr = w in ABBR or re.fullmatch(r"[a-z]", w) or re.fullmatch(r"(?:[a-z]\.)+[a-z]", w)
                upper = bool(re.match(r'[A-Z"“(\x00\d•→]', s[k + 1:k + 2]))
                if not abbr and upper and ch == "." or ch in "!?" and upper:
                    out.append(_unmask(s[start:k], tags).strip())
                    start = k + 1
                    i = k
        i += 1
    tail = _unmask(s[start:], tags).strip()
    if tail:
        out.append(tail)
    return [x for x in out if TAG.sub("", x).strip()]


def _badges(h):
    m_, tags = _mask(h)
    m_ = re.sub(r"(?<![\w\x01])(FALSE|TRUE)(?![\w\x00])", "\x04\\1\x05", m_)
    h = _unmask(m_, tags).replace("\x04", "<strong>").replace("\x05", "</strong>")
    def sub(m):
        v = m.group(1)
        return f'<strong class="vd {"no" if v.lower() == "false" else "yes"}">{v}</strong>'
    return VERDICT.sub(sub, h)


def _options(h):
    """'(a) x; (b) y; (c) z' inside a quoted question: each choice on its own line."""
    if not (re.search(r"\(a\)", h) and re.search(r"\(b\)", h)):
        return h
    m, tags = _mask(h)
    q = re.search(r'["“][^"”]*\(a\)[^"”]*\(b\)[^"”]*["”]?', m)
    if not q:
        return h
    seg = re.sub(r"(?:(?<=[;:,])|(?<=\w)|(?<=\.\.\.)|(?<=\x01))\s+(\((?:[a-h])\)(?:/\([a-h]\))?)\s",
                 lambda x: "\x02" + x.group(1) + "\x03 ", q.group(0))
    m = m[:q.start()] + seg + m[q.end():]
    return _unmask(m, tags).replace("\x02", '<br><span class="op">').replace("\x03", "</span>")


def _unit(parts):
    """parts: sentences of one claim. First is the claim (+ a bare verdict sentence); rest are the reasons."""
    claim = _options(parts[0])
    rest = parts[1:]
    if rest and ONLY_STRONG.match(rest[0]):
        claim += " " + rest[0].replace("<strong>", '<strong class="vd ans">', 1)
        rest = rest[1:]
    h = f'<div class="tp-c">{_badges(claim)}</div>'
    if len(rest) == 1:
        h += f'<div class="tp-why">{_badges(rest[0])}</div>'
    elif rest:
        h += '<ul class="tp-why">' + "".join(f"<li>{_badges(r)}</li>" for r in rest) + "</ul>"
    return f"<li>{h}</li>"


def _group(sents):
    """Group sentences into claims; text before the first claim is the lead."""
    if not any(QUOTE_START.match(x) for x in sents):
        return [], [[x] for x in sents]
    lead, units = [], []
    for x in sents:
        if QUOTE_START.match(x):
            units.append([x])
        elif units:
            units[-1].append(x)
        else:
            lead.append(x)
    return lead, units


def structure(inner):
    h = inner.strip()
    head = ""
    m = re.match(r"<strong>(.*?)</strong>\s*:?\s*", h, re.S)
    if m and re.search(r"trap|samplex|bar|uribe|quiz", TAG.sub("", m.group(1)), re.I) and TAG.sub("", m.group(1)).rstrip().endswith(":") | h[m.end(1) + 9:m.end(1) + 10].startswith(":"):
        lab = TAG.sub("", m.group(1)).strip().rstrip(":").strip()
        h = h[m.end():]
        mm = re.match(r"^(.*?)\s*\((.*)\)$", lab)
        main, src = (mm.group(1), mm.group(2)) if mm else (lab, "")
        if not mm and " on " in lab and len(lab) > 24:
            main, src = lab.split(" on ", 1)
            src = "on " + src
        head = f'<div class="tp-h"><span class="tp-l">{main}:</span>' + (f'<span class="tp-s">{src}</span>' if src else "") + "</div>"
    lead, units, tail = [], [], ""
    if "<ul" in h:
        pre, body = h.split("<ul", 1)
        body, tail = body.split("</ul>", 1) if "</ul>" in body else (body, "")
        lead = sentences(pre) if TAG.sub("", pre).strip() else []
        items = re.findall(r"<li>(.*?)</li>", body, re.S)
        units = [sentences(x) or [x] for x in items]
        tail = tail.strip()
    elif "<br" in h:
        lines = [re.sub(r"^\s*•\s*", "", x).strip() for x in re.split(r"<br\s*/?>", h)]
        lines = [x for x in lines if TAG.sub("", x).strip()]
        if lines and not QUOTE_START.match(lines[0]) and len(lines) > 1:
            lead = sentences(lines[0]); lines = lines[1:]
        units = [sentences(x) or [x] for x in lines]
    else:
        lead, units = _group(sentences(h))
    if len(units) <= 1 and not lead and not head:
        return None
    if len(units) == 1 and len(units[0]) == 1 and not lead:      # one short sentence: no list needed
        body = f'<p class="tp-one">{_badges(_options(units[0][0]))}</p>'
    else:
        body = (f'<p class="tp-lead">{_badges(" ".join(lead))}</p>' if lead else "") + \
               '<ul class="tp-list">' + "".join(_unit(u) for u in units) + "</ul>"
    if tail:
        body += f'<p class="tp-lead">{_badges(tail)}</p>'
    return head + body


def structure_traps(html):
    def sub(m):
        out = structure(m.group(1))
        return f'<aside class="note trap tp">{out}</aside>' if out else m.group(0)
    html = re.sub(r'<aside class="note trap">(.*?)</aside>', sub, html, flags=re.S)
    return re.sub(r'<aside class="note trap qt" data-src="([^"]*)"><ol>(.*?)</ol></aside>', qt_to_tp, html, flags=re.S)


VERD = {'F': 'False.', 'T': 'True.', 'D': 'Careful.', 'A': '', 'N': ''}


def qt_to_tp(m):
    """Rewritten traps (statement / verdict / reason items) in the bullet layout the summary sheets use."""
    lis = []
    for v, body in re.findall(r'<li data-v="(\w)">(.*?)</li>', m.group(2), re.S):
        st = re.search(r'<span class="qs">(.*?)</span>(?=\s*(?:<span class="qw">|$))', body, re.S)
        w = re.search(r'<span class="qw">(.*)</span>\s*$', body, re.S)
        st = st.group(1) if st else body
        c = (f'"{st}" <strong>{VERD[v]}</strong>' if v in 'FTD' else st)
        why = f'<ul class="tp-why"><li>{w.group(1)}</li></ul>' if w else ''
        lis.append(f'<li><div class="tp-c">{c}</div>{why}</li>')
    return (f'<aside class="note trap tp"><div class="tp-h"><span class="tp-l">Quiz trap:</span><span class="tp-s">{m.group(1)}</span></div>'
            f'<ul class="tp-list">{"".join(lis)}</ul></aside>')
