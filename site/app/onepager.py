"""Summary sheets ("one-pagers"): a compact last-minute page per reviewer section (used by build.py).

Nothing is written here; every line comes from the reviewer itself:
  Checklist   the section's "Last-minute checklist" / "Checklist: … in one page" (when it has one)
  Quiz traps  every trap note, as restructured by traps.py
  Cases       name + the first sentence of its Doctrine/Held (or of the digest)
  Provisions  (sections without a checklist) each codal block's label + its first sentence
  Professor   (sections without a checklist) the first sentence of each professor note
The page (study.js) prints them; it shrinks the type until a sheet fits one page of the chosen paper."""
import re
from html import unescape
from traps import sentences, TAG

CHECK_H = re.compile(r"checklist|in one page|at a glance", re.I)


def _first(html, n=1, cap=48):
    """First n sentences of an HTML fragment, capped at about `cap` words (tags kept balanced)."""
    ss = sentences(html.strip())
    out = " ".join(ss[:n]) if ss else html
    words = TAG.sub("", out).split()
    if len(words) > cap:
        # cut on a plain-text boundary: drop tags inside the cut part to keep it valid
        out = " ".join(TAG.sub("", out).split()[:cap]).rstrip(",;:") + "…"
    return out


def drop_viz(h):
    """Remove <div class="viz…">…</div> blocks (nested divs counted)."""
    while True:
        i = h.find('<div class="viz')
        if i < 0:
            return h
        depth, j = 0, i
        for m in re.finditer(r"<div\b|</div>", h[i:]):
            depth += 1 if m.group(0) == "<div" else -1
            if depth == 0:
                j = i + m.end()
                break
        else:
            return h[:i]
        h = h[:i] + h[j:]


def _h3_blocks(sec):
    parts = re.split(r"(?=<h3[ >])", sec)
    return [(re.sub(r"<[^>]+>", "", re.match(r"<h3[^>]*>(.*?)</h3>", p, re.S).group(1)).strip(), p) for p in parts if p.startswith("<h3")]


def _strip_ids(h):
    return re.sub(r'\sid="[^"]*"', "", h)


def sheet(sec_html):
    m = re.search(r'<section class="rv" id="([^"]+)" data-title="([^"]*)" data-short="([^"]*)"', sec_html)
    sid, title, short = m.groups()
    blocks = []
    check = [(t, p) for t, p in _h3_blocks(sec_html) if CHECK_H.search(t)]
    if check:
        body = "".join(re.sub(r"<h3[^>]*>.*?</h3>", "", p, flags=re.S) for t, p in check)
        body = drop_viz(body)                                               # interactive widgets do not print
        blocks.append(("Checklist", "op-check", _strip_ids(body)))
    traps = re.findall(r'<aside class="note trap[^"]*">(.*?)</aside>', sec_html, re.S)
    if traps:
        blocks.append(("Quiz traps", "op-traps", "".join(f'<div class="note trap tp">{t}</div>' for t in traps)))
    cases = []
    seen = set()
    for c in re.findall(r'<div class="case">(.*?)</div>', sec_html, re.S):
        nm = re.search(r'<span class="cn">(.*?)</span>', c, re.S)
        if not nm:
            continue
        name = TAG.sub("", nm.group(1)).strip()
        if name in seen:
            continue
        seen.add(name)
        cy = re.search(r'<span class="cy">(.*?)</span>', c, re.S)
        d = re.search(r"<strong>\s*(?:Doctrine|Held|Ruling|Rule)\s*:?\s*</strong>\s*:?\s*(.*)", c, re.S)
        txt = d.group(1) if d else re.sub(r'^.*?<p>', "", c, flags=re.S)
        txt = re.sub(r"</?p>", " ", txt)
        cases.append(f'<li><b class="cn">{name}</b>{" <span class=cy>" + TAG.sub("", cy.group(1)).strip() + "</span>" if cy else ""}: {_first(txt, 1, 26)}</li>')
    if cases:
        blocks.append(("Cases", "op-cases", f"<ul>{''.join(cases)}</ul>"))
    if not check:
        provs = []
        for c in re.findall(r'<div class="codal[^"]*">(.*?)</div>', sec_html, re.S):
            lab = re.search(r'<span class="art">(.*?)</span>', c, re.S)
            if not lab:
                continue
            body = c[lab.end():].split("<br>")[0]
            provs.append(f'<li><b>{TAG.sub("", lab.group(1)).strip().rstrip(".")}</b> {_first(body, 1, 38)}</li>')
        if provs:
            blocks.append(("Key provisions", "op-provs", f"<ul>{''.join(provs)}</ul>"))
        notes = [_first(n, 2, 50) for n in re.findall(r'<aside class="note uribe">(.*?)</aside>', sec_html, re.S)]
        if notes:
            blocks.append(("Professor's points", "op-prof", "<ul>" + "".join(f"<li>{n}</li>" for n in notes) + "</ul>"))
    inner = "".join(f'<section class="{cls}"><h4>{h}</h4>{b}</section>' for h, cls, b in blocks)
    return sid, f'<article class="sheet" data-sec="{sid}"><header class="sh-h"><span class="sh-e">Summary sheet</span><h3>{title}</h3><span class="sh-r">{short}</span></header><div class="sh-b">{inner}</div></article>'
