import pandas as pd
import matplotlib.pyplot as plt
import numpy as np
from calfews_plots import load_results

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

delivery = pd.read_csv("delivery_by_hydrologic_year.csv")

records = []

for seed, (base_path, rehab_path) in paths.items():

    base = load_results(base_path)
    rehab = load_results(rehab_path)

    for scenario, df in [("baseline", base), ("rehab", rehab)]:

        annual = pd.DataFrame({
            "mean_storage": df["millerton_S"].resample("A-SEP").mean(),
            "end_storage": df["millerton_S"].resample("A-SEP").last(),
            "flood_spill": df["millerton_flood_spill"].resample("A-SEP").sum()
        })

        annual["water_year"] = annual.index.year
        annual["seed"] = seed
        annual["scenario"] = scenario

        records.append(annual.reset_index(drop=True))

results = pd.concat(records, ignore_index=True)

wide = results.pivot(
    index=["seed", "water_year"],
    columns="scenario",
    values=["mean_storage", "end_storage", "flood_spill"]
)

changes = pd.DataFrame(index=wide.index)

for metric in ["mean_storage", "end_storage", "flood_spill"]:
    changes[metric + "_change"] = (
        wide[(metric, "rehab")] - wide[(metric, "baseline")]
    )

changes = changes.reset_index()

merged = delivery.merge(
    changes,
    on=["seed", "water_year"],
    how="inner",
    validate="one_to_one"
)

merged.to_csv("millerton_tradeoff_results.csv", index=False)

summary = (
    merged.groupby(["seed", "hydrologic_class"])[
        ["change", "mean_storage_change",
         "end_storage_change", "flood_spill_change"]
    ]
    .mean()
    .round(2)
)

print(summary)
summary.to_csv("millerton_tradeoff_summary.csv")

wet = merged[merged["hydrologic_class"] == "Wet"]
wet_seed = wet.groupby("seed")[["change", "mean_storage_change", "flood_spill_change"]].mean().reset_index()

print("\nWET-YEAR SYSTEM RESPONSE BY SEED")
print(wet_seed.round(2))

metrics = [("change", "Friant Delivery", "TAF/year"), ("mean_storage_change", "Mean Millerton Storage", "TAF"), ("flood_spill_change", "Flood Spill", "TAF/year")]

fig, axes = plt.subplots(1, 3, figsize=(13, 3.8))

for ax, (metric, title, unit) in zip(axes, metrics):
    values = wet_seed[metric].values
    mean_value = values.mean()
    min_value = values.min()
    max_value = values.max()

    ax.hlines(0, min_value, max_value, color="gray", linewidth=3, zorder=1)
    ax.scatter(values, np.zeros(len(values)), s=60, zorder=3, label="Individual seeds")
    ax.scatter(mean_value, 0, s=170, marker="D", edgecolor="black", linewidth=1.2, zorder=4, label="5-seed mean")
    ax.axvline(0, color="black", linewidth=1, linestyle="--")
    ax.text(mean_value, 0.13, f"{mean_value:+.1f}", ha="center", va="bottom", fontsize=12, fontweight="bold")

    ax.set_title(title, fontweight="bold")
    ax.set_xlabel(f"Rehab − Baseline ({unit})")
    ax.set_yticks([])
    ax.set_ylim(-0.35, 0.35)
    ax.grid(axis="x", alpha=0.2)

fig.suptitle("Wet-Year System Response to FKC Rehabilitation", fontsize=16, fontweight="bold")
handles, labels = axes[0].get_legend_handles_labels()
fig.legend(handles, labels, loc="lower center", ncol=2, frameon=False)
plt.tight_layout(rect=[0, 0.12, 1, 0.92])
plt.savefig("millerton_wet_year_response_range.png", dpi=300, bbox_inches="tight")
plt.close()