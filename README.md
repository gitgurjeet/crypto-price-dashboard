# Live Crypto Price Comparator

A real-time cryptocurrency dashboard that fetches live prices from the CoinGecko API,
processes them with Pandas, builds charts with Matplotlib/Seaborn (including a real
3D bar chart), and renders everything into a dark, animated HTML dashboard.

## Setup

1. Open this folder in VS Code
2. Install the required libraries:
   ```
   pip install -r requirements.txt
   ```
3. Run the pipeline:
   ```
   python main.py
   ```
4. Open `dashboard.html` in your browser

## How it works

- `fetch_data.py` — fetches live prices for 10 coins from CoinGecko (free, no API key needed)
- `charts.py` — builds three charts: a 3D market cap comparison, a 24h % change chart, and a price trend line
- `generate_dashboard.py` — turns the price data and charts into an animated HTML page
- `main.py` — runs all of the above in order
- `data/price_history.csv` — every run appends new data here, which is what powers the trend chart

## Making it update automatically

Right now, the dashboard only updates when you run `python main.py` manually.
To make it truly live, you can schedule the script to run automatically every
10-15 minutes using Windows Task Scheduler (or `cron` on Mac/Linux). Each run
adds to the price history, so the trend chart becomes more meaningful over time.

## Changing the tracked coins

Edit the `COINS` list in `fetch_data.py` — use CoinGecko's ID format
(e.g. "bitcoin", "ethereum", "shiba-inu").

## Posting on LinkedIn

- Take a screenshot of the dashboard (the animated cards look great in a short screen recording too)
- Push the project to GitHub and link the repo
- A caption like "Built a real-time crypto dashboard using Python, Pandas, Matplotlib & Seaborn" works well
