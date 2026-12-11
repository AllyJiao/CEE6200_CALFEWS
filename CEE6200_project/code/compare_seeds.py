import numpy as np
from CEE6200_project.code.calfews_plots import load_results

paths = {
    "baseline_1001": "results/historical_baseline/results.hdf5",
    "rehab_1001": "results/historical_rehab/results.hdf5",
    "baseline_1002": "results/seed1002_baseline_verified/results.hdf5",
    "rehab_1002": "results/seed1002_rehab_verified/results.hdf5",
}

df = {name: load_results(path) for name, path in paths.items()}

variable = "millerton_S"

for scenario in ["baseline", "rehab"]:
    a = df[f"{scenario}_1001"][variable]
    b = df[f"{scenario}_1002"][variable]

    a, b = a.align(b, join="inner")
    diff = b - a

    print(f"\n{scenario.upper()}: seed 1002 - seed 1001")
    print("Compared days:", len(diff))
    print("Maximum absolute difference:", np.abs(diff).max())
    print("Mean absolute difference:", np.abs(diff).mean())
    print("Identical:", np.allclose(a, b, rtol=1e-8, atol=1e-8))

delta_1001 = df["rehab_1001"][variable] - df["baseline_1001"][variable]
delta_1002 = df["rehab_1002"][variable] - df["baseline_1002"][variable]

delta_1001, delta_1002 = delta_1001.align(delta_1002, join="inner")

print("\nREHABILITATION EFFECT")
print("Mean storage change, seed 1001:", delta_1001.mean())
print("Mean storage change, seed 1002:", delta_1002.mean())
print("Difference between rehabilitation effects:",
      (delta_1002 - delta_1001).mean())
