# Finance: the minimum acceptable price of a project

`ferx/finance.py` answers one question: **what is the lowest awarded price at which this project is still worth building?** That price is the bidder's floor. In a pay-as-bid auction a rational bid is never below it.

## How it is computed

The floor is the awarded price that makes the net present value of the project zero at the investor's required return:

```
price × (discounted energy under contract) + (discounted market revenues) = capex + (discounted operating costs)
```

- The contract pays the awarded price for 20 years on 95% of the energy.
- The remaining 5%, and all energy after year 20, earn the market price the user assumes.
- After the contract, the plant runs only in years when market revenue covers operating cost.

```python
from ferx.finance import Project, economics, internal_rate_of_return

p = Project(capex_eur_per_kw=700, opex_eur_per_kw_year=15,
            yield_mwh_per_mw_year=1700, required_return=0.07)
print(economics(p).min_price_eur_mwh)          # floor
print(internal_rate_of_return(p, 55.0))        # return if awarded at 55 EUR/MWh
```

The numbers in this example and in the tests are illustrative. They are not market data.

## Simplifications

| Simplification | Effect |
|---|---|
| Real terms, no inflation and no indexation of the awarded price | The required return must be a real rate |
| No taxes, no debt | The return is a pre-tax project return |
| Annual steps, costs and revenues at year end | Small timing error |
| One market price during the contract and one after it | No hourly profile, no cannibalisation; the user must supply a captured price |
| No construction period, no bid-bond cost, no delay penalties | Slightly optimistic |
| No residual value or decommissioning cost | Neutral to slightly pessimistic |

## Why the market price assumption matters

The value of losing the auction is not zero: a project can sell at market prices, sign a private contract, or bid again in a later round. The higher that outside value, the higher the floor a bidder will hold. The lower it is, the further bidders are willing to go. This is the link between this module and the bidding model.

## Planned

- Indexation rules of the awarded price, once verified on the legal texts.
- Captured prices by zone from a market model, instead of a user input.
- Cost of the bid bond and of delays.
