"""
Builds the final HTML dashboard from the latest price data and chart images.
"""

from datetime import datetime

CARD_TEMPLATE = """
<div class="card {trend_class}" style="animation-delay: {delay}s">
    <div class="card-top">
        <span class="symbol">{symbol}</span>
        <span class="change">{change_sign}{change:.2f}%</span>
    </div>
    <h2>{name}</h2>
    <p class="price">${price:,.2f}</p>
    <p class="marketcap">Market Cap: ${market_cap:,.0f}</p>
</div>
"""

HTML_TEMPLATE = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta http-equiv="refresh" content="300">
<title>Crypto Price Dashboard</title>
<link rel="stylesheet" href="style.css">
</head>
<body>
    <header>
        <h1>Live Crypto Price Comparator</h1>
        <p class="updated">Last updated: {updated_time}</p>
    </header>

    <section class="cards-grid">
        {cards_html}
    </section>

    <section class="charts">
        <div class="chart-box">
            <h3>Market Cap Comparison (3D)</h3>
            <img src="charts/market_cap.png" alt="Market Cap Chart">
        </div>
        <div class="chart-box">
            <h3>24h % Change</h3>
            <img src="charts/change_24h.png" alt="24h Change Chart">
        </div>
        <div class="chart-box">
            <h3>Bitcoin Price Trend</h3>
            <img src="charts/trend_bitcoin.png" alt="Bitcoin Trend Chart">
        </div>
    </section>

    <footer>
        <p>Built with Python, Pandas, Matplotlib &amp; Seaborn | Data: CoinGecko API | BY: GURJEET SINGH KANG</p>
    </footer>
</body>
</html>
"""


def build_cards(df):
    """Turn each row of the DataFrame into an HTML card, each with a small
    staggered delay so they animate in one after another."""
    cards = ""
    for i, (_, row) in enumerate(df.iterrows()):
        trend_class = "up" if row["change_24h_pct"] >= 0 else "down"
        change_sign = "+" if row["change_24h_pct"] >= 0 else ""
        cards += CARD_TEMPLATE.format(
            symbol=row["symbol"].upper(),
            name=row["name"],
            price=row["price_usd"],
            market_cap=row["market_cap"],
            change=row["change_24h_pct"],
            change_sign=change_sign,
            trend_class=trend_class,
            delay=round(i * 0.08, 2)
        )
    return cards


def generate_dashboard(df, output_path="dashboard.html"):
    cards_html = build_cards(df)
    final_html = HTML_TEMPLATE.format(
        cards_html=cards_html,
        updated_time=datetime.now().strftime("%d %b %Y, %I:%M %p")
    )
    with open(output_path, "w", encoding="utf-8") as f:
        f.write(final_html)
    print(f"Dashboard generated -> {output_path}")


if __name__ == "__main__":
    import pandas as pd
    df = pd.read_csv("data/price_history.csv")
    latest = df.sort_values("timestamp").groupby("id").tail(1)
    generate_dashboard(latest)
