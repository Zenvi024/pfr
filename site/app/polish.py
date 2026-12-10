"""Reading polish for reviewer fragments, applied at build time (content stays; only emphasis and layout change).

1. Chapter eyebrow ("Chapter 6") above the title, and a numbered style for headings (CSS counters read --chn).
2. The lede keeps its scope sentence; a "Cases in this chapter" strip of chips (one per case card, in order)
   replaces a plain "Cases: ..." list when the list carries no extra notes.
3. Case cards: facts before the first <strong>Held/Doctrine/Ruling</strong> are wrapped in .cfacts so the page can
   show holdings first and open the facts on demand. Cases the lede lists as supporting or "from the class
   reviewer" are marked .sup and get a quieter card.
4. Codal boxes: periods, ages, fractions and key qualifiers in bold, as in the article pop-ups.
"""
import html as H
import re

NUMW = "one|two|three|four|five|six|seven|eight|nine|ten|eleven|twelve|thirteen|fourteen|fifteen|sixteen|seventeen|eighteen|nineteen|twenty|twenty-one|twenty-five|thirty|forty|fifty|sixty|seventy|eighty|ninety|hundred"
BOLD = re.compile("|".join([
    rf"\b(?:within|after|before|at least|not (?:less|more) than|less than|more than|over|below|under|exceeding|until)?\s?(?:\d+|(?:{NUMW})(?:[\s-](?:{NUMW}))?)(?:\s?\(\d+\))?\s(?:consecutive\s|calendar\s|full\s)?(?:years?|months?|days?|hours?|weeks?)(?:\sof\sage|\sold)?\b",
    r"\b(?:one|two|three)-(?:half|third|thirds|fourth|fourths|fifth|fifths)\b",
    rf"\b(?:\d+|{NUMW})\s?(?:per\s?centum|per\s?cent|%)",
    r"\b(?:void(?:\sab\sinitio|\sfrom\sthe\sbeginning)?|voidable|shall not|cannot|may not|in no case|unless|except|exclusively|solidarily|subsidiarily|principally|in writing|public (?:instrument|document)|good faith|bad faith|irrevocabl[ey]|personally|prima facie|conclusive(?:ly)?|ipso facto|without prejudice|whether or not)\b",
]), re.I)
HELD = re.compile(r'<strong>\s*(?:Held|Ruling|Doctrine|Holding)\b[^<]*</strong>')
CASE = re.compile(r'<div class="case">(.*?)</div>', re.S)
SUP_SPLIT = re.compile(r'(?:Supporting cases\s*:|from the class reviewer(?: and the group report)?\s*,|plus\b)', re.I)


def _slug(s):
    return re.sub(r'[^a-z0-9]+', '-', H.unescape(re.sub('<[^>]+>', '', s)).lower()).strip('-')[:48]


def case_key(name):
    """'Republic v. Court of Appeals and Molina' -> 'molina'; 'Wassmer v. Velez' -> 'wassmer'."""
    n = H.unescape(re.sub('<[^>]+>', '', name))
    a, _, b = n.replace(' vs. ', ' v. ').partition(' v. ')
    a = re.sub(r'^(?:People(?: of the Philippines)?|Republic(?: of the Philippines)?|United States|Spouses|Sps\.|Heirs of|In re:?|In the Matter of)\s*', '', a).strip(' ,')
    if not a:
        b = re.sub(r'^(?:Court of Appeals|CA|IAC|Intermediate Appellate Court)(?:\s*(?:and|&)\s*)?', '', b).strip(' ,')
        a = b
    return re.split(r'[,(]', a)[0].strip().lower()


def _bold_codal(block):
    lab = re.match(r'(<div class="codal"[^>]*>\s*(?:<span class="art">.*?</span>)?)', block, re.S)
    head = lab.group(1) if lab else ''
    rest = block[len(head):]
    parts = re.split(r'(<[^>]+>)', rest)
    depth = 0
    for i, p in enumerate(parts):
        if p.startswith('<'):
            if re.match(r'<(a|b|strong)\b', p): depth += 1
            elif re.match(r'</(a|b|strong)>', p): depth = max(0, depth - 1)
            continue
        if depth or not p.strip(): continue
        parts[i] = BOLD.sub(lambda m: (m.group(0)[:len(m.group(0)) - len(m.group(0).lstrip())] + '<b>' + m.group(0).lstrip() + '</b>'), p)
    return head + ''.join(parts)


def polish(src, chapter):
    sec = re.search(r'<section class="rv" id="([^"]+)"', src)
    sid = sec.group(1) if sec else f'ch{chapter}'
    src = re.sub(r'<section class="rv" ', f'<section class="rv" style="--chn:\'{chapter}\'" ', src, 1)
    src = re.sub(r'(<h2>)', f'<div class="chap">Chapter {chapter}</div>\\1', src, 1)

    # supplementary cases named in the lede
    lede = re.search(r'<p class="lede">(.*?)</p>', src, re.S)
    sup = set()
    if lede:
        txt = H.unescape(re.sub('<[^>]+>', '', lede.group(1)))
        m = SUP_SPLIT.search(txt)
        if m:
            for nm in re.split(r',\s*|;\s*', txt[m.end():]):
                k = case_key(nm.strip(' .'))
                if k and len(k) > 2 and 'other' not in k: sup.add(k)

    cards, seen = [], set()

    def card(m):
        body = m.group(1)
        cn = re.search(r'<span class="cn">(.*?)</span>', body, re.S)
        name = cn.group(1) if cn else ''
        cid = f'c-{sid}-{_slug(name)}'
        while cid in seen: cid += 'x'
        seen.add(cid)
        k = case_key(name)
        is_sup = k in sup
        cards.append((cid, name, is_sup))
        h = HELD.search(body)
        pm = re.search(r'<p>', body)
        if h and pm and pm.end() < h.start() and len(re.sub('<[^>]+>', '', body[pm.end():h.start()]).strip()) > 40:
            body = body[:pm.end()] + '<span class="cfacts">' + body[pm.end():h.start()] + '</span>' + body[h.start():]
        cls = 'case sup' if is_sup else 'case'
        return f'<div class="{cls}" id="{cid}" data-ck="{H.escape(k)}">{body}</div>'

    src = CASE.sub(card, src)

    if lede and cards:
        inner = lede.group(1)
        txt = H.unescape(re.sub('<[^>]+>', '', inner))
        cm = re.search(r'(?:Syllabus cases|Cases)\s*:', inner)
        if cm and not re.search(r'\((?!\d{4}\))', H.unescape(re.sub('<[^>]+>', '', inner[cm.start():]))):
            inner = inner[:cm.start()].rstrip()
        chips, done = [], set()
        for cid, name, s in cards:
            n = re.sub('<[^>]+>', '', name).strip()
            if n.lower() in done: continue
            done.add(n.lower())
            chips.append(f'<a class="cchip{" sup" if s else ""}" href="#{cid}" data-go-case="{cid}">{n}</a>')
        key = '<span class="cc-key"><i></i>dashed: supporting cases (not on the syllabus)</span>' if any(c[2] for c in cards) else ''
        strip = (f'<details class="ccases uichrome"{" open" if len(chips) <= 12 else ""}><summary class="cc-lbl">Cases in this chapter '
                 f'<span class="cc-n">{len(chips)}</span></summary><div class="cc-list">{"".join(chips)}{key}</div></details>')
        src = src.replace(lede.group(0), f'<p class="lede">{inner}</p>{strip}', 1)

    src = re.sub(r'<div class="codal"[^>]*>.*?</div>', lambda m: _bold_codal(m.group(0)), src, flags=re.S)
    return src
