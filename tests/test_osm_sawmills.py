import pytest

from src.data_sources.osm_sawmills import (
    haversine_distance_km,
    parse_sawmill_elements
)


def test_same_location_distance():

    distance = haversine_distance_km(
        48.051, 8.207,
        48.051, 8.207
    )

    assert distance == pytest.approx(0.0)


def test_one_degree_latitude_distance():

    distance = haversine_distance_km(
        0, 0,
        1, 0
    )

    assert distance == pytest.approx(111.2, abs=0.2)


def test_parse_sawmill_node():

    elements = [
        {
            "type": "node",
            "id": 12345,
            "lat": 48.060,
            "lon": 8.210,
            "tags": {
                "name": "Demo Regional Sawmill",
                "industrial": "sawmill",
                "website": "https://example.com"
            }
        }
    ]

    results = parse_sawmill_elements(
        elements,
        48.051,
        8.207
    )

    assert len(results) == 1

    assert results[0]["supplier_name"] == (
        "Demo Regional Sawmill"
    )

    assert results[0]["osm_tag"] == "industrial=sawmill"

    assert results[0]["straight_line_distance_km"] > 0