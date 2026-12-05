# APS Project Website Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** A static, eight-page GitHub Pages site that releases the APS project's findings, with a Comparative Dashboard, three policy briefs and a short narrated explainer video.

**Architecture:** Hand-written HTML pages sharing one stylesheet and one small `site.js`. Python scripts turn the private CSV and the report's chart workbook into small JSON files once; the browser draws charts from that JSON with a vendored Observable Plot. Briefs are HTML pages printed to PDF with headless Chrome; the video is SVG scenes rendered frame by frame to MP4 with ffmpeg.

**Tech Stack:** HTML5, CSS, vanilla JS (ES modules), Observable Plot 0.6.x + d3 7.x (vendored in `assets/js/vendor/`), Python 3 (pandas, numpy, openpyxl, python-pptx, pytest), Node 22 + Playwright (QA, video frames), ffmpeg, ElevenLabs connector.

**Spec:** `docs/superpowers/specs/2026-12-05-aps-website-design.md`

## Global Constraints
- English only; Canadian spelling; no hyphenation in compound terms unless needed for clarity (e.g. "well-being" in quotes from the report may stay as written in titles; site prose uses "wellbeing").
- No respondent-level data in the repo: `*.csv` in `Datasets/` is never committed; `.gitignore` blocks `*.csv` outside `assets/` and `data/`.
- The final report PDF is not hosted. "Final report coming soon" links to https://fsc-ccf.ca/engage/piaac-research-projects/.
- Team = 8 people (Surina He excluded).
- All internal links relative (site is served under `/aps/`).
- Fonts: Archivo only (self-hosted woff2 from `Fonts/Archivo`). FSC soft tones `#eeeeee #cfe5e6 #c1d9f7 #dee2f5`.
- Profile order and colours fixed everywhere: P1 Broadly low `#b5482a`, P2 Near-average (social weakness) `#c08a1c`, P3 Broadly high `#3b7dbb`, P4 Very high `#1c3354` (check colour-blind safety in Task 2; adjust once, then frozen in `assets/css/tokens.css` and `assets/js/profiles.js`).
- Dashboard estimates: weight `SPFWT0`; replicate weights `SPFWT1..80` with Fay's method; minimum 30 unweighted respondents per cell.
- WCAG 2.1 AA; no autoplay.

## Review Focus
1. Phone width (360 px): charts and the stacked-bar legend stay readable, nav collapses → Task 8 screenshot test at 360 px for every page.
2. Country + variable the country did not release (Norway × education, Japan × income) → dashboard shows "not released by this country", never an empty chart → Task 5 test.
3. Site served from a subpath (`/aps/`) → no root-absolute links or fetches → Task 2 link test.
4. JavaScript blocked → every page except the dashboard reads fully; dashboard shows a plain message plus link to CSV downloads → Task 8 test.
5. Brief printed to PDF overflows two pages → Task 6 page-count test.

---

### Task 1: Data pipeline for the Comparative Dashboard

**Files:**
- Create: `scripts/build_data.py`, `scripts/survey.py`, `tests/test_data.py`, `data/README.md`, `.gitignore`
- Output: `data/shares_country.json`, `data/indicators.json`, `data/groups.json`, `data/skills.json`

**Interfaces:**
- Produces (`scripts/survey.py`):
  - `weighted_share(df, prob_cols: list[str], weight="SPFWT0") -> pd.Series` (sums to 1)
  - `replicate_se(df, stat_fn, rep_cols: list[str], fay_k: float) -> float|Series` — variance `= 1/(R*(1-k)^2) * Σ(θ_r − θ)^2`
  - `pv_mean(df, pv_cols, weight, rep_cols, fay_k) -> (mean, se)` — Rubin's rules over 10 PVs
