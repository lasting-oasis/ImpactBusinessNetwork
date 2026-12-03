#!/usr/bin/env python3
"""Check the built page in a real browser: the things only a rendered page can show.

Usage: python3 -I tests/check_page.py [--font <woff2>] [--shots <dir>] [--chrome <path>]

Builds two preview pages into a temporary folder (one with the join form in demo mode, one
pointed at a pretend relay), opens them in Chrome through Playwright, prints one line per
check and exits non-zero if any check fails. Nothing leaves the machine: the pretend relay and
the font host are answered by the test itself.

Needs Playwright for Python and a Chrome or Chromium. --chrome (or the CHROME environment
variable) names the browser to use; by default /usr/bin/google-chrome if it exists, otherwise
the one Playwright installed.
"""
import json
import os
import pathlib
import sys
import tempfile

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

import build as B  # noqa: E402
import data as D  # noqa: E402

RELAY = "https://relay.test"
ODD_NAME = "Zoë <script>window.pwned=1</script>"
ODD_BIZ = "<b>O'Brien & \"Sons\"</b>"
LONG_BIZ = "Wolfeschlegelsteinhausenbergerdorff" * 3 + "Plumbing&HeatingCompanyLimited"   # one unbroken word

results = []


def check(name):
    def wrap(fn):
        def run(*args):
            try:
                fn(*args)
                results.append((name, None))
                print(f"ok    {name}")
            except Exception as problem:  # noqa: BLE001 - every failure is reported, none stops the run
                first = (str(problem).strip().splitlines() or [repr(problem)])[0]
                results.append((name, first))
                print(f"FAIL  {name}: {first}")
        return run
    return wrap


def expect(condition, message):
    if not condition:
        raise AssertionError(message)


class Site:
    """Opens the built pages in fresh browser contexts."""

    def __init__(self, browser, folder):
        self.browser, self.folder = browser, folder

    def open(self, page_name="demo.html", width=1280, height=800, hold=True, **context):
        """A page on the built file. hold waits for the pen to finish; pass hold=False to look at once."""
        ctx = self.browser.new_context(viewport={"width": width, "height": height}, **context)
        # The published page links its font from Google. Answer that here so the checks run offline.
        ctx.route("**/fonts.googleapis.com/**", lambda r: r.fulfill(status=200, content_type="text/css", body=""))
        ctx.route("**/fonts.gstatic.com/**", lambda r: r.fulfill(status=200, body=""))
        page = ctx.new_page()
        page.console_problems = []
        page.on("console", lambda m: page.console_problems.append(m.text) if m.type == "error" else None)
        page.on("pageerror", lambda e: page.console_problems.append(f"page error: {e}"))
        page.goto((self.folder / page_name).as_uri(), wait_until="load")
        if hold:
            page.wait_for_timeout(300)
        return page


def fill_basics(page, name="Rosa Diaz", phone="704-555-0142", email=""):
    page.fill("#jn-name", name)
    page.fill("#jn-phone", phone)
    page.fill("#jn-email", email)


def sideways(page):
    return page.evaluate("document.documentElement.scrollWidth - document.documentElement.clientWidth")


# ---------- Loading and layout ----------

@check("loads with no console errors")
def loads_clean(site):
    page = site.open()
    expect(page.console_problems == [], f"console said: {page.console_problems[:3]}")
    page.context.close()


@check("no sideways scrolling at 320, 390, 768 and 1280 pixels wide")
def no_sideways_scroll(site):
    for width in (320, 390, 768, 1280):
        page = site.open(width=width)
        expect(sideways(page) <= 0, f"{width}px wide: the page is {sideways(page)}px wider than the screen")
        page.context.close()


@check("the headline fits on a 320 pixel phone without breaking a word")
def headline_fits(site):
    page = site.open(width=320)
    wide = page.evaluate("""() => Math.max(...[...document.querySelectorAll('.hero h1 span')].map(s => {
        const r = document.createRange(); r.selectNodeContents(s); return r.getBoundingClientRect().right; }))""")
    expect(wide <= 320, f"a headline line runs to {wide:.0f}px on a 320px screen")
    lines = page.evaluate("[...document.querySelectorAll('.hero h1 span')].map(s => s.getClientRects().length)")
    expect(lines == [1, 1, 1, 1], f"headline lines wrapped: {lines}")
    page.context.close()


