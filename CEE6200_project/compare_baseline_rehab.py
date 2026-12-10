
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

from calfews_src.util import get_results_sensitivity_number_outside_model

# Input files
SCENARIOS = {
    "Baseline": Path("../results/2-year_example/results.hdf5"),
    "FKC Rehabilitation": Path("../results/FKC_rehab_wet_dry/results.hdf5"),
}

OUTPUT_DIR = Path("results/scenario_comparison")
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

# Variables to compare
FIGURES = {
    "01_Millerton": [
        "millerton_S",
        "millerton_Q",
        "millerton_R",
    ],
    "02_FKC_Flows": [
        "fkc_NFWB_flow",
        "fkc_FRS_flow",
        "fkc_COF_flow",
        "fkc_DLE_flow",
        "fkc_KRT_flow",
        "fkc_SSJ_flow",
    ],
    "03_District_Deliveries": [
        "arvin_friant1_delivery",
        "arvin_friant2_delivery",
        "delano_friant1_delivery",
        "delano_friant2_delivery",
    ],
}

# Load both scenarios
data = {}
for name, path in SCENARIOS.items():
    if not path.exists():
        raise FileNotFoundError(f"Missing output: {path}")

    print(f"Loading {name}: {path}")
    data[name] = get_results_sensitivity_number_outside_model(
        str(path), ""
    )

# Plot comparisons
for figure_name, variables in FIGURES.items():

    available = [
        v for v in variables
        if all(v in d for d in data.values())
    ]

    missing = [v for v in variables if v not in available]

    if missing:
        print(f"{figure_name}: skipping missing variables: {missing}")

    if not available:
        print(f"{figure_name}: no matching variables found")
        continue

    fig, axes = plt.subplots(
        len(available), 1,
        figsize=(12, 3.2 * len(available)),
        sharex=True,
        squeeze=False
    )

    for ax, variable in zip(axes[:, 0], available):
        for scenario, results in data.items():
            series = results[variable]

            if isinstance(series, pd.Series):
                x = series.index
                y = series.values
            else:
                x = range(len(series))
                y = series

            ax.plot(
                x, y,
                label=scenario,
                linewidth=1.4
            )

        ax.set_title(variable)
        ax.set_ylabel("Model output")
        ax.grid(alpha=0.25)
        ax.legend()

    axes[-1, 0].set_xlabel("Simulation date / time step")
    fig.suptitle(
        f"Baseline vs FKC Rehabilitation: {figure_name}",
        fontsize=15
    )

    fig.tight_layout()

    output_path = OUTPUT_DIR / f"{figure_name}.png"
    fig.savefig(output_path, dpi=300, bbox_inches="tight")
    plt.close(fig)

    print(f"Saved: {output_path}")

print("Finished!")
