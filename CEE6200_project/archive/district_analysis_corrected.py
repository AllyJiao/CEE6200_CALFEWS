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

records = []

for seed, (base_path, rehab_path) in paths.items():

    base = load_results(base_path)
    rehab = load_results(rehab_path)

    cols = [
        c for c in base.columns
        if c.endswith("_friant1_delivery")
        or c.endswith("_friant2_delivery")
    ]

    for col in cols:

        district = col.split("_friant")[0]
        water_class = "Class 1" if "_friant1_" in col else "Class 2"

        # Select the last day of each water year
        base_annual = base[col].resample("A-SEP").last()
        rehab_annual = rehab[col].resample("A-SEP").last()

        annual = pd.concat(
            [base_annual, rehab_annual],
            axis=1,
            keys=["baseline", "rehab"],
            join="inner"
        ).dropna()

        change = (annual["rehab"] - annual["baseline"]).mean()

        records.append({
            "seed": seed,
            "district": district,
            "water_class": water_class,
            "annual_change": change
        })

df = pd.DataFrame(records)

df.to_csv("district_delivery_changes.csv", index=False)

summary = (
    df.groupby(["district", "seed"])["annual_change"]
    .sum()
    .unstack()
)

summary["mean_change"] = summary[[1001, 1002]].mean(axis=1)
summary = summary.sort_values("mean_change")

summary.to_csv("district_delivery_summary.csv")

print(summary)

plt.figure(figsize=(10, 8))

plt.barh(
    summary.index,
    summary["mean_change"]
)

plt.axvline(0, color="black", linewidth=0.8)
plt.xlabel("Mean annual delivery change (TAF/year)")
plt.ylabel("District")
plt.title("Distributional Impacts of FKC Rehabilitation")
plt.tight_layout()

plt.savefig("district_delivery_changes.png", dpi=300)
plt.show()
