"""The content in data.py has to obey the rules the page relies on."""
import pathlib
import re
import sys
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "src"))

import data as D  # noqa: E402

PLANNED = ("soon", "dev", "off")
WORDED = ("MARKS", "NETWORK", "SHELVES", "LEVELS", "PROOF", "LEAD_PROOF", "RULES", "STAYS_FREE",
          "FUND_FACTS", "PARTNER_KINDS", "CONSENTS", "WAITLISTS", "TRADES", "SAY")


def wording():
    """Every piece of wording in the content file."""
    out = []

    def take(thing):
        if isinstance(thing, str):
            out.append(thing)
        elif isinstance(thing, dict):
            for value in thing.values():
                take(value)
        elif isinstance(thing, (list, tuple)):
            for value in thing:
                take(value)

    for name in WORDED:
        take(getattr(D, name))
    return out


class Marks(unittest.TestCase):
    def test_there_are_four_states_and_each_has_words_for_the_page(self):
        self.assertEqual(sorted(D.MARKS), ["dev", "now", "off", "soon"])
        for words in D.MARKS.values():
            self.assertTrue(words and words[0].isupper() and not words.endswith("."), words)

    def test_every_listed_item_carries_a_known_mark(self):
        for name in ("NETWORK", "SHELVES", "LEVELS"):
            for row in getattr(D, name):
                self.assertIn(row[-1], PLANNED + ("now",), f"{name}: {row[0]}")
        for title, detail, mark in D.STAYS_FREE:
            self.assertIn(mark, PLANNED + ("",), title)

    def test_only_what_exists_is_marked_as_available(self):
        # What the owner opened on 4 December 2026. The member features are still planned.
        available = {row[0] for name in ("NETWORK", "SHELVES", "LEVELS", "STAYS_FREE") for row in getattr(D, name) if row[-1] == "now"}
        self.assertEqual(available, {"Guides", "Prompts", "Templates and checklists", "Automation guides", "Software setup", "found", "growing", "run",
                                     "A page in the member directory", "Referrals between members", "A statement each month",
                                     "Other owners to work with"})


class Levels(unittest.TestCase):
    def test_the_three_levels_in_order(self):
        self.assertEqual([level[0] for level in D.LEVELS], ["found", "growing", "run"])
        self.assertEqual([level[1] for level in D.LEVELS], ["Found", "Growing", "Run"])

    def test_found_is_free_and_opens_first(self):
        key, name, promise, detail, price, mark = D.LEVELS[0]
        self.assertEqual((price, mark), ("Free", "now"))

    def test_growing_and_run_can_be_requested_and_have_no_fixed_price(self):
        for key, name, promise, detail, price, mark in D.LEVELS[1:]:
            self.assertEqual((price, mark), ("Price on request", "now"), name)

    def test_each_level_has_a_promise_and_says_what_it_is(self):
        for key, name, promise, detail, price, mark in D.LEVELS:
            self.assertTrue(promise.endswith(".") and len(promise) <= 30, name)
            self.assertTrue(detail.endswith(".") and len(detail) > 40, name)


class Network(unittest.TestCase):
    def test_members_get_a_short_list_of_things_and_all_are_open(self):
        self.assertTrue(3 <= len(D.NETWORK) <= 4)
        self.assertEqual({row[2] for row in D.NETWORK}, {"now"})

    def test_the_resource_center_has_six_shelves_and_five_are_open(self):
        self.assertEqual(len(D.SHELVES), 6)
        self.assertEqual([row[2] for row in D.SHELVES], ["now", "now", "now", "now", "now", "soon"])
        titles = [row[0] for row in D.SHELVES]
        self.assertEqual(len(titles), len(set(titles)))

    def test_every_item_is_a_title_and_a_sentence(self):
        for name in ("NETWORK", "SHELVES", "STAYS_FREE", "FUND_FACTS", "RULES"):
            for row in getattr(D, name):
                self.assertTrue(row[0] and not row[0].endswith("."), f"{name}: {row[0]}")
                self.assertTrue(row[1].endswith("."), f"{name}: {row[0]}")


