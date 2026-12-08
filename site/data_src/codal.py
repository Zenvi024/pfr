"""Build data/codal.json: verbatim provisions shown in the site's article pop-ups.

Source text: the Supreme Court E-Library, via the lexifina/philippines-law mirror
(https://github.com/lexifina/philippines-law). Clone it (sparse is fine) and pass
the checkout path:

    python3 data_src/codal.py /path/to/philippines-law

Amendments the mirror does not fold in (R.A. 6809, 9255, 10572) are applied
here from the amending acts in the same mirror. Provisions missing from the
mirror (R.A. 9048) fall back to the reviewer's own codal blocks.
"""
import glob, json, os, re, sys
from html import unescape

HERE = os.path.dirname(os.path.abspath(__file__))
SITE = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(SITE, "app"))
from codal_link import parse_label  # noqa: E402

SRC = sys.argv[1] if len(sys.argv) > 1 else None
OUT = os.path.join(SITE, "data", "codal.json")

# (key prefix, mirror dir, file regex, unit, label format)
LAWS = [
    ("NCC", "ra/1950/386", r"art-0*(\d+)\.md", "Civil Code, Art. {n}"),
    ("FC", "eo/1988/209", r"art-0*(\d+)\.md", "Family Code, Art. {n}"),
    ("RPC", "act/1932/3815", r"art-0*(\d+)\.md", "Revised Penal Code, Art. {n}"),
    ("PD603", "pd/1974/603", r"art-0*(\d+)\.md", "P.D. 603, Art. {n}"),
    ("PD1083", "pd/1977/1083", r"art-0*(\d+)\.md", "P.D. 1083, Art. {n}"),
    ("RA8552", "ra/1998/8552", r"sec-0*(\d+)\.md", "R.A. 8552, Sec. {n}"),
    ("RA11642", "ra/2022/11642", r"sec-0*(\d+)\.md", "R.A. 11642, Sec. {n}"),
    ("RA11222", "ra/2019/11222", r"sec-0*(\d+)\.md", "R.A. 11222, Sec. {n}"),
    ("RA9255", "ra/2004/9255", r"sec-0*(\d+)\.md", "R.A. 9255, Sec. {n}"),
    ("RA6809", "ra/1989/6809", r"sec-0*(\d+)\.md", "R.A. 6809, Sec. {n}"),
    ("RA10572", "ra/2013/10572", r"sec-0*(\d+)\.md", "R.A. 10572, Sec. {n}"),
    ("RA10172", "ra/2012/10172", r"sec-0*(\d+)\.md", "R.A. 10172, Sec. {n}"),
    ("RA9262", "ra/2004/9262", r"sec-0*(\d+)\.md", "R.A. 9262, Sec. {n}"),
    ("RA9344", "ra/2006/9344", r"sec-0*(\d+)\.md", "R.A. 9344, Sec. {n}"),
    ("RA10630", "ra/2013/10630", r"sec-0*(\d+)\.md", "R.A. 10630, Sec. {n}"),
    ("CA142", "ca/1936/142", r"sec-0*(\d+)\.md", "C.A. 142, Sec. {n}"),
]
# Only these slices of the big codes are shipped (the rest are added if cited).
KEEP_ALL = {"FC", "RA8552", "RA11642", "RA11222", "RA9255", "RA6809", "RA10572", "RA10172", "CA142"}
KEEP_RANGE = {"NCC": (1, 413)}

HEAD_RX = re.compile(r"^(chapter|title|book|section \d+\.?\s*[-—–]|sub-?section|subchapter)\b", re.I)


