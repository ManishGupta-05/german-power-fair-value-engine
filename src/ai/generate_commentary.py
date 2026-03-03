import os
import json
import pandas as pd
from datetime import datetime
from dotenv import load_dotenv
from openai import OpenAI
from datetime import datetime, UTC

load_dotenv()
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))


def load_metrics():
    # --- Forecast fair value (single source of truth) ---
    forecast = pd.read_csv("outputs/tomorrow_forecast.csv")
    forecast["timestamp"] = pd.to_datetime(forecast["timestamp"])
    fair_value = forecast["forecast_price"].mean()

    # --- Market reference ---
    df = pd.read_csv("data/processed/model_dataset.csv")
    df["timestamp"] = pd.to_datetime(df["timestamp"])
    df = df.sort_values("timestamp")

    recent_market = df.tail(24)["price_EUR_MWh"].mean()
    recent_load = df.tail(24)["load_MW"].mean()
    recent_residual = df.tail(24)["residual_load_MW"].mean()

    difference = fair_value - recent_market

    return fair_value, recent_market, difference, recent_load, recent_residual


def generate_commentary():

    fair_value, recent_market, difference, recent_load, recent_residual = load_metrics()
    
    metrics = {
    "recent_day_ahead_avg_EUR_MWh": round(recent_market, 2),
    "model_fair_value_avg_EUR_MWh": round(fair_value, 2),
    "fair_value_minus_market_EUR_MWh": round(difference, 2),
    "recent_load_avg_MW": round(recent_load, 0),
    "recent_residual_load_avg_MW": round(recent_residual, 0),
    }

    prompt = f"""
You are a German power market analyst writing a short morning note for a European trading desk.

Write 3to5 concise sentences in natural market language in english.

Rules:
- Use ONLY the numbers provided.
- Do NOT repeat numbers unnecessarily.
- Do NOT mention metric names.
- Avoid mechanical phrasing.
- Ensure economic logic matches the signal direction.
- Commentary should match the trading signal.

Metrics:
{json.dumps(metrics, indent=2)}

Interpretation guidance:
- A negative fair value minus market implies easing system conditions and softer marginal cost pressure.
- Residual load reflects thermal stack utilisation.
- Conclude with a clear prompt positioning view,if requried use words like Bearish.

Professional tone. Flowing prose. No bullet points.
"""

    response = client.responses.create(
        model="gpt-5-nano",
        input=prompt,
    )


    commentary = response.output_text

    os.makedirs("outputs", exist_ok=True)

    with open("outputs/daily_commentary.txt", "w", encoding="utf-8") as f:
        f.write(commentary)

    with open("outputs/llm_log.json", "w", encoding="utf-8") as f:
        json.dump({
            "timestamp": datetime.now(UTC).isoformat(),
            "model_used": "gpt-5-nano",
            "metrics": metrics,
            "prompt": prompt,
            "response": commentary
        }, f, indent=2)

    print("AI commentary generated and saved to outputs/daily_commentary.txt")
    #print(commentary)


if __name__ == "__main__":
    generate_commentary()