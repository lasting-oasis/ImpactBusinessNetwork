"""The money math for the plans: whole-dollar splits and plan parts.

Kept apart from the page so each rule can be tested on its own.
"""


def money(n):
    return "$" + format(n, ",")


def split_dollars(price, shares):
    """Split a whole-dollar price by percent shares into whole dollars that add up to the price.

    Each row gets its share rounded down; dollars left over go to the rows with the largest
    remainders, and a tie goes to the row listed first.
    """
    if price < 0:
        raise ValueError(f"price below zero: {price}")
    if any(s < 0 for s in shares) or sum(shares) != 100:
        raise ValueError(f"shares must be zero or more and total 100: {shares}")
    parts = [price * s // 100 for s in shares]
    by_remainder = sorted(range(len(shares)), key=lambda i: (-(price * shares[i] % 100), i))
    for i in by_remainder[: price - sum(parts)]:
        parts[i] += 1
    return parts


def separately(ids, monthly):
    """What the services cost bought one by one: the sum of their starter prices."""
    low = {row[0]: row[2] for row in monthly}
    missing = [i for i in ids if i not in low]
    if missing:
        raise ValueError(f"not in the catalog: {missing}")
    return sum(low[i] for i in ids)


def tier_services(tiers, key):
    """Every monthly service a tier includes: its own, after those of each tier below it."""
    ids = []
    for tier in tiers:
        ids += tier[3]
        if tier[0] == key:
            return ids
    raise ValueError(f"no such tier: {key}")
