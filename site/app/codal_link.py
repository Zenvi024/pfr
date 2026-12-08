"""Find citations to codal provisions in text and turn them into pop-up links.

Keys look like "FC 36", "NCC 2180", "RPC 349", "RA11642 22", "ROC108 1",
"CONST II-12", "PD603 5". A key may carry a sub-paragraph after "#", e.g.
"FC 35#1", which the pop-up highlights.

Used by build.py (reviewer HTML and quiz text) and data_src/codal.py (labels).
"""
import re

NCC_SECTIONS = ("01_", "02_", "03_", "23_", "24_", "25_", "26_")

SUB = r"(?:\s?\((?:\d{1,2}|[a-z]{1,2})\))"
NUM = r"\d{1,4}(?:-[A-Z])?(?![\dA-Za-z])(?!\s*(?:years?|days?|months?|weeks?|hours?|%|per\s?cent)\b)"
ITEM = NUM + SUB + "*"
SEP = r"(?:\s*,\s*(?:and\s+|or\s+)?|\s+and\s+|\s+or\s+|\s*[–—-]\s*|\s+to\s+|\s*&\s*)"
LIST = ITEM + "(?:" + SEP + "(?:" + ITEM + "|" + SUB.replace(r"\s?", "") + "))*"

CODEW = (r"(?:FC|NCC|CC|RPC|MC|Family\s+Code|(?:New\s+)?Civil\s+Code|Revised\s+Penal\s+Code|Penal\s+Code"
         r"|P\.?\s?D\.?\s*(?:No\.\s*)?(?:603|1083)|Presidential\s+Decree\s+(?:No\.\s*)?(?:603|1083)|Code\s+of\s+Muslim\s+Personal\s+Laws|Muslim\s+Code)")
LAW = (r"(?:R\.?\s?A\.?\s*(?:No\.\s*)?\d{3,5}|Republic\s+Act(?:\s+No\.)?\s*\d{3,5}|Rule\s+\d{1,3}"
       r"|C\.?\s?A\.?\s*(?:No\.\s*)?142)")
SECW = r"(?:Secs?\.|Sections?)"
ARTW = r"(?:Arts?\.|Articles?|ART\.|ARTICLE)"

RX = re.compile(
    # 1987 Constitution: "Art. II, Sec. 12" / "Sec. 12, Art. II"
    r"(?P<const>\b(?:Art(?:icle)?\.?)\s+(?P<rom>[IVX]{1,5}),?\s+" + SECW + r"\s+(?P<cs>\d{1,2}))"
    r"|(?P<const2>\b" + SECW + r"\s+(?P<cs2>\d{1,2}),?\s+(?:of\s+)?Art(?:icle)?\.?\s+(?P<rom2>[IVX]{1,5})\b)"
    # Sections of a statute or rule: "Sec. 22, R.A. 11642" / "R.A. 11642, Sec. 22" / "Rule 108, Secs. 1–7"
    r"|(?P<sec>\b" + SECW + r"\s+(?P<sl>" + LIST + r")(?:,\s*|\s+of\s+(?:the\s+)?)(?P<law>" + LAW + r"))"
    r"|(?P<sec2>\b(?P<law2>" + LAW + r"),?\s+" + SECW + r"\s+(?P<sl2>" + LIST + r"))"
    # Articles: "FC Art. 26", "Art. 36, FC", "Article 41 of the Family Code", "Arts. 38–39"
    r"|(?P<art>(?:\b(?P<pre>" + CODEW + r")\s+)?\b" + ARTW + r"\s*(?P<al>" + LIST + r")"
    r"(?P<post>(?:,\s*|\s+of\s+(?:the\s+)?|\s+)(?P<pc>" + CODEW + r")\b(?!\s*(?:Arts?\.|Articles?|\d))|\s*\((?P<pc2>" + CODEW + r")\))?)"
    # Bare "NCC 2180", "FC 190(1)"
    r"|(?P<bare>\b(?P<bc>FC|NCC|RPC)\s+(?P<bl>" + LIST + r"))"
)

TOK = re.compile(r"(\d{1,4}(?:-[A-Z])?)((?:\s?\([^)]+\))*)|\(([^)]+)\)|([–—-]|\bto\b)")


