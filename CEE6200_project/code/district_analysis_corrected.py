import pandas as pd
import matplotlib.pyplot as plt
from pathlib import Path
from CEE6200_project.code.calfews_plots import load_results

ROOT = Path(__file__).resolve().parent

paths = {
    1001: (ROOT / "results/historical_baseline/results.hdf5", ROOT / "results/historical_rehab/results.hdf5"),
    1002: (ROOT / "results/seed1002_baseline_verified/results.hdf5", ROOT / "results/seed1002_rehab_verified/results.hdf5"),
    1003: (ROOT / "results/seed1003_baseline/results.hdf5", ROOT / "results/seed1003_rehab/results.hdf5"),
    1004: (ROOT / "results/seed1004_baseline/results.hdf5", ROOT / "results/seed1004_rehab/results.hdf5"),
    1005: (ROOT / "results/seed1005_baseline/results.hdf5", ROOT / "results/seed1005_rehab/results.hdf5")
}

hydrology = pd.read_csv(ROOT / "delivery_by_hydrologic_year.csv")[["water_year", "hydrologic_class"]].drop_duplicates()
hydro_map = hydrology.set_index("water_year")["hydrologic_class"]

records = []

for seed, (base_path, rehab_path) in paths.items():
    print("Loading seed", seed)
    base = load_results(str(base_path))
    rehab = load_results(str(rehab_path))
    cols = [c for c in base.columns if c.endswith("_friant1_delivery") or c.endswith("_friant2_delivery")]

    for col in cols:
        district = col.split("_friant")[0]
        water_class = "Class 1" if "_friant1_" in col else "Class 2"
        base_annual = base[col].resample("A-SEP").last()
        rehab_annual = rehab[col].resample("A-SEP").last()
        annual = pd.concat([base_annual, rehab_annual], axis=1, keys=["baseline", "rehab"], join="inner").dropna()
        annual["water_year"] = annual.index.year
        annual["hydrologic_class"] = annual["water_year"].map(hydro_map)
        annual["change"] = annual["rehab"] - annual["baseline"]

        for _, row in annual.iterrows():
            records.append({"seed": seed, "district": district, "water_class": water_class, "water_year": row["water_year"], "hydrologic_class": row["hydrologic_class"], "change": row["change"]})

df = pd.DataFrame(records)
df.to_csv(ROOT / "district_delivery_changes_annual.csv", index=False)

district_annual = df.groupby(["seed", "district", "water_year", "hydrologic_class"])["change"].sum().reset_index()
district_annual.to_csv(ROOT / "district_delivery_by_year.csv", index=False)

all_summary = district_annual.groupby(["district", "seed"])["change"].mean().unstack()
all_summary["mean_change"] = all_summary[[1001, 1002, 1003, 1004, 1005]].mean(axis=1)
all_summary = all_summary.sort_values("mean_change")
all_summary.to_csv(ROOT / "district_delivery_summary_all_years.csv")

wet = district_annual[district_annual["hydrologic_class"] == "Wet"]
wet_summary = wet.groupby(["district", "seed"])["change"].mean().unstack()
wet_summary["mean_change"] = wet_summary[[1001, 1002, 1003, 1004, 1005]].mean(axis=1)
wet_summary = wet_summary.sort_values("mean_change")
wet_summary.to_csv(ROOT / "district_delivery_summary_wet.csv")

print("\nALL-YEAR DISTRICT DELIVERY RESPONSE")
print(all_summary.round(2))
print("\nWET-YEAR DISTRICT DELIVERY RESPONSE")
print(wet_summary.round(2))
print("\nWet-year districts with increased delivery:", (wet_summary["mean_change"] > 0).sum(), "of", len(wet_summary))