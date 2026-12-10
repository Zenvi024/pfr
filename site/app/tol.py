"""Restructure the reviewer's Tolentino and professor (Uribe) notes for reading (used by build.py).

A Tolentino note is one long paragraph, sometimes with "<br><strong>Topic:</strong> …" sub-topics.
This turns it into
  header     : "Tolentino" + the label's topic as a tag
  sub-topics : each "Topic:" on its own line, its text below
  lists      : an inline run "(1) …, (2) …, and (3) …" (or (a), (b) …) becomes a numbered list,
               the lead-in ("there are two exceptions:") stays above it
  paragraphs : long text is split into short paragraphs at natural turns (But, However, Where …);
               the opening rule is set as a lead; "Tolentino believes …" sentences are tagged as his view
               and "Example: …" sentences as examples
  emphasis   : count phrases ("two general exceptions", "three requisites") are bolded
The words are not changed (list markers stay in the text; only the label's parentheses move into the tag)."""
import re
from traps import sentences, _mask, _unmask, TAG

NUMW = "two|three|four|five|six|seven|eight|nine|ten"
COUNT = re.compile(rf"\b(?:{NUMW})\s+(?:[a-z-]+\s+){{0,2}}?(?:exceptions|requisites|elements|requirements|grounds|kinds|classes|"
                   r"types|conditions|ways|facts|rules|effects|instances|cases|reasons|tests|limitations|qualifications|"
                   r"remedies|stages|periods|views|theories|systems|groups|categories|situations|consequences|purposes|"
                   r"characteristics|features|requisites|presumptions|actions|options|alternatives)\b")
RULE = re.compile(r"\b(?:[Aa]s a (?:general )?rule|[Tt]he general rule|Generally(?=,))")
VIEW = re.compile(r"^(?:<[^>]+>)*\s*(?:But |However, |Still, |Thus, )?(?:Tolentino|[Hh]e) (?:himself |also |further |rightly |instead )?(?:believes|thinks|submits|opines|"
                  r"criticizes|criticises|argues|disagrees|suggests|maintains|considers|doubts|prefers|is of the (?:view|opinion)|"
                  r"questions|finds|agrees|reads|regards|would|recommends|proposes|favors|notes that (?:this|the) (?:view|rule))\b"
                  r"|^(?:In )?Tolentino's (?:view|opinion)")
EXAMPLE = re.compile(r"^(?:<[^>]+>)*\s*(?:Examples?:|For example|For instance|Illustration:|E\.g\.|Thus, if |So if )")
TURN = re.compile(r"^(?:<[^>]+>)*\s*(?:But|However|Thus|Hence|Accordingly|Consequently|On the other hand|In contrast|"
                  r"Conversely|Where|When|If|Under|Unlike|Even|Still|Nevertheless|Moreover|Also|Finally|In private|"
                  r"In the|The rule|The exception|Exceptions?|An exception|As to|With respect to|Regarding|Tolentino)\b")
MARK = re.compile(r"(?<![\w)\]])\((\d{1,2}|[a-h]|i{1,3}|iv|vi{0,3}|ix|x)\)(?=\s)")
LABEL = re.compile(r"^(<strong>)?([A-Z][A-Za-z'’/ -]{1,40}?):(</strong>)?\s")
NOLABEL = {"Art", "Arts", "Sec", "Secs", "Section", "FC", "NCC", "RPC", "RA"}
_KIND = "tol"
PROF = "Uribe"
ROMAN = ["i", "ii", "iii", "iv", "v", "vi", "vii", "viii", "ix", "x"]


def _next(k):
    if k.isdigit():
        return str(int(k) + 1)
    if k in ROMAN and k != "x":
        return ROMAN[ROMAN.index(k) + 1]
    return chr(ord(k) + 1) if len(k) == 1 else None


def _depth_ok(s, tags, pos):
    """True when, at pos of the masked string s, no inline tag is open and we are outside quotes."""
    open_ = 0
    for m in re.finditer(r"\x00(\d+)\x01", s[:pos]):
        t = tags[int(m.group(1))]
        if t.startswith("</"):
            open_ -= 1
        elif not t.endswith("/>") and not t.lower().startswith("<br"):
            open_ += 1
    plain = re.sub(r"\x00\d+\x01", "", s[:pos])
    return open_ == 0 and plain.count('"') % 2 == 0 and plain.count("“") <= plain.count("”")


def _paren_depth(s, pos):
    d = 0
    for ch in re.sub(r"\x00\d+\x01", "", s[:pos]):
        d += ch == "("
        d -= ch == ")" and d > 0
    return d


