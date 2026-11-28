
import plotly.express as px
from pathlib import Path
import pydeck as pdk

import pandas as pd
import streamlit as st

from src.calculations.what_if import (
    calculate_supplier_metrics,
    run_what_if
)

from src.calculations.emissions import (
    calculate_transport_emissions,
    calculate_environmental_cost
)

from src.calculations.breakeven import (
    calculate_break_even_price
)


# =====================================================
# 1. APPLICATION CONFIGURATION
# =====================================================

BASE_DIR = Path(__file__).resolve().parent

st.set_page_config(
    page_title="Regional Rechnet Sich",
    page_icon="🌱",
    layout="wide"
)


# =====================================================
# 2. LOAD DATASETS
# =====================================================

@st.cache_data
def load_csv(file_path):
    return pd.read_csv(BASE_DIR / file_path)


try:
    suppliers = load_csv("data/demo/supplier_inputs.csv")

    routes = load_csv("outputs/osm_sawmills_with_routes.csv")

    emission_factors = load_csv(
        "data/reference/emission_factors.csv"
    )

    environmental_rates = load_csv(
        "data/reference/environmental_cost_rates.csv"
    )

except FileNotFoundError as error:
    st.error(f"Required data file not found: {error}")
    st.stop()


# =====================================================
# 3. HEADER
# =====================================================

st.title("🌱 Regional Rechnet Sich")

st.subheader(
    "Beyond Purchase Price. Smarter Procurement Decisions."
)

st.caption(
    "A data-driven procurement decision-support application for SMEs."
)

st.divider()


# =====================================================
# 4. SIDEBAR - SCENARIO SELECTION
# =====================================================

st.sidebar.header("Procurement Configuration")

scenario_options = (
    suppliers[["scenario_id", "scenario_name"]]
    .drop_duplicates()
)

scenario_names = dict(
    zip(
        scenario_options["scenario_id"],
        scenario_options["scenario_name"]
    )
)

selected_scenario = st.sidebar.selectbox(
    "Select demo scenario",
    scenario_options["scenario_id"].tolist(),
    format_func=lambda x: f"{x} - {scenario_names[x]}",
    key="scenario_selection"
)

scenario_data = suppliers[
    suppliers["scenario_id"] == selected_scenario
]

international_row = scenario_data[
    scenario_data["supplier_type"] == "International"
].iloc[0]

regional_template = scenario_data[
    scenario_data["supplier_type"] == "Regional"
].iloc[0]


# =====================================================
# 5. REGIONAL SUPPLIER SELECTION
# =====================================================

route_candidates = routes[
    (routes["route_status"] == "ROUTE_FOUND")
    & routes["supplier_name"].notna()
    & routes["road_distance_km"].notna()
].copy()

if route_candidates.empty:
    st.error("No regional supplier routes available.")
    st.stop()

route_candidates["route_option"] = (
    route_candidates["supplier_name"].astype(str)
    + " | "
    + route_candidates["osm_type"].astype(str)
    + ":"
    + route_candidates["osm_id"].astype(str)
)

selected_route_option = st.sidebar.selectbox(
    "Select regional supplier",
    route_candidates["route_option"].tolist(),
    key="regional_supplier_selection"
)

selected_route = route_candidates[
    route_candidates["route_option"] == selected_route_option
].iloc[0]


# =====================================================
# 6. BUSINESS REQUIREMENTS
# =====================================================

st.sidebar.divider()
st.sidebar.subheader("Business Requirements")

annual_demand = st.sidebar.number_input(
    "Annual demand (tonnes)",
    min_value=1.0,
    value=float(international_row["annual_demand_tonnes"]),
    step=1.0,
    key="annual_demand"
)


# =====================================================
# 7. INTERNATIONAL SUPPLIER INPUTS
# =====================================================

st.sidebar.divider()
st.sidebar.subheader("International Supplier")

international_price = st.sidebar.number_input(
    "Purchase price (€/tonne)",
    min_value=0.0,
    value=float(international_row["unit_price_eur_per_tonne"]),
    step=5.0,
    key="international_price"
)

