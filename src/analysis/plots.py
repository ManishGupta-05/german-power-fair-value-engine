import pandas as pd
import matplotlib.pyplot as plt
import os


def generate_plots(test_df, predictions):

    os.makedirs("outputs", exist_ok=True)

    # -----------------------------
    # Actual vs Predicted Plot
    # -----------------------------
    plt.figure(figsize=(12, 6))
    plt.plot(test_df["timestamp"], test_df["price_EUR_MWh"], label="Actual Price")
    plt.plot(test_df["timestamp"], predictions, label="Predicted Price")
    plt.title("Actual vs Predicted Day-Ahead Prices (Test Set)")
    plt.xlabel("Time")
    plt.ylabel("Price (EUR/MWh)")
    plt.legend()
    plt.tight_layout()
    plt.savefig("outputs/actual_vs_predicted.png")
    plt.close()

    # -----------------------------
    # Price vs Residual Load Scatter
    # -----------------------------
    plt.figure(figsize=(8, 6))
    plt.scatter(test_df["residual_load_MW"], test_df["price_EUR_MWh"], alpha=0.5)
    plt.title("Price vs Residual Load (Test Set)")
    plt.xlabel("Residual Load (MW)")
    plt.ylabel("Price (EUR/MWh)")
    plt.tight_layout()
    plt.savefig("outputs/price_vs_residual_load.png")
    plt.close()

    print("\nPlots generated successfully:")
    print(" - outputs/actual_vs_predicted.png")
    print(" - outputs/price_vs_residual_load.png")


if __name__ == "__main__":
    print("This module is intended to be called from run_pipeline.py")