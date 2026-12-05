# FER X Auction Simulator

**Status: work in progress.**

Results are probabilities, not certainties: nobody knows how the other bidders will bid. The tool shows what follows from stated assumptions.

An open simulator of Italy's FER X renewable support auctions, starting with the first solar PV round of the "FER X Definitivo" scheme (bids 7–17 December 2026).

The goal is a tool that anyone can inspect, rerun and reuse: for teaching, for research, and as a base for other Italian auctions (wind, storage, capacity).

![FER 1 rebates by round and FER X 2025 bids by zone](docs/img/fer1_2025_bids.png)

*Left: 16 FER 1 rounds (2019–2025), every bid, rebate on the tariff; most rounds sat at the 2% minimum because offered capacity was below the quota. Right: the 706 PV bids of FER X 2025 by market zone (Sicily in red). Details in [docs/past_auctions_fer1.md](docs/past_auctions_fer1.md).*

## Why the December 2026 auction is different

- 3,500 MW for about 6.5 GW of qualified PV projects, with a price-dependent demand curve.
- Each market zone has a penalty-free quota; bids beyond it are ranked with a stepped penalty that depends on all MW **offered** in the zone, losers included.
- Sicily has a 498 MW quota and about 4.8 GW of mature projects (Terna Econnextion, high-voltage requests in the most advanced stage, 31 October 2026): an internal race for the first 498 MW decides who enters.

The `mechanism` module implements these rules exactly and is tested against hand-checked cases.

## What it will contain

| Module | What it does | State |
|---|---|---|
| `data` | Public GSE results of the 2025 auction, without names (zone, rebate, MW) | **published** – see [data/README.md](data/README.md) |
| `data` (history) | All 16 FER 1 Group A auction rounds 2019–2025, bid by bid, from GSE rankings | **published** – see [docs/past_auctions_fer1.md](docs/past_auctions_fer1.md) |
| `mechanism` | Auction rules: demand curve, zonal coefficients, ranking, pay-as-bid | **published** – see [docs/mechanism.md](docs/mechanism.md) |
| `finance` | Project economics and minimum acceptable price | **published** (first version) – see [docs/finance.md](docs/finance.md) |
| `strategy` | How bidders choose their price, iterated to equilibrium | planned, to be rebuilt from the literature |
| `validation` | Backtest on the 2025 auction, then comparison with the December 2026 outcome | rules backtest **published** – see [docs/backtest_2025.md](docs/backtest_2025.md); behaviour backtest planned |

Code is published module by module, only after it passes its acceptance test.

## Quick start

```python
from ferx.mechanism import Bid, clear_auction

result = clear_auction([
    Bid("a", "SICI", 400, 50.0),
    Bid("b", "SICI", 200, 52.0),
    Bid("c", "SICI", 1500, 54.0),
    Bid("n", "NORD", 2000, 60.0),
])
print(result.accepted_ids, result.total_mw, result.zone_coefficient["SICI"])
```

Run the tests with `python -m pytest`. Python 3.10 or later, no dependencies besides `pytest`.

## How it is verified

1. The auction rules are implemented twice, independently, from the legal texts only. The two implementations must agree on a shared set of test cases.
2. Bidder costs are inferred from observed 2025 bids with a published method, and reported as ranges.
3. The bidding rule comes from the academic literature on pay-as-bid auctions, not from ad hoc assumptions.
4. The model must reproduce the 2025 auction before it is used on 2026.
5. Assumptions, sensitivities and limits are stated next to every result.

Several AI systems are used as reviewers at each step. They do not produce the numbers: the numerical model does.

## Sources for the rules

- Ministerial Decree of 18 June 2026 (FER X Definitivo), art. 7–8 and Annex 2
- MASE Directorial Decree no. 93 of 2 October 2026, art. 3 (zonal coefficients)
- GSE Operating Rules, sections B.2.1 and B.4.4
- GSE call for bids PC_FTV_2026_01 of 2 December 2026
- GSE rankings of the 2025 "FER X Transitorio" PV auction (PC_FTV_2025_01)

## Known open points

- The texts do not define the order in which bids fill a zone's penalty-free quota. The working assumption is ascending offered price; alternatives will be kept selectable.
- GSE has not published the eligible capacity in total or by zone.

## Licence

Code: MIT, see [LICENSE](LICENSE). You can use, modify and redistribute it, including commercially, keeping the copyright notice.

Data: `data/pv_2025_bids.csv` is derived from rankings published by GSE (Gestore dei Servizi Energetici); names were removed and columns reorganised. The source remains GSE.

To cite this work, see [CITATION.cff](CITATION.cff).

## Author

Felice Lucia. Contributions and critical reviews are welcome through issues and pull requests.

All code, comments and documentation in this repository are in English.
