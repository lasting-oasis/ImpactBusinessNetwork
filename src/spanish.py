"""Make the Spanish copy of a built English page, using the tables in es.py.

translate(html, page) gives the Spanish page for es/<page>.html.
missing(html) lists the English on a page that es.py has no Spanish for; the tests keep it empty.
"""
import html as htmllib
import json
import re

import es

ATTRS = ("aria-label", "title", "placeholder", "alt")
SKIP_BLOCKS = re.compile(r"(<script\b[^>]*>.*?</script>|<style\b[^>]*>.*?</style>|<svg\b.*?</svg>|<!--.*?-->|<[^>]+>)", re.S | re.I)
ENTITY = re.compile(r"(&#?\w+;)")
LITERAL = re.compile(r"""(?<![\w\\])(['"])((?:\\.|(?!\1)[^\\\n])*)\1""")
LETTERS = re.compile(r"[A-Za-z]{2}")
WORDS = re.compile(r"[A-Za-z][a-z]+")

# Script strings that are code or made-up names, not words for a reader.
NOT_WORDS = {
    "use strict", "Bearer ", " js", " ok", "Escape", "px,", "{from}", "{to}", "mailto:", "tel:", "Rosa", "Growing", "Run",
    "track.html?preview", "account.html", "directory.html", "rosa@example.com", "pat@example.com", "Content-Type", "application/json", "Authorization", "POST", "GET", "btn quiet", "noopener nofollow",
    "Rosa Bell", "Pat Example", "Sam Example", "Pat Customer", "Otis Auto Repair", "Green Row Lawns", "Rosa's Cleaning",
    "Dre's Heat and Air", "Lin's Electric", "Ada's Painting", "Pop's Plumbing", "Example Cleaning", "Lee Painting",
    "Rosa’s Cleaning", "Dre’s Heat & Air", "Lin’s Electric", "Ada’s Painting", "Pop’s Plumbing",
}


def _key(text):
    return " ".join(text.split())


def _is_words(literal):
    """A script string a person reads: it has words and does not look like code."""
    if literal in NOT_WORDS or not LETTERS.search(literal):
        return False
    if re.search(r"[{}();=<>#$\[\]|]|^\.[\w-]|^/|https?:|\\[dswb]", literal.replace("{to}", "").replace("{from}", "")):
        return False
    if re.fullmatch(r"[a-z][\w-]*", literal):          # ids, classes, keys, events: lower-case single tokens
        return False
    if re.fullmatch(r"[A-Z]{2,}[\w-]*", literal):       # constants
        return False
    if re.fullmatch(r"[\w-]+(\s[\w-]+)*", literal) and not literal[0].isupper() and " " not in literal.strip():
        return False
    return bool(WORDS.search(literal))


def _text_pieces(html):
    """Visible text pieces outside tags, scripts, styles and drawings, split at character references."""
    for part in SKIP_BLOCKS.split(html):
        if not part or part.startswith("<"):
            continue
        for bit in ENTITY.split(part):
            if bit and not ENTITY.fullmatch(bit) and LETTERS.search(bit):
                yield bit


def _attr_values(html):
    for tag in re.findall(r"<(?!script|style)[a-zA-Z][^>]*>", html):
        for name, value in re.findall(r'\s([\w-]+)="([^"]*)"', tag):
            if name in ATTRS and LETTERS.search(value):
                yield value
        if re.match(r"<meta\b", tag) and re.search(r'name="description"', tag):
            yield re.search(r'content="([^"]*)"', tag).group(1)


def _scripts(html):
    return re.findall(r"<script\b[^>]*>(.*?)</script>", html, re.S | re.I)


def visible_text(html):
    """The text a reader sees on a page, collapsed, for checking."""
    return {_key(p) for p in _text_pieces(html)} | {_key(htmllib.unescape(v)) for v in _attr_values(html)}


