from src.data.download_entsoe import download_data
from src.data.parse_load import parse_load_xml
from src.data.prepare_price_from_opsd import prepare_price
from src.data.merge_dataset import merge_data
from src.data.data_qa import run_qa
from src.features.create_features import create_features
from src.models.linear_model import run_linear_model
from src.models.forecast_tomorrow import forecast_tomorrow
from src.trading.generate_signal import generate_signal
from src.ai.generate_commentary import generate_commentary
from src.analysis.plots import generate_plots

"""
German Power Fair Value Engine
--------------------------------
End-to-end fundamental forecasting pipeline:
Data → QA → Model → Validation → Forecast → Trading Signal → AI Commentary
"""

def main():

    print("\n===================================================")
    print("GERMAN POWER Day-Ahead Structural Fair Value Engine")
    print("Fundamental Model → Prompt Curve Positioning Signal")
    print("===================================================\n")

    print("\n[1/10] Pulling public ENTSO-E fundamentals (load)...")
    download_data()
    
    print("\n[2/10] Parsing XML + aligning CET/CEST hourly index...")
    parse_load_xml()
    
    print("\n[3/10] Preparing Day-Ahead prices + wind + solar...")
    prepare_price()
    
    print("\n[4/10] Constructing residual load & merged dataset...")
    merge_data()
    
    print("\n[5/10] Running structural data QA (coverage, gaps, duplicates)...")
    run_qa()

    print("\n[6/10] Engineering model features...")
    create_features()

    print("\n[7/10] Training residual-load-driven regression (chronological split)...")
    model, test_df, predictions = run_linear_model()

    print("\n[8/10] Generating evaluation plots...")
    generate_plots(test_df, predictions)

    print("\n[9/10] Generating next-day hourly fundamental fair value...")
    forecast_tomorrow(model)

    print("\n[10/10] Translating fundamental fair value → prompt positioning signal...")
    generate_signal()

    print("\nGenerating AI desk-style fundamental commentary...")
    try:generate_commentary()
    except Exception as e:
        print("AI commentary skipped (API key missing or quota exceeded).")
        print(f"Reason: {e}")

    print("\n===================================================")
    print("FAIR VALUE RUN COMPLETE")
    print("Outputs: Forecast | Signal | QA | Plots | LLM Commentary")
    print("===================================================\n")


if __name__ == "__main__":
    main()