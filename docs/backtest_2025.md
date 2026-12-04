# Backtest on the 2025 auction

**Question.** Do the clearing rules in `ferx/mechanism.py`, given the bids that were actually submitted, select the plants that GSE actually admitted?

**Answer.** Yes, exactly.

## Setup

- Auction: solar PV round of the "FER X Transitorio" scheme, call PC_FTV_2025_01.
- Rules (`RULES_PV_2025`): upper / strike / lower price 90.689 / 76.369 / 62.050 EUR/MWh; minimum / target / maximum contingent 600 / 1,000 / 8,000 MW; ranking on offered price only (Transitorio Operating Rules, section A.4.5). The selection wording is the same as in the 2026 rules.
- Bids: GSE Table A (474 admitted plants) and Table C (232 eligible plants outside the contingent), 9,122.8 MW in total. See `data/README.md`.

## Result

| | Model | Published by GSE |
|---|---|---|
| Admitted plants | 474, the same ones | 474 |
| Plants of Table C admitted by the model | 0 | 0 |
| Capacity awarded | 7,697.58 MW | 7,697.6 MW |
| Highest awarded price | 62.675 EUR/MWh | 62.675 |
| Capacity-weighted average price | 56.825 EUR/MWh | 56.825 |

The test is `tests/test_backtest_2025.py`.

A second, independent implementation of the 2025 rules, written from the legal texts without access to this code, returns the same 474 admitted plants and the same capacity (7,697.581946 MW). It also confirms the parameters of the call (600 / 1,000 / 8,000 MW; 90.689 / 76.369 / 62.050 EUR/MWh).

## What the backtest shows

The auction did not stop because the 8,000 MW maximum was reached. It stopped at 7,698 MW, where the supply curve met the buyer's demand curve:

- the last admitted bid (8.919 MW at 62.675 EUR/MWh) started at 7,688.66 MW, where the demand price was still above it; the curves cross inside this bid, at about 7,694.4 MW, and the bid was admitted in full;
- the next bid (62.71 EUR/MWh) was above the demand price at that point, so it and all the following ones stayed out.

This is the same selection rule that applies to the December 2026 round.

## What it does not show

- It validates the selection rule, not any forecast of how bidders will behave.
- The 2025 round had no locational coefficients, so that part of the 2026 rules is not covered.
- The 72 withdrawn applications (Table D) are not part of the published supply curve; adding them does not reproduce the result. When and how they left the procedure is still to be documented.
- No tie in price sits at the margin, so the priority criteria are not tested.