def missing(html):
    """English on the page that es.py has no Spanish for."""
    left = []
    pieces = [_key(t) for t in _text_pieces(html)] + [_key(htmllib.unescape(v)) for v in _attr_values(html)]
    for k in pieces:
        if k and k not in es.TEXT and k not in es.SAME and k not in left:
            left.append(k)
    # Words inside drawings are names of made-up businesses and stay as they are: anything else there needs a look.
    for svg in re.findall(r"<svg\b.*?</svg>", html, re.S | re.I):
        for t in re.findall(r">([^<]+)<", svg):
            k = _key(t)
            if LETTERS.search(k) and k not in es.SAME and ("drawing: " + k) not in left:
                left.append("drawing: " + k)
    for script in _scripts(html):
        for m in LITERAL.finditer(script):
            s = m.group(2)
            if _is_words(s) and s not in es.JS and ("js: " + s) not in left:
                left.append("js: " + s)
    return left


def _swap_text(part):
    out = []
    for bit in ENTITY.split(part):
        k = _key(bit)
        if k in es.TEXT:
            lead = bit[:len(bit) - len(bit.lstrip())]
            tail = bit[len(bit.rstrip()):]
            bit = lead + htmllib.escape(es.TEXT[k], quote=False) + tail
        out.append(bit)
    return "".join(out)


def _swap_tag(tag, page):
    def attr(m):
        name, value = m.group(1), m.group(2)
        k = _key(htmllib.unescape(value))
        if (name in ATTRS or (name == "content" and 'name="description"' in tag)) and k in es.TEXT:
            return f' {name}="{htmllib.escape(es.TEXT[k], quote=True)}"'
        return m.group(0)
    if tag.lower().startswith("<html"):
        tag = tag.replace('lang="en"', 'lang="es"')
    if tag.startswith('<a '):
        for site in ("Impact-Business-Research", "impact-business-solutions"):
            base = f'https://lasting-oasis.github.io/{site}/'
            tag = tag.replace(f'href="{base}', f'href="{base}es/')
    if "data-lang-switch" in tag:
        back = "../" if page == "index" else f"../{page}.html"
        tag = re.sub(r'href="[^"]*"', f'href="{back}"', tag)
        return tag.replace('hreflang="es"', 'hreflang="en"').replace('lang="es"', 'lang="en"')
    return re.sub(r'\s([\w-]+)="([^"]*)"', attr, tag)


def _swap_script(script):
    def lit(m):
        q, s = m.group(1), m.group(2)
        if s in es.JS:
            t = es.JS[s]
            return q + (t.replace(q, "\\" + q)) + q
        return m.group(0)
    script = LITERAL.sub(lit, script)
    l10n = {"exact": es.SERVER, "patterns": [list(p) for p in es.SERVER_PATTERNS]}
    return script.replace("var L10N={};", "var L10N=" + json.dumps(l10n, ensure_ascii=False).replace("</", "<\\/") + ";")


def translate(html, page):
    out = []
    for part in SKIP_BLOCKS.split(html):
        if not part:
            continue
        if part.lower().startswith("<script"):
            head_end = part.index(">") + 1
            out.append(part[:head_end] + _swap_script(part[head_end:-9]) + part[-9:])
        elif part.lower().startswith(("<style", "<!--", "<svg")):
            out.append(_swap_svg(part) if part.lower().startswith("<svg") else part)
        elif part.startswith("<"):
            out.append(_swap_tag(part, page))
        else:
            out.append(_swap_text(part))
    page_html = "".join(out)
    # The language switch says English on the Spanish pages.
    page_html = re.sub(r'(<a [^>]*data-lang-switch[^>]*>)Español(</a>)', r"\1English\2", page_html)
    return page_html


def _swap_svg(svg, page="index"):
    """Drawings keep their shapes and the business names in them; only labels for screen readers change."""
    return "".join(_swap_tag(x, page) if x.startswith("<") else x for x in re.split(r"(<[^>]+>)", svg) if x)
