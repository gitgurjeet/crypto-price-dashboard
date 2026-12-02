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
import time
from fetch_data import fetch_live_prices, save_to_history, CSV_PATH, fetch_coin_history, STABLECOINS, fetch_fear_greed, fetch_inr_prices
from charts import generate_all_charts, prediction_chart, price_trend_chart, calculate_risk_score, calculate_dca, backtest_forecast
from generate_dashboard import generate_dashboard, generate_all_coin_pages , generate_landing_page
from predict import predict_price
from news import get_market_news


def forecast_with_retry(coin_id, days=90, periods=7, max_retries=3):
    """Try fetching + forecasting a coin, retrying with a longer wait if rate-limited."""
    for attempt in range(max_retries):
        try:
            history = fetch_coin_history(coin_id, days=days)
            forecast = predict_price(history, periods=periods)
            prediction_chart(history, forecast, coin_id)
            return True
        except Exception as e:
            if "429" in str(e) and attempt < max_retries - 1:
                wait = 20 * (attempt + 1)
                print(f"   Rate limited, waiting {wait}s before retry...")
                time.sleep(wait)
            else:
                print(f"   Failed for {coin_id}: {e}")
                return False


def run_pipeline():
    print("=" * 50)
    print("Starting crypto dashboard pipeline")
    print("=" * 50)

    latest_df = fetch_live_prices()

    print("Fetching INR prices and Fear & Greed Index...")
    inr_map = fetch_inr_prices(latest_df["id"].tolist())
    latest_df["price_inr"] = latest_df["id"].map(inr_map)
    fear_greed = fetch_fear_greed()
    print("Fetching crypto news and sentiment... ")
    market_news = get_market_news()

    save_to_history(latest_df)

    history_df = pd.read_csv(CSV_PATH)
    generate_all_charts(latest_df, history_df)

    print("Generating price forecast for all coins...")
    coin_ids = latest_df["id"].tolist()

    risk_scores = {}
    dca_results = {}
    accuracy_results = {}


    for coin_id in coin_ids:
        if coin_id in STABLECOINS:
            print(f" Skipping {coin_id} (stablecoin)")
            continue
        try:
            print(f" Forcasting {coin_id}.....")
            history = fetch_coin_history(coin_id , days=90)
            price_trend_chart(history, coin_id)
            risk_scores[coin_id] = calculate_risk_score(history)
            dca_results[coin_id] = calculate_dca(history)
            accuracy_results[coin_id] = backtest_forecast(history)
            forcast = predict_price(history, periods=7)
            prediction_chart(history, forcast, coin_id)
        except Exception as e:
            print(f" Failed for {coin_id}: {e}")


        time.sleep(3)

    generate_dashboard(latest_df, fear_greed,market_news)
    generate_all_coin_pages(latest_df, STABLECOINS,risk_scores,dca_results, accuracy_results)
    generate_landing_page()

    print("=" * 50)
    print("Done! Open 'dashboard.html' in your browser")
    print("=" * 50)


if __name__ == "__main__":
    run_pipeline()