
import h5py
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from pathlib import Path

# Existing CALFEWS simulation results
output_dir = Path("results/2-year_example")
hdf5_path = output_dir / "results.hdf5"
fig_dir = output_dir / "figures"
fig_dir.mkdir(exist_ok=True)

# Load data and column names
with h5py.File(hdf5_path, "r") as f:
    dataset = f["s"]

    column_keys = sorted(
        (k for k in dataset.attrs if k.startswith("columns")),
        key=lambda k: int(k.replace("columns", ""))
    )

    names = []
    for key in column_keys:
        names.extend(
            x.decode() if isinstance(x, bytes) else str(x)
            for x in dataset.attrs[key]
        )

    dates = pd.date_range(
        start=str(dataset.attrs["start_date"]),
        periods=dataset.shape[0],
        freq="D"
    )

    df = pd.DataFrame(dataset[:], index=dates, columns=names)

def plot_variables(variables, title, filename):
    available = [v for v in variables if v in df.columns]
    missing = [v for v in variables if v not in df.columns]

    if missing:
        print("Missing variables:", missing)
    if not available:
        return

    fig, axes = plt.subplots(
        len(available), 1,
        figsize=(11, 2.7 * len(available)),
        sharex=True,
        squeeze=False
    )

    for ax, variable in zip(axes[:, 0], available):
        ax.plot(df.index, df[variable], linewidth=1.3)
        ax.set_ylabel(variable)
        ax.grid(alpha=0.3)

    axes[-1, 0].set_xlabel("Date")
    fig.suptitle(title)
    fig.tight_layout()

    path = fig_dir / filename
    fig.savefig(path, dpi=200)
    plt.close(fig)
    print("Saved:", path)

# Figure 1: Reservoir
plot_variables(
    ["millerton_S", "millerton_R", "millerton_Q"],
    "Millerton Reservoir Operations",
    "01_millerton.png"
)

# Figure 2: Canal
plot_variables(
    ["fkc_NFWB_flow", "fkc_COF_flow", "fkc_FRS_flow"],
    "Friant-Kern Canal Flows",
    "02_fkc_flows.png"
)

# Figure 3: District deliveries
plot_variables(
    ["arvin_friant1_delivery", "arvin_friant2_delivery",
     "delano_friant1_delivery", "delano_friant2_delivery"],
    "Friant Contract Deliveries",
    "03_district_deliveries.png"
)

print("All available figures generated.")