- Produces JSON (consumed by Task 5), all with `"profiles": ["P1","P2","P3","P4"]` order:
  - `shares_country.json`: `[{country, n, profile, share, se}]`
  - `indicators.json`: `[{country|"All", profile, indicator, mean}]` (11 indicators, `*_EAP_theta`)
  - `groups.json`: `[{country, variable, category, n, profile, share, se, status}]`, `status ∈ {"ok","too_few","not_released"}`
  - `skills.json`: `[{country, profile, domain ∈ {literacy,numeracy,aps}, mean, se}]`

- [ ] **Step 1: Write failing tests** in `tests/test_data.py` (read the CSV path from env `APS_CSV`; skip if absent):
  - `test_classified_count`: 10,854 rows; per country Canada 3717, Finland 1297, Germany 1369, Japan 1794, Norway 1099, United Kingdom 1578.
  - `test_cprob_mapping`: argmax of `APS_K4_CPROB1..4` maps one-to-one onto `APS_K4_Class` labels; store mapping `{1:"Broadly low…",…}` and assert it equals P1..P4 order above.
  - `test_shares_sum_to_one`: each country's 4 shares sum to 1 ± 1e-9.
  - `test_matches_report`: each country share within 1.0 percentage point of `Chart Data_Final Report.xlsx` sheet "Figure 3" (path env `APS_CHARTS`).
  - `test_small_cells_hidden`: any `groups.json` row with `n < 30` has `share is None` and `status == "too_few"`.
  - `test_not_released`: Norway × education rows and Japan × income rows have `status == "not_released"`.
  - `test_no_microdata`: total size of `data/*.json` < 300 KB and no key named `SEQID`/`GLOBAL_ID`.
- [ ] **Step 2: Run** `APS_CSV=... APS_CHARTS=... pytest tests/test_data.py -v` → FAIL (module missing).
- [ ] **Step 3: Implement** `survey.py` functions and `build_data.py main(csv_path, out_dir)`. Fay factor: take PIAAC Cycle 2 value from the OECD technical report (per-country `VEMETHODN`/`VENREPS`/`VEFAYFAC` if documented); record the source in `data/README.md`. Background variables and their CSV columns: age `AGEG10LFS`, gender `GENDER_R`, education `EDLEVEL3`, immigration `IMGENC2`, employment `C2_D05`, occupation `ISCOSKIL4`, income `EARNMTHALLDCLC2`, skill match `qualification_match`, health `I2_Q03_T`, life satisfaction `I2_Q01a`. "Not released" = column entirely blank for that country.
- [ ] **Step 4: Run tests** → PASS. If `test_matches_report` fails, stop and report the gaps to Okan.
- [ ] **Step 5: Commit** `feat(data): build dashboard summaries from PIAAC CSV`.

### Task 2: Site shell (styles, layout, nav, footer, home)

**Files:**
- Create: `index.html`, `assets/css/{tokens,base,layout,components,print}.css`, `assets/js/site.js`, `assets/js/profiles.js`, `assets/fonts/archivo-*.woff2`, `assets/img/{fsc-logo.png,canada-wordmark.png,favicon.svg}`, `.nojekyll`, `README.md`, `tests/test_site.py`
- Template for all later pages: `<header>` (site name + 8-item nav: Home, What is APS?, The study, Findings, Dashboard, Implications, Policy briefs, Team) and `<footer>` (FSC acknowledgement + disclaimer text from the report front matter, logos, citation `Bulut, O., Mazzullo, E., Tan, B., Liu, X., McGee, A., & Marchand, J. (2026)…`).

**Interfaces:**
- Produces: CSS classes `.wrap`, `.wide`, `.callout`, `.card`, `.profile-chip[data-p="P1".."P4"]`, `.chart`, `.chart-note`, `.table-toggle`; `profiles.js` exports `PROFILES = [{id, name, short, colour}]`.

- [ ] **Step 1: Write failing tests** `tests/test_site.py` (pytest + html.parser over every `*.html` in root and `briefs/`):
  - `test_shared_chrome`: header and footer markup identical across pages (compare normalised HTML, ignoring `aria-current`).
  - `test_relative_links`: no `href`/`src` starting with `/` (except `//` external) ; every internal target exists.
  - `test_images_have_alt`, `test_lang_en`, `test_single_h1`.
  - `test_no_hyphenated_compounds`: page text does not contain a list of banned forms (`problem-solving`, `well-being`, `labour-market`, `decision-tree`, `high-performing`) outside `<cite>`/titles of cited works.
