"""The content in data.py has to obey the rules the page relies on."""
import pathlib
import sys
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "src"))

import data as D  # noqa: E402

PLANNED = ("soon", "dev", "off")
WORDED = ("MARKS", "NETWORK", "SHELVES", "LEVELS", "COUNT_STEPS", "RULES", "KNOW", "STAYS_FREE",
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
                self.assertIn(row[-1], PLANNED, f"{name}: {row[0]}")
        for title, detail, mark in D.STAYS_FREE:
            self.assertIn(mark, PLANNED + ("",), title)

    def test_nothing_the_network_plans_is_marked_as_available(self):
        for name in ("NETWORK", "SHELVES", "LEVELS", "STAYS_FREE"):
            for row in getattr(D, name):
                self.assertNotEqual(row[-1], "now", f"{name}: {row[0]}")


class Levels(unittest.TestCase):
    def test_the_three_levels_in_order(self):
        self.assertEqual([level[0] for level in D.LEVELS], ["found", "growing", "run"])
        self.assertEqual([level[1] for level in D.LEVELS], ["Found", "Growing", "Run"])

    def test_found_is_free_and_opens_first(self):
        key, name, promise, detail, price, mark = D.LEVELS[0]
        self.assertEqual((price, mark), ("Free", "soon"))

    def test_growing_and_run_are_in_development_with_no_price(self):
        for key, name, promise, detail, price, mark in D.LEVELS[1:]:
            self.assertEqual((price, mark), ("No price yet", "dev"), name)

    def test_each_level_has_a_promise_and_says_what_it_is(self):
        for key, name, promise, detail, price, mark in D.LEVELS:
            self.assertTrue(promise.endswith(".") and len(promise) <= 30, name)
            self.assertTrue(detail.endswith(".") and len(detail) > 40, name)


class Network(unittest.TestCase):
    def test_members_get_a_short_list_of_things_and_none_is_open(self):
        self.assertTrue(3 <= len(D.NETWORK) <= 4)
        self.assertEqual({row[2] for row in D.NETWORK}, {"soon"})

    def test_the_resource_center_has_six_shelves_and_none_is_open(self):
        self.assertEqual(len(D.SHELVES), 6)
        self.assertEqual({row[2] for row in D.SHELVES}, {"soon"})
        titles = [row[0] for row in D.SHELVES]
        self.assertEqual(len(titles), len(set(titles)))

    def test_every_item_is_a_title_and_a_sentence(self):
        for name in ("NETWORK", "SHELVES", "STAYS_FREE", "FUND_FACTS", "COUNT_STEPS", "RULES"):
            for row in getattr(D, name):
                self.assertTrue(row[0] and not row[0].endswith("."), f"{name}: {row[0]}")
                self.assertTrue(row[1].endswith("."), f"{name}: {row[0]}")


class Counting(unittest.TestCase):
    def test_count_has_three_steps_and_three_rules(self):
        self.assertEqual(len(D.COUNT_STEPS), 3)
        self.assertEqual(len(D.RULES), 3)

    def test_the_example_statement_is_for_a_free_member(self):
        self.assertEqual(D.STATEMENT["level"], "found")
        self.assertEqual(D.STATEMENT["paid"], 0)

    def test_every_example_job_was_paid_and_says_how_we_know(self):
        self.assertTrue(D.STATEMENT["jobs"])
        for came_by, job, paid, proof in D.STATEMENT["jobs"]:
            self.assertGreater(paid, 0, job)
            self.assertIn(proof, D.KNOW, job)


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
    def test_enrollment_stays_off_until_the_partners_approve_where_requests_go(self):
        # Remove this test in the change that turns enrollment on. Nothing else should set RELAY_URL.
        self.assertEqual(D.RELAY_URL, "")

    def test_two_separate_consents_for_the_directory_and_for_referrals(self):
        self.assertEqual([key for key, label in D.CONSENTS], ["directory", "referrals"])

    def test_a_waiting_list_for_each_level_in_development_and_for_the_fund(self):
        developing = [level[0] for level in D.LEVELS if level[5] == "dev"]
        self.assertEqual([key for key, label in D.WAITLISTS], developing + ["fund"])

    def test_every_choice_has_its_own_wording(self):
        labels = [label for key, label in D.CONSENTS + D.WAITLISTS]
        self.assertEqual(len(labels), len(set(labels)))
        for label in labels:
            self.assertTrue(label and not label.endswith("."), label)

    def test_form_choices_exist(self):
        self.assertGreaterEqual(len(D.TRADES), 3)
        self.assertGreaterEqual(len(D.PARTNER_KINDS), 3)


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
