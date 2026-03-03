import pandas as pd
import xml.etree.ElementTree as ET
import os


def parse_load_xml():

    # ---- 1. Load XML file ----
    file_path = "data/raw/load/load_2020.xml"
    tree = ET.parse(file_path)
    root = tree.getroot()

    # Correct ENTSO-E namespace (Generation/Load document)
    ns = {"ns": "urn:iec62325.351:tc57wg16:451-6:generationloaddocument:3:0"}

    times = []
    values = []

    # ---- 2. Extract time series points ----
    for period in root.findall(".//ns:Period", ns):

        start = period.find("ns:timeInterval/ns:start", ns).text

        for point in period.findall("ns:Point", ns):
            position = int(point.find("ns:position", ns).text)
            quantity = float(point.find("ns:quantity", ns).text)

            times.append((start, position))
            values.append(quantity)

    # ---- 3. Build dataframe ----
    df = pd.DataFrame(times, columns=["start_time", "position"])
    df["load_MW"] = values

    # ---- 4. Create timestamps (UTC → Germany local time) ----
    df["timestamp"] = (
        pd.to_datetime(df["start_time"], utc=True)
        + pd.to_timedelta(df["position"] - 1, unit="h")
    ).dt.tz_convert("Europe/Berlin")

    df = df[["timestamp", "load_MW"]]

    # ---- 5. Convert to hourly data ----
    df = df.set_index("timestamp")
    df_hourly = df.resample("1h").mean()
    df_hourly = df_hourly.reset_index()

    # ---- 6. Remove overlapping forecast horizons ----
    df_hourly = df_hourly.sort_values("timestamp")
    df_hourly = df_hourly.drop_duplicates(subset="timestamp", keep="last")

    # ---- 7. Keep only requested delivery window (PREVENT LOOK-AHEAD BIAS) ----
    start_cut = pd.Timestamp("2020-01-01 00:00:00", tz="Europe/Berlin")
    end_cut = pd.Timestamp("2020-03-10 00:00:00", tz="Europe/Berlin")

    df_hourly = df_hourly[
        (df_hourly["timestamp"] >= start_cut)
        & (df_hourly["timestamp"] < end_cut)
    ]

    # ---- 8. Save processed dataset ----
    os.makedirs("data/processed", exist_ok=True)
    df_hourly.to_csv("data/processed/load.csv", index=False)

    print("Parsed load data saved to data/processed/load.csv")
    print(f"Rows saved: {len(df_hourly)}")


if __name__ == "__main__":
    parse_load_xml()