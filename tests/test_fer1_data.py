"""Integrity checks for the FER 1 Group A auction data (2019-2025)."""
import csv
from pathlib import Path

DATA = Path(__file__).resolve().parent.parent / "data"


def _rows(name):
    with open(DATA / name, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def test_all_sixteen_rounds_present():
    rounds = {int(r["round"]) for r in _rows("fer1_group_a_bids_2019_2025.csv")}
    assert rounds == set(range(1, 17))


def test_values_in_range():
    for r in _rows("fer1_group_a_bids_2019_2025.csv"):
        assert r["table"] in {"admitted", "excluded", "not_admitted", "withdrawn"}
        assert r["technology"] in {"PV", "onshore_wind"}
        assert 0 < float(r["mw"]) < 200
        assert 2.0 <= float(r["rebate_pct"]) <= 40.0


def test_summary_matches_bids():
    bids = _rows("fer1_group_a_bids_2019_2025.csv")
    for s in _rows("fer1_group_a_rounds_summary.csv"):
        adm = [b for b in bids if b["round"] == s["round"] and b["table"] == "admitted"]
        assert len(adm) == int(s["admitted_n"])
        assert abs(sum(float(b["mw"]) for b in adm) - float(s["admitted_mw"])) < 0.1


def test_round_one_oversubscribed():
    s = {r["round"]: r for r in _rows("fer1_group_a_rounds_summary.csv")}
    assert float(s["1"]["offered_eligible_mw"]) > float(s["1"]["quota_mw"])
