

import os
import sys

from garmin_personal_api import (
    GarminPersonalApiClient,
    PersonalApiAuthenticator,
)

api_key = os.environ.get("GARMIN_PERSONAL_API_KEY")

if not api_key:
    sys.exit("ERROR: Garmin API key not found.")

try:
    with PersonalApiAuthenticator() as auth:
        token = auth.obtain_token(api_key)

    with GarminPersonalApiClient(token.access_token) as client:
        client.get_user_profile_settings()

    print("SUCCESS: Garmin Personal API connection verified.")

except Exception as error:
    print(f"Garmin connection failed: {type(error).__name__}: {error}")
    sys.exit(1)
