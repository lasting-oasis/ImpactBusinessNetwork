# Impact Business Network site, version 0: design

Date: December 3, 2026

Status: written from the December 3 planning conversation. The partners have not reviewed this
document yet. Lines marked **our call** were decided by the builder to keep moving and are the
partners' to change.

## What it is, and why

Impact Business Network is a free network of local businesses, from informal one-person
operations to small crews, that send each other work. Every referral and every job is written
down, so each member can see what the network brought them.

It is the sister of Impact Business Solutions. Solutions is the catalog of 83 services. The
Network sells monthly plans made from that catalog and shows where each plan dollar goes.

Why it exists: marketing agencies charge retainers a small business cannot carry. With AI doing
the first pass and a person checking it, a three-person team can do the same work for far less.
Low prices can be copied, so the lasting part is the network itself: neighbors who refer each
other and a record of real jobs.

## Who the page is for, and its job

The reader owns a local service business, is probably on a phone, and is not a marketer.

The page has one job: explain the network in plain words, show the plans and exactly where the
money goes, and take a request to join.

## Goals, non-goals, anti-goals

Goals for version 0:

- A look that is clearly the same brand as Impact Business Solutions, with its own signature.
- The subscription offer: free membership and three paid plans, each built from services that
  already exist in the Solutions catalog.
- The price explained in the open: where each dollar goes, and what was cut to get there.
- A join form that is ready to send requests to the relay once the relay has a route for them.

Not in version 0:

- Discord and Sheets automations (next phase; see "What comes next").
- Payments, sign-in, the member directory, real monthly statements, referral logging.

Anti-goals, which would make the page a failure even if it works:

- Anything that looks like results we have not earned: invented members, reviews or statistics.
- Link-swapping between member sites, or asking members to trade reviews.
- Any wording that offers loans or cash funding.
- Prices or percentages shown as final before the partners confirm them.

## Decided in the conversation

- It is a network. Members help each other; Impact does the work behind the plans.
- Bill by subscription. Tracing jobs is the proof members judge us by, not the bill.
- About three paid tiers, offering what marketing agencies and business consultants offer.
- Explain in full how the prices are possible: AI does the routine work and unneeded steps are
  cut. Prices sit near our cost and always at least cover our expenses.
- A community fund pays for newcomers who cannot pay yet.
- What we cut, raise and create compared with agencies (the four-column grid from the
  conversation) is approved.
- Avoid sales-based financing. Avoid link schemes.
- Reuse the Discord and Sheets automations from Solutions, after the look and the subscription
  offer are in place.

## Calls made while building (our call, please confirm)

| Call | What we chose | Why |
|---|---|---|
| Plan names and contents | Found (M1, M3, M8), Growing (adds M4, M7, M12), Run (adds M10, M11) | Uses only monthly services Solutions already sells |
| Draft prices | $190, $490 and $680 a month | The parts' starter prices minus about 15%, the same range as Solutions bundles |
| Dollar split | 70% the work, 15% running Impact, 10% referral pool, 5% newcomer fund | Placeholder so the layout can be judged; real numbers need real costs |
| Free membership | Directory page, referrals, monthly statement, guides and workshops | The parts of the model that cost us little per member |
| Billing terms | Billed on the 1st, cancel with 30 days' notice | Copied from Solutions so the two sites agree. "Cancel anytime" was discussed and is still open |
| Guarantee | "Delivered on the date, or that month is free" | We can only promise the work, never a ranking or a result |
| Newcomer fund | Pays for a Launch Kit and first months of a plan, in work and not cash; totals published monthly | Keeps us clear of lending |
| Donations | Not asked for. "Sponsor a newcomer" is a purchase on someone else's behalf | Gifts to a for-profit are not deductible and need care |
| Monthly ad management | Left out of Run | It is not in the Solutions catalog yet |
| Example content | The hero's neighborhood and the statement use invented businesses, and say so on the page | No real member has agreed to be shown |
| Colors | The blue edition: Solutions' pen blue as the paper, its yellow as the signal | The partners left the colorway to us; see "Look" |
| 3D library | three.js r128 from the same address Solutions loads it from, with no integrity hash | One library for both sites. A hash can be added once someone has checked it against the host |

While `DRAFT = True` in `src/data.py`, the page shows a notice and marks every price and
percentage as a draft. Set it to `False` once the numbers are confirmed.

## The page

One page, six sections, in this order:

1. **Hero.** Headline "Send a neighbor work. See what comes back." Beside it, a made-up
   neighborhood standing in a field of dots, with a job being passed from business to business
   (see "Look").
