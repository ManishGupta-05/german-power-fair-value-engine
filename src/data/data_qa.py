import pandas as pd
import json
import os

def run_qa():

    df = pd.read_csv("data/processed/model_dataset.csv")

    # ensure datetime parsing
    df["timestamp"] = pd.to_datetime(df["timestamp"], utc=True)
    df["timestamp"] = df["timestamp"].dt.tz_convert("Europe/Berlin")

    report = {}

    # 1) Coverage
    
    report["start_time"] = str(df["timestamp"].min())
    report["end_time"] = str(df["timestamp"].max())
    report["coverage_hours"] = int(len(df))

    # 2) Missing timestamps
    
    expected_range = pd.date_range(
        start=df["timestamp"].min(),
        end=df["timestamp"].max(),
        freq="1h",
        tz="Europe/Berlin"
    )

    missing_hours = expected_range.difference(df["timestamp"])

    report["missing_hours"] = int(len(missing_hours))

    # 3) Duplicate timestamps
    
    duplicates = df["timestamp"].duplicated().sum()
    report["duplicate_hours"] = int(duplicates)

    # 4) Null values per column
    
    null_counts = df.isnull().sum().to_dict()
    report["null_counts"] = null_counts

    # Save report
    os.makedirs("outputs", exist_ok=True)

    with open("outputs/qa_report.json", "w") as f:
        json.dump(report, f, indent=4)

    print("\nQA REPORT GENERATED")
    print(json.dumps(report, indent=4))


if __name__ == "__main__":
    run_qa()