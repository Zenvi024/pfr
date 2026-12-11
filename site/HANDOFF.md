# Study-site kit: handoff for a new AI agent

This kit lets you rebuild, for a new law subject, the study website that was built for a UP Law student's Persons and Family Relations (PFR) course. Read this whole file before touching the user's new materials.

The first build (PFR, Atty. Uribe) is included as a **worked example**, not as a template to copy blindly. The next subject is **Constitutional Law** with a **different professor who tests differently**. Your first real job is to work out how *that* professor tests, then decide which parts of this system fit.

---

## 0. Contents of the kit

```
HANDOFF.md                 this file (context, decisions, pipeline, lessons)
README.md                  60-second quick start
app/
  template.html            the single-page app shell (quiz, reviewer, drill tabs); placeholders filled by build.py
  build.py                 assembles one self-contained HTML file from a data folder
  print_pdf.py             renders the reviewer sections to a printable PDF (cover, contents, page numbers)
  drill/drill.html|css|js  the Drill tab (spaced review, fill-in-the-blank, spot-the-change, grids)
  drill/grids.py           how the PFR grids were authored (example of a grid data file)
specs/                     the exact prompts given to sub-agents at each pipeline stage (PFR-specific wording; adapt)
example_data/              the complete PFR data set, in the formats build.py expects
  course.config.json       title, topics, presets, source labels
  quiz_bank/*.json         467 verified questions
  reviewer/*.html          9 reviewer sections (~200,000 words)
  drill/cloze.json, alter.json, grids.json
reference_build/pfr-quiz-bank.html   the finished PFR site, for looking at behaviour
tests/                     Playwright smoke tests (quiz flow, drill flow)
```

Build the example to see it work:

```bash
python3 app/build.py --data example_data --out build/site.html
CHROMIUM=/path/to/chromium node tests/smoke_quiz.js build/site.html   # needs playwright installed
python3 app/print_pdf.py --data example_data --out build/reviewer.pdf --size 8.5in,13in
```

---

## 1. The user

- **Vinzen "Zen" Borja**, first-year JD student, University of the Philippines College of Law (2026–27). Call him **Zen**. Use "Vinzen Borja" only in formal/student-identity contexts.
- Preferences: grammatically correct writing; APA 7 citations unless told otherwise; 12-hour time; Philippine pesos; SI units; concise replies.
- He works under time pressure (quizzes "today", midterms "in two days"). He wants **depth and accuracy**, explicitly asked to "double check for accuracy", and wants to know **where each question came from**.
- He prints on **8.5 × 13 in (folio)** paper.
- He reviews on phone and laptop. Progress lives in the browser's localStorage, so tell him to stick to one device during a crunch.

## 2. What happened in the PFR build (chronological)

1. **Quiz bank.** He uploaded the syllabus, a treatise (Tolentino, scanned with no text layer), two block reviewers, and a 1,237-page merged PDF of samplexes (past quizzes/exams with answer keys), class transcripts, recitation logs and bar Q&A compilations. He asked for an HTML quiz site with explanations and retakes, all samplex questions included **verbatim**, new questions written in the professor's style, every item **marked samplex or new**, topic dividers, and **coverage presets** (quiz 1, quiz 2, midterms). Result: 467 questions, each with an origin tag, source label, explanation, and a "key note" wherever a circulated answer key was wrong or the point was debatable.
2. **Reviewer tab.** He asked for an encyclopedic, rule-book-style reviewer: provisions, exceptions, exceptions to exceptions, treatise commentary, cases, doctrines, and everything the professor said in class, cross-checked against the quiz bank. Result: 9 sections, a searchable sidebar table of contents, and labelled callouts.
3. **Printable PDF** of the whole reviewer (323 pages, folio).
4. **Retention features.** He asked for suggestions first ("suggest only, don't implement"), then chose four: spaced repetition, codal fill-in-the-blank, spot-the-alteration, and fill-in grids. The full suggestion list, including the unbuilt ones, is in §9.
5. **This kit.**

Working pattern that worked: he states the goal and the deadline. The agent does the work in parallel (sub-agents per page range or per topic), verifies independently, publishes, and replies in a few lines covering what changed and what he should double-check.

## 3. Pipeline (how the content was produced)

Every stage used parallel sub-agents with a written spec file (see `specs/`). A **separate verification pass by a fresh agent** after each authoring pass caught real errors every time, including wrong case holdings, a wrong answer index, outdated law, and invented citations. Don't skip it.

