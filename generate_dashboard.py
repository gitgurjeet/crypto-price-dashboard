"""
Builds the final HTML dashboard from the latest price data and chart images.
"""

import os
import math
import json
from datetime import datetime

CARD_TEMPLATE = """
<a href="pages/{coin_id}.html" class="card-link">
<div class="card {trend_class}" data-rank="{rank}" data-change="{raw_change}"
     data-name="{name_lower}" data-symbol="{symbol_lower}"
     data-price-usd="{price}" data-price-inr="{price_inr}"
     style="animation-delay: {delay}s">
    <div class="card-top">
        <span class="symbol">#{rank} {symbol}</span>
        <span class="change">{change_text}</span>
    </div>
    <h2>{name}</h2>
    <p class="price price-display">${price:,.2f}</p>
    <p class="marketcap">Market Cap: ${market_cap:,.0f}</p>
    <span class="pulse-line" aria-hidden="true"></span>
</div>
</a>
"""

GAINER_LOSER_CARD = """
<div class="mini-card {trend_class}">
    <span class="symbol">{symbol}</span>
    <h3>{name}</h3>
    <p class="change">{change_sign}{change:.2f}%</p>
</div>
"""

NEWS_ITEM_TEMPLATE = """
<a href="{link}" target="_blank" class="news-item news-{sentiment_lower}">
    <span class="news-tag">{sentiment}</span>
    <p>{title}</p>
</a>
"""


def build_news_html(market_news):
    if not market_news["headlines"]:
        return "<p style='color:#888;'>News unavailable right now.</p>"
    html = ""
    for h in market_news["headlines"]:
        html += NEWS_ITEM_TEMPLATE.format(
            link=h["link"],
            title=h["title"],
            sentiment=h["sentiment"],
            sentiment_lower=h["sentiment"].lower()
        )
    return html

