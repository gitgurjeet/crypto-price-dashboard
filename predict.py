
"""
predict.py
----------
Uses Prophet to forecast future prices based on historical data.
"""

from prophet import Prophet
import pandas as pd


def predict_price(history_df, periods=7):
    """
    Takes a dataframe with 'timestamp' and 'price_usd' columns,
    returns a forecast dataframe for the next `periods` days.
    """
    df = history_df[["timestamp", "price_usd"]].copy()
    df.columns = ["ds", "y"]  # Prophet needs these exact column names

    model = Prophet(daily_seasonality=False)
    model.fit(df)
    
    future = model.make_future_dataframe(periods=periods)
    forecast = model.predict(future)

    return forecast[["ds", "yhat", "yhat_lower", "yhat_upper"]]