import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from CEE6200_project.code.calfews_plots import load_results

paths = {
    1001: (
        "results/historical_baseline/results.hdf5",
        "results/historical_rehab/results.hdf5"
    ),
    1002: (
        "results/seed1002_baseline_verified/results.hdf5",
        "results/seed1002_rehab_verified/results.hdf5"
    )
}

districts = pd.read_csv(
    "district_delivery_summary.csv", index_col=0
).index.tolist()

hydrology = (
    pd.read_csv("delivery_by_hydrologic_year.csv")
    [["water_year", "hydrologic_class"]]
    .drop_duplicates()
)

records = []

for seed, (base_path, rehab_path) in paths.items():

    for scenario, path in [
        ("baseline", base_path),
        ("rehab", rehab_path)
    ]:

        df = load_results(path)

        for district in districts:

            demand_col = f"{district}_irr_demand"
            delivery_cols = [
                f"{district}_friant1_delivery",
                f"{district}_friant2_delivery"
            ]

            if demand_col not in df.columns:
                continue

            delivery_cols = [
                c for c in delivery_cols if c in df.columns
            ]

            if not delivery_cols:
                continue

            annual_demand = (
                df[demand_col].resample("A-SEP").sum()
            )

            annual_delivery = (
                df[delivery_cols]
                .resample("A-SEP")
                .last()
                .sum(axis=1)
            )

            for date in annual_demand.index:

                demand = annual_demand.loc[date]
                delivery = annual_delivery.loc[date]

                coverage = (
                    delivery / demand
                    if demand > 0 else np.nan
                )

                records.append({
                    "seed": seed,
                    "scenario": scenario,
                    "district": district,
                    "water_year": date.year,
                    "demand": demand,
                    "delivery": delivery,
                    "coverage": coverage
                })

results = pd.DataFrame(records)

results = results.merge(
    hydrology,
    on="water_year",
    how="left"
)

results.to_csv(
    "district_demand_coverage.csv", index=False
)

wide = results.pivot(
    index=["seed", "district", "water_year", "hydrologic_class"],
    columns="scenario",
    values="coverage"
)

wide["coverage_change"] = (
    wide["rehab"] - wide["baseline"]
)

wide = wide.reset_index()

summary = (
    wide.groupby(["seed", "hydrologic_class"])
    ["coverage_change"]
    .mean()
    .reset_index()
)

print("\nCoverage changes by hydrologic class:")
print(summary.to_string(index=False))

district_summary = (
    wide.groupby("district")["coverage_change"]
    .mean()
    .sort_values()
)

print("\nCoverage changes by district:")
print(district_summary)

wide.to_csv("district_coverage_changes.csv", index=False)
district_summary.to_csv("district_coverage_summary.csv")

plt.figure(figsize=(10, 7))
district_summary.plot(kind="barh")
plt.axvline(0, color="black", linewidth=0.8)
plt.xlabel("Change in Friant delivery / irrigation demand")
plt.title("FKC Rehabilitation: District Demand Coverage Changes")
plt.tight_layout()
plt.savefig("district_coverage_changes.png", dpi=300)
plt.show()