HTML_TEMPLATE = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta http-equiv="refresh" content="300">
<title>Crypto Price Dashboard</title>
<link rel="stylesheet" href="style.css">
<script src="https://cdn.jsdelivr.net/npm/chart.js"></script>
</head>
<body class="dashboard-page">
    <section class="login-panel" id="loginPanel">
        <div class="login-card">
            <span class="eyebrow">Student access</span>
            <h2>CryptoPulse Login</h2>
            <p>Use the project demo account to unlock the forecasting workspace.</p>
            <form id="loginForm">
                <label>Username<input type="text" id="username" autocomplete="username" required></label>
                <label>Password<input type="password" id="password" autocomplete="current-password" required></label>
                <button type="submit">Login</button>
                <p class="login-hint">Username: <strong>gurjeet</strong> | Password: <strong>crypto123</strong></p>
                <p class="form-message" id="loginMessage"></p>
            </form>
        </div>
    </section>

    <main id="appShell" class="app-shell is-locked">
    <header>
        <h1>Live Crypto Price Comparator</h1>
        <p class="updated">Last updated: {updated_time}</p>
        <button class="ghost-button" id="logoutButton" type="button">Logout</button>
    </header>

    <section class="workspace-grid">
        <div class="workspace-card">
            <span class="eyebrow">Personal workspace</span>
            <h2>My Crypto Portfolio</h2>
            <form class="portfolio-form" id="portfolioForm">
                <select id="portfolioCoin" required>{portfolio_options}</select>
                <input type="number" id="portfolioAmount" min="0" step="0.0001" placeholder="Holdings" required>
                <button type="submit">Add Coin</button>
            </form>
            <div class="portfolio-summary">
                <span>Total Value</span>
                <strong id="portfolioValue">$0.00</strong>
            </div>
            <div class="portfolio-list" id="portfolioList"></div>
        </div>
        <div class="workspace-card">
            <span class="eyebrow">Email alert</span>
            <h2>Forecast Notification</h2>
            <p class="workspace-copy">Enter your email and choose a coin. The dashboard prepares a mail alert draft with the latest 7-day forecast watch note.</p>
            <form class="notify-form" id="notifyForm">
                <input type="email" id="notifyEmail" placeholder="your@email.com" required>
                <select id="notifyCoin" required>{portfolio_options}</select>
                <button type="submit">Create Mail Alert</button>
            </form>
            <p class="form-message" id="notifyMessage"></p>
        </div>
    </section>

    <section class="controls-bar">
        <input type="text" id="coinSearch" placeholder="Search coin by name or symbol..." class="search-input">
        <button id="currencyToggle" class="toggle-button" data-currency="usd">Show in &#8377; INR</button>
    </section>

    <section class="fear-greed">
        <div class="fg-card">
            <h3>Fear &amp; Greed Index</h3>
            <p class="fg-value">{fg_value}</p>
            <p class="fg-label">{fg_label}</p>
        </div>
    </section>
    <section class="news-section">
        <div class="calc-card">
            <h3>📰 Crypto News &amp; Sentiment</h3>
            <p class="dca-copy">Overall market sentiment from recent headlines: <strong class="sentiment-{news_overall_lower}">{news_overall}</strong></p>
            <div class="news-list">{news_html}</div>
        </div>
    </section>

    <section class="cards-grid">
        {cards_html}
    </section>

        <section class="gainers-losers">
        <div class="gl-block">
            <h3>🚀 Top Gainers</h3>
            <div class="gl-row">{gainers_html}</div>
        </div>
        <div class="gl-block">
            <h3>📉 Top Losers</h3>
            <div class="gl-row">{losers_html}</div>
        </div>
    </section>

        <section class="leaderboard-section">
        <div class="lb-block">
            <h3>📅 7-Day Leaderboard</h3>
            {leaderboard_7d}
        </div>
        <div class="lb-block">
            <h3>🗓️ 30-Day Leaderboard</h3>
            {leaderboard_30d}
        </div>
    </section>

    <section class="charts">
        <div class="chart-box">
            <h3>Market Cap Comparison (3D)</h3>
            <div class="chart-frame dynamic-chart"><canvas id="marketCapChart"></canvas></div>
        </div>
        <div class="chart-box">
            <h3>24h % Change</h3>
            <div class="chart-frame dynamic-chart"><canvas id="changeChart"></canvas></div>
        </div>
    </section>

    <footer>
        <p>Built with Python, Pandas, Matplotlib &amp; Seaborn | Data: CoinGecko API | BY: GURJEET SINGH KANG</p>
    </footer>
    </main>
    <script>window.dashboardCoins = {dashboard_json};</script>
    <script src="app.js"></script>
