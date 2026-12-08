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

CODEW = (r"(?:FC|NCC|RPC|Family\s+Code|(?:New\s+)?Civil\s+Code|Revised\s+Penal\s+Code|Penal\s+Code"
         r"|P\.?\s?D\.?\s*(?:No\.\s*)?(?:603|1083)|Code\s+of\s+Muslim\s+Personal\s+Laws)")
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
    r"(?P<post>(?:,\s*|\s+of\s+(?:the\s+)?|\s+|\s*\()(?P<pc>" + CODEW + r")\b\)?)?)"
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
    if w in ("NCC", "CIVIL CODE", "NEW CIVIL CODE"):
        return "NCC"
    if "PENAL" in w or w == "RPC":
        return "RPC"
    if "603" in w:
        return "PD603"
    if "1083" in w or "MUSLIM" in w:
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
            code = code_of(g["pre"] or g["pc"], None)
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


def resolve(raw, default, db):
    """Turn find()'s raw keys into keys present in db (dropping the rest)."""
    res = []
    for k in raw:
        if isinstance(k, tuple):
            code, n, sub, implicit = k
            cands = [default] if not implicit else [default]
            if implicit:
                # a bare article number: the context's code, else the Civil Code for numbers past FC 257
                if default == "FC" and n.isdigit() and int(n) > 257:
                    cands = ["NCC"]
                elif default not in ("FC", "NCC"):
                    cands = [default, "NCC"]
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
        keys = resolve(raw, default, db)
        if not keys:
            continue
        out += [text[last:s], M0, ",".join(keys), M1, text[s:e], M2]
        last = e
    out.append(text[last:])
    return "".join(out)


SKIP_TAGS = {"a", "script", "style", "svg", "button", "h2", "select", "textarea"}
VOID = {"br", "img", "input", "hr", "wbr", "meta", "link", "source", "col", "area", "base", "embed", "param", "track"}
TAG = re.compile(r"(<!--.*?-->|<[^>]+>)", re.S)


def link_html(html, secfile, db, aclass="cref"):
    """Wrap citations in a section's HTML with <a class=cref data-k=...> (text outside tags only)."""
    sec_def = section_default(secfile)
    parts = TAG.split(html)
    stack = []  # (tagname, skip?, code)
    out = []
    for p in parts:
        if not p:
            continue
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
                for i in range(len(stack) - 1, -1, -1):
                    if stack[i][0] == name:
                        del stack[i:]
                        break
            else:
                cls = re.search(r'class="([^"]*)"', attrs)
                cls = cls.group(1).split() if cls else []
                skip = name in SKIP_TAGS or "art" in cls or "viz" in cls or "cn" in cls
                cc = re.search(r'data-cc="([^"]+)"', attrs)
                stack.append([name, skip, cc.group(1) if cc else None, "codal" in cls])
            continue
        if any(s[1] for s in stack):
            out.append(p)
            continue
        # inside a codal block, the label's code is the default
        d = sec_def
        for s in reversed(stack):
            if s[3]:
                d = s[2] or sec_def
                break
        txt = p
        res, last = [], 0
        for s, e, raw in find(txt, d):
            keys = resolve(raw, d, db)
            if not keys:
                continue
            res += [txt[last:s], f'<a class="{aclass}" data-k="{",".join(keys)}" tabindex="0">', txt[s:e], "</a>"]
            last = e
        res.append(txt[last:])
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
