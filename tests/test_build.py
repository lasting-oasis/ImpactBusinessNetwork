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
from unittest import mock

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "tests"))

import build as B  # noqa: E402
import data as D  # noqa: E402
from dom import parse  # noqa: E402

SECTIONS = ["top", "network", "learn", "levels", "count", "free", "fund", "partners", "join"]
OPEN = "https://relay.example"


def typo(s):
    return s.replace("'", "’")


def money(n):
    return "$" + format(n, ",")


def marks(node, key=None):
    found = node.find_all(lambda n: "data-mark" in n.attrs)
    return [m for m in found if key is None or m.attrs["data-mark"] == key]


def seen(doc):
    """Everything a visitor can read, top to bottom."""
    return " ".join(doc.tagged(part)[0].text() for part in ("header", "main", "footer")) + " " + doc.by_id("notice").text()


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

    def test_the_sections_follow_the_order_the_partners_set(self):
        # mission, the free network, education, the levels, counting, staying free, newcomers, professionals, joining
        self.assertEqual([n.attrs["id"] for n in self.doc.tagged("section")], SECTIONS)

    def test_every_section_but_the_hero_opens_with_a_second_level_heading(self):
        for sid in SECTIONS[1:]:
            self.assertEqual(len(self.doc.by_id(sid).tagged("h2")), 1, sid)

    def test_the_menu_reaches_every_section(self):
        linked = {a.attrs.get("href") for a in self.doc.by_id("menu").tagged("a")}
        self.assertLessEqual({"#" + sid for sid in SECTIONS[1:]}, linked)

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

    def test_copy_keeps_the_house_rules(self):
        text = seen(self.doc)
        self.assertNotIn("→", text)
        self.assertEqual(re.findall(r"\b[A-Z]{3,}\b", text), [])

    def test_the_network_never_offers_a_loan_or_cash(self):
        # Lenders are named once, as one kind of outside professional. Nothing else may sound like lending.
        text = seen(self.doc).lower()
        for kind in D.PARTNER_KINDS:
            text = text.replace(kind.lower(), "")
        self.assertEqual(re.findall(r"\b(loans?|lend\w*|cash advance|financing)\b", text), [])

    def test_no_promise_goes_too_far(self):
        text = seen(self.doc).lower()
        for word in ("guarantee", "unlimited"):
            self.assertNotIn(word, text)

    def test_the_only_dollar_amounts_are_the_example_statement_and_the_fund_total(self):
        lines = D.STATEMENT["lines"]
        allowed = [money(line[4]) for line in lines if line[4]]
        allowed += [money(sum(line[4] for line in lines if line[5] == kind)) for kind in ("paid", "said")]
        allowed += [money(D.STATEMENT["paid"]), money(D.FUND["in"])]
        self.assertEqual(sorted(re.findall(r"\$[\d,]+", seen(self.doc))), sorted(allowed))
        elsewhere = " ".join(self.doc.by_id(sid).text() for sid in SECTIONS if sid not in ("count", "fund"))
        self.assertNotIn("$", elsewhere)

    def test_no_placeholder_is_shown_to_visitors(self):
        text = seen(self.doc)
        self.assertNotIn("to be added", text)
        self.assertEqual(re.findall(r"\[[^\]]*\]", text), [])

    def test_no_percentage_appears_anywhere(self):
        text = seen(self.doc).lower()
        self.assertNotIn("%", text)
        self.assertNotIn("percent", text)

    def test_apostrophes_are_typographic_and_ampersands_escaped(self):
        self.assertIn("Dre’s Heat &amp; Air", self.page)
        self.assertNotIn("'", self.doc.by_id("main").text())


