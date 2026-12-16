import pandas as pd
import pydeck as pdk
import streamlit as st

from spatial_estimation import build_zone_estimates, load_data


def show_map(stations, zone_results):
    st.subheader("Neighborhood air quality map")

    station_layer = pdk.Layer(
        "ScatterplotLayer",
        data=stations,
        get_position="[longitude, latitude]",
        get_radius=220,
        get_fill_color=[40, 110, 220, 200],
        pickable=True,
    )

    if not zone_results.empty:
        zone_results = zone_results.copy()
        zone_results["marker_color"] = zone_results["status"].apply(
            lambda status: [230, 140, 20, 200]
            if status == "estimated"
            else [120, 120, 120, 200]
        )

        zone_layer = pdk.Layer(
            "ScatterplotLayer",
            data=zone_results,
            get_position="[longitude, latitude]",
            get_radius=350,
            get_fill_color="marker_color",
            pickable=True,
        )
        layers = [station_layer, zone_layer]
    else:
        layers = [station_layer]

    if not stations.empty:
        center_lat = float(stations["latitude"].mean())
        center_lon = float(stations["longitude"].mean())
    else:
        center_lat, center_lon = 12.95, 77.60  # Replace with your city center.

    deck = pdk.Deck(
        layers=layers,
        initial_view_state=pdk.ViewState(
            latitude=center_lat,
            longitude=center_lon,
            zoom=10,
            pitch=0,
        ),
        tooltip={"text": "{zone_name} {station_id}\n{pollutant}: {estimate}\nConfidence: {confidence}"},
    )

    st.pydeck_chart(deck)
    st.caption("Blue: measured station · Orange: estimated zone · Gray: insufficient data")


def main():
    observations, neighborhoods = load_data()
    estimates = build_zone_estimates(observations, neighborhoods)

    # Use the latest station location for each station marker.
    stations = observations.drop_duplicates("station_id")

    st.title("AirPulse — neighborhood estimates")
    show_map(stations, estimates)

    st.subheader("Estimated pollutant levels")
    if estimates.empty:
        st.info("No estimates available yet.")
    else:
        st.dataframe(estimates, use_container_width=True)


if __name__ == "__main__":
    main()