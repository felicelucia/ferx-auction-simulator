# FER X Auction Simulator

**Status: work in progress. Nothing here is a forecast or advice.**

An open simulator of Italy's FER X renewable support auctions, starting with the first solar PV round of the "FER X Definitivo" scheme (bids 7–17 December 2026).

The goal is a tool that anyone can inspect, rerun and reuse: for teaching, for research, and as a base for other Italian auctions (wind, storage, capacity).

## What it will contain

| Module | What it does | State |
|---|---|---|
| `data` | Public GSE results of the 2025 auction, anonymised (zone, price, MW) | ready, not yet published here |
| `mechanism` | Auction rules: demand curve, zonal coefficients, ranking, pay-as-bid | written, under independent verification |
| `finance` | Project economics and minimum acceptable price | planned |
| `strategy` | How bidders choose their price, iterated to equilibrium | planned, to be rebuilt from the literature |
| `validation` | Backtest on the 2025 auction, then comparison with the December 2026 outcome | planned |

Code is published module by module, only after it passes its acceptance test.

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

To be defined.

---

## In italiano

Simulatore aperto delle aste FER X, a partire dalla prima gara del fotovoltaico del FER X Definitivo (offerte dal 7 al 17 dicembre 2026).

**È un lavoro in corso. Non contiene previsioni né consulenza.**

Il codice viene pubblicato un modulo alla volta, solo dopo aver superato la sua verifica: regole dell'asta scritte due volte in modo indipendente, costi ricavati dalle offerte 2025, regola di offerta presa dalla letteratura scientifica, prova sull'asta 2025 prima di usarlo sul 2026.

A cura di Felice Lucia.
