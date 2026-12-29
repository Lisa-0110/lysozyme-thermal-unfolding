"""Regression checks for the exploratory analysis; not experimental validation."""
import csv
import math
from pathlib import Path

OUT = Path(__file__).resolve().parent / "results"

def rows(name):
    with (OUT / name).open(newline="", encoding="utf-8") as file:
        return list(csv.DictReader(file))

def near(value, expected, tolerance=0.005):
    assert math.isclose(float(value), expected, rel_tol=0.0, abs_tol=tolerance), (value, expected)

def main():
    inventory = rows("cd_inventory.csv")
    assert len(inventory) == 6 and all(r["export_warning"] == "True" for r in inventory)
    assert len(rows("cd_raw_222nm.csv")) == 126
    assert len(rows("dsc_inventory.csv")) == 10
    qc = rows("cd_qc_222nm.csv")
    assert len(qc) == 6 and all(r["warning"] == "True" for r in qc)
    flagged = next(r for r in qc if r["condition"] == "native" and r["run"] == "003")
    near(flagged["SE_min"], 32801.6)
    near(flagged["SE_max"], 32801.6)
    assert len(rows("cd_blanks_222nm.csv")) == 4
    normalized = rows("cd_normalized_222nm.csv")
    assert len(normalized) == 126
    summary = rows("cd_normalization_summary.csv")
    assert len(summary) == 6 and all(float(r["max_constant_blank_sensitivity"]) < 1e-12 for r in summary)
    mid = rows("cd_midpoints_222nm.csv")
    assert len(mid) == 6 and sum(r["SE_anomaly"] == "True" for r in mid) == 1
    assert all(r["crossings_window3"] == "1" for r in mid)
    group = {r["condition"]: r for r in rows("cd_midpoint_summary.csv")}
    near(group["native_all"]["mean_T50_C"], 72.091529)
    near(group["released_all"]["mean_T50_C"], 70.968140)
    near(group["native_without_003"]["mean_T50_C"], 71.986397)
    dsc = {r["trace"]: r for r in rows("dsc_solution_peaks.csv")}
    assert len(dsc) == 6
    near(dsc["native 1"]["sampled_peak_C"], 72.994785)
    near(dsc["released 1:50"]["sampled_peak_C"], 73.021875)
    assert len(rows("dsc_solution_traces.csv")) == 1806
    masses = {r["condition"]: r for r in rows("tga_mass_loss.csv") if r["target_C"] == "180"}
    near(masses["Ensilicated lysozyme"]["mass_loss_percent"], 4.572507)
    near(masses["Lyophilised lysozyme"]["mass_loss_percent"], 6.103190)
    assert len(rows("tga_mass_traces.csv")) == 680
    assert len(rows("ms_mz18_traces.csv")) == 143
    for filename in ("cd_raw_222nm.png", "cd_normalized_222nm.png", "cd_midpoints_222nm.png",
                     "dsc_solution_peaks.png", "tga_ms_exploratory.png"):
        with (OUT / filename).open("rb") as file:
            assert file.read(8) == b"\x89PNG\r\n\x1a\n"
    print("All verification checks passed (CSV data, quality flags, numerical regression, five PNGs).")

if __name__ == "__main__":
    main()
