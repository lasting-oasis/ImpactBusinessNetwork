"""Content for the Impact Business Network page.

Edit this file to change wording or to move an item from planned to available, then rebuild.
Layout lives in shell.html. The model behind the wording is in
docs/superpowers/specs/2026-12-03-impact-business-network-design.md.

Two rules the tests enforce: no price or percentage goes in here, and every planned item
carries one of the marks below.
"""

AS_OF = "December 3, 2026"

SOLUTIONS_URL = "https://lasting-oasis.github.io/impact-business-solutions/"
SITE_URL = "https://lasting-oasis.github.io/ImpactBusinessNetwork/"

# Enrollment. Join requests are posted to RELAY_URL + "/join".
# While this is empty there is no enrollment: the joining form is a preview that sends and saves
# nothing, and the page says so. Leave it empty until the partners approve where requests go.
RELAY_URL = ""

# The marks that tell a visitor what exists and what is planned. (key: the words on the page)
#   now   it exists and can be used today
#   soon  planned for the free network, not available
#   dev   being built and tested inside Impact; no price and no feature promises
#   off   a financial commitment whose rules are not approved; no money is taken or paid
MARKS = {
    "now": "Available today",
    "soon": "Coming soon",
    "dev": "In development",
    "off": "Not active yet",
}

# What the free network gives its members. (title, detail, mark)
NETWORK = [
    ("A page in the member directory", "Where customers and other members can find your business.", "soon"),
    ("Referrals between members", "Real customers sent to you by members nearby, and yours sent to them.", "soon"),
    ("A statement each month", "What the network sent you, with how we know for every line.", "soon"),
    ("Other owners to work with", "People in other trades to share what works with and to team up with on jobs.", "soon"),
]

# The shelves of the free resource center. (title, what will be on it, mark)
# A shelf changes to "now" only when its first resource is published.
SHELVES = [
    ("Guides", "Step-by-step guides to everyday business tasks.", "soon"),
    ("Prompts", "Prompts for writing, replying and planning with AI tools.", "soon"),
    ("Templates and checklists", "Checklists, calculators and written procedures to copy.", "soon"),
    ("Automation guides", "How to set up your own automations and your own AI assistant.", "soon"),
    ("Software setup", "Which tools suit a small business, and how to set them up.", "soon"),
    ("Blueprints", "Whole systems that Impact built and tested on itself, written up so you can build your own.", "soon"),
]

# The three levels. (key, name, promise, what it is, price line, mark)
LEVELS = [
    ("found", "Found", "Learn independently.",
     "Free membership, networking, education, prompts, templates, guides and resources to build and operate "
     "your own systems.",
     "Free", "soon"),
    ("growing", "Growing", "Get the systems.",
     "A configured and maintained automated business suite that you operate.",
     "No price yet", "dev"),
    ("run", "Run", "Focus on your craft.",
     "Managed automation workflows that let you spend more time delivering your products or services and less "
     "time managing your business. Local and hybrid AI options may be included in future.",
     "No price yet", "dev"),
]

# How a referral gets counted: three steps in order. (title, detail)
COUNT_STEPS = [
    ("A customer reaches you through the network",
     "By your directory page, a neighbor's referral, a tracked link or number, or a promo code."),
    ("You do the job and get paid",
     "Tell us when it's done, or let your payment link mark it paid."),
    ("It lands on your statement",
     "Once a month you see what the network brought in."),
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
# paid: what the member paid the network that month. jobs: (how the customer reached you, the job,
# dollars the customer paid the member, how we know)
STATEMENT = {
    "level": "found",
    "paid": 0,
    "jobs": [
        ("A neighbor's referral", "Move-out clean", 240, "payment"),
        ("Your directory page", "First weekly clean", 120, "call log"),
        ("Promo code", "Deep clean", 180, "your word"),
    ],
}

# How the network stays free. (title, detail, mark or "" for a standing promise)
# No figures: the shares are proposals in the design document until the partners approve them.
STAYS_FREE = [
    ("Membership costs nothing",
     "You never need a paid level to be a member, to get referrals or to use the guides.", ""),
    ("Paid levels are meant to pay for it",
     "When Growing and Run open, what they earn is meant to cover the cost of running the network.", "dev"),
    ("Part of it goes back to members",
     "Some of every paid dollar is meant for rewards to members who send each other work, and for the newcomer "
     "fund. The shares are not set. Once approved, they will be published here with what came in and what went out.",
     "off"),
]

# Newcomer assistance, in three facts. (title, detail)
# The partners' position is a preference: productive business infrastructure before cash. The fund's rules are
# not approved, so the page states the preference and does not turn it into a rule.
FUND_FACTS = [
    ("Help comes as work",
     "A website, a first set of tools or another approved service from Impact Business Solutions. "
     "We would rather give a new business the tools to work than cash."),
    ("Separate from the levels", "Help does not depend on buying Growing or Run."),
    ("Totals in the open", "What comes in and what it pays for will be published here."),
]

# The newcomer fund so far, published on the page. Dollars in, and starts paid for.
FUND = {"in": 0, "starts": 0}

# The kinds of licensed professional the network will point members to. None is listed yet.
PARTNER_KINDS = ["Banks and lenders", "Attorneys", "Accountants", "Insurance agents"]

# Choices on the joining form. Each is a separate box, and none starts ticked. (key, label)
CONSENTS = [
    ("directory", "List my business in the public member directory"),
    ("referrals", "Include me in referrals, so members can send me customers and I can send them mine"),
]
WAITLISTS = [
    ("growing", "Tell me when Growing opens"),
    ("run", "Tell me when Run opens"),
    ("fund", "Tell me when the newcomer fund opens"),
]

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
