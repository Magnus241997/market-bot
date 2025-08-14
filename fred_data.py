import os
import requests
from dotenv import load_dotenv

load_dotenv()
FRED_API_KEY = os.getenv("FRED_API_KEY", "").strip()

# Debug: Confirm API key is loaded
if not FRED_API_KEY:
    print("❌ FRED_API_KEY is missing or empty. Check your .env file.")
else:
    print(f"🔑 FRED_API_KEY loaded: {FRED_API_KEY}")

def get_macro_snapshot():
    """
    Fetches the latest macroeconomic indicators from FRED:
    GDP, Unemployment Rate, CPI (Inflation), and Fed Funds Rate.
    Returns a Markdown-formatted string for Telegram.
    """
    series_ids = {
        "📈 GDP": "GDP",
        "🧰 Unemployment Rate": "UNRATE",
        "📊 Inflation (CPI)": "CPIAUCSL",
        "💸 Fed Funds Rate": "FEDFUNDS"
    }

    snapshot_lines = ["🧠 *U.S. Macro Snapshot — Latest FRED Data*"]

    for label, series_id in series_ids.items():
        url = "https://api.stlouisfed.org/fred/series/observations"
        params = {
            "series_id": series_id,
            "api_key": FRED_API_KEY,
            "file_type": "json",
            "sort_order": "desc",
            "limit": 1,
            "observation_start": "2020-01-01"
        }
        try:
            response = requests.get(url, params=params, timeout=10)
            response.raise_for_status()
            data = response.json()

            observations = data.get("observations", [])
            if not observations:
                snapshot_lines.append(f"{label}: _no data available_")
                continue

            value = observations[0].get("value", ".")
            if value == ".":
                snapshot_lines.append(f"{label}: _unavailable_")
            else:
                snapshot_lines.append(f"{label}: *{value}*")
        except Exception as e:
            print(f"❌ Error fetching {series_id}: {e}")
            snapshot_lines.append(f"{label}: _error fetching data_")

    snapshot_lines.append("📅 _Source: FRED API_")
    return "\n".join(snapshot_lines)