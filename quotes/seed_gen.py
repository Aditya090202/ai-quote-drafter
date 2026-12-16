"""Deterministic synthetic seed data: 3 businesses, their price books, and 150 past quotes.

Each business has pricing *habits* that are not stated in the job text and can only be
learned from its past quotes (this is what makes retrieval matter):

- Green Acres Landscaping adds a flat HAUL_AWAY when trimming 8+ shrubs or doing leaf cleanup,
  and quotes leaf cleanup in hours ("half a day" = 4 hours).
- Brightline Painting adds PREP_HOUR = ceil(painted sq ft / 250), primes walls on a color change,
  and measures rooms as 2 * (L + W) * 8 ft of wall.
- FlowRight Plumbing always charges a TRIP_FEE, bills 1 LABOR_HOUR per fixture (3 for a water
  heater, minimum 1), and adds one PARTS_KIT per faucet or toilet.

The ground truth is synthetic, so evals measure "did the model learn this business's habits from
retrieved examples", not real-world pricing accuracy. That caveat is stated in the README.
"""

from __future__ import annotations

import math
import random
from dataclasses import dataclass, field
from decimal import Decimal

PRICE_BOOKS: dict[str, dict] = {
    "green-acres": {
        "name": "Green Acres Landscaping",
        "trade": "landscaping",
        "items": [
            ("MULCH_BED", "Mulch install, per bed", "bed", "85.00"),
            ("SHRUB_TRIM", "Shrub trimming", "shrub", "12.00"),
            ("HAUL_AWAY", "Debris haul-away", "flat", "75.00"),
            ("MOW_VISIT", "Lawn mowing", "visit", "55.00"),
            ("LEAF_CLEANUP", "Leaf cleanup", "hour", "60.00"),
            ("EDGING", "Bed edging", "linear ft", "2.50"),
            ("PLANT_INSTALL", "Install perennials/annuals", "plant", "18.00"),
            ("AERATION", "Core aeration", "visit", "120.00"),
        ],
    },
    "brightline": {
        "name": "Brightline Painting",
        "trade": "painting",
        "items": [
            ("INT_WALL_SQFT", "Interior walls, 2 coats", "sq ft", "1.85"),
            ("CEILING_SQFT", "Ceilings, 2 coats", "sq ft", "1.40"),
            ("TRIM_LF", "Baseboard and trim", "linear ft", "2.25"),
            ("DOOR", "Interior door, both sides", "each", "65.00"),
            ("CABINET_DOOR", "Cabinet door refinish", "each", "45.00"),
            ("EXT_SIDING_SQFT", "Exterior siding, 2 coats", "sq ft", "2.60"),
            ("PREP_HOUR", "Prep: patch, sand, mask, cover", "hour", "55.00"),
            ("PRIMER_SQFT", "Primer coat", "sq ft", "0.65"),
            ("COLOR_CONSULT", "Color consultation", "flat", "50.00"),
        ],
    },
    "flowright": {
        "name": "FlowRight Plumbing",
        "trade": "plumbing",
        "items": [
            ("TRIP_FEE", "Service call / trip fee", "flat", "89.00"),
            ("LABOR_HOUR", "Plumber labor", "hour", "115.00"),
            ("FAUCET_INSTALL", "Faucet install", "each", "150.00"),
            ("TOILET_INSTALL", "Toilet install", "each", "225.00"),
            ("WATER_HEATER_40", "40-gal water heater, supply and install", "each", "1150.00"),
            ("DRAIN_CLEAR", "Drain clearing", "each", "175.00"),
            ("GARBAGE_DISPOSAL", "Garbage disposal, supply and install", "each", "260.00"),
            ("SHUTOFF_VALVE", "Shutoff valve replacement", "each", "95.00"),
            ("PARTS_KIT", "Supply lines, wax ring, fittings", "kit", "35.00"),
        ],
    },
}

QUOTES_PER_BUSINESS = 50
HOLDOUT_EVERY = 5  # every 5th generated quote is held out -> 10 per business, 30 total


@dataclass
class Job:
    phrases: list[str] = field(default_factory=list)
    lines: dict[str, Decimal] = field(default_factory=dict)

    def add(self, code: str, qty: float | int | Decimal) -> None:
        self.lines[code] = self.lines.get(code, Decimal(0)) + Decimal(str(qty))


