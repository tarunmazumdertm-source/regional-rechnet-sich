import json
import hashlib
import math
from pathlib import Path

import pandas as pd
import requests


OVERPASS_URL = "https://overpass-api.de/api/interpreter"

HEADERS = {
    "User-Agent": "RegionalRechnetSichDemo/0.1",
    "Accept": "application/json"
}

OUTPUT_COLUMNS = [
    "osm_type",
    "osm_id",
    "supplier_name",
    "operator",
    "address",
    "phone",
    "website",
    "latitude",
    "longitude",
    "straight_line_distance_km",
    "osm_tag",
    "osm_url"
]


def haversine_distance_km(lat1, lon1, lat2, lon2):
    """
    Calculate straight-line geographical distance
    between two coordinates using the Haversine formula.
    """

    earth_radius_km = 6371.0

    lat1, lon1, lat2, lon2 = map(
        math.radians,
        [lat1, lon1, lat2, lon2]
    )

    dlat = lat2 - lat1
    dlon = lon2 - lon1

    a = (
        math.sin(dlat / 2) ** 2
        + math.cos(lat1)
        * math.cos(lat2)
        * math.sin(dlon / 2) ** 2
    )

    c = 2 * math.atan2(
        math.sqrt(a),
        math.sqrt(1 - a)
    )

    return earth_radius_km * c


def parse_sawmill_elements(elements, company_lat, company_lon):
    """
    Convert raw Overpass API elements into supplier records.
    Supports nodes, ways and relations.
    """

    results = []

    for element in elements:

        tags = element.get("tags", {})

        # Nodes have coordinates directly.
        if element["type"] == "node":

            latitude = element.get("lat")
            longitude = element.get("lon")

        # Ways and relations can provide center coordinates.
        else:

            center = element.get("center", {})

            latitude = center.get("lat")
            longitude = center.get("lon")

        if latitude is None or longitude is None:
            continue

        distance = haversine_distance_km(
            company_lat,
            company_lon,
            latitude,
            longitude
        )

        street = tags.get("addr:street", "")
        house_number = tags.get("addr:housenumber", "")
        postcode = tags.get("addr:postcode", "")
        city = tags.get("addr:city", "")

        address = " ".join(
            part for part in [
                street,
                house_number,
                postcode,
                city
            ] if part
        )

        if tags.get("industrial") == "sawmill":
            osm_tag = "industrial=sawmill"
        else:
            osm_tag = "craft=sawmill"

        results.append({

            "osm_type": element["type"],

            "osm_id": element["id"],

            "supplier_name": tags.get(
                "name",
                tags.get("operator", "Unnamed sawmill")
            ),

            "operator": tags.get("operator", ""),

            "address": address,

            "phone": tags.get(
                "contact:phone",
                tags.get("phone", "")
            ),

            "website": tags.get(
                "contact:website",
                tags.get("website", "")
            ),

            "latitude": latitude,

            "longitude": longitude,

            "straight_line_distance_km": round(distance, 2),

            "osm_tag": osm_tag,

            "osm_url": (
                f"https://www.openstreetmap.org/"
                f"{element['type']}/{element['id']}"
            )
        })

    return results


def find_nearby_sawmills(
    latitude,
    longitude,
    radius_km=30,
    use_cache=True
):
    """
    Search for mapped sawmills around a location.

    Results are cached locally to reduce repeated API requests.
    """

    if not -90 <= latitude <= 90:
        raise ValueError("Invalid latitude.")

    if not -180 <= longitude <= 180:
        raise ValueError("Invalid longitude.")

    if not 1 <= radius_km <= 100:
        raise ValueError("Radius must be between 1 and 100 km.")

    # Create unique cache file for each search.
    search_key = (
        f"{latitude:.5f}_{longitude:.5f}_{radius_km}"
    )

    cache_id = hashlib.sha256(
        search_key.encode()
    ).hexdigest()[:12]

    cache_dir = Path("data/demo/cache")
    cache_dir.mkdir(parents=True, exist_ok=True)

    cache_file = cache_dir / f"sawmills_{cache_id}.json"

    # Read previous results if available.
    if use_cache and cache_file.exists():

        with open(cache_file, "r", encoding="utf-8") as file:
            records = json.load(file)

        return pd.DataFrame(
            records,
            columns=OUTPUT_COLUMNS
        )

    radius_m = int(radius_km * 1000)

    # Search for both OSM sawmill tags.
    query = f"""
    [out:json][timeout:30];

    (
      nwr(around:{radius_m},{latitude},{longitude})
        ["industrial"="sawmill"];

      nwr(around:{radius_m},{latitude},{longitude})
        ["craft"="sawmill"];
    );

    out center tags;
    """

    try:

        response = requests.post(
            OVERPASS_URL,
            data={"data": query},
            headers=HEADERS,
            timeout=(10, 60)
        )

        response.raise_for_status()

        payload = response.json()

    except requests.RequestException as error:

        raise RuntimeError(
            f"OpenStreetMap request failed: {error}"
        ) from error

    except ValueError as error:

        raise RuntimeError(
            "OpenStreetMap returned invalid JSON."
        ) from error

    elements = payload.get("elements", [])

    records = parse_sawmill_elements(
        elements,
        latitude,
        longitude
    )

    # Sort by straight-line distance.
    records.sort(
        key=lambda item: item["straight_line_distance_km"]
    )

    # Cache results, including an empty result.
    with open(cache_file, "w", encoding="utf-8") as file:

        json.dump(
            records,
            file,
            ensure_ascii=False,
            indent=2
        )

    return pd.DataFrame(
        records,
        columns=OUTPUT_COLUMNS
    )