"""
fetch_data.py
--------------
Fetches live cryptocurrency prices from the CoinGecko API (free, no key needed).
"""

import requests
import pandas as pd
from datetime import datetime
import os

# Coins - CoinGecko 
COINS = ["bitcoin", "ethereum", "solana", "ripple", "dogecoin",
         "cardano", "polkadot", "litecoin", "tron", "avalanche-2"]

CSV_PATH = "data/price_history.csv"


def fetch_live_prices():
    """Get current price data for all tracked coins."""
    url = "https://api.coingecko.com/api/v3/coins/markets"
    params = {
        "vs_currency": "usd",
        "ids": ",".join(COINS),
        "order": "market_cap_desc",
        "price_change_percentage": "24h"
    }

    response = requests.get(url, params=params, timeout=10)
    response.raise_for_status()
    data = response.json()

    #COLUMNS
    df = pd.DataFrame(data)[[
        "id", "symbol", "name", "current_price",
        "market_cap", "total_volume",
        "price_change_percentage_24h"
    ]]
    df.columns = ["id", "symbol", "name", "price_usd",
                  "market_cap", "volume_24h", "change_24h_pct"]

    df["timestamp"] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    return df


def save_to_history(df):
    """Append the latest data to the CSV so we can track price history over time."""
    os.makedirs("data", exist_ok=True)
    file_exists = os.path.exists(CSV_PATH)
    df.to_csv(CSV_PATH, mode="a", header=not file_exists, index=False)
    print(f"Saved {len(df)} coins to {CSV_PATH}")


if __name__ == "__main__":
    print("Fetching live prices...")
    df = fetch_live_prices()
    print(df[["name", "price_usd", "change_24h_pct"]])
    save_to_history(df)
