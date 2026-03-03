import pandas as pd
import os
import requests

OPSD_URL = (
    "https://data.open-power-system-data.org/time_series/latest/"
    "time_series_60min_singleindex.csv"
)

RAW_PATH = "data/raw/price/opsd_prices.csv"
PROCESSED_PATH = "data/processed/price.csv"


def download_opsd_data():
    os.makedirs("data/raw/price", exist_ok=True)

    if not os.path.exists(RAW_PATH):
        print("Downloading OPSD time series dataset...")
        response = requests.get(OPSD_URL)
        response.raise_for_status()

        with open(RAW_PATH, "wb") as f:
            f.write(response.content)

        print("OPSD dataset downloaded successfully.")
    else:
        print("OPSD dataset already exists. Skipping download.")


def prepare_price():

    download_opsd_data()

    df = pd.read_csv(RAW_PATH)

    # Keep correct DE-LU columns
    df = df[
        [
            "cet_cest_timestamp",
            "DE_LU_price_day_ahead",
            "DE_LU_wind_generation_actual",
            "DE_LU_solar_generation_actual",
        ]
    ]

    df = df.rename(columns={
        "cet_cest_timestamp": "timestamp",
        "DE_LU_price_day_ahead": "price_EUR_MWh",
        "DE_LU_wind_generation_actual": "wind_MW",
        "DE_LU_solar_generation_actual": "solar_MW",
    })

    # Parse timestamp (CET/CEST aware)
    df["timestamp"] = pd.to_datetime(
        df["timestamp"],
        format="ISO8601",
        utc=True
    ).dt.tz_convert("Europe/Berlin")

    # Drop rows with missing price
    df = df.dropna(subset=["price_EUR_MWh"])

    # Keep modelling window
    start_cut = pd.Timestamp("2020-01-01 00:00:00", tz="Europe/Berlin")
    end_cut = pd.Timestamp("2020-03-10 00:00:00", tz="Europe/Berlin")

    df = df[(df["timestamp"] >= start_cut) & (df["timestamp"] < end_cut)]

    os.makedirs("data/processed", exist_ok=True)
    df.to_csv(PROCESSED_PATH, index=False)

    print("Price + wind + solar prepared from OPSD.")
    print("Columns:", df.columns.tolist())
    print(f"Rows saved: {len(df)}")


if __name__ == "__main__":
    prepare_price()