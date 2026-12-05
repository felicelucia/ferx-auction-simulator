# Past Italian auctions: FER 1 (2019–2025), Group A

The 16 auction rounds of the Ministerial Decree of 4 July 2019 ("FER 1"), Group A (new onshore wind and solar PV above 1 MW), rebuilt bid by bid from the rankings published by GSE.

![FER 1 rebates by round and FER X 2025 bids by zone](img/fer1_2025_bids.png)

*a* — every FER 1 Group A bid (GSE Tables A and C), rebate on the reference tariff; bold tick = median of the round; dashed line = the 2% minimum rebate. *b* — every 2025 FER X PV bid (GSE Tables A and C) as offered price, 90.689 × (1 − rebate/100) €/MWh, by market zone; Sicily in red; bold tick = median of the zone. n per zone: North 263, Centre-North 40, Centre-South 113, South 159, Calabria 6, Sicily 123, Sardinia 2.

## Data

- [`data/fer1_group_a_bids_2019_2025.csv`](../data/fer1_group_a_bids_2019_2025.csv): one row per bid (round, table, position, GSE request code, technology, rebate %, MW, region or province). Company names are not included.
- [`data/fer1_group_a_rounds_summary.csv`](../data/fer1_group_a_rounds_summary.csv): one row per round (quota where known, admitted MW, rebates).

GSE tables: A = admitted, B = excluded (requirements), C = not admitted because outside the quota (round 1 only), D = withdrawn. In rounds 1–3 the region column holds the province.

Source: GSE, "Graduatorie" page of the FER electric schemes (DM 4 July 2019), downloaded on 5 December 2026. Round quotas are filled only where a published source was found; the others are marked "to be verified".

## What the series shows

| Round | Offered / quota | Median rebate | Reading |
|---|---|---|---|
| 1 (2019) | 1.14 (571 / 500 MW) | 17.4% | The only clearly oversubscribed round, almost all wind: rebates up to 30.5% |
| 2 (2020) | 0.85 | 7.1% | Under quota, but bidders still expected competition |
| 3–12 | far below quota where known (e.g. round 7: 1,232 MW requested for 3,312 MW; round 10: 111 MW admitted for 1,412 MW) | about 2% | Bids at the minimum rebate: little competition, price at the cap |
| 13–16 | quotas reduced, reallocations | 2–3.4% (max 6–8%) | Rebates rise again as quotas shrink |

For a bidding model this is the low-competition regime: when offered capacity is below the quota, rational bidders bid at the price cap (minimum rebate). FER X 2025 is the opposite regime (9.1 GW offered for 8 GW). A model that is meant to work across auctions should reproduce both.

These rounds say little about intense competition: they are a test of the low-competition end, not a calibration of the 2026 auction.
