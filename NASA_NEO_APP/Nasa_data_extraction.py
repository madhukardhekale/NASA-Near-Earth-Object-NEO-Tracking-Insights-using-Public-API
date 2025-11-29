import requests
import json
from time import sleep

API_KEY = "8EprpddvTqI1EwzJlySE2d6wUtS148WrakBB2ues"   # replace with your NASA API key
OUTPUT_FILE = "neo_data.json"

# Initial 7-day date window
url = f"https://api.nasa.gov/neo/rest/v1/feed?start_date=2024-01-01&end_date=2024-01-07&api_key={API_KEY}"

records = []

while len(records) < 10000:
    print(f"Requesting: {url}")
    
    response = requests.get(url)
    
    # Basic request safeguard (NASA API sometimes rate-limits)
    if response.status_code != 200:
        print("Request failed. Retrying in 5 seconds...")
        sleep(5)
        continue
    
    data = response.json()

    # Extract NEO records for each date in this 7-day block
    for date, neos in data["near_earth_objects"].items():
        for neo in neos:
            ca = neo["close_approach_data"][0]  # convenience alias

            record = {
                "id": neo["id"],
                "neo_reference_id": neo["neo_reference_id"],
                "name": neo["name"],
                "absolute_magnitude_h": neo["absolute_magnitude_h"],

                "estimated_diameter_min_km":
                    neo["estimated_diameter"]["kilometers"]["estimated_diameter_min"],
                "estimated_diameter_max_km":
                    neo["estimated_diameter"]["kilometers"]["estimated_diameter_max"],

                "is_potentially_hazardous_asteroid":
                    neo["is_potentially_hazardous_asteroid"],

                "close_approach_date": ca["close_approach_date"],
                "relative_velocity_kmph":
                    ca["relative_velocity"]["kilometers_per_hour"],

                "astronomical": ca["miss_distance"]["astronomical"],
                "miss_distance_km": ca["miss_distance"]["kilometers"],
                "miss_distance_lunar": ca["miss_distance"]["lunar"],

                "orbiting_body": ca["orbiting_body"]
            }

            records.append(record)

    print(f"Total records so far: {len(records)}")

    # Move to the next 7-day block
    url = data["links"]["next"]

# ---- SAVE TO JSON ----
with open(OUTPUT_FILE, "w") as f:
    json.dump(records, f, indent=4)

print(f"\nSaved {len(records)} records to {OUTPUT_FILE}")

