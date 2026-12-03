"""The hero figure: a phone-book page of example listings, annotated in ballpoint."""
import pathlib
import re
import sys
import unittest
import xml.etree.ElementTree as ET

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "src"))

import data as D  # noqa: E402
from figure import page_svg  # noqa: E402

LISTINGS = [
    ("Cleaning", [("Rosa's Cleaning", "555-0142"), ("Two Sisters Maids", "555-0108")]),
    ("Heating and air", [("Dre's Heating & Air", "555-0177")]),
    ("Lawn care", [("Green Row Lawn Care", "555-0119")]),
]
STORY = {"from": "Rosa's Cleaning", "to": "Dre's Heating & Air", "count": 5}


def marks(svg):
    """(classes, drawing order) of every pen mark, in document order."""
    return [(m.group(1), int(m.group(2))) for m in re.finditer(r'<path class="(mark [^"]*)" style="--i:(\d+)"', svg)]


class Page(unittest.TestCase):
    def setUp(self):
        self.svg = page_svg(LISTINGS, STORY)

    def test_is_well_formed_markup(self):
        root = ET.fromstring(self.svg)
        self.assertTrue(root.tag.endswith("svg"))

    def test_is_one_image_named_by_its_own_title_and_description(self):
        root = ET.fromstring(self.svg)
        self.assertEqual(root.get("role"), "img")
        ids = {el.get("id") for el in root.iter() if el.get("id")}
        labelled = root.get("aria-labelledby").split()
        self.assertEqual(len(labelled), 2)
        self.assertLessEqual(set(labelled), ids)
        tags = {el.get("id"): el.tag.split("}")[-1] for el in root.iter() if el.get("id") in labelled}
        self.assertEqual(sorted(tags.values()), ["desc", "title"])

    def test_every_listing_name_is_printed_once(self):
        for name in ("Rosa’s Cleaning", "Two Sisters Maids", "Dre’s Heating &amp; Air", "Green Row Lawn Care"):
            self.assertEqual(self.svg.count(f">{name}</text>"), 1, name)

    def test_every_category_is_printed_once(self):
        for category in ("Cleaning", "Heating and air", "Lawn care"):
            self.assertEqual(self.svg.count(f">{category}</text>"), 1, category)

    def test_every_printed_number_is_fictional(self):
        numbers = re.findall(r">(\d{3}-\d{4})</text>", self.svg)
        self.assertEqual(len(numbers), 4)
        for n in numbers:
            self.assertRegex(n, r"^555-01\d\d$")

    def test_circles_both_listings_in_the_story(self):
        self.assertEqual([c for c, _ in marks(self.svg)].count("mark oval"), 2)

    def test_draws_one_arrow_between_them(self):
        self.assertEqual([c for c, _ in marks(self.svg)].count("mark arrow"), 1)

    def test_tally_has_one_stroke_per_count_and_the_fifth_is_a_slash(self):
        classes = [c for c, _ in marks(self.svg) if c.startswith("mark tally")]
        self.assertEqual(classes, ["mark tally"] * 4 + ["mark tally slash"])

    def test_a_count_of_three_has_no_slash(self):
        classes = [c for c, _ in marks(page_svg(LISTINGS, dict(STORY, count=3))) if c.startswith("mark tally")]
        self.assertEqual(classes, ["mark tally"] * 3)

    def test_a_count_of_nine_starts_a_second_group(self):
        classes = [c for c, _ in marks(page_svg(LISTINGS, dict(STORY, count=9))) if c.startswith("mark tally")]
        self.assertEqual(classes, ["mark tally"] * 4 + ["mark tally slash"] + ["mark tally"] * 4)

    def test_marks_are_numbered_in_the_order_the_pen_draws_them(self):
        found = marks(self.svg)
        self.assertEqual([i for _, i in found], list(range(len(found))))
        self.assertEqual([c.split()[1] for c, _ in found][:3], ["oval", "arrow", "oval"])

    def test_every_mark_can_be_drawn_on_by_dash_offset(self):
        paths = re.findall(r'<path class="mark [^>]*>', self.svg)
        self.assertEqual(len(paths), 8)
        for p in paths:
            self.assertIn('pathLength="1"', p)

    def test_the_same_input_always_gives_the_same_drawing(self):
        self.assertEqual(self.svg, page_svg(LISTINGS, STORY))

    def test_the_story_can_point_up_the_page(self):
        svg = page_svg(LISTINGS, {"from": "Green Row Lawn Care", "to": "Rosa's Cleaning", "count": 2})
        ET.fromstring(svg)
        self.assertEqual([c for c, _ in marks(svg)].count("mark arrow"), 1)

    def test_names_are_printed_as_text_never_as_markup(self):
        svg = page_svg([("Odd", [("A <b> & Co", "555-0101"), ("Plain", "555-0102")])],
                       {"from": "A <b> & Co", "to": "Plain", "count": 1})
        ET.fromstring(svg)
        self.assertIn(">A &lt;b&gt; &amp; Co</text>", svg)

    def test_a_story_about_an_unknown_listing_is_refused(self):
        with self.assertRaises(ValueError):
            page_svg(LISTINGS, dict(STORY, to="Nobody's Garage"))

    def test_a_story_about_one_listing_twice_is_refused(self):
        with self.assertRaises(ValueError):
            page_svg(LISTINGS, dict(STORY, to=STORY["from"]))

    def test_builds_from_the_real_content(self):
        ET.fromstring(page_svg(D.LISTINGS, D.STORY))


if __name__ == "__main__":
    unittest.main()
