from fetch_data import fetch_coin_history
from predict import predict_price
from charts import prediction_chart

# Step 1: history fetch karo
history = fetch_coin_history("bitcoin", days=90)
print("History fetched:", history.shape)
print(history.head())

# Step 2: prediction chalao
forecast = predict_price(history, periods=7)
print("\nForecast:")
print(forecast.tail(10))

# Step 3: chart banao
prediction_chart(history, forecast, "bitcoin")
print("Chart saved!")
