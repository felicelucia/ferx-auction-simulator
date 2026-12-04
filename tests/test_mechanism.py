"""Tests for the clearing rules.

cases_independent.json holds 12 small cases whose expected results were worked
out by hand, from the legal texts, as part of a second, independent
implementation of the rules. Both implementations must agree on them.
"""
import json
from pathlib import Path

import pytest

from ferx.mechanism import (Bid, bids_from_rows, clear_auction, demand_price,
                            zone_coefficient)

CASES = json.loads((Path(__file__).parent / "cases_independent.json").read_text())


@pytest.mark.parametrize("case", CASES, ids=[f"case{c['n']}" for c in CASES])
def test_independent_cases(case):
    res = clear_auction(bids_from_rows(case["bids"]), rule_5pct=case["rule_5pct"])
    assert res.accepted_ids == case["accepted"]
    assert res.total_mw == pytest.approx(case["total_mw"], abs=1e-9)
    assert res.marginal_ranking_price == pytest.approx(case["marginal_ranking_price"], abs=1e-9)
    by_id = {b.id: b for b in res.bids}
    for bid_id, poc, in_quota, accepted in case["per_bid"]:
        assert by_id[bid_id].ranking_price == pytest.approx(poc, abs=1e-9)
        assert by_id[bid_id].in_quota == in_quota
        assert by_id[bid_id].accepted == accepted


def test_demand_curve_points():
    assert demand_price(0) == 100.071
    assert demand_price(210) == 100.071
    assert demand_price(350) == pytest.approx(84.271)
    assert demand_price(3500) == pytest.approx(68.470)
    assert demand_price(1925) == pytest.approx(76.3705)
    assert demand_price(3500.001) is None


def test_coefficient_brackets():
    q = 497.841  # Sicily quota
    assert zone_coefficient("SICI", q) == 0.0
    assert zone_coefficient("SICI", q + 0.001) == 6.2
    assert zone_coefficient("SICI", q + 1000) == 6.2        # exactly 1 GW: first bracket
    assert zone_coefficient("SICI", q + 1000.001) == 7.8
    assert zone_coefficient("SICI", q + 3000.001) == 28.5
    assert zone_coefficient("NORD", 5000) == 0.0
    with pytest.raises(ValueError):
        zone_coefficient("SUD", 486.425 + 7000.001)


def test_bracket_is_exact_with_decimal_capacities():
    # 352.06 + 0.002 + 1000 MW is exactly 1 GW beyond the Sardinia quota
    res = clear_auction([Bid("a", "SARD", 352.06, 50), Bid("b", "SARD", 0.002, 51),
                         Bid("c", "SARD", 1000, 55)], rule_5pct=False)
    assert res.zone_coefficient["SARD"] == 8.7


def test_bid_that_exceeds_the_quota_is_not_penalised():
    # DD 93 art. 3 par. 7: the coefficient applies to the bids AFTER the first one exceeding the quota
    res = clear_auction([Bid("a", "SICI", 400, 50), Bid("b", "SICI", 200, 52),
                         Bid("c", "SICI", 1500, 54), Bid("n", "NORD", 2000, 60)], rule_5pct=False)
    by_id = {b.id: b for b in res.bids}
    assert res.zone_coefficient["SICI"] == 7.8
    assert by_id["a"].ranking_price == 50 and by_id["b"].ranking_price == 52
    assert by_id["b"].in_quota and not by_id["c"].in_quota
    assert by_id["c"].ranking_price == pytest.approx(61.8)
    assert by_id["c"].price == 54                      # paid as bid


def test_last_accepted_bid_is_admitted_in_full():
    res = clear_auction([Bid("a", "NORD", 3400, 60), Bid("b", "NORD", 300, 65),
                         Bid("c", "NORD", 50, 66)], rule_5pct=False)
    assert res.accepted_ids == ["a", "b"]
    assert res.total_mw == 3700


def test_no_award_once_maximum_is_reached():
    res = clear_auction([Bid("a", "NORD", 3500, 60), Bid("b", "NORD", 10, 61)], rule_5pct=False)
    assert res.accepted_ids == ["a"]


def test_ranking_price_ties_are_reported():
    res = clear_auction([Bid("a", "NORD", 3400, 60), Bid("b", "NORD", 200, 65),
                         Bid("c", "CNOR", 200, 65)], rule_5pct=False)
    assert res.ranking_price_ties == [("b", "c")]
    assert res.outcome_depends_on_tie


def test_input_validation():
    with pytest.raises(ValueError):
        clear_auction([Bid("a", "nord", 10, 60)])
    with pytest.raises(ValueError):
        clear_auction([Bid("a", "NORD", 0, 60)])
    with pytest.raises(ValueError):
        clear_auction([Bid("a", "NORD", 10, 101)])
    with pytest.raises(ValueError):
        clear_auction([Bid("a", "NORD", 10, 60), Bid("a", "NORD", 10, 61)])


