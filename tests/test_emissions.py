import pytest

from src.calculations.emissions import (
    calculate_transport_emissions,
    calculate_environmental_cost
)


def test_transport_emissions():

    result = calculate_transport_emissions(
        annual_demand_tonnes=100,
        distance_km=700,
        emission_factor_g_per_tkm=101
    )

    assert result["transport_activity_tonne_km"] == 70000

    assert result["annual_emissions_tonnes_co2e"] == pytest.approx(
        7.07
    )


def test_environmental_cost():

    result = calculate_environmental_cost(
        emissions_tonnes_co2e=7.07,
        valuation_eur_per_tonne=350
    )

    assert result == pytest.approx(2474.50)


def test_negative_distance():

    with pytest.raises(ValueError):

        calculate_transport_emissions(
            annual_demand_tonnes=100,
            distance_km=-700,
            emission_factor_g_per_tkm=101
        )