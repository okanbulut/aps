import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SLUGS = ["profiles-not-scores", "teaching-aps", "people-tasks-technology"]


def pdf_pages(path):
    return len(re.findall(rb"/Type\s*/Page[^s]", path.read_bytes()))


def test_brief_pages_and_pdfs_exist():
    for s in SLUGS:
        assert (ROOT / "briefs" / f"{s}.html").exists()
        pdf = ROOT / "assets" / "docs" / "briefs" / f"{s}.pdf"
        assert pdf.exists() and pdf.stat().st_size < 2_000_000
        assert pdf_pages(pdf) == 2, s


def test_index_links_every_brief_and_pdf():
    html = (ROOT / "briefs.html").read_text()
    for s in SLUGS:
        assert f'href="briefs/{s}.html"' in html
        assert f'href="assets/docs/briefs/{s}.pdf"' in html


def test_briefs_carry_citation_and_caveats():
    for s in SLUGS:
        html = (ROOT / "briefs" / f"{s}.html").read_text()
        assert "What we do not know yet" in html
        assert "Future Skills Centre" in html and "Bulut, O." in html
        assert "Surina" not in html
