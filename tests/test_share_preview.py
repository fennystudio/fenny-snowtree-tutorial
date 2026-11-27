"""The DM tutorial link must expose the approved Christmas-tree product image."""
from html.parser import HTMLParser
from pathlib import Path
import unittest


MAIN_IMAGE = (
    "https://flowers.fenny-studio.com/wp-content/uploads/2026/11/"
    "IMG_5228_4406ce-1024x1024.png"
)
PAGE_URL = "https://fennystudio.github.io/fenny-snowtree-tutorial/"


class HeadMetadata(HTMLParser):
    def __init__(self):
        super().__init__()
        self.in_head = False
        self.meta = {}

    def handle_starttag(self, tag, attrs):
        if tag == "head":
            self.in_head = True
        if self.in_head and tag == "meta":
            attrs = dict(attrs)
            key = attrs.get("property") or attrs.get("name")
            if key:
                self.meta[key] = attrs.get("content", "")

    def handle_endtag(self, tag):
        if tag == "head":
            self.in_head = False


def assert_preview(test, html):
    parsed = HeadMetadata()
    parsed.feed(html)
    test.assertEqual(parsed.meta.get("og:image"), MAIN_IMAGE)
    test.assertEqual(parsed.meta.get("twitter:image"), MAIN_IMAGE)
    test.assertEqual(parsed.meta.get("og:url"), PAGE_URL)
    test.assertIn("冰雪童話聖誕樹", parsed.meta.get("og:title", ""))
    test.assertEqual(parsed.meta.get("twitter:card"), "summary_large_image")


class SharePreviewTest(unittest.TestCase):
    def test_tutorial_exposes_approved_tree_main_image(self):
        html = (Path(__file__).resolve().parents[1] / "index.html").read_text()
        assert_preview(self, html)

    def test_original_missing_preview_is_rejected(self):
        # The exact incident shape: a readable page and title, but no share image.
        with self.assertRaises(AssertionError):
            assert_preview(self, "<head><title>冰雪童話聖誕樹</title></head>")