def code_of(word, default):
    if not word:
        return default
    w = re.sub(r"\s+", " ", word).replace(".", "").upper()
    if w in ("FC", "FAMILY CODE"):
        return "FC"
    if w in ("NCC", "CC", "CIVIL CODE", "NEW CIVIL CODE"):
        return "NCC"
    if "PENAL" in w or w == "RPC":
        return "RPC"
    if "603" in w:
        return "PD603"
    if "1083" in w or "MUSLIM" in w or w == "MC":
        return "PD1083"
    return default


def law_of(word):
    w = re.sub(r"\s+", " ", word).upper()
    n = re.search(r"\d+", w).group(0)
    if w.startswith("RULE"):
        return f"ROC{n}"
    if "142" in w and ("C.A" in w or w.startswith("CA") or w.startswith("C A")):
        return "CA142"
    if w.startswith("C") and n == "142":
        return "CA142"
    return f"RA{n}"


def parse_list(s):
    """'35(1), (4), 36 and 38–40' -> [('35','1'), ('36',''), ('38',''), ('39',''), ('40','')]"""
    out, rng = [], False
    for m in TOK.finditer(s):
        n, subs, lone, dash = m.groups()
        if dash:
            rng = True
            continue
        if lone is not None:
            continue  # "(4)" continuing the previous article: keep the article once
        sub = ""
        if subs:
            sm = re.search(r"\(([^)]+)\)", subs)
            sub = sm.group(1) if sm else ""
        if rng and out and out[-1][0].isdigit() and n.isdigit():
            a, b = int(out[-1][0]), int(n)
            if 0 < b - a <= 15:
                out += [(str(x), "") for x in range(a + 1, b)]
        rng = False
        out.append((n, sub))
    return out


def find(text, default):
    """Yield (start, end, [keys]) for each citation in text."""
    for m in RX.finditer(text):
        g = m.groupdict()
        keys = []
        if g["const"] or g["const2"]:
            rom = g["rom"] or g["rom2"]; s = g["cs"] or g["cs2"]
            keys = [f"CONST {rom}-{s}"]
        elif g["sec"] or g["sec2"]:
            law = law_of(g["law"] or g["law2"])
            for n, sub in parse_list(g["sl"] or g["sl2"]):
                keys.append(f"{law} {n}" + (f"#{sub}" if sub else ""))
        elif g["art"]:
            code = code_of(g["pre"] or g["pc"] or g["pc2"], None)  # a prefix ("FC Art. 26") beats a suffix
            for n, sub in parse_list(g["al"]):
                keys.append((code, n, sub))
        elif g["bare"]:
            code = code_of(g["bc"], None)
            for n, sub in parse_list(g["bl"]):
                keys.append((code, n, sub))
        out = []
        for k in keys:
            if isinstance(k, tuple):
                code, n, sub = k
                out.append(((code or "?"), n, sub, code is None))
            else:
                out.append(k)
        yield m.start(), m.end(), out


