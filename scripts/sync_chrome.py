"""Copy the shared header and footer into every page.

Run after editing partials/header.html or partials/footer.html:
    python scripts/sync_chrome.py
Pages keep their own content; only the text between the markers is replaced.
"""
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MARKERS = {"header": ROOT / "partials/header.html", "footer": ROOT / "partials/footer.html"}


def pages():
    return sorted(list(ROOT.glob("*.html")) + list((ROOT / "briefs").glob("*.html")))


def render(part: str, page: Path) -> str:
    root = "../" if page.parent.name == "briefs" else ""
    html = MARKERS[part].read_text().replace("{root}", root)
    # mark the current page in the nav
    target = f'href="{root}{page.name}"' if page.parent == ROOT else f'href="{root}briefs.html"'
    return html.replace(target + ">", target + ' aria-current="page">', 1)


def sync(page: Path) -> bool:
    text = page.read_text()
    new = text
    for part in MARKERS:
        pat = re.compile(rf"(<!-- {part}:start -->)(.*?)(<!-- {part}:end -->)", re.S)
        new = pat.sub(lambda m: m.group(1) + "\n" + render(part, page) + m.group(3), new)
    if new != text:
        page.write_text(new)
    return new != text


if __name__ == "__main__":
    for p in pages():
        print(("updated " if sync(p) else "ok      ") + str(p.relative_to(ROOT)))