| Stage | What | Spec |
|---|---|---|
| A. Text extraction | `pdftotext -layout` and a non-layout version with `=== PAGE n ===` markers. Scanned PDFs (no text layer) must be read as page images with the Read tool, 20 pages per call. Map the big compilation by page: grep keyword density per page to find where the samplexes, transcripts and bar Q&As sit. | — |
| B. Raw extraction | One agent per page range pulls every in-coverage question **verbatim**, with the source's answer and reasoning, and flags answers it believes are wrong. Agents never silently fix a key: they put the fix in `corrected_answer` with a `flag`. | `01_extract_raw_questions.md` |
| C. Dedupe hints | Cluster near-duplicates (SequenceMatcher > 0.85 on normalized text) and pass the clusters to the next stage as **hints only**. The professor reuses statements with one word changed, so automatic merging would destroy distinct items. | — |
| D. Finalize per topic | One agent per topic group: dedupe, decide the correct answer under current law, convert essays into MCQs, write explanations, fill coverage gaps with new items, and validate the JSON. | `02_finalize_question_bank.md` |
| E. Verify bank | A fresh agent per topic file checks every answer index against its explanation, checks legal accuracy, and edits in place with a changelog. | `03_verify_question_bank.md` |
| F. Reviewer sections | One agent per syllabus section, writing restricted-HTML fragments. Every case on the syllabus must appear. The section is cross-checked against the bank, and conflicts are written to a file. | `04_write_reviewer_section.md` |
| G. Verify reviewer | A fresh agent per section checks quotations against the source text, removes fabricated or uncertain details (deleting a year rather than guessing it), and adds any missing syllabus cases. | `05_verify_reviewer_section.md` |
| H. Drill cards | Fill-in-the-blank and spot-the-change cards from verbatim provision text, validated by script (exactly one blank; a word-diff yields exactly one changed region). The grids were hand-written by the main agent because they are high-stakes summary tables. | `06_author_drill_cards.md` |
| I. Build, test, publish | `build.py` → Playwright smoke tests at 400px and 1280px in light and dark → publish as an Artifact (same URL on every update). | — |

Scale reference: about 8 extraction agents, 5 finalize agents, 5 verify agents, 9 reviewer agents, 9 reviewer verifiers and 2 drill-card agents. Sub-agents can hit rate limits mid-run. When that happens, check which output files are complete (closing tag present, parses) and relaunch only the missing ones with a tighter word budget.

## 4. The app

### 4.1 Architecture

- **One self-contained HTML file** (about 2 MB) with all data inlined as JSON. There are no external requests apart from Google Fonts. This is required by the Artifact host (strict content security policy). See §7.
- Tabs: **Quiz bank** | **Reviewer** | **Drill**.
- State lives in localStorage, with every access wrapped in try/catch. Keys: `pfr_hist` (last result per question), `pfr_srs` (spaced-repetition schedule), `pfr_topics`, `pfr_orig`, `pfr_tab`, `pfr_sec`, `pfr_dtopics`, `pfr_dtypes`. Each Artifact has its own origin, so prefixes don't collide; renaming them is optional.
- `build.py` fills these placeholders: `__CONFIG__ __DATA__ __REVIEWER__ __DRILLHTML__ __DRILLCSS__ __DRILLJS__ __CLOZE__ __ALTER__ __GRIDS__ __TITLE__ __EYEBROW__ __INTRO__ __FOOTER__ __PROF_LABEL__`.

### 4.2 `course.config.json`

```json
{
 "title": "…", "eyebrow": "Course · Subject · Professor", "intro": "one paragraph (HTML allowed)",
 "footer": "legend explaining the source tags (HTML allowed)",
 "profLabel": "label for the professor-remark callout in the reviewer legend",
 "pairInstruction": "default stem for two-statement items (only if the professor uses them)",
 "topics": [{"key":"…","name":"…","range":"Arts. … / Sections …"}],
 "origins": [{"key":"samplex","label":"Samplex"}, …],
 "presets": [{"id":"q1","name":"Quiz 1","sub":"…","topics":["…"]}, {"id":"mid","name":"Midterms","sub":"…","topics":"all"}]
}
```

The `origin` keys `samplex`, `recit`, `bar` and `new` have tag colours in CSS (`.tag.samplex` etc.). If you add a new origin key, add a `.tag.<key>` rule.

### 4.3 Question item schema (`quiz_bank/*.json`)

```json
{
 "id": "R-12", "topic": "<topic key>", "origin": "samplex|recit|bar|new",
 "src": "human-readable source label(s)",
 "type": "tf|mcq|pair",
 "stem": "question text (pair: instruction or facts, may be empty)",
 "statements": ["1. …", "2. …"],
 "choices": ["…"],
 "answer": 0,
 "explanation": "plain text, cites the provision or case and explains why each option is right or wrong",
 "key_note": null
}
```

- `statements` is for the `pair` type only. `choices` has no letter prefixes; tf is exactly `["True","False"]`. `answer` is a 0-based index.
- `key_note` is set only where the circulated key differs from the bank's answer or the point is debatable.
- `pair` is the "two statements → Both true / Both false / 1 true 2 false / 1 false 2 true" format. Use it only if the new professor uses it.

### 4.4 Reviewer fragment format (`reviewer/NN_slug.html`)

```html
<section class="rv" id="slug" data-title="Full title" data-short="Short label"> … </section>
```

Allowed inside the section: `h2` (once), `p.lede`, `h3` with a unique `id` prefixed by the slug (these build the table of contents), `h4`, `p`, `ul/ol/li`, `strong/em/br`.

