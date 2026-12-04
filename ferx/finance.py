"""Project economics: the lowest awarded price at which a project is still worth building.

The awarded price of a FER X auction is paid for 20 years on 95% of the energy
(two-way contract for difference). The rest of the energy, and all energy after
the contract ends, is sold at market prices that the user must assume.

The minimum acceptable price is the awarded price that makes the net present
value of the project equal to zero at the investor's required return. It is the
bidder's floor: bidding below it destroys value, whatever the others do.

Simplifications (see docs/finance.md): annual steps, real terms (no inflation),
no taxes, no debt structure, no residual value, costs paid at the end of each year.
After the contract the plant runs only in years when market revenue covers operating cost.
All example values in the tests are illustrative, not market data.
"""

from __future__ import annotations

from dataclasses import dataclass

CFD_YEARS = 20          # duration of the contract (Decree; EC decision SA.115180)
CFD_ENERGY_SHARE = 0.95  # share of energy covered for plants above 1 MW


@dataclass(frozen=True)
class Project:
    """Inputs for one project. Money in EUR, energy in MWh, capacity in MW."""

    capex_eur_per_kw: float            # total investment per kW
    opex_eur_per_kw_year: float        # yearly operating cost per kW
    yield_mwh_per_mw_year: float       # first-year production per MW (equivalent hours)
    required_return: float             # yearly real discount rate, e.g. 0.07
    lifetime_years: int = 30
    degradation_per_year: float = 0.004
    market_price_during_cfd: float = 0.0   # EUR/MWh captured on the 5% outside the contract
    market_price_after_cfd: float = 0.0    # EUR/MWh captured after year 20
    cfd_years: int = CFD_YEARS
    cfd_energy_share: float = CFD_ENERGY_SHARE

    def __post_init__(self):
        if self.capex_eur_per_kw <= 0 or self.yield_mwh_per_mw_year <= 0:
            raise ValueError("capex and yield must be positive")
        if self.opex_eur_per_kw_year < 0 or self.required_return <= -1:
            raise ValueError("invalid opex or required return")
        if not (0 < self.cfd_energy_share <= 1) or not (0 <= self.degradation_per_year < 1):
            raise ValueError("invalid contract share or degradation")
        if self.lifetime_years < 1 or self.cfd_years < 1:
            raise ValueError("lifetime and contract duration must be at least one year")


@dataclass(frozen=True)
class Economics:
    min_price_eur_mwh: float           # awarded price that gives NPV = 0
    simple_lcoe_eur_mwh: float         # cost per MWh over the whole life, ignoring market revenues
    pv_capex_eur_per_mw: float
    pv_opex_eur_per_mw: float
    pv_market_revenue_eur_per_mw: float
    pv_contract_energy_mwh_per_mw: float
    pv_total_energy_mwh_per_mw: float


def _yearly(project: Project):
    """Yield (year, energy per MW, discount factor) for each year of life."""
    for year in range(1, project.lifetime_years + 1):
        energy = project.yield_mwh_per_mw_year * (1 - project.degradation_per_year) ** (year - 1)
        yield year, energy, (1 + project.required_return) ** -year


def economics(project: Project) -> Economics:
    """Compute the minimum acceptable awarded price of a project (per MW installed)."""
    capex = project.capex_eur_per_kw * 1000.0
    opex = project.opex_eur_per_kw_year * 1000.0
    pv_opex = pv_market = pv_contract_energy = 0.0
    life_opex = life_energy = 0.0          # whole technical life, for the simple LCOE
    for year, energy, discount in _yearly(project):
        life_opex += opex * discount
        life_energy += energy * discount
        if year <= project.cfd_years:
            pv_opex += opex * discount
            pv_contract_energy += energy * project.cfd_energy_share * discount
            pv_market += energy * (1 - project.cfd_energy_share) * project.market_price_during_cfd * discount
        elif energy * project.market_price_after_cfd > opex:
            # after the contract the plant keeps running only in years when it covers its costs
            pv_opex += opex * discount
            pv_market += energy * project.market_price_after_cfd * discount
    # NPV = -capex - opex + market revenues + price * contract energy = 0
    min_price = (capex + pv_opex - pv_market) / pv_contract_energy
    return Economics(
        min_price_eur_mwh=max(0.0, min_price),
        simple_lcoe_eur_mwh=(capex + life_opex) / life_energy,
        pv_capex_eur_per_mw=capex,
        pv_opex_eur_per_mw=pv_opex,
        pv_market_revenue_eur_per_mw=pv_market,
        pv_contract_energy_mwh_per_mw=pv_contract_energy,
        pv_total_energy_mwh_per_mw=life_energy,
    )


def net_present_value(project: Project, awarded_price: float) -> float:
    """NPV per MW installed at a given awarded price (EUR)."""
    e = economics(project)
    return (awarded_price * e.pv_contract_energy_mwh_per_mw + e.pv_market_revenue_eur_per_mw
            - e.pv_capex_eur_per_mw - e.pv_opex_eur_per_mw)


def internal_rate_of_return(project: Project, awarded_price: float) -> float | None:
    """Real yearly return of the project at a given awarded price, or None if it never pays back."""
    def npv(rate: float) -> float:
        p = Project(**{**project.__dict__, "required_return": rate})
        return net_present_value(p, awarded_price)

    low, high = -0.5, 1.0
    if npv(low) < 0:
        return None
    if npv(high) > 0:
        return high
    for _ in range(80):
        mid = (low + high) / 2
        if npv(mid) > 0:
            low = mid
        else:
            high = mid
    return (low + high) / 2
