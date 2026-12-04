# Mechanism: how the solar PV auction is cleared

This page maps every rule in `ferx/mechanism.py` to its legal source, and lists what is an assumption.

Scope: ordinary solar PV ranking of round PC_FTV_2026_01. The NZIA ranking and the 2025 "Transitorio" rules are not implemented yet.

## Rules and sources

| # | Rule | Source |
|---|---|---|
| 1 | Offered price `POF = PES × (1 − rebate)`. Winners are paid their own POF (pay-as-bid). | Operating Rules B.4.4; Decree art. 8 |
| 2 | Ranking price `POC = POF + min(0.3 × PES; CZM)`, where CZM is the locational coefficient of the bid's market zone. The coefficient changes the ranking only, not the price paid. | Operating Rules B.4.4; DD 93 art. 3 |
| 3 | For each zone, `S = PcompZ − QZ`, where PcompZ is all capacity submitted in the zone and QZ the zone quota. S selects the coefficient in Table 1 by 1 GW brackets. If the quota is not exceeded the coefficient is zero. | DD 93 art. 3 par. 7 and Table 1 |
| 4 | The coefficient applies "in ordine di merito" to all bids **after** the first bid that makes the zone exceed its quota. That first bid keeps a zero coefficient. | DD 93 art. 3 par. 7 |
| 5 | Bids are ordered by ascending POC to form the supply curve. | Operating Rules B.4.4 |
| 6 | The buyer's demand curve is piecewise linear through (0; PES), (min; PES), (target; PE), (max; PEI), then vertical. | Decree Annex 2; Operating Rules B.2.1; call for bids |
| 7 | Bids are selected up to the intersection of supply and demand. The last accepted bid is the one that intersects the demand curve, and it is admitted for its whole capacity, even beyond the maximum contingent. | Operating Rules B.4.4 |
| 8 | If demand crosses supply on a vertical step between two POC values, the last accepted bid is the lower one. | Operating Rules B.4.4 |
| 9 | 5% rule: if the capacity offered below PE is less than 105% of the target contingent, the bids with the highest POC are excluded for 5% of all submitted capacity. Bids with POF below PEI are never excluded. | Decree art. 8 par. 3; Operating Rules B.4.4 |
| 10 | Equal POC: priority to (a) works on existing PV plants in agricultural areas, (b) suitable/acceleration areas, (c) PPAs of at least 10 years, (d) earlier completion of the application. | Decree art. 8 par. 6; Operating Rules B.4.4 |

Values for round PC_FTV_2026_01: PES 100.071, PE 84.271, PEI 68.470 EUR/MWh; contingent 210 / 350 / 3,500 MW; zone quotas and Table 1 as in the code.

## Assumptions (not settled by the texts)

1. **Order inside a zone.** "In ordine di merito" is not defined in the FER X texts. The default is ascending offered price, which is what "merit order" means elsewhere in Italian electricity regulation (GME market rules order sell offers by non-decreasing price). No official clarification was found. The alternative reading "order of submission" is available as `intra_zone_order="submission"`, so its effect can be measured.
2. **5% rule granularity.** Whole bids are excluded until 5% is reached; the excluded capacity can therefore exceed 5%.
3. **5% rule and coefficients.** PcompZ and the coefficients are computed on all submitted bids, before the 5% exclusion.
4. **Ties.** The priority criteria need data that is not public, so ties follow the input order. The clearing is run with ties in both directions; if accepted bids, zone-quota exemptions or 5% exclusions differ, `outcome_depends_on_tie` is set and the result needs the priority data.
5. **Beyond Table 1.** More than 7 GW above a zone quota raises an error instead of extrapolating.
6. **Exact contact.** A bid whose POC equals the demand price exactly at the point where it starts is admitted. This matters only for exact equality.

## Verification record

- **Independent second implementation.** The rules were implemented a second time from the legal texts only, without access to this code, together with 12 hand-computed test cases (`tests/cases_independent.json`). Both implementations agree on all 12.
- **Randomised cross-check.** On 1,090 random auctions built from the public 2025 bids (300 to 7,800 MW, with and without the 5% rule), the two implementations return the same accepted bids, total capacity and ranking price for every bid.
- **Adversarial reviews.** Three further reviews were run on the published code. Confirmed and fixed: prices and capacities were rounded before comparison (now exact rational arithmetic, no rounding); ties that change the outcome were not always flagged (now detected at every step). Each counterexample is a test. Not confirmed: no error in the logic of the rules.
- **2025 auction.** The rules reproduce the published 2025 ranking exactly (see `backtest_2025.md`); the second implementation reproduces it independently.
- **Limit of the verification.** Both implementations share assumption 1 above, so agreement does not validate it.

## Not covered yet

- NZIA ranking (`POC,NZIA` with the two award criteria).
- Rules of the 2025 "Transitorio" auction, needed for the backtest.
- Eligibility checks, bid bonds, and everything after the ranking.
