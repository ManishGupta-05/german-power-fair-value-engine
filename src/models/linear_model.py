from typing import Tuple
import pandas as pd
import numpy as np
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_absolute_error, mean_squared_error


def walk_forward_validation(df, features, target_col="price_EUR_MWh"):
    """
    Rolling 24h walk-forward validation.
    Expanding training window, 1-day test blocks.
    """

    window_size = int(len(df) * 0.6)
    step_size = 24  # one-day increments

    maes = []

    for start in range(0, len(df) - window_size - 24, step_size):

        train = df.iloc[start:start + window_size]
        test = df.iloc[start + window_size:start + window_size + 24]

        model = LinearRegression()
        model.fit(train[features], train[target_col])

        preds = model.predict(test[features])
        mae = mean_absolute_error(test[target_col], preds)
        maes.append(mae)

    avg_mae = np.mean(maes)

    print(f"Walk-forward MAE (rolling 24h blocks): {avg_mae:.2f}")

    return avg_mae


def run_linear_model() -> Tuple[LinearRegression, pd.DataFrame, np.ndarray]:

    df = pd.read_csv("data/processed/model_features.csv")
    df["timestamp"] = pd.to_datetime(df["timestamp"])
    df = df.sort_values("timestamp").reset_index(drop=True)

    # ------------------------------
    # BLOCKED TIME-SERIES SPLIT
    # ------------------------------
    split_index = int(len(df) * 0.8)

    train = df.iloc[:split_index]
    test = df.iloc[split_index:]

    features = [
        "residual_load_MW",
        "hour",
        "day_of_week",
        "price_lag_24h"
    ]

    X_train = train[features]
    y_train = train["price_EUR_MWh"]

    X_test = test[features]
    y_test = test["price_EUR_MWh"]

    # ------------------------------
    # Train structural regression
    # ------------------------------
    model = LinearRegression()
    model.fit(X_train, y_train)

    predictions = model.predict(X_test)

    # ------------------------------
    # Standard metrics
    # ------------------------------
    mae = mean_absolute_error(y_test, predictions)
    rmse = np.sqrt(mean_squared_error(y_test, predictions))

    # ------------------------------
    # Tail metric (Top 10% prices)
    # ------------------------------
    tail_threshold = y_test.quantile(0.90)
    tail_mask = y_test >= tail_threshold

    tail_mae = mean_absolute_error(
        y_test[tail_mask],
        predictions[tail_mask]
    )

    print("\nLinear Regression Results:")
    print(f"Blocked MAE:  {mae:.2f}")
    print(f"Blocked RMSE: {rmse:.2f}")
    print(f"Tail MAE (Top 10% prices): {tail_mae:.2f}")

    # Walk-forward validation simulates daily re-training and testing.
    # This ensures performance stability across changing market regimes.
    # ------------------------------
    # Walk-forward validation
    # ------------------------------
    walk_forward_validation(df, features)

    return model, test, predictions


if __name__ == "__main__":
    run_linear_model()