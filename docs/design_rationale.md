# Why the auction is designed this way

This page collects what the official documents say about the purpose of each design element. It is the background needed to reason about how bidders will react.

Status of the sources: the Italian texts (Decree, DD 93, Operating Rules) were read in full for the passages cited in `mechanism.md`. The European Commission decision and the ARERA opinion were read through automated summaries of the PDFs; statements marked *(to be verified)* still need a check against the full text.

## The design in one paragraph

The buyer (GSE, on behalf of the State) does not buy a fixed quantity. It buys more when bids are cheaper, along a demand curve. Bidders are paid what they bid, for 20 years, through a two-way contract for difference. In solar PV, bids from zones where too much capacity is offered are pushed down the ranking by a locational coefficient, without changing what they are paid. Two rules keep the auction competitive even when few bidders show up.

## Element by element

| Element | What it does | Stated purpose | Source |
|---|---|---|---|
| Demand curve (minimum / target / maximum contingent, three prices) | Awards the minimum volume at the upper price, the target volume at the strike price, the maximum only if bids go down to the lower price | Keep the auctions competitive and minimise cost while meeting 2030 targets | Decree Annex 2; EC decision SA.115180, recitals 45–47 *(to be verified)* |
| Pay-as-bid | Each winner receives its own offered price | Not stated in the decision | EC decision, recital 62 *(to be verified)* |
| Two-way CfD, 20 years | Pays the difference when the market price is below the awarded price, collects it when above | Shelter beneficiaries from price volatility and stabilise revenues | EC decision, recitals 61, 67, 98 *(to be verified)* |
| Locational coefficients (PV only) | Added to the offered price for ranking only; zero inside the zone quota | Reflect the additional system cost of integrating more renewable capacity in a zone; give locational signals consistent with grid development | EC decision, recital 35 *(to be verified)*; ARERA opinion 220/2024 *(to be verified)*; DD 93 art. 3 |
| Zone quota from burden sharing | The penalty-free quota of each zone is its share of the remaining regional targets for 2030 | Steer new capacity towards zones that are behind their target | DD 93 art. 3 par. 4–6 |
| Cap on the coefficient | The coefficient cannot exceed 30% of the upper price | Limit the distortion of the ranking | Operating Rules B.4.4; EC decision, recital 35 *(to be verified)* |
| 10% rule | The volume auctioned is at most 90% of the capacity with an eligible expression of interest | Make sure there is competition before bids are opened | Decree art. 7; EC decision, recitals 43–44 *(to be verified)* |
| 5% rule | If bids below the strike price cover less than 105% of the target, the most expensive 5% of submitted capacity is excluded; bids below the lower price are protected | Guard against undersubscription | Decree art. 8 par. 3; Operating Rules B.4.4; EC decision, recital 48 *(to be verified)* |
| No scrolling of rankings, bid bonds | Winners that drop out are not replaced; bonds are forfeited | Discourage speculative bids | Operating Rules B.4.4–B.4.5 |

## What this implies for bidders

These are deductions, not statements from the documents.

1. **Volume is the bidders' choice, collectively.** With a sloped demand curve, the total awarded depends on how low the supply curve goes. In 2025 the auction stopped on the slope, at 7,698 MW of a possible 8,000 (see `backtest_2025.md`).
2. **The lower price is a soft floor, not a hard one.** Bids below it are allowed and are protected from the 5% rule. Once the maximum contingent is the binding constraint, the marginal price can fall below the lower price.
3. **The coefficient creates two auctions inside a crowded zone.** Bids inside the zone quota compete on price like everyone else. Bids outside it must beat the national cut-off by the full coefficient. Because the coefficient depends on how much capacity is offered in the zone, each bidder's handicap depends on the others' decision to participate.
4. **Pay-as-bid rewards guessing the cut-off, not revealing cost.** A bidder gains nothing by bidding its true minimum; the best bid is just under the price it expects to be the last accepted.

## Open questions

- The Terna proposal on locational coefficients cited in the preamble of DD 93 has not been found in public form.
- No official document gives a worked numerical example of the coefficient.
- The order in which bids fill a zone quota is not defined (see `mechanism.md`, assumption 1).
