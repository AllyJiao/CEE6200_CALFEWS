import pandas as pd

df = pd.read_csv("annual_delivery_comparison.csv")

for seed in [1001, 1002]:
    d = df[df["seed"] == seed]

    print(f"\nSeed {seed}")
    print("Years with increased delivery:", (d["change"] > 0).sum())
    print("Years with decreased delivery:", (d["change"] < 0).sum())
    print("Years with no change:", (d["change"] == 0).sum())

    print("\nTop 10 years with largest benefits:")
    print(
        d.nlargest(10, "change")[
            ["water_year", "baseline", "rehab", "change"]
        ].to_string(index=False)
    )