def _join(rng: random.Random, phrases: list[str]) -> str:
    if len(phrases) == 1:
        text = phrases[0]
    else:
        sep = rng.choice([", ", "; ", ". Also "])
        text = sep.join(phrases[:-1]) + rng.choice([" and ", ", plus ", ". Also "]) + phrases[-1]
    text = text[0].upper() + text[1:]
    return text


def _landscaping(rng: random.Random) -> Job:
    job = Job()
    tasks = rng.sample(
        ["mulch", "shrubs", "mow", "leaves", "edging", "plants", "aerate"],
        k=rng.choice([1, 2, 2, 3]),
    )
    for t in tasks:
        if t == "mulch":
            n = rng.randint(2, 10)
            job.phrases.append(
                rng.choice(
                    [
                        f"mulch {n} beds",
                        f"fresh mulch in {n} flower beds",
                        f"re-mulch all {n} beds",
                    ]
                )
            )
            job.add("MULCH_BED", n)
        elif t == "shrubs":
            n = rng.randint(3, 20)
            job.phrases.append(
                rng.choice(
                    [
                        f"trim {n} shrubs",
                        f"prune {n} bushes",
                        f"shape up the {n} hedges out front",
                    ]
                )
            )
            job.add("SHRUB_TRIM", n)
        elif t == "mow":
            job.phrases.append(rng.choice(["mow the lawn", "one mow", "cut the grass"]))
            job.add("MOW_VISIT", 1)
        elif t == "leaves":
            hours, words = rng.choice(
                [
                    (2, "a quick leaf cleanup"),
                    (4, "leaf cleanup, about half a day of leaves"),
                    (8, "a full day of leaf cleanup"),
                    (3, "leaf cleanup for a small yard"),
                ]
            )
            job.phrases.append(words)
            job.add("LEAF_CLEANUP", hours)
        elif t == "edging":
            ft = rng.choice([40, 60, 80, 100, 150])
            job.phrases.append(rng.choice([f"edge about {ft} ft of beds", f"{ft} feet of edging"]))
            job.add("EDGING", ft)
        elif t == "plants":
            n = rng.randint(6, 30)
            job.phrases.append(rng.choice([f"plant {n} perennials", f"put in {n} annuals"]))
            job.add("PLANT_INSTALL", n)
        elif t == "aerate":
            job.phrases.append(rng.choice(["aerate the lawn", "core aeration"]))
            job.add("AERATION", 1)
    if job.lines.get("SHRUB_TRIM", 0) >= 8 or "LEAF_CLEANUP" in job.lines:
        job.add("HAUL_AWAY", 1)  # habit: never written in the request
    return job


def _painting(rng: random.Random) -> Job:
    job = Job()
    painted = Decimal(0)
    rooms = rng.choice([0, 1, 1, 2])
    for _ in range(rooms):
        length, width = rng.choice([(10, 12), (12, 14), (11, 13), (14, 16), (9, 10)])
        room = rng.choice(["bedroom", "living room", "office", "dining room", "nursery"])
        walls = 2 * (length + width) * 8
        if rng.random() < 0.5:
            job.phrases.append(f"paint a {length}x{width} {room}, 8 ft ceilings")
        else:
            job.phrases.append(f"repaint the {room} walls (about {walls} sq ft)")
        job.add("INT_WALL_SQFT", walls)
        painted += walls
        if rng.random() < 0.4:
            job.phrases.append(f"do the {room} ceiling too ({length * width} sq ft)")
            job.add("CEILING_SQFT", length * width)
            painted += length * width
    if rooms and rng.random() < 0.35:
        job.phrases.append(
            rng.choice(["going from a dark red to off-white", "big color change, navy to white"])
        )
        job.add("PRIMER_SQFT", job.lines["INT_WALL_SQFT"])
    if rng.random() < 0.4:
        n = rng.randint(2, 8)
        job.phrases.append(f"paint {n} interior doors")
        job.add("DOOR", n)
    if rng.random() < 0.3:
        lf = rng.choice([60, 90, 120, 180])
        job.phrases.append(f"baseboards, roughly {lf} linear ft")
        job.add("TRIM_LF", lf)
    if rng.random() < 0.25 or not job.lines:
        n = rng.choice([12, 18, 24, 30])
        job.phrases.append(f"refinish {n} kitchen cabinet doors")
        job.add("CABINET_DOOR", n)
    if rng.random() < 0.2:
        sqft = rng.choice([800, 1200, 1600])
        job.phrases.append(f"exterior siding, about {sqft} sq ft")
        job.add("EXT_SIDING_SQFT", sqft)
        painted += sqft
    if rng.random() < 0.2:
        job.phrases.append("need help picking colors")
        job.add("COLOR_CONSULT", 1)
    if painted:
        job.add("PREP_HOUR", math.ceil(painted / 250))  # habit
    return job