# ---------- which code does a bare "Art. N" mean? ----------
# Order: (1) the same article cited with its code nearby in the same block ("FC 26 ... Art. 26 par. 2");
# (2) a code named earlier in the same sentence ("Under the Civil Code (Art. 144)", "now Art. 122");
# (3) an NCC-section cite of a Civil Code article that the Family Code repealed means the FC article;
# (4) subject cues for the numbers both Codes use (NCC 19-51 vs FC 19-51); (5) the section/topic default.
NCC_CUE = re.compile(r"\b(?:NCC|CC)\b|Civil\s+Code|\b[Oo]ld\s+(?:NCC|Arts?\b|(?:Civil\s+)?Code\b)|\b[Oo]ld\W{0,2}$|\bformer(?:ly)?\s+(?:Arts?\b|NCC|Civil)|\bformer(?:ly)?\W{0,2}$")
FC_CUE = re.compile(r"\bFC\b|Family\s+Code")
NOW_CUE = re.compile(r"\bnow\W{0,3}$")  # "(now Art. 122)": back to the context's own Code
SUBMARK = re.compile(r"\(\w{1,3}\)")
# foreign or superseded codes: not linked ("German Code Art. 138(2)", "Art. 56 of the Spanish Civil Code")
FOREIGN_BEFORE = re.compile(r"(?:German|Swiss|Spanish|French|Italian|Japanese|Mexican|Argentine|Portuguese|Louisiana|California|Napoleon(?:ic)?)(?:\s+(?:Civil\s+)?Code(?:\s+of\s+Obligations)?)?\s*$")
FOREIGN_AFTER = re.compile(r"^\s*(?:\(\w{1,3}\))*\s*(?:,\s*)?(?:of\s+the\s+)?(?:Spanish|German|Swiss|French|Mexican|Argentine|Portuguese|Code Napol|old Code\b|old Civil Code \(now)")
# hand-checked readings the rules cannot get (matched against the 120 characters before the cite + the cite)
OVERRIDES = [
    (r"Articles 101 and 88$", "NCC"),                       # Code Commission list: old NCC collusion rules
    (r"celebrated under the Civil Code \(Art\. 105$", "FC"),  # FC 105 2nd par. applies to CC-era regimes
    (r"Civil Code repealed \(Tolentino\): III \(Arts\. 52–96$", "NCC"),
    (r"mutual help and assistance \(Art\. 109$", "NCC"),      # Tolentino on the Civil Code duty to live together
    (r"Answer: Art\. 110$", "NCC"),                           # "Art. 110 [of the Civil Code] is repealed"
    (r"signed an Art\. 76$", "NCC"),                          # Donato: the Civil Code cohabitation affidavit
    (r"fourth degree \(Art\. 81\(3\)$", "NCC"),              # Civil Code incestuous marriages
    (r"joint efforts\. Article 144$", "NCC"),
    (r"co-ownership under Article 144$", "NCC"),
    (r"presumption under Article 160$", "NCC"),
]
# words right before the cite that settle it ("void under Art. 36")
BEFORE_ADJ = {
    36: (r"(?:void|nullity|null|declared|petition|annul\w*|ground)\b[^.;()]{0,20}$", r"prejudicial question\W{0,3}$"),
}
PD_CUE = re.compile(r"(?:P\.?\s?D\.?\s*(?:No\.\s*)?1083|Muslim\s+Code)\)?,?\s*$")
# words right after the cite that settle it ("an Art. 36 petition", "Art. 36 (prejudicial question)")
ADJ = {
    36: (r"^\W{0,3}(?:petition|nullity|ground|case|psycholog|marriage)", r"^\W{0,3}(?:prejudicial|NCC)"),
    26: (r"^\W{0,3}(?:par\.?\s*2|\(2\)|second paragraph|divorce)", r"^\W{0,3}(?:privacy|NCC)"),
}
SENT_END = re.compile(r"(?<!\bv)(?<!\bArt)(?<!\bArts)(?<!\bNo)(?<!\bSec)(?<!\bpar)(?<!\bcf)(?<!\bInc)(?<!\bCo)(?<!\bJr)[.!?]\s+(?=[A-Z“\"(])")
_M = "marriage|solemniz|contracting part|license|wedding|spouse|nullity|annul"
CUES = {  # number -> (FC cue, NCC cue)
    19: (r"license fee|indigent", r"abuse of rights?|good faith|honesty|justice|good customs|human relations|damages|breach of promise"),
    20: (r"120 days|license shall be valid", r"contrary to law|wil+fully or negligently|good customs|human relations|damages|breach of promise"),
    21: (r"legal capacity|consular|foreign(?:er)?s?\b", r"good customs|morals|wil+fully|seduc|breach of promise|human relations|damages|deceit|Wassmer|Baksh|Tanjanco|Hermosisima"),
    22: (r"marriage certificate", r"unjust enrichment|without just or legal ground"),
    23: (r"copies of the marriage certificate", r"benefited|without (?:fault|act)|indemnify"),
    26: (r"divorce|alien|foreign|par\.\s*2|second paragraph|remarry|abroad|Orbecido|Manalo|Van Dorn|Pilapil|Fujiki", r"privacy|dignity|peace of mind|meddl|pry|vex|humiliat|intrigu"),
    27: (r"articulo mortis|point of death", r"refus|neglect|public servant"),
    28: (r"barrio|no means of transportation|remote", r"unfair competition"),
    29: (r"affidavit|solemnizing officer", r"acquitt|reasonable doubt"),
    32: (r"military commander|absence of a chaplain", r"violat|freedom|liberties|public officer"),
    33: (r"Muslim|ethnic|tribal|custom", r"defamation|fraud|physical injur"),
    34: (r"five years|cohabit|ratification|without (?:a )?license", r"police|city or municipal|refus"),
    35: (r"marri|solemniz|below eighteen|bigam|mistake of fact|authority|void", r"independent civil action|criminal|preponderance"),
    36: (r"psycholog", None),
    37: (r"incestu", r"juridical capacity|capacity to act"),
    38: (r"public policy|step|in-law|adopt|collateral|kill", r"minority|insanity|imbecility|deaf|restrict|prodigal|civil interdiction"),
    39: (r"prescri|nullity", r"capacity to act|modify or limit|limit capacity"),
    40: (r"judicial declaration|remarr|nullity|bigam|subsequent marriage|Pulido", r"birth determines|personality|conceived|born"),
    41: (r"presumptive(?:ly)? dea|absent spouse|well-founded|subsequent marriage|reappear|bigam", r"foetus|fetus|intra-uterine|seven months|twenty-four hours|born alive|considered born"),
    42: (r"reappear|affidavit|terminat", r"extinguish|death"),
    43: (r"subsequent marriage|terminat|forfeit|bad.faith|innocent spouse|annul", r"surviv|simultaneous|calamity|who died first"),
    44: (r"bad.faith|subsequent marriage", r"juridical person|corporation"),
    45: (r"annul|voidable|fraud|force|intimidat|impoten|sexually|ratif|insan", r"juridical|corporation|association|foundation"),
    46: (r"fraud|conceal|pregnan|drug|homosex|lesbian|sexually", r"juridical person|acquire and possess"),
    47: (r"annul|prescri|ratif|cohabit|within five years", r"juridical|dissol"),
    48: (r"collusion|prosecut|fabricat|suppress", r"citizen"),
    49: (r"pendente|support of the spouses|custody", r"naturaliz"),
    50: (r"presumptive legitime|liquidat|annul|nullity|effects", r"domicile|residence|habitual"),
    51: (r"presumptive legitime|delivery", r"domicile|juridical person"),
}


