import pandas as pd
import os

def merge_data():

    load = pd.read_csv("data/processed/load.csv")
    price = pd.read_csv("data/processed/price.csv")

    load["timestamp"] = pd.to_datetime(load["timestamp"])
    price["timestamp"] = pd.to_datetime(price["timestamp"])

    df = pd.merge(load, price, on="timestamp", how="inner")

    # Create residual load feature
    # Residual load = demand not met by wind/solar.
    df["residual_load_MW"] = (
        df["load_MW"]
        - df["wind_MW"].fillna(0)
        - df["solar_MW"].fillna(0)
    )

    os.makedirs("data/processed", exist_ok=True)
    df.to_csv("data/processed/model_dataset.csv", index=False)

    print("Merged dataset saved.")
    print(f"Final rows: {len(df)}")
    print(df.head())

if __name__ == "__main__":
    merge_data()