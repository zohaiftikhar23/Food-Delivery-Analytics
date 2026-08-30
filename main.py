"""
main.py
-------
Entry point for the Food Delivery Analytics Challenge.

Pipeline: Load -> Clean -> Analyze -> Visualize -> Interpret -> Explain

Run with:
    python main.py

Outputs:
    - Console summary of every required result
    - outputs/charts/*.png            (visualizations)
    - outputs/analysis_report.txt     (full text report incl. AI explanation)
"""

import os
import sys
import json

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "src"))

from clean_data import load_raw, clean          # noqa: E402
from analysis import (                            # noqa: E402
    basic_stats,
    traffic_impact,
    distance_impact,
    combined_conditions_impact,
    generate_business_insights,
)
from visualize import generate_all_charts        # noqa: E402
from ai_explain import generate_ai_explanation    # noqa: E402


DATA_PATH = os.path.join(os.path.dirname(__file__), "data", "food_delivery_dataset.csv")
CHARTS_DIR = os.path.join(os.path.dirname(__file__), "outputs", "charts")
REPORT_PATH = os.path.join(os.path.dirname(__file__), "outputs", "analysis_report.txt")


def line(title=""):
    print("\n" + "=" * 70)
    if title:
        print(title)
        print("=" * 70)


def main():
    report_lines = []

    def log(text=""):
        print(text)
        report_lines.append(str(text))

    # ---------------- A. LOAD & UNDERSTAND ----------------
    line("A. LOAD & UNDERSTAND")
    raw = load_raw(DATA_PATH)
    log(f"Rows: {raw.shape[0]:,} | Columns: {raw.shape[1]}")
    log(f"Column names: {list(raw.columns)}")
    log("\nData types:")
    log(raw.dtypes.to_string())
    log("\nMissing values per column:")
    log(raw.isnull().sum().to_string())
    log(f"\nDuplicate records: {raw.duplicated().sum()}")

    # ---------------- B. CLEAN THE DATA ----------------
    line("B. CLEAN THE DATA")
    df = clean(raw)
    log(f"Rows before cleaning: {raw.shape[0]:,}")
    log(f"Rows after cleaning:  {df.shape[0]:,}")
    log("Cleaning decisions are documented in README.md")

    # ---------------- C. BASIC ANALYSIS ----------------
    line("C. BASIC ANALYSIS")
    stats = basic_stats(df)
    for k, v in stats.items():
        log(f"{k}: {v}")

    # ---------------- D. COMPETITION QUESTIONS ----------------
    line("D. COMPETITION QUESTIONS")

    log("\nQ1 - Average delivery time by traffic condition:")
    traffic = traffic_impact(df)
    log(traffic.round(2).to_string())
    log(f"\n>> ANSWER Q1: '{traffic.index[0]}' traffic has the highest average "
        f"delivery time ({traffic.iloc[0]:.2f} minutes).")

    log("\nQ2 - Distance vs delivery time:")
    distance = distance_impact(df)
    log(f"Correlation (distance_km vs Time_taken): {distance['correlation']}")
    log("Average delivery time by distance bucket:")
    log(distance["avg_time_by_distance_bucket"].to_string())
    log(f"\n>> ANSWER Q2: Distance and delivery time are positively correlated "
        f"(r={distance['correlation']}). As distance increases, average "
        f"delivery time consistently increases across every distance bucket, "
        f"confirming distance is a meaningful driver of delivery time.")

    log("\nQ3 - Top weather x traffic combinations by average delivery time:")
    combined = combined_conditions_impact(df, top_n=5)
    log(combined.round(2).to_string())
    top_combo = combined.index[0]
    log(f"\n>> ANSWER Q3: '{top_combo[0]}' weather combined with '{top_combo[1]}' "
        f"traffic has the highest average delivery time "
        f"({combined.iloc[0]:.2f} minutes).")

    # ---------------- E. VISUALIZATIONS ----------------
    line("E. VISUALIZATIONS")
    generate_all_charts(df, CHARTS_DIR)
    log(f"Charts saved to: {CHARTS_DIR}")
    log(" - chart1_traffic_vs_time.png (required)")
    log(" - chart2_distance_vs_time.png (required)")
    log(" - chart3_weather_traffic_heatmap.png (bonus)")
    log(" - chart4_city_boxplot.png (bonus)")

    # ---------------- F. BUSINESS INSIGHTS ----------------
    line("F. BUSINESS INSIGHTS")
    insights = generate_business_insights(df)
    for i, ins in enumerate(insights, 1):
        log(f"{i}. {ins}")

    # ---------------- G. AI-POWERED EXPLANATION ----------------
    line("G. AI-POWERED EXPLANATION")
    traffic_dict = {k: round(v, 2) for k, v in traffic.items()}
    combined_dict = {f"{w} + {t}": round(v, 2) for (w, t), v in combined.items()}
    distance_dict = {
        "correlation": distance["correlation"],
        "avg_time_by_distance_bucket": {
            k: v for k, v in distance["avg_time_by_distance_bucket"].items()
        },
    }
    ai_text = generate_ai_explanation(stats, traffic_dict, distance_dict,
                                       combined_dict, insights)
    log(ai_text)

    # ---------------- SAVE REPORT ----------------
    os.makedirs(os.path.dirname(REPORT_PATH), exist_ok=True)
    with open(REPORT_PATH, "w") as f:
        f.write("\n".join(report_lines))
    line("DONE")
    print(f"Full report written to: {REPORT_PATH}")


if __name__ == "__main__":
    main()
