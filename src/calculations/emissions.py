def calculate_transport_emissions(
    annual_demand_tonnes,
    distance_km,
    emission_factor_g_per_tkm
):
    """
    Calculate annual transportation-related CO2e emissions.

    Units:
    Demand: tonnes
    Distance: km
    Emission factor: grams CO2e per tonne-km
    """

    inputs = {
        "annual_demand_tonnes": annual_demand_tonnes,
        "distance_km": distance_km,
        "emission_factor_g_per_tkm": emission_factor_g_per_tkm
    }

    for name, value in inputs.items():
        if not isinstance(value, (int, float)):
            raise ValueError(f"{name} must be numeric.")

        if value < 0:
            raise ValueError(f"{name} cannot be negative.")

    tonne_km = annual_demand_tonnes * distance_km

    emissions_grams = (
        tonne_km * emission_factor_g_per_tkm
    )

    emissions_kg = emissions_grams / 1000

    emissions_tonnes = emissions_grams / 1_000_000

    return {
        "transport_activity_tonne_km": tonne_km,
        "annual_emissions_kg_co2e": emissions_kg,
        "annual_emissions_tonnes_co2e": emissions_tonnes
    }


def calculate_environmental_cost(
    emissions_tonnes_co2e,
    valuation_eur_per_tonne
):
    """
    Convert CO2e emissions into estimated environmental cost.

    This is an environmental valuation, not an actual
    procurement expense or supplier invoice.
    """

    if emissions_tonnes_co2e < 0:
        raise ValueError("Emissions cannot be negative.")

    if valuation_eur_per_tonne < 0:
        raise ValueError("Valuation rate cannot be negative.")

    return emissions_tonnes_co2e * valuation_eur_per_tonne