def _enum(sent):
    """Split a sentence holding an inline (1) … (2) … run into (lead-in, [items]) or None."""
    s, tags = _mask(sent)
    marks = [m for m in MARK.finditer(s)]
    for i, m in enumerate(marks):
        if m.group(1) not in ("1", "a", "i"):
            continue
        run, want = [m], _next(m.group(1))
        for n in marks[i + 1:]:
            if n.group(1) == want:
                run.append(n)
                want = _next(want)
        if len(run) < 2:
            continue
        if not all(_depth_ok(s, tags, x.start()) and _paren_depth(s, x.start()) == 0 for x in run):
            continue
        cuts = [x.start() for x in run] + [len(s)]
        lead = _unmask(s[:cuts[0]], tags).rstrip()
        items = [_unmask(s[cuts[j]:cuts[j + 1]], tags).strip() for j in range(len(run))]
        items = [re.sub(r"^(\([^)]+\))\s*", r'<span class="tl-n">\1</span> ', it) for it in items]
        return lead, items
    return None


def _emph(h):
    """Bold count phrases and 'as a rule' outside existing tags."""
    s, tags = _mask(h)
    out, last = [], 0
    spans = sorted([m.span() for rx in (COUNT, RULE) for m in rx.finditer(s)])
    for a, b in spans:
        if a < last or not _depth_ok(s, tags, a) or "\x00" in s[a:b]:
            continue
        out.append(s[last:a] + "\x02" + s[a:b] + "\x03")
        last = b
    out.append(s[last:])
    return _unmask("".join(out), tags).replace("\x02", "<strong>").replace("\x03", "</strong>")


def _plain(h):
    return TAG.sub("", h)


def _block_enum(html):
    """Numbered items that start sentences ("… in three ways. (1) Annulment rests … (2) …"), each possibly
    several sentences long. Returns (lead, [items], tail) or None. The last item takes as many sentences as
    the longest earlier item; anything after it is the tail."""
    s, tags = _mask(html)
    def at_start(m):
        before = re.sub(r"\x00\d+\x01", "", s[:m.start()]).rstrip()
        return not before or before[-1] in ".:;!?\"”)" or bool(re.search(r"[;,]\s*(?:and|or)$", before))
    marks = [m for m in MARK.finditer(s)]
    for i, m in enumerate(marks):
        if m.group(1) not in ("1", "a", "i") or not at_start(m):
            continue
        run, want = [m], _next(m.group(1))
        for n in marks[i + 1:]:
            if n.group(1) == want and at_start(n):
                run.append(n)
                want = _next(want)
        if len(run) < 2 or not all(_depth_ok(s, tags, x.start()) and _paren_depth(s, x.start()) == 0 for x in run):
            continue
        cuts = [x.start() for x in run] + [len(s)]
        lead = _unmask(s[:cuts[0]], tags).strip()
        items = [_unmask(s[cuts[j]:cuts[j + 1]], tags).strip() for j in range(len(run))]
        k = max(len(sentences(it)) for it in items[:-1])
        last = sentences(items[-1])
        tail = ""
        if len(last) > k:
            items[-1], tail = " ".join(last[:k]), " ".join(last[k:])
        items = [re.sub(r"^(\([^)]+\))\s*", r'<span class="tl-n">\1</span> ', it) for it in items]
        return lead, items, tail
    return None


def _semis(sent):
    """'Competent proof includes: a; b; c; d.' -> (lead, [items]) when there are three or more parts."""
    s, tags = _mask(sent)
    plain_ok = lambda pos: _depth_ok(s, tags, pos) and _paren_depth(s, pos) == 0
    c = next((m.start() for m in re.finditer(r":\s", s) if plain_ok(m.start())), None)
    if c is None:
        return None
    cuts = [m.end() for m in re.finditer(r";\s+", s) if m.start() > c and plain_ok(m.start())]
    if len(cuts) < 2:
        return None
    bounds = [c + 1] + cuts + [len(s)]
    parts = [_unmask(s[bounds[j]:bounds[j + 1]], tags).strip() for j in range(len(bounds) - 1)]
    if min(len(_plain(x)) for x in parts) < 6:
        return None
    return _unmask(s[:c + 1], tags).strip(), parts


