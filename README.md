# Adaptive Problem Solving: Profiles in Canada's labour market

Project website for the Future Skills Centre research project *Identifying Adaptive Problem-Solving Profiles to Mitigate Systemic Barriers in Canada's Labour Market* (University of Alberta).

The site is published with GitHub Pages at https://apsprofiles.ca/.

## How the site is built

Plain HTML, CSS and JavaScript with no build step. Charts use Observable Plot and d3, kept in `assets/js/vendor/`.

- **Shared header and footer:** edit `partials/header.html` or `partials/footer.html`, then run `python scripts/sync_chrome.py`. The same script writes each page's link preview tags (canonical address, Open Graph, and Twitter card, taken from the page's `<title>` and description) and regenerates `sitemap.xml`, so run it after adding a page or changing a title.
- **Link preview image:** `assets/img/og-card.png` (1200 by 630) is rendered from `scripts/og_card.html` with `node scripts/build_og_card.mjs` (needs Playwright).
- **Visitor counts:** Cloudflare Web Analytics (cookieless, no banner needed). The snippet is set in `scripts/sync_chrome.py` (`ANALYTICS`) and the numbers are in Okan's Cloudflare dashboard. Browser checks stub it out.
- **Page not found:** `404.html` uses `<base href="/">` so its links work at any missing address.
- **Dashboard data:** `python scripts/build_data.py <respondent CSV> data` writes the aggregated JSON in `data/`. The respondent-level CSV is never committed. See `data/README.md` for the method.
- **Findings charts:** `python scripts/build_findings.py` builds `data/findings.json` from the report's chart workbook.
- **Policy briefs:** edit `scripts/briefs_content.py`, run `python scripts/build_briefs.py` and `python scripts/sync_chrome.py`, then `node scripts/build_brief_pdfs.mjs` (needs Playwright) to rebuild the two-page PDFs.
- **Publications list:** add entries to `content/publications.json`. When the Future Skills Centre publishes the final report, change its `status` to `available` and point `url` to the report.

## Checks

- `python -m pytest` checks pages, links, data and briefs.
- `node tests/browser/check.mjs` (needs Playwright and Chrome) loads every page, checks for console errors, phone-width overflow and the dashboard controls.

Funded by the Government of Canada's Future Skills Program through the Future Skills Centre. The opinions and interpretations on this site are those of the authors and do not necessarily reflect those of the Government of Canada or the Future Skills Centre.