@check("with JavaScript off, every plan's split is readable and the form says what it needs")
def works_without_javascript(site):
    page = site.open(java_script_enabled=False)
    for key, *_ in D.TIERS:
        expect(page.is_visible(f"#split-{key}"), f"the {key} split is hidden")
    expect(not page.is_visible("[data-split]"), "the plan tabs show though they cannot work")
    expect(page.is_visible("#join noscript p"), "no note about JavaScript")
    expect(page.is_visible(".hero h1"), "the headline is hidden")
    page.context.close()


# ---------- The pen ----------

@check("the pen draws its marks in order and finishes")
def pen_draws(site):
    page = site.open(hold=False)
    offsets = "[...document.querySelectorAll('.mark')].map(m => parseFloat(getComputedStyle(m).strokeDashoffset))"
    early = page.evaluate(offsets)
    expect(len(early) == 3 + D.STORY["count"], f"{len(early)} marks on the page")
    expect(early[-1] > 0.5, "the last mark is already drawn when the page opens")
    page.wait_for_timeout(5000)
    late = page.evaluate(offsets)
    expect(all(abs(v) < 0.01 for v in late), f"marks left unfinished: {late}")
    page.context.close()


@check("under reduced motion every pen mark is drawn from the start, with no animation")
def pen_is_calm(site):
    page = site.open(hold=False, reduced_motion="reduce")
    state = page.evaluate("""[...document.querySelectorAll('.mark')].map(m => {
        const s = getComputedStyle(m); return [s.animationName, s.strokeDasharray, parseFloat(s.strokeDashoffset) || 0]; })""")
    for name, dash, offset in state:
        expect(name == "none", f"a mark still animates ({name})")
        expect(dash == "none" and offset == 0, f"a mark is not fully drawn (dash {dash}, offset {offset})")
    page.context.close()


# ---------- The menu ----------

@check("on a phone the menu opens, closes with Escape and closes after a choice")
def phone_menu(site):
    page = site.open(width=390, height=780)
    expect(page.is_visible("#menu-btn"), "no menu button on a phone")
    expect(not page.is_visible("#menu"), "the menu is open before anyone asked")
    page.click("#menu-btn")
    expect(page.is_visible("#menu") and page.get_attribute("#menu-btn", "aria-expanded") == "true", "the menu did not open")
    expect(sideways(page) <= 0, "the open menu makes the page scroll sideways")
    page.keyboard.press("Escape")
    expect(not page.is_visible("#menu"), "Escape did not close the menu")
    expect(page.evaluate("document.activeElement.id") == "menu-btn", "focus did not return to the menu button")
    page.click("#menu-btn")
    page.click('#menu a[href="#plans"]')
    expect(not page.is_visible("#menu"), "the menu stayed open after choosing a link")
    expect(page.evaluate("location.hash") == "#plans", "the link did not go to the plans")
    page.context.close()


# ---------- Where each dollar goes ----------

@check("pressing a plan's tab shows that plan's split and no other")
def split_tabs(site):
    page = site.open()
    keys = [t[0] for t in D.TIERS]

    def shown():
        return [k for k in keys if page.is_visible(f"#split-{k}")]

    def pressed():
        return [k for k in keys if page.get_attribute(f'[data-split="{k}"]', "aria-pressed") == "true"]

    expect(shown() == keys[:1] and pressed() == keys[:1], f"at first: shown {shown()}, pressed {pressed()}")
    for key in reversed(keys):
        page.click(f'[data-split="{key}"]')
        expect(shown() == [key] and pressed() == [key], f"after pressing {key}: shown {shown()}, pressed {pressed()}")
    page.focus(f'[data-split="{keys[1]}"]')
    page.keyboard.press("Enter")
    expect(shown() == [keys[1]], "Enter on a focused tab did not switch")
    page.context.close()


# ---------- Choosing a plan ----------

@check("a plan's Choose button goes to the form with that plan selected")
def choose_a_plan(site):
    page = site.open()
    page.click('#plan-growing [data-choose="growing"]')
    page.wait_for_timeout(700)
    expect(page.evaluate("location.hash") == "#join", "the page did not go to the form")
    expect(page.is_checked("#want-growing"), "the Growing plan is not selected")
    expect(page.inner_text("#jn-go") == "Ask for the Growing plan", f"the button says {page.inner_text('#jn-go')!r}")
    top = page.evaluate("document.getElementById('join').getBoundingClientRect().top")
    expect(0 <= top < 400, f"the form section is at {top:.0f}px, not at the top of the screen")
    page.context.close()


