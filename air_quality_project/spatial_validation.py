from datetime import timedelta

import pandas as pd

from spatial_estimation import estimate_pollutant, load_data


def validate_holdout(observations, time_tolerance_minutes=30):
    results = []

    for pollutant, unit in observations[["pollutant", "unit"]].drop_duplicates().itertuples(
        index=False, name=None
    ):
        subset = observations[
            (observations["pollutant"].str.lower() == str(pollutant).lower())
            & (observations["unit"].str.lower() == str(unit).lower())
        ].copy()

        subset["timestamp_parsed"] = pd.to_datetime(
            subset["timestamp"], utc=True, errors="coerce"
        )

        for _, actual in subset.dropna(subset=["timestamp_parsed"]).iterrows():
            actual_time = actual["timestamp_parsed"]
            others = subset[subset["station_id"] != actual["station_id"]].copy()

            # Keep only readings close in time to the held-out reading.
            others["time_difference_minutes"] = (
                others["timestamp_parsed"] - actual_time
            ).abs().dt.total_seconds() / 60
            nearby_in_time = others[
                others["time_difference_minutes"] <= time_tolerance_minutes
            ].drop(columns=["timestamp_parsed", "time_difference_minutes"])

            estimate = estimate_pollutant(
                nearby_in_time,
                float(actual["latitude"]),
                float(actual["longitude"]),
                str(pollutant),
                str(unit),
                now=actual_time.to_pydatetime(),
            )

            if estimate["estimate"] is None:
                continue

            actual_value = float(actual["value"])
            error = estimate["estimate"] - actual_value

            results.append({
                "station_id": actual["station_id"],
                "timestamp": actual["timestamp"],
                "pollutant": pollutant,
                "actual": actual_value,
                "estimated": estimate["estimate"],
                "absolute_error": abs(error),
                "station_count": estimate["station_count"],
                "nearest_station_km": estimate["nearest_station_km"],
            })

    return pd.DataFrame(results)


def main():
    observations, _ = load_data()
    results = validate_holdout(observations)

    if results.empty:
        print("No validation comparisons could be made.")
        print("Check that multiple stations have readings close in time.")
        return

    mae = results["absolute_error"].mean()
    print(f"Comparisons: {len(results)}")
    print(f"Mean absolute error: {mae:.2f}")
    print(results.to_string(index=False))


if __name__ == "__main__":
    main()