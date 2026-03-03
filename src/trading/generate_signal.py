import pandas as pd

def generate_signal():

    forecast = pd.read_csv("outputs/tomorrow_forecast.csv")

    # Defensive check
    if "forecast_price" not in forecast.columns:
        raise ValueError("tomorrow_forecast.csv must contain 'forecast_price' column")

    fair_value = forecast["forecast_price"].mean()

    df = pd.read_csv("data/processed/model_dataset.csv")
    df = df.sort_values("timestamp")

    recent_market = df.tail(24)["price_EUR_MWh"].mean()

    difference = fair_value - recent_market

    print(f"\nFair value vs market: {fair_value:.2f} vs {recent_market:.2f} ({difference:.2f})")

    if difference > 0:
        print("Trading View: Bullish (market undervalued → consider long exposure)")
    else:
        print("Trading View: Bearish (market overvalued → consider short exposure)")

    return fair_value, recent_market, difference

if __name__ == "__main__":
    generate_signal()