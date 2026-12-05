"""The Academy, published on 4 December 2026 by the owner's decision: all 41 guides, each marked as a draft."""
import pathlib
import re
import unittest

ROOT = pathlib.Path(__file__).resolve().parent.parent
PAGE = (ROOT / "academy" / "index.html").read_text(encoding="utf-8")


class Academy(unittest.TestCase):
    def test_every_guide_is_there_and_says_it_is_a_draft(self):
        self.assertEqual(PAGE.count("<article"), 41)
        self.assertEqual(PAGE.count("Draft. Not yet checked by a professional or tested by an owner."), 41)

    def test_the_top_of_the_page_says_drafts_are_not_professional_advice(self):
        strip = re.search(r'<div class="strip".*?</div></div>', PAGE, re.S).group(0)
        self.assertIn("Draft guides.", strip)
        self.assertIn("not legal, tax or financial advice", strip)
        self.assertIn('href="../"', strip)

    def test_no_wording_meant_only_for_the_team_is_left(self):
        for words in ("Prototype", "Private and not published", "prototype</title>", "Academy: prototype"):
            self.assertNotIn(words, PAGE)

    def test_the_homepage_links_to_it(self):
        self.assertIn('href="academy/"', (ROOT / "index.html").read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
