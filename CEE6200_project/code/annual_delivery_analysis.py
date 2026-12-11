import pandas as pd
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
    ),
    1003: (
        "results/seed1003_baseline/results.hdf5",
        "results/seed1003_rehab/results.hdf5"
    ),
    1004: (
        "results/seed1004_baseline/results.hdf5",
        "results/seed1004_rehab/results.hdf5"
    ),
    1005: (
        "results/seed1005_baseline/results.hdf5",
        "results/seed1005_rehab/results.hdf5"
    )
}

records = []

for seed, (base_path, rehab_path) in paths.items():
    base = load_results(base_path)
    rehab = load_results(rehab_path)

    cols = [ c for c in base.columns
        if c.endswith("_friant1_delivery") or c.endswith("_friant2_delivery")]
    cols = sorted(set(cols) & set(rehab.columns))

    base_annual = base[cols].resample("A-SEP").last().sum(axis=1)
    rehab_annual = rehab[cols].resample("A-SEP").last().sum(axis=1)

    for date in base_annual.index.intersection(rehab_annual.index):
        records.append({ "seed": seed, "water_year": date.year, "baseline": base_annual.loc[date],
            "rehab": rehab_annual.loc[date], "change": rehab_annual.loc[date] - base_annual.loc[date]})

df = pd.DataFrame(records)
df.to_csv("annual_delivery_comparison.csv", index=False)

print(df.groupby("seed")[["baseline", "rehab", "change"]].mean())

# plt.figure(figsize=(12, 5))

# for seed in [1001, 1002, 1003, 1004, 1005]:
#     subset = df[df["seed"] == seed]
#     plt.plot(
#         subset["water_year"],
#         subset["change"],
#         label=f"Seed {seed}",
#         alpha=0.75
#     )

# plt.axhline(0, color="black", linewidth=0.8)
# plt.xlabel("Water year")
# plt.ylabel("Annual Friant delivery change (TAF)")
# plt.title("Annual Delivery Benefits of FKC Rehabilitation")
# plt.legend()
# plt.tight_layout()
# plt.savefig("annual_delivery_changes.png", dpi=300)
# plt.show()


annual_summary = (
    df.groupby("water_year")["change"]
    .agg(mean="mean", min="min", max="max")
    .reset_index()
)

plt.figure(figsize=(12, 5))

plt.fill_between(annual_summary["water_year"], annual_summary["min"], annual_summary["max"], alpha=0.2, label="Range across 5 seeds")

plt.plot(annual_summary["water_year"], annual_summary["mean"], linewidth=1.8, label="5-seed mean")
plt.axhline(0, color="black", linewidth=0.8)
plt.xlabel("Water year")
plt.ylabel("Annual Friant delivery change (TAF)")
plt.title("Annual Delivery Impact of FKC Rehabilitation")

plt.legend()
plt.tight_layout()
plt.savefig("annual_delivery_changes_5seeds.png", dpi=300)
plt.show()

seed_summary = (
    df.groupby("seed").agg(baseline=("baseline", "mean"), rehab=("rehab", "mean"), change=("change", "mean"))
)

seed_summary["percent_change"] = (seed_summary["change"] / seed_summary["baseline"] * 100)

print("\nResults by seed")
print(seed_summary.round(2))

print("\nFive-seed mean")
print(seed_summary.mean().round(2))