</body>
</html>
"""

COIN_PAGE_TEMPLATE = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<title>{name} ({symbol}) - Crypto Dashboard</title>
<link rel="stylesheet" href="../style.css">
<script src="https://cdn.jsdelivr.net/npm/chart.js"></script>
</head>
<body class="coin-page">
    <header>
        <h1>{name} <span style="color:#888;font-size:0.5em;">({symbol})</span></h1>
        <p class="updated">Last updated: {updated_time}</p>
    </header>

    <section class="cards-grid">
        <div class="card {trend_class}" data-rank="1" data-change="{raw_change}">
            <div class="card-top">
                <span class="symbol">{symbol}</span>
                <span class="change">{change_text}</span>
            </div>
            <h2>{name}</h2>
            <p class="price">${price:,.2f}</p>
            <p class="marketcap">Market Cap: ${market_cap:,.0f}</p>
            <p class="marketcap">24h Volume: ${volume:,.0f}</p>
            <span class="pulse-line" aria-hidden="true"></span>
        </div>
        <div class="card risk-{risk_level_lower}">
            <h2>Risk Level</h2>
            <p class="price" style="font-size:1.2em;">{risk_level}</p>
            <p class="marketcap">Volatility (30d): {volatility}%</p>
        </div>
        <div class="card">
            <h2>Trend</h2>
            <p class="price" style="font-size:1.2em;">{trend_text}</p>
            <span class="pulse-line" aria-hidden="true"></span>
        </div>
            
    </section>

        <section class="calculator-section">
        <div class="calc-card">
            <h3>💰 Buy Calculator</h3>
            <div class="calc-row">
                <select id="calcCurrency">
                    <option value="usd">USD ($)</option>
                    <option value="inr">INR (₹)</option>
                </select>
                <input type="number" id="calcAmount" placeholder="Enter amount" min="0" step="any">
            </div>
            <p class="calc-result" id="calcResult">Enter an amount to see how much {symbol} you'd get.</p>
        </div>
    </section>

    <section class="dca-section">
        <div class="calc-card">
            <h3>📈 What if you invested weekly?</h3>
            <p class="dca-copy">Enter a weekly amount to simulate investing it into {name} every week over the last {dca_weeks} weeks:</p>
            <div class="calc-row">
                <select id="dcaCurrency">
                    <option value="usd">USD ($)</option>
                    <option value="inr">INR (₹)</option>
                </select>
                <input type="number" id="dcaAmount" placeholder="Weekly amount" min="0" step="any" value="1000">
            </div>
            <div class="dca-stats" id="dcaStats">
                <div><span>Total Invested</span><strong id="dcaInvested">${dca_invested:,.2f}</strong></div>
                <div><span>Current Value</span><strong id="dcaValue">${dca_value:,.2f}</strong></div>
                <div><span>Profit/Loss</span><strong id="dcaProfit" class="{dca_class}">{dca_profit_sign}${dca_profit:,.2f} ({dca_profit_pct:+.2f}%)</strong></div>
            </div>
        </div>
    </section>

    <section class="accuracy-section">
        <div class="calc-card">
            <h3>🎯 How accurate was our last forecast?</h3>
            <p class="dca-copy">We tested our model by predicting the last {acc_days} days using only earlier data, then compared it to what actually happened.</p>
            <div class="accuracy-stats">
                <div><span>Average Error</span><strong>{acc_mae}%</strong></div>
            </div>
            <div class="accuracy-table">{acc_rows}</div>
        </div>
    </section>

    <section class="charts">
        <div class="chart-box">
            <h3>{name} Price Trend</h3>
            <div class="chart-frame dynamic-chart"><canvas id="coinTrendChart"></canvas></div>
        </div>
        <div class="chart-box">
            <h3>{name} 7-Day Forecast</h3>
            <div class="chart-frame dynamic-chart"><canvas id="coinForecastChart"></canvas></div>
        </div>
    </section>

    <footer>
        <p><a href="../dashboard.html" style="color:#4facfe;">&larr; Back to Explore Coins</a></p>
        <p>Built with Python, Pandas, Matplotlib, Seaborn &amp; Prophet | Data: CoinGecko API | BY: GURJEET SINGH KANG</p>
    </footer>
    <script>window.coinSnapshot = {coin_json};</script>
    <script src="../app.js"></script>
</body>
</html>
"""

STABLECOIN_PAGE_TEMPLATE = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<title>{name} ({symbol}) - Crypto Dashboard</title>
<link rel="stylesheet" href="../style.css">
<script src="https://cdn.jsdelivr.net/npm/chart.js"></script>
</head>
<body class="coin-page">
    <header>
        <h1>{name} <span style="color:#888;font-size:0.5em;">({symbol})</span></h1>
        <p class="updated">Last updated: {updated_time}</p>
    </header>

    <section class="cards-grid">
        <div class="card {trend_class}" data-rank="1" data-change="{raw_change}">
            <div class="card-top">
                <span class="symbol">{symbol}</span>
                <span class="change">{change_text}</span>
            </div>
            <h2>{name}</h2>
            <p class="price">${price:,.2f}</p>
            <p class="marketcap">Market Cap: ${market_cap:,.0f}</p>
            <p class="marketcap">24h Volume: ${volume:,.0f}</p>
            <span class="pulse-line" aria-hidden="true"></span>
        </div>
        <div class="card">
            <h2>Note</h2>
            <p class="price" style="font-size:1em;">Stablecoin — price is pegged, so trend and forecast charts are not shown.</p>
            <span class="pulse-line" aria-hidden="true"></span>
        </div>
    </section>

    <footer>
        <p><a href="../dashboard.html" style="color:#4facfe;">&larr; Back to Explore Coins</a></p>
        <p>Built with Python, Pandas, Matplotlib, Seaborn &amp; Prophet | Data: CoinGecko API | BY: GURJEET SINGH KANG</p>
    </footer>
    <script>window.coinSnapshot = {coin_json};</script>
    <script src="../app.js"></script>
