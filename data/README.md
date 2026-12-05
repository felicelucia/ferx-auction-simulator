# Data

`pv_2025_bids.csv` — bids of the 2025 solar PV auction of the "FER X Transitorio" scheme (call PC_FTV_2025_01), rebuilt from the rankings published by GSE (Tables A, C and D).

| Column | Meaning |
|---|---|
| `id` | Identifier assigned here, in the order of the published tables. Company and plant names are not included. |
| `table` | `admitted` (Table A), `not_admitted` (Table C, eligible but outside the contingent), `withdrawn` (Table D) |
| `zone` | Market zone derived from the plant's region: NORD, CNOR, CSUD, SUD, CALA, SICI, SARD |
| `rebate_pct` | Published percentage rebate on the upper price. Offered price = 90.689 × (1 − rebate / 100) |
| `mw` | Capacity share in MW |
| `tariff_premium_2025_eur_mwh` | Premium added to the tariff paid in 2025 (10 in northern regions, 4 in central regions, 0 elsewhere). It did not affect the ranking. |

Totals: 474 admitted plants (7,697.7 MW), 232 not admitted (1,425.3 MW), 72 withdrawn (744.8 MW).

## FER 1 auctions 2019–2025 (Group A)

`fer1_group_a_bids_2019_2025.csv` — every bid of the 16 auction rounds of the Ministerial Decree of 4 July 2019, Group A (new onshore wind and PV above 1 MW), from GSE Tables A (admitted), B (excluded), C (outside the quota, round 1 only) and D (withdrawn). Company names are not included. In rounds 1–3 `region_or_province` holds the province.

| Column | Meaning |
|---|---|
| `round` | Auction round (bando) 1–16 |
| `table` | `admitted`, `excluded`, `not_admitted`, `withdrawn` |
| `position` | Position in the GSE table |
| `gse_request_code` | GSE request code (FER...) |
| `technology` | `PV` or `onshore_wind` |
| `rebate_pct` | Percentage rebate on the reference tariff (minimum 2%) |
| `mw` | Capacity counted for the quota, MW |
| `region_or_province` | As published |

`fer1_group_a_rounds_summary.csv` — one row per round: quota (where a published source was found, otherwise "to be verified"), admitted MW and count, MW outside the quota, excluded and withdrawn counts, offered/quota ratio where known, median, minimum and maximum rebate.

Source: GSE rankings page for the FER electric schemes, downloaded on 5 December 2026.
