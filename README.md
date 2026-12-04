# Impact Business Network website

The Impact Business Network site. The network exists to make it easier for anyone to start,
operate and grow a business: a free network of local businesses that send each other work, free
guides for everyone, and paid levels of help that are still in development. It is one
self-contained page, `index.html`.

The network has not opened. The page says what is being built, and marks everything that is
planned.

This repository is public and its `main` branch is the live site. Read "Publishing rule" below
before changing anything.

It is the sister site of [Impact Business Solutions](https://github.com/lasting-oasis/impact-business-solutions)
and is built the same way.

## Layout

- `index.html`: the built page, ready to host as is (GitHub Pages, Netlify, any static host).
- `src/`: what the page is built from.
  - `data.py`: the lists on the page and the state of each item. Edit this to change content.
  - `shell.html`: page layout, styles and script.
  - `network.js`: the hero scene (see below).
  - `scene.py`: checks the hero's neighborhood and writes its labels, flat drawing and data.
  - `build.py`: builds the page.
- `tests/`: the checks (see below).
- `CLAUDE.md`: the same two rules as below, for AI coding sessions.

## Publishing rule

Passing automated tests does not constitute approval of business strategy or public-facing
content.

Every revision stays in preview until it is explicitly approved for publication by the owner:

- Work on a branch, open a draft pull request, and show the page as a private preview.
- Do not merge, and do not push to `main`, until the owner says in so many words to publish
  that revision.
- An approval covers the revision it was given for. It does not carry over to the next one.

## What does not belong in this repository

Internal documents are kept privately: designs and specifications, build plans, business
strategy, notes on undecided questions, and any unapproved price, percentage or financial
model. `/docs/` is ignored so that a working copy written there is not committed by accident.

## Rebuild after editing

```
python3 -I src/build.py .
```

That rewrites `index.html` here. Python 3.9 or newer, no packages needed.

## Check your changes

```
python3 -I -m unittest discover -s tests
```

These need nothing installed. They keep the page honest. They fail if a planned item has no
mark, if a dollar amount appears outside the example statement, if a percentage appears
anywhere, if the page says "Join free" before enrollment exists, if a consent box starts
ticked, if a lead that rests on a call log carries dollars, if a contact placeholder is shown,
or if this repository points at the internal documents. One of them fails when `index.html` is
older than its sources, which means: rebuild.

Passing these checks is not approval to publish. See "Publishing rule".

```
python3 -I tests/check_page.py
```

This one opens the page in Chrome and tries it the way a visitor would: phone widths, the hero
scene, the joining form as a preview and with enrollment open, a relay that fails. It needs [Playwright for Python](https://playwright.dev/python/)
and a Chrome that can run WebGL. It takes a few minutes. Options:

- `--three path/to/three.min.js`: use a local copy of three.js r128, so nothing leaves the machine.
  Without it the page fetches the library from cdnjs, as a visitor's browser would.
- `--font path/to/BricolageGrotesque.woff2`: embed the font, so text is measured in the real typeface.
- `--only <part of a check's name>`: run only the checks whose name contains it, such as `--only labels`.
- `--shots <folder>`: save screenshots.

## The hero scene

The hero is the Solutions dot field, drawn with the same three.js build (r128, loaded from the
same address), with a made-up neighborhood standing in it. A job is passed from business to
business; pressing a business sends one round and back, and tapping the dots drops a new customer.

The neighborhood is in `src/data.py`:

- `MEMBERS`: each business's name, trade, place on the stage and the side its label sits on.
- `LINKS`: who sends work to whom.
- `STORY`: the first job the scene passes.
- `SAY`: the wording of each line the scene writes.

After moving a business or renaming one, run `python3 -I tests/check_page.py --only labels`. It
fails if two labels overlap, or a label runs into the headline or off the screen, at any width
from 320 to 1920 pixels.

If three.js cannot load or the browser has no WebGL, the hero shows a flat drawing of the same
neighborhood and the rest of the page works as before. Under reduced motion the scene is one
still frame.

## What is available, and what is planned

Every list item in `src/data.py` ends with a mark, and the page shows it as a small pill:

| Mark | On the page | Means |
|---|---|---|
| `now` | Available today | It exists and can be used |
| `soon` | Coming soon | Planned for the free network |
| `dev` | In development | Being built and tested inside Impact. No price, no feature promises |
| `off` | Not active yet | A financial commitment whose rules are not approved. No money is taken or paid |

To open something, change its mark to `now` and rebuild. Do it only when the thing exists.

No price and no percentage goes in `data.py` or on the page.

## Enrollment

`RELAY_URL` in `src/data.py` is where the joining form sends requests. It is empty, and a test
keeps it empty until the partners approve where requests go.

While it is empty there is no enrollment. The joining section is marked Preview. Its fields hold
a made-up member (`SAMPLE` in `src/data.py`) and cannot be typed in, so no visitor is asked for
personal details. The tick boxes can be tried. The form sends and saves nothing, and what it
shows afterwards starts with "Nothing was sent, and you are not a member". Buttons elsewhere
read "How to join".

Once it is set, every preview wording changes at once, the fields are empty and can be typed
in, and the form posts JSON to `RELAY_URL + "/join"`:

| Field | What it holds |
|---|---|
| `name`, `business`, `trade`, `town`, `phone`, `email` | What the visitor typed. Only the name and one way to reach them are required |
| `directory` | `true` only if they ticked the box to be listed in the public directory |
| `referrals` | `true` only if they ticked the box to be included in referrals |
| `waitlist` | The waiting lists they ticked, from `growing`, `run` and `fund` |
| `website` | A trap for bots. People never see it, so anything in it means a bot |

The relay should answer `{"ok": true, "id": "..."}`, or `{"ok": false, "error": "a sentence to show"}`.

## Counting referrals

Four different things are counted, and the example statement lists and totals them apart:
confirmed leads, completed jobs, verified payments and self-reported revenue (`PROOF` in
`src/data.py`). The rules the tests hold the example to:

- Dollars need a completed job, and say whether a payment record or the member's word backs them.
- A lead that rests on a call log alone has no job and no dollars.
- Verified payments and self-reported revenue are never added together.

## Contact details

`CONTACT` in `src/data.py` holds the public phone number and email. While both are empty the
footer has no contact block. Never put a placeholder there.

## Preview with no connection

The published page links its font from Google Fonts and loads three.js from cdnjs. For a page
that renders with no connection, point the build at local copies of either or both:

```
python3 -I src/build.py preview --local-font path/to/BricolageGrotesque.woff2 --local-three path/to/three.min.js
```

The font is embedded in the page. three.js is linked by its path on this machine, so that page
only works here.

## Publish free with GitHub Pages

Settings → Pages → Source: "Deploy from a branch", branch `main`, folder `/ (root)`.
The site appears at `https://lasting-oasis.github.io/ImpactBusinessNetwork/`.

If the repository moves to another account, the address changes with it. Set `SITE_URL` in
`src/data.py` to the new address and rebuild, so the page's own links to itself stay right.

## Values that are not invented

`RELAY_URL` and `CONTACT` in `src/data.py` stay empty until official values are approved, and
the page names no service area. While they are empty the page shows a sample joining form and
no contact details.