def pick_code(n, default, before, after, near, db, codal=False):
    """near: {number: [(offset_from_cite, code)]} for explicit cites in the same block.
    codal: the cite is inside a quoted provision, which only ever cites its own Code bare."""
    if not n.isdigit():
        return default
    if codal:
        return default
    if default == "FC" and int(n) > 257:
        return "NCC"
    if default not in ("FC", "NCC"):
        return default
    both = f"FC {n}" in db and f"NCC {n}" in db
    if not both:
        return "FC" if f"FC {n}" in db else "NCC"
    # (1) same number cited with a code in this block: the nearest one
    if near.get(n):
        return min(near[n], key=lambda x: abs(x[0]))[1]
    if PD_CUE.search(before[-30:]):
        return "PD1083"
    b = BEFORE_ADJ.get(int(n))
    if b:
        if re.search(b[0], before[-40:], re.I):
            return "FC"
        if b[1] and re.search(b[1], before[-40:], re.I):
            return "NCC"
    a = ADJ.get(int(n))
    if a:
        if re.search(a[0], after[:30], re.I):
            return "FC"
        if re.search(a[1], after[:30], re.I):
            return "NCC"
    # (2) a code named earlier in the same sentence (not one that belongs to another cite: "NCC 15; Art. 35(1)")
    sent = RX.sub(lambda m: " " * len(m.group(0)), before[-140:])
    m = None
    for m in re.finditer(r"[;]\s+|" + SENT_END.pattern, sent):
        pass
    if m:
        sent = sent[m.end():]
    sent = sent[-70:]
    cues = [(x.end(), "NCC") for x in NCC_CUE.finditer(sent)] + [(x.end(), "FC") for x in FC_CUE.finditer(sent)]
    if NOW_CUE.search(sent):
        return default
    if cues:
        at, code = max(cues)
        gap = SUBMARK.sub("", sent[at:])
        # the cue must govern this cite: no closed "( ... )" or unmatched ")" between them
        depth, ok = 0, True
        for ch in gap:
            depth += ch == "("
            if ch == ")":
                depth -= 1
                if depth < 0 or depth == 0:
                    ok = False
                    break
        if ok:
            return code
    # (3) a Civil Code family-law article the FC repealed, cited bare in a Civil Code section
    if default == "NCC" and db[f"NCC {n}"].get("x"):
        return "FC"
    # (4) subject cues
    c = CUES.get(int(n))
    if c:
        win = before[-160:] + " " + after[:160]
        fc = re.search(c[0], win, re.I) if c[0] else None
        ncc = re.search(c[1], win, re.I) if c[1] else None
        if default == "FC" and ncc and not fc:
            return "NCC"
        if default == "NCC" and fc and not ncc:
            return "FC"
    return default


