"""Write briefs.html and the three brief pages from scripts/briefs_content.py.
Run: python scripts/build_briefs.py && python scripts/sync_chrome.py
Then rebuild the PDFs with scripts/build_brief_pdfs.mjs."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from briefs_content import *  # noqa: E402,F403
ROOT = Path(__file__).resolve().parent.parent

def head(title, desc, root):
    return f'''<!doctype html>
<html lang="en-CA" class="no-js">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{title} · APS profiles</title>
  <meta name="description" content="{desc}">
  <!-- meta:start --><!-- meta:end -->
  <link rel="icon" href="{root}assets/img/favicon.svg" type="image/svg+xml">
  <link rel="preload" href="{root}assets/fonts/archivo-var.woff2" as="font" type="font/woff2" crossorigin>
  <link rel="stylesheet" href="{root}assets/css/site.css">
  <script src="{root}assets/js/site.js" defer></script>
</head>
<body>
<!-- header:start -->
<!-- header:end -->
<main id="main">
'''
TAIL = '''</main>
<!-- footer:start -->
<!-- footer:end -->
</body>
</html>
'''

def canada_bar():
    v = PROFILE_ROWS[0][1:]
    segs = "".join(f'<span class="seg p{i+1}" style="width:{x}%"><span>{x}%</span></span>' for i, x in enumerate(v))
    label = ", ".join(f"{n} {x}%" for n, x in zip(NAMES, v))
    return ('<figure class="brief-fig"><figcaption>APS profiles among Canadian adults (%)</figcaption>' + legend()
            + f'<div class="sbars"><div class="srow"><span class="stack tall" role="img" aria-label="Canada: {label}">{segs}</span></div></div>'
            + '<p class="src">Source: Final report, Figure 3. PIAAC Cycle 2, adults aged 16 to 65.</p></figure>')

def figure(kind):
    if kind == "countries": return stacked_countries()
    if kind == "profiles": return canada_bar()
    return hbars("Job postings asking for APS by skill level of the job (TEER), June 2021 to May 2026", TEER,
                 "Source: Final report, Figure 6. ≈ marks values read from the report's chart. TEER: Training, Education, Experience and Responsibilities.",
                 approx={TEER[2][0], TEER[3][0], TEER[4][0]})

def brief(b):
    others = [o for o in BRIEFS if o is not b]
    glance = "".join(f'<div class="stat"><span class="num">{n}</span><span>{t}</span></div>' for n, t in b["glance"])
    found = "".join(f"<li><b>{h}</b> {t}</li>" for h, t in b["found"])
    means = "".join(f"<li><b>{h}</b> {t}</li>" for h, t in b["means"])
    more = " · ".join(f'<a href="{o["slug"]}.html">{o["short"]}</a>' for o in others)
    return head(b["short"], b["desc"], "../") + f'''  <article class="brief">
    <div class="wrap">
      <p class="brief-print-top print-only">Adaptive Problem Solving: Profiles in Canada's labour market · Policy brief {b["n"]} of 3</p>
      <p class="eyebrow">Policy brief {b["n"]} of 3 · {b["audience"]}</p>
      <h1>{b["title"]}</h1>
      <p class="brief-actions screen-only"><a class="button" href="../assets/docs/briefs/{b["slug"]}.pdf" download>Download PDF (2 pages)</a> <a class="arrow-link" href="../briefs.html">All policy briefs</a></p>
      <div class="brief-key"><h2>Key message</h2><p>{b["key"]}</p></div>
      <div class="brief-glance">{glance}</div>
      <h2>What we found</h2>
      <ol class="brief-list">{found}</ol>
      {figure(b["figure"])}
      <h2>{b["means_title"]}</h2>
      <ul class="brief-list">{means}</ul>
      <h2>What we do not know yet</h2>
      <p>{b["limits"]}</p>
      <div class="brief-about">
        <h2>About this brief</h2>
        <p>This brief summarises a Future Skills Centre research project that used PIAAC Cycle 2 data for 10,854 adults in six countries and 16.2 million Canadian job postings. The final report will be published by the Future Skills Centre.</p>
        <p class="brief-contact"><strong>Learn more:</strong> Full findings, the interactive dashboard, and the method are on the project website, <a href="https://apsprofiles.ca/">apsprofiles.ca</a>.<br><strong>Questions:</strong> Dr. Okan Bulut, University of Alberta · <a href="mailto:bulut@ualberta.ca">bulut@ualberta.ca</a> · <a href="https://www.okanbulut.com">www.okanbulut.com</a></p>
        <p class="small">Cite the study as: {CITE}</p>
        <p class="small">Funded by the Government of Canada's Future Skills Program through the Future Skills Centre. The opinions and interpretations in this publication are those of the authors and do not necessarily reflect those of the Government of Canada or the Future Skills Centre.</p>
        <p class="brief-logos print-only"><img src="../assets/img/ualberta-logo.png" alt="University of Alberta" width="150" height="36"> <img src="../assets/img/fsc-logo.png" alt="Future Skills Centre / Centre des Compétences futures" width="172" height="64"> <img src="../assets/img/canada-wordmark.png" alt="Government of Canada wordmark: Canada" width="120" height="31"></p>
      </div>
      <p class="brief-more screen-only">Other briefs: {more}</p>
    </div>
  </article>
''' + TAIL

for b in BRIEFS:
    (ROOT / "briefs").mkdir(exist_ok=True)
    (ROOT / "briefs" / f'{b["slug"]}.html').write_text(brief(b))

# index page
cards = "".join(f'''
      <article class="card brief-card">
        <p class="eyebrow">Brief {b["n"]} · {b["audience"]}</p>
        <h2><a href="briefs/{b["slug"]}.html">{b["short"]}</a></h2>
        <p>{b["key"].split(". ")[0]}.</p>
        <p class="actions"><a class="arrow-link" href="briefs/{b["slug"]}.html">Read online</a> <a class="arrow-link" href="assets/docs/briefs/{b["slug"]}.pdf" download>PDF, 2 pages</a></p>
      </article>''' for b in BRIEFS)
idx = head("Policy briefs", "Three two-page policy briefs on adaptive problem solving profiles: for policymakers, for educators and training providers, and for employers and labour market analysts.", "") + f'''  <div class="wrap page-head">
    <p class="eyebrow">Policy briefs</p>
    <h1>Policy briefs</h1>
    <p class="lede">Three short briefs turn the study's findings into practical messages for different readers. Each is two pages and can be read online or downloaded as a PDF.</p>
  </div>
  <section class="section">
    <div class="wrap grid three">{cards}
    </div>
  </section>
  <section class="section">
    <div class="wrap">
      <div class="callout"><p><b>The full report is coming soon.</b> The briefs draw on the final report, which will be published by the Future Skills Centre on its <a href="https://fsc-ccf.ca/engage/piaac-research-projects/">PIAAC research projects page</a>.</p></div>
    </div>
  </section>
''' + TAIL
(ROOT / "briefs.html").write_text(idx)
print("written")
