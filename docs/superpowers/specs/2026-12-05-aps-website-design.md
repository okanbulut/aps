# APS project website: design

Approved by Okan Bulut on 2026-12-05. Living copy: https://claude.ai/artifact/JiWZsqvpFSRAyxqrK187RP

## Purpose and audiences
A lasting, English-only home for the findings of the FSC funded project *Identifying Adaptive Problem-Solving Profiles to Mitigate Systemic Barriers in Canada's Labour Market* (University of Alberta, 2026). It is not a copy of the report. Readers: policymakers; educators and training providers; economists and labour market researchers.

## Goals / non-goals / anti-goals
- Goals: explain APS (OECD PIAAC Cycle 2 framework); present the study; show the four profiles across six countries in a Comparative Dashboard; give implications; offer three policy briefs; room for future publications without a developer.
- Non-goals: the report as web pages; new analyses; French; blog, CMS, accounts, analytics.
- Anti-goals: flashy design; dashboard numbers that disagree with the report or invite over-reading small groups; anything needing regular upkeep; respondent-level data online.

## Approach
Plain HTML, CSS and JavaScript served by GitHub Pages from `okanbulut/aps` (`main`). Charts drawn with Observable Plot (vendored). Video: code-animated SVG scenes rendered to MP4, ElevenLabs narration.

## Pages (eight)
1. Home: takeaway, four profile cards, headline numbers (APS demand in postings 30.2% in 2021 to 35.6% in 2025), links to dashboard, findings, briefs.
2. What is APS?: plain definition; cognitive and metacognitive processes (defining, searching, applying); information environments (digital, physical, social); contexts (work, personal); proficiency levels; video. Sources paraphrased and cited: OECD APS framework chapter, StatCan PIAAC description, OECD Canada country note, `PIAAC Adaptive Problem Solving.docx`. No OECD figures or example items copied.
3. The study: why; RQ1 to RQ3; data (PIAAC Cycle 2 in Canada, Finland, Germany, Japan, Norway, UK; Canadian job postings 2021 to 2025); method in plain steps; limitations.
4. Findings: RQ1 profiles + country comparison; RQ2 outcomes; RQ3 APS demand by TEER, occupation, year. Static charts from `Chart Data_Final Report.xlsx` (Figures 2 to 13).
5. Comparative Dashboard: interactive, from the PIAAC dataset.
6. Implications: policymakers; educators and training providers; employers and labour market researchers; the report's three shifts.
7. Policy briefs: three two-page briefs, web page + matching PDF.
8. Team and deliverables: eight people with photo, role, affiliation, profile link (PI Okan Bulut; Co-PIs Joseph Marchand, Ronny Scherer, Samuel Greiff, Bin Tan, Elisabetta Mazzullo, Xiaoxiao Liu; collaborator Andrew McGee; NOT Surina He). Acknowledgements (Statistics Canada RDC). Deliverables: October 2026 presentation slides as PDF (as is); "Final report coming soon" linking https://fsc-ccf.ca/engage/piaac-research-projects/ (do not host the report until FSC publishes); briefs; later outputs from `content/publications.json`.
Footer on every page: FSC funding acknowledgement, disclaimer, FSC logo, Government of Canada wordmark, citation.

## Comparative Dashboard
- `scripts/build_data.py` reads `PIAAC_APS_dashboard_data_LABELS.csv` (never committed), keeps `APS_Classified == "Yes"` (10,854; Canada 3,717, Finland 1,297, Germany 1,369, Japan 1,794, Norway 1,099, UK 1,578), writes `data/*.json` (< 300 KB total) + `data/README.md`.
- Shares: SPFWT0 weighted mean of posterior probabilities `APS_K4_CPROB1..4`, overall and within groups. SEs: 80 replicate weights, Fay's method. Plausible values combined with Rubin's rules. Cells with < 30 unweighted respondents hidden ("too few respondents"). Unreleased variables (Norway: occupation, industry, education; Japan: income, earnings) shown as "not released by this country". Country shares checked against the report (Figure 3); gaps > 1 percentage point resolved before launch.
- Views: (1) profile shares by country, 100% stacked, Canada highlighted, 95% CI in tooltip; (2) 11 indicator means per profile, by country; (3) profile mix by background variable within a country; (4) literacy, numeracy, APS means by profile and country. Each: reading note, table toggle, CSV download.

## Video
60 to 90 s, "What is adaptive problem solving?". Script approved by Okan first. Flat SVG + kinetic text in site colours/fonts, rendered to 1080p MP4; no image generators. ElevenLabs narration. WebVTT captions + transcript. MP4 under 15 MB in repo + poster.

## Look and feel
Archivo (FSC template family) self-hosted; no Helvetica Neue. Black on white; FSC soft tones #eeeeee, #cfe5e6, #c1d9f7, #dee2f5 for callouts; one deep accent; four fixed colour-blind-safe profile colours used everywhere. ~70ch column, wider chart panels, mobile first, no carousels/parallax/autoplay. WCAG 2.1 AA. No hyphenation in compound terms unless needed for clarity; Canadian spelling.

## Repo
```
index.html aps.html study.html findings.html dashboard.html implications.html briefs.html team.html
briefs/*.html  assets/{css,js,fonts,img,video,docs}  data/  content/publications.json  scripts/  tests/  docs/
```
Work on a branch, PR, merge to `main` publishes. README explains editing pages, adding publications, rebuilding data.