international_freight = st.sidebar.number_input(
    "Annual freight cost (€)",
    min_value=0.0,
    value=float(international_row["annual_freight_cost_eur"]),
    step=100.0,
    key="international_freight"
)

international_stock = st.sidebar.number_input(
    "Average stock days",
    min_value=0,
    max_value=365,
    value=int(international_row["average_stock_days"]),
    key="international_stock"
)

international_holding_percent = st.sidebar.number_input(
    "Inventory holding rate (%)",
    min_value=0.0,
    max_value=100.0,
    value=float(international_row["annual_holding_rate"]) * 100,
    step=1.0,
    key="international_holding_rate"
)


# =====================================================
# 8. REGIONAL SUPPLIER INPUTS
# =====================================================

st.sidebar.divider()
st.sidebar.subheader("Regional Supplier")

regional_price = st.sidebar.number_input(
    "Purchase price (€/tonne)",
    min_value=0.0,
    value=float(regional_template["unit_price_eur_per_tonne"]),
    step=5.0,
    key="regional_price"
)

regional_freight = st.sidebar.number_input(
    "Annual freight cost (€)",
    min_value=0.0,
    value=float(regional_template["annual_freight_cost_eur"]),
    step=100.0,
    key="regional_freight"
)

regional_stock = st.sidebar.number_input(
    "Average stock days",
    min_value=0,
    max_value=365,
    value=int(regional_template["average_stock_days"]),
    key="regional_stock"
)

regional_holding_percent = st.sidebar.number_input(
    "Inventory holding rate (%)",
    min_value=0.0,
    max_value=100.0,
    value=float(regional_template["annual_holding_rate"]) * 100,
    step=1.0,
    key="regional_holding_rate"
)


# =====================================================
# 9. PREPARE SUPPLIER RECORDS
# =====================================================

international = international_row.to_dict()

international.update({
    "annual_demand_tonnes": annual_demand,
    "unit_price_eur_per_tonne": international_price,
    "annual_freight_cost_eur": international_freight,
    "average_stock_days": international_stock,
    "annual_holding_rate": international_holding_percent / 100
})

regional = regional_template.to_dict()

regional.update({
    "supplier_name": selected_route["supplier_name"],
    "annual_demand_tonnes": annual_demand,
    "unit_price_eur_per_tonne": regional_price,
    "annual_freight_cost_eur": regional_freight,
    "average_stock_days": regional_stock,
    "annual_holding_rate": regional_holding_percent / 100,
    "road_distance_km": float(selected_route["road_distance_km"])
})

international["other_direct_costs_eur"] = 0.0
regional["other_direct_costs_eur"] = 0.0


# =====================================================
# 10. FINANCIAL TCO CALCULATION
# =====================================================

international_metrics = calculate_supplier_metrics(international)
regional_metrics = calculate_supplier_metrics(regional)

international_tco = international_metrics["financial_tco_eur"]
regional_tco = regional_metrics["financial_tco_eur"]

financial_difference = international_tco - regional_tco


# =====================================================
# 11. ENVIRONMENTAL CALCULATION
# =====================================================

transport_mode = international["transport_mode"]

factor_row = emission_factors[
    emission_factors["transport_mode"] == transport_mode
]

if factor_row.empty:
    st.error("Emission factor not found.")
    st.stop()

emission_factor = float(
    factor_row.iloc[0]["emission_factor_g_per_tkm"]
)

valuation_method = st.sidebar.selectbox(
    "Environmental valuation method",
    environmental_rates["valuation_method"].tolist(),
    key="valuation_method"
)

valuation_rate = float(
    environmental_rates.loc[
        environmental_rates["valuation_method"] == valuation_method,
        "eur_per_tonne_co2e"
    ].iloc[0]
)


def calculate_environment(supplier):

    emissions = calculate_transport_emissions(
        annual_demand_tonnes=supplier["annual_demand_tonnes"],
        distance_km=supplier["road_distance_km"],
        emission_factor_g_per_tkm=emission_factor
    )

    environmental_cost = calculate_environmental_cost(
        emissions["annual_emissions_tonnes_co2e"],
        valuation_rate
    )

    return {
        "emissions": emissions["annual_emissions_tonnes_co2e"],
        "environmental_cost": environmental_cost
    }


