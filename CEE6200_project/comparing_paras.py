import json
import numpy as np
import matplotlib.pyplot as plt

base_path = "../calfews_src/scenarios/"

with open(base_path + "FKC_properties__capacity_wy2017.json") as f:
    baseline = json.load(f)

with open(base_path + "FKC_properties__capacity_rehab_full.json") as f:
    rehab = json.load(f)

base = dict(zip(
    baseline["capacity"]["node"],
    baseline["capacity"]["normal"]
))

full = dict(zip(
    rehab["capacity"]["node"],
    rehab["capacity"]["normal"]
))

nodes = ["MIL", "OFK", "TUL", "EXE", "TPD", "DLE", "SFW", "XVC"]

base_values = np.array([base[n] for n in nodes])
rehab_values = np.array([full[n] for n in nodes])
increase = (rehab_values - base_values) / base_values * 100

x = np.arange(len(nodes))
width = 0.36

fig, ax = plt.subplots(figsize=(10, 5.5))

ax.bar(
    x - width / 2, base_values, width,
    label="Baseline (WY2017)",
    color="#4472C4"
)

ax.bar(
    x + width / 2, rehab_values, width,
    label="Full Rehabilitation",
    color="#ED7D31"
)

for i in range(len(nodes)):
    ax.text(
        x[i],
        max(base_values[i], rehab_values[i]) + 140,
        f"+{increase[i]:.1f}%",
        ha="center",
        fontsize=10
    )

ax.set_xticks(x)
ax.set_xticklabels(nodes, fontsize=11)
ax.set_ylabel("Conveyance Capacity (model units)", fontsize=12)
ax.set_xlabel("FKC Node", fontsize=12)
ax.set_title(
    "Friant–Kern Canal Capacity: Baseline vs. Rehabilitation",
    fontsize=14
)

ax.set_ylim(0, 6500)
ax.legend(frameon=False)
ax.spines["top"].set_visible(False)
ax.spines["right"].set_visible(False)
ax.grid(False)

plt.tight_layout()
plt.savefig("results/FKC_capacity_comparison.png", dpi=300, bbox_inches="tight")
plt.show()