| Element | Use |
|---|---|
| `div.codal > span.art` | verbatim provision text |
| `div.case > span.cn + span.cy + p` | case block |
| `aside.note.uribe` | **professor's remarks** (class name kept for CSS; label comes from `profLabel`) |
| `aside.note.trap.qt` | quiz traps (tap-through card; see §4.7) |
| `aside.note.tol` | treatise commentary |
| `aside.note.warn` | updates and conflicting views |
| `div.ex > p.q + p.a` | worked application examples |
| `div.tw > table` | tables |

No inline styles or scripts. Validate tag balance with `html.parser`.

### 4.5 Drill data

- **cloze.json:** `{"id","topic","art","text":"… [[answer]] …","accept":["alt forms"],"why"}`. Exactly one `[[…]]`. The matcher strips case and punctuation and treats number words and numerals ("five" = "5") as equal. It also ignores unit words (days, years, months, hours, consecutive).
- **alter.json:** `{"id","topic","art","original","altered","why"}`. The altered text must differ from the original in **exactly one contiguous word span**; the rest must match character for character. The app computes the span. The user sees only the altered text and taps the changed word (for a deletion, the word next to the gap counts). The original is revealed afterwards. Showing both at once turns it into a comparison exercise instead of a recall drill.
- **grids.json:** `{"id","topic","title","src","cols":[{"h","t":"pick|num"}],"rows":[{"h","topic"?,"c":[cell…]}]}`. For `pick` columns, the cell value is a string and the options are drawn from the same column. For `num` columns, the cell is a list of accepted answers. Blank cells on "Check" are revealed but not scheduled.
- **Spaced-repetition engine** (drill.js): steps of 1 min, 10 min, 1 h, 6 h, 1 day, 2 days, 4 days. Again resets to the first step; Hard keeps the step at half its interval (minimum 5 minutes); Good moves up one step; Easy moves up two (minimum 6 hours). A card answered wrong is re-inserted about three cards later in the same round. Answers in the Quiz tab also feed the schedule. The intervals suit a crunch of days, not months; stretch them for a longer horizon.

### 4.6 Article pop-ups, universal search, quiz keys

- `data/codal.json` holds the verbatim provisions (key → label `l`, paragraphs `p`, note `n`, `x` = repealed/superseded, `b` = reviewer-bolded phrases, `r` = text taken from the reviewer). Rebuild it with `python3 data_src/codal.py <checkout of github.com/lexifina/philippines-law>` (a sparse checkout of `ra/1950/386 eo/1988/209 act/1932/3815 constitution rules-of-court` and the family-law R.A.s is enough). The mirror is the Supreme Court E-Library, OCR'd: `TYPO` fixes known slips, `split_merged` repairs run-together articles, amendments the mirror lacks (R.A. 6809, 9255, 10572) are applied from the amending acts, and the reviewer's typed codal block wins when it agrees word-for-word apart from at most three missing words (`use_reviewer`, `FORCE_REV`, `FORCE_SRC`). It prints the blocks that still disagree.
- `app/codal_link.py` finds citations ("Art. 36", "Arts. 35(1), (4) and 36", "Art. 41 of the Family Code", "NCC 2180", "Sec. 22, R.A. 11642", "Rule 108, Secs. 1–7", "Art. II, Sec. 12"). A bare article number takes the context's code: quiz items by topic (NCC for laws/human/persons/names/absence/funerals/civreg, FC otherwise; FC numbers above 257 fall to the NCC), reviewer text by section, and inside a codal block by its label. build.py wraps reviewer citations in `<span class="cref" data-k>` and marks quiz text with `\ue000keys\ue001text\ue002`; in the page `esc()` drops the markers and `escL()` turns them into links. Live quiz choices are not linked (they are disabled buttons and would give hints); explanations, key notes, stems, the results list and Browse are. Drill and video text is not linked.
- Context rules (`pick_code`, in order), because a bare "Art. 21" in a Family Code section can still mean the Civil Code: (1) the same number cited with an explicit code nearby in the block; (2) a Muslim Code cue ("P.D. 1083), Art. 22") or a fixed phrase right before or after the cite (`BEFORE_ADJ`, `ADJ`: "void under Art. 36" is FC, "Art. 36 prejudicial" is NCC); (3) a code named earlier in the same clause ("Under the Civil Code (Art. 76"), unless a closed parenthesis or another cite intervenes, and "now Art. N" keeps the section default; (4) a repealed Civil Code family-law article (`x`) cited bare in a Civil Code section goes to the FC; (5) subject words within 160 characters (`CUES`: "Wassmer", "good customs", "damages" → NCC 21; "psycholog" → FC 36); else the default. A list ("Arts. 19, 21 or 22") takes the majority code. `OVERRIDES` pin the few quotes no rule catches. Articles of foreign codes ("German Code Art. 823", "Art. 56 of the Spanish Civil Code") are left unlinked. To audit after editing reviewer text, diff the cites of two builds and read every change.
- The header search (`/`) covers codal text, reviewer blocks, cases and quiz items. Quiz keys: 1–9 or A–E choose, Enter/→ next, ← back, F focus mode, Esc, ? for the list. Test: `tests/smoke_codal.js`.

### 4.7 Study tools: trap and Tolentino layout, reading settings, focus and blur modes, highlights, NCC vs FC, summary sheets

