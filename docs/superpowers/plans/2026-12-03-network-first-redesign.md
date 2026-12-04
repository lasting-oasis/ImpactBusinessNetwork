# Network-first page redesign: implementation plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this
> plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Rebuild the Impact Business Network page around the approved model (network first,
free education, three levels) as a preview that publishes nothing live.

**Architecture:** Same as today: `src/build.py` fills `src/shell.html` from `src/data.py` and
writes one `index.html`. The plan content (plans, prices, split) and its money math are removed.
A small set of status marks, defined once in `data.py`, is attached to every planned item.
The joining form has two states driven by `RELAY_URL`: empty means preview, set means open.

**Tech stack:** Python 3 standard library, plain HTML, CSS and JavaScript, three.js r128 (hero
scene, unchanged), Playwright for Python for browser checks.

**Spec:** `docs/superpowers/specs/2026-12-03-impact-business-network-design.md`

## Global constraints

- Work on the `network-first` branch. Nothing is merged to `main`, and nothing is published live.
- Do not touch Impact Business Solutions: its repository, catalog, bot, sheet or relay.
- Do not invent the pilot area, the enrollment destination or contact details. `RELAY_URL` stays empty.
- No dollar amount on the page outside the example statement. No percentage anywhere.
- The words "guarantee" and "unlimited" never appear. No loan or cash-funding wording; the only
  allowed mention of lenders is in the list of professional partner kinds.
- Every planned item carries a mark from `data.MARKS`.
- House copy rules stay: plain words, sentence case, typographic apostrophes, no arrows.
- The hero scene (`src/network.js`, `src/scene.py`) is not changed.

## Review focus

1. A visitor tries the preview form and reads only the first line of what comes back: it must
   say that nothing was sent and that they are not a member.
2. Someone later sets `RELAY_URL`: every "preview" wording must flip at once, with none left over.
3. A mark is mistyped or left off a new list item in `data.py`: the tests must fail, not the page.
4. A price or percentage is typed into copy by habit: the build tests must catch it.
5. JavaScript is off: the form must not look as if it works, and every section must still read.

---

### Task 1: Content

**Files:** rewrite `src/data.py`, `tests/test_data.py`; delete `src/calc.py`, `tests/test_calc.py`.

**Interfaces (produces):**
- `MARKS: dict[str, str]` with keys `now`, `soon`, `dev`, `off`.
- `NETWORK`, `SHELVES`: lists of `(title, detail, mark)`.
- `LEVELS`: list of `(key, name, promise, detail, price_line, mark)`; keys `found`, `growing`, `run`.
- `COUNT_STEPS`, `RULES`: lists of `(title, detail)`; `KNOW: list[str]`.
- `STATEMENT: {"level": "found", "paid": 0, "jobs": [(came_by, job, dollars, proof)]}`.
- `STAYS_FREE`: list of `(title, detail, mark_or_empty)`; `FUND_FACTS`: list of `(title, detail)`.
- `FUND: {"in": int, "starts": int}`; `PARTNER_KINDS: list[str]`.
- `CONSENTS`, `WAITLISTS`: lists of `(key, label)`; `TRADES: list[str]`.
- Unchanged: `AS_OF`, `SOLUTIONS_URL`, `SITE_URL`, `RELAY_URL`, `MEMBERS`, `LINKS`, `STORY`, `SAY`.

- [ ] Write `tests/test_data.py`: marks are from `MARKS`; nothing but Solutions may be `now`;
      level keys and order; Found is free and Growing and Run have no price; six shelves, all
      `soon`; the statement is for Found, paid 0, proofs known; consent and waiting-list keys
      unique; no item text contains `$`, `%`, "guarantee" or "unlimited".
- [ ] Run it and watch it fail on the missing names.
- [ ] Write `src/data.py`; delete `calc.py` and its tests.
- [ ] Run `python3 -I -m unittest tests.test_data tests.test_scene`. Expected: OK.

### Task 2: Page

**Files:** `src/build.py`, `src/shell.html`, `tests/test_build.py`, `index.html`.

**Interfaces:**
- Consumes Task 1's names.
- Produces `render(local_font=None, relay=None, local_three=None) -> str` (the `draft`
  argument is gone) and `mark(key) -> str`, which returns
  `<i class="mark" data-mark="KEY">WORDS</i>` (class `mark now` for `now`, empty for `""`). It is an
  `i` and not a `span` so the rule that styles a fact's sentence (`.facts span`) cannot catch it.
- Section ids in order: `top`, `network`, `learn`, `levels`, `count`, `free`, `fund`,
  `partners`, `join`. Level cards: `level-found`, `level-growing`, `level-run`.
- Form ids: `join-form`, `jn-name`, `jn-biz`, `jn-trade`, `jn-town`, `jn-phone`, `jn-email`,
  `ok-directory`, `ok-referrals`, `wait-growing`, `wait-run`, `wait-fund`, `jn-go`, `jn-done`,
  `jn-done-tag`, `jn-done-h`, `jn-done-next`, `jn-f-name`, `jn-f-biz`, `jn-f-reach`,
  `jn-f-choices`, `jn-back`. Preview note: `join-preview`. Notice: `notice`.
- A live request posts `{name, business, trade, town, phone, email, directory, referrals,
  waitlist, website}`.

- [ ] Rewrite `tests/test_build.py` for: section order; marks on every planned item; no price
      or percentage; banned words; both form states (`render(relay="")` and
      `render(relay="https://relay.example")`); the consent boxes unticked; the statement at $0.
- [ ] Run it and watch it fail.
- [ ] Rewrite the sections, styles and form script in `src/shell.html`, and `src/build.py`.
- [ ] Run `python3 -I src/build.py .` then `python3 -I -m unittest discover -s tests`. Expected: OK.

### Task 3: Browser checks

**Files:** `tests/check_page.py`.

- [ ] Replace the plan, tab and choose-button checks with: the preview confirmation says nothing
      was sent and the visitor is not a member; nothing is sent in preview; a live request
      carries the consents exactly as ticked; nothing is ticked by default; the confirmation
      lists the choices.
- [ ] Keep the scene, layout, menu, validation, relay-failure, double-send and odd-input checks.
- [ ] Run `python3 -I tests/check_page.py --font <woff2> --three <three.min.js>`. Expected: 0 failed.
- [ ] Break the page on purpose for each new check and see it fail.

### Task 4: Preview

**Files:** `README.md`.

- [ ] Update the README for the new content file and the two form states.
- [ ] Look at the page at 390 and 1280 pixels wide, section by section. Fix what is off.
- [ ] Commit, push the branch, open a draft pull request, and publish a private preview page.

## As carried out

- The page was shown as a private preview and a draft pull request, then merged and published on
  December 3, 2026 at the repository owner's instruction. The constraint above about not merging
  held until that instruction.
- The whole-branch review at the end was done by the author. No second reviewer read the change.
- `tests/check_page.py` has 32 checks. Each new one was seen to fail against a page broken on
  purpose (eleven breaks), and the unit tests against sixteen more.
- One wording change came out of the review: the newcomer fund's "paid in work and never in
  cash" became a preference ("We would rather give a new business the tools to work than
  cash"), because the partners' position is infrastructure before cash and the fund's rules
  are not approved.