</body>
</html>
"""


def is_valid_number(value):
    try:
        return not math.isnan(float(value))
    except (TypeError, ValueError):
        return False


def format_change(value):
    if not is_valid_number(value):
        return "NEW"
    sign = "+" if value >= 0 else ""
    return f"{sign}{value:.2f}%"


def clean_number(value):
    return float(value) if is_valid_number(value) else 0.0


def coin_payload(df):
    payload = []
    rows = df.iterrows() if hasattr(df, "iterrows") else [(None, df)]
    for _, row in rows:
        payload.append({
            "id": row["id"],
            "symbol": row["symbol"].upper(),
            "name": row["name"],
            "price": clean_number(row["price_usd"]),
            "marketCap": clean_number(row["market_cap"]),
            "volume": clean_number(row.get("volume_24h", 0)),
            "change": clean_number(row["change_24h_pct"]),
        })
    return payload


def portfolio_options(df):
    options = []
    for _, row in df.iterrows():
        label = f"{row['name']} ({row['symbol'].upper()})"
        options.append(f'<option value="{row["id"]}">{label}</option>')
    return "".join(options)


def build_cards(df):
    """Turn each row of the DataFrame into an HTML card, each with a small
    staggered delay so they animate in one after another."""
    cards = ""
    for i, (_, row) in enumerate(df.iterrows()):
        change = row["change_24h_pct"]
        trend_class = "up" if is_valid_number(change) and change >= 0 else "down"
        price_inr = row.get("price_inr")
        price_inr = price_inr if is_valid_number(price_inr) else 0
        cards += CARD_TEMPLATE.format(
            coin_id=row["id"],
            rank=i + 1,
            symbol=row["symbol"].upper(),
            name=row["name"],
            name_lower=row["name"].lower(),
            symbol_lower=row["symbol"].lower(),
            price=row["price_usd"],
            price_inr=price_inr,
            market_cap=row["market_cap"],
            change_text=format_change(change),
            raw_change=0 if not is_valid_number(change) else round(change, 2),
            trend_class=trend_class,
            delay=round(i * 0.05, 2)
        )
    return cards


def build_gainers_losers(df, top_n=3):
    """Build HTML for top gainers and top losers sections."""
    gainers = df.sort_values("change_24h_pct", ascending=False).head(top_n)
    losers = df.sort_values("change_24h_pct", ascending=True).head(top_n)

    gainers_html = ""
    for _, row in gainers.iterrows():
        gainers_html += GAINER_LOSER_CARD.format(
            symbol=row["symbol"].upper(),
            name=row["name"],
            change=row["change_24h_pct"],
            change_sign="+",
            trend_class="up"
        )

    losers_html = ""
    for _, row in losers.iterrows():
        losers_html += GAINER_LOSER_CARD.format(
            symbol=row["symbol"].upper(),
            name=row["name"],
            change=row["change_24h_pct"],
            change_sign="" if row["change_24h_pct"] < 0 else "+",
            trend_class="down"
        )

    return gainers_html, losers_html


def build_leaderboard(df, period_col, top_n=5):
    """Build a simple leaderboard table for a given period column (7d or 30d)."""
    valid = df[df[period_col].apply(is_valid_number)]
    top = valid.sort_values(period_col, ascending=False).head(top_n)
    rows = ""
    for _, row in top.iterrows():
        rows += f"""<div class="leaderboard-row">
            <span>{row['symbol'].upper()}</span>
            <span>{row['name']}</span>
            <span class="{'up' if row[period_col] >= 0 else 'down'}">{row[period_col]:+.2f}%</span>
        </div>"""
    return rows


def generate_dashboard(df, fear_greed=None, market_news=None, output_path="dashboard.html", top_n=None):
    """Build the Explore Coins dashboard. By default shows ALL coins passed in
    (top_n=None) — pass a number only if you want to cap how many show."""
    dashboard_df = df.sort_values("market_cap", ascending=False)
    if top_n:
        dashboard_df = dashboard_df.head(top_n)

    fg = fear_greed or {"value": 50, "label": "Neutral"}
    news = market_news or {"headlines": [], "overall": "Unknown"}

    cards_html = build_cards(dashboard_df)
    gainers_html, losers_html = build_gainers_losers(dashboard_df)
    options_html = portfolio_options(dashboard_df)
    leaderboard_7d = build_leaderboard(dashboard_df, "change_7d_pct")
    leaderboard_30d = build_leaderboard(dashboard_df, "change_30d_pct")
    news_html = build_news_html(news)

    final_html = HTML_TEMPLATE.format(
        cards_html=cards_html,
        gainers_html=gainers_html,
        losers_html=losers_html,
        portfolio_options=options_html,
        dashboard_json=json.dumps(coin_payload(dashboard_df)),
        fg_value=fg["value"],
        fg_label=fg["label"],
        leaderboard_7d=leaderboard_7d,
        leaderboard_30d=leaderboard_30d,
        news_html=news_html,
        news_overall=news["overall"],
        news_overall_lower=news["overall"].lower(),
        updated_time=datetime.now().strftime("%d %b %Y, %I:%M %p")
    )
    with open(output_path, "w", encoding="utf-8") as f:
        f.write(final_html)
    print(f"Dashboard generated -> {output_path}")


def generate_coin_page(row, risk_info=None, dca_info=None, accuracy_info=None, output_dir="pages"):
    """Generate a single coin's full detail page (trend + forecast charts)."""
    os.makedirs(output_dir, exist_ok=True)
    risk_info = risk_info or {"level": "Unknown", "volatility": 0}
    dca_info = dca_info or {"weeks": 0, "invested": 0, "current_value": 0, "profit": 0, "profit_pct": 0}
    accuracy_info = accuracy_info or {"predicted": [], "actual": [], "dates": [], "mae_pct": 0}

    change = row["change_24h_pct"]
    trend_class = "up" if is_valid_number(change) and change >= 0 else "down"
    trend_text = "Uptrend" if is_valid_number(change) and change >= 0 else "Downtrend"

    acc_rows = ""
    for date, pred, actual in zip(accuracy_info["dates"], accuracy_info["predicted"], accuracy_info["actual"]):
        acc_rows += f"""<div class="accuracy-row">
            <span>{date}</span>
            <span>Predicted: ${pred:,.2f}</span>
            <span>Actual: ${actual:,.2f}</span>
        </div>"""

    coin_data = coin_payload(row)[0]
    coin_data["weeklyPrices"] = dca_info.get("weekly_prices", [])
    coin_data["currentPrice"] = dca_info.get("current_price", row["price_usd"])

    page_html = COIN_PAGE_TEMPLATE.format(
        coin_id=row["id"],
        name=row["name"],
        symbol=row["symbol"].upper(),
        price=row["price_usd"],
        market_cap=row["market_cap"],
        volume=row["volume_24h"],
        change_text=format_change(change),
        raw_change=0 if not is_valid_number(change) else round(change, 2),
        trend_class=trend_class,
        trend_text=trend_text,
        risk_level=risk_info["level"],
        risk_level_lower=risk_info["level"].lower(),
        volatility=risk_info["volatility"],
        dca_weeks=dca_info["weeks"],
        dca_invested=dca_info["invested"],
        dca_value=dca_info["current_value"],
        dca_profit=abs(dca_info["profit"]),
        dca_profit_sign="+" if dca_info["profit"] >= 0 else "-",
        dca_profit_pct=dca_info["profit_pct"],
        dca_class="up" if dca_info["profit"] >= 0 else "down",
        acc_days=len(accuracy_info["dates"]),
        acc_mae=accuracy_info["mae_pct"],
        acc_rows=acc_rows,
        coin_json=json.dumps(coin_data),
        updated_time=datetime.now().strftime("%d %b %Y, %I:%M %p")
    )

    filepath = os.path.join(output_dir, f"{row['id']}.html")
    with open(filepath, "w", encoding="utf-8") as f:
        f.write(page_html)

