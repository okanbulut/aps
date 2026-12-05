# Adaptive Problem Solving: Profiles in Canada's labour market

Project website for the Future Skills Centre research project *Identifying Adaptive Problem-Solving Profiles to Mitigate Systemic Barriers in Canada's Labour Market* (University of Alberta).

The site is published with GitHub Pages at https://okanbulut.github.io/aps/.

## How the site is built

Plain HTML, CSS and JavaScript with no build step. Charts use Observable Plot and d3, kept in `assets/js/vendor/`.

- **Shared header and footer:** edit `partials/header.html` or `partials/footer.html`, then run `python scripts/sync_chrome.py`.
- **Dashboard data:** `python scripts/build_data.py <respondent CSV> data` writes the aggregated JSON in `data/`. The respondent-level CSV is never committed. See `data/README.md` for the method.
- **Findings charts:** `python scripts/build_findings.py` builds `data/findings.json` from the report's chart workbook.
- **Policy briefs:** edit `scripts/briefs_content.py`, run `python scripts/build_briefs.py` and `python scripts/sync_chrome.py`, then `node scripts/build_brief_pdfs.mjs` (needs Playwright) to rebuild the two-page PDFs.
- **Publications list:** add entries to `content/publications.json`. When the Future Skills Centre publishes the final report, change its `status` to `available` and point `url` to the report.

## Checks

- `python -m pytest` checks pages, links, data and briefs.
- `node tests/browser/check.mjs` (needs Playwright and Chrome) loads every page, checks for console errors, phone-width overflow and the dashboard controls.

Funded by the Government of Canada's Future Skills Program through the Future Skills Centre. The opinions and interpretations on this site are those of the authors and do not necessarily reflect those of the Government of Canada or the Future Skills Centre.