- [ ] **Step 2: Run** `pytest tests/test_site.py -v` → FAIL.
- [ ] **Step 3: Implement** shell + Home (takeaway sentence, four profile cards, three headline numbers from the report, links). Convert Archivo variable TTF to woff2 (`fonttools`). Logos from `Website/FSC.png`, `Website/canada-wordmark-colour.png`. Check the four profile colours with a deuteranopia/protanopia simulation and ≥ 3:1 contrast against white.
- [ ] **Step 4: Run tests** → PASS. Screenshot Home at 1280 and 360 px for Okan.
- [ ] **Step 5: Commit** `feat(site): shell, styles and home page`.

### Task 3: Content pages and Findings charts

**Files:**
- Create: `aps.html`, `study.html`, `findings.html`, `implications.html`, `scripts/build_findings.py`, `data/findings.json`, `assets/js/findings.js`, `tests/test_findings.py`

**Interfaces:**
- Consumes: shell classes; `PROFILES`.
- Produces: `findings.json` = `{ "fig2": [...], …, "fig13": [...] }`, each a tidy array copied from the matching sheet of `Chart Data_Final Report.xlsx`; `findings.js` exports `renderFigure(el, key)`.

- [ ] **Step 1: Failing test** `test_findings.py`: every sheet "Figure 2".."Figure 13" present in `findings.json`; Figure 9 values include 30.2 (2021) and 35.6 (2025); Figure 6 includes management 58.7.
- [ ] **Step 2: Run** → FAIL.
- [ ] **Step 3: Implement** the four pages from `Final Report_FINAL.docx` (Executive Summary, Introduction, Research Design, Findings, Implications, Limitations) and the APS sources; each Findings chart with caption, source line, and table toggle. Every number on these pages traceable to the report.
- [ ] **Step 4: Run** `pytest tests -v` → PASS.
- [ ] **Step 5: Commit** `feat(content): APS, study, findings and implications pages`.

### Task 4: Team and deliverables

**Files:**
- Create: `team.html`, `scripts/extract_photos.py`, `assets/img/team/<slug>.jpg` (8), `assets/docs/PIAAC-APS-presentation-2026-10.pdf`, `content/publications.json`, `assets/js/publications.js`, `tests/test_team.py`

**Interfaces:**
- `publications.json`: `[{ "type": "report|slides|brief|article|talk", "title", "date": "YYYY-MM-DD", "url", "status": "available|coming_soon", "note"? }]`, newest first; `publications.js` exports `renderPublications(el, {limit?})` (also used on Home).

- [ ] **Step 1: Failing test**: exactly 8 `.person` cards; names match the Global Constraints list; no "Surina He" anywhere in the site; each photo ≤ 80 KB, 400×400; the slides PDF exists and is < 10 MB; `publications.json` validates (required keys, ISO dates) and contains the report entry with `status == "coming_soon"` and the FSC URL.
- [ ] **Step 2: Run** → FAIL.
- [ ] **Step 3: Implement**: crop photos from slide 2 of `PIAAC presentation.pptx` by matching each picture shape to the nearest name label; roles, affiliations and profile links from `Proposal.pdf` pp. 13 to 14; slides converted with LibreOffice (as is) and compressed with Ghostscript if > 10 MB; acknowledgements paragraph (Statistics Canada RDC).
- [ ] **Step 4: Run** → PASS; show Okan the photo grid screenshot.
- [ ] **Step 5: Commit** `feat(team): team page, slides PDF and publications list`.

### Task 5: Comparative Dashboard

**Files:**
- Create: `dashboard.html`, `assets/js/dashboard.js`, `assets/js/vendor/{d3.v7.min.js,plot.umd.min.js}`, `tests/dashboard.spec.mjs` (Playwright)

