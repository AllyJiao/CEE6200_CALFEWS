import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

df = pd.read_csv("millerton_tradeoff_results.csv")

metrics = [
    ("change", "Friant deliveries", "TAF/year"),
    ("mean_storage_change", "Millerton mean storage", "TAF"),
    ("flood_spill_change", "Millerton flood spill", "TAF/year")
]

classes = ["Dry", "Normal", "Wet"]
seeds = [1001, 1002]

fig, axes = plt.subplots(1, 3, figsize=(15, 4.5))

for ax, (column, title, unit) in zip(axes, metrics):

    for seed, offset in zip(seeds, [-0.18, 0.18]):

        subset = df[df["seed"] == seed]

        values = [
            subset.loc[
                subset["hydrologic_class"] == c, column
            ].mean()
            for c in classes
        ]

        ax.bar(
            np.arange(3) + offset,
            values,
            width=0.35,
            label=f"Seed {seed}"
        )

    ax.axhline(0, color="black", linewidth=0.8)
    ax.set_xticks(np.arange(3))
    ax.set_xticklabels(classes)
    ax.set_title(title)
    ax.set_ylabel(f"Rehab - Baseline ({unit})")
    ax.grid(axis="y", alpha=0.2)

axes[0].legend()
fig.suptitle(
    "Effects of FKC Rehabilitation Across Hydrologic Conditions",
    fontsize=14
)

plt.tight_layout()
plt.savefig("final_hydrologic_tradeoff.png",
            dpi=300, bbox_inches="tight")
plt.savefig("final_hydrologic_tradeoff.pdf",
            bbox_inches="tight")
plt.show()