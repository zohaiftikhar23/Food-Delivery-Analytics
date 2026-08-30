# Food Delivery Analytics Challenge

Python + Pandas analysis of 38,964 food-delivery records to help a
delivery company understand what drives delivery time, backed by
visualizations and an AI-generated business explanation.

## Project Structure

```
.
├── data/
│   └── food_delivery_dataset.csv     # provided dataset (38,964 rows x 22 cols)
├── src/
│   ├── clean_data.py                 # loading + cleaning logic
│   ├── analysis.py                   # Q1/Q2/Q3 + basic stats + insights
│   ├── visualize.py                  # chart generation
│   └── ai_explain.py                 # Claude API business explanation
├── outputs/
│   ├── charts/                       # generated PNG charts
│   └── analysis_report.txt           # full generated text report
├── main.py                           # runs the entire pipeline
├── requirements.txt
└── README.md
```

## How to Run

```bash
pip install -r requirements.txt
python main.py
```

Optional — enable the live AI explanation (Section G) instead of the
offline fallback:

```bash
export ANTHROPIC_API_KEY="your-key-here"   # never hard-code this
python main.py
```

The project runs end-to-end with **no manual code changes** either way —
if no API key is present, a deterministic offline explanation is used
automatically so the pipeline never breaks.

## Dataset

22 columns covering delivery-person details, restaurant/delivery
coordinates, order timing, weather, road-traffic density, vehicle
condition, multiple-deliveries flag, festival flag, city type, distance
(km), delivery time (minutes), and a pre-computed delivery-speed label.

## A. Load & Understand

`main.py` prints row/column counts, column names, dtypes, missing-value
counts per column, and duplicate-record counts before any cleaning is
applied (see console output / `outputs/analysis_report.txt`).

## B. Data Cleaning — Decisions

| Issue | Column(s) | Decision | Reason |
|---|---|---|---|
| Missing values (~2.6%) | `Delivery_person_Age` | Filled with **median** | Robust to outliers; age is a discrete, roughly symmetric field |
| Missing values (~2.7%) | `Delivery_person_Ratings` | Filled with **median** | Ratings are skewed toward 4.5–5.0, so mean would overstate low ratings' impact |
| Missing values (~2.1%) | `Time_Orderd` | Left as-is (unused downstream) | Not required for any of the 3 competition questions; dropping rows would lose otherwise-complete data |
| Duplicates | all | `drop_duplicates()` (none found, 0 removed) | Safety net for future data refreshes |
| Whitespace / stray characters | all text columns | `.str.strip()` | Prevents grouping bugs (e.g. `"Jam "` vs `"Jam"`) |
| Date parsing | `Order_Date` | Parsed to `datetime` (`%d-%m-%Y`) | Enables any future time-series analysis |
| Type enforcement | `Time_taken (min)`, `distance_km` | Coerced to numeric | Required for aggregation/statistics |
| Categorical typing | Weather, Traffic, Order type, Vehicle type, Festival, City, delivery_speed | Cast to `category` dtype | Memory efficiency + faster `groupby` |

No rows were dropped for "invalid" values — a manual scan of every
categorical column's unique values found no corrupted placeholder text,
and there were no negative distances or delivery times.

Full logic lives in `src/clean_data.py`.

## C. Basic Analysis

Computed programmatically in `src/analysis.py::basic_stats()`:

- Total deliveries
- Average / minimum / maximum delivery time
- Average delivery distance and average delivery speed (km / distance ÷ time)
- Average delivery-person rating and age

## D. Competition Questions — Answers

All answers are computed live from the cleaned dataframe (no hard-coded
values) — see `src/analysis.py`.

**Q1 — Traffic Impact:** `Jam` traffic has the highest average delivery
time (~31.4 minutes), followed by High, Medium, then Low traffic
(~21.5 minutes) — roughly a 10-minute gap between the best and worst
traffic conditions.

**Q2 — Distance Impact:** Distance and delivery time are positively
correlated (Pearson r ≈ 0.32). Grouping deliveries into 5 km distance
buckets confirms the trend: average delivery time rises from ~22.4
minutes at 0–5 km to ~30 minutes for deliveries beyond 10 km, after
which it plateaus — suggesting distance matters most in the first
10 km and other factors (traffic, weather) dominate beyond that.

**Q3 — Combined Conditions:** `Fog` weather combined with `Jam` traffic
produces the highest average delivery time (~36.9 minutes), with
`Cloudy` + `Jam` close behind (~36.7 minutes). Every weather condition
paired with `Jam` traffic lands in the top 5 slowest combinations,
showing traffic dominates the effect but bad weather compounds it.

## E. Visualizations

Generated in `src/visualize.py`, saved to `outputs/charts/`:

1. **`chart1_traffic_vs_time.png`** (required) — bar chart, average
   delivery time by traffic density.
2. **`chart2_distance_vs_time.png`** (required) — scatter plot with
   trend line, delivery distance vs. delivery time.
3. **`chart3_weather_traffic_heatmap.png`** (bonus) — heatmap of
   average delivery time across every weather × traffic combination.
4. **`chart4_city_boxplot.png`** (bonus) — boxplot of delivery-time
   distribution by city type.

## F. Business Insights

1. **Traffic is the single biggest lever.** Jam-traffic deliveries take
   ~10 minutes longer than low-traffic ones — smarter dispatch timing
   or traffic-aware routing has the highest ROI for cutting delivery
   time.
2. **Distance matters, but has a ceiling.** Delivery time increases
   with distance up to ~10 km, after which other factors dominate —
   delivery-time estimates shown to customers should weight distance
   more heavily in the 0–10 km range.
3. **Weather compounds traffic delays.** Fog/Cloudy + Jam is the worst
   combination — this should trigger proactive customer notifications
   and possibly temporary delivery-fee or ETA adjustments.
4. **Festivals significantly slow deliveries** (~+19 minutes on
   average) — the business should schedule extra riders or buffer
   time around known festival dates.
5. **Vehicle condition correlates with speed** — better-maintained
   vehicles complete deliveries faster, suggesting maintenance
   scheduling could be an easy operational win.

## G. AI-Powered Explanation

`src/ai_explain.py` sends the *already-computed* Pandas results (not
raw data) to the Claude API, which turns them into a short business
narrative. Pandas performs 100% of the actual analysis — the LLM only
writes the explanation. If `ANTHROPIC_API_KEY` is not set, a
deterministic offline fallback explanation is generated instead so the
project always runs without manual changes.

## Notes

- No Machine Learning is used or required, per the challenge rules.
- No API key is hard-coded anywhere in the code.
- The three competition questions are all answered programmatically
  from the cleaned dataframe.
