"""The Academy and the Blueprints in Spanish, under es/, and the language switch on both languages."""
import pathlib
import re
import sys
import unittest

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))
import reading  # noqa: E402
import spanish_blocks  # noqa: E402

PAGES = ("academy/index.html", "blueprints/index.html", "blueprints/customer-management.html",
         "blueprints/appointments-and-communication.html", "blueprints/financial.html")


def read(path):
    return (ROOT / path).read_text(encoding="utf-8")


class EveryBlockHasItsSpanish(unittest.TestCase):
    def test_no_english_block_lacks_spanish(self):
        for name in PAGES:
            with self.subTest(page=name):
                self.assertEqual(spanish_blocks.missing(reading.plain(read(name)), reading.table()), [])

    def test_the_built_pages_are_the_ones_in_the_repository(self):
        for name in PAGES:
            with self.subTest(page=name):
                english, spanish = reading.pair(name, read(name))
                self.assertEqual(read(name), english, f"{name} is out of date: rebuild with python3 -I src/build.py .")
                self.assertEqual(read("es/" + name), spanish, f"es/{name} is out of date: rebuild with python3 -I src/build.py .")


class SpanishReadingPages(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.pages = {name: read("es/" + name) for name in PAGES}

    def test_each_says_it_is_in_spanish(self):
        for name, page in self.pages.items():
            self.assertIn('<html lang="es"', page, name)

    def test_the_structure_is_the_same_as_the_english_page(self):
        for name, page in self.pages.items():
            english = read(name)
            for pattern in (r'\sid="([^"]+)"', r'href="(#[^"]+)"', r"<(article|pre|table|input|li|h[1-4])\b"):
                self.assertEqual(re.findall(pattern, page), re.findall(pattern, english), (name, pattern))

    def test_all_46_guides_are_there(self):
        self.assertEqual(self.pages["academy/index.html"].count("<article"), 46)

    def test_no_long_english_block_is_left_showing(self):
        table = reading.table()
        for name, page in self.pages.items():
            shown = set(spanish_blocks.units(reading.plain(page)))
            for english, spanish in table.items():
                if english != spanish and len(english.split()) >= 6:
                    self.assertNotIn(english, shown, name)

    def test_the_switch_goes_to_the_same_page_in_the_other_language(self):
        for name in PAGES:
            there = "" if name.endswith("academy/index.html") else name.split("/")[1]
            folder = name.split("/")[0]
            self.assertIn(f'data-lang-switch href="../es/{folder}/{there}" hreflang="es" lang="es"', read(name), name)
            self.assertEqual(re.findall(r"<a [^>]*data-lang-switch[^>]*>([^<]*)</a>", read(name)), ["Español"], name)
            self.assertIn(f'data-lang-switch href="../../{folder}/{there}" hreflang="en" lang="en"', self.pages[name], name)
            self.assertEqual(re.findall(r"<a [^>]*data-lang-switch[^>]*>([^<]*)</a>", self.pages[name]), ["English"], name)

    def test_the_switch_keeps_the_guide_that_is_open(self):
        for page in (read("academy/index.html"), self.pages["academy/index.html"]):
            self.assertIn("location.hash", re.search(r"<script data-lang-switch>(.*?)</script>", page, re.S).group(1))

    def test_every_local_link_exists(self):
        for name, page in self.pages.items():
            here = (ROOT / "es" / name).parent
            for href in re.findall(r'(?:href|src)="(?!#|https?:|mailto:)([^"#]+)', page):
                target = (here / href).resolve()
                self.assertTrue(target.is_file() or (target / "index.html").is_file(), (name, href))

    def test_the_words_the_page_writes_itself_are_spanish(self):
        page = self.pages["academy/index.html"]
        for english in ("'Copy'", "'Copied'", " checked.'", "Fill in every box", "' out'", "does not match week 12"):
            self.assertNotIn(english, page)
        for spanish in ("'Copiar'", "'Copiado'", "Llene todos los cuadros"):
            self.assertIn(spanish, page)

    def test_the_spanish_home_page_links_to_the_spanish_copies(self):
        home = read("es/index.html")
        self.assertIn('href="academy/"', home)
        self.assertIn('href="blueprints/"', home)
        self.assertNotRegex(home, r'href="\.\./(academy|blueprints)/')
        self.assertNotRegex(home, r"(Academia|Planos|guías)[^<]*\(en inglés\)")


if __name__ == "__main__":
    unittest.main()
