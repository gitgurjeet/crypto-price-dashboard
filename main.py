"""
main.py
-------
Runs the full pipeline in order:
1. Fetch live prices
2. Save them to history
3. Generate charts
4. Build the HTML dashboard

Run with:  python main.py
"""

import pandas as pd
from fetch_data import fetch_live_prices, save_to_history, CSV_PATH
from charts import generate_all_charts
from generate_dashboard import generate_dashboard


def run_pipeline():
    print("=" * 50)
    print("Starting crypto dashboard pipeline")
    print("=" * 50)

    latest_df = fetch_live_prices()
    save_to_history(latest_df)

    history_df = pd.read_csv(CSV_PATH)
    generate_all_charts(latest_df, history_df)
    generate_dashboard(latest_df)

    print("=" * 50)
    print("Done! Open 'dashboard.html' in your browser")
    print("=" * 50)


if __name__ == "__main__":
    run_pipeline()
