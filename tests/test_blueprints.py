"""The three draft Blueprints, published under blueprints/ by the owner's decision of 5 December 2026."""
import pathlib
import re
import unittest

ROOT = pathlib.Path(__file__).resolve().parent.parent
HERE = ROOT / "blueprints"
PAGES = ("index.html", "customer-management.html", "appointments-and-communication.html", "financial.html")


class Blueprints(unittest.TestCase):
    def test_each_page_says_it_is_a_draft_not_tested_on_a_real_business(self):
        for name in PAGES:
            page = (HERE / name).read_text(encoding="utf-8")
            self.assertIn("<b>Draft blueprints.</b>", page, name)
            self.assertIn("not been tested on Impact or on any real business", page, name)

    def test_no_wording_meant_only_for_the_team_is_left(self):
        for name in PAGES:
            page = (HERE / name).read_text(encoding="utf-8")
            self.assertNotRegex(page, r"(?i)private (preview|development|repository)|not for publication|prototype|data-private", name)

    def test_every_local_link_and_template_exists(self):
        for name in PAGES:
            page = (HERE / name).read_text(encoding="utf-8")
            for href in re.findall(r'(?:href|src)="(?!#|https?:|mailto:)([^"#]+)', page):
                self.assertTrue((HERE / href).resolve().exists() or (HERE / href / "index.html").resolve().exists(), (name, href))

    def test_the_homepage_links_to_them(self):
        self.assertIn('href="blueprints/"', (ROOT / "index.html").read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
