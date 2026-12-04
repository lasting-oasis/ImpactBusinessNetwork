# Impact Business Network Site v0 Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Build the first Impact Business Network page: the brand look, free membership and three paid plans, the open price split, the newcomer fund and a join form.

**Architecture:** A dependency-free Python build turns `src/data.py` (content) and `src/shell.html` (layout, styles, script) into one `index.html`, the same shape as the Solutions repo. Pure helpers do the money math and draw the hero figure, so both are unit-tested without a browser. A separate browser check covers what only a rendered page can show.

**Tech Stack:** Python 3.9+ standard library (`unittest`), HTML, CSS, plain JavaScript. Browser checks use Playwright for Python with a local Chrome.

**Spec:** `docs/superpowers/specs/2026-12-03-impact-business-network-design.md`

> **Since this plan was carried out:** the look and the hero changed twice after review. The hero figure
> this plan describes (`src/figure.py`, an annotated phone-book page) is gone. The hero is now a three.js
> scene (`src/network.js`, with `src/scene.py` preparing its data), and the page is the blue edition. The
> design document's "Look" section describes what is built; the tasks below are kept as the record of
> version 0's first pass.
>
> **The model this plan built was replaced the same day.** The three paid plans, their prices, the split
> and the money math (`src/calc.py`) are withdrawn. The plan that replaced the page is
> `2026-12-03-network-first-redesign.md`, and the design document describes the current model.

## Global Constraints

- Build and unit tests use the Python standard library only. Run with `python3 -I`.
- Sell only services that exist in the Solutions catalog, under the same IDs (M1 to M12).
- While `DRAFT` is true, every price and percentage on the page carries a draft mark, and a notice says so.
- Invented content (hero listings, the statement) is labeled as an example. No real business is named.
- Brand tokens are the Solutions ones, unchanged: `--paper:#FFDB1F`, `--paper-shade:#F1C900`, `--ink:#000000`, `--ink-soft:#3F3700`, `--sheet:#FFFFFF`, `--pen:#1838B4`, `--bad:#A30D0D`; font Bricolage Grotesque.
- Copy: sentence case, plain verbs, no all-caps labels, no arrows appended to links. A button names what it does and keeps that name through the flow.
- No wording that offers loans, cash funding, rankings or results.
- Only one automatic animation: the pen marks in the hero. It must be off under `prefers-reduced-motion`.

## Review Focus

- A 320px-wide phone: no sideways scrolling anywhere on the page. (Task 5)
- Reduced motion: every pen mark is fully drawn from the start. (Task 5)
- The relay is down or answers with an error: the form says so, the button works again and typed details are kept. (Task 5)
- Odd input, such as a very long business name, quotes, angle brackets or accented letters: shown as text, never run as markup, and sent unchanged. (Task 5)
- JavaScript is off: all three plans' splits are readable and the form explains that it needs JavaScript. (Task 4)

---

### Task 1: Money math

**Files:**
- Create: `src/calc.py`
- Test: `tests/test_calc.py`

**Interfaces:**
- Produces: `split_dollars(price: int, shares: list[int]) -> list[int]`, `separately(ids: list[int], monthly: list[tuple]) -> int`, `tier_services(tiers: list[tuple], key: str) -> list[int]`, `money(n: int) -> str`

- [ ] **Step 1: Write the failing tests**

```python
def test_split_adds_up_to_the_price(self):
    self.assertEqual(sum(split_dollars(190, [70, 15, 10, 5])), 190)

def test_split_gives_leftover_dollars_to_the_largest_remainders_first_listed_first(self):
    self.assertEqual(split_dollars(190, [70, 15, 10, 5]), [133, 29, 19, 9])

def test_split_rejects_shares_that_do_not_total_100(self):
    with self.assertRaises(ValueError):
        split_dollars(190, [70, 15, 10])

def test_separately_adds_starter_prices(self):
    self.assertEqual(separately([1, 3, 8], MONTHLY), 225)

def test_tier_services_include_every_lower_tier(self):
    self.assertEqual(tier_services(TIERS, "growing"), [1, 3, 8, 4, 7, 12])

def test_money_formats_with_thousands_separator(self):
    self.assertEqual(money(1250), "$1,250")
```

- [ ] **Step 2: Run `python3 -I -m unittest discover -s tests -p "test_calc.py" -v`; expect failures from the missing module**
- [ ] **Step 3: Implement the four functions in `src/calc.py`** (largest-remainder rounding; ties go to the earlier row)
- [ ] **Step 4: Run the tests again; expect all to pass**
- [ ] **Step 5: Commit**

### Task 2: Content and its rules

**Files:**
- Create: `src/data.py`
- Test: `tests/test_data.py`

**Interfaces:**
- Consumes: `calc.separately`, `calc.tier_services`
- Produces: `AS_OF`, `DRAFT`, `SOLUTIONS_URL`, `SITE_URL`, `RELAY_URL`, `MONTHLY` rows `(id, name, low, high, what_you_get)`, `FREE_GETS`, `TIERS` rows `(key, name, price, adds_ids, pitch)`, `SPLIT` rows `(key, label, percent, pays_for)`, `FUND`, `COUNT_STEPS`, `RULES`, `CUT`, `INSTEAD`, `TRADES`, `HEARD`, `LISTINGS`, `STATEMENT`

