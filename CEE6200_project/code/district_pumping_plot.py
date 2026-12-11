import pandas as pd
import matplotlib.pyplot as plt
from pathlib import Path

ROOT = Path(__file__).resolve().parent

delivery_all = pd.read_csv(ROOT / "district_delivery_summary_all_years.csv", index_col=0)
delivery_wet = pd.read_csv(ROOT / "district_delivery_summary_wet.csv", index_col=0)
pumping_all = pd.read_csv(ROOT / "groundwater_pumping_summary_all_years.csv", index_col=0)
pumping_wet = pd.read_csv(ROOT / "groundwater_pumping_summary_wet.csv", index_col=0)

all_data = pd.DataFrame({"delivery": delivery_all["mean_change"], "pumping": pumping_all["mean_change"]}).dropna()
wet_data = pd.DataFrame({"delivery": delivery_wet["mean_change"], "pumping": pumping_wet["mean_change"]}).dropna()

fig, axes = plt.subplots(1, 2, figsize=(12, 5))

for ax, data, title in zip(axes, [all_data, wet_data], ["All Historical Years", "Wet Years"]):
    xmin, xmax = data["delivery"].min(), data["delivery"].max()
    ymin, ymax = data["pumping"].min(), data["pumping"].max()
    xpad = (xmax - xmin) * 0.12
    ypad = (ymax - ymin) * 0.12
    ax.set_xlim(xmin - xpad, xmax + xpad)
    ax.set_ylim(ymin - ypad, ymax + ypad)

    ax.axvspan(0, xmax + xpad, ymin=0, ymax=(0 - (ymin - ypad)) / ((ymax + ypad) - (ymin - ypad)), alpha=0.08)
    ax.scatter(data["delivery"], data["pumping"], s=65, alpha=0.8, zorder=3)
    ax.axhline(0, color="black", linewidth=1, linestyle="--")
    ax.axvline(0, color="black", linewidth=1, linestyle="--")

    good = ((data["delivery"] > 0) & (data["pumping"] < 0)).sum()
    ax.text(0.97, 0.18, f"{good}/{len(data)} districts\nDelivery ↑  Pumping ↓", transform=ax.transAxes, ha="right", va="bottom", fontsize=12, fontweight="bold")

    if "fresnoid" in data.index:
        ax.annotate("Fresnoid", (data.loc["fresnoid", "delivery"], data.loc["fresnoid", "pumping"]), xytext=(7, 5), textcoords="offset points", fontsize=10, fontweight="bold")

    ax.text(0.97, 0.94, "Delivery ↑\nPumping ↑", transform=ax.transAxes, ha="right", va="top", fontsize=9, alpha=0.55)
    ax.text(0.00, 0.94, "Delivery ↓\nPumping ↑", transform=ax.transAxes, ha="left", va="top", fontsize=9, alpha=0.55)
    ax.text(0.00, 0.06, "Delivery ↓\nPumping ↓", transform=ax.transAxes, ha="left", va="bottom", fontsize=9, alpha=0.55)

    ax.set_title(title, fontweight="bold")
    ax.set_xlabel("Friant Delivery Change (TAF/year)")
    ax.set_ylabel("Groundwater Pumping Change (TAF/year)")
    ax.grid(alpha=0.15)

fig.suptitle("District-Level Delivery and Groundwater Response", fontsize=16, fontweight="bold")
plt.tight_layout()
plt.savefig(ROOT / "district_delivery_pumping_response_quadrants.png", dpi=300, bbox_inches="tight")
plt.close()