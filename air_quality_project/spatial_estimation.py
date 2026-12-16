from datetime import datetime, timezone
from math import atan2, cos, radians, sin, sqrt
from pathlib import Path

import pandas as pd


BASE_DIR = Path(__file__).resolve().parent
OBSERVATIONS_FILE = BASE_DIR / "data" / "observations.csv"
NEIGHBORHOODS_FILE = BASE_DIR / "data" / "neighborhoods.csv"

# Draft settings: review these with your team.
IDW_POWER = 2.0
MAX_DISTANCE_KM = 25.0
MAX_AGE_MINUTES = 180


def distance_km(lat1, lon1, lat2, lon2):
    """Distance between two latitude/longitude points in kilometers."""
    earth_radius_km = 6371.0
    lat1, lon1, lat2, lon2 = map(radians, [lat1, lon1, lat2, lon2])
    delta_lat = lat2 - lat1
    delta_lon = lon2 - lon1

    a = (
        sin(delta_lat / 2) ** 2
        + cos(lat1) * cos(lat2) * sin(delta_lon / 2) ** 2
    )
    return 2 * earth_radius_km * atan2(sqrt(a), sqrt(1 - a))


def estimate_pollutant(
    observations,
    zone_latitude,
    zone_longitude,
    pollutant,
    unit,
    now=None,
):
    """Return an IDW estimate and information about the contributing stations."""
    now = now or datetime.now(timezone.utc)

    if now.tzinfo is None:
        now = now.replace(tzinfo=timezone.utc)

    usable = []

    for _, row in observations.iterrows():
        if str(row["pollutant"]).lower() != pollutant.lower():
            continue
        if str(row["unit"]).lower() != unit.lower():
            continue

        try:
            value = float(row["value"])
            latitude = float(row["latitude"])
            longitude = float(row["longitude"])
            timestamp = pd.to_datetime(row["timestamp"], utc=True).to_pydatetime()
        except (ValueError, TypeError, KeyError):
            continue

        if value < 0:
            continue

        age_minutes = max(0, (now - timestamp).total_seconds() / 60)
        if age_minutes > MAX_AGE_MINUTES:
            continue

        distance = distance_km(
            zone_latitude, zone_longitude, latitude, longitude
        )
        if distance > MAX_DISTANCE_KM:
            continue

        usable.append({
            "station_id": str(row["station_id"]),
            "value": value,
            "distance_km": distance,
            "timestamp": timestamp,
            "age_minutes": age_minutes,
        })

    if not usable:
        return {
            "status": "insufficient_data",
            "estimate": None,
            "station_count": 0,
            "nearest_station_km": None,
            "confidence": "Insufficient data",
            "source_stations": [],
            "latest_source_timestamp": None,
        }

    # If a station is exactly at the zone, use readings at that location.
    exact_matches = [item for item in usable if item["distance_km"] < 1e-9]
    if exact_matches:
        estimate = sum(item["value"] for item in exact_matches) / len(exact_matches)
    else:
        weights = [1 / item["distance_km"] ** IDW_POWER for item in usable]
        estimate = sum(
            item["value"] * weight for item, weight in zip(usable, weights)
        ) / sum(weights)

    nearest_distance = min(item["distance_km"] for item in usable)
    freshest_age = min(item["age_minutes"] for item in usable)

    if len(usable) >= 3 and nearest_distance <= 5 and freshest_age <= 60:
        confidence = "High"
    elif len(usable) >= 2 and nearest_distance <= 15 and freshest_age <= 120:
        confidence = "Medium"
    else:
        confidence = "Low"

    return {
        "status": "estimated",
        "estimate": estimate,
        "station_count": len(usable),
        "nearest_station_km": nearest_distance,
        "confidence": confidence,
        "source_stations": [item["station_id"] for item in usable],
        "latest_source_timestamp": max(
            item["timestamp"] for item in usable
        ).isoformat(),
    }


def build_zone_estimates(observations, neighborhoods):
    """Create one estimate per zone and pollutant found in the observations."""
    results = []

    if observations.empty:
        return pd.DataFrame(results)

    pollutant_units = observations[["pollutant", "unit"]].drop_duplicates()

    for _, zone in neighborhoods.iterrows():
        for _, pollutant_unit in pollutant_units.iterrows():
            result = estimate_pollutant(
                observations,
                float(zone["latitude"]),
                float(zone["longitude"]),
                str(pollutant_unit["pollutant"]),
                str(pollutant_unit["unit"]),
            )
            results.append({
                "zone_id": zone["zone_id"],
                "zone_name": zone["zone_name"],
                "latitude": float(zone["latitude"]),
                "longitude": float(zone["longitude"]),
                "pollutant": pollutant_unit["pollutant"],
                "unit": pollutant_unit["unit"],
                **result,
            })

    return pd.DataFrame(results)


def load_data():
    observations = pd.read_csv(OBSERVATIONS_FILE)
    neighborhoods = pd.read_csv(NEIGHBORHOODS_FILE)
    return observations, neighborhoods


if __name__ == "__main__":
    observations, neighborhoods = load_data()
    estimates = build_zone_estimates(observations, neighborhoods)
    print(estimates.to_string(index=False))