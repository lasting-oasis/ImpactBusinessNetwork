"""The long reading pages, the Academy and the Blueprints, in both languages.

Those pages are written elsewhere and kept here as finished HTML. This module gives each one a link to the same page
in the other language, and makes the Spanish copy under es/ from the blocks in es_blocks.json.

pair(name, html)   the English page with its switch, and the Spanish page
build(out)         writes both for every page, and stops if any English block has no Spanish
"""
import json
import pathlib
import re
import sys

import spanish_blocks

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parent
PAGES = ("academy/index.html", "blueprints/index.html", "blueprints/customer-management.html",
         "blueprints/appointments-and-communication.html", "blueprints/financial.html")

SWITCH = re.compile(r"<a [^>]*data-lang-switch[^>]*>[^<]*</a>|<script data-lang-switch>.*?</script>\n?", re.S)
# Keeps the guide that is open (the part of the address after #) when the reader changes language.
KEEP_PLACE = ("<script data-lang-switch>document.querySelectorAll('a[data-lang-switch]').forEach(function(a){"
              "a.addEventListener('click',function(){a.href=a.href.split('#')[0]+location.hash;});});</script>\n")
IN_HEADER = ' style="margin-left:auto;font-size:.9375rem;padding:.5rem .25rem"'

# The words the Academy's own script writes on the page: the code as it is in English, and in Spanish.
SCRIPT = (
    ("btn.className='copy';btn.textContent='Copy';", "btn.className='copy';btn.textContent='Copiar';"),
    ("btn.textContent=ok?'Copied':'Select and copy';setTimeout(function(){btn.textContent='Copy';}",
     "btn.textContent=ok?'Copiado':'Seleccione y copie';setTimeout(function(){btn.textContent='Copiar';}"),
    ("'All '+n+' checked. Done.':n+' of '+boxes.length+' checked.'",
     "'Las '+n+' marcadas. Listo.':n+' de '+boxes.length+' marcadas.'"),
    ("'Impact Business Network Academy (draft guides)'", "'Academia de Impact Business Network (guías en borrador)'"),
    ("'Fill in every box. Billable hours must be more than zero, and the margin and fee rate under 100.'",
     "'Llene todos los cuadros. Las horas facturables deben ser más de cero, y el margen y la tasa de la comisión menos de 100.'"),
    ("usd(marked)+' (a '+(marked>0?((marked-cost)/marked*100).toFixed(1):'0.0')+'% margin)'",
     "usd(marked)+' (un margen del '+(marked>0?((marked-cost)/marked*100).toFixed(1):'0.0')+'%)'"),
    ("'Overhead is '+usd(bills/bill)+' an hour. The card fee on the last price is '+usd(fin*fee+fix)+'.'",
     "'Los gastos generales son de '+usd(bills/bill)+' la hora. La comisión de tarjeta sobre el último precio es de '+usd(fin*fee+fix)+'.'"),
    ("'Fill in every box. Money in, money out and the floor cannot be negative.'",
     "'Llene todos los cuadros. El dinero que entra, el que sale y el mínimo no pueden ser negativos.'"),
    ("dol(low)+' (week '+lowWeek+')'", "dol(low)+' (semana '+lowWeek+')'"),
    ("below.length+' (week'+(below.length>1?'s ':' ')", "below.length+' (semana'+(below.length>1?'s ':' ')"),
    ("dol(tin)+' in, '+dol(tout)+' out'", "dol(tin)+' entra, '+dol(tout)+' sale'"),
    ("(ok?' = week 12 end':' does not match week 12')", "(ok?' = final de la semana 12':' no coincide con la semana 12')"),
    ("'Weeks below your floor are marked. Move a payment, invoice sooner or plan for those weeks now.':'No week ends below your floor.'",
     "'Las semanas por debajo de su mínimo están marcadas. Mueva un pago, facture antes o planee esas semanas desde ahora.':'Ninguna semana termina por debajo de su mínimo.'"),
)

_table = None


def table():
    global _table
    if _table is None:
        _table = json.loads((HERE / "es_blocks.json").read_text(encoding="utf-8"))
    return _table


def plain(html):
    """The page without its language switch, which is how the blocks in es_blocks.json were read."""
    return SWITCH.sub("", html)


def _there(name):
    """Where the same page is, counted from its folder: 'academy/' for the Academy, the file name for a Blueprint."""
    folder, file = name.split("/")
    return folder + "/" + ("" if file == "index.html" and folder == "academy" else file)


def _with_switch(html, href, hreflang, label):
    """The link goes at the end of the header: in the Blueprints' menu, or beside the Academy's name."""
    in_nav = "</nav>\n</div></header>" in html
    link = (f'<a{"" if in_nav else " class=" + chr(34) + "lang" + chr(34)} data-lang-switch href="{href}" hreflang="{hreflang}" '
            f'lang="{hreflang}"{"" if in_nav else IN_HEADER}>{label}</a>')
    spot = "</nav>\n</div></header>" if in_nav else "</div></header>"
    assert html.count(spot) == 1 and html.count("</body>") == 1, spot
    return html.replace(spot, link + spot).replace("</body>", KEEP_PLACE + "</body>")


def _spanish(name, english):
    page = spanish_blocks.translate(english, table())
    assert '<html lang="en">' in page, name
    page = page.replace('<html lang="en">', '<html lang="es">', 1)
    if name.startswith("blueprints/"):
        # The styles and the fill-in templates are shared with the English pages. The templates are in English.
        page = re.sub(r'((?:href|src)=")(assets/|templates/)', r"\1../../blueprints/\2", page)
    for was, now in SCRIPT if name.startswith("academy/") else ():
        assert page.count(was) == 1, f"the Academy's script has changed: {was}"
        page = page.replace(was, now)
    return page


def pair(name, html):
    english = plain(html)
    return (_with_switch(english, "../es/" + _there(name), "es", "Español"),
            _with_switch(_spanish(name, english), "../../" + _there(name), "en", "English"))


def build(out):
    out = pathlib.Path(out)
    for name in PAGES:
        source = (ROOT / name).read_text(encoding="utf-8")
        left = spanish_blocks.missing(plain(source), table())
        if left:
            sys.exit(f"{name} has English with no Spanish in src/es_blocks.json: {left[:3]}")
        english, spanish = pair(name, source)
        for path, page in ((out / name, english), (out / "es" / name, spanish)):
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(page, encoding="utf-8")