international_environment = calculate_environment(international)
regional_environment = calculate_environment(regional)

carbon_saving = (
    international_environment["emissions"]
    - regional_environment["emissions"]
)

carbon_reduction_percent = (
    carbon_saving / international_environment["emissions"] * 100
    if international_environment["emissions"] > 0 else 0
)

# =====================================================
# SUPPLIER MAP DATA
# =====================================================

company_location = pd.DataFrame([{
    "longitude": 8.207,
    "latitude": 48.051,
    "name": "Carpentry Company"
}])

map_suppliers = route_candidates.copy()

map_suppliers["selected"] = (
    map_suppliers["route_option"] == selected_route_option
)

other_suppliers = map_suppliers[
    ~map_suppliers["selected"]
]

selected_supplier = map_suppliers[
    map_suppliers["selected"]
]

# =====================================================
# 12. MAIN DASHBOARD
# =====================================================

st.header("Procurement Overview")

col1, col2, col3, col4 = st.columns(4)

col1.metric("International TCO", f"€{international_tco:,.2f}")
col2.metric("Regional TCO", f"€{regional_tco:,.2f}")
col3.metric(
    "Regional road distance",
    f"{regional['road_distance_km']:.2f} km"
)
col4.metric("Annual CO₂ reduction", f"{carbon_reduction_percent:.2f}%")

if financial_difference > 0.01:
    st.success(
        f"Regional supplier offers estimated annual financial savings "
        f"of €{financial_difference:,.2f}."
    )
elif financial_difference < -0.01:
    st.info(
        f"International supplier is financially cheaper by "
        f"€{abs(financial_difference):,.2f}."
    )
else:
    st.info("Both suppliers have approximately equal financial TCO.")

st.divider()


# =====================================================
# 13. DASHBOARD TABS
# =====================================================

tab1, tab2, tab3, tab4, tab5 = st.tabs([
    "Financial Comparison",
    "Sustainability",
    "Break-Even Analysis",
    "What-If Simulator",
    "Supplier Map"
])


# TAB 1 - FINANCIAL COMPARISON

with tab1:

    st.subheader("Total Cost of Procurement")

    financial_data = pd.DataFrame({
        "International": [
            international_metrics["purchase_cost_eur"],
            international_metrics["freight_cost_eur"],
            international_metrics["holding_cost_eur"]
        ],
        "Regional": [
            regional_metrics["purchase_cost_eur"],
            regional_metrics["freight_cost_eur"],
            regional_metrics["holding_cost_eur"]
        ]
    }, index=[
        "Purchase Cost",
        "Transportation Cost",
        "Inventory Holding Cost"
    ])

    #st.bar_chart(financial_data)
    # Convert financial data into long format
    chart_data = (
    financial_data
    .rename_axis("Cost Component")
    .reset_index()
    .melt(
        id_vars="Cost Component",
        var_name="Supplier",
        value_name="Annual Cost (€)"
    )
)

# Create grouped bar chart
    fig = px.bar(
    chart_data,
    x="Cost Component",
    y="Annual Cost (€)",
    color="Supplier",
    barmode="group",
    text="Annual Cost (€)",
    category_orders={
        "Cost Component": [
            "Purchase Cost",
            "Transportation Cost",
            "Inventory Holding Cost"
        ]
    },
    title="Annual Procurement Cost Breakdown"
)

fig.update_traces(
    texttemplate="€%{y:,.0f}",
    textposition="outside",
    cliponaxis=False
)

fig.update_layout(
    height=450,
    xaxis_title="",
    yaxis_title="Annual Cost (€)",
    legend_title="Supplier",
    bargap=0.3
)

st.subheader("Total Financial TCO Comparison")

tco_data = pd.DataFrame({
    "Supplier": [
        "International",
        "Regional"
    ],
    "Financial TCO (€)": [
        international_tco,
        regional_tco
    ]
})

