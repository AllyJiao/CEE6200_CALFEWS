
import pandas as pd
import numpy as np
import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
from pathlib import Path

# ============================================================
# 0. Settings and data loading
# ============================================================

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "diagnostic_results"
OUT.mkdir(exist_ok=True)

plt.rcParams.update({
    "font.size": 12,
    "axes.spines.top": False,
    "axes.spines.right": False,
    "figure.dpi": 150
})

colors = {
    "Dry": "#C58B42",
    "Normal": "#9099A1",
    "Wet": "#397DB5"
}

order = ["Dry", "Normal", "Wet"]

delivery = pd.read_csv(
    ROOT / "delivery_by_hydrologic_year.csv"
)

storage = pd.read_csv(
    ROOT / "millerton_tradeoff_results.csv"
)

district_delivery = pd.read_csv(
    ROOT / "district_delivery_summary.csv"
)

pumping = pd.read_csv(
    ROOT / "groundwater_pumping_summary.csv"
)

print("\n========== DATA CHECK ==========")

assert not delivery.duplicated(
    ["seed", "water_year"]
).any()

assert not storage.duplicated(
    ["seed", "water_year"]
).any()

assert np.allclose(
    delivery["rehab"] - delivery["baseline"],
    delivery["change"]
)

print(delivery.groupby("seed")["water_year"].agg(
    ["min", "max", "count"]
))

print("\nHydrologic classification:")
print(pd.crosstab(
    delivery["hydrologic_class"],
    delivery["seed"]
))


# ============================================================
# 1. Relative delivery improvement
# ============================================================

print("\n========== ANALYSIS 1 ==========")

summary = delivery.groupby("seed")[
    ["baseline", "rehab", "change"]
].mean()

summary["improvement_pct"] = (
    summary["change"] / summary["baseline"] * 100
)

summary.loc["Average"] = summary.mean()

summary.loc["Average", "improvement_pct"] = (
    summary.loc["Average", "change"]
    / summary.loc["Average", "baseline"] * 100
)

print("\nOverall delivery improvement:")
print(summary.round(3))

summary.to_csv(
    OUT / "01_relative_delivery_improvement.csv"
)

hydro_summary = delivery.groupby(
    ["seed", "hydrologic_class"]
)[["baseline", "rehab", "change"]].mean()

hydro_summary["improvement_pct"] = (
    hydro_summary["change"]
    / hydro_summary["baseline"] * 100
)

print("\nRelative improvement by hydrology:")
print(hydro_summary.round(3))

hydro_summary.to_csv(
    OUT / "01_relative_improvement_by_hydrology.csv"
)

fig, ax = plt.subplots(figsize=(8, 5))

for seed, offset in [(1001, -0.18), (1002, 0.18)]:

    values = [
        hydro_summary.loc[(seed, c), "improvement_pct"]
        for c in order
    ]

    bars = ax.bar(
        np.arange(3) + offset,
        values,
        width=0.34,
        label=f"Seed {seed}"
    )

    for bar, value in zip(bars, values):
        ax.annotate(
            f"{value:.1f}%",
            (bar.get_x() + bar.get_width() / 2, value),
            xytext=(0, 5 if value >= 0 else -5),
            textcoords="offset points",
            ha="center",
            va="bottom" if value >= 0 else "top",
            fontsize=10
        )

ax.axhline(0, color="black", linewidth=0.8)
ax.set_xticks(range(3), order)
ax.set_ylabel("Relative delivery improvement (%)")
ax.set_title("Relative Benefits of FKC Rehabilitation")
ax.legend()
ax.margins(y=0.15)

plt.tight_layout()
plt.savefig(
    OUT / "01_relative_delivery_improvement.png",
    dpi=300
)
plt.close()


# ============================================================
# 2. Inflow and delivery benefits
# ============================================================

print("\n========== ANALYSIS 2 ==========")

fig, axes = plt.subplots(
    1, 2,
    figsize=(12, 5),
    sharex=True,
    sharey=True
)

correlation_records = []

for ax, seed in zip(axes, [1001, 1002]):

    d = delivery[delivery["seed"] == seed]

    r = d["annual_inflow"].corr(d["change"])

    rho = d["annual_inflow"].rank().corr(
        d["change"].rank()
    )

    correlation_records.append({
        "seed": seed,
        "pearson_r": r,
        "spearman_rho": rho
    })

    print(f"\nSeed {seed}")
    print(f"Pearson correlation: {r:.3f}")
    print(f"Spearman correlation: {rho:.3f}")

    for c in order:

        subset = d[d["hydrologic_class"] == c]

        ax.scatter(
            subset["annual_inflow"],
            subset["change"],
            color=colors[c],
            label=c,
            alpha=0.75,
            s=35
        )

    ax.axhline(
        0,
        color="black",
        linewidth=0.8,
        linestyle="--"
    )

    ax.set_xlabel("Annual Millerton inflow (TAF)")
    ax.set_title(f"Seed {seed} | r = {r:.2f}")

axes[0].set_ylabel("Annual delivery change (TAF)")
axes[1].legend()

fig.suptitle("Hydrologic Dependence of Delivery Benefits")

plt.tight_layout()
plt.savefig(
    OUT / "02_inflow_delivery_relationship.png",
    dpi=300
)
plt.close()

pd.DataFrame(correlation_records).to_csv(
    OUT / "02_inflow_delivery_correlation.csv",
    index=False
)


# ============================================================
# 3. Carryover storage analysis
# ============================================================

print("\n========== ANALYSIS 3 ==========")

# End-of-year storage change in year t-1
# becomes the carryover storage change for year t.

previous_storage = storage[
    ["seed", "water_year", "end_storage_change"]
].copy()

previous_storage["water_year"] += 1

