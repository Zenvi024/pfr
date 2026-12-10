"""Shorthand tags for enumerations: a one- or two-word name for each item of a listed provision,
after the style of Rj's reviewer ("[CONDONATION] FC 56(1)"), shown as a small maroon box.

The same words are used in the codal sheet (provsheet.py) and in the reviewer's own listings and tables
(tag_reviewer, run by build.py after polish). The verbatim provision boxes in the reviewer are left alone.
Where Rj gave a word it is used as he wrote it; the others follow his pattern."""
import html as H
import re

# article -> one tag per enumerated paragraph of the article, in the order the paragraphs appear in codal.json
TAGS = {
    'NCC 26': ['Privacy', 'Meddling', 'Intriguing', 'Humiliation'],
    'FC 2': ['Capacity', 'Consent'],
    'FC 3': ['Authority', 'License', 'Ceremony'],
    'FC 7': ['Judge', 'Clergy', 'Captain / pilot', 'Commander', 'Consul'],
    'FC 35': ['Underage', 'No authority', 'No license', 'Bigamous', 'Identity', 'Art. 53'],
    'FC 37': ['Lineal', 'Siblings'],
    'FC 38': ['Collateral', 'Step', 'In-laws', 'Adopter', "Adopter's spouse", "Adoptee's spouse",
              "Adopter's child", 'Co-adoptees', 'Killer'],
    'FC 43': ['Children', 'Forfeiture', 'Donations', 'Insurance', 'Succession'],
    'FC 45': ['Underage', 'Insane', 'Fraud', 'FIUI', 'Impotence', 'STD'],
    'FC 46': ['Conviction', 'Pregnancy', 'STD', 'Addiction'],
    'FC 47': ['Underage', 'Insane', 'Fraud', 'FIUI', 'Impotence / STD'],
    'FC 55': ['Violence', 'Pressure', 'Prostitution', 'Imprisonment', 'Addiction', 'Homosexuality',
              'Bigamy', 'Infidelity', 'Attempt', 'Abandonment'],
    'FC 56': ['Condonation', 'Consent', 'Connivance', 'Recrimination', 'Collusion', 'Prescription'],
    'FC 63': ['Live apart', 'Liquidation', 'Custody', 'Succession'],
    'FC 66': ['Terminated', 'Set aside'],
    'FC 73': ['Proper', 'Benefit'],
    'FC 74': ['Settlement', 'Code', 'Custom'],
    'FC 86': ['Not celebrated', 'No parental consent', 'Annulled', 'Legal separation', 'Resolutory', 'Ingratitude'],
    'FC 92': ['Gratuitous', 'Personal use', 'Prior children'],
    'FC 94': ['Support', 'Property D&O', 'Spouse D&O', 'Property expense', 'Sep. property expense', 'Vocation',
              'Antenuptial debts', 'Vocation - children', 'Advances', 'Litigation'],
    'FC 99': ['Death', 'Legal separation', 'Annulment / nullity', 'Judicial separation'],
    'FC 100': ['No support', 'Court authority', 'Solidary'],
    'FC 102': ['Inventory', 'Debts', 'Exclusive', 'Net assets', 'Legitimes', 'Dwelling'],
    'FC 109': ['Brought in', 'Gratuitous', 'Exchange', 'Exclusive money'],
    'FC 117': ['Onerous', 'Labor', 'Fruits', 'Treasure', 'Occupation', 'Livestock', 'Chance'],
    'FC 129': ['Inventory', 'Advances', 'Reimbursement', 'Debts', 'Exclusive', 'Movables', 'Net profits',
               'Legitimes', 'Dwelling'],
    'FC 135': ['Civil interdiction', 'Absentee', 'Loss of P.A.', 'Abandonment', 'Abuse of power', 'De facto separation'],
    'FC 150': ['Spouses', 'Parent-child', 'Ascendants', 'Siblings'],
    'FC 154': ['Spouses', 'Relatives'],
    'FC 155': ['Taxes', 'Debts prior', 'Mortgage', 'Services'],
    'FC 166': ['Physical impossibility', 'Incapacity', 'Living apart', 'Illness', 'Biological / scientific',
               'Artificial insemination'],
    'FC 168': ['Before 180 days', 'After 180 days'],
    'FC 171': ['Death - prescription', 'Death - filing', 'Death - born after'],
    'FC 172': ['Birth record', 'Admission', 'Possession', 'Other means'],
    'RA11642 21': ['Filipino', 'Guardian', 'Foster', 'Government abroad', 'Foreigner', 'Former Filipino',
                   "Spouse's child", 'Joint with Filipino', 'Legitimate', 'Illegitimate', 'Legal separation'],
    'RA11642 22': ['CDCLAA', 'Stepchild', 'Illegitimate', 'Adult', 'Foster', 'Rescinded', 'Orphan', 'Relative'],
    'RA11642 23': ['Adoptee 10+', 'Parents', 'Legit children', 'Illegit children', 'Spouse'],
    'RA11642 47': ['Maltreatment', 'Attempt', 'Abandonment'],
    'FC 195': ['Spouses', 'Legit lineal', 'Legit child', 'Illegit child', 'Siblings'],
    'FC 199': ['Spouse', 'Descendants', 'Ascendants', 'Siblings'],
    'FC 216': ['Grandparent', 'Sibling 21+', 'Custodian 21+'],
    'FC 220': ['Company', 'Love', 'Guidance', 'Health', 'Supervision', 'Represent', 'Obedience', 'Discipline', 'Others'],
    'FC 228': ["Parents' death", "Child's death", 'Emancipation'],
    'FC 229': ['Adoption', 'Guardian', 'Abandonment', 'Divestment', 'Absence'],
    'FC 231': ['Cruelty', 'Corruption', 'Begging', 'Lasciviousness'],
    'NCC 370': ['Maiden + his surname', 'First name + his surname', 'Mrs.'],
    'NCC 371': ['Court decree', 'Remarriage'],
    'NCC 391': ['Odysseus', 'War', 'Others'],
    'RA9048 4': ['Hard', 'Publicly accepted', 'No confusion'],
}

