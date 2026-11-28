import pandas as pd

from src.calculations.what_if import calculate_supplier_metrics

from src.calculations.emissions import (
    calculate_transport_emissions,
    calculate_environmental_cost
)


# --------------------------------------------------
# 1. LOAD DATASETS
# --------------------------------------------------

supplier_data = pd.read_csv(
    "data/demo/supplier_inputs.csv"
)

route_data = pd.read_csv(
    "outputs/osm_sawmills_with_routes.csv"
)

emission_factors = pd.read_csv(
    "data/reference/emission_factors.csv"
)

environmental_rates = pd.read_csv(
    "data/reference/environmental_cost_rates.csv"
)


# --------------------------------------------------
# 2. SELECT INTERNATIONAL SUPPLIER - SYNTHETIC
# --------------------------------------------------

scenario = supplier_data[
    supplier_data["scenario_id"] == "S01"
]

international = scenario[
    scenario["supplier_type"] == "International"
].iloc[0].to_dict()


# --------------------------------------------------
# 3. SELECT REGIONAL SUPPLIER - LIVE GEOGRAPHY
# --------------------------------------------------

regional_template = scenario[
    scenario["supplier_type"] == "Regional"
].iloc[0].to_dict()

valid_routes = route_data[
    route_data["route_status"] == "ROUTE_FOUND"
].copy()

valid_routes = valid_routes.sort_values(
    "road_distance_km"
)

if valid_routes.empty:
    raise ValueError("No valid regional routes found.")

selected_route = valid_routes.iloc[0]

regional = regional_template.copy()

# Replace synthetic geographical information
# with live OSM and ORS information.

regional["supplier_name"] = (
    selected_route["supplier_name"]
)

regional["road_distance_km"] = (
    selected_route["road_distance_km"]
)

regional["driving_duration_minutes"] = (
    selected_route["driving_duration_minutes"]
)

# Commercial details remain synthetic.


# --------------------------------------------------
# 4. CALCULATE FINANCIAL TCO
# --------------------------------------------------

international_metrics = calculate_supplier_metrics(
    international
)

regional_metrics = calculate_supplier_metrics(
    regional
)


# --------------------------------------------------
# 5. SELECT EMISSION FACTOR
# --------------------------------------------------

transport_mode = "heavy_truck"

emission_factor = emission_factors.loc[
    emission_factors["transport_mode"] == transport_mode,
    "emission_factor_g_per_tkm"
].iloc[0]


# --------------------------------------------------
# 6. SELECT ENVIRONMENTAL VALUATION
# --------------------------------------------------

valuation_rate = environmental_rates.loc[
    environmental_rates["valuation_method"]
    == "UBA_1_percent_time_preference",
    "eur_per_tonne_co2e"
].iloc[0]


# --------------------------------------------------
# 7. CALCULATE CO2 EMISSIONS
# --------------------------------------------------

def calculate_supplier_environment(supplier):

    emissions = calculate_transport_emissions(

        annual_demand_tonnes=float(
            supplier["annual_demand_tonnes"]
        ),

        distance_km=float(
            supplier["road_distance_km"]
        ),

        emission_factor_g_per_tkm=float(
            emission_factor
        )
    )

    environmental_cost = calculate_environmental_cost(

        emissions["annual_emissions_tonnes_co2e"],

        float(valuation_rate)
    )

    return {
        "annual_emissions_tonnes": (
            emissions["annual_emissions_tonnes_co2e"]
        ),

        "environmental_cost_eur": environmental_cost
    }


international_environment = (
    calculate_supplier_environment(international)
)

regional_environment = (
    calculate_supplier_environment(regional)
)


# --------------------------------------------------
# 8. CREATE COMPARISON TABLE
# --------------------------------------------------

results = [

    {
        "supplier": international["supplier_name"],
        "supplier_type": "International",

        "road_distance_km": international["road_distance_km"],

        "purchase_price_eur_per_tonne":
            international["unit_price_eur_per_tonne"],

        "financial_tco_eur":
            international_metrics["financial_tco_eur"],

        "inventory_value_eur":
            international_metrics["average_inventory_value_eur"],

        "annual_emissions_tonnes":
            international_environment["annual_emissions_tonnes"],

        "environmental_cost_eur":
            international_environment["environmental_cost_eur"],

        "geography_source": "SYNTHETIC"

    },

    {
        "supplier": regional["supplier_name"],
        "supplier_type": "Regional",

        "road_distance_km": regional["road_distance_km"],

        "purchase_price_eur_per_tonne":
            regional["unit_price_eur_per_tonne"],

        "financial_tco_eur":
            regional_metrics["financial_tco_eur"],

        "inventory_value_eur":
            regional_metrics["average_inventory_value_eur"],

        "annual_emissions_tonnes":
            regional_environment["annual_emissions_tonnes"],

        "environmental_cost_eur":
            regional_environment["environmental_cost_eur"],

        "geography_source": "LIVE OSM + ORS"

    }

]

results_df = pd.DataFrame(results)


# --------------------------------------------------
# 9. DISPLAY RESULTS
# --------------------------------------------------

print("\n===== LIVE REGIONAL PROCUREMENT COMPARISON =====\n")

print(results_df.round(2).to_string(index=False))

financial_difference = (
    international_metrics["financial_tco_eur"]
    - regional_metrics["financial_tco_eur"]
)

carbon_saving = (
    international_environment["annual_emissions_tonnes"]
    - regional_environment["annual_emissions_tonnes"]
)

carbon_reduction_percent = (
    carbon_saving
    / international_environment["annual_emissions_tonnes"]
    * 100
    if international_environment["annual_emissions_tonnes"] > 0
    else 0
)

print("\n===== BUSINESS INSIGHTS =====\n")

if financial_difference > 0:
    print("Regional supplier has lower financial TCO.")
    print("Annual estimated saving: €", round(financial_difference, 2))

else:
    print("International supplier has lower financial TCO.")
    print("Annual estimated difference: €", round(abs(financial_difference), 2))

print(
    "Annual CO2 reduction:",
    round(carbon_saving, 3),
    "tonnes"
)

print(
    "Percentage CO2 reduction:",
    round(carbon_reduction_percent, 2),
    "%"
)


# --------------------------------------------------
# 10. SAVE RESULTS
# --------------------------------------------------

results_df.to_csv(
    "outputs/live_geography_demo_comparison.csv",
    index=False
)

print(
    "\nSaved: outputs/live_geography_demo_comparison.csv"
)

print(
    "\nGeographical attribution: © OpenStreetMap contributors"
)