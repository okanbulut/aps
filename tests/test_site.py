import re
from html.parser import HTMLParser
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
PAGES = sorted(list(ROOT.glob("*.html")) + list((ROOT / "briefs").glob("*.html")))
BANNED = ["problem-solving", "well-being", "labour-market", "decision-tree",
          "high-performing", "one-size-fits-all", "skill-use"]
OFFICIAL_TITLE = "Identifying Adaptive Problem-Solving Profiles to Mitigate Systemic Barriers in Canada's Labour Market"


class Page(HTMLParser):
    def __init__(self):
        super().__init__()
        self.links, self.imgs, self.h1, self.lang = [], [], 0, None
        self.text, self._skip = [], 0

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == "html":
            self.lang = a.get("lang")
        if tag == "h1":
            self.h1 += 1
        if tag == "img":
            self.imgs.append(a)
        if tag in ("a", "link") and a.get("href"):
            self.links.append(a["href"])
        if tag in ("img", "script", "source", "video", "track") and a.get("src"):
            self.links.append(a["src"])
        if tag == "video" and a.get("poster"):
            self.links.append(a["poster"])
        if a.get("data-src"):
            self.links.append(a["data-src"])
        if tag in ("cite", "script", "style"):
            self._skip += 1

    def handle_endtag(self, tag):
        if tag in ("cite", "script", "style"):
            self._skip -= 1

    def handle_data(self, data):
        if not self._skip:
            self.text.append(data)


def parse(p):
    pg = Page()
    pg.feed(p.read_text())
    return pg


def chrome(p, part):
    m = re.search(rf"<!-- {part}:start -->(.*?)<!-- {part}:end -->", p.read_text(), re.S)
    assert m, f"{p.name} lacks {part} markers"
    return re.sub(r' aria-current="page"', "", m.group(1)).replace("../", "")


def test_pages_exist():
    names = {p.name for p in PAGES}
    assert "index.html" in names


@pytest.mark.parametrize("part", ["header", "footer"])
def test_shared_chrome(part):
    first = chrome(PAGES[0], part)
    for p in PAGES[1:]:
        assert chrome(p, part) == first, p.name


@pytest.mark.parametrize("page", PAGES, ids=lambda p: p.name)
def test_relative_links(page):
    for link in parse(page).links:
        if link.startswith(("http://", "https://", "mailto:", "#", "data:")):
            continue
        assert not link.startswith("/"), f"{page.name}: root-absolute link {link}"
        target = (page.parent / link.split("#")[0].split("?")[0]).resolve()
        assert target.exists(), f"{page.name}: missing {link}"


@pytest.mark.parametrize("page", PAGES, ids=lambda p: p.name)
def test_images_have_alt(page):
    for img in parse(page).imgs:
        assert "alt" in img, f"{page.name}: {img.get('src')}"


@pytest.mark.parametrize("page", PAGES, ids=lambda p: p.name)
def test_lang_and_h1(page):
    pg = parse(page)
    assert pg.lang == "en-CA"
    assert pg.h1 == 1


@pytest.mark.parametrize("page", PAGES, ids=lambda p: p.name)
def test_no_hyphenated_compounds(page):
    text = " ".join(parse(page).text).replace(OFFICIAL_TITLE, "")
    for word in BANNED:
        assert word not in text.lower(), f"{page.name}: '{word}'"


@pytest.mark.parametrize("page", PAGES, ids=lambda p: p.name)
def test_capital_after_colon(page):
    """House style: the first word after a colon is capitalised (email addresses excepted)."""
    text = re.sub(r"\s+", " ", "".join(parse(page).text))
    bad = [m.group(0) for m in re.finditer(r"\S{0,20}:\s+[a-z][\w.@-]*", text) if "@" not in m.group(0)]
    assert not bad, f"{page.name}: {bad[:5]}"


@pytest.mark.parametrize("page", PAGES, ids=lambda p: p.name)
def test_link_preview_tags(page):
    text = page.read_text()
    assert 'property="og:image" content="https://apsprofiles.ca/assets/img/og-card.png"' in text
    assert 'name="twitter:card" content="summary_large_image"' in text
    if page.name != "404.html":
        rel = page.relative_to(ROOT).as_posix()
        expected = "https://apsprofiles.ca/" + ("" if rel == "index.html" else rel)
        assert f'<link rel="canonical" href="{expected}">' in text


def test_sitemap_lists_every_page():
    sitemap = (ROOT / "sitemap.xml").read_text()
    for page in PAGES:
        rel = page.relative_to(ROOT).as_posix()
        loc = "https://apsprofiles.ca/" + ("" if rel == "index.html" else rel)
        assert (f"<loc>{loc}</loc>" in sitemap) == (page.name != "404.html"), rel
    assert "Sitemap: https://apsprofiles.ca/sitemap.xml" in (ROOT / "robots.txt").read_text()
    assert (ROOT / "assets/img/og-card.png").exists()


@pytest.mark.parametrize("page", PAGES, ids=lambda p: p.name)
def test_visitor_counter(page):
    assert page.read_text().count("static.cloudflareinsights.com/beacon.min.js") == 1
