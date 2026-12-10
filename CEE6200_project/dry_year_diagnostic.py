import pandas as pd
import matplotlib.pyplot as plt
from pathlib import Path

ROOT = Path(__file__).resolve().parent
df = pd.read_csv(ROOT / "delivery_by_hydrologic_year.csv")
print(df.columns)

hydro = df[["water_year", "hydrologic_class"]].drop_duplicates().sort_values("water_year")
hydro["previous_hydrology"] = hydro["hydrologic_class"].shift(1)

data = df.merge(hydro[["water_year", "previous_hydrology"]], on="water_year", how="left")
dry = data[data["hydrologic_class"] == "Dry"].dropna(subset=["previous_hydrology"])

summary = dry.groupby(["seed", "previous_hydrology"])["change"].mean().reset_index()
print("\nDRY-YEAR DELIVERY CHANGE BY PREVIOUS-YEAR HYDROLOGY")
print(summary.round(2).to_string(index=False))

five_seed = summary.groupby("previous_hydrology")["change"].agg(["mean", "min", "max", "count"]).reindex(["Dry", "Normal", "Wet"])
print("\n5-SEED SUMMARY")
print(five_seed.round(2))

fig, ax = plt.subplots(figsize=(7, 5))
order = ["Dry", "Normal", "Wet"]
for i, h in enumerate(order):
    values = summary.loc[summary["previous_hydrology"] == h, "change"]
    ax.scatter([i] * len(values), values, s=65, alpha=0.8)
    if len(values) > 0: ax.scatter(i, values.mean(), marker="D", s=100, edgecolor="black", zorder=5)
ax.axhline(0, color="black", linestyle="--", linewidth=1)
ax.set_xticks(range(3))
ax.set_xticklabels(["Dry → Dry", "Normal → Dry", "Wet → Dry"])
ax.set_ylabel("Friant Delivery Change (TAF/year)")
ax.set_title("Dry-Year Delivery Response by Previous-Year Hydrology")
ax.grid(axis="y", alpha=0.2)
plt.tight_layout()
plt.savefig(ROOT / "dry_year_previous_hydrology.png", dpi=300)
plt.close()

