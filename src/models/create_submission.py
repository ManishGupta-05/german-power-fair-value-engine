import pandas as pd

def create_submission():

    # Load forecast (hour-based)
    forecast = pd.read_csv("outputs/tomorrow_forecast.csv")

    # Load model dataset to infer last timestamp
    dataset = pd.read_csv("data/processed/model_dataset.csv")
    dataset["timestamp"] = pd.to_datetime(dataset["timestamp"], utc=True)
    dataset["timestamp"] = dataset["timestamp"].dt.tz_convert("Europe/Berlin")

    last_timestamp = dataset["timestamp"].max()

    # Tomorrow start
    tomorrow_start = last_timestamp + pd.Timedelta(hours=1)

    # Generate 24 hourly timestamps
    forecast_timestamps = pd.date_range(
        start=tomorrow_start,
        periods=24,
        freq="1h"
    )

    submission = pd.DataFrame()
    submission["id"] = forecast_timestamps
    submission["y_pred"] = forecast["forecast_price"]

    submission.to_csv("outputs/submission.csv", index=False)

    print("submission.csv created successfully!")
    print(submission.head())


if __name__ == "__main__":
    create_submission()