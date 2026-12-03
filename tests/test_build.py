"""The page as assembled from data.py and shell.html."""
import base64
import contextlib
import io
import json
import pathlib
import re
import subprocess
import sys
import tempfile
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "tests"))

import build as B  # noqa: E402
import data as D  # noqa: E402
from calc import money, separately, split_dollars, tier_services  # noqa: E402
from dom import parse  # noqa: E402


def typo(s):
    return s.replace("'", "’")


def tokens(node):
    return (node.attrs.get("class") or "").split()


class Document(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.page = B.render()
        cls.doc = parse(cls.page)

    def test_no_placeholder_is_left(self):
        self.assertNotIn("{{", self.page)
        self.assertIsNone(re.search(r"\{\{?[A-Z_]{3,}\}\}", self.page))

    def test_is_one_english_page_with_one_main_heading(self):
        self.assertTrue(self.page.startswith("<!DOCTYPE html>\n<html lang=\"en\">"))
        self.assertEqual(len(self.doc.tagged("h1")), 1)
        self.assertIn("<title>Impact Business Network</title>", self.page)

    def test_has_a_description_search_engines_can_show(self):
        metas = [m for m in self.doc.tagged("meta") if m.attrs.get("name") == "description"]
        self.assertEqual(len(metas), 1)
        self.assertTrue(50 <= len(metas[0].attrs["content"]) <= 160)

    def test_names_its_public_address_for_search_and_link_previews(self):
        links = {l.attrs.get("rel"): l.attrs.get("href") for l in self.doc.tagged("link")}
        self.assertEqual(links.get("canonical"), D.SITE_URL)
        shared = {m.attrs["property"]: m.attrs["content"] for m in self.doc.tagged("meta") if "property" in m.attrs}
        described = [m.attrs["content"] for m in self.doc.tagged("meta") if m.attrs.get("name") == "description"][0]
        self.assertEqual(shared.get("og:url"), D.SITE_URL)
        self.assertEqual(shared.get("og:title"), "Impact Business Network")
        self.assertEqual(shared.get("og:description"), described)

    def test_has_a_tab_icon_that_needs_no_extra_file(self):
        icons = [l.attrs["href"] for l in self.doc.tagged("link") if l.attrs.get("rel") == "icon"]
        self.assertEqual(len(icons), 1)
        self.assertTrue(icons[0].startswith("data:image/svg+xml,"))

    def test_every_in_page_link_has_a_target(self):
        ids = {n.attrs["id"] for n in self.doc.walk() if "id" in n.attrs}
        wanted = {n.attrs["href"][1:] for n in self.doc.tagged("a") if n.attrs.get("href", "").startswith("#")}
        self.assertEqual(wanted - ids, set())

    def test_ids_are_unique(self):
        ids = [n.attrs["id"] for n in self.doc.walk() if "id" in n.attrs]
        self.assertEqual(sorted(ids), sorted(set(ids)))

    def test_the_sections_exist_in_reading_order(self):
        order = [n.attrs["id"] for n in self.doc.tagged("section")]
        self.assertEqual(order, ["top", "count", "plans", "math", "fund", "join"])

    def test_every_section_but_the_hero_opens_with_a_second_level_heading(self):
        for sid in ("count", "plans", "math", "fund", "join"):
            self.assertTrue(self.doc.by_id(sid).tagged("h2"), sid)

    def test_no_insecure_address(self):
        self.assertNotIn("http://", self.page.replace("http://www.w3.org/", ""))

    def test_the_only_outside_script_is_the_3d_library_the_sister_site_loads(self):
        srcs = [s.attrs["src"] for s in self.doc.tagged("script") if "src" in s.attrs]
        self.assertEqual(srcs, ["https://cdnjs.cloudflare.com/ajax/libs/three.js/r128/three.min.js"])
        self.assertEqual(B.THREE_URL, srcs[0])

    def test_the_3d_library_loads_after_the_page_already_works_and_before_the_scene(self):
        form, library, scene = (self.page.index(mark) for mark in ("$('join-form')", 'three.min.js"', "__ibnNet"))
        self.assertLess(form, library)
        self.assertLess(library, scene)

    def test_links_to_the_sister_site(self):
        hrefs = [n.attrs.get("href", "") for n in self.doc.tagged("a")]
        self.assertIn(D.SOLUTIONS_URL, hrefs)

    def test_copy_keeps_the_house_rules(self):
        text = self.doc.by_id("main").text() + " " + self.doc.tagged("footer")[0].text() + " " + self.doc.tagged("header")[0].text()
        self.assertNotIn("→", text)
        self.assertEqual(re.findall(r"\b[A-Z]{3,}\b", text), [])
        self.assertEqual(re.findall(r"\b(loans?|lend|lending|cash advance)\b", text.lower()), [])

    def test_apostrophes_are_typographic_and_ampersands_escaped(self):
        self.assertIn("Dre’s Heat &amp; Air", self.page)
        self.assertNotIn("'", self.doc.by_id("main").text())


class Hero(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.doc = parse(B.render())
        cls.names = {m[0]: typo(f"{m[1]} {m[2]}") for m in D.MEMBERS}

    def test_headline_is_two_sentences(self):
        self.assertEqual(self.doc.tagged("h1")[0].text(), "Send a neighbor work. See what comes back.")

    def test_hero_offers_joining_and_the_plans(self):
        copy = self.doc.by_id("hero-copy")
        self.assertTrue([a for a in copy.tagged("a") if a.attrs.get("data-choose") == "free"])
        self.assertTrue([a for a in copy.tagged("a") if a.attrs.get("href") == "#plans"])

    def test_the_scene_has_a_label_for_every_business(self):
        tags = self.doc.by_id("net-stage").classed("tag")
        self.assertEqual([t.attrs["data-node"] for t in tags], [m[0] for m in D.MEMBERS])
        self.assertEqual([t.classed("tag-name")[0].text() for t in tags], list(self.names.values()))

    def test_labels_stay_switched_off_until_the_scene_is_running(self):
        for tag in self.doc.by_id("net-stage").classed("tag"):
            self.assertEqual(tag.tag, "button")
            self.assertIn("disabled", tag.attrs)

    def test_the_scene_gets_a_box_to_draw_in_and_its_data(self):
        self.assertIsNotNone(self.doc.by_id("net-view"))
        holder = self.doc.by_id("net-data")
        self.assertEqual(holder.attrs["type"], "application/json")
        scene = json.loads("".join(c for c in holder.children if isinstance(c, str)))
        self.assertEqual([m["id"] for m in scene["members"]], [m[0] for m in D.MEMBERS])
        self.assertEqual(scene["story"], [D.STORY["from"], D.STORY["to"]])
        self.assertEqual(scene["say"], D.SAY)

    def test_a_flat_drawing_stands_in_where_the_3d_scene_cannot_run(self):
        drawings = self.doc.by_id("net-stage").classed("net-links")
        self.assertEqual(len(drawings), 1)
        self.assertEqual(len(drawings[0].tagged("line")), len(D.LINKS))

    def test_invented_businesses_are_labeled_as_made_up(self):
        self.assertIn("made-up", self.doc.by_id("net-cap").text())

    def test_the_first_job_is_written_down_under_the_scene(self):
        line = D.SAY["sent"].format(**{"from": self.names[D.STORY["from"]], "to": self.names[D.STORY["to"]]})
        self.assertEqual(self.doc.by_id("net-log").text(), line)

    def test_the_caption_says_how_to_play_and_the_labels_point_to_it(self):
        self.assertIn("Tap a business", self.doc.by_id("net-how").text())

    def test_results_of_a_press_are_announced_politely(self):
        self.assertEqual(self.doc.by_id("net-status").attrs.get("role"), "status")
        self.assertEqual(self.doc.by_id("net-status").text(), "")


class Counting(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.doc = parse(B.render())
        cls.count = cls.doc.by_id("count")

    def test_steps_are_an_ordered_list_of_three(self):
        lists = self.count.tagged("ol")
        self.assertEqual(len(lists), 1)
        self.assertEqual(len([c for c in lists[0].children if not isinstance(c, str)]), 3)

    def test_steps_and_rules_come_from_the_content(self):
        text = self.count.text()
        for title, detail in D.COUNT_STEPS + D.RULES:
            self.assertIn(typo(title), text)
            self.assertIn(typo(detail), text)

    def test_statement_is_labeled_as_an_example(self):
        self.assertIn("Example", self.doc.by_id("statement").text())

    def test_statement_adds_up(self):
        text = self.doc.by_id("statement").text()
        jobs = D.STATEMENT["jobs"]
        price = {t[0]: t[2] for t in D.TIERS}[D.STATEMENT["plan"]]
        self.assertIn(money(sum(j[2] for j in jobs)), text)
        self.assertIn(money(price), text)
        for came_by, job, paid, proof in jobs:
            self.assertIn(typo(job), text)
            self.assertIn(money(paid), text)
            self.assertIn(proof, text)

    def test_statement_counts_its_new_customers(self):
        rows = self.doc.by_id("statement").find_all(lambda n: "data-paid" in n.attrs)
        self.assertEqual(len(rows), len(D.STATEMENT["jobs"]))
        self.assertEqual(self.doc.by_id("st-new").text(), str(len(D.STATEMENT["jobs"])))


class Plans(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.doc = parse(B.render())

    def test_membership_is_listed_as_free(self):
        free = self.doc.by_id("plan-free")
        text = free.text()
        self.assertIn("Free", text)
        for line in D.FREE_GETS:
            self.assertIn(typo(line), text)
        self.assertTrue([a for a in free.tagged("a") if a.attrs.get("data-choose") == "free"])

    def test_each_plan_shows_its_name_price_and_purpose(self):
        for key, name, price, adds, pitch in D.TIERS:
            card = self.doc.by_id(f"plan-{key}")
            self.assertEqual(card.tagged("h3")[0].text(), name)
            self.assertIn(f"{money(price)} a month", card.text())
            self.assertIn(typo(pitch), card.text())

    def test_each_plan_links_the_services_it_adds_to_the_sister_site(self):
        for key, name, price, adds, pitch in D.TIERS:
            hrefs = [a.attrs.get("href") for a in self.doc.by_id(f"plan-{key}").tagged("a")]
            for sid in adds:
                self.assertIn(f"{D.SOLUTIONS_URL}#m{sid}", hrefs, name)

    def test_each_plan_says_what_each_added_service_delivers(self):
        gets = {m[0]: m[4] for m in D.MONTHLY}
        for key, name, price, adds, pitch in D.TIERS:
            text = self.doc.by_id(f"plan-{key}").text()
            for sid in adds:
                self.assertIn(typo(gets[sid]), text, name)

    def test_each_plan_shows_what_its_services_cost_one_by_one(self):
        for key, name, price, adds, pitch in D.TIERS:
            apart = money(separately(tier_services(D.TIERS, key), D.MONTHLY))
            self.assertIn(apart, self.doc.by_id(f"plan-{key}").text(), name)

    def test_later_plans_say_they_include_the_one_before(self):
        self.assertIn("Everything in Found", self.doc.by_id("plan-growing").text())
        self.assertIn("Everything in Growing", self.doc.by_id("plan-run").text())

    def test_each_plan_has_a_button_named_for_it(self):
        for key, name, price, adds, pitch in D.TIERS:
            buttons = [a for a in self.doc.by_id(f"plan-{key}").tagged("a") if a.attrs.get("data-choose") == key]
            self.assertEqual(len(buttons), 1)
            self.assertEqual(buttons[0].text(), f"Choose {name}")
            self.assertEqual(buttons[0].attrs["href"], "#join")

    def test_terms_come_from_the_content(self):
        text = self.doc.by_id("plans").text()
        for title, detail, confirmed in D.TERMS:
            self.assertIn(typo(title), text)
            self.assertIn(typo(detail), text)

    def test_only_unconfirmed_terms_carry_a_draft_mark(self):
        items = [c for c in self.doc.by_id("terms").children if not isinstance(c, str)]
        self.assertEqual([bool(i.classed("draft")) for i in items], [not t[2] for t in D.TERMS])


class Math(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.doc = parse(B.render())

    def test_every_plan_has_its_split_in_the_markup_and_none_is_hidden(self):
        shares = [row[2] for row in D.SPLIT]
        for key, name, price, adds, pitch in D.TIERS:
            panel = self.doc.by_id(f"split-{key}")
            self.assertIsNotNone(panel, key)
            self.assertNotIn("hidden", panel.attrs)
            amounts = [int(n.attrs["data-amount"]) for n in panel.find_all(lambda n: "data-amount" in n.attrs)]
            self.assertEqual(amounts, split_dollars(price, shares))
            self.assertEqual(sum(amounts), price)

    def test_split_rows_show_label_percent_amount_and_reason(self):
        panel = self.doc.by_id(f"split-{D.TIERS[0][0]}")
        text = panel.text()
        amounts = split_dollars(D.TIERS[0][2], [row[2] for row in D.SPLIT])
        for (key, label, share, pays_for), amount in zip(D.SPLIT, amounts):
            self.assertIn(label, text)
            self.assertIn(f"{share}%", text)
            self.assertIn(money(amount), text)
            self.assertIn(typo(pays_for), text)

    def test_one_tab_per_plan_with_the_first_pressed(self):
        tabs = self.doc.find_all(lambda n: "data-split" in n.attrs)
        self.assertEqual([t.attrs["data-split"] for t in tabs], [t[0] for t in D.TIERS])
        self.assertEqual([t.attrs["aria-pressed"] for t in tabs], ["true"] + ["false"] * (len(D.TIERS) - 1))
        for tab in tabs:
            self.assertEqual(tab.tag, "button")
            self.assertEqual(tab.attrs["aria-controls"], f"split-{tab.attrs['data-split']}")

    def test_what_we_cut_is_struck_through(self):
        struck = [s.text() for s in self.doc.by_id("math").tagged("s")]
        self.assertEqual(struck, [typo(c) for c in D.CUT])

    def test_what_does_the_work_instead_is_listed(self):
        text = self.doc.by_id("math").text()
        for title, detail in D.INSTEAD:
            self.assertIn(typo(title), text)
            self.assertIn(typo(detail), text)


class Fund(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.doc = parse(B.render())
        cls.text = cls.doc.by_id("fund").text()

    def test_totals_are_published_with_their_date(self):
        self.assertEqual(self.doc.by_id("fund-in").text(), money(D.FUND["in"]))
        self.assertEqual(self.doc.by_id("fund-starts").text(), str(D.FUND["starts"]))
        self.assertIn(D.AS_OF, self.text)

    def test_share_named_in_the_text_matches_the_split(self):
        share = {row[0]: row[2] for row in D.SPLIT}["newcomers"]
        self.assertIn(f"{share} cents of every plan dollar", self.text)

    def test_sponsoring_is_offered(self):
        buttons = [a for a in self.doc.by_id("fund").tagged("a") if a.attrs.get("data-choose") == "sponsor"]
        self.assertEqual(len(buttons), 1)
        self.assertEqual(buttons[0].text(), "Sponsor a newcomer")


class Join(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.doc = parse(B.render())
        cls.form = cls.doc.by_id("join-form")

    def test_form_offers_free_each_plan_and_sponsoring(self):
        radios = [i for i in self.form.tagged("input") if i.attrs.get("name") == "want"]
        self.assertEqual([r.attrs["value"] for r in radios], ["free"] + [t[0] for t in D.TIERS] + ["sponsor"])
        self.assertEqual([("checked" in r.attrs) for r in radios], [True] + [False] * (len(radios) - 1))

    def test_plan_choices_carry_their_services_for_the_relay(self):
        radios = {i.attrs["value"]: i for i in self.form.tagged("input") if i.attrs.get("name") == "want"}
        self.assertEqual(radios["free"].attrs["data-items"], "")
        self.assertEqual(radios["sponsor"].attrs["data-items"], "")
        self.assertEqual(radios["found"].attrs["data-items"], "M1,M3,M8")
        self.assertEqual(radios["growing"].attrs["data-items"], "M1,M3,M8,M4,M7,M12")

    def test_each_choice_names_the_button_that_sends_it(self):
        radios = {i.attrs["value"]: i for i in self.form.tagged("input") if i.attrs.get("name") == "want"}
        self.assertEqual(radios["free"].attrs["data-go"], "Join free")
        self.assertEqual(radios["found"].attrs["data-go"], "Ask for the Found plan")
        self.assertEqual(radios["sponsor"].attrs["data-go"], "Sponsor a newcomer")
        self.assertEqual(self.doc.by_id("jn-go").text(), "Join free")

    def test_fields_and_messages_exist(self):
        for ident in ("jn-name", "jn-biz", "jn-trade", "jn-town", "jn-phone", "jn-email", "jn-heard", "jn-note",
                      "jn-web", "jn-go", "jn-err", "jn-done", "jn-name-err", "jn-reach-err", "jn-phone-err",
                      "jn-email-err"):
            self.assertIsNotNone(self.doc.by_id(ident), ident)

    def test_every_field_has_a_label(self):
        labelled = {n.attrs.get("for") for n in self.doc.by_id("join").tagged("label")}
        for field in self.form.find_all(lambda n: n.tag in ("input", "select", "textarea")):
            self.assertIn(field.attrs["id"], labelled, field.attrs["id"])

    def test_choices_come_from_the_content(self):
        trade = [o.text() for o in self.doc.by_id("jn-trade").tagged("option")]
        heard = [o.text() for o in self.doc.by_id("jn-heard").tagged("option")]
        self.assertEqual(trade[1:], D.TRADES)
        self.assertEqual(heard[1:], D.HEARD)

    def test_form_explains_itself_when_javascript_is_off(self):
        notes = self.doc.by_id("join").tagged("noscript")
        self.assertEqual(len(notes), 1)
        self.assertIn("JavaScript", notes[0].text())

    def test_form_says_what_sending_it_agrees_to(self):
        self.assertIn("asking us to call, text or email you", self.doc.by_id("jn-consent").text())
        described = self.doc.by_id("jn-go").attrs.get("aria-describedby", "")
        self.assertIn("jn-consent", described.split())

    def test_confirmation_starts_hidden(self):
        self.assertIn("hidden", self.doc.by_id("jn-done").attrs)


class Switches(unittest.TestCase):
    def test_a_draft_page_says_so_and_marks_its_figures(self):
        doc = parse(B.render(draft=True))
        self.assertIsNotNone(doc.by_id("draft-note"))
        self.assertIn("has not opened yet", doc.by_id("draft-note").text())
        self.assertGreaterEqual(len(doc.classed("draft")), 2 * len(D.TIERS) + 1)
        for key, *_ in D.TIERS:
            self.assertTrue(doc.by_id(f"plan-{key}").classed("draft"), key)
            self.assertTrue(doc.by_id(f"split-{key}").classed("draft"), key)

    def test_a_confirmed_page_has_no_draft_marks(self):
        doc = parse(B.render(draft=False))
        self.assertIsNone(doc.by_id("draft-note"))
        self.assertEqual(doc.classed("draft"), [])

    def test_without_a_relay_the_form_is_a_demo_and_says_so(self):
        doc = parse(B.render(relay=""))
        self.assertEqual(doc.by_id("join-form").attrs["data-relay"], "")
        self.assertIn("demo", doc.by_id("join-demo").text().lower())

    def test_with_a_relay_the_form_posts_there_and_drops_the_demo_note(self):
        doc = parse(B.render(relay="https://relay.example"))
        self.assertEqual(doc.by_id("join-form").attrs["data-relay"], "https://relay.example")
        self.assertIsNone(doc.by_id("join-demo"))

    def test_the_published_page_links_the_font(self):
        page = B.render()
        self.assertIn("https://fonts.googleapis.com/css2?family=Bricolage+Grotesque", page)
        self.assertNotIn("data:font/", page)

    def test_headlines_have_a_stand_in_from_the_visitors_own_fonts_until_the_typeface_arrives(self):
        faces = re.findall(r"@font-face\{[^}]*\}", B.render())
        self.assertEqual(len(faces), 1)
        self.assertIn("local(", faces[0])
        self.assertNotIn("url(", faces[0])
        self.assertIn("size-adjust:", faces[0])

    def test_a_preview_page_can_load_the_3d_library_from_a_local_copy(self):
        with tempfile.TemporaryDirectory() as tmp:
            lib = pathlib.Path(tmp) / "three.min.js"
            lib.write_text("/* not the real library */", encoding="utf-8")
            doc = parse(B.render(local_three=str(lib)))
            srcs = [s.attrs["src"] for s in doc.tagged("script") if "src" in s.attrs]
            self.assertEqual(srcs, [lib.resolve().as_uri()])

    def test_a_preview_page_embeds_the_font_instead(self):
        with tempfile.TemporaryDirectory() as tmp:
            font = pathlib.Path(tmp) / "font.woff2"
            font.write_bytes(b"wOF2 not a real font")
            page = B.render(local_font=str(font))
        self.assertIn("@font-face", page)
        self.assertIn(base64.b64encode(b"wOF2 not a real font").decode("ascii"), page)
        self.assertNotIn("fonts.googleapis.com", page)


class ToDisk(unittest.TestCase):
    def test_build_writes_the_page(self):
        with tempfile.TemporaryDirectory() as tmp, contextlib.redirect_stdout(io.StringIO()) as said:
            B.build(tmp)
            self.assertIn("index.html", said.getvalue())
            self.assertEqual((pathlib.Path(tmp) / "index.html").read_text(encoding="utf-8"), B.render())

    def test_the_command_line_builds_the_page(self):
        with tempfile.TemporaryDirectory() as tmp:
            run = subprocess.run([sys.executable, "-I", str(ROOT / "src" / "build.py"), tmp],
                                 capture_output=True, text=True)
            self.assertEqual(run.returncode, 0, run.stderr)
            self.assertIn("index.html", run.stdout)
            self.assertTrue((pathlib.Path(tmp) / "index.html").exists())

    def test_the_command_line_takes_local_copies_for_a_preview(self):
        with tempfile.TemporaryDirectory() as tmp:
            lib = pathlib.Path(tmp) / "three.min.js"
            lib.write_text("/* not the real library */", encoding="utf-8")
            run = subprocess.run([sys.executable, "-I", str(ROOT / "src" / "build.py"), tmp, "--local-three", str(lib)],
                                 capture_output=True, text=True)
            self.assertEqual(run.returncode, 0, run.stderr)
            page = (pathlib.Path(tmp) / "index.html").read_text(encoding="utf-8")
            self.assertIn(lib.resolve().as_uri(), page)
            self.assertNotIn("cdnjs", page)

    def test_github_pages_serves_the_page_as_it_is(self):
        # Without this file GitHub runs Jekyll over the repo, which trips on the docs and publishes nothing.
        self.assertTrue((ROOT / ".nojekyll").exists())

    def test_the_committed_page_is_up_to_date(self):
        self.assertEqual((ROOT / "index.html").read_text(encoding="utf-8"), B.render(),
                         "index.html is stale: run python3 -I src/build.py .")


if __name__ == "__main__":
    unittest.main()
