"""The privacy page Google sign-in needs: it describes only what the site and its connection actually do."""
import pathlib
import re
import sys
import unittest

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))
import data as D  # noqa: E402

PAGE = (ROOT / "privacy.html").read_text(encoding="utf-8")


class Privacy(unittest.TestCase):
    def test_it_names_the_contact_address_and_how_to_delete(self):
        self.assertIn(D.CONTACT["email"], PAGE)
        self.assertIn("delete", PAGE)

    def test_the_times_it_states_are_the_connections_own(self):
        self.assertIn("for 10 minutes", PAGE)        # relay: sign-in codes expire after 600 seconds
        self.assertIn("up to 30 days", PAGE)          # relay: SESSION_DAYS = 30
        self.assertIn("for one hour", PAGE)           # relay: rate-limit counts expire after 3600 seconds

    def test_it_promises_no_selling_and_has_no_tracking(self):
        self.assertIn("We do not sell your details", PAGE)
        self.assertIn("no analytics", PAGE)
        self.assertNotRegex(PAGE, r"googletagmanager|google-analytics|gtag\(")

    def test_every_page_links_to_it(self):
        self.assertIn('href="privacy.html"', (ROOT / "index.html").read_text(encoding="utf-8"))
        self.assertIn('href="../privacy.html" hreflang="en"', (ROOT / "es" / "privacy.html").read_text(encoding="utf-8"))

    def test_it_says_it_is_not_legal_advice(self):
        self.assertIn("not legal advice", PAGE)
        self.assertFalse(re.search(r"\$\s?\d", re.sub(r"<style.*?</style>", "", PAGE, flags=re.S)))


if __name__ == "__main__":
    unittest.main()