def clean_lines(raw):
    lines = [l.strip() for l in raw.splitlines()]
    lines = [l for l in lines if l and not l.startswith("# ")]
    # trailing chapter/title headings belong to the next provision
    while lines:
        l = lines[-1]
        if HEAD_RX.match(l) or (len(l) < 90 and not re.search(r"[.;:,)\"'”’—–-]$", l) and not l.startswith("(")):
            lines.pop()
        else:
            break
    if lines:
        lines[0] = re.sub(r"^(?:ART(?:ICLE)?\.?|Art(?:icle)?\.?|SEC(?:TION)?\.?|Sec(?:tion)?\.?)\s*\d+[-A-Z]*\.\s*", "", lines[0])
    return lines


def amended_from(path):
    """Text inside the quotation marks of an amending section."""
    out = []
    for l in open(path, encoding="utf-8").read().splitlines()[2:]:
        l = l.strip()
        if l.startswith('"') or l.startswith("“"):
            out.append(l.strip('"“”'))
    if out:
        out[0] = re.sub(r"^(?:ART(?:ICLE)?\.?|Art(?:icle)?\.?)\s*\d+\.\s*", "", out[0])
    return out


def load_source():
    db = {}
    for pre, d, rx, lab in LAWS:
        for f in sorted(glob.glob(os.path.join(SRC, d, "*.md"))):
            m = re.fullmatch(rx, os.path.basename(f))
            if not m:
                continue
            n = int(m.group(1))
            lines = clean_lines(open(f, encoding="utf-8").read())
            if not lines:
                continue
            db[f"{pre} {n}"] = {"l": lab.format(n=n), "p": lines}
    for f in sorted(glob.glob(os.path.join(SRC, "rules-of-court", "rule-*", "sec-*.md"))):
        r = int(re.search(r"rule-0*(\d+)", f).group(1)); s = int(re.search(r"sec-0*(\d+)", f).group(1))
        if r in (61, 92, 108, 111, 129, 130, 131):
            db[f"ROC{r} {s}"] = {"l": f"Rules of Court, Rule {r}, Sec. {s}", "p": clean_lines(open(f, encoding="utf-8").read())}
    roman = {}
    for f in sorted(glob.glob(os.path.join(SRC, "constitution", "constitution", "art-*-sec-*.md"))):
        m = re.search(r"art-0*(\d+)-sec-0*(\d+)\.md$", f)
        if not m:
            continue
        a, s = m.groups()
        a = int(a); s = int(s)
        rn = to_roman(a)
        db[f"CONST {rn}-{s}"] = {"l": f"1987 Constitution, Art. {rn}, Sec. {s}", "p": clean_lines(open(f, encoding="utf-8").read())}
    return db


def to_roman(n):
    out = ""
    for v, s in ((10, "X"), (9, "IX"), (5, "V"), (4, "IV"), (1, "I")):
        while n >= v:
            out += s; n -= v
    return out


def split_merged(db):
    """The mirror sometimes runs the next article into this one ("Art. 50. Family relations ...")."""
    for k in list(db):
        pre, n = k.split(" ")
        if not n.isdigit():
            continue
        ps = db[k]["p"]
        for i in range(1, len(ps)):
            if re.match(r"(?:ART|Art)\.\s*\d+\.", ps[i]):
                rest = ps[i:]
                db[k]["p"] = ps[:i]
                nk = f"{pre} {int(n) + 1}"
                if nk not in db:
                    rest[0] = re.sub(r"^(?:ART|Art)\.\s*\d+\.\s*", "", rest[0])
                    db[nk] = {"l": db[k]["l"].rsplit(" ", 1)[0] + f" {int(n) + 1}", "p": rest}
                break


# OCR slips in the mirror, checked against the printed Code
TYPO = {
    "FC 35": [("not failing under", "not falling under")],
    "FC 50": [("delivery of third presumptive", "delivery of their presumptive")],
    "FC 171": [("If he should died", "If he should die")],
    "FC 172": [(" roved", " proved")],
    "FC 174": [("entitled to the legitimate and other", "entitled to the legitime and other")],
    "FC 218": [("engaged in child are shall", "engaged in child care shall")],
    "RA11642 47": [(" bot ", " not ")],
    "PD1083 45": [("tafwld", "tafwid")],
    "ROC61 1": [("commence ment", "commencement")],
    "RPC 333": [("inter course", "intercourse")],
}


