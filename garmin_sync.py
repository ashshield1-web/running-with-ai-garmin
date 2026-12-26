
import os
import sys
import json
import re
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

# Remove GPS and location-related fields recursively.
PRIVATE_KEYS = (
    "latitude",
    "longitude",
    "coordinate",
    "geopolylinedto",
    "polyline",
    "gps",
    "location",
    "route",
    "waypoint",
    "trackpoint",
    "position",
    "startpoint",
    "endpoint",
)

def clean_data(data):
    if isinstance(data, dict):
        cleaned = {}

        for key, value in data.items():
            normalised_key = re.sub(
                r"[^a-z0-9]", "", str(key).lower()
            )

            if any(term in normalised_key for term in PRIVATE_KEYS):
                continue

            cleaned[key] = clean_data(value)

        return cleaned

    if isinstance(data, list):
        return [clean_data(item) for item in data]

    return data


def save_data(filename, data):
    safe_data = clean_data(data)

    path = output_dir / filename

    with path.open("w", encoding="utf-8") as file:
        json.dump(
            safe_data,
            file,
            indent=2,
            ensure_ascii=False
        )

    print(f"Saved cleaned data: {path}")


try:
    with PersonalApiAuthenticator() as auth:
        token = auth.obtain_token(api_key)

    with GarminPersonalApiClient(token.access_token) as client:

        # Activities - last 30 days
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
            print(
                f"HRV unavailable: "
                f"{type(error).__name__}: {error}"
            )

        # Sleep summaries
        try:
            sleep = client.get_daily_sleep_summaries(
                start_date.isoformat(),
                today.isoformat(),
            )
            save_data("sleep_30_days.json", sleep)

        except Exception as error:
            print(
                f"Sleep unavailable: "
                f"{type(error).__name__}: {error}"
            )

    count = len(activities) if isinstance(activities, list) else "unknown"

    print("SUCCESS: Garmin synchronisation completed.")
    print(f"Activities returned: {count}")
    print("GPS and location fields removed.")
    print(f"Date range: {start_date} to {today}")

except Exception as error:
    print(
        f"Garmin sync failed: "
        f"{type(error).__name__}: {error}"
    )
    sys.exit(1)

