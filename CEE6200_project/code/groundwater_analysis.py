import pandas as pd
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

delivery = pd.read_csv(ROOT / "district_delivery_summary_all_years.csv", index_col=0)
districts = delivery.index.tolist()

hydrology = pd.read_csv(ROOT / "delivery_by_hydrologic_year.csv")[["water_year", "hydrologic_class"]].drop_duplicates()
hydro_map = hydrology.set_index("water_year")["hydrologic_class"]

records = []

for seed, (base_path, rehab_path) in paths.items():
    print("Loading seed", seed)
    base = load_results(str(base_path))
    rehab = load_results(str(rehab_path))

    for district in districts:
        col = district + "_pumping"

        if col not in base.columns or col not in rehab.columns:
            print("Missing:", district, seed)
            continue

        base_annual = base[col].resample("A-SEP").sum()
        rehab_annual = rehab[col].resample("A-SEP").sum()
        annual = pd.concat([base_annual, rehab_annual], axis=1, keys=["baseline", "rehab"]).dropna()
        annual["water_year"] = annual.index.year
        annual["hydrologic_class"] = annual["water_year"].map(hydro_map)
        annual["change"] = annual["rehab"] - annual["baseline"]

        for _, row in annual.iterrows():
            records.append({"seed": seed, "district": district, "water_year": row["water_year"], "hydrologic_class": row["hydrologic_class"], "change": row["change"]})

df = pd.DataFrame(records)
df.to_csv(ROOT / "groundwater_pumping_changes_annual.csv", index=False)

all_summary = df.groupby(["district", "seed"])["change"].mean().unstack()
all_summary["mean_change"] = all_summary[[1001, 1002, 1003, 1004, 1005]].mean(axis=1)
all_summary = all_summary.sort_values("mean_change")
all_summary.to_csv(ROOT / "groundwater_pumping_summary_all_years.csv")

wet = df[df["hydrologic_class"] == "Wet"]
wet_summary = wet.groupby(["district", "seed"])["change"].mean().unstack()
wet_summary["mean_change"] = wet_summary[[1001, 1002, 1003, 1004, 1005]].mean(axis=1)
wet_summary = wet_summary.sort_values("mean_change")
wet_summary.to_csv(ROOT / "groundwater_pumping_summary_wet.csv")

print("\nALL-YEAR GROUNDWATER PUMPING RESPONSE")
print(all_summary.round(2))
print("\nWET-YEAR GROUNDWATER PUMPING RESPONSE")
print(wet_summary.round(2))
print("\nWet-year districts with reduced pumping:", (wet_summary["mean_change"] < 0).sum(), "of", len(wet_summary))