class Counting(unittest.TestCase):
    """Four different things are counted. Each has its own proof, and none stands in for another."""

    def test_four_kinds_of_entry_in_the_order_they_happen(self):
        self.assertEqual([row[0] for row in D.PROOF], ["lead", "job", "paid", "said"])
        self.assertEqual([row[1] for row in D.PROOF],
                         ["Confirmed lead", "Completed job", "Verified payment", "Self-reported revenue"])
        for key, name, meaning in D.PROOF:
            self.assertTrue(meaning.endswith("."), key)

    def test_three_rules_keep_the_count_fair(self):
        self.assertEqual(len(D.RULES), 3)

    def test_a_call_log_is_proof_of_a_lead_and_of_nothing_else(self):
        self.assertIn("call log", D.LEAD_PROOF)
        told = " ".join(f"{title} {detail}" for title, detail in D.RULES)
        self.assertIn("call log", told.lower())
        self.assertIn("nothing more", told)
        for key, name, meaning in D.PROOF:
            if key != "lead":
                self.assertNotIn("call log", meaning.lower(), key)

    def test_the_example_statement_is_for_a_free_member(self):
        self.assertEqual(D.STATEMENT["level"], "found")
        self.assertEqual(D.STATEMENT["paid"], 0)

    def test_every_example_line_is_a_lead_shown_by_something_on_the_list(self):
        self.assertTrue(D.STATEMENT["lines"])
        for what, came_by, lead_proof, done, dollars, kind in D.STATEMENT["lines"]:
            self.assertIn(lead_proof, D.LEAD_PROOF, what)
            self.assertTrue(what and came_by, what)

    def test_dollars_need_a_completed_job_and_say_how_they_are_known(self):
        for what, came_by, lead_proof, done, dollars, kind in D.STATEMENT["lines"]:
            self.assertIsInstance(done, bool, what)
            self.assertIn(kind, ("paid", "said", ""), what)
            if dollars:
                self.assertGreater(dollars, 0, what)
                self.assertTrue(done, f"{what}: dollars on a job that was never completed")
                self.assertIn(kind, ("paid", "said"), f"{what}: dollars with nothing to say how they are known")
            else:
                self.assertEqual(kind, "", what)

    def test_the_example_shows_each_case_once_including_a_call_that_led_to_no_job(self):
        lines = D.STATEMENT["lines"]
        kinds = [line[5] for line in lines]
        self.assertEqual(kinds.count("paid"), 1)
        self.assertEqual(kinds.count("said"), 1)
        calls = [line for line in lines if line[2] == "call log"]
        self.assertEqual(len(calls), 1)
        what, came_by, lead_proof, done, dollars, kind = calls[0]
        self.assertFalse(done, "the call-log line reads as a job")
        self.assertEqual((dollars, kind), (0, ""), "the call-log line carries money")


class Money(unittest.TestCase):
    def test_how_it_stays_free_starts_with_the_promise_and_ends_with_what_goes_back(self):
        self.assertEqual(len(D.STAYS_FREE), 3)
        self.assertEqual(D.STAYS_FREE[0][2], "")
        self.assertEqual(D.STAYS_FREE[-1][2], "off")

    def test_fund_totals_are_whole_and_not_negative(self):
        self.assertIsInstance(D.FUND["in"], int)
        self.assertIsInstance(D.FUND["starts"], int)
        self.assertGreaterEqual(D.FUND["in"], 0)
        self.assertGreaterEqual(D.FUND["starts"], 0)

    def test_the_first_program_gives_services_and_infrastructure_and_no_cash(self):
        title, detail = D.FUND_FACTS[0]
        self.assertIn("not cash", title)
        self.assertIn("first program", detail)
        self.assertIn("services", detail)
        self.assertIn("does not give out cash", detail)

    def test_the_fund_is_described_in_three_facts(self):
        self.assertEqual(len(D.FUND_FACTS), 3)

    def test_no_wording_carries_a_price_a_percentage_or_a_promise_too_far(self):
        for line in wording():
            low = line.lower()
            self.assertNotIn("$", line, line)
            self.assertNotIn("%", line, line)
            self.assertNotIn("percent", low, line)
            self.assertNotIn("guarantee", low, line)
            self.assertNotIn("unlimited", low, line)


class Joining(unittest.TestCase):
    def test_enrollment_posts_to_the_networks_own_relay(self):
        # Turned on by the owner on 4 December 2026. The address is the Network's relay, never the Solutions one.
        self.assertEqual(D.RELAY_URL, "https://ibn-relay.blueoceanlegacies.workers.dev")

    def test_two_separate_consents_for_the_directory_and_for_referrals(self):
        self.assertEqual([key for key, label in D.CONSENTS], ["directory", "referrals"])

    def test_a_waiting_list_only_for_what_cannot_be_requested_yet(self):
        # Growing and Run can be requested since 4 December 2026, so only the fund keeps a waiting list.
        self.assertEqual([key for key, label in D.WAITLISTS], ["fund"])

    def test_every_choice_has_its_own_wording(self):
        labels = [label for key, label in D.CONSENTS + D.WAITLISTS]
        self.assertEqual(len(labels), len(set(labels)))
        for label in labels:
            self.assertTrue(label and not label.endswith("."), label)

    def test_form_choices_exist(self):
        self.assertGreaterEqual(len(D.TRADES), 3)
        self.assertGreaterEqual(len(D.PARTNER_KINDS), 3)


