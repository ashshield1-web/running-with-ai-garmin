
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

try:
    with PersonalApiAuthenticator() as auth:
        token = auth.obtain_token(api_key)

    with GarminPersonalApiClient(token.access_token) as client:
        activities = client.search_activities(
            start_date=start_date.isoformat(),
            end_date=today.isoformat(),
            start=0,
            limit=100,
        )

    Path("data").mkdir(exist_ok=True)

    output_file = Path("data/activities_30_days.json")
    with output_file.open("w", encoding="utf-8") as file:
        json.dump(activities, file, indent=2, ensure_ascii=False)

    count = len(activities) if isinstance(activities, list) else "unknown"

    print(f"SUCCESS: Retrieved activities from {start_date} to {today}.")
    print(f"Activities returned: {count}")
    print(f"Saved to: {output_file}")

except Exception as error:
    print(f"Garmin download failed: {type(error).__name__}: {error}")
    sys.exit(1)