- [ ] **Step 1: Write the failing tests**: every tier's added IDs exist in `MONTHLY` and no ID appears in two tiers; prices rise tier by tier; each price is above zero and below `separately()` of all its services; `SPLIT` percentages total 100; `MONTHLY` holds IDs 1 to 12 with `low < high`; `RELAY_URL` is empty or starts with `https://`
- [ ] **Step 2: Run them; expect failures from the missing module**
- [ ] **Step 3: Write `src/data.py`** with the values in the spec's table of calls; `MONTHLY` copied from the Solutions `data.py` as of November 27, 2026
- [ ] **Step 4: Run the tests; expect all to pass**
- [ ] **Step 5: Commit**

### Task 3: The annotated phone-book page

**Files:**
- Create: `src/figure.py`
- Test: `tests/test_figure.py`

**Interfaces:**
- Consumes: `data.LISTINGS` rows `(category, [(name, number), ...])`
- Produces: `page_svg(listings: list[tuple], story: dict) -> str`, where `story` names the listing that refers (`"from"`), the one referred to (`"to"`) and the tally count (`"count"`)

- [ ] **Step 1: Write the failing tests**: the SVG has `role="img"` and an `aria-labelledby` pointing at a `<title>` inside it; every listing name appears once; every phone number matches `555-01\d\d`; there is one `class="mark oval"` per circled listing, one `class="mark arrow"`, and `count` tally strokes with the fifth drawn as a slash; each mark carries a `--i` order so the page can draw them in sequence; a `story` naming an unknown listing raises `ValueError`
- [ ] **Step 2: Run them; expect failures from the missing module**
- [ ] **Step 3: Implement `page_svg`**: fixed `viewBox`, rows laid out from the data, mark paths computed from row positions
- [ ] **Step 4: Run the tests; expect all to pass**
- [ ] **Step 5: Commit**

### Task 4: Page assembly

**Files:**
- Create: `src/build.py`, `src/shell.html`, `index.html` (built)
- Test: `tests/test_build.py`

**Interfaces:**
- Consumes: everything from Tasks 1 to 3
- Produces: `render(local_font: str | None = None, relay: str | None = None, draft: bool | None = None) -> str`, `build(out_dir: str, local_font: str | None = None) -> None`; command line `python3 -I src/build.py <out_dir> [--local-font <woff2>]`
- Page hooks used by Task 5: sections `#count`, `#plans`, `#math`, `#fund`, `#join`; plan buttons `[data-choose="<tier key>"]`; split tabs `[data-split="<tier key>"]` with `aria-pressed`; split panels `#split-<tier key>`; form `#join-form` with fields `#jn-name`, `#jn-biz`, `#jn-trade`, `#jn-town`, `#jn-phone`, `#jn-email`, `#jn-heard`, `#jn-note`, radios `name="want"`, honeypot `#jn-web`, submit `#jn-go`, error `#jn-err`, confirmation `#jn-done`

- [ ] **Step 1: Write the failing tests**: no `{{` left in the output; each tier's name and formatted price appear; each plan service links to `SOLUTIONS_URL + "#m<id>"`; all three `#split-…` panels exist in the markup with amounts that sum to the tier price; every `href="#x"` has a matching `id="x"`; with `draft=True` the notice and at least one `class="draft"` mark exist, with `draft=False` neither does; with no `relay` the form has `data-relay=""` and the demo notice, with a relay it has the URL and no demo notice; `--local-font` embeds an `@font-face` and drops the Google Fonts link; a `<noscript>` note sits inside `#join`; the page holds no `http://` links and no script tag with a `src`
- [ ] **Step 2: Run them; expect failures from the missing module**
- [ ] **Step 3: Write `src/shell.html` and `src/build.py`**
- [ ] **Step 4: Run the whole suite, `python3 -I -m unittest discover -s tests -v`; expect all to pass**
- [ ] **Step 5: Build `index.html` and commit**

### Task 5: Page behavior in a browser

**Files:**
- Create: `tests/check_page.py`
- Modify: `src/shell.html`

**Interfaces:**
- Consumes: the page hooks listed in Task 4
- Produces: `python3 -I tests/check_page.py [--font <woff2>] [--shots <dir>]`, which builds preview pages into a temporary folder, prints one line per check and exits non-zero on any failure

- [ ] **Step 1: Write the checks, each failing first**: no console errors on load; no sideways scroll at 320, 390 and 1280 pixels wide; pressing a split tab shows that plan's panel only and sets `aria-pressed`; a plan's "Choose" button moves to the form with that plan selected; submitting empty shows the name error and focuses the name field; a request needs a phone number or an email; in demo mode a valid request shows the demo confirmation and sends nothing; with a relay the POST to `/join` carries `name`, `business`, `trade`, `town`, `phone`, `email`, `want`, `heard`, `note`, `website` and `items`, and a 500 answer shows the error, re-enables the button and keeps the typed name; a business name of `<b>O'Brien & "Sons"</b>` appears as text in the confirmation; under reduced motion every `.mark` has no running animation and is fully drawn
- [ ] **Step 2: Run them against the page; expect the behavior checks to fail**
- [ ] **Step 3: Add the script to `src/shell.html`**
- [ ] **Step 4: Run the checks and the unit suite; expect all to pass**
- [ ] **Step 5: Review screenshots at 390 and 1280 pixels wide, fix what they show, re-run, commit**