@check("Join free and Sponsor a newcomer select their own choices")
def choose_free_and_sponsor(site):
    page = site.open()
    page.click('#fund [data-choose="sponsor"]')
    expect(page.is_checked("#want-sponsor"), "sponsoring is not selected")
    expect(page.inner_text("#jn-go") == "Sponsor a newcomer", f"the button says {page.inner_text('#jn-go')!r}")
    page.click('.head [data-choose="free"]')
    expect(page.is_checked("#want-free"), "joining free is not selected")
    expect(page.inner_text("#jn-go") == "Join free", f"the button says {page.inner_text('#jn-go')!r}")
    page.check("#want-run")
    expect(page.inner_text("#jn-go") == "Ask for the Run plan", "picking a plan in the form did not rename the button")
    page.context.close()


# ---------- The form's questions ----------

@check("an empty request asks for a name and puts the cursor there")
def needs_a_name(site):
    page = site.open()
    page.click("#jn-go")
    expect(page.is_visible("#jn-name-err"), "no message about the name")
    expect(page.get_attribute("#jn-name", "aria-invalid") == "true", "the name field is not marked")
    expect(page.evaluate("document.activeElement.id") == "jn-name", "the cursor is not in the name field")
    expect(not page.is_visible("#jn-done"), "a confirmation showed for an empty request")
    page.fill("#jn-name", "Rosa")
    expect(not page.is_visible("#jn-name-err"), "the message stayed after a name was typed")
    page.context.close()


@check("a request needs a phone number or an email")
def needs_a_way_to_reach(site):
    page = site.open()
    page.fill("#jn-name", "Rosa Diaz")
    page.click("#jn-go")
    expect(page.is_visible("#jn-reach-err"), "no message asking for a phone number or an email")
    expect(page.evaluate("document.activeElement.id") == "jn-phone", "the cursor is not in the phone field")
    expect(not page.is_visible("#jn-done"), "a confirmation showed with no way to reach the person")
    page.fill("#jn-email", "rosa@example.com")
    expect(not page.is_visible("#jn-reach-err"), "the message stayed after an email was typed")
    page.context.close()


@check("a phone number that is too short and a malformed email are each refused")
def refuses_bad_contact_details(site):
    page = site.open()
    fill_basics(page, phone="555")
    page.click("#jn-go")
    expect(page.is_visible("#jn-phone-err"), "a three-digit phone number was accepted")
    expect(not page.is_visible("#jn-done"), "a confirmation showed for a short phone number")
    fill_basics(page, phone="", email="rosa@")
    page.click("#jn-go")
    expect(page.is_visible("#jn-email-err"), "a malformed email was accepted")
    expect(page.evaluate("document.activeElement.id") == "jn-email", "the cursor is not in the email field")
    expect(not page.is_visible("#jn-phone-err"), "the phone message stayed after the number was cleared")
    page.context.close()


# ---------- Sending ----------

@check("in demo mode a good request is confirmed as a demo and nothing is sent")
def demo_sends_nothing(site):
    page = site.open()
    sent = []
    page.on("request", lambda r: sent.append(r.url) if r.method != "GET" else None)
    page.click('#plan-found [data-choose="found"]')
    fill_basics(page)
    page.fill("#jn-biz", "Rosa's Cleaning")
    page.click("#jn-go")
    expect(page.is_visible("#jn-done"), "no confirmation")
    expect(not page.is_visible("#join-form"), "the form is still showing beside the confirmation")
    expect(page.inner_text("#jn-done-tag") == "Demo request", f"the tag says {page.inner_text('#jn-done-tag')!r}")
    expect(page.inner_text("#jn-done-h") == "You asked for the Found plan", f"heading: {page.inner_text('#jn-done-h')!r}")
    expect("nothing was sent" in page.inner_text("#jn-done-next").lower(), "the confirmation does not say nothing was sent")
    expect(page.inner_text("#jn-f-biz") == "Rosa's Cleaning", "the business name is not repeated back")
    expect(page.inner_text("#jn-f-reach") == "704-555-0142", f"reach line: {page.inner_text('#jn-f-reach')!r}")
    expect(page.evaluate("document.activeElement.id") == "jn-done-h", "focus did not move to the confirmation")
    expect(sent == [], f"something was sent: {sent}")
    page.click("#jn-back")
    expect(page.is_visible("#join-form") and not page.is_visible("#jn-done"), "Back to the form did not bring the form back")
    expect(page.input_value("#jn-name") == "Rosa Diaz", "the typed name was lost")
    page.context.close()


