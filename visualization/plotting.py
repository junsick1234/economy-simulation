"""
Plotting utilities.

This file contains graph-generation code only. It does not modify the
simulation model.
"""

import matplotlib.pyplot as plt
import pandas as pd

from config.parameters import SimulationConfig
from utils.helpers import ensure_folder


PLOT_COLUMNS = [
    "gdp",
    "potential_gdp",
    "output_gap",
    "inflation",
    "unemployment_rate",
    "interest_rate",
    "exchange_rate",
    "consumption",
    "investment",
    "net_exports",
]


def plot_results(df: pd.DataFrame, config: SimulationConfig) -> None:
    """Show the main v0.2 simulation graphs."""

    fig, axes = plt.subplots(len(PLOT_COLUMNS), 1, figsize=(14, 18), sharex=True)

    for ax, variable in zip(axes, PLOT_COLUMNS):
        ax.plot(df["period"], df[variable])
        ax.set_title(variable)
        ax.grid(True)

    axes[-1].set_xlabel("Period, monthly")
    plt.tight_layout()

    if config.save_plots:
        folder = ensure_folder(config.plot_output_dir)
        plt.savefig(folder / "simulation_graph_v02.png", dpi=150)

    plt.show()