def test_alternative_reading_submission_order():
    bids = [Bid("late_cheap", "SICI", 400, 50), Bid("x", "SICI", 1500, 54), Bid("n", "NORD", 2000, 60)]
    first = [bids[1], bids[0], bids[2]]          # the expensive Sicilian bid was submitted first
    by_price = {b.id: b for b in clear_auction(first, rule_5pct=False).bids}
    by_time = {b.id: b for b in clear_auction(first, rule_5pct=False, intra_zone_order="submission").bids}
    assert by_price["late_cheap"].in_quota and by_price["x"].in_quota       # x is the bid that exceeds the quota
    assert by_time["x"].in_quota and not by_time["late_cheap"].in_quota     # quota already exceeded by x


def test_zone_filled_exactly_to_its_quota_has_no_coefficient():
    res = clear_auction([Bid("a", "SICI", 400, 50), Bid("b", "SICI", 97.841, 52),      # 400 + 97.841 = quota
                         Bid("n", "NORD", 2000, 60)], rule_5pct=False)
    assert res.zone_coefficient["SICI"] == 0.0
    assert all(b.in_quota for b in res.bids)


def test_bid_after_a_zone_reaches_exactly_its_quota_is_the_exempt_one():
    q = 497.841
    res = clear_auction([Bid("a", "SICI", q, 50), Bid("b", "SICI", 100, 52), Bid("c", "SICI", 100, 53),
                         Bid("n", "NORD", 2000, 60)], rule_5pct=False)
    by_id = {b.id: b for b in res.bids}
    assert by_id["b"].in_quota            # first bid that makes the zone exceed the quota
    assert not by_id["c"].in_quota
    assert by_id["c"].ranking_price == pytest.approx(53 + 6.2)


def test_price_limits():
    res = clear_auction([Bid("free", "NORD", 10, 0.0), Bid("top", "NORD", 10, 100.071)], rule_5pct=False)
    assert res.accepted_ids == ["free", "top"]
    with pytest.raises(ValueError):
        clear_auction([Bid("neg", "NORD", 10, -0.01)])


def test_tie_on_a_vertical_step_is_flagged():
    # two bids at the same ranking price, only one fits under the demand curve
    res = clear_auction([Bid("a", "NORD", 3300, 60), Bid("b", "NORD", 150, 68.0), Bid("c", "CNOR", 150, 68.0),
                         Bid("d", "NORD", 150, 68.0)], rule_5pct=False)
    assert res.outcome_depends_on_tie


# --- Counterexamples found by the independent reviewer (second implementation) ---

def test_prices_are_not_rounded():
    # The demand price at 370.191 MW is 84.169718098...; a bid at 84.1697181 is just above it.
    res = clear_auction([Bid("a", "NORD", 370.191, 50.0355), Bid("b", "NORD", 20, 84.1697181),
                         Bid("c", "NORD", 10, 94.06674)], rule_5pct=False)
    assert res.accepted_ids == ["a"]


def test_capacities_are_not_rounded():
    # 3499.9996 MW leaves room under the maximum: the next bid is admitted in full.
    res = clear_auction([Bid("a", "NORD", 3499.9996, 50.0355), Bid("b", "NORD", 2, 60.0426),
                         Bid("c", "NORD", 10, 70.0497)], rule_5pct=False)
    assert res.accepted_ids == ["a", "b"]
    assert res.total_mw == pytest.approx(3501.9996)


def test_tie_created_by_a_coefficient_is_flagged_in_both_input_orders():
    a, b, c = Bid("a", "SICI", 500, 50), Bid("b", "SICI", 500, 53.8), Bid("c", "NORD", 3000, 60)
    assert clear_auction([a, b, c], rule_5pct=False).outcome_depends_on_tie      # b gets +6.2 -> 60, same as c
    assert clear_auction([a, c, b], rule_5pct=False).outcome_depends_on_tie


def test_tie_inside_the_zone_quota_is_flagged():
    bids = [Bid("a", "SICI", 500, 50), Bid("b", "SICI", 100, 50), Bid("n", "NORD", 3000, 55)]
    assert clear_auction(bids, rule_5pct=False).outcome_depends_on_tie


def test_tie_in_the_5pct_exclusion_is_flagged():
    bids = [Bid("a", "NORD", 179, 60), Bid("b", "NORD", 10, 90), Bid("c", "NORD", 11, 90)]
    assert clear_auction(bids, rule_5pct=True).outcome_depends_on_tie


def test_ties_that_do_not_matter_are_not_flagged():
    bids = [Bid("a", "NORD", 100, 50), Bid("b", "NORD", 100, 50), Bid("c", "NORD", 100, 60)]
    res = clear_auction(bids, rule_5pct=False)
    assert res.ranking_price_ties == [("a", "b")]
    assert not res.outcome_depends_on_tie
