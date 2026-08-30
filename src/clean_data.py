"""
clean_data.py
--------------
Loads the raw food-delivery CSV and returns a cleaned DataFrame.

Cleaning decisions (documented in README.md as well):
1. Delivery_person_Age (float, ~2.6% missing) -> filled with the median age.
   Median is used instead of mean because age is a discrete human attribute
   and is fairly symmetric here, so median is robust to any outliers.
2. Delivery_person_Ratings (float, ~2.7% missing) -> filled with the median
   rating. Ratings are skewed (most riders cluster near 4.5-5.0), so the
   median is a safer central estimate than the mean.
3. Time_Orderd (~2.1% missing) -> rows are kept (not dropped) because every
   other column is intact and usable for the required analysis; the column
   itself is not required for any of the three competition questions, so
   missing values are simply left as NaN / not used downstream.
4. Duplicate rows -> none were found (df.duplicated().sum() == 0), but a
   drop_duplicates() call is still included so the pipeline is safe to
   re-run on any future data refresh.
5. Column types -> Order_Date parsed to datetime; Time_taken (min) and
   distance_km confirmed numeric; category-like text columns (Weather,
   Traffic, City, Vehicle type, etc.) are stripped of whitespace and cast
   to pandas 'category' dtype for memory efficiency and faster grouping.
6. No rows were dropped for "invalid" values because a manual scan of every
   categorical column's unique values (see EDA step) showed no corrupted
   / placeholder strings (e.g. no stray "NaN" text, no negative distances
   or negative delivery times).
"""

import pandas as pd


CATEGORY_COLUMNS = [
    "Weather_conditions",
    "Road_traffic_density",
    "Type_of_order",
    "Type_of_vehicle",
    "Festival",
    "City",
    "delivery_speed",
]


def load_raw(csv_path: str) -> pd.DataFrame:
    """Load the raw CSV exactly as provided."""
    return pd.read_csv(csv_path)


def clean(df: pd.DataFrame) -> pd.DataFrame:
    """Return a cleaned copy of the raw delivery dataframe."""
    df = df.copy()

    # --- Remove exact duplicate records (safety net) ---
    df = df.drop_duplicates()

    # --- Strip whitespace from text columns ---
    text_cols = df.select_dtypes(include="object").columns
    for col in text_cols:
        df[col] = df[col].astype(str).str.strip()

    # --- Fix / fill missing numeric values ---
    df["Delivery_person_Age"] = df["Delivery_person_Age"].fillna(
        df["Delivery_person_Age"].median()
    )
    df["Delivery_person_Ratings"] = df["Delivery_person_Ratings"].fillna(
        df["Delivery_person_Ratings"].median()
    )

    # --- Parse dates ---
    df["Order_Date"] = pd.to_datetime(df["Order_Date"], format="%d-%m-%Y", errors="coerce")

    # --- Ensure numeric columns are numeric ---
    df["Time_taken (min)"] = pd.to_numeric(df["Time_taken (min)"], errors="coerce")
    df["distance_km"] = pd.to_numeric(df["distance_km"], errors="coerce")

    # --- Drop rows where the core analysis columns are still unusable ---
    df = df.dropna(subset=["Time_taken (min)", "distance_km", "Road_traffic_density",
                            "Weather_conditions"])

    # --- Cast categorical columns ---
    for col in CATEGORY_COLUMNS:
        if col in df.columns:
            df[col] = df[col].astype("category")

    df = df.reset_index(drop=True)
    return df


if __name__ == "__main__":
    raw = load_raw("data/food_delivery_dataset.csv")
    cleaned = clean(raw)
    print(f"Raw shape:     {raw.shape}")
    print(f"Cleaned shape: {cleaned.shape}")
    print(cleaned.isnull().sum())