def generate_stablecoin_page(row, output_dir="pages"):
    """Generate a simple detail page for a stablecoin (no forecast/trend charts)."""
    os.makedirs(output_dir, exist_ok=True)

    change = row["change_24h_pct"]
    trend_class = "up" if is_valid_number(change) and change >= 0 else "down"

    page_html = STABLECOIN_PAGE_TEMPLATE.format(
        name=row["name"],
        symbol=row["symbol"].upper(),
        price=row["price_usd"],
        market_cap=row["market_cap"],
        volume=row["volume_24h"],
        change_text=format_change(change),
        raw_change=0 if not is_valid_number(change) else round(change, 2),
        trend_class=trend_class,
        coin_json=json.dumps(coin_payload(row)[0]),
        updated_time=datetime.now().strftime("%d %b %Y, %I:%M %p")
    )

    filepath = os.path.join(output_dir, f"{row['id']}.html")
    with open(filepath, "w", encoding="utf-8") as f:
        f.write(page_html)

def generate_all_coin_pages(df, stablecoins, risk_scores=None, dca_results=None, accuracy_results=None):
    """Generate detail pages for every coin — full page for normal coins,
    simple page for stablecoins."""
    risk_scores = risk_scores or {}
    dca_results = dca_results or {}
    accuracy_results = accuracy_results or {}
    count = 0
    for _, row in df.iterrows():
        if row["id"] in stablecoins:
            generate_stablecoin_page(row)
        else:
            generate_coin_page(
                row,
                risk_scores.get(row["id"]),
                dca_results.get(row["id"]),
                accuracy_results.get(row["id"])
            )
        count += 1
    print(f"Generated {count} coin detail pages in 'pages/' folder")


