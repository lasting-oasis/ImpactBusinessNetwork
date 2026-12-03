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
| Example content | The hero page and the statement use invented businesses, marked as examples | No real member has agreed to be shown |

While `DRAFT = True` in `src/data.py`, the page shows a notice and marks every price and
percentage as a draft. Set it to `False` once the numbers are confirmed.

## The page

One page, six sections, in this order:

1. **Hero.** Headline "Send a neighbor work. See what comes back." A phone-book page of example
   listings, annotated in ballpoint: one listing circled, an arrow to another, tally marks.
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

Siblings, not twins. Solutions is the phone book you look things up in: yellow paper, black ink,
condensed headings and boxed ads. The Network is the ledger the neighbors keep together: pale green
columnar paper with ruled lines, a red double margin rule, deep bookkeeper's green for ink, square
sheets with a heavy top rule, sections divided by a double rule, and totals double-underlined.

What the two share, so they read as one family: the Bricolage Grotesque typeface (normal width
here, condensed on Solutions), the ballpoint-blue pen, and Solutions yellow, used on the Network
only as a highlighter.

The Network's signature is the pen on the ledger. A referral is a ballpoint arrow from one entry to
another, and the count is tally marks in the margin. The pen draws those marks once when the page
loads; nothing else on the page moves unless the visitor acts.

## How it is built

The same way as Solutions: a Python script with no dependencies builds one `index.html` from
`src/data.py` and `src/shell.html`. The published page links the font from Google Fonts; a
preview build can embed a local font file instead. Content lives in `src/data.py` so prices and
wording can be changed without touching layout.

The join form posts JSON to `RELAY_URL + "/join"`. While `RELAY_URL` is empty the form runs as a
demo and says so, the same way the Solutions booking calendar does.

## What comes next

1. Relay and Discord: add a `/join` route to the relay so requests reach the Discord server.
2. Sheets: publish plans and prices from the operations sheet, as Solutions does with `catalog.json`.
3. The ledger: one record per member of each job, where it came from and what was paid.
4. Member directory pages, built from details members already supply.
