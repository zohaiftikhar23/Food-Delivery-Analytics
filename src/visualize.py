"""
visualize.py
------------
Generates the two required charts (plus two bonus charts) and saves them
as PNG files with clean, readable formatting.
"""

import os
import matplotlib.pyplot as plt
import pandas as pd

plt.rcParams.update({
    "figure.dpi": 120,
    "font.size": 11,
    "axes.titlesize": 14,
    "axes.titleweight": "bold",
    "axes.labelsize": 12,
})

COLOR_PRIMARY = "#2563eb"
COLOR_ACCENT = "#f97316"


def chart_traffic_bar(df: pd.DataFrame, out_path: str):
    """Chart 1 (required): average delivery time by traffic density."""
    avg_time = (
        df.groupby("Road_traffic_density", observed=True)["Time_taken (min)"]
        .mean()
        .sort_values(ascending=False)
    )

    fig, ax = plt.subplots(figsize=(7, 5))
    bars = ax.bar(avg_time.index.astype(str), avg_time.values, color=COLOR_PRIMARY)
    ax.bar_label(bars, fmt="%.1f", padding=3)

    ax.set_title("Average Delivery Time by Road Traffic Density")
    ax.set_xlabel("Road Traffic Density")
    ax.set_ylabel("Average Delivery Time (minutes)")
    ax.spines[["top", "right"]].set_visible(False)
    ax.grid(axis="y", linestyle="--", alpha=0.4)

    fig.tight_layout()
    fig.savefig(out_path, bbox_inches="tight")
    plt.close(fig)


def chart_distance_scatter(df: pd.DataFrame, out_path: str):
    """Chart 2 (required): delivery distance vs delivery time."""
    fig, ax = plt.subplots(figsize=(7, 5))
    ax.scatter(
        df["distance_km"], df["Time_taken (min)"],
        alpha=0.15, s=10, color=COLOR_PRIMARY, edgecolors="none",
    )

    # Trend line
    z = df[["distance_km", "Time_taken (min)"]].dropna()
    coeffs = pd.Series(
        __import__("numpy").polyfit(z["distance_km"], z["Time_taken (min)"], 1)
    )
    x_line = [z["distance_km"].min(), z["distance_km"].max()]
    y_line = [coeffs[0] * x + coeffs[1] for x in x_line]
    ax.plot(x_line, y_line, color=COLOR_ACCENT, linewidth=2.5, label="Trend line")

    ax.set_title("Delivery Distance vs. Delivery Time")
    ax.set_xlabel("Distance (km)")
    ax.set_ylabel("Delivery Time (minutes)")
    ax.spines[["top", "right"]].set_visible(False)
    ax.grid(axis="both", linestyle="--", alpha=0.3)
    ax.legend()

    fig.tight_layout()
    fig.savefig(out_path, bbox_inches="tight")
    plt.close(fig)


def chart_weather_traffic_heatmap(df: pd.DataFrame, out_path: str):
    """Bonus chart: weather x traffic heatmap of average delivery time."""
    pivot = df.pivot_table(
        index="Weather_conditions", columns="Road_traffic_density",
        values="Time_taken (min)", aggfunc="mean", observed=True,
    )

    fig, ax = plt.subplots(figsize=(8, 5.5))
    im = ax.imshow(pivot.values, cmap="OrRd", aspect="auto")

    ax.set_xticks(range(len(pivot.columns)))
    ax.set_xticklabels(pivot.columns, rotation=0)
    ax.set_yticks(range(len(pivot.index)))
    ax.set_yticklabels(pivot.index)

    for i in range(pivot.shape[0]):
        for j in range(pivot.shape[1]):
            val = pivot.values[i, j]
            if pd.notna(val):
                ax.text(j, i, f"{val:.1f}", ha="center", va="center", fontsize=9)

    ax.set_title("Average Delivery Time: Weather x Traffic (minutes)")
    ax.set_xlabel("Road Traffic Density")
    ax.set_ylabel("Weather Condition")
    fig.colorbar(im, ax=ax, label="Avg. Delivery Time (min)")

    fig.tight_layout()
    fig.savefig(out_path, bbox_inches="tight")
    plt.close(fig)


def chart_city_boxplot(df: pd.DataFrame, out_path: str):
    """Bonus chart: delivery time distribution by city type."""
    fig, ax = plt.subplots(figsize=(7, 5))
    cities = df["City"].cat.categories if hasattr(df["City"], "cat") else df["City"].unique()
    data = [df.loc[df["City"] == c, "Time_taken (min)"] for c in cities]

    bp = ax.boxplot(data, tick_labels=list(cities), patch_artist=True)
    for patch in bp["boxes"]:
        patch.set_facecolor(COLOR_PRIMARY)
        patch.set_alpha(0.6)

    ax.set_title("Delivery Time Distribution by City Type")
    ax.set_xlabel("City Type")
    ax.set_ylabel("Delivery Time (minutes)")
    ax.spines[["top", "right"]].set_visible(False)
    ax.grid(axis="y", linestyle="--", alpha=0.4)

    fig.tight_layout()
    fig.savefig(out_path, bbox_inches="tight")
    plt.close(fig)


def generate_all_charts(df: pd.DataFrame, out_dir: str):
    os.makedirs(out_dir, exist_ok=True)
    chart_traffic_bar(df, os.path.join(out_dir, "chart1_traffic_vs_time.png"))
    chart_distance_scatter(df, os.path.join(out_dir, "chart2_distance_vs_time.png"))
    chart_weather_traffic_heatmap(df, os.path.join(out_dir, "chart3_weather_traffic_heatmap.png"))
    chart_city_boxplot(df, os.path.join(out_dir, "chart4_city_boxplot.png"))
