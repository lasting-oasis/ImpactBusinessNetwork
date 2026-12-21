#!/usr/bin/env python3
"""Check the built page in a real browser: the things only a rendered page can show.

Usage: python3 -I tests/check_page.py [--font <woff2>] [--three <three.min.js>] [--shots <dir>]
                                      [--only <part of a check's name>] [--chrome <path>]

Builds the page into a temporary folder twice: once as it is today, with the joining form as a
preview, and once with enrollment switched on and pointed at a pretend relay. It opens them in
Chrome through Playwright, prints one line per check and exits non-zero if any check fails. The
pretend relay and the font host are answered by the test itself.

The hero's 3D scene needs three.js r128, the same build the Solutions site loads. With --three
the page gets that local copy and nothing leaves the machine; without it the page fetches the
library from cdnjs, as a visitor's browser would.

Needs Playwright for Python and a Chrome or Chromium that can run WebGL. --chrome (or the
CHROME environment variable) names the browser to use; by default /usr/bin/google-chrome if it
exists, otherwise the one Playwright installed.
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
NAMES = {m[0]: f"{m[1]} {m[2]}".replace("'", "’") for m in D.MEMBERS}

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
        run.__name__ = fn.__name__
        return run
    return wrap


def expect(condition, message):
    if not condition:
        raise AssertionError(message)


class Site:
    """Opens the built pages in fresh browser contexts."""

    def __init__(self, browser, folder, three=None):
        self.browser, self.folder, self.three = browser, folder, three

    def open(self, page_name="today.html", width=1280, height=800, hold=True, block_3d=False, **context):
        """A page on the built file. hold gives it a moment to settle; block_3d makes the 3D library fail to load."""
        ctx = self.browser.new_context(viewport={"width": width, "height": height}, **context)
        # The published page links its font from Google. Answer that here so the checks run offline.
        ctx.route("**/fonts.googleapis.com/**", lambda r: r.fulfill(status=200, content_type="text/css", body=""))
        ctx.route("**/fonts.gstatic.com/**", lambda r: r.fulfill(status=200, body=""))
        if block_3d:
            ctx.route("**/three.min.js", lambda r: r.abort())
        elif self.three:
            ctx.route("**/three.min.js", lambda r: r.fulfill(path=self.three, content_type="application/javascript"))
        page = ctx.new_page()
        page.console_problems = []
        page.on("console", lambda m: page.console_problems.append(m.text) if m.type == "error" else None)
        page.on("pageerror", lambda e: page.console_problems.append(f"page error: {e}"))
        page.goto((self.folder / page_name).as_uri(), wait_until="load")
        if hold:
            page.wait_for_timeout(300)
        return page


def fill_basics(page, name=D.SAMPLE["name"], phone=D.SAMPLE["phone"], email=""):
    """Type a name and a way to reach them into the form of the copy that has enrollment switched on."""
    page.fill("#jn-name", name)
    page.fill("#jn-phone", phone)
    page.fill("#jn-email", email)


def sideways(page):
    return page.evaluate("document.documentElement.scrollWidth - document.documentElement.clientWidth")


# ---------- The hero scene ----------

def alive(page):
    """Wait until the 3D scene is drawing, then return what it reports about itself."""
    page.wait_for_function("window.__ibnNet && window.__ibnNet.state().live", timeout=15000)
    return scene(page)


def scene(page):
    return page.evaluate("window.__ibnNet.state()")


def show_scene(page):
    """Bring the scene to the middle of the screen, so a point on it can be clicked."""
    page.evaluate("document.getElementById('net-view').scrollIntoView({block: 'center', behavior: 'instant'})")
    page.wait_for_timeout(150)


def say(line, sender="", receiver=""):
    return D.SAY[line].replace("{from}", NAMES.get(sender, "")).replace("{to}", NAMES.get(receiver, ""))


def box_of(page, ident):
    return page.evaluate("(id) => { const r = document.getElementById(id).getBoundingClientRect(); return [r.left, r.top, r.right, r.bottom]; }", ident)


# Draws one frame and counts what is on it. box, if given, is [left, top, right, bottom] in page pixels.
INK = """(box) => {
  const gl = window.__ibnNet.frame(), r = gl.getBoundingClientRect(), k = gl.width / r.width;
  const copy = document.createElement('canvas'); copy.width = gl.width; copy.height = gl.height;
  const pen = copy.getContext('2d'); pen.drawImage(gl, 0, 0);
  const b = box ? [(box[0]-r.left)*k, (box[1]-r.top)*k, (box[2]-r.left)*k, (box[3]-r.top)*k] : [0, 0, gl.width, gl.height];
  const x0 = Math.max(0, Math.floor(b[0])), y0 = Math.max(0, Math.floor(b[1]));
  const w = Math.min(gl.width, Math.ceil(b[2])) - x0, h = Math.min(gl.height, Math.ceil(b[3])) - y0;
  const out = {dark: 0, white: 0, yellow: 0, any: 0};
  if (w <= 0 || h <= 0) return out;
  const d = pen.getImageData(x0, y0, w, h).data;
  for (let i = 0; i < d.length; i += 4) {
    if (d[i+3] < 200) continue;
    out.any++;
    const R = d[i], G = d[i+1], B = d[i+2];
    if (R < 45 && G < 45 && B < 45) out.dark++;
    else if (R > 232 && G > 232 && B > 232) out.white++;
    else if (R > 190 && G > 140 && B < 120) out.yellow++;
  }
  return out;
}"""


@check("the hero scene comes alive: a field of dots, dotted links, businesses and a ball")
def scene_is_live(site):
    page = site.open()
    state = alive(page)
    expect(page.evaluate("document.getElementById('net').classList.contains('is-live')"), "the hero is not marked live")
    expect(state["dots"] > 1500, f"only {state['dots']} dots in the field")
    expect(state["balls"] == 1, f"{state['balls']} balls at the start, not one")
    ink = page.evaluate(INK, None)
    expect(ink["dark"] > 15000, f"hardly any dots drawn: {ink}")
    expect(ink["white"] > 1200, f"hardly any links or businesses drawn: {ink}")
    expect(ink["yellow"] > 250, f"no ball drawn: {ink}")
    expect(not page.is_visible(".net-links"), "the flat drawing still shows under the 3D scene")
    expect(page.console_problems == [], f"console said: {page.console_problems[:3]}")
    page.context.close()


@check("on a wide screen the dots keep clear of the headline and the words under it")
def dots_clear_of_words(site):
    for width, height in ((1232, 760), (1280, 800), (1600, 900)):
        page = site.open(width=width, height=height)
        alive(page)
        page.wait_for_timeout(400)
        words, view = box_of(page, "hero-copy"), box_of(page, "net-view")
        expect(view[0] <= words[0] and view[1] <= words[1] and view[2] >= words[2] and view[3] >= words[3],
               f"{width}px wide: the scene is not behind the words, so there is nothing to keep clear")
        ink = page.evaluate(INK, words)
        expect(ink["any"] == 0, f"{width}px wide: {ink['any']} pixels of the scene are drawn under the words")
        around = page.evaluate(INK, None)
        expect(around["dark"] > 15000, f"{width}px wide: the field is missing: {around}")
        page.context.close()


@check("business labels never overlap each other, the words, the caption or the edge of the screen")
def labels_fit(site):
    for width, height in ((320, 640), (360, 740), (390, 780), (768, 900), (1024, 768), (1232, 760), (1280, 800), (1440, 900), (1920, 1000)):
        page = site.open(width=width, height=height)
        alive(page)
        boxes = page.evaluate("""[...document.querySelectorAll('#net-stage .tag')].filter(t => t.offsetWidth).map(t => {
            const r = t.getBoundingClientRect(); return [t.dataset.node, r.left, r.top, r.right, r.bottom]; })""")
        expect(len(boxes) == len(D.MEMBERS), f"{width}px wide: {len(boxes)} labels showing, not {len(D.MEMBERS)}")
        others = [["the words"] + box_of(page, "hero-copy"), ["the caption"] + box_of(page, "net-cap")]
        for i, a in enumerate(boxes):
            expect(a[1] >= 0 and a[3] <= width, f"{width}px wide: the {a[0]} label runs off the screen ({a[1]:.0f} to {a[3]:.0f})")
            for b in boxes[i + 1:] + others:
                apart = a[3] <= b[1] or b[3] <= a[1] or a[4] <= b[2] or b[4] <= a[2]
                expect(apart, f"{width}px wide: the {a[0]} label overlaps {b[0]}")
        page.context.close()


@check("each label sits beside its own business, not somewhere else on the picture")
def labels_stay_with_their_business(site):
    for width, height in ((390, 780), (1024, 768), (1280, 800)):
        page = site.open(width=width, height=height)
        state = alive(page)
        view = box_of(page, "net-view")
        boxes = page.evaluate("""Object.fromEntries([...document.querySelectorAll('#net-stage .tag')].filter(t => t.offsetWidth).map(t => {
            const r = t.getBoundingClientRect(); return [t.dataset.node, [r.left, r.top, r.right, r.bottom]]; }))""")
        for key, box in boxes.items():
            at = state["at"][key]
            x, y = view[0] + at["x"], view[1] + at["y"]
            gap = max(box[0] - x, x - box[2], box[1] - y, y - box[3], 0)
            expect(gap < at["r"] * 2.2 + 30, f"{width}px wide: the {key} label is {gap:.0f}px from its business")
        page.context.close()


@check("left alone, the scene passes its first job and writes it down")
def first_job_travels(site):
    page = site.open(width=820, height=700)
    alive(page)
    sender, receiver = D.STORY["from"], D.STORY["to"]
    expect(page.inner_text("#net-log") == say("sent", sender, receiver), f"the line under the scene reads {page.inner_text('#net-log')!r}")
    page.wait_for_function("Object.values(window.__ibnNet.state().got).some(n => n > 0)", timeout=20000)
    got = scene(page)["got"]
    expect(got[receiver] == 1 and sum(got.values()) == 1, f"the first job did not go to {receiver}: {got}")
    count = page.locator(f'.tag[data-node="{receiver}"] .tag-n')
    expect(count.is_visible() and count.inner_text() == "1", "the receiving business does not show its count")
    expect(page.inner_text("#net-status") == "", "a job nobody asked for was announced to screen readers")
    page.context.close()


@check("pressing a business sends a job to a neighbor, and one comes back")
def press_sends_and_returns(site):
    page = site.open(width=820, height=700)
    before = alive(page)
    me = D.MEMBERS[0][0]
    first = json.loads(page.evaluate("document.getElementById('net-data').textContent"))["members"][0]["loop"][0]
    expect(page.is_enabled(f'.tag[data-node="{me}"]'), "the label is still switched off")
    page.click(f'.tag[data-node="{me}"]')
    expect(scene(page)["jobs"] == 1, "no job set off")
    page.wait_for_function("document.getElementById('net-status').textContent === " + json.dumps(say("sent", me, first)), timeout=20000)
    expect(scene(page)["got"][first] > before["got"][first], "the neighbor's count did not go up")
    page.wait_for_function("document.getElementById('net-status').textContent === " + json.dumps(say("back", me)), timeout=40000)
    expect(page.inner_text("#net-log") == say("back", me), "the return is not written under the scene")
    expect(scene(page)["got"][me] >= before["got"][me] + 1, "the sender's own count did not go up when the job came back")
    page.wait_for_function("window.__ibnNet.state().jobs === 0", timeout=8000)
    page.context.close()


@check("a business can be pressed with the keyboard too")
def press_with_keyboard(site):
    page = site.open(width=820, height=700)
    alive(page)
    page.focus(f'.tag[data-node="{D.MEMBERS[1][0]}"]')
    page.keyboard.press("Enter")
    expect(scene(page)["jobs"] == 1, "Enter on a focused label set nothing off")
    page.context.close()


@check("tapping a business in the picture does the same as pressing its label")
def tap_the_picture(site):
    page = site.open(width=820, height=700)
    state = alive(page)
    show_scene(page)
    at = state["at"][D.MEMBERS[0][0]]
    view = box_of(page, "net-view")
    page.mouse.click(view[0] + at["x"], view[1] + at["y"] - 2)
    expect(scene(page)["jobs"] == 1, "tapping the business set no job off")
    me = D.MEMBERS[0][0]
    first = json.loads(page.evaluate("document.getElementById('net-data').textContent"))["members"][0]["loop"][0]
    page.wait_for_function("document.getElementById('net-status').textContent !== ''", timeout=20000)
    expect(page.inner_text("#net-status") == say("sent", me, first), f"the tap was taken for something else: {page.inner_text('#net-status')!r}")
    page.context.close()


@check("tapping the dots drops a new customer, who goes to the nearest business")
def tap_the_dots(site):
    page = site.open(width=820, height=700)
    alive(page)
    show_scene(page)
    spot = page.evaluate("""(() => { const st = window.__ibnNet.state(), c = document.querySelector('#net-view canvas'), r = c.getBoundingClientRect();
      for (let fy = 0.62; fy < 0.95; fy += 0.04) for (let fx = 0.08; fx < 0.95; fx += 0.05) {
        const x = r.left + fx * r.width, y = r.top + fy * r.height;
        if (document.elementFromPoint(x, y) !== c) continue;
        if (Object.values(st.at).every(n => Math.hypot(n.x - fx * r.width, n.y - fy * r.height) > 90)) return [x, y];
      } return null; })()""")
    expect(spot, "found no bare patch of dots to tap")
    page.mouse.click(spot[0], spot[1])
    state = scene(page)
    expect(state["jobs"] == 1 and state["balls"] == 2, f"no customer dropped: {state['jobs']} jobs, {state['balls']} balls")
    start = D.SAY["found"].split("{to}")[0]
    page.wait_for_function("document.getElementById('net-status').textContent.startsWith(" + json.dumps(start) + ")", timeout=30000)
    page.wait_for_function("window.__ibnNet.state().jobs === 0", timeout=8000)
    page.context.close()


@check("more presses than the scene can show are turned away, not queued for ever")
def presses_are_limited(site):
    page = site.open(width=820, height=700)
    alive(page)
    for member in D.MEMBERS[:6]:
        page.click(f'.tag[data-node="{member[0]}"]')
    jobs = scene(page)["jobs"]
    expect(1 <= jobs <= 3, f"{jobs} jobs in the air at once")
    page.context.close()


@check("under reduced motion the scene is one still picture that still answers a press")
def scene_is_calm(site):
    page = site.open(width=820, height=700, reduced_motion="reduce")
    state = alive(page)
    sender, receiver = D.STORY["from"], D.STORY["to"]
    expect(state["calm"] and not state["running"], "the scene is animating")
    page.wait_for_timeout(500)
    later = scene(page)
    expect(later["clock"] == state["clock"] and not later["running"], "time is passing in the scene")
    expect(state["got"][receiver] == 1, "the first job is not shown as already delivered")
    expect(page.inner_text("#net-log") == say("sent", sender, receiver), "the first job is not written down")
    ink = page.evaluate(INK, None)
    expect(ink["dark"] > 5000 and ink["white"] > 400 and ink["yellow"] > 100, f"the still picture is missing parts: {ink}")
    me = D.MEMBERS[0][0]
    page.click(f'.tag[data-node="{me}"]')
    after = scene(page)
    expect(after["got"][me] == state["got"][me] + 1, "the press did not bring a job back at once")
    expect(page.inner_text("#net-status") == say("back", me), f"announced {page.inner_text('#net-status')!r}")
    expect(not after["running"] and after["jobs"] == 0, "the press started an animation")
    page.context.close()


@check("turning reduced motion on while the page is open stills the scene, and turning it off starts it again")
def follows_a_change_of_mind(site):
    page = site.open(width=820, height=700)
    alive(page)
    page.click(f'.tag[data-node="{D.MEMBERS[0][0]}"]')
    expect(scene(page)["jobs"] == 1, "no job set off")
    page.emulate_media(reduced_motion="reduce")
    page.wait_for_function("!window.__ibnNet.state().running", timeout=5000)
    state = scene(page)
    expect(state["calm"], "the scene does not know motion was turned down")
    expect(state["jobs"] == 0 and state["balls"] == 1, f"the scene did not settle: {state['jobs']} jobs, {state['balls']} balls")
    ink = page.evaluate(INK, None)
    expect(ink["yellow"] > 100, f"the still picture has no ball in it: {ink}")
    page.emulate_media(reduced_motion="no-preference")
    page.wait_for_function("window.__ibnNet.state().running", timeout=5000)
    before = sum(scene(page)["got"].values())
    page.wait_for_function(f"Object.values(window.__ibnNet.state().got).reduce((a, b) => a + b, 0) > {before}", timeout=20000)
    page.context.close()


@check("the scene stops drawing when it is scrolled out of view and starts again on return")
def scene_pauses_out_of_view(site):
    page = site.open(width=820, height=700)
    alive(page)
    page.wait_for_function("window.__ibnNet.state().running", timeout=5000)
    page.evaluate("document.getElementById('join').scrollIntoView({behavior: 'instant'})")
    page.wait_for_function("!window.__ibnNet.state().running", timeout=5000)
    page.evaluate("window.scrollTo({top: 0, behavior: 'instant'})")
    page.wait_for_function("window.__ibnNet.state().running", timeout=5000)
    page.context.close()


@check("if the 3D library cannot load, the hero shows the flat drawing and the page still works")
def survives_without_3d(site):
    page = site.open(block_3d=True)
    broke = [m for m in page.console_problems if m.startswith("page error")]
    expect(broke == [], f"a script fell over: {broke[:2]}")
    expect(page.evaluate("typeof window.__ibnNet") == "undefined", "the scene started without its library")
    expect(page.is_visible(".net-links"), "the flat drawing is not showing")
    expect(page.locator("#net-view canvas").count() == 0, "an empty canvas was left on the page")
    tags = page.locator("#net-stage .tag")
    expect(tags.count() == len(D.MEMBERS) and tags.first.is_visible(), "the business labels are missing")
    expect(tags.first.is_disabled(), "a label can be pressed though nothing would happen")
    expect(not page.is_visible("#net-how"), "the caption still says to tap a business")
    page.click("#jn-go")
    expect(page.is_visible("#jn-done"), "the joining form stopped working")
    page.context.close()


# ---------- Loading and layout ----------

@check("loads with no console errors")
def loads_clean(site):
    page = site.open()
    alive(page)
    page.wait_for_timeout(600)
    expect(page.console_problems == [], f"console said: {page.console_problems[:3]}")
    page.context.close()


@check("no sideways scrolling from a 320 pixel phone to a 1440 pixel desktop")
def no_sideways_scroll(site):
    for width in (320, 390, 768, 1024, 1100, 1280, 1440):
        page = site.open(width=width)
        alive(page)
        expect(sideways(page) <= 0, f"{width}px wide: the page is {sideways(page)}px wider than the screen")
        head = page.evaluate("""(() => { const h = document.querySelector('.head-in'); return h.scrollWidth - h.clientWidth; })()""")
        expect(head <= 0, f"{width}px wide: the header's contents are {head}px too wide for it")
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


@check("with JavaScript off, every section, every mark and the form's note can still be read")
def works_without_javascript(site):
    page = site.open(java_script_enabled=False)
    expect(page.is_visible(".hero h1"), "the headline is hidden")
    expect(page.is_visible(".net-links"), "the flat drawing of the neighborhood is not showing")
    tags = page.locator("#net-stage .tag")
    expect(tags.count() == len(D.MEMBERS) and tags.first.is_visible() and tags.first.is_disabled(), "the business labels are wrong")
    for sid in ("network", "learn", "levels", "count", "free", "fund", "partners", "join"):
        expect(page.is_visible(f"#{sid} h2"), f"the {sid} section's heading is hidden")
    for key, *_ in D.LEVELS:
        expect(page.is_visible(f"#level-{key}"), f"the {key} level is hidden")
    marks = page.locator("[data-mark]")
    shown = sum(1 for i in range(marks.count()) if marks.nth(i).is_visible())
    expect(shown == marks.count() and shown >= 20, f"{shown} of {marks.count()} marks are showing")
    expect(page.is_visible("#notice"), "the notice that the network has not opened is hidden")
    expect(page.is_visible("#join noscript p"), "no note about JavaScript")
    page.context.close()


# Bold faces most computers already have. The page borrows one for headlines until its own typeface arrives.
STAND_INS = ["Arial Bold", "Helvetica Neue Bold", "Roboto Bold", "Liberation Sans Bold"]


@check("before the typeface arrives, the headline still keeps to its column on a wide screen")
def headline_holds_its_place(site):
    page = site.open("nofont.html")
    alive(page)
    words, stage = box_of(page, "hero-copy"), box_of(page, "net-stage")
    fits = words[2] <= stage[0] - 24
    have = page.evaluate("""(names) => new FontFace('probe', names.map(n => `local("${n}")`).join(','))
        .load().then(() => true, () => false)""", STAND_INS)
    if not fits and not have:
        print("      (none of the stand-in typefaces is installed here, so this could not be judged)")
    else:
        expect(fits, f"the words run to {words[2]:.0f}px and the neighborhood starts at {stage[0]:.0f}px")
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
    last = page.locator("#menu a").last
    last.scroll_into_view_if_needed()
    box = last.bounding_box()
    expect(box and box["y"] + box["height"] <= 780, "the last menu link cannot be reached on a phone")
    page.click('#menu a[href="#levels"]')
    expect(not page.is_visible("#menu"), "the menu stayed open after choosing a link")
    expect(page.evaluate("location.hash") == "#levels", "the link did not go to the levels")
    page.context.close()


# ---------- Where each dollar goes ----------

# ---------- Choosing a plan ----------

@check("the hero's own button goes to the joining form, with the scene running behind it")
def hero_buttons_work(site):
    page = site.open()
    alive(page)
    page.click('#hero-copy a[href="#join"]')
    page.wait_for_timeout(900)
    expect(page.evaluate("location.hash") == "#join", "the hero's button did not go to the form")
    top = page.evaluate("document.getElementById('join').getBoundingClientRect().top")
    expect(0 <= top < 400, f"the joining section is at {top:.0f}px, not at the top of the screen")
    expect(scene(page)["jobs"] == 0, "pressing the button also tapped the scene")
    page.context.close()


@check("every mark can be read, on a phone and on a desktop, and only what exists today is solid")
def marks_show(site):
    for width in (320, 1280):
        page = site.open(width=width)
        marks = page.evaluate("""[...document.querySelectorAll('[data-mark]')].map(m => { const r = m.getBoundingClientRect();
            return [m.dataset.mark, m.textContent, r.width, r.height, r.left, r.right, getComputedStyle(m).borderTopStyle]; })""")
        expect(len(marks) >= 20, f"{width}px wide: only {len(marks)} marks on the page")
        for key, words, w, h, left, right, border in marks:
            expect(w > 40 and h > 12, f"{width}px wide: the mark {words!r} is {w:.0f} by {h:.0f}px")
            expect(left >= 0 and right <= width, f"{width}px wide: the mark {words!r} runs off the screen")
            expect((border == "solid") == (key == "now"), f"{width}px wide: the mark {words!r} is drawn {border}")
        page.context.close()


@check("nothing is ticked for the visitor, and each choice is ticked on its own")
def nothing_is_ticked(site):
    page = site.open()
    boxes = page.locator('#join-form input[type="checkbox"]')
    expect(boxes.count() == len(D.CONSENTS) + len(D.WAITLISTS), f"{boxes.count()} tick boxes on the form")
    expect(page.evaluate("[...document.querySelectorAll('#join-form input[type=checkbox]')].every(b => !b.checked)"),
           "a box is ticked before the visitor has chosen anything")
    page.click('label[for="ok-directory"]')
    ticked = page.evaluate("[...document.querySelectorAll('#join-form input[type=checkbox]')].filter(b => b.checked).map(b => b.id)")
    expect(ticked == ["ok-directory"], f"ticking the directory box left these ticked: {ticked}")
    page.focus("#wait-run")
    page.keyboard.press("Space")
    expect(page.is_checked("#wait-run"), "a box cannot be ticked from the keyboard")
    page.context.close()


# ---------- The form's questions ----------

@check("an empty request asks for a name and puts the cursor there")
def needs_a_name(site):
    page = site.open("relay.html")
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
    page = site.open("relay.html")
    page.fill("#jn-name", D.SAMPLE["name"])
    page.click("#jn-go")
    expect(page.is_visible("#jn-reach-err"), "no message asking for a phone number or an email")
    expect(page.evaluate("document.activeElement.id") == "jn-phone", "the cursor is not in the phone field")
    expect(not page.is_visible("#jn-done"), "a confirmation showed with no way to reach the person")
    page.fill("#jn-email", "rosa@example.com")
    expect(not page.is_visible("#jn-reach-err"), "the message stayed after an email was typed")
    page.context.close()


@check("a phone number that is too short and a malformed email are each refused")
def refuses_bad_contact_details(site):
    page = site.open("relay.html")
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

@check("before enrollment exists the form holds a made-up member that cannot be typed over, and it sends and saves nothing")
def preview_sends_nothing(site):
    page = site.open()
    sent = []
    page.on("request", lambda r: sent.append(r.url) if r.method != "GET" else None)
    expect(page.is_visible("#join-preview") and "made up" in page.inner_text("#join-preview"), "no note that the details are made up")
    expect(page.is_visible("#jn-sample"), "no note beside the fields that they are made up")
    expect(page.inner_text("#jn-go") == "Try the preview", f"the button says {page.inner_text('#jn-go')!r}")
    held = {"jn-name": D.SAMPLE["name"], "jn-biz": D.SAMPLE["business"].replace("'", "’"), "jn-town": D.SAMPLE["town"],
            "jn-phone": D.SAMPLE["phone"], "jn-email": D.SAMPLE["email"]}
    for ident, value in held.items():
        expect(page.input_value(f"#{ident}") == value, f"{ident} holds {page.input_value('#' + ident)!r}")
        page.focus(f"#{ident}")
        page.keyboard.type("my own details")
        page.keyboard.press("Backspace")
        expect(page.input_value(f"#{ident}") == value, f"{ident} could be typed over: {page.input_value('#' + ident)!r}")
    expect(page.is_disabled("#jn-trade"), "the trade can be changed")
    expect(page.evaluate("document.getElementById('jn-trade').value") == D.SAMPLE["trade"], "the trade is not the sample's")
    page.check("#ok-directory")
    page.check("#wait-growing")
    page.click("#jn-go")
    expect(page.is_visible("#jn-done"), "nothing came back")
    expect(not page.is_visible("#join-form"), "the form is still showing beside what came back")
    expect(page.inner_text("#jn-done-tag") == "Preview only", f"the tag says {page.inner_text('#jn-done-tag')!r}")
    expect(page.inner_text("#jn-done-h") == "Nothing was sent, and you are not a member", f"heading: {page.inner_text('#jn-done-h')!r}")
    following = page.inner_text("#jn-done-next")
    expect("not open" in following and "made up" in following, f"under the heading: {following!r}")
    said = page.inner_text("#jn-done")
    expect("We’ll" not in said and "Request sent" not in said, "the preview reads as if a request went through")
    expect(page.inner_text("#jn-f-name") == D.SAMPLE["name"], f"name read back as {page.inner_text('#jn-f-name')!r}")
    expect(page.inner_text("#jn-f-biz") == held["jn-biz"], "the business name is not read back")
    expect(page.inner_text("#jn-f-reach") == f"{D.SAMPLE['phone']} or {D.SAMPLE['email']}", f"reach line: {page.inner_text('#jn-f-reach')!r}")
    expect("you" not in page.inner_text("#jn-f-reach-dt").lower(), "the reach line speaks as if the details were the visitor's")
    expect(page.inner_text("#jn-f-choices") == f"{D.CONSENTS[0][1]}. {D.WAITLISTS[0][1]}.",
           f"choices read back as {page.inner_text('#jn-f-choices')!r}")
    expect(page.evaluate("document.activeElement.id") == "jn-done-h", "focus did not move to what came back")
    expect(sent == [], f"something was sent: {sent}")
    kept = page.evaluate("(() => { try { return localStorage.length + sessionStorage.length + document.cookie.length; } catch (e) { return 0; } })()")
    expect(kept == 0, "the preview saved something in the browser")
    page.click("#jn-back")
    expect(page.is_visible("#join-form") and not page.is_visible("#jn-done"), "Back to the form did not bring the form back")
    expect(page.input_value("#jn-name") == D.SAMPLE["name"], "the sample was lost")
    expect(page.is_checked("#ok-directory") and page.is_checked("#wait-growing"), "the ticked boxes were lost")
    page.context.close()


@check("with enrollment open, the request is posted to /join with each consent exactly as ticked")
def relay_gets_every_field(site):
    page = site.open("relay.html")
    got = []

    def answer(route):
        got.append(route.request)
        route.fulfill(status=200, content_type="application/json", body=json.dumps({"ok": True, "id": "N-1001"}))

    page.route(f"{RELAY}/**", answer)
    expect(not page.is_visible("#join-preview"), "the preview note shows though enrollment is open")
    expect("preview" not in page.inner_text("body").lower(), "the page still calls something a preview")
    expect(page.inner_text("#jn-go") == "Join free", f"the button says {page.inner_text('#jn-go')!r}")
    empty = page.evaluate("['jn-name','jn-biz','jn-town','jn-phone','jn-email'].every(i => { const f = document.getElementById(i); return f.value === '' && !f.readOnly; })")
    expect(empty and page.is_enabled("#jn-trade"), "the open form is not empty and ready to type in")
    expect("made up" not in page.inner_text("#join").lower(), "the open form still talks about made-up details")
    fill_basics(page, email="rosa@example.com")
    page.fill("#jn-biz", "Rosa's Cleaning")
    page.select_option("#jn-trade", label="Cleaning")
    page.fill("#jn-town", "Anytown")
    page.check("#ok-referrals")
    page.check("#wait-run")
    page.click("#jn-go")
    page.wait_for_selector("#jn-done:not([hidden])", timeout=5000)
    expect(len(got) == 1, f"{len(got)} requests were sent")
    request = got[0]
    expect(request.url == f"{RELAY}/join" and request.method == "POST", f"{request.method} {request.url}")
    expect("application/json" in request.headers.get("content-type", ""), "the request is not marked as JSON")
    body = json.loads(request.post_data)
    wanted = {"name": D.SAMPLE["name"], "business": "Rosa's Cleaning", "trade": "Cleaning", "town": "Anytown",
              "phone": D.SAMPLE["phone"], "email": "rosa@example.com", "directory": False, "referrals": True,
              "waitlist": ["run"], "website": ""}
    expect(body == wanted, f"sent {body}")
    expect(page.inner_text("#jn-done-tag") == "Request sent", f"the tag says {page.inner_text('#jn-done-tag')!r}")
    expect(page.inner_text("#jn-done-h") == "You asked to join", f"heading: {page.inner_text('#jn-done-h')!r}")
    expect("N-1001" in page.inner_text("#jn-done-next"), "the confirmation does not show the request number")
    expect(page.inner_text("#jn-f-reach") == f"{D.SAMPLE['phone']} or rosa@example.com", f"reach line: {page.inner_text('#jn-f-reach')!r}")
    expect(page.inner_text("#jn-f-choices") == f"{D.CONSENTS[1][1]}. {D.WAITLISTS[1][1]}.",
           f"choices read back as {page.inner_text('#jn-f-choices')!r}")
    page.click("#jn-back")
    expect(page.input_value("#jn-name") == "", "a sent request was left in the form")
    expect(page.evaluate("[...document.querySelectorAll('#join-form input[type=checkbox]')].every(b => !b.checked)"),
           "a sent request left its boxes ticked")
    expect(page.inner_text("#jn-go") == "Join free", "the form did not go back to its start")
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
        expect(page.input_value("#jn-name") == D.SAMPLE["name"], f"{label}: the typed name was lost")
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
    page = site.open("relay.html")
    got = []
    page.route(f"{RELAY}/**", lambda r: (got.append(json.loads(r.request.post_data)),
                                         r.fulfill(status=200, content_type="application/json", body='{"ok":true}')))
    fill_basics(page, name=ODD_NAME)
    page.fill("#jn-biz", ODD_BIZ)
    page.click("#jn-go")
    page.wait_for_selector("#jn-done:not([hidden])", timeout=5000)
    expect(page.inner_text("#jn-f-name") == ODD_NAME, f"name shown as {page.inner_text('#jn-f-name')!r}")
    expect(page.inner_text("#jn-f-biz") == ODD_BIZ, f"business shown as {page.inner_text('#jn-f-biz')!r}")
    expect(page.inner_text("#jn-f-choices") == "None ticked.", f"with no box ticked, choices read {page.inner_text('#jn-f-choices')!r}")
    expect(page.evaluate("document.querySelectorAll('#jn-done b, #jn-done script').length") == 0, "typed markup became elements")
    expect(page.evaluate("typeof window.pwned") == "undefined", "typed script ran")
    expect(got and got[0]["name"] == ODD_NAME and got[0]["business"] == ODD_BIZ, f"sent {got}")
    page.context.close()


@check("a very long unbroken business name does not push the confirmation off a phone screen")
def long_name_wraps(site):
    page = site.open("relay.html", width=320, height=700)
    page.route(f"{RELAY}/**", lambda r: r.fulfill(status=200, content_type="application/json", body='{"ok":true}'))
    fill_basics(page)
    page.locator("#jn-biz").press_sequentially(LONG_BIZ + "x" * 60, delay=0)
    typed = page.input_value("#jn-biz")
    expect(len(typed) == 120, f"the field took {len(typed)} characters, not its limit of 120")
    page.click("#jn-go")
    page.wait_for_selector("#jn-done:not([hidden])", timeout=5000)
    expect(sideways(page) <= 0, f"the confirmation is {sideways(page)}px wider than the screen")
    page.context.close()


@check("the example statement keeps leads, jobs, verified payments and self-reported revenue apart, on a phone too")
def statement_keeps_them_apart(site):
    for width in (320, 1280):
        page = site.open(width=width)
        rows = page.evaluate("""[...document.querySelectorAll('#statement [data-kind]')].map(r => {
            const how = r.querySelector('.how'), box = r.getBoundingClientRect(), chip = how.getBoundingClientRect();
            return [r.dataset.kind, how.textContent, r.textContent.includes('$'), chip.width, chip.left >= box.left - 1 && chip.right <= box.right + 1,
                    getComputedStyle(how).borderTopStyle, getComputedStyle(how).backgroundColor]; })""")
        expect([r[0] for r in rows] == [(line[5] or "lead") for line in D.STATEMENT["lines"]], f"{width}px: the lines are {[r[0] for r in rows]}")
        for kind, words, has_money, chip_width, inside, border, fill in rows:
            expect(chip_width > 40 and inside, f"{width}px: the label {words!r} does not fit its line")
            expect(has_money == (kind != "lead"), f"{width}px: a {kind} line {'shows' if has_money else 'lacks'} dollars")
        looks = {r[0]: (r[5], r[6]) for r in rows}
        expect(len(set(looks.values())) == len(looks), f"{width}px: two kinds of line look the same: {looks}")
        expect(looks["said"][0] == "dashed", f"{width}px: a self-reported amount is drawn {looks['said'][0]}, like a verified one")
        lead = page.locator('#statement [data-kind="lead"]')
        expect("No job yet" in lead.inner_text() and "call log" in lead.inner_text(), f"{width}px: the call-log line reads {lead.inner_text()!r}")
        for ident in ("st-fee", "st-leads", "st-jobs", "st-verified", "st-said"):
            expect(page.is_visible(f"#{ident}"), f"{width}px: the total {ident} is not showing")
        slip = page.evaluate("(() => { const s = document.getElementById('statement'); return s.scrollWidth - s.clientWidth; })()")
        expect(slip <= 0 and sideways(page) <= 0, f"{width}px: the statement is too wide for the screen")
        kinds = page.locator("#proof-kinds li")
        expect(kinds.count() == len(D.PROOF) and all(kinds.nth(i).is_visible() for i in range(kinds.count())), f"{width}px: the four kinds are not all showing")
        page.context.close()


@check("the footer shows only configured contact details and all three sites")
def footer_has_no_placeholders(site):
    page = site.open()
    words = page.inner_text("footer")
    expect("to be added" not in words and "[" not in words, "the footer still shows a contact placeholder")
    contacts = [value.strip() for value in D.CONTACT.values() if value.strip()]
    expect(("Contact" in words) == bool(contacts), "contact column does not match configuration")
    expect(sorted(page.locator("footer #contact dd a").all_inner_texts()) == sorted(contacts),
           "the footer does not show the configured contact links")
    for site_name in ("Research", "Solutions", "Network"):
        expect(site_name in words, f"the footer is missing {site_name}")
    tops = page.evaluate("[...document.querySelectorAll('footer .wrap > div')].map(d => Math.round(d.getBoundingClientRect().top))")
    expect(len(tops) == 3 + bool(contacts) and len(set(tops)) == 1, f"the footer's columns sit at {tops}")
    widths = page.evaluate("(() => { const w = document.querySelector('footer .wrap'), last = [...w.querySelectorAll(':scope > div')].pop().getBoundingClientRect(), box = w.getBoundingClientRect(); return [Math.round(box.right - last.right), Math.round(box.width)]; })()")
    expect(widths[0] < widths[1] * 0.12, f"an empty column is left where the contact details were ({widths[0]}px of {widths[1]}px)")
    page.context.close()


CHECKS = [
    loads_clean, no_sideways_scroll, headline_fits, headline_holds_its_place, works_without_javascript, survives_without_3d,
    scene_is_live, dots_clear_of_words, labels_fit, labels_stay_with_their_business, first_job_travels,
    press_sends_and_returns, press_with_keyboard, tap_the_picture, tap_the_dots, presses_are_limited,
    scene_is_calm, follows_a_change_of_mind, scene_pauses_out_of_view,
    phone_menu, hero_buttons_work, marks_show, nothing_is_ticked,
    needs_a_name, needs_a_way_to_reach, refuses_bad_contact_details, preview_sends_nothing, relay_gets_every_field,
    relay_failure_is_survivable, no_double_send, odd_input_is_only_text, long_name_wraps,
    statement_keeps_them_apart, footer_has_no_placeholders,
]


def shots(site, folder):
    folder = pathlib.Path(folder)
    folder.mkdir(parents=True, exist_ok=True)
    for name, width, height in (("desktop", 1280, 800), ("phone", 390, 780)):
        page = site.open(width=width, height=height)
        alive(page)
        page.wait_for_timeout(2600)
        page.screenshot(path=str(folder / f"{name}-top.png"))
        page.screenshot(path=str(folder / f"{name}-full.png"), full_page=True)
        page.context.close()
    print(f"screenshots in {folder}")


def main(argv):
    opts = {"--font": None, "--three": None, "--shots": None, "--only": None, "--chrome": os.environ.get("CHROME")}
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
    wanted = [c for c in CHECKS if not opts["--only"] or opts["--only"] in c.__name__]
    with tempfile.TemporaryDirectory() as tmp, sync_playwright() as pw:
        folder = pathlib.Path(tmp)
        (folder / "today.html").write_text(B.render(local_font=opts["--font"], relay=""), encoding="utf-8")
        (folder / "relay.html").write_text(B.render(local_font=opts["--font"], relay=RELAY), encoding="utf-8")
        (folder / "nofont.html").write_text(B.render(relay=""), encoding="utf-8")   # as it is before the typeface loads
        browser = pw.chromium.launch(executable_path=chrome, args=["--no-sandbox"]) if chrome else pw.chromium.launch()
        site = Site(browser, folder, opts["--three"])
        for run in wanted:
            run(site)
        if opts["--shots"]:
            shots(site, opts["--shots"])
        browser.close()

    failed = [name for name, problem in results if problem]
    print(f"\n{len(results)} checks, {len(failed)} failed")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
