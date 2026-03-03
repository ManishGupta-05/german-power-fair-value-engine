import pandas as pd
import os


def forecast_tomorrow(model):

    df = pd.read_csv("data/processed/model_features.csv")
    df["timestamp"] = pd.to_datetime(df["timestamp"])
    df = df.sort_values("timestamp").reset_index(drop=True)

    features = ["residual_load_MW", "hour", "day_of_week", "price_lag_24h"]

    # --- NEXT DAY FORECAST (24h proxy using last observed fundamentals) ---
    tomorrow_block = df.tail(24).copy()

    # Shift timestamps forward by 1 day (cosmetic alignment)
    tomorrow_block["timestamp"] = tomorrow_block["timestamp"] + pd.Timedelta(days=1)

    forecast_prices = model.predict(tomorrow_block[features])

    tomorrow_block["forecast_price"] = forecast_prices

    forecast_df = tomorrow_block[["timestamp", "forecast_price"]]

    os.makedirs("outputs", exist_ok=True)
    forecast_df.to_csv("outputs/tomorrow_forecast.csv", index=False)

    daily_avg = forecast_df["forecast_price"].mean()

    # Stationary proxy assumption
    # Weekly/monthly averages derived from next-day fair value under
    # stationary fundamental assumption (no forward curve data used).
    weekly_avg = daily_avg
    monthly_avg = daily_avg

    print(f"Next-day fair value average: {daily_avg:.2f}")
    print(f"Implied week/month proxy average: {weekly_avg:.2f}")

    return daily_avg


if __name__ == "__main__":
    print("This module is designed to be called from run_pipeline.py")