MARK = re.compile(r'\((\d{1,2}|[a-z])\)\s')
STOP = set('''which their there these those under shall other either where while about after before being their
            spouse spouses party parties marriage person child children whether provided against within thereof
            article articles family'''.split())


def words(t):
    return {w for w in re.findall(r'[a-z]{5,}', re.sub(r'<[^>]+>', ' ', t).lower()) if w not in STOP}


def items(codal):
    """{art: [(marker, words, tag)]}; checks that each tag list matches the article's enumerated paragraphs."""
    out = {}
    for art, tags in TAGS.items():
        rows = []
        for p in codal[art]['p']:
            m = MARK.search(p[:90])
            if m and (m.start() == 0 or p[:m.start()].rstrip().endswith('.')):
                rows.append((m.group(1), words(p[m.end():]), p))
        assert len(rows) == len(tags), (art, len(rows), len(tags))
        out[art] = [(mk, w, tag) for (mk, w, _), tag in zip(rows, tags)]
    return out


def chip(tag):
    return f'<span class="enl">{H.escape(tag)}</span>'


def pick(rows, marker, text, need=1):
    """The tag of the item numbered marker whose words best match text (None if no item fits)."""
    same = [r for r in rows if r[0] == marker]
    if len(same) == 1:   # the article is known and only one item bears this number
        return same[0][2]
    best, score = None, 0
    tw = words(text)
    for mk, w, tag in rows:
        if mk != marker:
            continue
        s = len(w & tw)
        if s > score:
            best, score = tag, s
    return best if score >= need else None


def tag_text(rows, e):
    """Insert a chip after every enumeration marker in an escaped paragraph e whose item it matches."""
    out, pos = [], 0
    ms = [m for m in MARK.finditer(e) if m.start() == 0 or re.search(r'(?:[;:.,…\]]|and|or|</span>)\s*$', e[:m.start()])]
    for i, m in enumerate(ms):
        seg = e[m.end(): ms[i + 1].start() if i + 1 < len(ms) else len(e)]
        t = pick(rows, m.group(1), seg)
        if t:
            out.append(e[pos:m.end()] + chip(t) + ' ')
            pos = m.end()
    return ''.join(out) + e[pos:]


# ---------------------------------------------------------------- reviewer
REF = re.compile(r'^\s*(?:<[^>]+>\s*)*(?:(Art\.|FC|NCC)\s*)?(\d{1,3})\s*\((\d{1,2}|[a-z])\)')
LEAD = re.compile(r'^(\s*(?:<(?:strong|b|em)>\s*)?)\((\d{1,2}|[a-z])\)(\s*(?:</(?:strong|b|em)>)?)\s*')


def _default_code(sec):
    fc = len(re.findall(r'<span class="art">Art\. \d+, FC', sec))
    ncc = len(re.findall(r'<span class="art">Art\. \d+, NCC', sec))
    if 'RA 11642' in sec[:3000] and fc + ncc < 3:
        return 'RA11642'
    return 'NCC' if ncc > fc else 'FC'


