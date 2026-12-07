"""Check local built-site links and anchors without making network requests."""

from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urljoin, urlsplit

DIST = Path(__file__).resolve().parents[1] / "dist"
DOMAIN = "agentcourses.io"


class Document(HTMLParser):
    def __init__(self, path):
        super().__init__()
        self.anchors = set()
        self.links = []
        self.feed(path.read_text(encoding="utf-8"))

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if attrs.get("id"):
            self.anchors.add(attrs["id"])
        if tag == "a" and attrs.get("href"):
            self.links.append(attrs["href"])


def main():
    documents = {path: Document(path) for path in sorted(DIST.rglob("*.html"))}
    if not documents:
        raise SystemExit("No built HTML files to check")
    checked = 0
    broken = []
    for path, document in documents.items():
        route = path.relative_to(DIST).as_posix().removesuffix("index.html")
        for href in document.links:
            url = urlsplit(urljoin(f"https://{DOMAIN}/{route}", href))
            if url.netloc != DOMAIN or url.scheme not in ("http", "https"):
                continue
            target = DIST / unquote(url.path).lstrip("/")
            if target.is_dir():
                target /= "index.html"
            elif not target.is_file() and not target.suffix:
                target /= "index.html"
            checked += 1
            if not target.is_file() or (
                url.fragment and target in documents and unquote(url.fragment) not in documents[target].anchors
            ):
                broken.append(f"{route or '/'}: {href}")
    if broken:
        raise SystemExit("Broken site links:\n" + "\n".join(broken))
    print(f"Checked {checked} local links in {len(documents)} pages.")


if __name__ == "__main__":
    main()
