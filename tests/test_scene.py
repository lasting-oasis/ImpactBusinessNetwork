"""The hero's neighborhood: who is in it, who sends work to whom, and what the page needs to draw it."""
import json
import pathlib
import sys
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "tests"))

import data as D  # noqa: E402
from dom import parse  # noqa: E402
from scene import check, links_svg, loops, scene_json, tags_html  # noqa: E402

# key, first words, rest of the name, trade, across, depth, side the label sits on
M = [
    ("ann", "Ann's", "Cleaning", "Cleaning", 0.2, 0.3, "sw"),
    ("bo", "Bo's", "Heating & Air", "Heating and air", 0.5, 0.6, "nw"),
    ("cy", "Cy", "Auto <Repair>", "Auto repair", 0.5, 0.15, "s"),
    ("di", "Di's", "Painting", "Painting", 0.8, 0.8, "n"),
    ("ed", "Ed's", "Plumbing", "Plumbing", 0.85, 0.3, "e"),
]
L = [("ann", "bo"), ("ann", "cy"), ("bo", "cy"), ("bo", "di"), ("di", "ed"), ("ed", "bo")]
S = {"from": "ann", "to": "bo"}
SAY = {"sent": "{from} sent {to} a job.", "found": "A new customer found {to}.", "back": "{from} got one back."}


def member(key, across, depth, side="s"):
    return (key, key.title(), "Co", "Cleaning", across, depth, side)


class Check(unittest.TestCase):
    def test_a_sound_neighborhood_passes(self):
        check(M, L, S)

    def test_a_link_to_a_stranger_is_refused(self):
        with self.assertRaises(ValueError):
            check(M, L + [("ann", "zed")], S)

    def test_a_business_cannot_send_work_to_itself(self):
        with self.assertRaises(ValueError):
            check(M, L + [("di", "di")], S)

    def test_the_same_link_twice_is_refused_whichever_way_round(self):
        with self.assertRaises(ValueError):
            check(M, L + [("bo", "ann")], S)

    def test_two_businesses_with_one_key_are_refused(self):
        with self.assertRaises(ValueError):
            check(M + [member("ann", 0.5, 0.9)], L, S)

    def test_a_key_must_be_plain_lowercase_letters(self):
        with self.assertRaises(ValueError):
            check([member("Ann-1", 0.2, 0.3)] + M[1:], L, S)

    def test_a_label_side_must_be_a_compass_point(self):
        with self.assertRaises(ValueError):
            check([member("ann", 0.2, 0.3, "up")] + M[1:], L, S)

    def test_a_position_off_the_stage_is_refused(self):
        with self.assertRaises(ValueError):
            check([member("ann", 1.2, 0.3)] + M[1:], L, S)

    def test_two_businesses_on_top_of_each_other_are_refused(self):
        with self.assertRaises(ValueError):
            check([member("ann", 0.5, 0.55)] + M[1:], L, S)

    def test_the_first_job_must_travel_along_a_link(self):
        with self.assertRaises(ValueError):
            check(M, L, {"from": "ann", "to": "di"})

    def test_a_business_that_work_cannot_come_back_to_is_refused(self):
        # Fay is joined to Ann only, so a job she sends out has no way round to her again.
        with self.assertRaises(ValueError):
            check(M + [member("fay", 0.15, 0.85)], L + [("fay", "ann")], S)


class Loops(unittest.TestCase):
    def setUp(self):
        self.loops = loops(M, L)

    def test_every_business_has_a_way_round(self):
        self.assertEqual(sorted(self.loops), sorted(m[0] for m in M))

    def test_the_way_round_is_the_shortest_one(self):
        self.assertEqual(self.loops["ann"], ["bo", "cy"])
        self.assertEqual(self.loops["di"], ["bo", "ed"])

    def test_a_tie_goes_to_the_link_listed_first(self):
        # Bo can go round by Ann and Cy or by Di and Ed: both are three hops. Ann's link is listed first.
        self.assertEqual(self.loops["bo"], ["ann", "cy"])

    def test_each_step_of_a_way_round_follows_a_link_and_ends_next_door(self):
        joined = {frozenset(pair) for pair in L}
        for key, path in self.loops.items():
            stops = [key] + path + [key]
            self.assertEqual(len(set(path)), len(path), key)
            self.assertNotIn(key, path)
            for a, b in zip(stops, stops[1:]):
                self.assertIn(frozenset((a, b)), joined, (key, a, b))


