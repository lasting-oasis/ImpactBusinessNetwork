"""The hero's neighborhood, made ready for the page.

data.py says who is in it and who sends work to whom. This module checks that the picture can
work (nobody sits on top of a neighbor, and a job anyone sends out has a way round to come back),
then writes what the page needs: the labels, a flat drawing for browsers that cannot run the 3D
scene, and the data the scene reads.
"""
import html
import json
import re
from collections import deque

# Where a label sits relative to its business: (across, down), each -1, 0 or 1.
SIDES = {
    "n": (0, -1), "s": (0, 1), "e": (1, 0), "w": (-1, 0),
    "ne": (1, -1), "nw": (-1, -1), "se": (1, 1), "sw": (-1, 1),
}
MIN_GAP = 0.2   # businesses closer than this, in stage units, would sit on top of each other


def _typo(s):
    return s.replace("'", "’")


def _name(member):
    return _typo(f"{member[1]} {member[2]}")


def _neighbors(members, links):
    """Each business's neighbors, in the order its links are listed."""
    out = {m[0]: [] for m in members}
    for a, b in links:
        out[a].append(b)
        out[b].append(a)
    return out


def _way_round(key, near):
    """The shortest path out from `key` and back that never uses a link twice: the businesses visited."""
    best = None
    for first in near[key]:
        seen, queue = {key, first}, deque([[first]])
        while queue:
            path = queue.popleft()
            if best is not None and len(path) >= len(best):
                break
            last = path[-1]
            if last != first and key in near[last]:
                best = path
                break
            for nxt in near[last]:
                if nxt not in seen:
                    seen.add(nxt)
                    queue.append(path + [nxt])
    return best


def check(members, links, story):
    """Raise ValueError if the neighborhood cannot be drawn or cannot pass work round."""
    keys = [m[0] for m in members]
    if len(set(keys)) != len(keys):
        raise ValueError(f"two businesses share a key: {keys}")
    for key, first, rest, trade, across, depth, side in members:
        if not re.fullmatch(r"[a-z]+", key):
            raise ValueError(f"a key must be plain lowercase letters: {key!r}")
        if side not in SIDES:
            raise ValueError(f"{key}: the label side must be one of {sorted(SIDES)}, not {side!r}")
        if not (0 <= across <= 1 and 0 <= depth <= 1):
            raise ValueError(f"{key} is off the stage at ({across}, {depth})")
    for i, a in enumerate(members):
        for b in members[i + 1:]:
            if ((a[4] - b[4]) ** 2 + (a[5] - b[5]) ** 2) ** 0.5 < MIN_GAP:
                raise ValueError(f"{a[0]} and {b[0]} sit on top of each other")
    seen = set()
    for a, b in links:
        if a not in keys or b not in keys:
            raise ValueError(f"a link names a business that is not there: {a}, {b}")
        if a == b:
            raise ValueError(f"{a} is linked to itself")
        pair = frozenset((a, b))
        if pair in seen:
            raise ValueError(f"{a} and {b} are linked twice")
        seen.add(pair)
    if frozenset((story["from"], story["to"])) not in seen:
        raise ValueError("the first job has to travel along a link")
    near = _neighbors(members, links)
    for key in keys:
        if _way_round(key, near) is None:
            raise ValueError(f"work sent out by {key} has no way round to come back")


def loops(members, links):
    """For each business, the neighbors a job visits on its shortest way round and back."""
    near = _neighbors(members, links)
    return {m[0]: _way_round(m[0], near) for m in members}


def scene_json(members, links, story, say):
    """Everything the 3D scene reads, as one line of JSON that is safe inside a script tag."""
    check(members, links, story)
    near, ways = _neighbors(members, links), loops(members, links)
    scene = {
        "members": [
            {"id": m[0], "name": _name(m), "u": m[4], "v": m[5], "side": list(SIDES[m[6]]),
             "next": near[m[0]], "loop": ways[m[0]]}
            for m in members
        ],
        "links": [list(pair) for pair in links],
        "story": [story["from"], story["to"]],
        "say": say,
    }
    return json.dumps(scene, ensure_ascii=False, separators=(",", ":")).replace("<", "\\u003c")


def tags_html(members, indent="        "):
    """One label per business. They are buttons, switched off until the 3D scene is running.

    The owner's part of each name is marked: a small screen shows only the trade and keeps the rest for screen readers.
    """
    out = []
    for m in members:
        dx, dy = SIDES[m[6]]
        out.append(
            f'{indent}<button class="tag" type="button" data-node="{m[0]}" '
            f'style="--u:{m[4]:g};--v:{m[5]:g};--dx:{dx};--dy:{dy}" aria-describedby="net-how" disabled>'
            f'<span class="tag-name"><span class="tag-first">{html.escape(_typo(m[1]), quote=False)}</span> '
            f'{html.escape(_typo(m[2]), quote=False)}</span>'
            '<i class="tag-n" aria-hidden="true" hidden>0</i></button>'
        )
    return "\n".join(out)


def links_svg(members, links, indent="        "):
    """The links as a flat drawing, shown until (or instead of) the 3D scene. Depth runs up the page."""
    at = {m[0]: (m[4] * 100, (1 - m[5]) * 100) for m in members}
    lines = "".join(
        f'<line x1="{at[a][0]:g}" y1="{at[a][1]:g}" x2="{at[b][0]:g}" y2="{at[b][1]:g}" '
        'vector-effect="non-scaling-stroke"/>'
        for a, b in links
    )
    # A dot is a path too short to see, drawn with a round pen: it stays a circle however the drawing is stretched.
    dots = "".join(
        f'<path class="nd nd-{ring}" d="M{x:g} {y:g}h.001" vector-effect="non-scaling-stroke"/>'
        for x, y in (at[m[0]] for m in members) for ring in "abc"
    )
    return (f'{indent}<svg class="net-links" viewBox="0 0 100 100" preserveAspectRatio="none" '
            f'aria-hidden="true" focusable="false">{lines}{dots}</svg>')