class Status(unittest.TestCase):
    """A visitor can always tell what exists today from what is planned."""

    @classmethod
    def setUpClass(cls):
        cls.doc = parse(B.render())

    def test_a_notice_says_the_network_has_not_opened_and_names_what_is_available_today(self):
        with mock.patch.object(D, "RELAY_URL", ""):
            notice = parse(B.render()).by_id("notice")
        self.assertIn("has not opened", notice.text())
        self.assertIn("Available today", notice.text())
        self.assertEqual([a.attrs.get("href") for a in notice.tagged("a")], [D.SOLUTIONS_URL])

    def test_the_notice_names_every_mark_a_visitor_will_meet(self):
        text = self.doc.by_id("notice").text()
        for key in ("soon", "dev", "off"):
            self.assertIn(D.MARKS[key], text)

    def test_marks_say_what_the_content_file_says(self):
        for mark in marks(self.doc):
            key = mark.attrs["data-mark"]
            self.assertEqual(mark.text(), "Preview" if key == "preview" else D.MARKS[key])

    def test_every_planned_item_carries_its_mark(self):
        for sid, rows in (("network", D.NETWORK), ("learn", D.SHELVES), ("free", D.STAYS_FREE)):
            items = self.doc.by_id(sid).tagged("li")
            for row in rows:
                title, mark = typo(row[0]), row[-1]
                item = [li for li in items if li.text().startswith(title)]
                self.assertEqual(len(item), 1, title)
                self.assertEqual([m.attrs["data-mark"] for m in marks(item[0])], [mark] if mark else [], title)

    def test_every_level_carries_its_mark(self):
        for key, name, promise, detail, price, mark in D.LEVELS:
            self.assertEqual([m.attrs["data-mark"] for m in marks(self.doc.by_id(f"level-{key}"))], [mark], name)

    def test_counting_partner_listings_and_the_fund_are_marked_as_planned(self):
        self.assertTrue(marks(self.doc.by_id("count"), "soon"))
        self.assertTrue(marks(self.doc.by_id("partner-list"), "soon"))
        self.assertTrue(marks(self.doc.by_id("fund-head"), "off"))
        self.assertTrue(marks(self.doc.by_id("sponsor"), "off"))

    def test_what_is_marked_available_is_the_sister_site_the_shelves_the_levels_and_the_member_features(self):
        available = marks(self.doc, "now")
        self.assertEqual(len(available), 14)
        box = self.doc.by_id("solutions-box")
        self.assertTrue(any(m in box.find_all(lambda n: True) for m in available))
        self.assertIn(D.SOLUTIONS_URL, [a.attrs.get("href") for a in box.tagged("a")])

    def test_a_solid_mark_is_kept_for_what_exists(self):
        for mark in marks(self.doc):
            self.assertEqual("now" in mark.attrs["class"].split(), mark.attrs["data-mark"] == "now")