def _paras(html, lead=False):
    """Inline HTML -> short paragraphs, lists, view and example paragraphs."""
    be = _block_enum(html.strip())
    if be:
        ld, items, tail = be
        lst = '<ol class="tl-enum">' + "".join(f"<li>{_emph(it)}</li>" for it in items) + "</ol>"
        head = _paras(ld, lead) if _plain(ld).strip() else ""
        if head.endswith("</p>"):
            i = head.rfind("<p")
            if 'class="tl-view"' not in head[i:i + 30] and 'class="tl-ex"' not in head[i:i + 30]:
                head = head[:i] + head[i:].replace("<p>", '<p class="tl-in">', 1).replace('<p class="tl-lead">', '<p class="tl-lead tl-in">', 1)
        return head + lst + (_paras(tail) if _plain(tail).strip() else "")
    sents = sentences(html.strip())
    total = sum(len(_plain(x)) for x in sents)
    out, cur = [], []

    def flush():
        if cur:
            out.append(f"<p>{_emph(' '.join(cur))}</p>")
            cur.clear()

    for i, x in enumerate(sents):
        n = len(_plain(" ".join(cur)))
        en = _enum(x)
        if not en:
            sm = _semis(x)
            if sm:
                flush()
                out.append(f'<p class="tl-in">{_emph(sm[0])}</p><ul class="tl-semi">' + "".join(f"<li>{_emph(it)}</li>" for it in sm[1]) + "</ul>")
                continue
        if i == 0 and lead and total > 380 and len(sents) > 2 and not en and not LABEL.match(x):
            out.append(f'<p class="tl-lead">{_emph(x)}</p>')
            continue
        if en:
            ld, items = en
            if ld and (n > 320 or TURN.match(ld)):
                flush()
            if ld:
                cur.append(ld)
            if cur:
                out.append(f'<p class="tl-in">{_emph(" ".join(cur))}</p>')
                cur.clear()
            out.append('<ol class="tl-enum">' + "".join(f"<li>{_emph(it)}</li>" for it in items) + "</ol>")
            continue
        lm = LABEL.match(x)
        if lm and len(lm.group(2).split()) <= 5 and lm.group(2).split()[0] not in NOLABEL and not EXAMPLE.match(x) \
                and (lm.group(1) is None) == (lm.group(3) is None):
            flush()
            cur.append(f'<span class="tl-k">{lm.group(2)}:</span> ' + x[lm.end():])
            continue
        if _KIND == "tol" and VIEW.match(x):
            flush()
            if out and out[-1].startswith('<p class="tl-view">'):
                out[-1] = out[-1][:-4] + " " + _emph(x) + "</p>"
            else:
                out.append(f'<p class="tl-view"><span class="tl-tag uichrome">His view</span> {_emph(x)}</p>')
            continue
        if EXAMPLE.match(x):
            flush()
            lab = re.match(r"((?:<[^>]+>)*\s*)(Examples?|Illustration):", x)
            if lab:
                body = f'{lab.group(1)}<span class="tl-tag">{lab.group(2)}:</span>{_emph(x[lab.end():])}'
            else:
                body = f'<span class="tl-tag uichrome">Example</span> {_emph(x)}'
            out.append(f'<p class="tl-ex">{body}</p>')
            continue
        ln = len(_plain(x))
        if cur and (n + ln > 460 or (n >= 230 and TURN.match(x))):
            flush()
        cur.append(x)
    flush()
    return "".join(out)


def _segment(html, lead):
    """A run of inline HTML that may contain <ul>/<ol> blocks."""
    parts = re.split(r"(<(?:ul|ol)>.*?</(?:ul|ol)>)", html, flags=re.S)
    out = []
    for p in parts:
        if re.match(r"<(?:ul|ol)>", p):
            out.append(p.replace("<ul>", '<ul class="tl-ul">', 1))
        elif _plain(p).strip():
            out.append(_paras(p, lead and not out))
    return "".join(out)


def structure(inner, kind="tol"):
    global _KIND
    _KIND = kind
    m = re.match(r"\s*<strong>((?:[^<]|<em>[^<]*</em>){1,140}?)\s*([:.])?\s*</strong>\s*(:)?", inner)
    if not m or not (m.group(2) or m.group(3)):
        return None
    label, rest = m.group(1).strip(), inner[m.end():]
    name = "Tolentino" if kind == "tol" else PROF
    t = re.match(name + r"(?:'s)?\s*(?:\((.*)\)|(.*))$", label)
    if t:
        topic = (t.group(1) or t.group(2) or "").strip()
        who = name + "'s" if label.startswith(name + "'s") else name
        head = f'<div class="tl-h"><span class="tl-l">{who}</span>' + (f'<span class="tl-s">{topic}</span>' if topic else "") + "</div>"
    else:
        head = f'<div class="tl-h"><span class="tl-l">{label}</span></div>'
    segs = re.split(r"\s*<br\s*/?>\s*", rest.strip())
    body = []
    for k, seg in enumerate(segs):
        sm = re.match(r"(<strong>[^<]{1,70}:</strong>)\s*", seg)
        if sm and k > 0:
            sub = sm.group(1).replace("<strong>", '<strong class="tl-sub">', 1)
            body.append(f'<div class="tl-sec">{sub}{_segment(seg[sm.end():], False)}</div>')
        else:
            body.append(_segment(seg, k == 0))
    return head + "".join(body)


def structure_notes(html, prof=None):
    """Tolentino and professor notes (the professor's note class is "uribe"; prof is the label word, profLabel)."""
    global PROF
    PROF = prof or PROF
    def sub(m):
        kind, key = m.group(1), m.group(2) or ''   # "key": an important Tolentino note, kept open as a card
        out = structure(m.group(3), kind)
        return f'<aside class="note {kind} tn{key}">{out}</aside>' if out else m.group(0)
    return re.sub(r'<aside class="note (tol|uribe)( key)?">(.*?)</aside>', sub, html, flags=re.S)



if __name__ == "__main__":
    import sys
    for f in sys.argv[1:]:
        for m in re.finditer(r'<aside class="note \w+ tn">(.*?)</aside>', structure_notes(open(f).read()), re.S):
            print(m.group(1), "\n")