def explicit_near(text, s, e):
    """Explicit codes for article numbers cited in text (offsets relative to the cite at s..e)."""
    near = {}
    for m in RX.finditer(text):
        g = m.groupdict()
        code = None
        if g["art"]:
            code = code_of(g["pre"] or g["pc"] or g["pc2"], None); lst = g["al"]
        elif g["bare"]:
            code = code_of(g["bc"], None); lst = g["bl"]
        if not code or code not in ("FC", "NCC"):
            continue
        for n, _sub in parse_list(lst):
            off = m.start() - s if m.start() >= s else m.end() - e
            if abs(off) < 600:
                near.setdefault(n, []).append((off, code))
    return near


def resolve(raw, default, db, text=None, s=0, e=0, codal=False):
    """Turn find()'s raw keys into keys present in db (dropping the rest).
    text/s/e: the surrounding block and the cite's offsets, used to settle bare article numbers."""
    res = []
    near = None
    picked = {}
    imp = [k for k in raw if isinstance(k, tuple) and k[3]]
    if imp:
        near = explicit_near(text, s, e) if text else {}
        for k in imp:
            picked[k[1]] = pick_code(k[1], default, text[:s] if text else "", text[e:] if text else "", near, db, codal)
        if text:
            ctx = text[max(0, s - 120):e]
            for rx, c in OVERRIDES:
                if re.search(rx, ctx):
                    picked = {n: c for n in picked}
            if FOREIGN_BEFORE.search(text[max(0, s - 60):s]) or FOREIGN_AFTER.search(text[e:e + 50]):
                return []
        # one cite, one code: "Arts. 41, 51, 69 and 73" should not split between Codes
        votes = [picked[k[1]] for k in imp if f"FC {k[1]}" in db and f"NCC {k[1]}" in db and not (default == "FC" and k[1].isdigit() and int(k[1]) > 257)]
        if len(set(votes)) > 1:
            top = max(set(votes), key=lambda c: (votes.count(c), c == votes[0]))
            for k in imp:
                if f"{top} {k[1]}" in db and picked[k[1]] in ("FC", "NCC"):
                    picked[k[1]] = top
    for k in raw:
        if isinstance(k, tuple):
            code, n, sub, implicit = k
            if implicit:
                cands = [picked[n]]
                if default not in ("FC", "NCC"):
                    cands.append("NCC")
            else:
                cands = [code]
            for c in cands:
                if f"{c} {n}" in db:
                    res.append(f"{c} {n}" + (f"#{sub}" if sub else ""))
                    break
        else:
            base = k.split("#")[0]
            if base in db:
                res.append(k)
    seen, out = set(), []
    for k in res:
        if k not in seen:
            seen.add(k); out.append(k)
    return out


def label_code(label):
    for rx, c in ((r"\bFC\b|Family Code", "FC"), (r"\bRPC\b|Penal Code", "RPC"), (r"\bNCC\b|Civil Code", "NCC"),
                  (r"P\.?\s?D\.?\s*(?:No\.\s*)?603", "PD603"), (r"P\.?\s?D\.?\s*(?:No\.\s*)?1083", "PD1083")):
        if re.search(rx, label):
            return c
    return None


def section_default(secfile):
    return "NCC" if secfile.startswith(NCC_SECTIONS) else "FC"


PARTIAL = re.compile(r"relevant|summary|substance|original|\band\b|\bpars?\.|sentence|first|items?\b|last|\bpar\b|"
                     r"(?:Art|Sec)s?\.\s*[\dIVX]+[^,]*?\(\w+\)|\b\d+\s*\(\w+\)", re.I)


def parse_label(label, secfile):
    """Keys named by a reviewer codal label, and whether the block is the full provision."""
    d = label_code(label) or section_default(secfile)
    keys = []
    for _s, _e, raw in find(label, d):
        for k in raw:
            if isinstance(k, tuple):
                code, n, sub, implicit = k
                keys.append(f"{d if implicit else code} {n}" + (f"#{sub}" if sub else ""))
            else:
                keys.append(k)
    full = len(keys) == 1 and "#" not in keys[0] and not PARTIAL.search(label)
    return [k.split("#")[0] for k in keys], full


