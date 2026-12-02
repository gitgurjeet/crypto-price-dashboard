"""
charts.py
---------
Builds chart images from the price data using matplotlib and seaborn.
Charts are saved as PNG files and later embedded in the HTML dashboard.
"""

import matplotlib
matplotlib.use("Agg")  
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d import Axes3D
import seaborn as sns
import pandas as pd
import os
import json
from predict import predict_price

#DARK THEME
plt.rcParams.update({
    "figure.facecolor": "#0f1117",
    "axes.facecolor": "#0f1117",
    "axes.edgecolor": "#444",
    "axes.labelcolor": "#e6e6e6",
    "text.color": "#e6e6e6",
    "xtick.color": "#aaa",
    "ytick.color": "#aaa",
    "grid.color": "#2a2d3a",
    "axes.titleweight": "bold",
})

CHARTS_DIR = "charts"


def write_chart_json(filename, payload):
    os.makedirs(CHARTS_DIR, exist_ok=True)
    path = os.path.join(CHARTS_DIR, filename)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(payload, f)


def market_cap_3d_chart(df):
    """A real 3D bar chart comparing market cap across coins."""
    os.makedirs(CHARTS_DIR, exist_ok=True)
    df_sorted = df.sort_values("market_cap", ascending=False)

    fig = plt.figure(figsize=(9, 6), facecolor="#0f1117")
    ax = fig.add_subplot(111, projection="3d")

    x_positions = range(len(df_sorted))
    heights = df_sorted["market_cap"].values
    colors = plt.cm.turbo([i / max(len(df_sorted) - 1, 1) for i in range(len(df_sorted))])

    ax.bar3d(x_positions, [0] * len(df_sorted), [0] * len(df_sorted),
              dx=0.62, dy=0.62, dz=heights, color=colors, shade=True, alpha=0.92)

    ax.set_xticks(list(x_positions))
    ax.set_xticklabels(df_sorted["symbol"].str.upper(), rotation=45, ha="right")
    ax.set_zlabel("Market Cap (USD)")
    ax.set_title("Market Cap Comparison (3D)")
    ax.view_init(elev=24, azim=-54)
    ax.grid(True, alpha=0.22)
    ax.xaxis.pane.set_facecolor((0.05, 0.06, 0.09, 1))
    ax.yaxis.pane.set_facecolor((0.05, 0.06, 0.09, 1))
    ax.zaxis.pane.set_facecolor((0.05, 0.06, 0.09, 1))

    plt.subplots_adjust(left=0.05, right=0.95, top=0.95, bottom=0.15)
    plt.savefig(f"{CHARTS_DIR}/market_cap.png", dpi=140, facecolor=fig.get_facecolor())
    plt.close()


def change_24h_chart(df):
    """Horizontal bar chart showing 24h price change, colored red/green."""
    df_sorted = df.sort_values("change_24h_pct")
    colors = ["#e74c3c" if x < 0 else "#2ecc71" for x in df_sorted["change_24h_pct"]]

    fig, ax = plt.subplots(figsize=(9, 5), facecolor="#0f1117")
    bars = ax.barh(df_sorted["name"], df_sorted["change_24h_pct"], color=colors, alpha=0.94)
    for bar, color in zip(bars, colors):
        ax.barh(bar.get_y() + bar.get_height() / 2, bar.get_width(), height=bar.get_height() * 0.42,
                color=color, alpha=0.35)
    plt.title("24h Price Change (%)")
    plt.xlabel("% Change")
    plt.axvline(0, color="#d7dde8", linewidth=1.1, alpha=0.75)
    ax.grid(axis="x", alpha=0.22)
    ax.spines[["top", "right", "left"]].set_visible(False)
    plt.tight_layout()
    plt.savefig(f"{CHARTS_DIR}/change_24h.png", dpi=140, facecolor=fig.get_facecolor())
    plt.close()


def price_trend_chart(history_df, coin_id="bitcoin"):
    """Line chart of one coin's price over time, built from the saved history."""
    coin_df = history_df[history_df["id"] == coin_id].copy()
    if coin_df.empty:
        return

    coin_df["timestamp"] = pd.to_datetime(coin_df["timestamp"])
    coin_df = coin_df.sort_values("timestamp").tail(90)

    fig, ax = plt.subplots(figsize=(9, 4.4), facecolor="#0f1117")
    ax.plot(coin_df["timestamp"], coin_df["price_usd"], color="#183a59", linewidth=8, alpha=0.28)
    sns.lineplot(data=coin_df, x="timestamp", y="price_usd", marker="o", color="#4facfe",
                 linewidth=2.4, ax=ax)
    ax.fill_between(coin_df["timestamp"], coin_df["price_usd"], coin_df["price_usd"].min(),
                    color="#4facfe", alpha=0.10)
    plt.title(f"{coin_id.capitalize()} Price Trend")
    plt.xlabel("Time")
    plt.ylabel("Price (USD)")
    plt.xticks(rotation=30)
    ax.grid(alpha=0.2)
    ax.spines[["top", "right"]].set_visible(False)
    plt.tight_layout()
    plt.savefig(f"{CHARTS_DIR}/trend_{coin_id}.png", dpi=140, facecolor=fig.get_facecolor())
    plt.close()
    write_chart_json(f"trend_{coin_id}.json", {
        "labels": coin_df["timestamp"].dt.strftime("%d %b").tolist(),
        "prices": coin_df["price_usd"].astype(float).round(6).tolist(),
    })


