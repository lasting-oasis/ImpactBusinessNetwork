"""The Spanish pages under es/: made from the English pages with src/es.py, so nothing is left in English."""
import pathlib
import re
import sys
import unittest

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))
import es  # noqa: E402
import spanish  # noqa: E402

PAGES = ("index", "account", "directory", "track", "privacy")


def read(path):
    return (ROOT / path).read_text(encoding="utf-8")


class EveryWordHasItsSpanish(unittest.TestCase):
    def test_no_english_text_on_any_page_lacks_spanish(self):
        for name in PAGES:
            with self.subTest(page=name):
                self.assertEqual(spanish.missing(read(f"{name}.html")), [])

    def test_the_built_spanish_pages_are_the_ones_in_the_repository(self):
        for name in PAGES:
            with self.subTest(page=name):
                self.assertEqual(read(f"es/{name}.html"), spanish.translate(read(f"{name}.html"), name))


class SpanishPages(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.pages = {name: read(f"es/{name}.html") for name in PAGES}

    def test_each_says_it_is_in_spanish(self):
        for name, page in self.pages.items():
            self.assertIn('<html lang="es"', page, name)

    def test_no_english_sentence_is_left_showing(self):
        visible = {name: spanish.visible_text(page) for name, page in self.pages.items()}
        for english in es.TEXT:
            if len(english.split()) < 4 or english in es.SAME:
                continue
            for name, pieces in visible.items():
                self.assertNotIn(english, pieces, f"{name}: still in English: {english}")

    def test_the_switch_goes_back_to_the_same_page_in_english(self):
        for name, back in (("index", "../"), ("account", "../account.html"), ("directory", "../directory.html"), ("track", "../track.html"), ("privacy", "../privacy.html")):
            links = re.findall(r'<a [^>]*data-lang-switch[^>]*>([^<]*)</a>', self.pages[name])
            self.assertTrue(links, name)
            self.assertEqual(set(links), {"English"}, name)
            self.assertIn(f'data-lang-switch href="{back}" hreflang="en" lang="en"', self.pages[name])

    def test_the_english_pages_offer_spanish(self):
        self.assertIn('data-lang-switch href="es/" hreflang="es" lang="es">Español</a>', read("index.html"))
        for name in PAGES[1:]:
            self.assertIn(f'data-lang-switch href="es/{name}.html" hreflang="es" lang="es">Español</a>', read(f"{name}.html"))

    def test_the_academy_link_leaves_the_spanish_folder_and_says_it_is_in_english(self):
        self.assertIn('href="../academy/"', self.pages["index"])
        self.assertNotRegex(self.pages["index"], r'href="academy/')
        self.assertIn('href="../blueprints/"', self.pages["index"])
        self.assertNotRegex(self.pages["index"], r'href="blueprints/')
        self.assertIn("(en inglés)", self.pages["index"])

    def test_messages_from_the_website_connection_are_translated_only_in_spanish(self):
        self.assertIn("var L10N={};", read("account.html"))
        self.assertNotIn("var L10N={};", self.pages["account"])
        self.assertIn("Solicitud recibida", self.pages["track"])

    def test_dates_are_written_the_spanish_way(self):
        self.assertNotIn("'en-US'", self.pages["account"])
        self.assertIn("'es-US'", self.pages["account"])

    def test_it_says_it_was_machine_translated(self):
        self.assertIn("traducida a máquina", self.pages["index"])


if __name__ == "__main__":
    unittest.main()