- **Clarification notes** (`aside.note.warn.clar`, legend "Clarification"): the user found the old "Note:" paragraphs unclear and too loud, so all 114 were rewritten as `<p class="clar-t">Short title</p><ul class="clar-l"><li>…</li></ul>` plus an optional `<div class="clar-a"><span class="clar-al uichrome">For the exam</span> …</div>` (one line, or a `<ul>` for several). Keep bullets to one or two plain sentences, put the codal/Uribe answer in the exam line, and avoid `<strong>`. They are styled as quiet side notes (no fill, thin left rule, smaller muted text) and are skipped by Blur mode.
- **Quiz-trap boxes are tap-through cards.** The user found both the traps.py bullet layout and the long prose hard to read, so all 170 boxes were rewritten into 493 short items. Source format in `data/reviewer/*.html`:
  `<aside class="note trap qt" data-src="Art. 2"><ol><li data-v="F"><span class="qs">statement as a quiz would put it</span> <span class="qw">one-line reason</span></li>…</ol></aside>`.
  `data-v`: **F** false, **T** true, **D** careful (half-true or tricky wording), **A** answer to a multiple-choice trap, **N** remember. Keep `.qs` to the bare statement (no wrapping quotes; inner quotes as ‘ ’) and `.qw` to one sentence.
  `polish.py` `qt()` turns each box into a card with a verdict badge, counter, ‹ › buttons, dots and a "Show all" toggle; `polish.js` handles tap (next), swipe, ←/→ on the focused card, and `goTo` bringing a hidden item to the front. Items share one grid cell, so the card does not jump in height. Print shows every item.
  `traps.py` `qt_to_tp` converts the same markup to the older tp layout for the summary sheets and Written problems (`rev_trp`); the reviewer reads the source directly.