2. **How a job gets counted.** Three steps (a customer reaches you through the network, you do
   the job, it lands on your statement), three rules (your existing customers stay yours, you
   own your number and list, every line says how we know), and an example statement.
3. **Plans.** Free membership and the three paid plans. Each paid plan lists what is done every
   month, with each service linked to its entry on the Solutions site.
4. **Where each dollar goes.** Pick a plan and see its price split into four lines. Beside it:
   what we cut, and what does the work instead.
5. **Newcomer fund.** What it is, the published totals (zero at launch), and "Sponsor a newcomer".
6. **Join.** One form for joining free, choosing a plan or sponsoring a newcomer.

## Look

Siblings, not twins. The two sites are printed with the same four inks, and two of them trade
places. On Solutions, yellow is the paper and ballpoint blue is the pen. On the Network, that
blue is the paper and yellow is the signal: it marks work arriving. Black ink, white boxed ads
with hard black shadows, heavy condensed Bricolage Grotesque headlines and the halftone dots are
family traits, and stay as they are.

The bands of the page run blue (hero), white, black (plans), blue (the money), yellow (the
newcomer fund, which is Solutions' own paper), white (join) and black (footer).

The Network's own move is that the dots connect.

### The hero scene

The Solutions hero is a field of halftone dots seen in perspective. A glossy ball drops on it and
the dots ripple. The Network's hero is that same field, drawn with the same three.js build and
the same camera, dot grid, wave and ball, in the Network's colors: black dots on blue that light
up yellow where a wave crests.

Standing in the field is a made-up neighborhood of seven businesses, one per trade, joined by
dotted links. The ball is a job. It is passed from business to business along the links. Each
time it lands, the receiver's count goes up and the line above the scene says what happened, for
example "Rosa's Cleaning sent Dre's Heat & Air a job."

The visitor can play:

- Pressing a business sends a job to a neighbor. The job goes round the shortest loop and one
  comes back: "Rosa's Cleaning sent a job out and got one back." Each label is a real button,
  and tapping the business in the picture does the same.
- Tapping the bare dots drops a new customer, who goes to the nearest business.
- A mouse moving over the scene leaves small ripples and shifts the view a little.

What the scene must always do:

- Say the businesses are invented. The caption reads "A made-up neighborhood."
- Keep its dots clear of the headline and the words under it. On screens at least 77rem wide the
  scene fills the hero behind the words; on narrower screens it follows them.
- Keep every label readable and clear of the others at every width. On a phone a label shows
  only the trade ("Heat & Air"); the owner's part of the name stays for screen readers.
- Under reduced motion, show one still frame of the first job delivered, and answer a press at once.
- Fall back to a flat drawing of the same neighborhood if three.js cannot load or the browser
  has no WebGL. The labels are not buttons then, and the rest of the page works as before.
- Stop drawing when it is off screen or the tab is hidden.
- Tell screen readers the result of a press through a polite status line. Jobs nobody asked for
  are written in the caption and not announced.

### Looks tried before this one

All three were built, and the partners chose.

1. The Solutions look unchanged, with an annotated phone-book page as the hero. Turned down: it
   was the sister site again.
2. A ledger: pale green columnar paper, ruled lines and ballpoint marks. Turned down: it no longer
   read as a sibling, and it lost the moving dots.
3. The blue edition with the connected dot field, described above. The partners asked for the
   sibling's concepts and aesthetics carried over, with nodes in three.js.

## How it is built

The same way as Solutions: a Python script with no dependencies builds one `index.html` from
`src/data.py` and `src/shell.html`. The published page links the font from Google Fonts; a
preview build can embed a local font file instead. Content lives in `src/data.py` so prices and
wording can be changed without touching layout.

The hero scene is `src/network.js`, built into the page. The neighborhood it draws (who is in
it, where each business stands, who sends work to whom, and the wording of each line) is in
`src/data.py`. `src/scene.py` checks that the neighborhood can work before the page is built:
nobody sits on top of a neighbor, and a job anyone sends out has a way round to come back.
three.js is the only script the page loads from outside.

The join form posts JSON to `RELAY_URL + "/join"`. While `RELAY_URL` is empty the form runs as a
demo and says so, the same way the Solutions booking calendar does.

## What comes next

1. Relay and Discord: add a `/join` route to the relay so requests reach the Discord server.
2. Sheets: publish plans and prices from the operations sheet, as Solutions does with `catalog.json`.
3. The ledger: one record per member of each job, where it came from and what was paid.
4. Member directory pages, built from details members already supply.
