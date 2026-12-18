"""Spanish copies of the long reading pages (the Academy and the Blueprints), translated a block at a time.

The home page is translated piece by piece (spanish.py). Guides read badly that way, because a sentence with a
link or bold words in it is cut into fragments. Here the unit is a whole block: the inside of a paragraph, list
item, heading, table cell and so on, with its links and bold kept. The key is that block's HTML with spaces
collapsed; the value is the Spanish, with the same tags.

units(html)             every block a reader sees, in page order
missing(html, table)    blocks with no Spanish
translate(html, table)  the Spanish page
"""
import re

INLINE = {"a", "b", "strong", "em", "i", "code", "span", "kbd", "small", "sub", "sup", "mark", "abbr", "q", "cite", "u", "s", "br", "wbr"}
RAW = re.compile(r"(<script\b[^>]*>.*?</script>|<style\b[^>]*>.*?</style>|<svg\b.*?</svg>|<!--.*?-->)", re.S | re.I)
TAG = re.compile(r"(<[^>]+>)")
NAME = re.compile(r"</?\s*([a-zA-Z0-9]+)")
LETTERS = re.compile(r"[A-Za-zÀ-ÿ]{2}")
ATTRS = ("aria-label", "title", "placeholder", "alt")


def key(text):
    return " ".join(text.split())


def _tokens(html):
    """(kind, text): 'raw' for scripts, styles, drawings and comments; 'block' for a block tag; 'run' for a run of
    text and inline tags between block tags."""
    for chunk in RAW.split(html):
        if not chunk:
            continue
        if RAW.fullmatch(chunk):
            yield "raw", chunk
            continue
        run = []
        for bit in TAG.split(chunk):
            if not bit:
                continue
            m = NAME.match(bit) if bit.startswith("<") else None
            if bit.startswith("<") and not (m and m.group(1).lower() in INLINE):
                if run:
                    yield "run", "".join(run)
                    run = []
                yield "block", bit
            else:
                run.append(bit)
        if run:
            yield "run", "".join(run)


def _has_words(run):
    return bool(LETTERS.search(TAG.sub(" ", run)))


def _attr_values(tag):
    out = [v for n, v in re.findall(r'\s([\w-]+)="([^"]*)"', tag) if n in ATTRS and LETTERS.search(v)]
    if re.match(r"<meta\b", tag) and re.search(r'name="description"', tag):
        out.append(re.search(r'content="([^"]*)"', tag).group(1))
    return out


def _pre(text, depth):
    m = NAME.match(text)
    if m and m.group(1).lower() == "pre":
        return depth + (-1 if text.startswith("</") else 1)
    return depth


def units(html):
    """Blocks in page order. Inside <pre> the text is kept exactly, line breaks included; elsewhere spaces collapse."""
    out, in_pre = [], 0
    for kind, text in _tokens(html):
        if kind == "run" and _has_words(text):
            out.append(text if in_pre else key(text))
        elif kind == "block":
            in_pre = _pre(text, in_pre)
            out.extend(key(v) for v in _attr_values(text))
    return out


def missing(html, table):
    seen, left = set(), []
    for u in units(html):
        if u not in table and u not in seen:
            seen.add(u)
            left.append(u)
    return left


def translate(html, table):
    out, in_pre = [], 0
    for kind, text in _tokens(html):
        if kind == "run" and _has_words(text):
            spanish = table.get(text if in_pre else key(text))
            if spanish is None:
                out.append(text)
            elif in_pre:
                out.append(spanish)
            else:
                lead = text[:len(text) - len(text.lstrip())]
                tail = text[len(text.rstrip()):]
                out.append(lead + spanish + tail)
        elif kind == "block":
            in_pre = _pre(text, in_pre)
            for v in _attr_values(text):
                if key(v) in table:
                    text = text.replace(f'"{v}"', '"' + table[key(v)] + '"', 1)
            out.append(text)
        else:
            out.append(text)
    return "".join(out)