- **Tolentino and professor notes** (`app/tol.py`, run by build.py after traps.py on every `<aside class="note tol">` and `<aside class="note uribe">`; the professor's name comes from `profLabel`). Run-in labels that start a sentence ("Problem:", "Answer:", "Old quiz:", "Wrong answers he rejected:", "Effect:") start a new paragraph and are set as small coloured labels. The "His view" tag is used only in Tolentino notes. The summary sheets are built from the source before this step (`rev_trp` in build.py), so they are unaffected. For Tolentino notes: the label becomes a "Tolentino" header plus a topic tag; `<br><strong>Topic:</strong>` sub-topics get their own divided blocks; a run "(1) …, (2) …, and (3) …" (in one sentence, or across sentences after "… in three ways.") becomes a numbered list with the markers kept; "X includes: a; b; c" becomes bullets; long text is split into short paragraphs at turns (But, However, Where, When …); the opening rule of a long note is set in bold as a lead; "Tolentino believes/thinks/submits …" sentences get a "His view" tag and "Example:" sentences an example tag; spelled-out count phrases ("two general exceptions", "three requisites") and "As a rule" are bolded. The words are unchanged; the added tags carry `uichrome`. The aside's class is `tn` (not `tl`, which the timeline visuals use).
- **Written problems** (`app/probs.py`): at build time every written Q&A box (`<div class="ex">`) and every drill block (an h3/h4 titled "…drill…" or "Application problems") leaves the reviewer, so the reviewer reads shorter. Visuals, tables and notes inside a drill block stay under its heading, and headings left empty are dropped. The items go, grouped by section and by the heading they sat under, into `<template id="probs">`. The Quiz tab's "Written problems" button opens them with each answer hidden behind "Show answer". The source files are unchanged; to put the boxes back, drop the `pull_probs` loop in build.py. The summary sheets read `rev_trp` and are unaffected.
- **Sort-it games** (`app/viz.js`) are decks: one card at a time, with progress dots, "Next", a score card at the end, and "Show all" for the old list view.
- **Reading settings** (the floating **Aa** button, bottom right on every tab except Videos; its panel is a popover on desktop and a bottom sheet at 600 px and below): text size, line width, line spacing, letter spacing, nine fonts and four themes (Auto, Light, Sepia, Dark). They are CSS variables on `<html>` (`--rs`, `--measure`, `--lhm`, `--ls`, `--body`, `--display`), saved in `localStorage.pfr_read`. Google Fonts load only when chosen; OpenDyslexic (SIL OFL) ships in `app/fonts/` and build.py copies it to `<out dir>/fonts/`, so publish those files with the page.
- **Focus and blur modes** (two switches at the top of the Aa panel; `F` and `B` in the reviewer). Reviewer focus mode is `body.reading` (`localStorage.pfr_reading`): it hides the header, sidebar, legend and tools row, centres the text at the chosen line width, and shows an "Exit focus" pill beside Aa; `Esc` also leaves it, and `keepPlace()` keeps the paragraph being read at the same height when the layout changes. On the Quiz tab the same switch drives the older quiz focus mode (`setFocus`, `pfr_focus`). Blur mode is the existing `BLUR` / `applyBlur()` (`pfr_blur`), now a real `filter: blur()` that clears with a short glow when tapped; tapping a revealed term blurs it again. Coloured dots on Aa show which modes are on. study.js wraps `applyBlur`, `setFocus` and `setTab` to keep the switches in sync.
- **Highlights and notes**: selecting reviewer text shows a colour bar (four colours + Note). Keys: with text selected, `1`–`4` (yellow, green, blue, pink) and `N` (highlight + note); with a highlight open, `1`–`4` recolour and `Delete` removes. The handler is in study.js (capture phase, reviewer tab only, ignored while typing), so it never reaches the quiz or drill number keys. Each highlight is stored in `localStorage.pfr_hl` as section id + text offsets + the quoted text with 40 characters of context, so it is re-found after the reviewer text is edited (it shows as "text changed" if the quote is gone). "My notes" lists, filters, backs up and restores them; the header search includes them. Anything with class `uichrome` is excluded from offsets, blur mode and search.
- **NCC vs FC**: `data_src/codal.py` reads the source note that ends each FC article ("(109a)", "(53a, 55a)", "(27a, E.O. 91 and PD 603)") into `s` (and `sv` when taken without change). study.js diffs the words (LCS, case- and punctuation-blind; lone filler words between changes are not counted as kept) and shows it under each FC codal block (⇄ Compare), in the article pop-up, and for a whole section ("NCC ↔ FC changes").
- **Summary sheets** (`app/onepager.py`): per section, the "Last-minute checklist" / "Checklist: … in one page" block, the traps, and each case with the first sentence of its Doctrine/Held; sections without a checklist get the first sentence of each codal block and professor note instead. The viewer ("Summary sheet") prints one sheet or all; for "Fit to one page" it shrinks the type to 7 pt, then leaves out trap explanations, then cases and traps from the end, and says what it left out. `node app/sheets_pdf.js build/site.html` renders `build/sheets/<section>.pdf` + `all.pdf` (long bond) for the Save PDF buttons; publish them with the page. In the artifact viewer, files are saved only through the `downloads` capability (publish with `capabilities: {downloads: true}`); `saveFile()` in study.js falls back to an ordinary download in a local copy.
- **Finals codal sheet** (`app/provsheet.py`; button "Codal sheet" in the reviewer tools row; viewer `#provView`, study.js §4b): the provisions, parts of provisions and enumerations most likely to be tested, topic by topic, verbatim from `data/codal.json`. `SPEC` lists per topic either a codal key (whole article) or `(key, picks)`, where a pick is a paragraph index or the article's own text cut down with "…"; bracketed text renders as an editor's note. Source marks such as "(53a)" are stripped; ages, periods and peso amounts are bolded by regex (`KEY`). On screen it is one column; in print it is two columns on 0.3 in margins, and `prepProv()` picks the largest size from 8.5 pt down to 6.75 pt that fits five pages, measuring by laying the body out as a page-high strip (`column-fill:auto`) and counting the columns it overflows into (the page-one header becomes a spacer). It currently fits five long-bond pages at 7 pt (about 10,600 words, 157 provisions, print line-height 1.17); if you add text, re-run `tests/smoke_study.js`, which fails below 7 pt or above five pages. `app/sheets_pdf.js` also renders `build/sheets/codal.pdf` for its Save PDF button. Each article tag is a `.cref`, so it opens the full text. On request it also marks what matters most: `HL` (per article, exact phrases wrapped in `mark.ps-hl`, a yellow highlighter; the build asserts nothing, so check new phrases are found), `STARS` (key articles: a ★ and a maroon left bar, `.ps-a.key`), and every enumeration is boxed (`.ps-en`) with its number set apart (`.ps-m`, hanging indent).
- **Enumeration shorthand tags** (`app/enumtags.py`): a one- or two-word maroon box (`.enl`, white uppercase text, fixed `#7b1e2b` in both themes) naming each item of a listed provision, after Rj's reviewer ("[CONDONATION] FC 56(1)"; his words are used where he gave one). `TAGS` maps each article to one tag per enumerated paragraph in `codal.json` order (`items()` asserts the counts). The same words appear in the codal sheet (after each item number) and in the reviewer, where `tag_reviewer()` runs after polish: list items and mind-map items that start "(n)" (matched to the article named in that h3 part by word overlap), table rows whose first cell is "(n)", explicit references in table cells and h3/h4 headings ("Art. 35(1)", "FC 55(8)", "Ground (2)"). Verbatim provision boxes, change boxes, notes, dropdowns and sorters are left alone. To add an article, add its list to `TAGS`.
- **Summary tables** (`figure.sumtab` in the reviewer fragments): Rj's finals tables, corrected and restyled, placed after the topic they sum up. Markup: `<figure class="sumtab"><figcaption><span class="sumtab-k uichrome">Summary</span>Title</figcaption><div class="tw"><table><thead>…</thead><tbody><tr><th scope="row">…</th><td>…</td></tr></tbody></table></div><p class="sumtab-n">optional note</p><p class="sumtab-src uichrome">Adapted from Rj's finals reviewer</p></figure>`. Styles in `app/polish.css`. Tables that duplicated an existing site table were not added.
- **Quiz reading aids** (study.js §6, wraps `renderQ`, `pick` and `startQuiz`): (1) *Question first*: for MCQ stems of 200+ characters, `qxCall` pulls the last sentence out when it asks something ("…?", "The marriage is:", "Rule on …", or "…? Choose the best answer.") and shows it bold in `#qcall` above the facts; "Decide."/"Rule." alone after a plain fact is left in place. (2) *Fact colours* (`qxNames`, `qxPaint`; `H` or the Colours button, `localStorage.pfr_fx`): numbers, ages, years, dates, durations and peso amounts get `.fx-num`; each person (capitalised names and the single-letter parties A, B, X, Y…) gets `.fx-n0`–`.fx-n5` in order of first appearance. `QX_STOP` lists the capitalised words that are not people (courts, codes, places, months); extend it when a place shows up coloured. Article links (`.cref`) are never coloured. (3) *Strike-out*: Shift+1–9 / Shift+A–E, right-click, or a 480 ms long-press on touch toggles `.struck`; a struck choice is protected (the first click or key un-strikes it). Strikes live per item in `QX_STRK` and clear on a new quiz. (4) *Two columns*: items whose stem plus statements are 360+ characters get `#quiz.split` / `body.qsplit`; at 1000 px and wider the facts sit left and `.qans` (choices, feedback, nav) is sticky on the right with its own scroll.
- **Structured quiz explanations** (`data/quiz_explain/NN_topic.json`, keyed by item id): `r` the rule, `a` the rule applied to the facts, `w` one short reason per MCQ choice, `s` a verdict and reason per pair statement. build.py asserts the counts match the item and attaches them as `x`; items without one keep `e`. All 20 topics (966 items) are written. smoke_codal clicks only a visible `.cref` in the feedback, because some citations in the feedback sit in collapsed parts.
- **Decision trees as numbered steps** (viz.js, `.dt-*` styles in viz.css; see VIZ_GUIDE §2): every `.tree[data-walk]` (42 of them) keeps its source `<ul>` hidden and is drawn as one block per question, numbered depth-first, with one row per answer: answer on the left, outcome on the right (check / cross / half-circle by `.o` / `.o.no` / `.o.mid`), "Go to n" in place of a nested question and a "From ⓝ" back-link on each follow-up. Tapping or pressing Enter on an outcome dims the other rows and writes the path in `.dt-trail`. Under 560 px each row runs inline ("Answer → verdict · note") with the icons as a left column. "Walk me through it" is unchanged. The one tree without `data-walk` (the two-layer settlement chart in 10_ms) keeps the old outline. smoke_viz checks that each tree has one step per question and one row per outcome and that tracing works.
- **Header**: `title`, `eyebrow`, and `credit` (a line under the title) from the config; `intro` is now empty (the old text is kept as `intro_long`). At 760 px and wider the title block and search share one row.
- **Visuals follow the line width**: study.css lets `.viz`, `.tw` and figures take the reader's `--measure` (viz.css used to cap them at 74ch).
- **Article links in visuals and nested pop-ups**: `codal_link.py` no longer skips `.viz` (only `svg` and `button` stay unlinked). build.py also scans the codal text itself and stores cross-references as `xr = [[paragraph, start, end, "keys"]]`; `boldify(t, extra, links)` renders them as `.xref` spans so bold never straddles a link. Clicking one inside the pop-up calls `nestArt()`, which appends the cited article below the one citing it (indented, "Cited in …", × to drop it) instead of replacing the pop-up.
- **Reviewer reading polish / textbook layout** (`app/polish.py` at build time, `polish.css` / `polish.js` appended to the study files): a "Chapter N" eyebrow; numbered headings (`--chn` on the section, CSS counter on h3); ledes in body type, clamped to three lines with "Show the full scope"; codal boxes get the pop-up's bold rules (periods, ages, fractions, qualifiers). The reviewer reads as a textbook:
  - **Openings**: every h3 (except drills, period tables, case tables and checklists) starts with `<p class="intro">`, a plain explanation for a first-time reader (what the rule is, why, how it differs from its neighbours), written in the fragments themselves and checked against the professor's notes. Write one for every new section.
  - **Cases in place**: each run of `div.case` cards becomes a `div.jur` block ("What the case(s) say(s)"): one `.jc` line per case with the name (a `.caseref` button), year and holding (the text after Held/Doctrine/Ruling/Holding). "Related/Other cases/Also" bundles become `.jc.rel.sup`. The full cards go to a hidden `.casebank` at the end of the section (`#<id>-card`, facts in `.cfacts`) and open in the pop-up, facts folded behind a toggle (`pfr_factsfold`); "Open in reviewer" jumps to the holding. Wrap cards in `<div class="cases-only">` when the text already synthesizes them by hand: they go to the bank only and leave `i.jcm` markers. Each h3 that cites two or more cases ends with a "Cases in this part" line (`p.further`). The top-of-chapter case strip and the lede's "Cases:" list are gone.
  - **Commentary folded**: Tolentino notes become `details.comm.tolc` ("Commentary (Tolentino): topic"), closed by default and green like the old Tolentino notes (the user asked to keep the green); tol.py still formats their insides (`.commb`). An important Tolentino note is written `<aside class="note tol key">`: tol.py keeps the `key` class and polish.py leaves it as an open green card. Tolentino commentary that used to sit as bullets in the main text was moved into such notes (about 54 dropdowns and 20 cards); core rules that merely cite Tolentino stay in the text.
  - **Old Civil Code text**: in chapters 4–22, codal blocks labelled as NCC/Civil Code text for comparison or repealed law fold into `details.comm.oldcode`. NCC is current law in chapters 1–3 and 23–26, so it stays open there. Instead of repeating NCC references in headings, a section that changed the old law carries one `div.chg` box (old column, new column; single column on narrow screens) after its first codal.
  - **Try it**: `div.ex` boxes stay in the reviewer as folded `details.try` panels ("Try it · 2012 bar/recit" plus a muted preview of the question, "Show answer") and also go to Written problems (`pull_probs(..., keep_scattered=True)`; drill blocks still leave the reviewer).
  - **No duplicate tables**: when two chapters had the same table, one keeps it and the other links to it by id (`#human-bigamy`, `#unions-147v148`, `#voidable-master`, `#rights-leftbehind`).
  At run time, citations like "Navarro v. Domagtoy" anywhere in the reviewer that match a case become `.caseref` and open the card in the pop-up. `goTo()` opens any `<details>` that holds its target. The colour key is behind a "Colour key" button in the tools row (`pfr_legend`). Test: `tests/smoke_polish.js`.
- **Mock exam tab** (`app/mock/`; data `data/mock/situationers.json`, built from `data_src/mock/sit_[abc].py` by `build_mock.py`): one essay problem at a time with a ring timer (3, 5, 8 or 10 minutes, or no limit), an answer box, then the model answer beside it; at time-out the answer locks and the model answer opens. Self-grade (got it / partly / missed) before "Next"; the summary and "My past answers" list each answer with the model answer. The pool is the 68 situationers (recitation and midterm problems with corrected model answers, plus new problems, `src` labels such as "Recit" and "Uribe midterm (suggested answer)") and every Bar/QuAMTO MCQ in the quiz bank whose stem is a fact pattern (140+ characters, no "except"/"which of the following", keyed choice not "none/all/both"); for those, the keyed choice is the short answer and the explanation (or the structured rule and application) follows, with sentences that talk about choice letters dropped. State: `pfr_mockprefs`, `pfr_mockrun` (survives a reload mid-problem), `pfr_mockdone`. The clock pauses when the tab is hidden or another tab opens. Test: `tests/smoke_mock.js`.
- **Multiple-choice mock exam** (`app/mock/mcq.{html,js,css}`, the default mode of the Mock exam tab; the "Multiple choice / Essay problems" switch sets `#mockTab.mode-mcq` or `.mode-essay`, which hides the other mode's panels): 50 MCQs from the quiz bank, every topic in proportion to its share of the bank with at least one each (largest-remainder rounding), in syllabus order; with "Prefer items I haven't seen" the least-shown items in each topic come first (`pfr_mcqseen`). One hour on a ring clock that keeps running across tabs, stops on Pause or when the page is hidden, and submits at zero. Items can be answered in any order (keys 1–6 / A–F, ←/→, M to mark), with a 50-button navigator; Submit asks again when items are blank or marked. Results: score, a by-topic table of the topics with misses (weakest first, each linked to its reviewer section), "Articles behind your misses" (codal keys cited in the stems and explanations of missed items, counted), and every item with the right and chosen answers, `cwHTML` and `xplHTML`, filterable by wrong/blank/marked/right. Answers also go into the Quiz-tab history (`record`). "Retake the items I missed" starts a shorter timed sitting of the missed and blank items. State: `pfr_mcqprefs` (mode, fresh), `pfr_mcqrun` (survives a reload, resumes paused), `pfr_mcqhist` (past scores, shown on set-up). `window.mcqMock` exposes `run`, `start` and `pick` for tests.
- Test: `tests/smoke_study.js`.

## 5. Adapting to a new professor and subject (start here)

**Do not assume the PFR professor's habits carry over.** Before writing a single question, build a **testing profile** from the new samplexes, syllabus and transcripts, and confirm it with the user in a few lines:

1. **Formats used**, with rough proportions: true/false, two-statement pairs, MCQ, "all/none of the above", essay or bar-type problems, case digests, identification, recitation-only.
2. **What is tested:** verbatim provisions; doctrines and case holdings (ponente, facts, ratio, vote); tests and elements (multi-part tests); comparisons; policy or reasoning; current events.
3. **How tricks are built:** one-word alterations, swapped case names, wrong elements, outdated doctrine, facts that trigger a different test.
4. **Answer conventions:** does he want ALAC (Answer, Legal basis, Application, Conclusion)? Does he penalize wrong reasons? Does he follow his own view over jurisprudence?
5. **Grading and schedule:** quiz frequency, coverage per quiz, exam dates → these become the coverage presets.

Then map the profile to features:

| If the professor tests… | Emphasize | De-emphasize |
|---|---|---|
| Verbatim provisions, one-word changes | Codal fill-in-the-blank, spot-the-change, pair items | — |
| Case doctrines (likely for Constitutional Law) | Case → doctrine and doctrine → case cards; "which test applies" MCQs; grids of tests and elements (e.g. standards of review, requisites of judicial review) | Fill-in-the-blank for long constitutional text, except for frequently tested sections |
| Essay or bar problems | Issue-spotting MCQs from fact patterns; an ALAC answer builder (§9 #12); a model-answer reveal | Pure true/false |
| Constitutional text | Fill-in-the-blank on the exact numbers and terms in the Constitution (terms of office, vote thresholds, periods), and grids of them | — |
| Recitation-heavy | Short Q→A cards from the transcripts, using spaced review | — |

For Constitutional Law specifically, expect (but **verify from his materials**) that the questions turn on doctrines, tests and their elements, landmark cases and their evolution (overruled vs. current), and exact constitutional numbers. Good card families include: case ↔ doctrine; "state the test and its elements"; "overruled or still good law?"; and constitutional numbers (age, residency, term, vote thresholds, periods) in fill-in-the-blank cards and grids.

Keep these general conventions; they are not professor-specific:

- Mark each item's **origin** and keep verbatim items verbatim.
- When a circulated key looks wrong, keep the item, give the correct answer, and add a `key_note` explaining both.
- Where the professor's stated view differs from jurisprudence, **teach both** and say which to write on his exam.
- Show source labels on every item.

## 6. Accuracy rules that mattered

- **Never invent** case names, G.R. numbers, years or holdings. If unsure, delete the detail. Verification agents repeatedly found fabricated or misremembered specifics (a holding stated backwards, a wrong year, a citation to a case that doesn't exist).
- Check the **answer index against the explanation** for every item. Off-by-one and letter/index mismatches are the most likely mechanical bug.
- Apply **current law** and flag outdated sources. Treatises and old samplex keys predate amendments and newer cases. Every update needs a note that names the newer law or case.
- **Scanned PDFs:** OCR of handwritten keys is unreliable. Read the page images. Two-column layouts interleave in text extraction, so verify against the images.
- **Circulated answer keys are often wrong.** Copies of the same quiz carry conflicting keys. Prefer the professor's own in-class answer when the transcript has it.
- **Debatable points:** follow the professor's stated teaching for his exam, and note the other view.
- **Keep the bank and the reviewer consistent.** Every reviewer agent cross-checks the bank and logs conflicts. You then fix the bank (`bankfix_*.txt` → patch the JSON → rebuild).

## 7. Publishing and UI constraints (Artifact host)

- Load the design guidance before writing a page. The page must be self-contained: inline CSS and JS, only Google Fonts as an external host, no `alert`/`confirm`, no downloads from the page, no `window.print()`.
- Colours are defined as tokens on `:root`, with dark-mode overrides in both `@media (prefers-color-scheme: dark)` (guarded by `:root:not([data-theme="light"])`) and `:root[data-theme="dark"]`. `body` gets an explicit background.
- Add `[hidden]{display:none!important}` yourself, so toggling works in local testing too.
- The layout must work at 400px wide with no horizontal scroll. Tables scroll inside `.tw`.
- Republish to the **same URL** for updates. On a first publish, pass a one-word generic `icon` and a one-sentence `description`.
- Visual identity used: a maroon accent on a cool off-white; Libre Caslon Text for display, IBM Plex Sans for body, IBM Plex Mono for labels. A new subject can get its own palette.

## 8. Testing checklist before every publish

1. `node --check` on the extracted `<script>`.
2. Playwright run at 400px: start a quiz, answer 20 items, see the results; open the reviewer, search, jump to a hit; start a drill round, answer each card type, check a grid. Assert no `pageerror` and `scrollWidth == viewport`.
3. Screenshot one view at desktop and one at phone width and look at them.
4. Re-validate the JSON (answer in range, unique ids) and the fragment HTML (balanced tags, unique h3 ids).

## 9. Feature backlog

Built: spaced review (#1), codal fill-in-the-blank (#2), spot-the-change (#3), grids (#4), the mock exam in both essay and 50-item multiple-choice form with weak spots by topic and article (#5), and the five-page finals codal sheet in place of the one-page "last 30 minutes" sheet (#11).

Not built yet, in priority order:

- **#6 Heat map** of accuracy per article or doctrine.
- **#7 Confidence rating** before the answer is revealed; confidently wrong answers are reviewed first.
- **#8 Mixed drills of confusable pairs:** confusable concepts shuffled together on purpose.
- **#9 Professor-only filter:** samplex and recitation items only.
- **#10 Case ↔ doctrine flashcards in both directions.** This is probably the top priority for Constitutional Law.
- **#12 ALAC answer builder:** the student writes Answer, Legal basis, Application and Conclusion, then compares with a model answer.

## 10. What is PFR-specific (do not carry over as rules)

- The "consider the statement true only when absolutely true" pair format, and his habit of one-word codal alterations.
- His positions where they differ from jurisprudence (e.g. the Art. 34 five-year cohabitation reading, the Art. 13 day-count, civil interdiction in Art. 39).
- The labels "Samplex / Recitation / Bar / New" and the reviewer callout labelled with his name.
- The grids' content, the coverage presets, and the topic keys.

All of these live in `course.config.json` and the data files, so a new course swaps them out without touching the code.