tco_fig = px.bar(
    tco_data,
    x="Supplier",
    y="Financial TCO (€)",
    color="Supplier",
    text="Financial TCO (€)",
    title="Annual Total Procurement Cost"
)

tco_fig.update_traces(
    texttemplate="€%{y:,.2f}",
    textposition="outside"
)

tco_fig.update_layout(
    showlegend=False,
    height=350,
    yaxis_title="Annual Financial TCO (€)"
)

st.plotly_chart(
    tco_fig,
    use_container_width=True
)

st.plotly_chart(
    fig,
    use_container_width=True
)
comparison = pd.DataFrame({
        "International": [
            international_metrics["purchase_cost_eur"],
            international_metrics["freight_cost_eur"],
            international_metrics["average_inventory_value_eur"],
            international_metrics["holding_cost_eur"],
            international_tco
        ],
        "Regional": [
            regional_metrics["purchase_cost_eur"],
            regional_metrics["freight_cost_eur"],
            regional_metrics["average_inventory_value_eur"],
            regional_metrics["holding_cost_eur"],
            regional_tco
        ]
    }, index=[
        "Purchase Cost (€)",
        "Freight Cost (€)",
        "Average Inventory Value (€)",
        "Inventory Holding Cost (€)",
        "Financial TCO (€)"
    ])

st.dataframe(
        comparison.style.format("€{:,.2f}"),
        use_container_width=True
    )

st.caption(
        "Average inventory value is working capital exposure. "
        "It is not added separately to annual financial TCO."
    )


# TAB 2 - SUSTAINABILITY

with tab2:

    st.subheader("Environmental Impact")

    environmental_data = pd.DataFrame({
        "Annual CO₂e (tonnes)": [
            international_environment["emissions"],
            regional_environment["emissions"]
        ],
        "Estimated Environmental Cost (€)": [
            international_environment["environmental_cost"],
            regional_environment["environmental_cost"]
        ]
    }, index=[
        "International Supplier",
        "Regional Supplier"
    ])

    st.bar_chart(
        environmental_data["Annual CO₂e (tonnes)"]
    )

    st.dataframe(
        environmental_data.style.format({
            "Annual CO₂e (tonnes)": "{:.3f}",
            "Estimated Environmental Cost (€)": "€{:,.2f}"
        }),
        use_container_width=True
    )

    st.info(
        "Environmental cost is an estimated societal damage value, "
        "not an actual procurement expense."
    )


# TAB 3 - BREAK-EVEN PRICE

with tab3:

    st.subheader("Regional Break-Even Price")

    break_even_price = calculate_break_even_price(
        annual_demand_tonnes=annual_demand,
        international_financial_tco_eur=international_tco,
        regional_freight_cost_eur=regional_freight,
        regional_average_stock_days=regional_stock,
        regional_holding_rate=regional["annual_holding_rate"],
        regional_other_direct_costs_eur=0.0
    )

    col1, col2 = st.columns(2)

    col1.metric(
        "Current regional price",
        f"€{regional_price:,.2f}/tonne"
    )

    col2.metric(
        "Break-even regional price",
        f"€{break_even_price:,.2f}/tonne"
    )

    price_headroom = break_even_price - regional_price

    if price_headroom >= 0:
        st.success(
            f"Regional supplier has price headroom of "
            f"€{price_headroom:,.2f} per tonne."
        )
    else:
        st.warning(
            f"Regional supplier needs to reduce its price by "
            f"€{abs(price_headroom):,.2f} per tonne."
        )

    st.caption(
        "Break-even calculation compares financial TCO only. "
        "Environmental costs are excluded."
    )


# TAB 4 - WHAT-IF SIMULATOR