class SceneData(unittest.TestCase):
    def setUp(self):
        self.raw = scene_json(M, L, S, SAY)
        self.scene = json.loads(self.raw)

    def test_lists_every_business_in_order(self):
        self.assertEqual([m["id"] for m in self.scene["members"]], ["ann", "bo", "cy", "di", "ed"])

    def test_gives_each_business_its_place_neighbors_and_way_round(self):
        bo = self.scene["members"][1]
        self.assertEqual((bo["u"], bo["v"]), (0.5, 0.6))
        self.assertEqual(bo["next"], ["ann", "cy", "di", "ed"])
        self.assertEqual(bo["loop"], ["ann", "cy"])
        self.assertEqual(bo["side"], [-1, -1])

    def test_names_are_whole_with_typographic_apostrophes(self):
        self.assertEqual(self.scene["members"][1]["name"], "Bo’s Heating & Air")
        self.assertEqual(self.scene["members"][2]["name"], "Cy Auto <Repair>")

    def test_carries_the_links_the_first_job_and_the_wording(self):
        self.assertEqual(self.scene["links"], [list(pair) for pair in L])
        self.assertEqual(self.scene["story"], ["ann", "bo"])
        self.assertEqual(self.scene["say"], SAY)

    def test_is_safe_to_put_inside_a_script_tag(self):
        self.assertNotIn("<", self.raw)
        self.assertNotIn("\n", self.raw)


class Labels(unittest.TestCase):
    def setUp(self):
        self.markup = tags_html(M)
        self.tags = parse(self.markup).classed("tag")

    def test_one_button_per_business_in_order(self):
        self.assertEqual([t.tag for t in self.tags], ["button"] * 5)
        self.assertEqual([t.attrs["data-node"] for t in self.tags], ["ann", "bo", "cy", "di", "ed"])

    def test_buttons_start_switched_off_and_say_what_pressing_does(self):
        for tag in self.tags:
            self.assertIn("disabled", tag.attrs)
            self.assertEqual(tag.attrs["type"], "button")
            self.assertEqual(tag.attrs["aria-describedby"], "net-how")

    def test_the_name_is_text_with_the_owners_part_marked(self):
        # A small screen shows only the trade; the owner's part is marked so it can be tucked away there.
        self.assertEqual(self.tags[2].classed("tag-name")[0].text(), "Cy Auto <Repair>")
        self.assertEqual(self.tags[2].classed("tag-first")[0].text(), "Cy")
        self.assertIn("Auto &lt;Repair&gt;", self.markup)
        self.assertEqual(self.tags[0].classed("tag-name")[0].text(), "Ann’s Cleaning")
        self.assertEqual(self.tags[0].classed("tag-first")[0].text(), "Ann’s")

    def test_nothing_else_in_the_name_is_wrapped(self):
        self.assertEqual(self.tags[2].classed("tag-rest"), [])

    def test_each_button_carries_its_place_and_label_side(self):
        self.assertEqual(self.tags[0].attrs["style"], "--u:0.2;--v:0.3;--dx:-1;--dy:1")
        self.assertEqual(self.tags[4].attrs["style"], "--u:0.85;--v:0.3;--dx:1;--dy:0")

    def test_the_count_starts_hidden_and_out_of_the_buttons_name(self):
        for tag in self.tags:
            count = tag.classed("tag-n")[0]
            self.assertIn("hidden", count.attrs)
            self.assertEqual(count.attrs["aria-hidden"], "true")


class FlatDrawing(unittest.TestCase):
    def setUp(self):
        self.svg = parse(links_svg(M, L)).tagged("svg")[0]

    def test_is_decoration_that_stretches_with_the_stage(self):
        self.assertEqual(self.svg.attrs["aria-hidden"], "true")
        self.assertEqual(self.svg.attrs["viewbox"], "0 0 100 100")
        self.assertEqual(self.svg.attrs["preserveaspectratio"], "none")

    def test_draws_one_line_per_link_between_the_two_businesses(self):
        lines = self.svg.tagged("line")
        self.assertEqual(len(lines), len(L))
        first = lines[0].attrs   # Ann (0.2, 0.3) to Bo (0.5, 0.6); depth runs up the page
        self.assertEqual((first["x1"], first["y1"], first["x2"], first["y2"]), ("20", "70", "50", "40"))

    def test_marks_each_business_with_a_bullseye_of_three_dots(self):
        marks = self.svg.tagged("path")
        self.assertEqual(len(marks), 3 * len(M))
        self.assertEqual([m.attrs["class"] for m in marks[:3]], ["nd nd-a", "nd nd-b", "nd nd-c"])
        self.assertTrue(all(m.attrs["d"].startswith("M20 70") for m in marks[:3]))   # Ann, at (0.2, 0.3)

    def test_lines_and_dots_keep_their_weight_when_the_drawing_is_stretched(self):
        for shape in self.svg.tagged("line") + self.svg.tagged("path"):
            self.assertEqual(shape.attrs["vector-effect"], "non-scaling-stroke")


class RealNeighborhood(unittest.TestCase):
    def test_the_neighborhood_in_data_is_sound(self):
        check(D.MEMBERS, D.LINKS, D.STORY)

    def test_its_data_parses_and_names_everyone(self):
        scene = json.loads(scene_json(D.MEMBERS, D.LINKS, D.STORY, D.SAY))
        self.assertEqual(len(scene["members"]), len(D.MEMBERS))
        self.assertTrue(all(m["loop"] for m in scene["members"]))


if __name__ == "__main__":
    unittest.main()
