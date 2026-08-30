"""
analysis.py
-----------
All core Pandas analysis for the Food Delivery Analytics Challenge:
 - basic descriptive statistics
 - Q1: traffic impact on delivery time
 - Q2: distance impact on delivery time
 - Q3: combined weather + traffic impact on delivery time

Every function returns plain Python / Pandas objects (no hard-coded
answers) so results are always computed directly from the dataframe
that is passed in.
"""

import pandas as pd


def basic_stats(df: pd.DataFrame) -> dict:
    """Core descriptive statistics required by the challenge (section 3C)."""
    return {
        "total_deliveries": int(len(df)),
        "avg_delivery_time_min": round(df["Time_taken (min)"].mean(), 2),
        "min_delivery_time_min": int(df["Time_taken (min)"].min()),
        "max_delivery_time_min": int(df["Time_taken (min)"].max()),
        "avg_distance_km": round(df["distance_km"].mean(), 2),
        "avg_speed_kmph": round(
            (df["distance_km"] / (df["Time_taken (min)"] / 60)).mean(), 2
        ),
        "avg_delivery_person_rating": round(df["Delivery_person_Ratings"].mean(), 2),
        "avg_delivery_person_age": round(df["Delivery_person_Age"].mean(), 1),
    }


def traffic_impact(df: pd.DataFrame) -> pd.Series:
    """Q1: average delivery time per traffic condition, sorted descending."""
    return (
        df.groupby("Road_traffic_density", observed=True)["Time_taken (min)"]
        .mean()
        .sort_values(ascending=False)
    )


def distance_impact(df: pd.DataFrame) -> dict:
    """
    Q2: relationship between distance and delivery time.
    Uses a Pearson correlation plus average delivery time per distance
    bucket so the conclusion is backed by concrete numbers.
    """
    correlation = df["distance_km"].corr(df["Time_taken (min)"])

    max_dist = df["distance_km"].max()
    step = 5
    edges = list(range(0, int(max_dist) + step + 1, step))
    if edges[-1] <= max_dist:
        edges.append(edges[-1] + step)
    labels = [f"{edges[i]}-{edges[i+1]} km" for i in range(len(edges) - 1)]

    df_binned = df.copy()
    df_binned["distance_bucket"] = pd.cut(
        df_binned["distance_km"], bins=edges, labels=labels, include_lowest=True
    )
    by_bucket = (
        df_binned.groupby("distance_bucket", observed=True)["Time_taken (min)"]
        .mean()
        .round(2)
    )

    return {
        "correlation": round(float(correlation), 3),
        "avg_time_by_distance_bucket": by_bucket,
    }


def combined_conditions_impact(df: pd.DataFrame, top_n: int = 5) -> pd.Series:
    """Q3: average delivery time per (weather, traffic) combination."""
    combined = (
        df.groupby(["Weather_conditions", "Road_traffic_density"], observed=True)[
            "Time_taken (min)"
        ]
        .mean()
        .sort_values(ascending=False)
    )
    return combined.head(top_n)


def generate_business_insights(df: pd.DataFrame) -> list:
    """
    Derives at least 3 data-driven business insights (section 3F).
    Numbers are computed live from df, not hard-coded.
    """
    insights = []

    # Insight 1: worst traffic condition
    t = traffic_impact(df)
    worst_traffic, worst_traffic_val = t.index[0], t.iloc[0]
    best_traffic, best_traffic_val = t.index[-1], t.iloc[-1]
    gap = round(worst_traffic_val - best_traffic_val, 1)
    insights.append(
        f"Deliveries made during '{worst_traffic}' traffic take on average "
        f"{worst_traffic_val:.1f} minutes, {gap} minutes longer than in "
        f"'{best_traffic}' traffic ({best_traffic_val:.1f} min). Routing or "
        f"dispatch decisions that avoid high-traffic windows could meaningfully "
        f"cut delivery time."
    )

    # Insight 2: distance vs time correlation
    d = distance_impact(df)
    insights.append(
        f"Distance and delivery time have a correlation of {d['correlation']}, "
        f"showing that longer distances reliably increase delivery time. "
        f"The company should factor distance more heavily into promised "
        f"delivery-time estimates shown to customers."
    )

    # Insight 3: worst weather+traffic combo
    c = combined_conditions_impact(df, top_n=1)
    (weather, traffic), val = c.index[0], c.iloc[0]
    insights.append(
        f"The slowest combination is '{weather}' weather with '{traffic}' "
        f"traffic, averaging {val:.1f} minutes per delivery. This combination "
        f"should trigger proactive customer notifications and possibly dynamic "
        f"delivery-fee adjustments."
    )

    # Insight 4 (bonus): festival effect
    if "Festival" in df.columns:
        fest = df.groupby("Festival", observed=True)["Time_taken (min)"].mean()
        if "Yes" in fest.index and "No" in fest.index:
            diff = round(fest["Yes"] - fest["No"], 1)
            insights.append(
                f"Deliveries during festivals take {diff:+.1f} minutes on average "
                f"compared to non-festival days ({fest['Yes']:.1f} vs "
                f"{fest['No']:.1f} min), suggesting the company should add extra "
                f"riders or buffer time during festival periods."
            )

    # Insight 5 (bonus): rating vs vehicle condition
    if "Vehicle_condition" in df.columns:
        vc = df.groupby("Vehicle_condition", observed=True)["Time_taken (min)"].mean()
        insights.append(
            f"Average delivery time varies by vehicle condition rating "
            f"({', '.join(f'{k}: {v:.1f} min' for k, v in vc.items())}), "
            f"indicating that better-maintained vehicles may complete "
            f"deliveries faster and could be prioritized for high-traffic zones."
        )

    return insights
