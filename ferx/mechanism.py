"""Clearing rules of the FER X Definitivo solar PV auction (round PC_FTV_2026_01).

Sources (see docs/mechanism.md for the article-by-article mapping):
  - Ministerial Decree 18 June 2026, art. 7-8 and Annex 2
  - MASE Directorial Decree no. 93 of 2 October 2026, art. 3 and Table 1
  - GSE Operating Rules, sections B.2.1 and B.4.4
  - GSE call for bids PC_FTV_2026_01 (2 December 2026)

Scope: ordinary solar PV ranking (not the NZIA ranking).

Inputs and outputs are plain floats, but every comparison that decides the
outcome (zone quotas, coefficient brackets, 5% rule, demand curve) is done on
integer kW and integer micro-EUR/MWh, so thresholds are not affected by floating
point. `demand_price` is a float helper for display only.
"""

from __future__ import annotations

from dataclasses import dataclass, field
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

_KW = 1_000          # kW per MW
_UE = 1_000_000      # micro-EUR per EUR


def _kw(mw: float) -> int:
    return round(mw * _KW)


def _ue(eur: float) -> int:
    return round(eur * _UE)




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
    r = rules or RULES_PV_2026
    excess = _kw(offered_mw) - _kw(r.zone_quota_mw[zone])
    if excess <= 0:
        return 0.0
    bracket = (excess - 1) // (1000 * _KW)   # exactly 1 GW still falls in the first bracket
    if bracket > 6:
        raise ValueError(f"{zone}: more than 7 GW beyond the quota; Table 1 is not defined")
    return r.zone_coefficient[zone][bracket]


def _demand_admits(taken_kw: int, poc: int, rules: "AuctionRules" = None) -> bool:
    """True if a block starting at taken_kw with ranking price poc is on or under the demand curve.

    A block that touches the curve at its starting point is admitted (Operating
    Rules B.4.4: the last accepted bid is the one that intersects the demand curve).
    """
    r = rules or RULES_PV_2026
    pes, pe, pei = _ue(r.price_upper), _ue(r.price_strike), _ue(r.price_lower)
    qmin, qobj, qmax = _kw(r.cap_min), _kw(r.cap_target), _kw(r.cap_max)
    if taken_kw >= qmax or poc > pes:
        return False
    if poc <= pei:
        return True
    if poc <= pe:       # segment target -> maximum
        return (taken_kw - qobj) * (pe - pei) <= (pe - poc) * (qmax - qobj)
    # segment minimum -> target (flat at the upper price up to the minimum contingent)
    return (taken_kw - qmin) * (pes - pe) <= (pes - poc) * (qobj - qmin)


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

    Ties in ranking price are ordered by input position, because the priority
    criteria of Decree art. 8 par. 6 need data that is not public. They are
    reported, and outcome_depends_on_tie tells whether a tie sits at the margin.
    """
    if intra_zone_order not in ("price", "submission"):
        raise ValueError("intra_zone_order must be 'price' or 'submission'")

    has_zones = rules.zone_quota_mw is not None
    pes, pe, pei = _ue(rules.price_upper), _ue(rules.price_strike), _ue(rules.price_lower)
    qobj = _kw(rules.cap_target)
    coef_cap = pes * 3 // 10     # Operating Rules B.4.4: min(0.3 * PES; CZM)

    rows = []
    seen = set()
    for pos, b in enumerate(bids):
        if b.id in seen:
            raise ValueError(f"duplicate bid id: {b.id}")
        seen.add(b.id)
        if has_zones and b.zone not in rules.zone_quota_mw:
            raise ValueError(f"unknown zone: {b.zone!r}")
        if not (b.mw > 0):
            raise ValueError(f"bid {b.id}: capacity must be positive")
        if not (0 <= b.price <= rules.price_upper):
            raise ValueError(f"bid {b.id}: price must be between 0 and {rules.price_upper}")
        rows.append({"pos": pos, "b": b, "q": _kw(b.mw), "p": _ue(b.price), "poc": _ue(b.price),
                     "in_quota": True, "x5": False, "acc": False})

    # Locational coefficient (DD 93 art. 3 par. 7): one bracket per zone, on all capacity
    # submitted in the zone; bids after the first one that exceeds the quota are penalised.
    zones = tuple(rules.zone_quota_mw) if has_zones else ()
    coef = {z: 0.0 for z in zones}
    offered = {z: 0 for z in zones}
    for r in rows:
        if has_zones:
            offered[r["b"].zone] += r["q"]
    zone_key = (lambda r: (r["p"], r["pos"])) if intra_zone_order == "price" else (lambda r: r["pos"])
    for z in zones:
        if zonal_coefficients:
            coef[z] = zone_coefficient(z, offered[z] / _KW, rules)
        penalty = min(_ue(coef[z]), coef_cap)
        quota = _kw(rules.zone_quota_mw[z])
        cumulative = 0
        crossed = False
        for r in sorted((r for r in rows if r["b"].zone == z), key=zone_key):
            r["in_quota"] = not crossed
            r["poc"] = r["p"] + (penalty if crossed else 0)
            cumulative += r["q"]
            if cumulative > quota:
                crossed = True

    ranked = sorted(rows, key=lambda r: (r["poc"], r["pos"]))
    ties = [(a["b"].id, b["b"].id) for a, b in zip(ranked, ranked[1:]) if a["poc"] == b["poc"]]

    # 5% rule (Decree art. 8 par. 3, Operating Rules B.4.4).
    submitted = sum(r["q"] for r in rows)
    below_strike = sum(r["q"] for r in rows if r["p"] < pe)
    triggered = rule_5pct and below_strike * 20 < qobj * 21
    if triggered:
        removed = 0
        for r in reversed(ranked):
            if removed * 20 >= submitted:
                break
            if r["p"] < pei:         # protected: offered price below the lower price
                continue
            r["x5"] = True           # assumption: whole bids, until 5% is reached
            removed += r["q"]

    taken = 0
    accepted = []
    stop_poc = None
    for r in ranked:
        if r["x5"]:
            continue
        if not _demand_admits(taken, r["poc"], rules):
            stop_poc = r["poc"]
            break
        r["acc"] = True
        accepted.append(r)
        taken += r["q"]          # the last accepted bid is admitted in full

    marginal = accepted[-1]["poc"] if accepted else None
    tie_at_margin = marginal is not None and stop_poc == marginal

    return ClearingResult(
        bids=[BidResult(r["b"].id, r["b"].zone, r["b"].mw, r["b"].price, r["poc"] / _UE,
                        r["in_quota"], r["x5"], r["acc"]) for r in rows],
        accepted_ids=[r["b"].id for r in accepted],
        total_mw=taken / _KW,
        marginal_ranking_price=None if marginal is None else marginal / _UE,
        zone_coefficient=coef,
        zone_offered_mw={z: offered[z] / _KW for z in zones},
        rule_5pct_triggered=triggered,
        ranking_price_ties=ties,
        outcome_depends_on_tie=tie_at_margin,
    )


def bids_from_rows(rows: Sequence[Sequence]) -> list[Bid]:
    """Helper: build bids from (id, zone, mw, price) rows."""
    return [Bid(str(i), z, float(m), float(p)) for i, z, m, p in rows]
