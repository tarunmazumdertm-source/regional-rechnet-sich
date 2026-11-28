import pandas as pd

from src.data_sources.ors_routes import route_sawmills


# Load real OSM supplier records
suppliers = pd.read_csv(
    "outputs/osm_sawmills.csv"
)

# Furtwangen demo coordinates
company_latitude = 48.051
company_longitude = 8.207

print("\nStarting OpenRouteService routing...")

routed_suppliers = route_sawmills(
    suppliers=suppliers,
    company_latitude=company_latitude,
    company_longitude=company_longitude,
    max_suppliers=15,
    profile="driving-hgv"
)

# Select important output columns
display_columns = [
    "supplier_name",
    "straight_line_distance_km",
    "road_distance_km",
    "driving_duration_minutes",
    "route_status"
]

print("\n===== ROAD ROUTING RESULTS =====\n")

print(
    routed_suppliers[display_columns]
    .round(2)
    .to_string(index=False)
)

# Save results
routed_suppliers.to_csv(
    "outputs/osm_sawmills_with_routes.csv",
    index=False
)

print("\nSaved: outputs/osm_sawmills_with_routes.csv")