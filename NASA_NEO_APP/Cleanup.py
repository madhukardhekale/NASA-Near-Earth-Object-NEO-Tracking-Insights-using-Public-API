# -*- coding: utf-8 -*-
import json
from datetime import datetime

INPUT_FILE = "raw_neo.json"
OUTPUT_FILE = "cleaned_neo.json"


def clean_record(record):
    """
    Cleans a single NEO record:
    - Converts numeric strings to floats/ints
    - Converts date strings to YYYY-MM-DD
    - Handles missing values
    """
    try:
        # Convert numeric fields
        record["absolute_magnitude_h"] = float(record.get("absolute_magnitude_h", 0.0))
        record["estimated_diameter_min_km"] = float(record.get("estimated_diameter_min_km", 0.0))
        record["estimated_diameter_max_km"] = float(record.get("estimated_diameter_max_km", 0.0))
        record["relative_velocity_kmph"] = float(record.get("relative_velocity_kmph", 0.0))
        record["astronomical"] = float(record.get("astronomical", 0.0))
        record["miss_distance_km"] = float(record.get("miss_distance_km", 0.0))
        record["miss_distance_lunar"] = float(record.get("miss_distance_lunar", 0.0))

        # Convert IDs to int
        record["id"] = int(record.get("id", 0))
        record["neo_reference_id"] = int(record.get("neo_reference_id", 0))

        # Convert date to YYYY-MM-DD
        date_str = record.get("close_approach_date")
        if date_str:
            record["close_approach_date"] = datetime.strptime(
                date_str, "%Y-%m-%d"
            ).strftime("%Y-%m-%d")
        else:
            record["close_approach_date"] = None

        # Boolean field
        record["is_potentially_hazardous_asteroid"] = bool(
            record.get("is_potentially_hazardous_asteroid", False)
        )

        return record

    except Exception as e:
        print(f"Skipping record due to cleaning error: {e}")
        return None


def main():
    # Load raw JSON
    print(f"Loading {INPUT_FILE} ...")
    with open(INPUT_FILE, "r") as f:
        raw_records = json.load(f)

    cleaned_records = []

    # Clean each record
    for record in raw_records:
        cleaned = clean_record(record)
        if cleaned:
            cleaned_records.append(cleaned)

    # Save cleaned JSON
    print(f"Saving cleaned data to {OUTPUT_FILE} ...")
    with open(OUTPUT_FILE, "w") as f:
        json.dump(cleaned_records, f, indent=4)

    print(f"Done! {len(cleaned_records)} cleaned records saved.")


if __name__ == "__main__":
    main()