@check("with a relay, the request is posted to /join with every field")
def relay_gets_every_field(site):
    page = site.open("relay.html")
    got = []

    def answer(route):
        got.append(route.request)
        route.fulfill(status=200, content_type="application/json", body=json.dumps({"ok": True, "id": "N-1001"}))

    page.route(f"{RELAY}/**", answer)
    expect(not page.is_visible("#join-demo"), "the demo note shows though a relay is set")
    page.click('#plan-found [data-choose="found"]')
    fill_basics(page, email="rosa@example.com")
    page.fill("#jn-biz", "Rosa's Cleaning")
    page.select_option("#jn-trade", label="Cleaning")
    page.fill("#jn-town", "Charlotte")
    page.select_option("#jn-heard", label="A member told me")
    page.fill("#jn-note", "Mornings are best.")
    page.click("#jn-go")
    page.wait_for_selector("#jn-done:not([hidden])", timeout=5000)
    expect(len(got) == 1, f"{len(got)} requests were sent")
    request = got[0]
    expect(request.url == f"{RELAY}/join" and request.method == "POST", f"{request.method} {request.url}")
    expect("application/json" in request.headers.get("content-type", ""), "the request is not marked as JSON")
    body = json.loads(request.post_data)
    wanted = {"name": "Rosa Diaz", "business": "Rosa's Cleaning", "trade": "Cleaning", "town": "Charlotte",
              "phone": "704-555-0142", "email": "rosa@example.com", "want": "found", "heard": "A member told me",
              "note": "Mornings are best.", "website": "", "items": ["M1", "M3", "M8"]}
    expect(body == wanted, f"sent {body}")
    expect(page.inner_text("#jn-done-tag") == "Request sent", f"the tag says {page.inner_text('#jn-done-tag')!r}")
    expect("N-1001" in page.inner_text("#jn-done-next"), "the confirmation does not show the request number")
    expect(page.inner_text("#jn-f-reach") == "704-555-0142 or rosa@example.com", f"reach line: {page.inner_text('#jn-f-reach')!r}")
    page.click("#jn-back")
    expect(page.input_value("#jn-name") == "", "a sent request was left in the form")
    expect(page.is_checked("#want-free") and page.inner_text("#jn-go") == "Join free", "the form did not go back to its start")
    page.context.close()


@check("when the relay fails, the form says so, the button works again and nothing typed is lost")
def relay_failure_is_survivable(site):
    for label, answer, wanted in (
        ("a 500 page", lambda r: r.fulfill(status=500, content_type="text/html", body="<h1>oops</h1>"),
         "We couldn’t send your request"),
        ("a refusal with a reason", lambda r: r.fulfill(status=429, content_type="application/json",
         body=json.dumps({"ok": False, "error": "Too many requests. Try again in a minute."})),
         "Too many requests. Try again in a minute."),
        ("no connection", lambda r: r.abort(), "We couldn’t send your request"),
    ):
        page = site.open("relay.html")
        page.route(f"{RELAY}/**", answer)
        fill_basics(page)
        page.click("#jn-go")
        page.wait_for_selector("#jn-err:not([hidden])", timeout=5000)
        expect(wanted in page.inner_text("#jn-err"), f"{label}: the message is {page.inner_text('#jn-err')!r}")
        expect(page.is_enabled("#jn-go") and page.inner_text("#jn-go") == "Join free", f"{label}: the button is stuck")
        expect(page.input_value("#jn-name") == "Rosa Diaz", f"{label}: the typed name was lost")
        expect(not page.is_visible("#jn-done"), f"{label}: a confirmation showed anyway")
        page.context.close()


@check("a second press while a request is on its way does not send it twice")
def no_double_send(site):
    page = site.open("relay.html")
    held = []
    page.route(f"{RELAY}/**", lambda route: held.append(route))   # the relay takes its time: nothing is answered yet
    fill_basics(page)
    page.click("#jn-go")
    page.wait_for_function("document.getElementById('jn-go').disabled", timeout=3000)
    expect(page.inner_text("#jn-go") == "Sending…", f"the waiting button says {page.inner_text('#jn-go')!r}")
    page.evaluate("document.getElementById('join-form').requestSubmit()")
    page.wait_for_timeout(300)
    expect(len(held) == 1, f"the request was sent {len(held)} times")
    held[0].fulfill(status=200, content_type="application/json", body='{"ok":true}')
    page.wait_for_selector("#jn-done:not([hidden])", timeout=5000)
    page.context.close()


