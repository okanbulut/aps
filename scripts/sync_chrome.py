"""Copy the shared header and footer into every page, and write each page's
link preview tags (canonical address, Open Graph, and Twitter card).

Run after editing partials/header.html or partials/footer.html, or a page's
<title> or description:
    python scripts/sync_chrome.py
Pages keep their own content; only the text between the markers is replaced.
"""
import html
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MARKERS = {"header": ROOT / "partials/header.html", "footer": ROOT / "partials/footer.html"}


def pages():
    return sorted(list(ROOT.glob("*.html")) + list((ROOT / "briefs").glob("*.html")))


SITE = "https://apsprofiles.ca/"
SITE_NAME = "APS profiles"
CARD = SITE + "assets/img/og-card.png"
# Cloudflare Web Analytics (cookieless page view counts; dashboard in Okan's Cloudflare account)
ANALYTICS = ("<script type=\"module\" src=\"https://static.cloudflareinsights.com/beacon.min.js\" "
             "data-cf-beacon='{\"token\": \"fc57b693cb0c42b9bb049d062901ec6f\"}'></script>")
CARD_ALT = "Adaptive problem solving profiles in Canada's labour market: Four profiles of Canadian adults, 21.7%, 17.9%, 50.9%, and 9.5%"


def url(page: Path) -> str:
    rel = page.relative_to(ROOT).as_posix()
    return SITE if rel == "index.html" else SITE + rel


def render_meta(page: Path, text: str) -> str:
    title = html.unescape(re.search(r"<title>(.*?)</title>", text, re.S).group(1).strip())
    title = title.replace(" · " + SITE_NAME, "")
    desc = html.unescape(re.search(r'<meta name="description" content="([^"]*)"', text).group(1))
    a = lambda v: html.escape(v, quote=True)
    lines = []
    if page.name == "404.html":
        lines.append('<meta name="robots" content="noindex">')
    else:
        lines.append(f'<link rel="canonical" href="{url(page)}">')
        lines.append(f'<meta property="og:url" content="{url(page)}">')
    lines += [
        '<meta property="og:type" content="website">',
        f'<meta property="og:site_name" content="{SITE_NAME}">',
        f'<meta property="og:title" content="{a(title)}">',
        f'<meta property="og:description" content="{a(desc)}">',
        f'<meta property="og:image" content="{CARD}">',
        '<meta property="og:image:width" content="1200">',
        '<meta property="og:image:height" content="630">',
        f'<meta property="og:image:alt" content="{a(CARD_ALT)}">',
        '<meta property="og:locale" content="en_CA">',
        '<meta name="twitter:card" content="summary_large_image">',
        ANALYTICS,
    ]
    return "".join("  " + l + "\n" for l in lines) + "  "


def render(part: str, page: Path) -> str:
    root = "../" if page.parent.name == "briefs" else ""
    html = MARKERS[part].read_text().replace("{root}", root)
    # mark the current page in the nav
    target = f'href="{root}{page.name}"' if page.parent == ROOT else f'href="{root}briefs.html"'
    return html.replace(target + ">", target + ' aria-current="page">', 1)


def sync(page: Path) -> bool:
    text = page.read_text()
    new = text
    if "<!-- meta:start -->" not in new:
        new = re.sub(r'(<meta name="description" content="[^"]*">\n)',
                     r"\1  <!-- meta:start --><!-- meta:end -->\n", new, count=1)
    new = re.sub(r"(<!-- meta:start -->)(.*?)(<!-- meta:end -->)",
                 lambda m: m.group(1) + "\n" + render_meta(page, new) + m.group(3), new, flags=re.S)
    for part in MARKERS:
        pat = re.compile(rf"(<!-- {part}:start -->)(.*?)(<!-- {part}:end -->)", re.S)
        new = pat.sub(lambda m: m.group(1) + "\n" + render(part, page) + m.group(3), new)
    if new != text:
        page.write_text(new)
    return new != text


def write_sitemap() -> None:
    urls = [url(p) for p in pages() if p.name != "404.html"]
    urls.sort(key=lambda u: (u != SITE, u))
    body = "".join(f"  <url><loc>{u}</loc></url>\n" for u in urls)
    (ROOT / "sitemap.xml").write_text(
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + body + "</urlset>\n")


if __name__ == "__main__":
    for p in pages():
        print(("updated " if sync(p) else "ok      ") + str(p.relative_to(ROOT)))
    write_sitemap()