LANDING_PAGE_TEMPLATE = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<title>CryptoPulse - Crypto Analytics Dashboard</title>
<link rel="stylesheet" href="style.css">
</head>
<body>
    <header class="hero">
        <h1>CryptoPulse</h1>
        <p class="tagline">Live crypto prices, trends &amp; AI-powered forecasts — all in one place.</p>
        <a href="dashboard.html" class="cta-button">Explore Coins</a>
    </header>

    <section class="landing-section">
        <h2>Crypto 101</h2>
        <p><strong>Cryptocurrency:</strong> A digital currency secured by cryptography, running on decentralized networks called blockchains.</p>
        <p><strong>Market Cap:</strong> Total value of a coin — price multiplied by circulating supply. Used to rank coins.</p>
        <p><strong>Volatility:</strong> How much a coin's price swings up and down over time. Crypto is known for high volatility.</p>
        <p><strong>Stablecoin:</strong> A cryptocurrency pegged to a stable asset (usually USD), designed to hold a steady $1 value.</p>
    </section>

    <section class="landing-section">
        <h2>How It Works</h2>
        <p>1. We fetch live prices for the top cryptocurrencies from the CoinGecko API.</p>
        <p>2. Historical price data is analyzed to visualize trends over the last 90 days.</p>
        <p>3. A statistical forecasting model (Prophet) predicts each coin's price for the next 7 days.</p>
        <p>4. Click any coin to see its full breakdown — stats, trend chart, and forecast.</p>
    </section>

    <section class="landing-section">
        <h2>About the Project</h2>
        <p>CryptoPulse is a crypto analytics dashboard built with Python, Pandas, Prophet, and Matplotlib. It combines real-time market data with time-series forecasting to help users compare coins and understand short-term price trends at a glance.</p>
    </section>

    <section class="landing-section disclaimer">
        <h2>Disclaimer</h2>
        <p>Price forecasts shown are generated using statistical modeling on historical data. They are estimates, not financial advice. Cryptocurrency markets are highly volatile and predictions may not reflect actual future prices.</p>
    </section>

    <footer>
        <p>Built with Python, Pandas, Matplotlib, Seaborn &amp; Prophet | Data: CoinGecko API | BY: GURJEET SINGH KANG</p>
    </footer>
</body>
</html>
"""


def generate_landing_page(output_path="index.html"):
    with open(output_path, "w", encoding="utf-8") as f:
        f.write(LANDING_PAGE_TEMPLATE)
    print(f"Landing page generated -> {output_path}")


if __name__ == "__main__":
    import pandas as pd
    df = pd.read_csv("data/price_history.csv")
    latest = df.sort_values("timestamp").groupby("id").tail(1)
    generate_dashboard(latest)