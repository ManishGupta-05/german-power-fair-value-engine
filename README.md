# German Power Fair Value Engine  
**Manish Gupta**

---

## Overview

End-to-end fundamental forecasting pipeline for the German Day-Ahead power market.

This project builds a trading-relevant fair value model grounded in public fundamentals and translates the output into a prompt positioning signal.

The engine:

- Ingests public power and fundamental data  
- Performs structured data quality checks  
- Engineers time-series features  
- Trains and validates a structural regression model  
- Produces next-day hourly Day-Ahead forecasts  
- Translates forecasts into a prompt trading view  
- Generates automated desk-style commentary via API  

The entire workflow is reproducible and runs from raw data ingestion to signal generation.

---

## Market & Data

**Market:** Germany (DE-LU)

### Data Sources

- **ENTSO-E Transparency Platform**
  - Load (XML API)
- **Open Power System Data (OPSD)**
  - Day-Ahead prices
  - Wind generation
  - Solar generation

All data used is publicly accessible.

### Fundamental Drivers

- Load (MW)
- Wind generation (MW)
- Solar generation (MW)
- Residual load (Load − Wind − Solar)
- Hour of day
- Day of week
- 24-hour price lag

Residual load acts as a proxy for thermal stack utilisation and marginal cost pressure.

Timezone handling is CET/CEST aware and aligned across datasets.

---

## Modelling Approach (Option A)

**Target:** Next-day hourly Day-Ahead prices

### Validation Framework

- Chronological 80/20 blocked split
- Rolling 24-hour walk-forward validation
- Metrics:
  - MAE
  - RMSE
  - Tail MAE (Top 10% price hours)

The model is a structural linear regression driven by residual load and seasonal features.

---

## Forecast → Prompt Curve Translation

The pipeline:

1. Forecasts next-day hourly Day-Ahead prices  
2. Computes next-day average fair value  
3. Derives week/month proxy averages under a stationary fundamental assumption  
4. Compares fair value vs recent market level  
5. Generates a directional prompt signal:

- Bullish → Market undervalued  
- Bearish → Market overvalued  

This framework demonstrates DA → curve-relevant translation logic without using forward price data.

---

## AI Integration

A programmatic LLM component is integrated via API.

It:

- Consumes structured model metrics
- Generates concise desk-style market commentary
- Uses only computed numerical inputs (no invented data)
- Logs prompt, inputs, and output for auditability

Secrets(API) are handled via environment variables and are never committed.

---

## Project Structure

```
power_forecast/
│
├── data/
│   ├── raw/
│   └── processed/
│
├── outputs/
│   ├── tomorrow_forecast.csv
│   ├── submission.csv
│   ├── actual_vs_predicted.png
│   ├── price_vs_residual_load.png
│   ├── daily_commentary.txt
│   └── llm_log.json
│
├── src/
│   ├── data/
│   ├── features/
│   ├── models/
│   ├── trading/
│   ├── analysis/
│   └── ai/
│
├── run_pipeline.py
├── requirements.txt
└── README.md
```

---

## Setup

### 1. Clone Repository

```bash
git clone <repo-url>
cd power_forecast
```

### 2. Create Virtual Environment

```bash
python -m venv .venv
```

Activate environment:

**Windows**
```bash
.venv\Scripts\activate
```

**Mac/Linux**
```bash
source .venv/bin/activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure Environment Variables

Create a `.env` file in the project root (same level as `run_pipeline.py`):

```
ENTSOE_API_KEY=your_entsoe_api_key
OPENAI_API_KEY=your_openai_api_key
```

---

## Run

Execute the full pipeline:

```bash
python run_pipeline.py
```

This will pipeline automatically:

1. Download ENTSO-E load data  
2. Prepare price, wind, and solar data  
3. Merge datasets and compute residual load  
4. Run QA checks (coverage, duplicates, missingness)  
5. Engineer time-series features  
6. Train and validate the regression model  
7. Generate evaluation plots  
8. Forecast next-day hourly fair value  
9. Produce prompt positioning signal  
10. Generate AI desk commentary  

All outputs are saved to:

```
outputs/
```

---

## Key Outputs

- `tomorrow_forecast.csv` — Next-day hourly fair value  
- `submission.csv` — Out-of-sample predictions  
- `actual_vs_predicted.png` — Model evaluation plot  
- `price_vs_residual_load.png` — Structural relationship plot  
- `daily_commentary.txt` — Automated desk note  
- `llm_log.json` — Logged prompt + model response  
- QA report (JSON)  

---

## Summary

This project demonstrates:

- Public data ingestion and timezone alignment  
- Structured data QA reporting  
- Time-series appropriate validation  
- Tail-aware performance evaluation  
- Fundamental fair value modelling  
- DA → curve signal translation  
- Controlled programmatic AI integration  

The pipeline is modular, reproducible, and aligned with trading desk workflows.