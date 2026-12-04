# Impact Business Network website

The Impact Business Network site. The network exists to make it easier for anyone to start,
operate and grow a business: a free network of local businesses that send each other work, free
guides for everyone, and paid levels of help that are still in development. It is one
self-contained page, `index.html`.

The network has not opened. The page says what is being built, and marks everything that is
planned. The model behind it is in `docs/superpowers/specs/`.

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
- `docs/superpowers/`: the design document and the build plans.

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
anywhere, if the page says "Join free" before enrollment exists, or if a consent box starts
ticked. One of them fails when `index.html` is older than its sources, which means: rebuild.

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

No price and no percentage goes in `data.py` or on the page. The figures the partners have
discussed are in the design document, under "Proposals that still need validation".

## Enrollment

`RELAY_URL` in `src/data.py` is where the joining form sends requests. It is empty, and a test
keeps it empty until the partners approve where requests go.

While it is empty there is no enrollment. The joining section is marked Preview, the form sends
and saves nothing, and what it shows afterwards starts with "Nothing was sent, and you are not a
member". Buttons elsewhere read "How to join".

Once it is set, every preview wording changes at once and the form posts JSON to
`RELAY_URL + "/join"`:

| Field | What it holds |
|---|---|
| `name`, `business`, `trade`, `town`, `phone`, `email` | What the visitor typed. Only the name and one way to reach them are required |
| `directory` | `true` only if they ticked the box to be listed in the public directory |
| `referrals` | `true` only if they ticked the box to be included in referrals |
| `waitlist` | The waiting lists they ticked, from `growing`, `run` and `fund` |
| `website` | A trap for bots. People never see it, so anything in it means a bot |

The relay should answer `{"ok": true, "id": "..."}`, or `{"ok": false, "error": "a sentence to show"}`.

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

## Still to decide

Not invented anywhere in the page:

- The first local area for the referral network.
- Where join requests go. Until that is approved, `RELAY_URL` stays empty and the form stays a preview.
- The public phone number and email. The footer of `src/shell.html` shows two placeholders until then.

The wording of the page is a draft of the approved structure. It was published before the
partners had reviewed it line by line.
