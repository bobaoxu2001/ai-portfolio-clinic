"""Check a static Pages build without a running server."""
from html.parser import HTMLParser
from pathlib import Path
from unittest import TestCase
from urllib.parse import urlsplit


class Site(HTMLParser):
    def __init__(self):
        super().__init__()
        self.resources = []
        self.anchors = set()

    def handle_starttag(self, tag, attrs):
        values = dict(attrs)
        if "id" in values:
            self.anchors.add(values["id"])
        for key in ("src", "href"):
            if key in values:
                self.resources.append(urlsplit(values[key]))


class SiteTests(TestCase):
    def test_local_references(self):
        root = Path(__file__).parent.resolve()
        site = Site()
        site.feed((root / "index.html").read_text(encoding="utf-8"))
        self.assertIn("site.css", [url.path for url in site.resources])
        for url in site.resources:
            if url.scheme or url.netloc:
                continue
            if url.path:
                asset = (root / url.path).resolve()
                self.assertTrue(asset.is_relative_to(root) and asset.is_file(), url.path)
            elif url.fragment:
                self.assertIn(url.fragment, site.anchors)