**Interfaces:**
- Consumes: Task 1 JSON; `PROFILES`.
- Produces: `dashboard.js` functions `viewCountries(el, data)`, `viewIndicators(el, data, country)`, `viewGroups(el, data, country, variable)`, `viewSkills(el, data)`, `toCSV(rows) -> string`.

- [ ] **Step 1: Failing Playwright tests**: four views render an `svg`; selecting Norway + Education shows text "not released by this country"; a `too_few` cell renders as a hatched/empty bar with label "too few respondents"; "Show table" reveals a `<table>` with the same number of rows as the data; CSV download filename `aps-<view>.csv`.
- [ ] **Step 2: Run** `npx playwright test tests/dashboard.spec.mjs` → FAIL.
- [ ] **Step 3: Implement** with `<noscript>` message and links to the JSON/CSV files.
- [ ] **Step 4: Run** → PASS.
- [ ] **Step 5: Commit** `feat(dashboard): comparative dashboard`.

### Task 6: Policy briefs

**Files:**
- Create: `briefs.html`, `briefs/{profiles-not-scores,teaching-aps,people-tasks-technology}.html`, `assets/docs/brief-*.pdf` (3), `scripts/print_briefs.sh`, `tests/test_briefs.py`

- [ ] **Step 1: Failing test**: each brief has sections Key finding, Evidence (3 to 5 points, one chart), Recommendations, Citation; each PDF exists and has exactly 2 pages (`pdfinfo`); every number in a brief appears in `Final Report_FINAL.docx` text or `findings.json`.
- [ ] **Step 2: Run** → FAIL.
- [ ] **Step 3: Implement** briefs (titles: "Beyond a single score"; "Teaching for adaptive problem solving"; "Matching people, tasks and technology") and `print.css`; `print_briefs.sh` runs `google-chrome --headless --print-to-pdf` per brief.
- [ ] **Step 4: Run** → PASS.
- [ ] **Step 5: Commit** `feat(briefs): three policy briefs with PDFs`. Send briefs to Okan for content review.

### Task 7: Explainer video

**Files:**
- Create: `video/script.md`, `video/scenes/*.svg`/`video/render.mjs`, `assets/video/what-is-aps.{mp4,vtt}`, `assets/img/video-poster.jpg`, transcript block in `aps.html`

- [ ] **Step 1:** Write `video/script.md` (≈170 to 220 words, 60 to 90 s) and get Okan's approval. **Gate: no narration before approval.**
- [ ] **Step 2:** Generate narration with ElevenLabs (`creative_list_voices` → one clear Canadian/neutral English voice; one take). Save MP3; measure sentence timings (transcribe tool or forced alignment).
- [ ] **Step 3:** Build scenes as SVG/HTML animated by a time parameter; `render.mjs` steps Playwright through frames at 30 fps; ffmpeg muxes with audio → H.264 1080p, CRF tuned to < 15 MB.
- [ ] **Step 4: Verify**: duration 60 to 90 s; file < 15 MB; VTT cues cover the full audio; poster exists; `<video controls preload="metadata">`, no autoplay.
- [ ] **Step 5: Commit** `feat(video): APS explainer video`.

### Task 8: QA and launch

- [ ] **Step 1:** Playwright screenshots of all pages at 1280 and 360 px; JS-disabled run (Review Focus 4); axe-core scan with zero serious/critical issues.
- [ ] **Step 2:** `pytest tests -v` and `npx playwright test` → all PASS.
- [ ] **Step 3:** Push branch `site-v1`, open PR to `main` (attribution header, assign okanbulut, request review); subscribe to PR activity.
- [ ] **Step 4:** After Okan merges, enable Pages (`gh api -X POST repos/okanbulut/aps/pages -f 'source[branch]=main' -f 'source[path]=/'`), confirm `https://okanbulut.github.io/aps/` serves, and share the link.
