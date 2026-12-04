"""Tests for project economics. All input values are illustrative, not market data."""
import pytest

from ferx.finance import Project, economics, internal_rate_of_return, net_present_value

BASE = Project(capex_eur_per_kw=700, opex_eur_per_kw_year=15, yield_mwh_per_mw_year=1700, required_return=0.07)


def test_closed_form_without_degradation_or_market():
    # One-year life, contract on all energy: price must repay capex * (1 + r) + opex per MWh.
    p = Project(capex_eur_per_kw=100, opex_eur_per_kw_year=10, yield_mwh_per_mw_year=1000, required_return=0.10,
                lifetime_years=1, cfd_years=1, cfd_energy_share=1.0, degradation_per_year=0.0)
    assert economics(p).min_price_eur_mwh == pytest.approx((100_000 * 1.10 + 10_000) / 1000)


def test_annuity_case_matches_capital_recovery_factor():
    # 20-year life equal to the contract, all energy contracted, no degradation.
    r, n = 0.07, 20
    p = Project(capex_eur_per_kw=700, opex_eur_per_kw_year=15, yield_mwh_per_mw_year=1700, required_return=r,
                lifetime_years=n, cfd_years=n, cfd_energy_share=1.0, degradation_per_year=0.0)
    crf = r * (1 + r) ** n / ((1 + r) ** n - 1)
    assert economics(p).min_price_eur_mwh == pytest.approx((700_000 * crf + 15_000) / 1700)
    assert economics(p).simple_lcoe_eur_mwh == pytest.approx(economics(p).min_price_eur_mwh)


def test_npv_is_zero_at_the_minimum_price_and_irr_equals_required_return():
    e = economics(BASE)
    assert net_present_value(BASE, e.min_price_eur_mwh) == pytest.approx(0.0, abs=1e-6)
    assert internal_rate_of_return(BASE, e.min_price_eur_mwh) == pytest.approx(0.07, abs=1e-6)


def test_directions():
    floor = economics(BASE).min_price_eur_mwh
    more_sun = Project(**{**BASE.__dict__, "yield_mwh_per_mw_year": 1900})
    cheaper = Project(**{**BASE.__dict__, "capex_eur_per_kw": 600})
    greedier = Project(**{**BASE.__dict__, "required_return": 0.09})
    merchant = Project(**{**BASE.__dict__, "market_price_after_cfd": 40, "market_price_during_cfd": 40})
    assert economics(more_sun).min_price_eur_mwh < floor
    assert economics(cheaper).min_price_eur_mwh < floor
    assert economics(greedier).min_price_eur_mwh > floor
    assert economics(merchant).min_price_eur_mwh < floor


def test_price_below_floor_lowers_the_return():
    floor = economics(BASE).min_price_eur_mwh
    assert internal_rate_of_return(BASE, floor - 5) < 0.07
    assert internal_rate_of_return(BASE, 0.0) is None


def test_invalid_inputs():
    with pytest.raises(ValueError):
        Project(capex_eur_per_kw=0, opex_eur_per_kw_year=15, yield_mwh_per_mw_year=1700, required_return=0.07)
    with pytest.raises(ValueError):
        Project(capex_eur_per_kw=700, opex_eur_per_kw_year=15, yield_mwh_per_mw_year=1700, required_return=0.07,
                cfd_energy_share=1.2)