previous_storage = previous_storage.rename(
    columns={
        "end_storage_change": "carryover_storage_change"
    }
)

carryover = storage.merge(
    previous_storage,
    on=["seed", "water_year"],
    how="left",
    validate="one_to_one"
)

# The first simulation year has no previous-year record.

carryover = carryover.dropna(
    subset=["carryover_storage_change"]
)

carryover.to_csv(
    OUT / "03_carryover_storage_results.csv",
    index=False
)

dry = carryover[
    carryover["hydrologic_class"] == "Dry"
].copy()

fig, axes = plt.subplots(
    1, 2,
    figsize=(12, 5),
    sharex=True,
    sharey=True
)

carryover_records = []

for ax, seed in zip(axes, [1001, 1002]):

    d = dry[dry["seed"] == seed]

    x = d["carryover_storage_change"]
    y = d["change"]

    r = x.corr(y)

    print(f"\nSeed {seed}: Dry years")
    print(f"Number of years: {len(d)}")
    print(f"Mean carryover change: {x.mean():.2f}")
    print(f"Mean delivery change: {y.mean():.2f}")
    print(f"Correlation: {r:.3f}")

    carryover_records.append({
        "seed": seed,
        "n_years": len(d),
        "mean_carryover_change": x.mean(),
        "mean_delivery_change": y.mean(),
        "correlation": r,
        "both_negative_years": ((x < 0) & (y < 0)).sum()
    })

    ax.scatter(
        x, y,
        color=colors["Dry"],
        alpha=0.8,
        s=45
    )

    ax.axhline(0, color="black", linewidth=0.8)
    ax.axvline(0, color="black", linewidth=0.8)

    if len(d) > 1 and x.nunique() > 1:

        slope, intercept = np.polyfit(x, y, 1)

        x_line = np.linspace(x.min(), x.max(), 100)

        ax.plot(
            x_line,
            slope * x_line + intercept,
            color="#555555",
            linestyle="--"
        )

    ax.set_xlabel("Previous year-end storage change (TAF)")
    ax.set_title(f"Seed {seed} | r = {r:.2f}")

axes[0].set_ylabel("Dry-year delivery change (TAF)")

fig.suptitle("Carryover Storage and Dry-Year Delivery Losses")

plt.tight_layout()
plt.savefig(
    OUT / "03_carryover_storage_relationship.png",
    dpi=300
)
plt.close()

pd.DataFrame(carryover_records).to_csv(
    OUT / "03_carryover_storage_summary.csv",
    index=False
)


# ============================================================
# 4. Surface water and groundwater substitution
# ============================================================

print("\n========== ANALYSIS 4 ==========")

district = district_delivery.merge(
    pumping,
    on="district",
    how="outer",
    suffixes=("_delivery", "_pumping"),
    validate="one_to_one",
    indicator=True
)

print("\nDistrict matching:")
print(district["_merge"].value_counts())

district = district[
    district["_merge"] == "both"
].copy()

district = district.rename(columns={
    "mean_change_delivery": "delivery_change",
    "mean_change_pumping": "pumping_change"
})

district = district.dropna(
    subset=["delivery_change", "pumping_change"]
)

total_delivery = district["delivery_change"].sum()
total_pumping = district["pumping_change"].sum()

print(f"\nNumber of matched districts: {len(district)}")
print(f"Total delivery change: {total_delivery:.3f} TAF/year")
print(f"Total pumping change: {total_pumping:.3f} TAF/year")

print(
    "Districts with reduced pumping:",
    (district["pumping_change"] < 0).sum()
)

print(
    "Districts with increased delivery and reduced pumping:",
    (
        (district["delivery_change"] > 0)
        & (district["pumping_change"] < 0)
    ).sum()
)

net_summary = []

for seed in [1001, 1002]:

    d_total = district[f"{seed}_delivery"].sum()
    p_total = district[f"{seed}_pumping"].sum()

    net_summary.append({
        "seed": seed,
        "total_delivery_change": d_total,
        "total_pumping_change": p_total
    })

net_summary.append({
    "seed": "Average",
    "total_delivery_change": total_delivery,
    "total_pumping_change": total_pumping
})

pd.DataFrame(net_summary).to_csv(
    OUT / "04_net_delivery_pumping_change.csv",
    index=False
)

district.to_csv(
    OUT / "04_district_substitution_results.csv",
    index=False
)

fig, ax = plt.subplots(figsize=(9, 7))

for _, row in district.iterrows():

    x = row["delivery_change"]
    y = row["pumping_change"]

    color = "#397DB5" if y < 0 else "#C46B48"

    ax.scatter(
        x, y,
        color=color,
        s=65,
        alpha=0.85
    )

    if abs(x) >= 1.5 or abs(y) >= 2:

        ax.annotate(
            row["district"],
            (x, y),
            xytext=(5, 5),
            textcoords="offset points",
            fontsize=10
        )

# One-to-one substitution reference line: y = -x

x_min = min(district["delivery_change"].min(), 0)
x_max = max(district["delivery_change"].max(), 0)

x_line = np.linspace(x_min, x_max, 100)

ax.plot(
    x_line,
    -x_line,
    color="gray",
    linestyle="--",
    label="One-to-one substitution"
)

ax.axhline(0, color="black", linewidth=0.8)
ax.axvline(0, color="black", linewidth=0.8)

ax.set_xlabel("Mean annual Friant delivery change (TAF/year)")
ax.set_ylabel("Mean annual groundwater pumping change (TAF/year)")
ax.set_title("Surface Water and Groundwater Responses")
ax.legend()

plt.tight_layout()
plt.savefig(
    OUT / "04_surface_groundwater_substitution.png",
    dpi=300
)
plt.close()

print("\n========== ANALYSIS COMPLETE ==========")
print(f"Results saved to: {OUT}")