def fix_typos(db):
    for k, subs in TYPO.items():
        if k in db:
            for a, b in subs:
                db[k]["p"] = [p.replace(a, b) for p in db[k]["p"]]


def apply_amendments(db):
    A = lambda p: os.path.join(SRC, p)
    fix = {
        "FC 73": ("ra/2013/10572/sec-001.md", "As amended by R.A. 10572 (2013)."),
        "FC 111": ("ra/2013/10572/sec-002.md", "As amended by R.A. 10572 (2013)."),
        "FC 176": ("ra/2004/9255/sec-001.md", "As amended by R.A. 9255 (2004)."),
        "FC 234": ("ra/1989/6809/sec-001.md", "As amended by R.A. 6809 (1989)."),
        "FC 236": ("ra/1989/6809/sec-003.md", "As amended by R.A. 6809 (1989)."),
    }
    for k, (p, note) in fix.items():
        db[k]["p"] = amended_from(A(p)); db[k]["n"] = note
    for k in ("FC 235", "FC 237"):
        db[k]["n"] = "Repealed by R.A. 6809, Sec. 2 (1989). Original text shown for reference."
        db[k]["x"] = 1
    for k in ("FC 26", "FC 36"):
        db[k]["n"] = "As amended by E.O. 227 (1987)."
    db["FC 39"]["n"] = "As amended by E.O. 227 and R.A. 8533 (1998)."
    for n in range(183, 194):
        k = f"FC {n}"
        if k in db:
            db[k]["n"] = "Domestic adoption is now governed by R.A. 11642 (2022), which repealed R.A. 8552; read this article with that law."
    for n in range(1, 414):
        k = f"NCC {n}"
        if k not in db:
            continue
        if 52 <= n <= 215 or 255 <= n <= 304 or 311 <= n <= 355 or 397 <= n <= 406:
            db[k]["n"] = "Repealed by FC Art. 254 (eff. Aug. 3, 1988). Old Civil Code text shown for comparison."
            db[k]["x"] = 1
        elif 216 <= n <= 254:
            db[k]["n"] = "Old Civil Code family-law text; the Family Code (Arts. 149–162) now governs."
            db[k]["x"] = 1
    for k in db:
        if k.startswith("RA8552 "):
            db[k]["n"] = "R.A. 8552 was repealed by R.A. 11642 (2022)."
            db[k]["x"] = 1
        if k.startswith("RPC "):
            db[k].setdefault("n", "Original 1930 text; penalties may since have been amended (e.g., R.A. 10951).")
        if k.startswith("CA142 "):
            db[k].setdefault("n", "Original 1936 text; amended by R.A. 6085 (1969).")


def reviewer_blocks():
    """[(key, inner_html, label, full?)] for each codal block in the reviewer."""
    out = []
    for f in sorted(glob.glob(os.path.join(SITE, "data", "reviewer", "*.html"))):
        s = open(f, encoding="utf-8").read()
        sec = os.path.basename(f)
        for b in re.findall(r'<div class="codal"[^>]*>(.*?)</div>', s, re.S):
            m = re.search(r'<span class="art">([^<]*)</span>', b)
            if not m:
                continue
            label = m.group(1).strip()
            keys, full = parse_label(label, sec)
            body = b[m.end():].strip()
            out.append((keys, body, label, full))
    return out


# Where the reviewer's typed text is the better copy (the mirror is OCR'd, and its
# Rules of Court are the 1964 text), it wins, unless it leaves words out.
FORCE_REV = {"FC 177", "CA142 1"}
FORCE_SRC = {"NCC 2", "FC 73", "FC 111", "FC 176", "FC 234", "FC 236", "FC 238"}
NOTE_REV = {
    "FC 177": "As amended by R.A. 9858 (2009).",
    "CA142 1": "As amended by R.A. 6085 (1969).",
    "ROC111 2": "Revised Rules of Criminal Procedure (2000).",
    "ROC130 25": "Revised Rules on Evidence (2019).",
}