def prediction_chart(history_df, forecast_df, coin_id="bitcoin"):
    """Plots historical prices + Prophet's forecasted prices with confidence band."""
    fig, ax = plt.subplots(figsize=(9, 4.4), facecolor="#0f1117")

    # Historical line (blue, solid)
    ax.plot(history_df["timestamp"], history_df["price_usd"],
              color="#183a59", linewidth=8, alpha=0.22)
    ax.plot(history_df["timestamp"], history_df["price_usd"],
              color="#4facfe", label="Historical", linewidth=2.3)

    # Forecast line (orange, dashed) — only future dates
    future_only = forecast_df[forecast_df["ds"] > history_df["timestamp"].max()]
    ax.plot(future_only["ds"], future_only["yhat"],
              color="#f39c12", linestyle="--", label="Forecast", linewidth=2.4)

    # Confidence band (shaded area)
    ax.fill_between(future_only["ds"], future_only["yhat_lower"], future_only["yhat_upper"],
                       color="#f39c12", alpha=0.15)

    plt.title(f"{coin_id.capitalize()} 7-Day Forecast")
    plt.xlabel("Time")
    plt.ylabel("Price (USD)")
    plt.xticks(rotation=30)
    plt.legend()
    ax.grid(alpha=0.2)
    ax.spines[["top", "right"]].set_visible(False)
    plt.tight_layout()
    plt.savefig(f"{CHARTS_DIR}/forecast_{coin_id}.png", dpi=140, facecolor=fig.get_facecolor())
    plt.close()
    write_chart_json(f"forecast_{coin_id}.json", {
        "labels": future_only["ds"].dt.strftime("%d %b").tolist(),
        "forecast": future_only["yhat"].astype(float).round(6).tolist(),
        "lower": future_only["yhat_lower"].astype(float).round(6).tolist(),
        "upper": future_only["yhat_upper"].astype(float).round(6).tolist(),
    })
    

def generate_all_charts(latest_df, history_df):
    market_cap_3d_chart(latest_df)
    change_24h_chart(latest_df)
    price_trend_chart(history_df, "bitcoin")
    print("Charts saved to the 'charts/' folder")




def calculate_risk_score(history_df):
    """Calculate volatility-based risk score from daily returns."""
    if len(history_df) < 5:
        return {"level": "Unknown", "volatility": 0}

    prices = history_df.sort_values("timestamp")["price_usd"]
    daily_returns = prices.pct_change().dropna()
    volatility = daily_returns.std() * 100

    if volatility < 3:
        level = "Low"
    elif volatility < 6:
        level = "Medium"
    else:
        level = "High"

    return {"level": level, "volatility": round(volatility, 2)}



def calculate_dca(history_df, weekly_amount=1000):
    """Simulate weekly DCA investing over the available history."""
    df = history_df.sort_values("timestamp").reset_index(drop=True)
    if len(df) < 14:
        return None

    investment_days = df.iloc[::7]
    weekly_prices = investment_days["price_usd"].round(6).tolist()

    total_invested = weekly_amount * len(investment_days)
    total_coins = sum(weekly_amount / price for price in weekly_prices)

    current_price = df.iloc[-1]["price_usd"]
    current_value = total_coins * current_price
    profit = current_value - total_invested
    profit_pct = (profit / total_invested) * 100 if total_invested > 0 else 0

    return {
        "weeks": len(investment_days),
        "invested": round(total_invested, 2),
        "coins_bought": round(total_coins, 6),
        "current_value": round(current_value, 2),
        "profit": round(profit, 2),
        "profit_pct": round(profit_pct, 2),
        "weekly_prices": weekly_prices,      # <-- NAYA
        "current_price": round(current_price, 6),   # <-- NAYA
    }




def backtest_forecast(history_df, test_days=7):
    """Train on all but the last `test_days`, predict them, compare to actual."""
    df = history_df.sort_values("timestamp").reset_index(drop=True)
    if len(df) < test_days + 20:
        return None

    train_df = df.iloc[:-test_days]
    actual_df = df.iloc[-test_days:]

    forecast = predict_price(train_df, periods=test_days)
    predicted = forecast.tail(test_days)["yhat"].values
    actual = actual_df["price_usd"].values

    errors = abs((predicted - actual) / actual) * 100
    mae_pct = errors.mean()

    return {
        "predicted": [round(p, 4) for p in predicted],
        "actual": [round(a, 4) for a in actual],
        "dates": actual_df["timestamp"].dt.strftime("%d %b").tolist(),
        "mae_pct": round(mae_pct, 2),
    }
    