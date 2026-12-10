import pandas as pd
import matplotlib.pyplot as plt
from calfews_plots import load_results
import numpy as np

# Existing results
delivery = pd.read_csv("annual_delivery_comparison.csv")

base = load_results(
    "results/historical_baseline/results.hdf5"
)

# Annual inflow: daily volume summed by water year
inflow = base["millerton_Q"].resample("A-SEP").sum()
inflow.index = inflow.index.year
inflow.name = "annual_inflow"

# Classify water years using the same hydrology for both seeds
q25 = inflow.quantile(0.25)
q75 = inflow.quantile(0.75)

def classify(q):
    if q <= q25:
        return "Dry"
    elif q >= q75:
        return "Wet"
    return "Normal"

hydrology = pd.DataFrame({
    "water_year": inflow.index,
    "annual_inflow": inflow.values,
    "hydrologic_class": inflow.apply(classify).values
})

df = delivery.merge(hydrology, on="water_year", how="inner")
df.to_csv("delivery_by_hydrologic_year.csv", index=False)

summary = (
    df.groupby(["seed", "hydrologic_class"])
    .agg(
        mean_change=("change", "mean"),
        median_change=("change", "median"),
        positive_fraction=("change", lambda x: (x > 0).mean()),
        n_years=("change", "size")
    )
    .reset_index()
)

print(summary.to_string(index=False))
summary.to_csv("hydrologic_year_summary.csv", index=False)




order = ["Dry", "Normal", "Wet"]
# Calculate the mean across the 5 stochastic realizations
mean_by_class = (summary.groupby("hydrologic_class")["mean_change"].mean().reindex(order))
print("\n5-seed mean by hydrologic condition:")
print(mean_by_class)


fig, ax = plt.subplots(figsize=(8, 5))
x = np.arange(len(order))
# Bars = mean across 5 seeds
bars = ax.bar(x, mean_by_class.values, width=0.55, alpha=0.65, label="5-seed mean")

# Points = individual seed results
for i, condition in enumerate(order):

    values = summary.loc[summary["hydrologic_class"] == condition, "mean_change"].values

    ax.scatter(np.repeat(i, len(values)), values, s=55, edgecolor="black", linewidth=0.8, zorder=3, label="Individual stochastic realization" if i == 0 else None)

# Zero-effect reference line
ax.axhline(0, color="black", linewidth=1)

label_positions = {
    "Dry":    (0.00, 1.5),
    "Normal": (0.00, 5.5),
    "Wet":    (0.00, 96.0)
}

for i, (condition, value) in enumerate(mean_by_class.items()):

    x_offset, y_position = label_positions[condition]

    ax.text(i + x_offset, y_position, f"{value:+.1f}", ha="center", va="center", fontsize=11, fontweight="bold")

# Axis labels
ax.set_xticks(x)
ax.set_xticklabels(order, fontsize=11)

ax.set_xlabel("Hydrologic condition")
ax.set_ylabel("Mean annual Friant delivery change (TAF/year)")

ax.set_title("FKC Rehabilitation Benefits by Hydrologic Condition")

ax.legend(frameon=False)

plt.tight_layout()
plt.savefig( "hydrologic_delivery_5seeds.png")
plt.show()