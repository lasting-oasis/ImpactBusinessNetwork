# Impact Business Network website

The Impact Business Network site: a free network of local businesses that send each other work,
with every referral and job written down, plus monthly plans priced in the open. It is one
self-contained page, `index.html`.

It is the sister site of [Impact Business Solutions](https://github.com/lasting-oasis/impact-business-solutions)
and is built the same way.

## Layout

- `index.html`: the built page, ready to host as is (GitHub Pages, Netlify, any static host).
- `src/`: what the page is built from.
  - `data.py`: plans, prices, the dollar split and wording. Edit this to change content.
  - `shell.html`: page layout, styles and script.
  - `figure.py`: draws the annotated phone-book page in the hero.
  - `calc.py`: the money math.
  - `build.py`: builds the page.
- `tests/`: the checks (see below).
- `docs/superpowers/`: the design summary and the build plan for this version.

## Rebuild after editing

```
python3 -I src/build.py .
```

That rewrites `index.html` here. Python 3.9 or newer, no packages needed.

## Check your changes

```
python3 -I -m unittest discover -s tests
```

These need nothing installed. They keep the content honest: plans only sell services from the
Solutions catalog, prices rise plan by plan, the split adds up to the price, every link has a
target. One of them fails when `index.html` is older than its sources, which means: rebuild.

```
python3 -I tests/check_page.py
```

This one opens the page in Chrome and tries it the way a visitor would: phone widths, the plan
tabs, the join form, a relay that fails. It needs [Playwright for Python](https://playwright.dev/python/)
and Chrome. Add `--shots <folder>` to save screenshots.

## Two switches in `src/data.py`

- `DRAFT`: while `True`, the page shows a notice and a pen tag beside every price, percentage and
  unconfirmed term. Set it to `False` once the partners have confirmed the numbers.
- `RELAY_URL`: where the join form sends requests. While it is empty the form runs as a demo and
  says so. Once set, the form posts JSON to `RELAY_URL + "/join"`:

  | Field | What it holds |
  |---|---|
  | `name`, `business`, `trade`, `town`, `phone`, `email`, `note` | What the visitor typed |
  | `want` | `free`, a plan key (`found`, `growing`, `run`) or `sponsor` |
  | `heard` | How they heard about the network |
  | `items` | The plan's monthly service IDs, such as `["M1", "M3", "M8"]`; empty for `free` and `sponsor` |
  | `website` | A trap for bots. People never see it, so anything in it means a bot |

  The relay should answer `{"ok": true, "id": "..."}`, or `{"ok": false, "error": "a sentence to show"}`.

## Preview with the font embedded

The published page links its font from Google Fonts. For a page that renders with no connection:

```
python3 -I src/build.py preview --local-font path/to/BricolageGrotesque.woff2
```

## Publish free with GitHub Pages

Settings → Pages → Source: "Deploy from a branch", branch `main`, folder `/ (root)`.
The site appears at `https://lasting-oasis.github.io/ImpactBusinessNetwork/`.

## Before it goes public

- Confirm the prices, the split and the terms, then set `DRAFT = False`.
- Replace the two contact placeholders in the footer of `src/shell.html`.
- The page describes a monthly statement and counted jobs. Keep the draft notice until those exist.