def _plumbing(rng: random.Random) -> Job:
    job = Job()
    fixtures = 0
    labor = 0
    for t in rng.sample(
        ["faucet", "toilet", "heater", "drain", "disposal", "valve"], k=rng.choice([1, 1, 2, 2, 3])
    ):
        if t == "faucet":
            n = rng.choice([1, 1, 2])
            job.phrases.append(
                rng.choice(
                    [
                        f"replace {n} bathroom faucet{'s' * (n > 1)}",
                        f"install {n} new kitchen faucet{'s' * (n > 1)}",
                    ]
                )
            )
            job.add("FAUCET_INSTALL", n)
            job.add("PARTS_KIT", n)
            fixtures += n
        elif t == "toilet":
            n = rng.choice([1, 1, 2])
            job.phrases.append(
                rng.choice(
                    [
                        f"swap out {n} toilet{'s' * (n > 1)}",
                        f"{n} running toilet{'s' * (n > 1)}, just replace "
                        f"{'them' if n > 1 else 'it'}",
                    ]
                )
            )
            job.add("TOILET_INSTALL", n)
            job.add("PARTS_KIT", n)
            fixtures += n
        elif t == "heater":
            job.phrases.append(
                rng.choice(
                    ["water heater is leaking, replace with a 40 gallon", "new 40 gal water heater"]
                )
            )
            job.add("WATER_HEATER_40", 1)
            labor += 3
        elif t == "drain":
            n = rng.choice([1, 2])
            job.phrases.append(
                rng.choice(
                    [
                        f"{n} clogged drain{'s' * (n > 1)}",
                        "shower drain backing up" if n == 1 else "kitchen and tub drains both slow",
                    ]
                )
            )
            job.add("DRAIN_CLEAR", n)
            fixtures += n
        elif t == "disposal":
            job.phrases.append(
                rng.choice(
                    ["garbage disposal died, put in a new one", "install a garbage disposal"]
                )
            )
            job.add("GARBAGE_DISPOSAL", 1)
            fixtures += 1
        elif t == "valve":
            n = rng.choice([1, 2, 3])
            job.phrases.append(f"replace {n} shutoff valve{'s' * (n > 1)} under the sinks")
            job.add("SHUTOFF_VALVE", n)
            fixtures += n
    job.add("TRIP_FEE", 1)  # habit: always
    job.add("LABOR_HOUR", max(1, fixtures + labor))  # habit
    return job


GENERATORS = {"landscaping": _landscaping, "painting": _painting, "plumbing": _plumbing}


def generate(seed: int = 42) -> dict:
    """Return {"businesses": [...], "past_quotes": [...], "holdout": [...]}."""
    rng = random.Random(seed)
    businesses, library, holdout = [], [], []
    for slug, spec in PRICE_BOOKS.items():
        prices = {code: Decimal(price) for code, _, _, price in spec["items"]}
        businesses.append(
            {
                "slug": slug,
                "name": spec["name"],
                "trade": spec["trade"],
                "price_book": [
                    {"code": c, "name": n, "unit": u, "unit_price": p}
                    for c, n, u, p in spec["items"]
                ],
            }
        )
        for i in range(QUOTES_PER_BUSINESS):
            job = GENERATORS[spec["trade"]](rng)
            total = sum((q * prices[c] for c, q in job.lines.items()), Decimal(0))
            record = {
                "external_id": f"{slug}-{i:03d}",
                "business": slug,
                "trade": spec["trade"],
                "job_text": _join(rng, job.phrases) + ".",
                "lines": [{"code": c, "quantity": str(q)} for c, q in job.lines.items()],
                "total": str(total.quantize(Decimal("0.01"))),
            }
            (holdout if i % HOLDOUT_EVERY == HOLDOUT_EVERY - 1 else library).append(record)
    return {"businesses": businesses, "past_quotes": library, "holdout": holdout}