class Hero(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.doc = parse(B.render())
        cls.names = {m[0]: typo(f"{m[1]} {m[2]}") for m in D.MEMBERS}

    def test_headline_says_what_this_is(self):
        self.assertEqual(self.doc.tagged("h1")[0].text(), "A free network to start, run and grow a business.")
        self.assertEqual(len(self.doc.tagged("h1")[0].tagged("span")), 4)

    def test_the_mission_is_stated_under_the_headline(self):
        self.assertIn("make it easier for anyone to start, operate and grow a business", self.doc.by_id("hero-copy").text())

    def test_hero_leads_to_joining_and_to_the_network(self):
        hrefs = [a.attrs.get("href") for a in self.doc.by_id("hero-copy").tagged("a")]
        self.assertEqual(hrefs, ["#join", "#network"])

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


class TheNetwork(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.net = parse(B.render()).by_id("network")

    def test_it_keeps_the_line_the_network_was_founded_on(self):
        self.assertEqual(self.net.tagged("h2")[0].text(), "Send a neighbor work. See what comes back.")

    def test_what_members_get_comes_from_the_content(self):
        text = self.net.text()
        for title, detail, mark in D.NETWORK:
            self.assertIn(typo(title), text)
            self.assertIn(typo(detail), text)

    def test_it_says_membership_is_free_and_referrals_are_real(self):
        text = self.net.text()
        self.assertIn("free", text)
        self.assertIn("swap links", text)
        self.assertIn("trade reviews", text)

    def test_referrals_start_with_permission_and_offer_both_sister_sites(self):
        self.assertIn("Ask your customer before sharing contact details", self.net.text())
        hrefs = [link.attrs.get("href") for link in self.net.tagged("a")]
        self.assertIn("https://lasting-oasis.github.io/Impact-Business-Research/library/index.html#referral-note", hrefs)
        self.assertIn(D.SOLUTIONS_URL + "#s30", hrefs)
        self.assertIn("detailed counting rules below are still planned", self.net.text())

    def test_it_names_no_place_and_links_the_directory_and_listing(self):
        text = self.net.text()
        self.assertIn("members anywhere", text)
        hrefs = [a.attrs.get("href") for a in self.net.tagged("a")]
        self.assertIn("directory.html", hrefs)
        self.assertIn("account.html", hrefs)


class Learn(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.learn = parse(B.render()).by_id("learn")

    def test_the_resource_center_shows_its_shelves_before_anything_is_on_them(self):
        shelves = self.learn.classed("shelf")
        self.assertEqual([s.tagged("h3")[0].text() for s in shelves], [typo(row[0]) for row in D.SHELVES])
        for shelf, (title, detail, mark) in zip(shelves, D.SHELVES):
            self.assertIn(typo(detail), shelf.text())

    def test_it_says_the_guides_are_drafts_and_not_professional_advice(self):
        text = self.learn.text()
        self.assertIn("drafts", text)
        self.assertIn("not legal, tax or financial advice", text)
        self.assertIn("academy/", [a.attrs.get("href") for a in self.learn.tagged("a")])

    def test_it_is_free_and_not_tied_to_one_place(self):
        text = self.learn.text()
        self.assertIn("free", text.lower())
        self.assertIn("anywhere", text)

    def test_it_says_other_companies_tools_may_cost_money(self):
        self.assertIn("has its own cost", self.learn.text())


class Levels(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.doc = parse(B.render())
        cls.levels = cls.doc.by_id("levels")

    def test_three_cards_in_order(self):
        self.assertEqual([c.attrs["id"] for c in self.levels.classed("tier")], [f"level-{l[0]}" for l in D.LEVELS])

    def test_each_card_shows_its_name_promise_and_what_it_is(self):
        for key, name, promise, detail, price, mark in D.LEVELS:
            card = self.doc.by_id(f"level-{key}")
            self.assertEqual(card.tagged("h3")[0].text(), name)
            for words in (promise, detail, price):
                self.assertIn(typo(words), card.text(), name)

    def test_nothing_can_be_bought_only_requested_with_consent(self):
        form = self.doc.by_id("request-form")
        self.assertEqual([b.text() for b in self.levels.tagged("button")], ["Send the request"])
        self.assertEqual(form.attrs["data-relay"], D.RELAY_URL)
        self.assertIsNotNone(self.doc.by_id("rq-ok"), "an explicit consent box")
        self.assertNotRegex(self.levels.text(), r"\$\s?\d")

    def test_it_says_everyone_is_a_member_first_and_can_stay_free(self):
        text = self.levels.text()
        self.assertIn("a network member first", text)
        self.assertIn("You never need a paid level", text)

    def test_it_says_the_paid_levels_are_quoted_and_promise_nothing_beyond_the_quote(self):
        text = self.levels.text()
        self.assertIn("quote for your business", text)
        self.assertIn("No promises beyond the quote", text)


class Counting(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.doc = parse(B.render())
        cls.count = cls.doc.by_id("count")
        cls.slip = cls.doc.by_id("statement")
        cls.lines = D.STATEMENT["lines"]

    def test_the_four_kinds_of_entry_come_from_the_content_in_order(self):
        kinds = [c for c in self.doc.by_id("proof-kinds").children if not isinstance(c, str)]
        self.assertEqual([k.attrs["data-kind"] for k in kinds], [row[0] for row in D.PROOF])
        for node, (key, name, meaning) in zip(kinds, D.PROOF):
            self.assertEqual(node.tagged("h3")[0].text(), name)
            self.assertEqual(node.tagged("p")[0].text(), typo(meaning))

    def test_the_kinds_are_a_plain_list_because_the_fourth_is_not_a_fourth_step(self):
        self.assertEqual(self.doc.by_id("proof-kinds").tag, "ul")
        self.assertEqual(self.count.tagged("ol"), [])

    def test_every_kind_has_a_picture_that_exists(self):
        symbols = {n.attrs["id"] for n in self.doc.tagged("symbol")}
        for kind in self.doc.by_id("proof-kinds").tagged("li"):
            used = [u.attrs["href"].lstrip("#") for u in kind.tagged("use")]
            self.assertEqual(len(used), 1)
            self.assertIn(used[0], symbols)

    def test_it_says_a_call_log_alone_is_a_lead_and_nothing_more(self):
        text = self.count.text()
        for title, detail in D.RULES:
            self.assertIn(typo(title), text)
            self.assertIn(typo(detail), text)
        self.assertIn("A call log shows that someone called", text)
        self.assertIn("nothing more", text)

    def test_it_says_the_four_are_counted_apart(self):
        self.assertIn("never added together", self.count.tagged("p")[0].text())
        self.assertIn("never added together", self.slip.text())

    def test_statement_is_labeled_as_an_example_and_an_illustration(self):
        text = self.slip.text()
        self.assertIn("Example", text)
        self.assertIn("illustration", text.lower())
        self.assertIn("not a promise of results", text)

    def test_statement_is_for_a_free_member(self):
        self.assertIn("Found", self.slip.text())
        self.assertEqual(self.doc.by_id("st-fee").text(), "$0")

    def test_every_line_says_how_the_customer_came_and_what_shows_it(self):
        rows = self.slip.find_all(lambda n: "data-kind" in n.attrs)
        self.assertEqual(len(rows), len(self.lines))
        for row, (what, came_by, lead_proof, done, dollars, kind) in zip(rows, self.lines):
            self.assertIn(typo(what), row.text())
            self.assertIn(typo(came_by), row.text())
            if lead_proof == "call log":
                self.assertIn("call log", row.text())

    def test_every_line_is_labeled_by_how_far_it_got(self):
        label = {"paid": "Verified payment", "said": "Self-reported", "": "Lead only"}
        rows = self.slip.find_all(lambda n: "data-kind" in n.attrs)
        for row, (what, came_by, lead_proof, done, dollars, kind) in zip(rows, self.lines):
            self.assertEqual(row.attrs["data-kind"], kind or "lead")
            self.assertEqual(row.classed("how")[0].text(), label[kind])

    def test_a_line_shows_dollars_only_when_the_job_was_done(self):
        rows = self.slip.find_all(lambda n: "data-kind" in n.attrs)
        for row, (what, came_by, lead_proof, done, dollars, kind) in zip(rows, self.lines):
            if dollars:
                self.assertEqual(row.classed("pr")[0].text(), money(dollars))
            else:
                self.assertNotIn("$", row.text())
                self.assertIn("No job yet", row.text())

    def test_each_total_stands_on_its_own(self):
        self.assertEqual(self.doc.by_id("st-leads").text(), str(len(self.lines)))
        self.assertEqual(self.doc.by_id("st-jobs").text(), str(sum(1 for line in self.lines if line[3])))
        self.assertEqual(self.doc.by_id("st-verified").text(), money(sum(l[4] for l in self.lines if l[5] == "paid")))
        self.assertEqual(self.doc.by_id("st-said").text(), money(sum(l[4] for l in self.lines if l[5] == "said")))

    def test_verified_and_self_reported_money_is_never_added_together(self):
        both = money(sum(line[4] for line in self.lines))
        self.assertNotIn(both, self.doc.by_id("count").text())
        self.assertIsNone(self.doc.by_id("st-in"))


class StayingFree(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.free = parse(B.render()).by_id("free")

    def test_the_three_facts_come_from_the_content(self):
        text = self.free.text()
        for title, detail, mark in D.STAYS_FREE:
            self.assertIn(typo(title), text)
            self.assertIn(typo(detail), text)

    def test_it_shows_no_figure_at_all(self):
        self.assertEqual(re.findall(r"\d", self.free.text()), [])


class Fund(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.doc = parse(B.render())
        cls.fund = cls.doc.by_id("fund")

    def test_totals_are_published_with_their_date(self):
        self.assertEqual(self.doc.by_id("fund-in").text(), money(D.FUND["in"]))
        self.assertEqual(self.doc.by_id("fund-starts").text(), str(D.FUND["starts"]))
        self.assertIn(D.AS_OF, self.fund.text())

    def test_it_says_the_fund_is_not_active_and_takes_no_money(self):
        text = self.fund.text()
        self.assertIn("not active", text)
        self.assertIn("takes no money", text)

    def test_the_facts_come_from_the_content(self):
        text = self.fund.text()
        for title, detail in D.FUND_FACTS:
            self.assertIn(typo(title), text)
            self.assertIn(typo(detail), text)

    def test_the_first_program_gives_services_and_tools_and_no_cash(self):
        text = self.fund.text()
        self.assertIn("The first program provides services", text)
        self.assertIn("It does not give out cash", text)
        self.assertNotIn("rather", text)

    def test_sponsoring_is_described_but_cannot_be_started(self):
        sponsor = self.doc.by_id("sponsor")
        self.assertIn("pays for the services", sponsor.text())
        self.assertIn("no money is taken today", sponsor.text())
        self.assertEqual(self.fund.tagged("button"), [])
        self.assertEqual(self.fund.classed("btn"), [])


class Professionals(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.doc = parse(B.render())

    def test_the_kinds_of_professional_come_from_the_content(self):
        kinds = [li.text() for li in self.doc.by_id("partner-kinds").tagged("li")]
        self.assertEqual(kinds, D.PARTNER_KINDS)

    def test_it_says_no_partner_is_listed_yet_and_software_does_not_replace_them(self):
        text = self.doc.by_id("partner-list").text()
        self.assertIn("No partners are listed yet", text)
        self.assertIn("not try to replace them with software", text)

    def test_the_sister_site_is_offered_for_work_done_by_a_person(self):
        box = self.doc.by_id("solutions-box")
        self.assertEqual(box.tagged("h3")[0].text(), "Impact Business Solutions")
        self.assertEqual([a.attrs.get("href") for a in box.classed("btn")], [D.SOLUTIONS_URL])


class Join(unittest.TestCase):
    """The page as it is built with no relay address: enrollment is not open, so the form is a preview. (The owner
    opened enrollment on 4 December 2026; this state stays tested because it is what the page falls back to.)"""

    @classmethod
    def setUpClass(cls):
        with mock.patch.object(D, "RELAY_URL", ""):
            cls.doc = parse(B.render())
        cls.join = cls.doc.by_id("join")
        cls.form = cls.doc.by_id("join-form")

    def test_the_section_is_marked_as_a_preview(self):
        self.assertEqual(self.join.tagged("h2")[0].text(), "Joining the network")
        self.assertEqual(len(marks(self.doc.by_id("join-head"), "preview")), 1)

    def test_it_says_enrollment_is_not_open_and_nothing_is_sent_or_saved(self):
        text = self.doc.by_id("join-preview").text()
        self.assertIn("Enrollment is not open", text)
        self.assertIn("Nothing is sent or saved", text)
        self.assertIn("does not make you a member", text)

    def test_it_says_the_details_are_made_up_and_cannot_be_typed_over(self):
        for ident in ("join-preview", "jn-sample"):
            text = self.doc.by_id(ident).text()
            self.assertIn("made up", text, ident)
        self.assertIn("cannot type", self.doc.by_id("join-preview").text())
        self.assertEqual(self.form.classed("jn-h")[0].text(), "A made-up member")
        self.assertIn("jn-sample", self.doc.by_id("jn-name").attrs.get("aria-describedby", ""))

    def test_every_field_about_the_person_holds_the_sample_and_cannot_be_edited(self):
        for ident, key in (("jn-name", "name"), ("jn-biz", "business"), ("jn-town", "town"),
                           ("jn-phone", "phone"), ("jn-email", "email")):
            field = self.doc.by_id(ident)
            self.assertIn("readonly", field.attrs, ident)
            self.assertEqual(field.attrs.get("value"), typo(D.SAMPLE[key]), ident)

    def test_the_trade_is_set_to_the_samples_and_cannot_be_changed(self):
        trade = self.doc.by_id("jn-trade")
        self.assertIn("disabled", trade.attrs)
        chosen = [o.text() for o in trade.tagged("option") if "selected" in o.attrs]
        self.assertEqual(chosen, [D.SAMPLE["trade"]])

    def test_the_choices_can_still_be_tried_because_they_hold_nothing_personal(self):
        for box in self.form.find_all(lambda n: n.attrs.get("type") == "checkbox"):
            self.assertNotIn("disabled", box.attrs)
            self.assertNotIn("readonly", box.attrs)

    def test_the_button_does_not_say_join(self):
        self.assertEqual(self.doc.by_id("jn-go").text(), "Try the preview")

    def test_it_asks_only_for_what_joining_needs(self):
        asked = [n.attrs["id"] for n in self.form.find_all(lambda n: n.tag in ("input", "select", "textarea"))]
        boxes = [f"ok-{key}" for key, label in D.CONSENTS] + [f"wait-{key}" for key, label in D.WAITLISTS]
        self.assertEqual(asked, ["jn-name", "jn-biz", "jn-trade", "jn-town", "jn-phone", "jn-email"] + boxes + ["jn-web"])

    def test_every_field_has_a_label(self):
        labelled = {l.attrs.get("for") for l in self.form.tagged("label")}
        for field in self.form.find_all(lambda n: n.tag in ("input", "select", "textarea")):
            self.assertIn(field.attrs["id"], labelled)

    def test_each_consent_is_its_own_box_and_none_starts_ticked(self):
        for prefix, rows in (("ok", D.CONSENTS), ("wait", D.WAITLISTS)):
            for key, label in rows:
                box = self.doc.by_id(f"{prefix}-{key}")
                self.assertEqual(box.attrs.get("type"), "checkbox", key)
                self.assertNotIn("checked", box.attrs, key)
                self.assertNotIn("required", box.attrs, key)
                wording = [l.text() for l in self.form.tagged("label") if l.attrs.get("for") == f"{prefix}-{key}"]
                self.assertEqual(wording, [typo(label)])

    def test_consents_and_waiting_lists_are_separate_groups(self):
        groups = self.form.tagged("fieldset")
        self.assertEqual([g.attrs["id"] for g in groups], ["jn-consents", "jn-waits"])
        self.assertIn("none is needed to join", groups[0].text())
        self.assertIn("optional", groups[1].text().lower())

    def test_trades_come_from_the_content(self):
        options = [o.text() for o in self.doc.by_id("jn-trade").tagged("option")][1:]
        self.assertEqual(options, D.TRADES)

    def test_form_explains_itself_when_javascript_is_off(self):
        self.assertIn("JavaScript", self.join.tagged("noscript")[0].text())

    def test_form_says_what_the_details_are_used_for(self):
        text = self.doc.by_id("jn-consent").text()
        self.assertIn("only", text)
        self.assertIn("contact you about joining", text)
        self.assertEqual(self.doc.by_id("jn-go").attrs.get("aria-describedby"), "jn-consent")

    def test_confirmation_starts_hidden_and_can_list_the_choices(self):
        self.assertIn("hidden", self.doc.by_id("jn-done").attrs)
        self.assertIsNotNone(self.doc.by_id("jn-f-choices"))


class Switches(unittest.TestCase):
    def test_until_enrollment_exists_nothing_on_the_page_says_join_free(self):
        doc = parse(B.render(relay=""))
        self.assertEqual(doc.by_id("join-form").attrs["data-relay"], "")
        self.assertNotIn("Join free", seen(doc))
        self.assertEqual(doc.by_id("head-join").text(), "How to join")
        self.assertEqual(doc.by_id("hero-copy").tagged("a")[0].text(), "See how joining will work")

    def test_with_enrollment_open_the_page_drops_every_preview_wording_at_once(self):
        doc = parse(B.render(relay=OPEN))
        self.assertEqual(doc.by_id("join-form").attrs["data-relay"], OPEN)
        self.assertNotIn("preview", seen(doc).lower())
        self.assertIsNone(doc.by_id("join-preview"))
        self.assertEqual(marks(doc, "preview"), [])
        self.assertEqual(doc.by_id("join").tagged("h2")[0].text(), "Join the network")
        for ident in ("head-join", "jn-go"):
            self.assertEqual(doc.by_id(ident).text(), "Join free")
        self.assertEqual(doc.by_id("hero-copy").tagged("a")[0].text(), "Join free")

    def test_with_enrollment_open_the_form_is_empty_and_can_be_typed_in(self):
        doc = parse(B.render(relay=OPEN))
        for ident in ("jn-name", "jn-biz", "jn-town", "jn-phone", "jn-email"):
            field = doc.by_id(ident)
            self.assertNotIn("readonly", field.attrs, ident)
            self.assertNotIn("value", field.attrs, ident)
        trade = doc.by_id("jn-trade")
        self.assertNotIn("disabled", trade.attrs)
        self.assertEqual([o for o in trade.tagged("option") if "selected" in o.attrs], [])
        self.assertIsNone(doc.by_id("jn-sample"))
        self.assertEqual(doc.by_id("join-form").classed("jn-h")[0].text(), "About you")
        join = doc.by_id("join").text().lower()
        for word in ("made up", "sample", D.SAMPLE["name"].lower(), D.SAMPLE["email"]):
            self.assertNotIn(word, join)

    def test_with_enrollment_open_the_notice_says_so_and_still_separates_the_plans(self):
        notice = parse(B.render(relay=OPEN)).by_id("notice").text()
        self.assertIn("Enrollment is open", notice)
        self.assertNotIn("has not opened", notice)
        for key in ("soon", "dev", "off"):
            self.assertIn(D.MARKS[key], notice)

    def test_opening_enrollment_changes_nothing_that_is_still_planned(self):
        before, after = parse(B.render(relay="")), parse(B.render(relay=OPEN))
        planned = lambda doc: [(m.attrs["data-mark"], m.text()) for m in marks(doc) if m.attrs["data-mark"] != "preview"]
        self.assertEqual(planned(before), planned(after))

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


class AsPublished(unittest.TestCase):
    """The page as built today, with enrollment opened by the owner on 4 December 2026."""

    def test_the_form_posts_to_the_networks_relay_and_says_join_free(self):
        doc = parse(B.render())
        self.assertEqual(doc.by_id("join-form").attrs["data-relay"], "https://ibn-relay.blueoceanlegacies.workers.dev")
        self.assertEqual(doc.by_id("jn-go").text(), "Join free")
        self.assertIn("Enrollment is open", doc.by_id("notice").text())


class Contact(unittest.TestCase):
    """Contact details show only when official ones exist. Until then the footer has no contact block at all."""

    def footer(self, **details):
        with mock.patch.dict(D.CONTACT, {"phone": "", "email": "", **details}):
            return parse(B.render()).tagged("footer")[0]

    def test_with_nothing_set_the_footer_has_no_contact_block(self):
        foot = self.footer()
        self.assertEqual([h.text() for h in foot.tagged("h2")], ["Impact Business Network", "On this page", "The Impact family"])
        self.assertEqual(foot.tagged("dl"), [])
        self.assertNotIn("Contact", foot.text())
        self.assertNotIn("has-contact", foot.tagged("div")[0].attrs.get("class", ""))

    def test_the_page_is_built_today_with_the_approved_email_only(self):
        # The owner approved the Network's Gmail as its official contact on 4 December 2026. No phone yet.
        self.assertEqual(D.CONTACT, {"phone": "", "email": "impactbusinessnetwork07@gmail.com"})
        self.assertIn("impactbusinessnetwork07@gmail.com", parse(B.render()).tagged("footer")[0].text())

    def test_a_phone_and_an_email_are_shown_as_text_and_as_links(self):
        foot = self.footer(phone="(555) 555-0199", email="hello@example.com")
        self.assertEqual([h.text() for h in foot.tagged("h2")][-1], "Contact")
        self.assertIn("has-contact", foot.tagged("div")[0].attrs["class"])
        links = {a.text(): a.attrs["href"] for a in foot.tagged("dl")[0].tagged("a")}
        self.assertEqual(links, {"(555) 555-0199": "tel:+15555550199", "hello@example.com": "mailto:hello@example.com"})

    def test_only_what_is_set_is_shown(self):
        foot = self.footer(email="hello@example.com")
        self.assertEqual([d.text() for d in foot.tagged("dt")], ["Email"])


class ToDisk(unittest.TestCase):
    def test_build_writes_the_page_and_says_which_state_the_form_is_in(self):
        with tempfile.TemporaryDirectory() as tmp, contextlib.redirect_stdout(io.StringIO()) as said:
            B.build(tmp)
            self.assertIn("index.html", said.getvalue())
            self.assertIn("enrollment open", said.getvalue())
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
        # Without this file GitHub runs Jekyll over the repo, which trips on doubled braces and publishes nothing.
        self.assertTrue((ROOT / ".nojekyll").exists())


class Repository(unittest.TestCase):
    """This repository is public. Internal documents and unapproved figures are kept somewhere private."""

    PUBLIC_WORDS = ("README.md", "CLAUDE.md")
    PUBLIC_SOURCE = ("src/data.py", "src/build.py", "src/shell.html")

    def test_it_neither_carries_nor_points_at_the_private_documents(self):
        for name in self.PUBLIC_WORDS + self.PUBLIC_SOURCE:
            text = (ROOT / name).read_text(encoding="utf-8")
            for phrase in ("docs/superpowers", "still need validation", "design document"):
                self.assertNotIn(phrase, text, f"{name} mentions {phrase!r}")

    def test_its_own_documents_quote_no_price_and_no_percentage(self):
        for name in self.PUBLIC_WORDS:
            text = (ROOT / name).read_text(encoding="utf-8")
            self.assertEqual(re.findall(r"\$\s?\d[\d,.]*|\d+(?:\.\d+)?\s?%", text), [], name)

    def test_a_working_copy_of_the_internal_documents_cannot_be_committed_by_accident(self):
        ignored = (ROOT / ".gitignore").read_text(encoding="utf-8").split()
        self.assertIn("/docs/", ignored)

    def test_the_publishing_rule_is_written_where_people_and_agents_will_read_it(self):
        for name in self.PUBLIC_WORDS:
            text = " ".join((ROOT / name).read_text(encoding="utf-8").split())
            self.assertIn("Passing automated tests does not constitute approval", text, name)
            self.assertIn("explicitly approved for publication", text, name)

    def test_the_committed_page_is_up_to_date(self):
        self.assertEqual((ROOT / "index.html").read_text(encoding="utf-8"), B.render(),
                         "index.html is stale: run python3 -I src/build.py .")


if __name__ == "__main__":
    unittest.main()
