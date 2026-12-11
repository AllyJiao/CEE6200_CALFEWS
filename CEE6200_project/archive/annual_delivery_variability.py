import pandas as pd
import matplotlib.pyplot as plt

df = pd.read_csv("annual_delivery_comparison.csv")

for seed, d in df.groupby("seed"):
    pos = d.loc[d["change"] > 0, "change"]
    neg = d.loc[d["change"] < 0, "change"]

    print(f"\nSeed {seed}")
    print(f"Mean positive change: {pos.mean():.2f}")
    print(f"Mean negative change: {neg.mean():.2f}")
    print(f"Largest increase: {d['change'].max():.2f}")
    print(f"Largest decrease: {d['change'].min():.2f}")
    print(f"Median change: {d['change'].median():.2f}")

wide = df.pivot(
    index="water_year",
    columns="seed",
    values="change"
).dropna()

print("\nSeed consistency:")
print("Correlation:", wide[1001].corr(wide[1002]))
print(
    "Same direction:",
    ((wide[1001] * wide[1002]) > 0).sum(),
    "out of", len(wide)
)

plt.figure(figsize=(7, 6))
plt.scatter(wide[1001], wide[1002], alpha=0.65)
plt.axhline(0, color="gray", linewidth=0.8)
plt.axvline(0, color="gray", linewidth=0.8)

limits = [
    min(wide.min()) - 10,
    max(wide.max()) + 10
]
plt.plot(limits, limits, "--", color="black", linewidth=1)

plt.xlabel("Delivery change, Seed 1001 (TAF)")
plt.ylabel("Delivery change, Seed 1002 (TAF)")
plt.title("Seed Sensitivity of Annual Delivery Benefits")
plt.tight_layout()
plt.savefig("annual_delivery_seed_comparison.png", dpi=300)
plt.show()