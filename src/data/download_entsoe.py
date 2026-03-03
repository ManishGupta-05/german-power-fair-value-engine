import os
import requests
from dotenv import load_dotenv

# load variables from .env file
load_dotenv()

API_KEY = os.getenv("ENTSOE_API_KEY")
if not API_KEY or API_KEY == "PASTE_YOUR_KEY_HERE":
    raise ValueError(
        "ENTSOE_API_KEY not set. Please add your API key to the .env file."
    )
BASE_URL = "https://web-api.tp.entsoe.eu/api"


def build_url():
    params = {
        "securityToken": API_KEY,
        "documentType": "A65",   # Total Load Forecast
        "processType": "A01",    # Day Ahead
        "outBiddingZone_Domain": "10Y1001A1001A83F",  # Germany (DE-LU)
        "periodStart": "202001010000",
        "periodEnd": "202003100000"
    }
    return BASE_URL, params


def download_data():
    url, params = build_url()

    print("Requesting ENTSO-E data...")
    response = requests.get(url, params=params)

    if response.status_code != 200:
        print("Request failed:", response.status_code)
        print(response.text[:500])
        return

    os.makedirs("data/raw/load", exist_ok=True)

    with open("data/raw/load/load_2020.xml", "w", encoding="utf-8") as f:
        f.write(response.text)

    print("Data saved to data/raw/load.xml")


if __name__ == "__main__":
    download_data()