"""The money math: splitting a price into whole dollars, and adding up plan parts."""
import pathlib
import sys
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "src"))

from calc import money, separately, split_dollars, tier_services  # noqa: E402

MONTHLY = [
    (1, "Website care", 50, 150, ""),
    (3, "Google visibility", 100, 200, ""),
    (4, "Social media lite", 150, 300, ""),
    (7, "Email marketing", 100, 250, ""),
    (8, "Performance report", 75, 150, ""),
    (12, "Automation care", 100, 200, ""),
]
TIERS = [
    ("found", "Found", 190, [1, 3, 8], ""),
    ("growing", "Growing", 490, [4, 7, 12], ""),
    ("run", "Run", 680, [10, 11], ""),
]


class SplitDollars(unittest.TestCase):
    def test_split_adds_up_to_the_price(self):
        self.assertEqual(sum(split_dollars(190, [70, 15, 10, 5])), 190)

    def test_split_gives_leftover_dollars_to_the_largest_remainders_first_listed_first(self):
        # Exact shares are 133, 28.5, 19 and 9.5: one dollar is left over, two rows tie for it.
        self.assertEqual(split_dollars(190, [70, 15, 10, 5]), [133, 29, 19, 9])

    def test_split_of_a_price_that_divides_evenly_is_exact(self):
        self.assertEqual(split_dollars(200, [70, 15, 10, 5]), [140, 30, 20, 10])

    def test_split_never_strays_a_dollar_from_the_exact_share(self):
        shares = [70, 15, 10, 5]
        for price in range(1, 1201):
            parts = split_dollars(price, shares)
            self.assertEqual(sum(parts), price, price)
            for part, share in zip(parts, shares):
                self.assertLess(abs(part - price * share / 100), 1, (price, parts))

    def test_split_rejects_shares_that_do_not_total_100(self):
        with self.assertRaises(ValueError):
            split_dollars(190, [70, 15, 10])

    def test_split_rejects_a_negative_share(self):
        with self.assertRaises(ValueError):
            split_dollars(190, [110, -10])

    def test_split_rejects_a_price_below_zero(self):
        with self.assertRaises(ValueError):
            split_dollars(-5, [50, 50])


class PlanParts(unittest.TestCase):
    def test_separately_adds_starter_prices(self):
        self.assertEqual(separately([1, 3, 8], MONTHLY), 225)

    def test_separately_rejects_a_service_that_is_not_in_the_catalog(self):
        with self.assertRaises(ValueError):
            separately([1, 99], MONTHLY)

    def test_tier_services_include_every_lower_tier(self):
        self.assertEqual(tier_services(TIERS, "growing"), [1, 3, 8, 4, 7, 12])

    def test_tier_services_of_the_first_tier_are_its_own(self):
        self.assertEqual(tier_services(TIERS, "found"), [1, 3, 8])

    def test_tier_services_reject_an_unknown_tier(self):
        with self.assertRaises(ValueError):
            tier_services(TIERS, "platinum")


class Money(unittest.TestCase):
    def test_money_formats_with_thousands_separator(self):
        self.assertEqual(money(1250), "$1,250")

    def test_money_of_zero(self):
        self.assertEqual(money(0), "$0")


if __name__ == "__main__":
    unittest.main()
