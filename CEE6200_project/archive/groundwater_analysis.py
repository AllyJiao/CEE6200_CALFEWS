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
    )
}

delivery = pd.read_csv("district_delivery_summary.csv", index_col=0)
districts = delivery.index.tolist()

records = []

for seed, (base_path, rehab_path) in paths.items():

    base = load_results(base_path)
    rehab = load_results(rehab_path)

    for district in districts:

        col = district + "_pumping"

        if col not in base.columns or col not in rehab.columns:
            print("Missing:", district, seed)
            continue

        base_annual = base[col].resample("A-SEP").sum()
        rehab_annual = rehab[col].resample("A-SEP").sum()

        annual = pd.concat(
            [base_annual, rehab_annual],
            axis=1,
            keys=["baseline", "rehab"]
        ).dropna()

        change = (annual["rehab"] - annual["baseline"]).mean()

        records.append({
            "seed": seed,
            "district": district,
            "annual_change": change
        })

df = pd.DataFrame(records)
df.to_csv("groundwater_pumping_changes.csv", index=False)

summary = df.pivot(
    index="district",
    columns="seed",
    values="annual_change"
)

summary["mean_change"] = summary[[1001, 1002]].mean(axis=1)
summary = summary.sort_values("mean_change")

summary.to_csv("groundwater_pumping_summary.csv")

print(summary)

plt.figure(figsize=(10, 8))
plt.barh(summary.index, summary["mean_change"])
plt.axvline(0, color="black", linewidth=0.8)

plt.xlabel("Mean annual pumping change (TAF/year)")
plt.ylabel("District")
plt.title("Groundwater Pumping Response to FKC Rehabilitation")

plt.tight_layout()
plt.savefig("groundwater_pumping_changes.png", dpi=300)
plt.show()