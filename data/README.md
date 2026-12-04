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
