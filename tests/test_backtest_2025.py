"""Backtest: the clearing rules must reproduce the published 2025 PV ranking."""
import csv
from pathlib import Path

from ferx.mechanism import RULES_PV_2025, Bid, clear_auction, demand_price

ROWS = list(csv.DictReader((Path(__file__).parent.parent / "data" / "pv_2025_bids.csv").open()))


def _bids(tables):
    return [Bid(r["id"], r["zone"], float(r["mw"]), RULES_PV_2025.price_upper * (1 - float(r["rebate_pct"]) / 100)) for r in ROWS if r["table"] in tables]


def test_published_ranking_is_reproduced():
    res = clear_auction(_bids({"admitted", "not_admitted"}), rules=RULES_PV_2025)
    admitted = {r["id"] for r in ROWS if r["table"] == "admitted"}
    assert set(res.accepted_ids) == admitted            # all 474 winners, none of the 232 others
    assert len(res.accepted_ids) == 474
    assert abs(res.total_mw - 7697.6) < 0.5             # GSE: 7,697.6 MW
    assert not res.rule_5pct_triggered
    assert not res.outcome_depends_on_tie
    top = max(b.price for b in res.bids if b.accepted)
    assert abs(top - 62.675) < 0.001                    # GSE: highest awarded price 62.675
    avg = sum(b.price * b.mw for b in res.bids if b.accepted) / res.total_mw
    assert abs(avg - 56.825) < 0.001                    # GSE: weighted average 56.825


def test_auction_stopped_on_the_demand_curve_not_at_the_maximum():
    res = clear_auction(_bids({"admitted", "not_admitted"}), rules=RULES_PV_2025)
    by_id = {b.id: b for b in res.bids}
    last = by_id[res.accepted_ids[-1]]
    start = res.total_mw - last.mw
    assert res.total_mw < RULES_PV_2025.cap_max
    assert last.price <= demand_price(start, RULES_PV_2025)             # last winner starts under the curve
    first_out = min(b.price for b in res.bids if not b.accepted)
    assert first_out > demand_price(res.total_mw, RULES_PV_2025)        # next bid is above it
