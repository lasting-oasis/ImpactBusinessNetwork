"""The content in data.py has to obey the rules the page relies on."""
import pathlib
import re
import sys
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "src"))

import data as D  # noqa: E402
from calc import separately, tier_services  # noqa: E402


class Catalog(unittest.TestCase):
    def test_monthly_holds_services_1_to_12(self):
        self.assertEqual([m[0] for m in D.MONTHLY], list(range(1, 13)))

    def test_every_monthly_service_has_a_rising_starter_range(self):
        for sid, name, low, high, gets in D.MONTHLY:
            self.assertTrue(0 < low < high, name)
            self.assertTrue(name and gets.endswith("."), name)


class Tiers(unittest.TestCase):
    def test_tiers_only_include_services_from_the_catalog(self):
        known = {m[0] for m in D.MONTHLY}
        for key, name, price, adds, pitch in D.TIERS:
            self.assertTrue(adds, name)
            self.assertLessEqual(set(adds), known, name)

    def test_no_service_is_added_by_two_tiers(self):
        added = [sid for tier in D.TIERS for sid in tier[3]]
        self.assertEqual(len(added), len(set(added)))

    def test_tier_keys_are_unique_and_safe_for_ids(self):
        keys = [t[0] for t in D.TIERS]
        self.assertEqual(len(keys), len(set(keys)))
        for key in keys:
            self.assertRegex(key, r"^[a-z]+$")
            self.assertNotIn(key, ("free", "sponsor"))

    def test_prices_rise_tier_by_tier(self):
        prices = [t[2] for t in D.TIERS]
        self.assertEqual(prices, sorted(set(prices)))

    def test_each_plan_costs_less_than_its_services_bought_one_by_one(self):
        for key, name, price, adds, pitch in D.TIERS:
            self.assertTrue(0 < price < separately(tier_services(D.TIERS, key), D.MONTHLY), name)


class Split(unittest.TestCase):
    def test_shares_total_100(self):
        self.assertEqual(sum(row[2] for row in D.SPLIT), 100)

    def test_every_share_is_above_zero_and_explained(self):
        for key, label, share, pays_for in D.SPLIT:
            self.assertGreater(share, 0, label)
            self.assertTrue(pays_for.endswith("."), label)

    def test_split_keys_are_unique(self):
        keys = [row[0] for row in D.SPLIT]
        self.assertEqual(len(keys), len(set(keys)))

    def test_the_fund_and_referral_rows_exist(self):
        self.assertLessEqual({"newcomers", "referrals"}, {row[0] for row in D.SPLIT})


class Links(unittest.TestCase):
    def test_site_addresses_are_https_folders(self):
        for url in (D.SOLUTIONS_URL, D.SITE_URL):
            self.assertRegex(url, r"^https://[^ ]+/$")

    def test_relay_is_empty_or_https_without_a_trailing_slash(self):
        self.assertRegex(D.RELAY_URL, r"^(https://[^ ]*[^ /])?$")


class Examples(unittest.TestCase):
    def test_listing_numbers_are_fictional(self):
        numbers = [n for _, rows in D.LISTINGS for _, n in rows]
        self.assertGreaterEqual(len(numbers), 4)
        for n in numbers:
            self.assertRegex(n, r"^555-01\d\d$")
        self.assertEqual(len(numbers), len(set(numbers)))

    def test_listing_names_are_unique(self):
        names = [name for _, rows in D.LISTINGS for name, _ in rows]
        self.assertEqual(len(names), len(set(names)))

    def test_the_story_is_about_two_different_listings(self):
        names = [name for _, rows in D.LISTINGS for name, _ in rows]
        self.assertIn(D.STORY["from"], names)
        self.assertIn(D.STORY["to"], names)
        self.assertNotEqual(D.STORY["from"], D.STORY["to"])
        self.assertTrue(1 <= D.STORY["count"] <= 9)

    def test_the_example_statement_uses_a_real_plan_and_known_proof(self):
        self.assertIn(D.STATEMENT["plan"], [t[0] for t in D.TIERS])
        self.assertTrue(D.STATEMENT["jobs"])
        for came_by, job, paid, proof in D.STATEMENT["jobs"]:
            self.assertGreater(paid, 0, job)
            self.assertIn(proof, D.KNOW, job)


class Copy(unittest.TestCase):
    def test_count_has_three_steps_and_three_rules(self):
        self.assertEqual(len(D.COUNT_STEPS), 3)
        self.assertEqual(len(D.RULES), 3)

    def test_fund_totals_are_whole_and_not_negative(self):
        self.assertIsInstance(D.FUND["in"], int)
        self.assertIsInstance(D.FUND["starts"], int)
        self.assertGreaterEqual(D.FUND["in"], 0)
        self.assertGreaterEqual(D.FUND["starts"], 0)

    def test_form_choices_exist(self):
        self.assertGreaterEqual(len(D.TRADES), 3)
        self.assertGreaterEqual(len(D.HEARD), 3)
        self.assertGreaterEqual(len(D.FREE_GETS), 3)
        self.assertGreaterEqual(len(D.CUT), 3)
        self.assertEqual(len(D.INSTEAD), 3)

    def test_plan_terms_are_three_titled_sentences(self):
        self.assertEqual(len(D.TERMS), 3)
        for title, detail, confirmed in D.TERMS:
            self.assertTrue(title and detail.endswith("."), title)
            self.assertIsInstance(confirmed, bool, title)

    def test_dates_read_like_dates(self):
        for value in (D.AS_OF, D.SOLUTIONS_AS_OF):
            self.assertRegex(value, r"^[A-Z][a-z]+ \d{1,2}, 20\d\d$")

    def test_draft_is_a_plain_switch(self):
        self.assertIsInstance(D.DRAFT, bool)


if __name__ == "__main__":
    unittest.main()
