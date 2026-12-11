
import pandas as pd
import numpy as np
import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
from pathlib import Path
from CEE6200_project.code.calfews_plots import load_results
ROOT = Path(__file__).resolve().parent

OUT = ROOT / "capacity_results"
OUT.mkdir(exist_ok=True)

CFS_TO_TAFD = 86400 / 43560 / 1000

THRESHOLD = 0.95

order = ["Dry", "Normal", "Wet"]

paths = {
    1001: {
        "Baseline": ROOT / "results/historical_baseline/results.hdf5",
        "Rehab": ROOT / "results/historical_rehab/results.hdf5"
    },
    1002: {
        "Baseline": ROOT / "results/seed1002_baseline_verified/results.hdf5",
        "Rehab": ROOT / "results/seed1002_rehab_verified/results.hdf5"
    },
    1003: {
        "Baseline": ROOT / "results/seed1003_baseline/results.hdf5",
        "Rehab": ROOT / "results/seed1003_rehab/results.hdf5"
    },
    1004: {
        "Baseline": ROOT / "results/seed1004_baseline/results.hdf5",
        "Rehab": ROOT / "results/seed1004_rehab/results.hdf5"
    },
    1005: {
        "Baseline": ROOT / "results/seed1005_baseline/results.hdf5",
        "Rehab": ROOT / "results/seed1005_rehab/results.hdf5"
    }
}

# Capacity values in cfs

capacities = {
    "OFK": {"Baseline": 3797, "Rehab": 5000},
    "TUL": {"Baseline": 3887, "Rehab": 5000},
    "EXE": {"Baseline": 3427, "Rehab": 4500},
    "TPD": {"Baseline": 2921, "Rehab": 4000},
    "DLE": {"Baseline": 1625, "Rehab": 3500},
    "SFW": {"Baseline": 1893, "Rehab": 2500},
    "XVC": {"Baseline": 1897, "Rehab": 2500}
}

nodes = list(capacities.keys())

plt.rcParams.update({"font.size": 12, "axes.spines.top": False, "axes.spines.right": False})

hydrology = pd.read_csv(ROOT / "delivery_by_hydrologic_year.csv")
hydrology = hydrology[["water_year", "hydrologic_class"]].drop_duplicates()

assert not hydrology["water_year"].duplicated().any()

hydro_map = hydrology.set_index("water_year")["hydrologic_class"]

print("\n HYDROLOGIC CLASSIFICATION ")

print(hydrology["hydrologic_class"].value_counts())



records = []
for seed in [1001, 1002, 1003, 1004, 1005]:

    for scenario in ["Baseline", "Rehab"]:

        print(f"\nLoading seed {seed}: {scenario}")

        df = load_results(str(paths[seed][scenario]))
        df.index = pd.to_datetime(df.index)
        water_year = (df.index.year + (df.index.month >= 10).astype(int))

        for node in nodes:

            col = f"fkc_{node}_flow"
            if col not in df.columns:
                raise KeyError(f"Missing column: {col}")

            flow = df[col].astype(float)
            capacity_cfs = capacities[node][scenario]
            capacity_tafd = (capacity_cfs * CFS_TO_TAFD)

            original_capacity = (capacities[node]["Baseline"] * CFS_TO_TAFD)

            daily = pd.DataFrame({
                "date": df.index,
                "water_year": water_year,
                "seed": seed,
                "scenario": scenario,
                "node": node,
                "flow_tafd": flow.values,
                "capacity_tafd": capacity_tafd,
                "baseline_capacity_tafd": original_capacity
            })

            daily["hydrologic_class"] = (daily["water_year"].map(hydro_map))
            daily["utilization"] = (daily["flow_tafd"] / daily["capacity_tafd"])
            daily["near_capacity"] = (daily["utilization"] >= THRESHOLD)

            # Sensitivity to threshold choice

            daily["near_capacity_90"] = (daily["utilization"] >= 0.90)
            daily["near_capacity_99"] = (daily["utilization"] >= 0.99)

            # Is flow above the original capacity?
            daily["above_original_capacity"] = (daily["flow_tafd"]  > daily["baseline_capacity_tafd"] * 1.000001)

            # Diagnostic check
            daily["above_current_capacity"] = ( daily["utilization"] > 1.000001)
            records.append(daily)
        del df

data = pd.concat(records, ignore_index=True)

if data["hydrologic_class"].isna().any():
    raise ValueError("Missing hydrologic classification")

if not np.isfinite(data["flow_tafd"]).all():
    raise ValueError("Non-finite canal flow values")

print("Total node-day records:", len(data))
print("Negative flow records:", (data["flow_tafd"] < -1e-6).sum())



check = data.groupby(["seed", "scenario", "node"]
).agg(
    max_flow_tafd=("flow_tafd", "max"),
    min_flow_tafd=("flow_tafd", "min"),
    capacity_tafd=("capacity_tafd", "first"),
    max_utilization=("utilization", "max"),
    above_capacity_days=("above_current_capacity", "sum")
).reset_index()

check["max_flow_cfs"] = ( check["max_flow_tafd"] / CFS_TO_TAFD)

check["capacity_cfs"] = ( check["capacity_tafd"] / CFS_TO_TAFD)

print("\n CAPACITY CONSISTENCY")

