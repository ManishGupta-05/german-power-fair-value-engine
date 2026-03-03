import pandas as pd
import os

def create_features():

    df = pd.read_csv("data/processed/model_dataset.csv")
    df["timestamp"] = pd.to_datetime(df["timestamp"])

    df = df.sort_values("timestamp").reset_index(drop=True)

    # Time features
    df["hour"] = df["timestamp"].dt.hour
    df["day_of_week"] = df["timestamp"].dt.dayofweek

    # Lag feature
    df["price_lag_24h"] = df["price_EUR_MWh"].shift(24)

    # Drop initial NA from lag
    df = df.dropna()

    os.makedirs("data/processed", exist_ok=True)
    df.to_csv("data/processed/model_features.csv", index=False)

    print("Feature dataset saved.")
    print(df.head())

if __name__ == "__main__":
    create_features()