with tab4:

    st.subheader("What-If Procurement Simulator")

    simulated_price = st.slider(
        "Change regional supplier price (€/tonne)",
        min_value=0,
        max_value=1000,
        value=int(round(regional_price)),
        step=5,
        key="simulated_price"
    )

    simulated_stock = st.slider(
        "Change regional average stock days",
        min_value=0,
        max_value=180,
        value=int(regional_stock),
        step=1,
        key="simulated_stock"
    )

    result = run_what_if(
        international,
        regional,
        regional_changes={
            "unit_price_eur_per_tonne": simulated_price,
            "average_stock_days": simulated_stock
        }
    )

    baseline = result["baseline"]
    simulated = result["simulated"]

    col1, col2 = st.columns(2)

    col1.metric(
        "Original regional TCO",
        f"€{baseline['regional_metrics']['financial_tco_eur']:,.2f}"
    )

    col2.metric(
        "Simulated regional TCO",
        f"€{simulated['regional_metrics']['financial_tco_eur']:,.2f}",
        delta=(
            simulated["regional_metrics"]["financial_tco_eur"]
            - baseline["regional_metrics"]["financial_tco_eur"]
        )
    )

    st.write("**Original decision:**", baseline["lower_cost_supplier"])
    st.write("**Simulated decision:**", simulated["lower_cost_supplier"])

    if result["decision_changed"]:
        st.warning("The purchasing recommendation has changed!")
    else:
        st.success("The purchasing recommendation remains unchanged.")

# =====================================================
# TAB 5 - REGIONAL SUPPLIER MAP
# =====================================================

with tab5:

    st.subheader("Regional Supplier Discovery")

    st.write(
        "Explore potential sawmills around the company location."
    )

    # Layer 1: Other potential suppliers
    supplier_layer = pdk.Layer(
        "ScatterplotLayer",
        data=other_suppliers,
        get_position="[longitude, latitude]",
        get_fill_color=[0, 120, 220, 180],
        get_radius=180,
        pickable=True,
        stroked=True,
        get_line_color=[255, 255, 255, 200]
    )

    # Layer 2: Selected supplier
    selected_layer = pdk.Layer(
        "ScatterplotLayer",
        data=selected_supplier,
        get_position="[longitude, latitude]",
        get_fill_color=[255, 165, 0, 230],
        get_radius=300,
        pickable=True,
        stroked=True,
        get_line_color=[50, 50, 50, 255]
    )

    # Layer 3: Company location
    company_layer = pdk.Layer(
        "ScatterplotLayer",
        data=company_location,
        get_position="[longitude, latitude]",
        get_fill_color=[220, 40, 40, 255],
        get_radius=350,
        pickable=True
    )

    # Map centre
    view = pdk.ViewState(
        latitude=48.051,
        longitude=8.207,
        zoom=9,
        pitch=0
    )

    deck = pdk.Deck(
        layers=[
            supplier_layer,
            selected_layer,
            company_layer
        ],
        initial_view_state=view,
        map_style=(
            "https://basemaps.cartocdn.com/"
            "gl/positron-gl-style/style.json"
        ),
        tooltip={
            "text": "{supplier_name}\n"
                    "Road distance: {road_distance_km} km"
        }
    )

    st.pydeck_chart(
        deck,
        use_container_width=True
    )

    st.caption(
        "Red: Company | Blue: Potential suppliers | "
        "Orange: Selected supplier"
    )

    st.dataframe(
        map_suppliers[
            [
                "supplier_name",
                "address",
                "straight_line_distance_km",
                "road_distance_km",
                "driving_duration_minutes"
            ]
        ],
        use_container_width=True,
        hide_index=True
    )

    st.caption("Geographical data © OpenStreetMap contributors.")


# =====================================================
# 14. DATA SOURCES AND ASSUMPTIONS
# =====================================================

st.divider()

with st.expander("Data sources and assumptions"):

    st.write("**Supplier discovery:** OpenStreetMap")

    st.write("**Regional road distance:** OpenRouteService")

    st.write(
        "**Purchase prices, freight and inventory assumptions:** "
        "Synthetic demonstration inputs"
    )

    st.write(
        "**International distance:** Synthetic demonstration input"
    )

    st.write(
        "**Environmental cost:** Estimated societal damage value, "
        "not a direct business expense"
    )

    st.caption("© OpenStreetMap contributors.")