def rev_paras(body):
    t = re.sub(r"\s*(?:<br\s*/?>|</li>|</p>)\s*", "\n", body)
    t = unescape(re.sub(r"<[^>]+>", "", t))
    t = re.sub(r"\s*\((?:as amended|repealed)[^)]*\)\.?", "", t)
    t = re.sub(r"([;:](?:\s+(?:and|or))?)\s+(?=\((?:\d{1,2}|[a-z]{1,2})\)\s)", r"\1\n", t)
    return [p.strip() for p in t.split("\n") if p.strip()]


def words(s):
    return [w for w in re.findall(r"[\w’']+", s.lower()) if not re.fullmatch(r"\d+a?|n", w)]


def use_reviewer(k, rev, src):
    if k in FORCE_REV or k.startswith("ROC") or k.startswith("RA9048"):
        return True
    if k in FORCE_SRC:
        return False
    import difflib
    a, b = words(" ".join(rev)), words(" ".join(src))
    if a == b:
        return False
    sm = difflib.SequenceMatcher(None, a, b, autojunk=False)
    missing = sum(j2 - j1 for t, i1, i2, j1, j2 in sm.get_opcodes() if t in ("insert", "replace"))
    extra = sum(i2 - i1 for t, i1, i2, j1, j2 in sm.get_opcodes() if t in ("delete", "replace"))
    return missing <= 3 and extra <= 25 and sm.ratio() > 0.9


def norm(s):
    s = unescape(re.sub(r"<[^>]+>", "", s))
    s = re.sub(r"\([0-9a-z, ]+\)\s*$", "", s.strip())
    return re.sub(r"[^a-z0-9]", "", s.lower())


def fc_sources(db):
    """FC article -> ([source keys], amended?) from the source note that ends each article: "(109a)",
    "(53a, 55a)", "(161a, 162a, 163a, 202a-205a)", "(27a, E.O. 91 and PD 603)". "(n)" means new."""
    out = {}
    for k, v in db.items():
        if not k.startswith("FC ") or not v["p"]:
            continue
        m = re.search(r"\(([^()]*\d[^()]*)\)\s*\.?\s*$", v["p"][-1])
        if not m or re.search(r"amended|Rule|Sec", m.group(1)):
            continue
        note = m.group(1)
        pre = "PD603" if re.search(r"P\.?\s?D\.?\s*603", note) else "NCC"
        note = re.sub(r"E\.\s?O\.\s?(?:No\.\s*)?\d+|P\.?\s?D\.?\s*(?:No\.\s*)?603|R\.?\s?A\.?\s*\d+", " ", note)
        keys, amended = [], False
        for a, sa, b in re.findall(r"(\d+)([a-z]?)(?:\s*-\s*(\d+)[a-z]?)?", note):
            amended = amended or sa == "a"
            for n in range(int(a), int(b or a) + 1):
                keys.append(f"{pre} {n}")
        if keys:
            out[k] = (keys, amended)
    return out


def cited_keys(db):
    """Every key the quiz bank or the reviewer cites (resolved against the full mirror)."""
    from codal_link import find, resolve, section_default
    ncc_topics = {"laws", "human", "persons", "names", "absence", "funerals", "civreg"}
    keys = set()
    for f in glob.glob(os.path.join(SITE, "data", "quiz_bank", "*.json")):
        for it in json.load(open(f, encoding="utf-8")):
            d = "NCC" if it.get("topic") in ncc_topics else "FC"
            parts = [it.get("stem"), it.get("explanation"), it.get("key_note")] + list(it.get("statements") or []) + list(it.get("choices") or [])
            for t in parts:
                if isinstance(t, str):
                    for s_, e_, raw in find(t, d):
                        keys.update(k.split("#")[0] for k in resolve(raw, d, db, t, s_, e_))
    for f in glob.glob(os.path.join(SITE, "data", "reviewer", "*.html")):
        d = section_default(os.path.basename(f))
        t = unescape(re.sub(r"<[^>]+>", " ", open(f, encoding="utf-8").read()))
        for s_, e_, raw in find(t, d):
            keys.update(k.split("#")[0] for k in resolve(raw, d, db, t, s_, e_))
    return keys


