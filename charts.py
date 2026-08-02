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
})

CHARTS_DIR = "charts"


def market_cap_3d_chart(df):
    """A real 3D bar chart comparing market cap across coins."""
    os.makedirs(CHARTS_DIR, exist_ok=True)
    df_sorted = df.sort_values("market_cap", ascending=False)

    fig = plt.figure(figsize=(8, 6))
    ax = fig.add_subplot(111, projection="3d")

    x_positions = range(len(df_sorted))
    heights = df_sorted["market_cap"].values
    colors = plt.cm.viridis([i / len(df_sorted) for i in range(len(df_sorted))])

    ax.bar3d(x_positions, [0] * len(df_sorted), [0] * len(df_sorted),
              dx=0.6, dy=0.6, dz=heights, color=colors, shade=True)

    ax.set_xticks(list(x_positions))
    ax.set_xticklabels(df_sorted["symbol"].str.upper(), rotation=45, ha="right")
    ax.set_zlabel("Market Cap (USD)")
    ax.set_title("Market Cap Comparison (3D)")
    ax.view_init(elev=20, azim=-60)

    plt.subplots_adjust(left=0.05, right=0.95, top=0.95, bottom=0.15)
    plt.savefig(f"{CHARTS_DIR}/market_cap.png", dpi=120)
    plt.close()


def change_24h_chart(df):
    """Horizontal bar chart showing 24h price change, colored red/green."""
    df_sorted = df.sort_values("change_24h_pct")
    colors = ["#e74c3c" if x < 0 else "#2ecc71" for x in df_sorted["change_24h_pct"]]

    plt.figure(figsize=(8, 5))
    plt.barh(df_sorted["name"], df_sorted["change_24h_pct"], color=colors)
    plt.title("24h Price Change (%)")
    plt.xlabel("% Change")
    plt.axvline(0, color="#888", linewidth=0.8)
    plt.tight_layout()
    plt.savefig(f"{CHARTS_DIR}/change_24h.png", dpi=120)
    plt.close()


def price_trend_chart(history_df, coin_id="bitcoin"):
    """Line chart of one coin's price over time, built from the saved history."""
    coin_df = history_df[history_df["id"] == coin_id].copy()
    if coin_df.empty:
        return

    coin_df["timestamp"] = pd.to_datetime(coin_df["timestamp"])

    plt.figure(figsize=(8, 4))
    sns.lineplot(data=coin_df, x="timestamp", y="price_usd", marker="o", color="#4facfe")
    plt.title(f"{coin_id.capitalize()} Price Trend")
    plt.xlabel("Time")
    plt.ylabel("Price (USD)")
    plt.xticks(rotation=30)
    plt.tight_layout()
    plt.savefig(f"{CHARTS_DIR}/trend_{coin_id}.png", dpi=120)
    plt.close()


def generate_all_charts(latest_df, history_df):
    market_cap_3d_chart(latest_df)
    change_24h_chart(latest_df)
    price_trend_chart(history_df, "bitcoin")
    print("Charts saved to the 'charts/' folder")