class Sample(unittest.TestCase):
    """Before enrollment exists the form is filled with a made-up member, so nobody is asked to type their own details."""

    def test_the_sample_fills_every_field_of_the_form(self):
        self.assertEqual(sorted(D.SAMPLE), ["business", "email", "name", "phone", "town", "trade"])
        self.assertTrue(D.SAMPLE["name"] and D.SAMPLE["business"])

    def test_the_sample_business_is_one_of_the_made_up_neighbors(self):
        made_up = {f"{m[1]} {m[2]}": m[3] for m in D.MEMBERS}
        self.assertIn(D.SAMPLE["business"], made_up)
        self.assertEqual(D.SAMPLE["trade"], made_up[D.SAMPLE["business"]])
        self.assertIn(D.SAMPLE["trade"], D.TRADES)

    def test_the_sample_phone_can_belong_to_nobody_and_points_at_no_place(self):
        digits = re.sub(r"\D", "", D.SAMPLE["phone"])
        self.assertEqual(len(digits), 10)
        self.assertEqual(digits[:3], "555", "an area code would name a place")
        self.assertEqual(digits[3:8], "55501", "outside the range set aside for made-up numbers")

    def test_the_sample_email_is_at_the_address_reserved_for_examples(self):
        self.assertTrue(D.SAMPLE["email"].endswith("@example.com"))

    def test_the_sample_names_no_place(self):
        self.assertEqual(D.SAMPLE["town"], "")


class Contact(unittest.TestCase):
    def test_contact_details_are_a_phone_and_an_email_and_may_be_empty(self):
        self.assertEqual(sorted(D.CONTACT), ["email", "phone"])

    def test_a_phone_number_if_set_is_a_whole_number(self):
        if D.CONTACT["phone"]:
            self.assertGreaterEqual(len(re.sub(r"\D", "", D.CONTACT["phone"])), 10)

    def test_an_email_if_set_is_an_address(self):
        if D.CONTACT["email"]:
            self.assertRegex(D.CONTACT["email"], r"^[^\s@]+@[^\s@]+\.[^\s@]{2,}$")


class Links(unittest.TestCase):
    def test_site_addresses_are_https_folders(self):
        for url in (D.SOLUTIONS_URL, D.SITE_URL):
            self.assertRegex(url, r"^https://[^ ]+/$")

    def test_relay_is_empty_or_https_without_a_trailing_slash(self):
        self.assertRegex(D.RELAY_URL, r"^(https://[^ ]*[^ /])?$")

    def test_the_date_reads_like_a_date(self):
        self.assertRegex(D.AS_OF, r"^[A-Z][a-z]+ \d{1,2}, 20\d\d$")


class Examples(unittest.TestCase):
    def test_the_neighborhood_has_one_made_up_business_per_trade(self):
        trades = [m[3] for m in D.MEMBERS]
        self.assertGreaterEqual(len(D.MEMBERS), 5)
        self.assertEqual(len(trades), len(set(trades)))
        for trade in trades:
            self.assertIn(trade, D.TRADES)
            self.assertNotEqual(trade, "Something else")

    def test_business_names_are_unique_and_short_enough_for_a_label(self):
        names = [f"{m[1]} {m[2]}" for m in D.MEMBERS]
        self.assertEqual(len(names), len(set(names)))
        for name in names:
            self.assertLessEqual(len(name), 20, name)

    def test_the_first_job_travels_between_two_linked_businesses(self):
        pairs = {frozenset(pair) for pair in D.LINKS}
        self.assertIn(frozenset((D.STORY["from"], D.STORY["to"])), pairs)

    def test_the_scene_wording_names_who_sent_and_who_got(self):
        self.assertEqual(sorted(D.SAY), ["back", "found", "sent"])
        self.assertIn("{from}", D.SAY["sent"])
        self.assertIn("{to}", D.SAY["sent"])
        self.assertIn("{to}", D.SAY["found"])
        self.assertIn("{from}", D.SAY["back"])
        for line in D.SAY.values():
            self.assertTrue(line.endswith("."), line)


if __name__ == "__main__":
    unittest.main()