def main():
    if not SRC:
        sys.exit("usage: codal.py /path/to/philippines-law")
    db = load_source()
    split_merged(db)
    fix_typos(db)
    # the mirror sometimes glues the next section's heading onto an article ("SECTION 2. — 'Idda.")
    for v in db.values():
        while len(v["p"]) > 1 and re.match(r"(?:SECTION|CHAPTER|TITLE|BOOK)\s+[\w.]+\s*—", v["p"][-1]):
            v["p"].pop()
    apply_amendments(db)
    sources = fc_sources(db)
    blocks = reviewer_blocks()
    # reviewer bold terms per key; fallback text where the mirror lacks the provision
    strong = {}
    for keys, body, label, full in blocks:
        for k in keys:
            for t in re.findall(r"<strong>(.*?)</strong>", body):
                t = unescape(re.sub(r"<[^>]+>", "", t)).strip()
                if 2 < len(t) < 90:
                    strong.setdefault(k, set()).add(t)
        if len(keys) == 1 and full:
            k = keys[0]
            paras = rev_paras(body)
            if k in db and not use_reviewer(k, paras, db[k]["p"]):
                continue
            old = db.get(k, {})
            db[k] = {"l": old.get("l") or label.rstrip(". "), "p": paras, "r": 1}
            if old.get("n") and k not in FORCE_REV:
                db[k]["n"] = old["n"]
            if old.get("x"):
                db[k]["x"] = old["x"]
            if k in NOTE_REV:
                db[k]["n"] = NOTE_REV[k]
            elif k.startswith("RA9048"):
                db[k]["n"] = "From the reviewer's codal text (R.A. 9048 as amended by R.A. 10172)."
    # ship a subset: whole family-law statutes + NCC Book I + anything cited anywhere
    cited = cited_keys(db)
    keep = {}
    for k, v in db.items():
        pre, n = k.split(" ", 1)
        ok = pre in KEEP_ALL or k in cited or pre.startswith("RA9048")
        if pre in KEEP_RANGE and n.isdigit():
            lo, hi = KEEP_RANGE[pre]
            ok = ok or lo <= int(n) <= hi
        if ok:
            st = sorted(strong.get(k, ()), key=len, reverse=True)
            if st:
                v["b"] = st
            keep[k] = v
    # NCC vs FC comparison: each FC article lists the Civil Code (or P.D. 603) articles it came from
    for k, (srcs, amended) in sources.items():
        if k not in keep:
            continue
        have = [x for x in srcs if x in db]
        for x in have:
            if x not in keep:
                keep[x] = db[x]
        if have:
            keep[k]["s"] = have
            if not amended:
                keep[k]["sv"] = 1          # taken without change ("(109)", not "(109a)")
    # diff report: reviewer full blocks that disagree with the mirror text
    diffs = []
    for keys, body, label, full in blocks:
        if len(keys) == 1 and full and keys[0] in keep and not keep[keys[0]].get("r"):
            a = norm(body); b = norm(" ".join(keep[keys[0]]["p"]))
            if a != b and not (a in b or b in a):
                diffs.append((keys[0], label))
    json.dump(keep, open(OUT, "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"), sort_keys=True)
    print(f"{len(keep)} provisions -> {OUT} ({os.path.getsize(OUT)//1024} KB)")
    print(f"{len(diffs)} reviewer blocks differ from the mirror:")
    for k, l in diffs:
        print("  ", k, "|", l)


if __name__ == "__main__":
    main()
