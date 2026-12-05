import json, re
from datetime import date
from pathlib import Path
from PIL import Image
ROOT = Path(__file__).resolve().parents[1]
TEAM = ["Okan Bulut", "Joseph Marchand", "Ronny Scherer", "Samuel Greiff", "Andrew McGee",
        "Bin Tan", "Elisabetta Mazzullo", "Xiaoxiao Liu"]

def test_eight_people():
    html = (ROOT / "team.html").read_text()
    assert html.count('class="person"') == 8
    for n in TEAM:
        assert n in html

def test_surina_not_on_site():
    for p in list(ROOT.glob("*.html")) + list(ROOT.glob("briefs/*.html")) + [ROOT / "content/publications.json"]:
        assert "Surina" not in p.read_text(), p.name

def test_photos():
    for n in TEAM:
        p = ROOT / "assets/img/team" / (n.lower().replace(" ", "-") + ".jpg")
        assert p.stat().st_size <= 80_000
        assert Image.open(p).size == (400, 400)

def test_slides_pdf():
    p = ROOT / "assets/docs/PIAAC-APS-presentation-2026-10.pdf"
    assert p.exists() and p.stat().st_size < 10_000_000

def test_publications_json():
    items = json.loads((ROOT / "content/publications.json").read_text())
    for it in items:
        assert {"type", "title", "date", "url", "status"} <= it.keys()
        date.fromisoformat(it["date"])
        assert it["status"] in {"available", "coming_soon"}
    report = [i for i in items if i["type"] == "report"]
    assert report and report[0]["status"] == "coming_soon"
    assert report[0]["url"] == "https://fsc-ccf.ca/engage/piaac-research-projects/"