def tag_reviewer(src, codal, rows=None):
    """Chips in the reviewer's own lists, mind maps and tables (not in the verbatim provision boxes)."""
    rows = rows or items(codal)
    code = _default_code(src)
    ground = 'FC 45' if 'id="voidable-' in src else 'FC 55' if 'id="ls-' in src else None
    parts = re.split(r'(?=<h3\b)', src)
    out = []
    for part in parts:
        # the listed articles this part is about: its provision boxes, then any article it names
        cands = []
        for m in re.finditer(r'<span class="art">(?:Art\.|Sec\.|Section)\s*(\d+),?\s*(FC|NCC|R\.?A\.? ?11642)?', part):
            k = f'{"RA11642" if (m.group(2) or "").startswith("R") else (m.group(2) or code)} {m.group(1)}'
            if k in rows and k not in cands:
                cands.append(k)
        for m in re.finditer(r'\b(FC|NCC|Arts?\.)\s*(\d{1,3})\b', part):
            k = f'{code if m.group(1).startswith("Art") else m.group(1)} {m.group(2)}'
            if k in rows and k not in cands:
                cands.append(k)
        out.append(_tag_part(part, cands, rows, code, ground))
    return ''.join(out)


SKIP = re.compile(r'<(div class="codal|div class="chg|aside|details|figure class="viz"><span class="vk">Sort)', re.I)


INREF = re.compile(r'(?<![\w.(])((?:Arts?\.|FC|NCC)\s*)?(\d{1,3})\s?\((\d{1,2}|[a-z])\)(?!\s*<span class="enl"|\s*[–-]\s*\(|,\s*\(\d)')


def _inline(html_, rows, code, ground=None):
    """Chips after explicit item references ("Art. 35(1)", "FC 55(8)", "45(6)", "Ground (2)") in the text of a cell or heading."""
    def ref(m):
        pre = (m.group(1) or '').strip()
        art = f'{pre if pre in ("FC", "NCC") else code} {m.group(2)}'
        if art not in rows:
            return m.group(0)
        t = pick(rows[art], m.group(3), '', need=0)
        return m.group(0) + ' ' + chip(t) if t else m.group(0)

    def grd(m):
        t = pick(rows[ground], m.group(1), '', need=0) if ground in rows else None
        return m.group(0) + ' ' + chip(t) if t else m.group(0)
    segs = re.split(r'(<[^>]+>)', html_)
    for i in range(0, len(segs), 2):
        segs[i] = INREF.sub(ref, segs[i])
        if ground:
            segs[i] = re.sub(r'\bGround \((\d{1,2})\)', grd, segs[i])
    return ''.join(segs)


def _tag_part(part, cands, rows, code, ground=None):
    # protect the verbatim provision boxes, notes, dropdowns and sorters
    keep = []

    def hold(m):
        keep.append(m.group(0))
        return f'\x00{len(keep) - 1}\x00'
    for pat in (r'<div class="codal[^"]*">.*?</div>', r'<div class="chg">.*?</div></div>(?:</div>)?',
                r'<aside\b.*?</aside>', r'<details\b.*?</details>', r'<div class="sorter".*?</div>\s*</div>\s*</figure>'):
        part = re.sub(pat, hold, part, flags=re.S)

    def one(text_after, marker, art=None):
        if art:
            return pick(rows[art], marker, text_after, need=0) if art in rows else None
        best, sc = None, 1
        for a in cands:
            for mk, w, tag in rows[a]:
                if mk == marker:
                    s = len(w & words(text_after))
                    if s > sc or (s == sc and best is None and s >= 2):
                        best, sc = tag, s
        return best

    def li(m):
        open_, body = m.group(1), m.group(2)
        lm = LEAD.match(body)
        if lm:
            t = one(body[lm.end():], lm.group(2))
            if t:
                return open_ + body[:lm.end()].rstrip() + ' ' + chip(t) + ' ' + body[lm.end():]
            return m.group(0)
        rm = REF.match(body)
        if rm:
            a = f'{rm.group(1) if rm.group(1) in ("FC", "NCC") else code} {rm.group(2)}'
            t = one(body, rm.group(3), a) if a in rows else None
            if t:
                return open_ + body[:rm.end()] + ' ' + chip(t) + body[rm.end():]
        return m.group(0)
    part = re.sub(r'(<li\b[^>]*>)(.*?)(?=</li>|<ul|<ol)', li, part, flags=re.S)

    # table rows whose first cell is just "(n)": match against the whole row
    def tr(m):
        row = m.group(0)
        c = re.match(r'(<tr[^>]*>\s*<td[^>]*>\s*(?:<[^>]+>\s*)*)\((\d{1,2}|[a-z])\)', row)
        if not c:
            return _inline(row, rows, code)
        t = one(row, c.group(2))
        return row[:c.end()] + ' ' + chip(t) + row[c.end():] if t else row
    part = re.sub(r'<tr\b.*?</tr>', tr, part, flags=re.S)
    part = re.sub(r'(<h[34]\b[^>]*>)(.*?)(</h[34]>)', lambda m: m.group(1) + _inline(m.group(2), rows, code, ground) + m.group(3), part, flags=re.S)
    return re.sub(r'\x00(\d+)\x00', lambda m: keep[int(m.group(1))], part)
