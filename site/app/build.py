#!/usr/bin/env python3
"""Assemble the single-file study site.

Usage:
  python3 app/build.py --data example_data --out build/site.html

<data> must contain:
  course.config.json        title, topics, origins, presets, labels (see HANDOFF.md §4.2)
  quiz_bank/*.json          question items (schema in HANDOFF.md §4.3), concatenated in filename order
  reviewer/*.html           reviewer section fragments, concatenated in filename order (optional)
  drill/cloze.json          codal/rule fill-in cards (optional, [] if absent)
  drill/alter.json          spot-the-change cards (optional)
  drill/grids.json          fill-in grids (optional)
  videos.json               explainer videos for the Videos tab (optional; media files are published
                            next to the page, see video_src/publish_media.py)
"""
import json, glob, os, re, argparse, sys
here = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, here)
from codal_link import mark_text, link_html, tag_codal_blocks
from traps import structure_traps
from tol import structure_notes
from onepager import sheet
from probs import pull as pull_probs, template as probs_template
from polish import polish
from enumtags import tag_reviewer, items as enum_items
from provsheet import build as provsheet
import shutil
ap = argparse.ArgumentParser(); ap.add_argument('--data', default='example_data'); ap.add_argument('--out', default='build/site.html')
A = ap.parse_args()
J = lambda v: json.dumps(v, ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/')
def load(p, default):
    return json.load(open(p)) if os.path.exists(p) else default

cfg = json.load(open(os.path.join(A.data, 'course.config.json')))
items = []
for f in sorted(glob.glob(os.path.join(A.data, 'quiz_bank', '*.json'))): items += json.load(open(f))
_dup = [k for k in set(x['id'] for x in items) if sum(1 for y in items if y['id'] == k) > 1]
assert not _dup, f'duplicate quiz item ids: {sorted(_dup)[:5]}'
data = []
for x in items:
    o = {'i': x['id'], 't': x['topic'], 'o': x['origin'], 's': x.get('src', ''), 'y': x['type'], 'q': x.get('stem', ''),
         'c': x['choices'], 'a': x['answer'], 'e': x.get('explanation', '')}
    assert 0 <= o['a'] < len(o['c']), x['id']
    if x.get('statements'): o['st'] = x['statements']
    if x.get('key_note'): o['k'] = x['key_note']
    data.append(o)
# Structured explanations (quiz_explain/*.json, keyed by item id): r = the rule, a = the rule applied to the facts,
# w = one short reason per choice (MCQ), s = a verdict and reason per statement (pairs). Items without one keep 'e' alone.
xpl = {}
for f in sorted(glob.glob(os.path.join(A.data, 'quiz_explain', '*.json'))): xpl.update(json.load(open(f)))
_ids = {o['i']: o for o in data}
for k, v in xpl.items():
    assert k in _ids, f'quiz_explain: unknown item {k}'
    o = _ids[k]
    if o['y'] == 'mcq' and 'w' in v: assert len(v['w']) == len(o['c']), f'quiz_explain: {k} needs one reason per choice'
    if o['y'] == 'pair': assert len(v.get('s', [])) == len(o.get('st', [])), f'quiz_explain: {k} needs one line per statement'
    o['x'] = v
# Article pop-ups: data/codal.json (built by data_src/codal.py) holds the verbatim text; citations in the
# quiz text become \ue000keys\ue001text\ue002 markers and citations in the reviewer become <a class="cref">.
codal = load(os.path.join(A.data, 'codal.json'), {})
# Cross-references inside the codal text itself (FC 26 citing "Articles 35 (1) ... 37 and 38") become
# xr = [[paragraph, start, end, "keys"]] so the pop-up can open a cited article below the one being read.
XR_DEFAULT = {'FC': 'FC', 'RA10572': 'FC', 'RA9255': 'FC', 'RA6809': 'FC', 'PD603': 'PD603', 'RPC': 'RPC'}
from codal_link import find as _cfind, resolve as _cres
for _k, _c in codal.items():
    _d = XR_DEFAULT.get(_k.split(' ')[0], 'NCC'); _xr = []
    for _pi, _p in enumerate(_c.get('p', [])):
        for _s, _e, _raw in _cfind(_p, _d):
            try: _ks = _cres(_raw, _d, codal, _p, _s, _e, True) or []
            except Exception: _ks = []
            _ks = [x for x in _ks if x.split('#')[0] != _k and x.split('#')[0] in codal]
            if _ks: _xr.append([_pi, _s, _e, ','.join(_ks)])
    if _xr: _c['xr'] = _xr
NCC_TOPICS = set(cfg.get('nccTopics', ['laws', 'human', 'persons', 'names', 'absence', 'funerals', 'civreg']))
for o in data:
    d = 'NCC' if o['t'] in NCC_TOPICS else 'FC'
    for f in ('q', 'e', 'k'):
        if o.get(f): o[f] = mark_text(o[f], d, codal)
    for f in ('c', 'st'):
        if o.get(f): o[f] = [mark_text(x, d, codal) for x in o[f]]
    if o.get('x'):
        o['x'] = {k: ([mark_text(y, d, codal) for y in v] if isinstance(v, list) else mark_text(v, d, codal)) for k, v in o['x'].items()}
rev_files = sorted(glob.glob(os.path.join(A.data, 'reviewer', '*.html')))
rev_trp = {f: structure_traps(open(f).read()) for f in rev_files}
# Tolentino and professor notes laid out for reading (tol.py); the summary sheets keep working from rev_trp
# the reviewer shows quiz traps as written (prose); traps.py's bullet layout is kept only for the summary sheets
rev_src = {f: structure_notes(open(f).read(), cfg.get('profLabel', 'Professor')) for f in rev_files}
# written practice items (Q&A boxes, drills) leave the reviewer for the Quiz tab's "Written problems" (probs.py)
probs = {}
for f in rev_files:
    src = rev_src[f]
    rev_src[f], probs[f] = pull_probs(src, keep_scattered=True)
probs_html = probs_template([(f, (rev_trp[f], probs[f])) for f in rev_files], lambda h, f: link_html(h, os.path.basename(f), codal))
erows = enum_items(codal)
# shorthand tags on enumerations in the reviewer's own lists and tables (enumtags.py)
rev = '\n'.join(link_html(tag_reviewer(polish(tag_codal_blocks(rev_src[f], os.path.basename(f)), n + 1), codal, erows), os.path.basename(f), codal) for n, f in enumerate(rev_files))
# summary sheets: one compact page per section, built from the section's checklist, traps, cases (onepager.py)
sheets = '\n'.join(link_html(sheet(rev_trp[f])[1], os.path.basename(f), codal) for f in rev_files)
cl = [{k: x[k] for k in ('id', 'topic', 'art', 'text', 'accept', 'why') if k in x} for x in load(os.path.join(A.data, 'drill', 'cloze.json'), [])]
al = [{k: x[k] for k in ('id', 'topic', 'art', 'original', 'altered', 'why')} for x in load(os.path.join(A.data, 'drill', 'alter.json'), [])]
gr = load(os.path.join(A.data, 'drill', 'grids.json'), [])

t = open(os.path.join(here, 'template.html')).read()
d = os.path.join(here, 'drill')
js = open(os.path.join(d, 'drill.js')).read().replace('__CLOZE__', J(cl)).replace('__ALTER__', J(al)).replace('__GRIDS__', J(gr))
t = t.replace('__DRILLHTML__', open(os.path.join(d, 'drill.html')).read()).replace('__DRILLCSS__', open(os.path.join(d, 'drill.css')).read()).replace('__DRILLJS__', js)
for k, v in {'__TITLE__': cfg['title'], '__EYEBROW__': cfg['eyebrow'], '__INTRO__': cfg.get('intro', ''), '__CREDIT__': cfg.get('credit', ''), '__FOOTER__': cfg['footer'], '__PROF_LABEL__': cfg.get('profLabel', 'Professor')}.items():
    t = t.replace(k, v)
vd = os.path.join(here, 'video')
vids = load(os.path.join(A.data, 'videos.json'), [])

def vtt_cues(path):
    """[[start, end, text], ...] from a WebVTT file; captions ship inside the page because artifact hosting doesn't serve .vtt."""
    sec = lambda ts: sum(float(x) * m for x, m in zip(reversed(ts.replace(',', '.').split(':')), (1, 60, 3600)))
    out = []
    for block in re.split(r'\n\s*\n', open(path).read().replace('\r', '')):
        lines = [l for l in block.strip().split('\n') if l]
        k = next((i for i, l in enumerate(lines) if '-->' in l), None)
        if k is None: continue
        a, b = [x.strip().split(' ')[0] for x in lines[k].split('-->')]
        out.append([round(sec(a), 3), round(sec(b), 3), '\n'.join(lines[k + 1:])])
    return out

for v in vids:
    v['cues'] = vtt_cues(os.path.join(os.path.dirname(os.path.abspath(A.out)), v.pop('vtt')))
t = t.replace('__VIDEOCSS__', open(os.path.join(vd, 'video.css')).read()).replace('__VIDEOHTML__', open(os.path.join(vd, 'video.html')).read())
t = t.replace('__VIDEOJS__', open(os.path.join(vd, 'video.js')).read().replace('__VIDEOS__', J(vids)))
# Mock exam: the situationers in data/mock/*.json plus the Bar/QuAMTO quiz items recast as essay problems
# (facts as the problem; the keyed choice as the short answer, then the explanation with choice-by-choice talk removed).
CHOICE_TALK = re.compile(r'\((?:[a-e])\)|\b[Cc]hoices?\b|\boption [A-E]\b|\bsuggested answer marked\b|\bsource (?:version )?keyed\b')
mock = []
for f in sorted(glob.glob(os.path.join(A.data, 'mock', '*.json'))):
    for x in json.load(open(f)):
        d = 'NCC' if x['topic'] in NCC_TOPICS else 'FC'
        k = 'new' if x['src'].startswith('New') else 'sit'
        mock.append({'i': x['id'], 't': x['topic'], 'k': k, 'src': x['src'], 'q': mark_text(x['q'], d, codal), 'a': [mark_text(p, d, codal) for p in x['a']]})
for o in data:
    if not re.search(r'QuAMTO|Bar', o['s']) or o['y'] != 'mcq': continue
    plain_q = re.sub('\ue000[^\ue001]*\ue001([^\ue002]*)\ue002', r'\1', o['q'])
    if len(plain_q) < 140 or re.search(r'except|which of the following|all of the following|following (?:is|are)|_{3,}', plain_q, re.I): continue
    ans = o['c'][o['a']]
    if re.search(r'none of the|all of the|\bboth\b|\bneither\b', re.sub('\ue000[^\ue001]*\ue001([^\ue002]*)\ue002', r'\1', ans), re.I): continue
    body = [o['x']['r'], o['x']['a']] if o.get('x') and o['x'].get('r') and o['x'].get('a') else [o['e']]
    body = [' '.join(s for s in re.split(r'(?<=[.!?])\s+(?=[A-Z(])', p) if not CHOICE_TALK.search(s)) for p in body]
    src = re.sub(r'\s*\[[^\]]*\]', '', o['s'].split(';')[0]).strip().replace(' - ', ', ').replace(' – ', ', ')
    mock.append({'i': 'B' + o['i'], 't': o['t'], 'k': 'bar', 'src': src, 'q': o['q'], 'a': [ans.rstrip('.') + '.'] + [p for p in body if p.strip()]})
md = os.path.join(here, 'mock')
# the mock tab: the 50-item multiple-choice exam (mcq.*) sits above the essay problems (mock.*)
_mh = open(os.path.join(md, 'mock.html')).read().replace('id="mockTab" hidden>', 'id="mockTab" hidden>\n' + open(os.path.join(md, 'mcq.html')).read(), 1)
t = t.replace('__MOCKCSS__', open(os.path.join(md, 'mock.css')).read() + open(os.path.join(md, 'mcq.css')).read()).replace('__MOCKHTML__', _mh)
t = t.replace('__MOCKJS__', open(os.path.join(md, 'mock.js')).read().replace('__MOCK__', J(mock)) + '\n' + open(os.path.join(md, 'mcq.js')).read())
t = t.replace('__VIZCSS__', open(os.path.join(here, 'viz.css')).read()).replace('__VIZJS__', open(os.path.join(here, 'viz.js')).read())
t = t.replace('__STUDYCSS__', open(os.path.join(here, 'study.css')).read() + open(os.path.join(here, 'polish.css')).read()).replace('__STUDYHTML__', open(os.path.join(here, 'study.html')).read())
t = t.replace('__STUDYJS__', open(os.path.join(here, 'study.js')).read() + '\n' + open(os.path.join(here, 'polish.js')).read()).replace('__SHEETS__', sheets).replace('__PROVSHEET__', provsheet(codal, cfg['topics'])[0]).replace('__PROBS__', probs_html)
# fonts the reading panel offers that Google Fonts lacks (OpenDyslexic, SIL OFL) ship next to the page
fd = os.path.join(os.path.dirname(os.path.abspath(A.out)), 'fonts'); os.makedirs(fd, exist_ok=True)
for f in glob.glob(os.path.join(here, 'fonts', '*')): shutil.copy(f, fd)
t = t.replace('__CONFIG__', J(cfg)).replace('__DATA__', J(data)).replace('__REVIEWER__', rev).replace('__CODAL__', J(codal))
assert '__' not in ''.join(s for s in ['__CONFIG__', '__DATA__', '__REVIEWER__'] if s in t) , 'unfilled placeholder'
os.makedirs(os.path.dirname(os.path.abspath(A.out)), exist_ok=True)
open(A.out, 'w').write(t)
nlinks = rev.count('class="cref"') + sum(json.dumps(o, ensure_ascii=False).count('\ue000') for o in data)
print(f'wrote {A.out}: {len(t):,} bytes · {len(codal)} provisions, {nlinks} article links · {len(data)} questions · {len(mock)} mock problems · {len(cl)} cloze · {len(al)} alter · {len(gr)} grids · {len(vids)} videos')
