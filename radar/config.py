"""Every assumption a Kredence business development lead might argue with lives here.

Change a weight, re-run `python -m radar.build`, and the ranking and the page update.
"""

# How the 0-100 score is split. Must add up to 100.
WEIGHTS = {
    "sector_fit": 20,   # how close the brand's category is to Kredence's proven sectors
    "timing": 25,       # public triggers (market entry, new stores, IPO, agency review), decayed by age
    "season": 10,       # how much the brand's sales ride on the Q1 2027 CNY + Ramadan + Raya window
    "services": 15,     # how many of Kredence's five service pillars the brief would use
    "proof": 10,        # Kredence already has a case study in the same sector
    "access": 10,       # decision made in KL and open to an independent agency
    "budget": 10,       # size of the likely brief
}

SECTOR_FIT = {
    "fnb_fmcg": 1.00, "beauty": 1.00, "home": 0.90, "retail": 0.85, "fashion": 0.85,
    "health": 0.85, "hospitality": 0.85, "education": 0.70, "auto": 0.55,
}
SECTOR_LABEL = {
    "fnb_fmcg": "F&B / FMCG", "beauty": "Beauty", "home": "Home living", "retail": "Retail",
    "fashion": "Fashion & lifestyle", "health": "Health & wellness", "hospitality": "Hospitality",
    "education": "Education", "auto": "Auto / EV",
}
# Kredence case studies or logos in the same sector (from kredencecs.com, Dec 2026).
SECTOR_PROOF = {
    "fnb_fmcg": 1.0, "beauty": 1.0, "home": 1.0, "hospitality": 1.0, "fashion": 1.0,
    "health": 1.0, "retail": 0.6, "education": 1.0, "auto": 0.3,
}
# Exposure to the festive Q1: CNY on 6 Feb 2027, Ramadan from about 8 Feb, Hari Raya on 10 Mar.
SEASON = {
    "fnb_fmcg": 1.0, "beauty": 0.9, "retail": 0.9, "fashion": 0.9, "health": 0.8,
    "hospitality": 0.7, "home": 0.6, "auto": 0.5, "education": 0.2,
}

LANES = {
    "grow": "Grow a client",
    "entrant": "New to Malaysia",
    "local": "Malaysian brand on the move",
}

SERVICES = {
    "research": "Market research & audit",
    "performance": "Performance marketing",
    "activation": "Brand & experiential activation",
    "creative": "Creative media",
    "martech": "Marketing technology",
}

TRIGGER_WEIGHT = {
    "market_entry": 1.0,         # first store or first year in Malaysia: no local agency habit yet
    "agency_review": 0.9,        # a fixed-term agency appointment is ending
    "distribution_change": 0.9,  # a new distributor or a brand-run network needs launch support
    "ipo_listing": 0.9,          # fresh capital, store rollouts, more scrutiny on brand
    "store_rollout": 0.8,        # every new outlet needs local launch work
    "launch": 0.8,               # new product or sub-brand
    "experiential": 0.7,         # already spending on O2O: room to scale it
    "regional_expansion": 0.6,   # going abroad: home-market work may be handed out
}
HALF_LIFE_DAYS = 90
TIMING_CAP = 1.0

TIERS = [(76, "A"), (63, "B"), (0, "C")]

# Indicative first-year agency fees by scale band, in RM. Planning assumptions, editable on the page.
FEE_BY_SCALE = {1: 60_000, 2: 120_000, 3: 240_000, 4: 450_000, 5: 800_000}
DEFAULT_WIN_RATE = 0.20

# Who to meet, by lane. Titles only, never named people.
PERSONAS = {
    "grow": ["Brand Manager you already serve", "Head of Marketing", "Trade / Channel Marketing lead"],
    "entrant": ["Country Manager or franchise owner", "Head of Marketing, Malaysia", "Regional Brand Director (SEA hub)"],
    "local": ["Founder or CEO", "Head of Marketing / CMO", "Head of E-commerce or CRM"],
}

TRIGGER_ANGLE = {
    "market_entry": "New in Malaysia: the agency roster is not set yet.",
    "agency_review": "The current agency term ends with 2026: get on the list now.",
    "distribution_change": "Distribution is being rebuilt: every new showroom needs leads.",
    "ipo_listing": "Listed or listing: growth targets are public now.",
    "store_rollout": "Rolling out stores: each opening is a repeatable brief.",
    "launch": "New product in market: sell-through is the test.",
    "experiential": "Already investing in experiences: scale what worked.",
    "regional_expansion": "Leadership is busy abroad: home-market work can move to a partner.",
}

NEWS_RULES = [
    ("market_entry", ["first store", "first outlet", "debut", "enters malaysia", "flagship", "grand opening"]),
    ("store_rollout", ["new outlets", "new stores", "expansion", "opens", "outlets"]),
    ("agency_review", ["pitch", "agency of record", "appoints agency", "creative agency", "media agency"]),
    ("ipo_listing", ["ipo", "listing", "bursa"]),
    ("launch", ["launch", "new flavour", "new range", "sub-brand"]),
    ("distribution_change", ["distributor", "dealer"]),
]