# ---------- output ----------
M0, M1, M2 = "", "", ""


def mark_text(text, default, db):
    """Plain text -> text with \\ue000keys\\ue001shown text\\ue002 markers (quiz data)."""
    if not text or not isinstance(text, str):
        return text
    out, last = [], 0
    for s, e, raw in find(text, default):
        keys = resolve(raw, default, db, text, s, e)
        if not keys:
            continue
        out += [text[last:s], M0, ",".join(keys), M1, text[s:e], M2]
        last = e
    out.append(text[last:])
    return "".join(out)


SKIP_TAGS = {"a", "script", "style", "svg", "button", "h2", "select", "textarea"}
VOID = {"br", "img", "input", "hr", "wbr", "meta", "link", "source", "col", "area", "base", "embed", "param", "track"}
TAG = re.compile(r"(<!--.*?-->|<[^>]+>)", re.S)


BLOCK_TAGS = {"p", "li", "td", "th", "div", "h2", "h3", "h4", "section", "ul", "ol", "tr", "table", "summary",
              "details", "figure", "blockquote", "dd", "dt"}


def link_html(html, secfile, db, aclass="cref"):
    """Wrap citations in a section's HTML with <a class=cref data-k=...> (text outside tags only)."""
    sec_def = section_default(secfile)
    parts = [p for p in TAG.split(html) if p]
    # block text (tags removed) so a bare "Art. N" can be read in the context of its whole paragraph
    blk, offs, texts, bid = [], [], {}, 0
    for p in parts:
        if p.startswith("<"):
            m = re.match(r"<\s*/?\s*([a-zA-Z0-9]+)", p)
            if m and m.group(1).lower() in BLOCK_TAGS:
                bid += 1
            blk.append(bid); offs.append(0)
        else:
            blk.append(bid); offs.append(len(texts.get(bid, ""))); texts[bid] = texts.get(bid, "") + p
    stack = []  # (tagname, skip?, code, codal?)
    out = []
    for i, p in enumerate(parts):
        if p.startswith("<"):
            out.append(p)
            if p.startswith("<!--") or p.startswith("<!"):
                continue
            m = re.match(r"<\s*(/?)\s*([a-zA-Z0-9]+)([^>]*)>", p)
            if not m:
                continue
            close, name, attrs = m.group(1), m.group(2).lower(), m.group(3)
            if name in VOID or p.endswith("/>"):
                continue
            if close:
                for j in range(len(stack) - 1, -1, -1):
                    if stack[j][0] == name:
                        del stack[j:]
                        break
            else:
                cls = re.search(r'class="([^"]*)"', attrs)
                cls = cls.group(1).split() if cls else []
                skip = name in SKIP_TAGS or "art" in cls or "viz" in cls or "cn" in cls
                cc = re.search(r'data-cc="([^"]+)"', attrs)
                stack.append([name, skip, cc.group(1) if cc else None, "codal" in cls])
            continue
        if any(x[1] for x in stack):
            out.append(p)
            continue
        # inside a codal block, the label's code is the default
        d, in_codal = sec_def, False
        for x in reversed(stack):
            if x[3]:
                d, in_codal = x[2] or sec_def, True
                break
        bt, off = texts.get(blk[i], p), offs[i]
        res, last = [], 0
        for s, e, raw in find(p, d):
            keys = resolve(raw, d, db, bt, off + s, off + e, in_codal)
            if not keys:
                continue
            res += [p[last:s], f'<a class="{aclass}" data-k="{",".join(keys)}" tabindex="0">', p[s:e], "</a>"]
            last = e
        res.append(p[last:])
        out.append("".join(res))
    return "".join(out)


def tag_codal_blocks(html, secfile):
    """Give each <div class="codal"> a data-ck with its keys, and record the label's code for linking."""
    def rep(m):
        lab = re.search(r'<span class="art">([^<]*)</span>', m.group(0))
        if not lab:
            return m.group(0)
        keys, _full = parse_label(lab.group(1), secfile)
        if not keys:
            return m.group(0)
        code = keys[0].split(" ")[0]
        return m.group(0).replace('<div class="codal">', f'<div class="codal" data-ck="{" ".join(k.replace(" ", "_") for k in keys)}" data-cc="{code}">', 1)
    return re.sub(r'<div class="codal">\s*<span class="art">[^<]*</span>', rep, html)