print(
    check[
        ["seed", "scenario", "node",
         "max_flow_cfs", "capacity_cfs",
         "max_utilization", "above_capacity_days"]
    ].round(3).to_string(index=False)
)

check.to_csv(OUT / "00_capacity_consistency_check.csv", index=False)

summary = data.groupby(
    ["seed", "scenario", "node", "hydrologic_class"]
).agg(
    mean_utilization=("utilization", "mean"),
    p95_utilization=("utilization",
                     lambda x: x.quantile(0.95)),
    near_capacity_fraction=("near_capacity", "mean"),
    near_capacity_90_fraction=("near_capacity_90", "mean"),
    near_capacity_99_fraction=("near_capacity_99", "mean"),
    above_original_fraction=("above_original_capacity", "mean"),
    near_capacity_days=("near_capacity", "sum"),
    total_days=("utilization", "size")
).reset_index()

summary["mean_utilization_pct"] = (summary["mean_utilization"] * 100)
summary["near_capacity_pct"] = (summary["near_capacity_fraction"] * 100)
summary["above_original_pct"] = (summary["above_original_fraction"] * 100)
summary.to_csv(OUT / "01_capacity_by_hydrology.csv", index=False)

average = summary.groupby(["scenario", "node", "hydrologic_class"])[["mean_utilization_pct", "near_capacity_pct", "above_original_pct"]].mean().reset_index()
average.to_csv(OUT / "02_capacity_average_five_seeds.csv", index=False)
baseline = average[average["scenario"] == "Baseline"]
rehab = average[average["scenario"] == "Rehab"]

baseline_table = baseline.pivot(index="node", columns="hydrologic_class", values="near_capacity_pct").reindex(index=nodes, columns=order)

rehab_table = rehab.pivot(index="node", columns="hydrologic_class", values="near_capacity_pct").reindex(index=nodes, columns=order)

print("\n BASELINE NEAR-CAPACITY DAYS (%) ")
print(baseline_table.round(2))

print("\n REHAB NEAR-CAPACITY DAYS (%)")
print(rehab_table.round(2))



fig, axes = plt.subplots(1, 2, figsize=(11, 6),)

vmax = max(baseline_table.max().max(), rehab_table.max().max(), 1)

for ax, table, title in zip(axes,[baseline_table, rehab_table],["Baseline", "Rehabilitation"]):

    im = ax.imshow(table.values, cmap="Blues", vmin=0, vmax=vmax, aspect="auto")
    ax.set_xticks(range(3))
    ax.set_xticklabels(order)
    ax.set_yticks(range(len(nodes)))
    ax.set_yticklabels(nodes)
    ax.set_title(title)

    for i in range(len(nodes)):

        for j in range(3):
            value = table.iloc[i, j]
            ax.text(j, i, f"{value:.1f}%", ha="center", va="center", color="white" if value > vmax * 0.6 else "black")

axes[0].set_ylabel("FKC location")

cbar_ax = fig.add_axes([0.92, 0.20, 0.018, 0.58])
cbar = fig.colorbar(im, cax=cbar_ax)
cbar.set_label("Days at or above 95% of capacity (%)", rotation=90, labelpad=15)
fig.suptitle( "Canal Capacity Utilization by Hydrologic Condition")
fig.subplots_adjust(left=0.1,right=0.88,top=0.85, bottom=0.1,wspace=0.22)
plt.savefig(OUT / "01_capacity_utilization_heatmap.png")
plt.close()


above_original = rehab.pivot(index="node", columns="hydrologic_class", values="above_original_pct").reindex(index=nodes, columns=order)
print(above_original.round(2))

above_original.to_csv(OUT / "03_use_of_additional_capacity.csv")

fig, ax = plt.subplots(figsize=(11, 5))
x = np.arange(len(nodes))
colors = {
    "Dry": "#C58B42",
    "Normal": "#9099A1",
    "Wet": "#397DB5"
}

for c, offset in zip(order, [-0.25, 0, 0.25]):

    ax.bar(x + offset, above_original[c], width=0.23, label=c, color=colors[c])

ax.set_xticks(x)
ax.set_xticklabels(nodes)
ax.set_xlabel("FKC location")
ax.set_ylabel("Days exceeding original capacity (%)")
ax.set_title("Use of Newly Available Conveyance Capacity")
ax.legend()
plt.tight_layout()
plt.savefig(OUT / "02_use_of_additional_capacity.png")
plt.close()

annual = data.groupby(["seed", "scenario", "node", "water_year", "hydrologic_class"]
).agg(
    near_capacity_days=("near_capacity", "sum"),
    above_original_days=("above_original_capacity", "sum"),
    total_days=("utilization", "size"),
    annual_flow=("flow_tafd", "sum"),
    mean_utilization=("utilization", "mean")
).reset_index()

annual["near_capacity_pct"] = (annual["near_capacity_days"] / annual["total_days"] * 100)
annual.to_csv(OUT / "04_annual_capacity_utilization.csv")

sensitivity = summary.groupby(["scenario", "node", "hydrologic_class"])[
    ["near_capacity_90_fraction",
     "near_capacity_fraction",
     "near_capacity_99_fraction"]
].mean() * 100
sensitivity.columns = [ "threshold_90_pct", "threshold_95_pct", "threshold_99_pct"]
sensitivity.to_csv( OUT / "05_threshold_sensitivity.csv")

print("Results saved to:", OUT)
