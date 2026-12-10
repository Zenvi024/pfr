"""Reading polish for reviewer fragments, applied at build time (content stays; only emphasis and layout change).

1. Chapter eyebrow ("Chapter 6") above the title, and a numbered style for headings (CSS counters read --chn).
2. Textbook layout. Each run of case cards becomes a "What the cases say" block: one line per case (name, year,
   holding). The full card (facts in .cfacts) moves to a hidden .casebank and opens in the pop-up. The lede's plain
   "Cases: ..." list goes, and each part (h3) ends with "Cases in this part". Supporting cases (named as such in the
   lede, or "Related" bundles) are quieter.
3. Tolentino notes fold into a closed "Commentary (Tolentino)" line; single Q&A boxes become folded "Try it"
   panels; old or repealed Civil Code text in the Family Code chapters (4-22) folds behind "Old Civil Code text".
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

    # ---- cases: each run of case cards becomes a "What the cases say" block of holdings; the full card
    # (facts and all) moves to a hidden bank at the end of the section and opens in the pop-up ----
    cards, seen, bank = [], set(), []

    def one(body):
        cn = re.search(r'<span class="cn">(.*?)</span>', body, re.S)
        name = cn.group(1) if cn else ''
        cy = re.search(r'<span class="cy">(.*?)</span>', body, re.S)
        cite = cy.group(1) if cy else ''
        cid = f'c-{sid}-{_slug(name)}'
        while cid in seen: cid += 'x'
        seen.add(cid)
        k = case_key(name)
        plain = H.unescape(re.sub('<[^>]+>', '', name)).strip()
        related = bool(re.match(r'(?:Related|Other cases|Also)\b', plain))
        is_sup = k in sup or related
        if not related: cards.append((cid, name, is_sup))
        h = HELD.search(body)
        pm = re.search(r'<p>', body)
        full = body
        if h and pm and pm.end() < h.start() and len(re.sub('<[^>]+>', '', body[pm.end():h.start()]).strip()) > 40:
            full = body[:pm.end()] + '<span class="cfacts">' + body[pm.end():h.start()] + '</span>' + body[h.start():]
        cls = 'casefull sup' if is_sup else 'casefull'
        bank.append(f'<div class="{cls}" id="{cid}-card" data-ck="{H.escape(k)}">{full}</div>')
        # the holding shown in the text: what follows Held/Doctrine (or the whole note when there is no label)
        if h:
            hold = body[h.end():]
        else:
            hold = body[cn.end():] if cn else body
            hold = re.sub(r'^\s*<span class="cy">.*?</span>', '', hold, flags=re.S)
        hold = re.sub(r'^\s*(?:</?p>\s*)*', '', hold).strip()
        hold = re.sub(r'\s*</p>\s*<p>\s*', ' ', hold)
        hold = re.sub(r'(?:\s*</?p>)+\s*$', '', hold)
        hold = re.sub(r'^[:\s]+', '', hold)
        yr = re.findall(r'\b(1[89]\d\d|20\d\d)\b', H.unescape(cite))
        yrs = f' <span class="cy">({yr[-1]})</span>' if yr else (' <span class="cy">(supra)</span>' if 'supra' in cite.lower() else '')
        c2 = ' sup' if is_sup else ''
        if related:
            return f'<div class="jc rel{c2}"><span class="jrel">{H.escape(plain.rstrip(":"))}:</span> {hold}</div>'
        return f'<div class="jc{c2}" id="{cid}" data-ck="{H.escape(k)}"><button type="button" class="cn caseref" data-case="{cid}-card">{plain}</button>{yrs}<span class="jsep">.</span> {hold}</div>'

    def run(m):
        bodies = CASE.findall(m.group(0))
        items = [one(b) for b in bodies]
        n = sum(1 for i in items if 'class="jc rel' not in i)
        lab = 'What the case says' if n == 1 else 'What the cases say'
        return f'<div class="jur"><span class="jlab">{lab}</span>{"".join(items)}</div>\n'

    # hand-written syntheses: cards wrapped in <div class="cases-only"> go to the bank only (the prose above cites them)
    def only(m):
        out = []
        for b in CASE.findall(m.group(1)):
            one(b)
            cid, name, _ = cards[-1]
            out.append(f'<i class="jcm" id="{cid}" data-n="{H.escape(H.unescape(re.sub("<[^>]+>", "", name)).strip())}"></i>')
        return ''.join(out)
    src = re.sub(r'<div class="cases-only">((?:\s*<div class="case">.*?</div>)+)\s*</div>', only, src, flags=re.S)
    src = re.sub(r'(?:<div class="case">.*?</div>\s*)+', run, src, flags=re.S)
    if bank:
        src = src.replace('</section>', f'<div class="casebank" hidden>{"".join(bank)}</div></section>', 1)

    # the lede's plain "Cases: ..." list goes; each part (h3) ends with the cases cited in it instead
    if lede:
        inner = lede.group(1)
        cm = re.search(r'(?:Syllabus cases|Cases)\s*:', inner)
        if cm and not re.search(r'\((?!\d{4}\))', H.unescape(re.sub('<[^>]+>', '', inner[cm.start():]))):
            inner = inner[:cm.start()].rstrip()
        src = src.replace(lede.group(0), f'<p class="lede">{inner}</p>', 1)

    def further(seg):
        ids, names = [], set()
        for m in re.finditer(r'<div class="jc(?: sup)?" id="([^"]+)"[^>]*><button[^>]*>(.*?)</button>|<i class="jcm" id="([^"]+)" data-n="([^"]*)"', seg):
            cid, nm = (m.group(1), m.group(2)) if m.group(1) else (m.group(3), H.unescape(m.group(4)))
            if nm.lower() in names: continue
            names.add(nm.lower()); ids.append((cid, nm))
        if len(ids) < 2: return seg
        chips = ' · '.join(f'<button type="button" class="caseref" data-case="{i}-card">{H.escape(H.unescape(re.sub(r"\s*\(.*$", "", n)))}</button>' for i, n in ids)
        return seg.rstrip() + f'\n<p class="further uichrome"><span>Cases in this part:</span> {chips}</p>\n'

    parts = re.split(r'(?=<h3\b)|(?=<div class="casebank")', src)
    src = ''.join(further(p) if p.startswith('<h3') else p for p in parts)

    # Tolentino: quiet commentary, closed by default (the label's topic, if any, stays in the summary)
    def tol(m):
        inner = m.group(2)
        topic = ''
        hd = re.match(r'\s*<div class="tl-h">(.*?)</div>\s*', inner, re.S)
        lab = re.match(r'\s*<strong>\s*Tolentino\b([^<]*?):?\s*</strong>\s*', inner)
        if hd:
            inner = inner[hd.end():]
            sub_t = re.search(r'<span class="tl-s">(.*?)</span>', hd.group(1), re.S)
            topic = re.sub('<[^>]+>', '', sub_t.group(1)).strip() if sub_t else ''
        elif lab:
            inner = inner[lab.end():]
            topic = lab.group(1).strip()
        topic = H.unescape(topic).strip().strip('()').strip()
        topic = re.sub(r'^on\s+', '', topic)
        summ = 'Commentary (Tolentino)' + (f' {topic}' if topic.startswith('and ') else f': {topic}' if topic else '')
        return f'<details class="comm tolc"><summary>{H.escape(summ)}</summary><div class="commb">{inner}</div></details>'
    src = re.sub(r'<aside class="note tol( tn)?">(.*?)</aside>', tol, src, flags=re.S)

    # rewritten quiz traps: one item at a time (tap, swipe or arrows), or all of them
    LAB = {'F': 'False', 'T': 'True', 'D': 'Careful', 'A': 'Answer', 'N': 'Remember'}
    def qt(m):
        srcl, body = m.group(1), m.group(2)
        items = re.findall(r'<li data-v="(\w)">(.*?)</li>', body, re.S)
        k = len(items)
        lis = ''.join(f'<li class="qt-i{" on" if j == 0 else ""}" data-v="{v}"><span class="qv uichrome">{LAB[v]}</span>{b}</li>' for j, (v, b) in enumerate(items))
        nav = ('' if k < 2 else
               f'<span class="qt-nav uichrome"><span class="qt-n">1 / {k}</span>'
               '<button type="button" class="qt-b qt-p" aria-label="Previous trap">‹</button>'
               '<button type="button" class="qt-b qt-x" aria-label="Next trap">›</button>'
               '<button type="button" class="qt-all">Show all</button></span>')
        dots = '' if k < 2 else '<span class="qt-dots uichrome">' + ''.join(f'<i{" class=on" if j == 0 else ""}></i>' for j in range(k)) + '</span>'
        return (f'<aside class="note trap qt{" multi" if k > 1 else ""}" data-n="{k}"{" tabindex=0" if k > 1 else ""}>'
                f'<div class="qt-h"><span class="qt-l">Quiz trap{"s" if k > 1 else ""}</span><span class="qt-s">{srcl}</span>{nav}</div>'
                f'<ol class="qt-list">{lis}</ol>{dots}</aside>')
    src = re.sub(r'<aside class="note trap qt" data-src="([^"]*)"><ol>(.*?)</ol></aside>', qt, src, flags=re.S)

    # single Q&A boxes: folded "Try it" panels, answer hidden until asked
    def tryit(m):
        b = m.group(1)
        q = re.search(r'<p class="q">(.*?)</p>', b, re.S)
        qh = q.group(1) if q else ''
        rest = (b[:q.start()] + b[q.end():]) if q else b
        src_m = re.search(r'\((?:[^()]*?\b)?((?:19|20)\d\d)\s*(?:Bar|bar)[^()]*\)|\((?:Bar|bar)\s*((?:19|20)\d\d)[^()]*\)|\b(recit(?:ation)?)\b', H.unescape(qh))
        tag = ''
        if src_m:
            tag = f' <span>· {(src_m.group(1) or src_m.group(2)) + " bar" if (src_m.group(1) or src_m.group(2)) else "recit"}</span>'
        rest = re.sub(r'^\s*<p class="a">\s*<strong>\s*(?:Answer|Suggested answer)\s*:?\s*</strong>\s*:?\s*', '<p class="a">', rest.strip())
        # a short preview of the question, so stacked panels can be told apart while closed
        pt = H.unescape(re.sub(r'<[^>]+>', '', qh)).strip()
        lab = re.match(r'^[^.?!:]{0,70}:\s+', pt)
        if lab and not re.search(r'\b(is|are|was|were|has|had|may|can|will|did)\b', lab.group(0)):
            pt = pt[lab.end():]
        if len(pt) > 95:
            pt = pt[:95].rsplit(' ', 1)[0].rstrip(',;:') + '…'
        prev = f'<span class="tprev">{H.escape(pt)}</span>' if pt else ''
        return f'<details class="try"><summary><b class="tlab">Try it{tag}</b>{prev}</summary><div class="tq">{qh}</div><button type="button" class="reveal">Show answer</button><div class="ta">{rest}</div></details>'
    src = re.sub(r'<div class="ex">(.*?)</div>', tryit, src, flags=re.S)

    # old Civil Code text pasted into the Family Code chapters folds away (the ⇄ Compare dropdown has it in full)
    if 4 <= chapter <= 22:
        def oldcode(m):
            blk = m.group(0)
            lab = re.search(r'<span class="art">(.*?)</span>', blk, re.S)
            l = H.unescape(re.sub('<[^>]+>', '', lab.group(1) if lab else blk[:160]))
            if not re.search(r'NCC|Civil Code', l) or not re.search(r'repealed|old law|\bsource\b|for comparison|before Aug', l, re.I):
                return blk
            short = re.sub(r'\s*[\(\[].*$', '', l).strip(' .')
            return f'<details class="comm oldcode"><summary>Old Civil Code text: {H.escape(short)}</summary>{blk}</details>'
        src = re.sub(r'<div class="codal"[^>]*>.*?</div>', oldcode, src, flags=re.S)

    src = re.sub(r'<div class="codal"[^>]*>.*?</div>', lambda m: _bold_codal(m.group(0)), src, flags=re.S)
    return src
