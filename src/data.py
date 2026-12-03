"""Content for the Impact Business Network page.

Edit this file to change plans, prices and wording, then rebuild. Layout lives in shell.html.
"""

AS_OF = "December 3, 2026"

# True while the prices and percentages below are placeholders. The page then shows a notice and
# marks every figure as a draft. Set to False once the partners have confirmed the numbers.
DRAFT = True

SOLUTIONS_URL = "https://lasting-oasis.github.io/impact-business-solutions/"
SITE_URL = "https://lasting-oasis.github.io/ImpactBusinessNetwork/"

# Join requests are posted to RELAY_URL + "/join". Empty until the relay has that route;
# while empty, the form runs as a demo and says so.
RELAY_URL = ""

# Monthly services, copied from the Solutions catalog under the same IDs (M1 to M12).
# (id, name, starter low, starter high, what you get each month)
SOLUTIONS_AS_OF = "November 27, 2026"
MONTHLY = [
    (1, "Website care", 50, 150, "Updates, backups, security, an uptime check and 1 hour of edits."),
    (2, "SEO blog posts", 200, 400, "4 posts a month of 600–1,000 words, with images."),
    (3, "Google visibility", 100, 200, "4 profile posts, review responses, a photo refresh and a ranking check."),
    (4, "Social media lite", 150, 300, "12 posts, scheduling and basic engagement."),
    (5, "Social media standard", 300, 600, "20 posts, 2 short videos, engagement and a monthly report."),
    (6, "Short-form video editing", 200, 500, "8–12 edited clips a month from your raw footage."),
    (7, "Email marketing", 100, 250, "2 campaigns, list cleanup and a report."),
    (8, "Performance report", 75, 150, "One page covering your site, Google, social and leads, plus a 15-minute call."),
    (9, "Admin block", 250, 400, "10 hours of admin tasks."),
    (10, "Bookkeeping", 150, 400, "Books categorized and reconciled, with a P&L and balance sheet."),
    (11, "Financial review call", 75, 150, "A 30-minute call and a one-page summary with 3 actions."),
    (12, "Automation care", 100, 200, "Your automations monitored and fixed, plus 1 new automation."),
]

# What every member gets, free.
FREE_GETS = [
    "A page in the member directory",
    "Referrals to and from members near you",
    "A statement each month of what the network sent you",
    "Guides for your trade, and group workshops",
]

# Paid plans. Each one includes everything in the plan before it.
# (key, name, price a month, monthly service IDs this plan adds, what it is for)
TIERS = [
    ("found", "Found", 190, [1, 3, 8], "Stay easy to find."),
    ("growing", "Growing", 490, [4, 7, 12], "Keep customers hearing from you."),
    ("run", "Run", 680, [10, 11], "Know your numbers."),
]

# The terms printed under the plans. (title, detail, already confirmed by the partners?)
# A term that is not confirmed carries a draft mark while DRAFT is True.
TERMS = [
    ("Month to month", "Billed on the 1st. Cancel with 30 days' notice.", True),
    ("On the date, or it's free", "If we miss a delivery date, that month is free.", False),
    ("Stay free as long as you like", "You never need a plan to be a member.", False),
]

# Where each plan dollar goes. Percentages must total 100.
# (key, label, percent, what it pays for)
SPLIT = [
    ("work", "The work itself", 70, "The tools, the AI that does the first pass and the person who checks it."),
    ("impact", "Running Impact", 15, "Admin, taxes and a reserve for refunds."),
    ("referrals", "Referral pool", 10, "Credit for members who send each other paid jobs."),
    ("newcomers", "Newcomer fund", 5, "A start for businesses that can't pay yet."),
]

# The newcomer fund so far, published on the page. Dollars in, and starts paid for.
FUND = {"in": 0, "starts": 0}

# How a job gets counted: three steps in order. (title, detail)
COUNT_STEPS = [
    ("A customer reaches you through the network",
     "By your directory page, a neighbor's referral, a tracked link or number, or a promo code."),
    ("You do the job and get paid",
     "Tell us when it's done, or let your payment link mark it paid."),
    ("It lands on your statement",
     "Once a month you see what you paid and what the network brought in."),
]

# The rules that keep the count fair. (title, detail)
RULES = [
    ("Your customers stay yours", "Anyone already on your list when you join is never counted as ours."),
    ("You own your number and your list", "Leave the network and both go with you."),
    ("Every line says how we know", "A call log, a payment record or your word. We label which."),
]

# The ways a statement line can be backed up.
KNOW = ["call log", "payment", "your word"]

# The example statement. Invented, and labeled as an example on the page.
# jobs: (how the customer reached you, the job, dollars paid, how we know)
STATEMENT = {
    "plan": "found",
    "jobs": [
        ("A neighbor's referral", "Move-out clean", 240, "payment"),
        ("Your directory page", "First weekly clean", 120, "call log"),
        ("Promo code", "Deep clean", 180, "your word"),
    ],
}

# What agencies charge for that we cut.
CUT = [
    "Retainers and long contracts",
    "A cut of your ad spend",
    "Account-manager meetings",
    "Reports nobody reads",
]

# What does the work instead. (title, detail)
INSTEAD = [
    ("AI does the first pass", "Drafts, checks and routine updates are done by software in minutes."),
    ("A person checks it", "Nothing goes out until one of us has read it."),
    ("Each trade's playbook is reused",
     "What we learn setting up one cleaner or heating company carries to the next, so nobody pays for it twice."),
]

# Choices on the join form.
TRADES = [
    "Cleaning",
    "Heating and air",
    "Lawn and landscaping",
    "Plumbing",
    "Electrical",
    "Painting",
    "Auto repair",
    "Something else",
]
HEARD = [
    "A member told me",
    "Google",
    "Facebook or Instagram",
    "A flyer or sign",
    "Somewhere else",
]

# The made-up neighborhood in the hero: one invented business per trade.
# (key, first words, rest of the name, trade, across 0–1, depth 0–1, side its label sits on)
# Across and depth place a business on the hero's stage: 0, 0 is the near left corner.
# The side is a compass point: "n" puts the label above the business, "sw" below and to the left.
MEMBERS = [
    ("rosa", "Rosa's", "Cleaning", "Cleaning", 0.12, 0.26, "s"),
    ("dre", "Dre's", "Heat & Air", "Heating and air", 0.54, 0.54, "nw"),
    ("otis", "Otis", "Auto Repair", "Auto repair", 0.50, 0.10, "s"),
    ("lin", "Lin's", "Electric", "Electrical", 0.10, 0.84, "n"),
    ("ada", "Ada's", "Painting", "Painting", 0.56, 0.92, "n"),
    ("pops", "Pop's", "Plumbing", "Plumbing", 0.90, 0.62, "s"),
    ("greenrow", "Green Row", "Lawns", "Lawn and landscaping", 0.88, 0.20, "s"),
]

# Who sends work to whom. Each pair is joined by a dotted line, and jobs travel along it either way.
LINKS = [
    ("rosa", "dre"), ("rosa", "lin"), ("rosa", "otis"),
    ("dre", "otis"), ("dre", "ada"), ("dre", "pops"), ("dre", "greenrow"),
    ("lin", "ada"), ("ada", "pops"), ("otis", "greenrow"),
]

# The first job the scene passes along.
STORY = {"from": "rosa", "to": "dre"}

# What the scene writes down as jobs move. {from} and {to} are business names.
SAY = {
    "sent": "{from} sent {to} a job.",
    "found": "A new customer found {to}.",
    "back": "{from} sent a job out and got one back.",
}
