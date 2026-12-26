
import os
import sys
import json
from pathlib import Path
from datetime import date, timedelta

from garmin_personal_api import (
    GarminPersonalApiClient,
    PersonalApiAuthenticator,
)

api_key = os.environ.get("GARMIN_PERSONAL_API_KEY")

if not api_key:
    sys.exit("ERROR: Garmin API key not found.")

today = date.today()
start_date = today - timedelta(days=30)

output_dir = Path("data")
output_dir.mkdir(exist_ok=True)

def save_data(filename, data):
    path = output_dir / filename
    with path.open("w", encoding="utf-8") as file:
        json.dump(data, file, indent=2, ensure_ascii=False)
    print(f"Saved: {path}")

try:
    with PersonalApiAuthenticator() as auth:
        token = auth.obtain_token(api_key)

    with GarminPersonalApiClient(token.access_token) as client:

        # Existing activity download
        activities = client.search_activities(
            start_date=start_date.isoformat(),
            end_date=today.isoformat(),
            start=0,
            limit=100,
        )

        save_data("activities_30_days.json", activities)

        # HRV summaries
        try:
            hrv = client.get_daily_hrv_summaries(
                start_date.isoformat(),
                today.isoformat(),
            )
            save_data("hrv_30_days.json", hrv)
        except Exception as error:
            print(f"HRV unavailable: {type(error).__name__}: {error}")

        # Sleep summaries
        try:
            sleep = client.get_daily_sleep_summaries(
                start_date.isoformat(),
                today.isoformat(),
            )
            save_data("sleep_30_days.json", sleep)
        except Exception as error:
            print(f"Sleep unavailable: {type(error).__name__}: {error}")

    count = len(activities) if isinstance(activities, list) else "unknown"

    print("SUCCESS: Garmin synchronisation completed.")
    print(f"Activities returned: {count}")
    print(f"Date range: {start_date} to {today}")

except Exception as error:
    print(f"Garmin sync failed: {type(error).__name__}: {error}")
    sys.exit(1)


