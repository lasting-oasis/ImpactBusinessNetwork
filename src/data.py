"""Content for the Impact Business Network page.

Edit this file to change wording or to move an item from planned to available, then rebuild.
Layout lives in shell.html. The reasoning behind the wording is kept in the owners' private
documents, not in this public repository.

Two rules the tests enforce: no price or percentage goes in here, and every planned item
carries one of the marks below.
"""

AS_OF = "December 3, 2026"

SOLUTIONS_URL = "https://lasting-oasis.github.io/impact-business-solutions/"
SITE_URL = "https://lasting-oasis.github.io/ImpactBusinessNetwork/"

# Enrollment. Join requests are posted to RELAY_URL + "/join".
# While this is empty there is no enrollment: the joining form is a preview that sends and saves
# nothing, and the page says so. Leave it empty until the partners approve where requests go.
RELAY_URL = "https://ibn-relay.blueoceanlegacies.workers.dev"

# Google sign-in on account.html. Empty: only the emailed code is offered. Leave it empty until the owner approves it.
GOOGLE_CLIENT_ID = "1068256415000-26n56p8rqt9hqe93b0e7cvk0nrmolhro.apps.googleusercontent.com"

# Public contact details. While both are empty the footer shows no contact block at all.
# Leave them empty until official details exist. Never put a placeholder or a guess here.
CONTACT = {"phone": "", "email": "impactbusinessnetwork07@gmail.com"}

# The made-up member the joining form is filled with while there is no enrollment, so that no
# visitor is asked to type their own details into a form that goes nowhere. Rosa's Cleaning is one
# of the invented businesses in the hero. The phone number is in the range set aside for made-up
# numbers and has no real area code, the email is at the address reserved for examples, and no
# town is named.
SAMPLE = {
    "name": "Rosa Bell",
    "business": "Rosa's Cleaning",
    "trade": "Cleaning",
    "town": "",
    "phone": "(555) 555-0142",
    "email": "rosa@example.com",
}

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
# Opened by the owner on 4 December 2026, for members anywhere until a starting area is chosen.
NETWORK = [
    ("A page in the member directory", "Where customers and other members can find your business.", "now"),
    ("Referrals between members", "Real customers sent to you by members, and yours sent to them.", "now"),
    ("A statement each month", "Your monthly statement summarizes referrals. The detailed counting rules below are still planned.", "now"),
    ("Other owners to work with", "People in other trades to share what works with and to team up with on jobs.", "now"),
]

# The shelves of the free resource center. (title, what will be on it, mark)
# A shelf changes to "now" when its first resource is published. The first 41 went up as drafts on 4 December 2026, and five Software setup guides and three draft Blueprints on 5 December.
SHELVES = [
    ("Guides", "Step-by-step guides to everyday business tasks.", "now"),
    ("Prompts", "Prompts for writing, replying and planning with AI tools.", "now"),
    ("Templates and checklists", "Checklists, calculators and written procedures to copy.", "now"),
    ("Automation guides", "How to set up your own automations and your own AI assistant.", "now"),
    ("Software setup", "Which tools suit a small business, and how to set them up.", "now"),
    ("Blueprints", "Whole systems written up so you can build your own. The first three are drafts, not yet tested on Impact.", "now"),
]

# The three levels. (key, name, promise, what it is, price line, mark)
LEVELS = [
    ("found", "Found", "Learn independently.",
     "Free membership, networking, education, prompts, templates, guides and resources to build and operate "
     "your own systems.",
     "Free", "now"),
    ("growing", "Growing", "Get the systems.",
     "A configured and maintained automated business suite that you operate.",
     "Price on request", "now"),
    ("run", "Run", "Focus on your craft.",
     "Managed automation workflows that let you spend more time delivering your products or services and less "
     "time managing your business. Local and hybrid AI options may be included in future.",
     "Price on request", "now"),
]

# What gets counted. Four different things, each with its own proof. They are listed apart on the
# statement and never added together. (key, name, what it means)
PROOF = [
    ("lead", "Confirmed lead",
     "A customer reached you through the network: by your directory page, a neighbor's referral, a tracked "
     "link or number, or a promo code. It shows that someone got in touch, and nothing more."),
    ("job", "Completed job",
     "You did the work and told us it was done."),
    ("paid", "Verified payment",
     "A payment record, such as a payment link marked paid, shows what the customer paid."),
    ("said", "Self-reported revenue",
     "You tell us what you were paid, and there is no record behind it. It is labeled as your word and kept "
     "apart from verified payments."),
]

# What can show a lead. A call log is on this list and on no other: it shows a contact, never a job or a payment.
LEAD_PROOF = ["call log", "tracked link", "promo code", "the member who sent them"]

# The rules that keep the count fair. (title, detail)
RULES = [
    ("A call log is not a paid job",
     "A call log shows that someone called. On its own it counts as a confirmed lead and nothing more."),
    ("Your customers stay yours", "Anyone already on your list when you join is never counted as ours."),
    ("You own your number and your list", "Leave the network and both go with you."),
]

# The example statement. Invented, and labeled as an example on the page.
# paid: what the member paid the network that month.
# lines: (what it was, how the customer reached you as the statement words it, what shows the lead
#         (one of LEAD_PROOF), was the job completed, dollars, how the dollars are known: "paid" for a
#         payment record, "said" for the member's word, "" when there are none)
# Dollars need a completed job. The line that rests on a call log alone is a lead with no job and no dollars.
STATEMENT = {
    "level": "found",
    "paid": 0,
    "lines": [
        ("Move-out clean", "A neighbor sent them and confirmed it", "the member who sent them", True, 240, "paid"),
        ("First weekly clean", "Used your promo code", "promo code", True, 120, "said"),
        ("Call about a deep clean", "Called from your directory page, in the call log", "call log", False, 0, ""),
    ],
}

# How the network stays free. (title, detail, mark or "" for a standing promise)
# No figures: no share is approved, so none is shown.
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
# The first fact is the owners' wording of the program: services and productive infrastructure, not
# cash distributions. Do not soften it or add to it.
FUND_FACTS = [
    ("Services and tools, not cash",
     "The first program provides services and the basics a business runs on: a website, a first set of tools "
     "or another approved service from Impact Business Solutions. It does not give out cash."),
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
