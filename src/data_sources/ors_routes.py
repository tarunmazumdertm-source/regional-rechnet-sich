import os
import importlib.metadata

import pandas as pd
import openrouteservice

from dotenv import load_dotenv





def route_sawmills(
    suppliers,
    company_latitude,
    company_longitude,
    max_suppliers=15,
    profile="driving-hgv"
):
    """
    Calculate road distance and driving duration from
    one company location to multiple regional sawmills.

    Input:
        suppliers: OSM supplier DataFrame
        company_latitude: Company latitude
        company_longitude: Company longitude
        max_suppliers: Maximum number of suppliers to route
        profile: OpenRouteService vehicle profile

    Output:
        DataFrame with road distance and duration.
    """

    load_dotenv()

    api_key = os.getenv("ORS_API_KEY")

    if not api_key:
        raise ValueError(
            "ORS_API_KEY is missing from your .env file."
        )

    if not 1 <= max_suppliers <= 20:
        raise ValueError(
            "max_suppliers must be between 1 and 20."
        )

    if not -90 <= company_latitude <= 90:
        raise ValueError("Invalid company latitude.")

    if not -180 <= company_longitude <= 180:
        raise ValueError("Invalid company longitude.")

    # Work on a copy
    candidates = suppliers.copy()

    # Remove unnamed suppliers
    candidates["supplier_name"] = (
        candidates["supplier_name"]
        .fillna("")
        .astype(str)
        .str.strip()
    )

    candidates = candidates[
        (candidates["supplier_name"] != "")
        &
        (
            candidates["supplier_name"].str.lower()
            != "unnamed sawmill"
        )
    ].copy()

    # Ensure coordinate fields are numeric
    candidates["latitude"] = pd.to_numeric(
        candidates["latitude"],
        errors="coerce"
    )

    candidates["longitude"] = pd.to_numeric(
        candidates["longitude"],
        errors="coerce"
    )

    candidates = candidates.dropna(
        subset=["latitude", "longitude"]
    )

    # Remove duplicate locations
    candidates = candidates.drop_duplicates(
        subset=[
            "supplier_name",
            "latitude",
            "longitude"
        ]
    )

    # Select nearest named suppliers
    candidates = candidates.sort_values(
        "straight_line_distance_km"
    ).head(max_suppliers).copy()

    if candidates.empty:
        raise ValueError(
            "No named suppliers with valid coordinates found."
        )

    # ORS coordinates must use longitude, latitude order.
    # First coordinate is the company.
    locations = [
        [float(company_longitude), float(company_latitude)]
    ]

    for row in candidates.to_dict("records"):

        locations.append([
            float(row["longitude"]),
            float(row["latitude"])
        ])

    # Create ORS client using the new HeiGIT API base URL.
    client = openrouteservice.Client(
    key=api_key,
    timeout=60
)

    # One origin and multiple destinations.
    destination_indices = list(
        range(1, len(locations))
    )

    try:

        matrix = client.distance_matrix(
            locations=locations,
            profile=profile,
            sources=[0],
            destinations=destination_indices,
            metrics=["distance", "duration"],
            units="km"
        )

    except Exception as error:

        raise RuntimeError(
            f"OpenRouteService routing failed: {error}"
        ) from error

    distances = matrix["distances"][0]
    durations = matrix["durations"][0]

    if len(distances) != len(candidates):
        raise RuntimeError(
            "Unexpected number of distance results."
        )

    if len(durations) != len(candidates):
        raise RuntimeError(
            "Unexpected number of duration results."
        )

    candidates["road_distance_km"] = [
        round(float(value), 2)
        if value is not None else None
        for value in distances
    ]

    candidates["driving_duration_minutes"] = [
        round(float(value) / 60, 1)
        if value is not None else None
        for value in durations
    ]

    candidates["routing_profile"] = profile

    candidates["route_status"] = [
        "ROUTE_FOUND" if value is not None else "NO_ROUTE"
        for value in distances
    ]

    # Sort by actual road distance.
    candidates = candidates.sort_values(
        "road_distance_km",
        na_position="last"
    )

    return candidates.reset_index(drop=True)