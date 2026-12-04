"""Clearing rules of the FER X Definitivo solar PV auction (round PC_FTV_2026_01).

Sources (see docs/mechanism.md for the article-by-article mapping):
  - Ministerial Decree 18 June 2026, art. 7-8 and Annex 2
  - MASE Directorial Decree no. 93 of 2 October 2026, art. 3 and Table 1
  - GSE Operating Rules, sections B.2.1 and B.4.4
  - GSE call for bids PC_FTV_2026_01 (2 December 2026)

Scope: ordinary solar PV ranking (not the NZIA ranking).

Inputs and outputs are plain floats, but every comparison that decides the
outcome (zone quotas, coefficient brackets, 5% rule, demand curve) is done with
exact rational arithmetic on the decimal value of each input, with no rounding
of prices or capacities. `demand_price` is a float helper for display only.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from fractions import Fraction
from math import ceil
from typing import Iterable, Sequence

ZONES = ("NORD", "CNOR", "CSUD", "SUD", "CALA", "SICI", "SARD")

# Call PC_FTV_2026_01: prices in EUR/MWh, capacities in MW.
PRICE_UPPER = 100.071   # Prezzo di Esercizio Superiore (PES)
PRICE_STRIKE = 84.271   # Prezzo di Esercizio (PE)
PRICE_LOWER = 68.470    # Prezzo di Esercizio Inferiore (PEI)
CAP_MIN = 210.0         # minimum contingent
CAP_TARGET = 350.0      # target contingent
CAP_MAX = 3500.0        # maximum contingent

# Penalty-free quota per market zone, MW (GSE call, DD 93 art. 3 par. 8).
ZONE_QUOTA_MW = {
    "NORD": 1177.072, "CNOR": 340.909, "CSUD": 469.845, "SUD": 486.425,
    "CALA": 175.845, "SICI": 497.841, "SARD": 352.062,
}

# DD 93 Table 1: locational coefficient in EUR/MWh by bracket of S = PcompZ - QZ.
# Brackets: S <= 1 GW, 1 < S <= 2, ..., 6 < S <= 7 GW.
ZONE_COEFFICIENT = {
    "SARD": (8.7, 21.4, 28.5, 28.5, 28.5, 28.5, 28.5),
    "SICI": (6.2, 7.8, 11.9, 28.5, 28.5, 28.5, 28.5),
    "CALA": (2.5, 2.6, 3.5, 6.1, 8.7, 13.2, 24.3),
    "SUD": (2.1, 2.2, 2.4, 3.2, 4.1, 5.5, 8.5),
    "CSUD": (1.0, 1.2, 1.3, 1.5, 1.7, 1.8, 1.9),
    "NORD": (0.0,) * 7,
    "CNOR": (0.0,) * 7,
}



@dataclass(frozen=True)
class AuctionRules:
    """Parameters of one auction round. Prices in EUR/MWh, capacities in MW."""

    name: str
    price_upper: float
    price_strike: float
    price_lower: float
    cap_min: float
    cap_target: float
    cap_max: float
    zone_quota_mw: dict | None = None        # None: no locational coefficients in this round
    zone_coefficient: dict | None = None


# FER X Definitivo, solar PV, first round (call PC_FTV_2026_01).
RULES_PV_2026 = AuctionRules("PC_FTV_2026_01", PRICE_UPPER, PRICE_STRIKE, PRICE_LOWER,
                             CAP_MIN, CAP_TARGET, CAP_MAX, ZONE_QUOTA_MW, ZONE_COEFFICIENT)

# FER X Transitorio, solar PV, 2025 round (call PC_FTV_2025_01). Ranking on offered price only:
# no locational coefficients (Transitorio Operating Rules A.4.5). The +10/+4 EUR/MWh premiums
# for northern and central regions changed the tariff paid, not the ranking.
RULES_PV_2025 = AuctionRules("PC_FTV_2025_01", 90.689, 76.369, 62.050, 600.0, 1000.0, 8000.0)



def _x(value: float) -> Fraction:
    """Exact rational value of a decimal input (84.1697181 stays 84.1697181)."""
    return Fraction(str(value))


@dataclass(frozen=True)
class Bid:
    """One valid, submitted bid.

    price is the offered price POF = PES * (1 - rebate), in EUR/MWh.
    mw is the capacity share used for the supply curve and the award.
    """

    id: str
    zone: str
    mw: float
    price: float


@dataclass
class BidResult:
    id: str
    zone: str
    mw: float
    price: float              # POF: what the bidder is paid if accepted
    ranking_price: float      # POC: price used for the ranking
    in_quota: bool            # True if no locational coefficient was added
    excluded_5pct: bool
    accepted: bool


@dataclass
class ClearingResult:
    bids: list[BidResult]                 # same order as the input
    accepted_ids: list[str]               # ascending ranking price
    total_mw: float
    marginal_ranking_price: float | None  # POC of the last accepted bid
    zone_coefficient: dict[str, float]    # EUR/MWh applied beyond the quota
    zone_offered_mw: dict[str, float]
    rule_5pct_triggered: bool
    ranking_price_ties: list[tuple[str, str]] = field(default_factory=list)
    outcome_depends_on_tie: bool = False


def demand_price(mw: float, rules: "AuctionRules" = None) -> float | None:
    """Price the buyer is willing to pay at a cumulative quantity (Annex 2).

    Returns None beyond the maximum contingent.
    """
    r = rules or RULES_PV_2026
    if mw > r.cap_max:
        return None
    if mw <= r.cap_min:
        return r.price_upper
    if mw <= r.cap_target:
        return r.price_upper + (r.price_strike - r.price_upper) * (mw - r.cap_min) / (r.cap_target - r.cap_min)
    return r.price_strike + (r.price_lower - r.price_strike) * (mw - r.cap_target) / (r.cap_max - r.cap_target)


def zone_coefficient(zone: str, offered_mw: float, rules: "AuctionRules" = None) -> float:
    """Locational coefficient for a zone given all capacity submitted there."""
    return _coefficient(zone, _x(offered_mw), rules or RULES_PV_2026)


def _coefficient(zone: str, offered: Fraction, rules: "AuctionRules") -> float:
    excess = offered - _x(rules.zone_quota_mw[zone])
    if excess <= 0:
        return 0.0
    bracket = ceil(excess / 1000) - 1        # exactly 1 GW still falls in the first bracket
    if bracket > 6:
        raise ValueError(f"{zone}: more than 7 GW beyond the quota; Table 1 is not defined")
    return rules.zone_coefficient[zone][bracket]


def _demand_admits(taken: Fraction, poc: Fraction, rules: "AuctionRules" = None) -> bool:
    """True if a block starting at `taken` MW with ranking price `poc` is on or under the demand curve.

    A block that touches the curve at its starting point is admitted (Operating
    Rules B.4.4: the last accepted bid is the one that intersects the demand curve).
    The texts do not settle this corner case beyond doubt; it only matters for exact equality.
    """
    r = rules or RULES_PV_2026
    pes, pe, pei = _x(r.price_upper), _x(r.price_strike), _x(r.price_lower)
    qmin, qobj, qmax = _x(r.cap_min), _x(r.cap_target), _x(r.cap_max)
    if taken >= qmax or poc > pes:
        return False
    if poc <= pei:
        return True
    if poc <= pe:       # segment target -> maximum
        return (taken - qobj) * (pe - pei) <= (pe - poc) * (qmax - qobj)
    # segment minimum -> target (flat at the upper price up to the minimum contingent)
    return (taken - qmin) * (pes - pe) <= (pes - poc) * (qobj - qmin)


def _clear(bids, rules, zonal_coefficients, rule_5pct, intra_zone_order, tie):
    """One clearing pass. `tie` is +1 or -1: the direction in which equal keys are ordered."""
    has_zones = rules.zone_quota_mw is not None
    pe, pei = _x(rules.price_strike), _x(rules.price_lower)
    qobj = _x(rules.cap_target)
    coef_cap = _x(rules.price_upper) * 3 / 10     # Operating Rules B.4.4: min(0.3 * PES; CZM)

    rows = [{"pos": pos, "b": b, "q": _x(b.mw), "p": _x(b.price), "poc": _x(b.price),
             "in_quota": True, "x5": False, "acc": False} for pos, b in enumerate(bids)]

    # Locational coefficient (DD 93 art. 3 par. 7): one bracket per zone, on all capacity
    # submitted in the zone; bids after the first one that exceeds the quota are penalised.
    zones = tuple(rules.zone_quota_mw) if has_zones else ()
    coef = {z: 0.0 for z in zones}
    offered = {z: Fraction(0) for z in zones}
    for r in rows:
        if has_zones:
            offered[r["b"].zone] += r["q"]
    if intra_zone_order == "price":
        zone_key = lambda r: (r["p"], tie * r["pos"])
    else:
        zone_key = lambda r: r["pos"]
    for z in zones:
        if zonal_coefficients:
            coef[z] = _coefficient(z, offered[z], rules)
        penalty = min(_x(coef[z]), coef_cap)
        quota = _x(rules.zone_quota_mw[z])
        cumulative = Fraction(0)
        crossed = False
        for r in sorted((r for r in rows if r["b"].zone == z), key=zone_key):
            r["in_quota"] = not crossed
            r["poc"] = r["p"] + (penalty if crossed else 0)
            cumulative += r["q"]
            if cumulative > quota:
                crossed = True

    ranked = sorted(rows, key=lambda r: (r["poc"], tie * r["pos"]))

    # 5% rule (Decree art. 8 par. 3, Operating Rules B.4.4).
    submitted = sum(r["q"] for r in rows)
    below_strike = sum(r["q"] for r in rows if r["p"] < pe)
    triggered = rule_5pct and below_strike * 20 < qobj * 21
    if triggered:
        removed = Fraction(0)
        for r in reversed(ranked):
            if removed * 20 >= submitted:
                break
            if r["p"] < pei:         # protected: offered price below the lower price
                continue
            r["x5"] = True           # assumption: whole bids, until 5% is reached
            removed += r["q"]

    taken = Fraction(0)
    accepted = []
    for r in ranked:
        if r["x5"]:
            continue
        if not _demand_admits(taken, r["poc"], rules):
            break
        r["acc"] = True
        accepted.append(r)
        taken += r["q"]          # the last accepted bid is admitted in full
    return rows, ranked, accepted, taken, coef, offered, triggered


def clear_auction(
    bids: Iterable[Bid],
    *,
    rules: AuctionRules = RULES_PV_2026,
    zonal_coefficients: bool = True,
    rule_5pct: bool = True,
    intra_zone_order: str = "price",
) -> ClearingResult:
    """Rank the bids and select the accepted ones.

    intra_zone_order: how bids fill a zone's penalty-free quota. The texts say
    "in ordine di merito" without defining it. "price" (default) uses ascending
    offered price, the usual meaning of merit order in Italian electricity
    regulation. "submission" uses the order of the input list, to test the
    alternative reading that bids fill the quota in order of submission.

    Ties. Equal prices are resolved in the legal texts by priority criteria that
    need data that is not public (Decree art. 8 par. 6). Here ties follow the
    input order. The clearing is run twice, with ties in input order and in
    reverse order: if the accepted bids, the zone-quota exemptions or the 5%
    exclusions differ, outcome_depends_on_tie is True and the result should not
    be trusted without the priority data.
    """
    if intra_zone_order not in ("price", "submission"):
        raise ValueError("intra_zone_order must be 'price' or 'submission'")
    bids = list(bids)
    has_zones = rules.zone_quota_mw is not None
    seen = set()
    for b in bids:
        if b.id in seen:
            raise ValueError(f"duplicate bid id: {b.id}")
        seen.add(b.id)
        if has_zones and b.zone not in rules.zone_quota_mw:
            raise ValueError(f"unknown zone: {b.zone!r}")
        if not (b.mw > 0):
            raise ValueError(f"bid {b.id}: capacity must be positive")
        if not (0 <= b.price <= rules.price_upper):
            raise ValueError(f"bid {b.id}: price must be between 0 and {rules.price_upper}")

    args = (bids, rules, zonal_coefficients, rule_5pct, intra_zone_order)
    rows, ranked, accepted, taken, coef, offered, triggered = _clear(*args, tie=1)
    rows_rev = _clear(*args, tie=-1)[0]
    signature = lambda rs: [(r["acc"], r["in_quota"], r["x5"]) for r in rs]
    depends_on_tie = signature(rows) != signature(rows_rev)

    ties = [(a["b"].id, b["b"].id) for a, b in zip(ranked, ranked[1:]) if a["poc"] == b["poc"]]
    marginal = accepted[-1]["poc"] if accepted else None
    zones = tuple(rules.zone_quota_mw) if has_zones else ()
    return ClearingResult(
        bids=[BidResult(r["b"].id, r["b"].zone, r["b"].mw, r["b"].price, float(r["poc"]),
                        r["in_quota"], r["x5"], r["acc"]) for r in rows],
        accepted_ids=[r["b"].id for r in accepted],
        total_mw=float(taken),
        marginal_ranking_price=None if marginal is None else float(marginal),
        zone_coefficient=coef,
        zone_offered_mw={z: float(offered[z]) for z in zones},
        rule_5pct_triggered=triggered,
        ranking_price_ties=ties,
        outcome_depends_on_tie=depends_on_tie,
    )


def bids_from_rows(rows: Sequence[Sequence]) -> list[Bid]:
    """Helper: build bids from (id, zone, mw, price) rows."""
    return [Bid(str(i), z, float(m), float(p)) for i, z, m, p in rows]
