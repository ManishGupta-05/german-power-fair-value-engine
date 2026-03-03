import pandas as pd
import numpy as np
from sklearn.metrics import mean_absolute_error, mean_squared_error
import os


def run_baseline():

    df = pd.read_csv("data/processed/model_dataset.csv")

    df["timestamp"] = pd.to_datetime(df["timestamp"])

    # Sort properly
    df = df.sort_values("timestamp").reset_index(drop=True)

    # Create lag 24h feature
    df["price_lag_24h"] = df["price_EUR_MWh"].shift(24)

    # Drop first 24 hours (no lag available)
    df_model = df.dropna()

    y_true = df_model["price_EUR_MWh"]
    y_pred = df_model["price_lag_24h"]

    mae = mean_absolute_error(y_true, y_pred)
    rmse = np.sqrt(mean_squared_error(y_true, y_pred))

    print("Baseline Results (Lag 24h):")
    print(f"MAE:  {mae:.2f}")
    print(f"RMSE: {rmse:.2f}")

    return df_model


if __name__ == "__main__":
    run_baseline()