@check("odd input is shown as text, never run as markup, and is sent unchanged")
def odd_input_is_only_text(site):
    page = site.open()
    fill_basics(page, name=ODD_NAME)
    page.fill("#jn-biz", ODD_BIZ)
    page.click("#jn-go")
    expect(page.inner_text("#jn-f-name") == ODD_NAME, f"name shown as {page.inner_text('#jn-f-name')!r}")
    expect(page.inner_text("#jn-f-biz") == ODD_BIZ, f"business shown as {page.inner_text('#jn-f-biz')!r}")
    expect(page.evaluate("document.querySelectorAll('#jn-done b, #jn-done script').length") == 0, "typed markup became elements")
    expect(page.evaluate("typeof window.pwned") == "undefined", "typed script ran")
    page.context.close()

    page = site.open("relay.html")
    got = []
    page.route(f"{RELAY}/**", lambda r: (got.append(json.loads(r.request.post_data)),
                                         r.fulfill(status=200, content_type="application/json", body='{"ok":true}')))
    fill_basics(page, name=ODD_NAME)
    page.fill("#jn-biz", ODD_BIZ)
    page.click("#jn-go")
    page.wait_for_selector("#jn-done:not([hidden])", timeout=5000)
    expect(got and got[0]["name"] == ODD_NAME and got[0]["business"] == ODD_BIZ, f"sent {got}")
    page.context.close()


@check("a very long unbroken business name does not push the confirmation off a phone screen")
def long_name_wraps(site):
    page = site.open(width=320, height=700)
    fill_basics(page)
    page.locator("#jn-biz").press_sequentially(LONG_BIZ + "x" * 60, delay=0)
    typed = page.input_value("#jn-biz")
    expect(len(typed) == 120, f"the field took {len(typed)} characters, not its limit of 120")
    page.click("#jn-go")
    expect(page.is_visible("#jn-done"), "no confirmation")
    expect(sideways(page) <= 0, f"the confirmation is {sideways(page)}px wider than the screen")
    page.context.close()


CHECKS = [
    loads_clean, no_sideways_scroll, headline_fits, works_without_javascript, pen_draws, pen_is_calm, phone_menu,
    split_tabs, choose_a_plan, choose_free_and_sponsor, needs_a_name, needs_a_way_to_reach,
    refuses_bad_contact_details, demo_sends_nothing, relay_gets_every_field, relay_failure_is_survivable,
    no_double_send, odd_input_is_only_text, long_name_wraps,
]


def shots(site, folder):
    folder = pathlib.Path(folder)
    folder.mkdir(parents=True, exist_ok=True)
    for name, width, height in (("desktop", 1280, 800), ("phone", 390, 780)):
        page = site.open(width=width, height=height)
        page.wait_for_timeout(4500)
        page.screenshot(path=str(folder / f"{name}-top.png"))
        page.screenshot(path=str(folder / f"{name}-full.png"), full_page=True)
        page.context.close()
    print(f"screenshots in {folder}")


def main(argv):
    opts = {"--font": None, "--shots": None, "--chrome": os.environ.get("CHROME")}
    args = list(argv)
    for flag in list(opts):
        if flag in args:
            i = args.index(flag)
            opts[flag] = args[i + 1]
            del args[i:i + 2]
    if args:
        sys.exit(__doc__)
    try:
        from playwright.sync_api import sync_playwright
    except ImportError:
        sys.exit("Playwright for Python is not installed: pip install playwright")

    chrome = opts["--chrome"] or ("/usr/bin/google-chrome" if os.path.exists("/usr/bin/google-chrome") else None)
    with tempfile.TemporaryDirectory() as tmp, sync_playwright() as pw:
        folder = pathlib.Path(tmp)
        (folder / "demo.html").write_text(B.render(local_font=opts["--font"], relay=""), encoding="utf-8")
        (folder / "relay.html").write_text(B.render(local_font=opts["--font"], relay=RELAY), encoding="utf-8")
        browser = pw.chromium.launch(executable_path=chrome, args=["--no-sandbox"]) if chrome else pw.chromium.launch()
        site = Site(browser, folder)
        for run in CHECKS:
            run(site)
        if opts["--shots"]:
            shots(site, opts["--shots"])
        browser.close()

    failed = [name for name, problem in results if problem]
    print(f"\n{len(results)} checks, {len(failed)} failed")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
