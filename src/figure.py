"""The hero figure: a phone-book page of example listings, annotated in ballpoint.

One listing is circled, an arrow runs from it to a second circled listing, and tally marks
beside the second keep count. Every pen mark is a path numbered in drawing order (--i), with
pathLength="1" so the page can draw it on by animating the dash offset.

The drawing is computed from the listings, so changing data.py re-lays the page. The hand
wobble comes from fixed seeds: the same input always gives the same drawing.
"""
import html
import math

W = 500                 # viewBox width
LEFT, RIGHT = 30, 392   # the text column; the space right of it is the margin the pen uses
STRIP = 54              # the black strip at the top of the page
CAT_STEP, ROW_STEP = 40, 46


def _text(s):
    return html.escape(s.replace("'", "’"), quote=False)


def _n(v):
    return f"{v:.1f}".rstrip("0").rstrip(".")


def _pt(p):
    return f"{_n(p[0])} {_n(p[1])}"


def _smooth(pts):
    """A path through the points with rounded corners (quadratic curves between midpoints)."""
    mid = lambda a, b: ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)  # noqa: E731
    d = [f"M{_pt(pts[0])}", f"L{_pt(mid(pts[0], pts[1]))}"]
    for i in range(1, len(pts) - 1):
        d.append(f"Q{_pt(pts[i])} {_pt(mid(pts[i], pts[i + 1]))}")
    d.append(f"L{_pt(pts[-1])}")
    return "".join(d)


def _oval(cx, cy, rx, ry, seed):
    """A pen circle around a listing: one loop that overshoots its start, slightly tilted and uneven."""
    tilt = math.radians(-1.2 + 0.5 * math.sin(seed))
    start, sweep, steps = math.radians(205 + 9 * math.sin(seed * 1.7)), math.radians(392), 72
    pts = []
    for k in range(steps + 1):
        t = k / steps
        a = start + sweep * t
        grow = 0.975 + 0.05 * t                      # the loop opens out, so the overlap does not retrace
        uneven = 1 + 0.02 * math.sin(2 * a + seed)   # no hand draws a true ellipse
        # A superellipse: fuller at the ends than a true ellipse, the way a pen rounds a line of text.
        c, sn = math.cos(a), math.sin(a)
        x = rx * grow * math.copysign(abs(c) ** 0.72, c)
        y = ry * grow * uneven * math.copysign(abs(sn) ** 0.72, sn)
        pts.append((cx + x * math.cos(tilt) - y * math.sin(tilt), cy + x * math.sin(tilt) + y * math.cos(tilt)))
    return _smooth(pts)


def _arrow(x, y_from, y_to):
    """A curve out into the margin and back, ending in an arrowhead on the second circle."""
    s = 1 if y_to > y_from else -1
    bulge = min(62, 34 + abs(y_to - y_from) * 0.2)
    start = (x - 1, y_from + s * 12)
    end = (x - 6, y_to - s * 24)
    c1 = (x + bulge, y_from + s * 6)
    c2 = (x + bulge * 0.95, y_to - s * 58)
    ang = math.atan2(end[1] - c2[1], end[0] - c2[0])
    head = [(end[0] - 13 * math.cos(ang + da), end[1] - 13 * math.sin(ang + da)) for da in (0.5, -0.5)]
    return f"M{_pt(start)}C{_pt(c1)} {_pt(c2)} {_pt(end)}M{_pt(head[0])}L{_pt(end)}L{_pt(head[1])}"


def _tally(x, y, count):
    """Tally strokes in groups of five: four uprights, then a slash across them."""
    out = []
    for k in range(count):
        group, place = divmod(k, 5)
        gx = x + group * 46
        if place == 4:
            out.append(("mark tally slash", f"M{_pt((gx - 7, y + 10))}L{_pt((gx + 35, y - 10))}"))
        else:
            lean = 1.6 * math.sin(k * 2.3 + 1)
            sx = gx + place * 9
            out.append(("mark tally", f"M{_pt((sx + 1.5 + lean, y - 14))}L{_pt((sx - 1.5, y + 14 + lean))}"))
    return out


def page_svg(listings, story):
    """The annotated page as inline SVG.

    listings: [(category, [(name, number), ...]), ...]
    story: {"from": name, "to": name, "count": tally strokes beside "to"}
    """
    names = [name for _, rows in listings for name, _ in rows]
    for end in ("from", "to"):
        if story[end] not in names:
            raise ValueError(f"the story names a listing that is not on the page: {story[end]!r}")
    if story["from"] == story["to"]:
        raise ValueError("the story needs two different listings")

    body, centre = [], {}
    y = STRIP + 6
    for category, rows in listings:
        y += CAT_STEP
        body.append(f'<text class="pg-cat" x="{LEFT}" y="{y}">{_text(category)}</text>')
        body.append(f'<line class="pg-rule" x1="{LEFT}" y1="{y + 9}" x2="{RIGHT}" y2="{y + 9}"/>')
        y += 9
        for name, number in rows:
            y += ROW_STEP
            centre[name] = y - 6
            body.append(f'<line class="pg-lead" x1="{LEFT - 12}" y1="{y + 9}" x2="{W - 14}" y2="{y + 9}"/>')
            body.append(f'<text class="pg-name" x="{LEFT}" y="{y}">{_text(name)}</text>')
            body.append(f'<text class="pg-num" x="{RIGHT}" y="{y}" text-anchor="end">{_text(number)}</text>')
    height = y + 34

    cx, rx = (LEFT + RIGHT) / 2, (RIGHT - LEFT) / 2 + 17
    y_from, y_to = centre[story["from"]], centre[story["to"]]
    pen = [
        ("mark oval", _oval(cx, y_from, rx, 23, 1)),
        ("mark arrow", _arrow(cx + rx, y_from, y_to)),
        ("mark oval", _oval(cx, y_to, rx, 23, 2)),
    ] + _tally(cx + rx + 22, y_to, story["count"])
    marks = [f'<path class="{cls}" style="--i:{i}" pathLength="1" d="{d}"/>' for i, (cls, d) in enumerate(pen)]

    title = "An example page from the member directory"
    desc = (f"{story['from']} is circled in pen. An arrow runs from it to {story['to']}, "
            f"which has {story['count']} tally marks beside it.")
    return "\n".join([
        f'<svg class="page" xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {height}" role="img" '
        'aria-labelledby="pg-title pg-desc">',
        f'<title id="pg-title">{_text(title)}</title>',
        f'<desc id="pg-desc">{_text(desc)}</desc>',
        f'<clipPath id="pg-clip"><rect x="1.5" y="1.5" width="{W - 3}" height="{height - 3}" rx="3"/></clipPath>',
        f'<rect class="pg-sheet" x="1.5" y="1.5" width="{W - 3}" height="{height - 3}" rx="3"/>',
        f'<rect class="pg-strip" x="0" y="0" width="{W}" height="{STRIP}" clip-path="url(#pg-clip)"/>',
        f'<text class="pg-head" x="{LEFT}" y="37">Your neighbors</text>',
        f'<line class="pg-margin" x1="{LEFT - 14}" y1="{STRIP}" x2="{LEFT - 14}" y2="{height - 3}"/>',
        f'<line class="pg-margin" x1="{LEFT - 10}" y1="{STRIP}" x2="{LEFT - 10}" y2="{height - 3}"/>',
        *body,
        *marks,
        "</svg>",
    ])
