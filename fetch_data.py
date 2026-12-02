"""
fetch_data.py
--------------
Fetches live cryptocurrency prices from the CoinGecko API.
"""

import requests
import pandas as pd
from datetime import datetime
import os

API_KEY = "CG-6ChV94wyQmEnDDsy7WiqihWk"
HEADERS = {"x-cg-demo-api-key": API_KEY}

STABLECOINS = [
    "tether", "usd-coin", "usds", "dai", "ethena-usde", "usd1-wlfi",
    "global-dollar", "paypal-usd", "ripple-usd", "ondo-us-dollar-yield",
    "hashnote-usyc", "blackrock-usd-institutional-digital-liquidity-fund",
    "tether-gold", "pax-gold"
]

CSV_PATH = "data/price_history.csv"

def fetch_live_prices(top_n=50):
    """Get current price data for the top N coins by market cap."""
    url = "https://api.coingecko.com/api/v3/coins/markets"
    params = {
    "vs_currency": "usd",
    "order": "market_cap_desc",
    "per_page": top_n,
    "page": 1,
    "price_change_percentage": "24h,7d,30d"
}

    response = requests.get(url, params=params, headers=HEADERS, timeout=10)
    response.raise_for_status()
    data = response.json()

    df = pd.DataFrame(data)[[
    "id", "symbol", "name", "current_price",
    "market_cap", "total_volume",
    "price_change_percentage_24h_in_currency",
    "price_change_percentage_7d_in_currency",
    "price_change_percentage_30d_in_currency"
]]
    df.columns = ["id", "symbol", "name", "price_usd",
              "market_cap", "volume_24h",
              "change_24h_pct", "change_7d_pct", "change_30d_pct"]

    df["timestamp"] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    return df


def save_to_history(df):
    """Append the latest data to the CSV so we can track price history over time."""
    os.makedirs("data", exist_ok=True)
    file_exists = os.path.exists(CSV_PATH)
    df.to_csv(CSV_PATH, mode="a", header=not file_exists, index=False)
    print(f"Saved {len(df)} coins to {CSV_PATH}")


def fetch_coin_history(coin_id="bitcoin", days=90):
    """Fetch historical daily prices for one coin — used for prediction."""
    url = f"https://api.coingecko.com/api/v3/coins/{coin_id}/market_chart"
    params = {"vs_currency": "usd", "days": days, "interval": "daily"}

    response = requests.get(url, params=params, headers=HEADERS, timeout=10)
    response.raise_for_status()
    data = response.json()

    prices = data["prices"]
    df = pd.DataFrame(prices, columns=["timestamp", "price_usd"])
    df["timestamp"] = pd.to_datetime(df["timestamp"], unit="ms")
    df["id"] = coin_id
    return df[["id", "timestamp", "price_usd"]]


def fetch_fear_greed():
    """Fetch the current Crypto Fear & Greed Index (free, no key needed)."""
    try:
        response = requests.get("https://api.alternative.me/fng/", timeout=10)
        response.raise_for_status()
        data = response.json()["data"][0]
        return {"value": int(data["value"]), "label": data["value_classification"]}
    except Exception as e:
        print(f" Could not fetch Fear & Greed Index: {e}")
        return {"value": 50, "label": "Neutral"}


def fetch_inr_prices(coin_ids):
    """Fetch INR prices for a list of coin ids in a single call."""
    url = "https://api.coingecko.com/api/v3/simple/price"
    params = {"ids": ",".join(coin_ids), "vs_currencies": "inr"}
    response = requests.get(url, params=params, headers=HEADERS, timeout=10)
    response.raise_for_status()
    data = response.json()
    return {cid: data.get(cid, {}).get("inr") for cid in coin_ids}


if __name__ == "__main__":
    print("Fetching live prices...")
    df = fetch_live_prices()
    print(df[["id", "name", "price_usd", "change_24h_pct"]])
    save_to_history(df)