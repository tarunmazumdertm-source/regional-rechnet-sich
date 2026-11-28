from src.calculations.what_if import (
    compare_suppliers,
    run_what_if
)


international = {
    "supplier_name": "International Timber Supplier",
    "annual_demand_tonnes": 100,
    "unit_price_eur_per_tonne": 400,
    "annual_freight_cost_eur": 3000,
    "average_stock_days": 55,
    "annual_holding_rate": 0.15
}

regional = {
    "supplier_name": "Regional Sawmill",
    "annual_demand_tonnes": 100,
    "unit_price_eur_per_tonne": 420,
    "annual_freight_cost_eur": 400,
    "average_stock_days": 15,
    "annual_holding_rate": 0.15
}


def test_regional_supplier_wins_baseline():

    result = compare_suppliers(
        international,
        regional
    )

    assert result["lower_cost_supplier"] == "Regional Sawmill"


def test_recommendation_changes_when_price_increases():

    result = run_what_if(
        international,
        regional,
        regional_changes={
            "unit_price_eur_per_tonne": 440
        }
    )

    assert result["baseline"]["lower_cost_supplier"] == "Regional Sawmill"

    assert result["simulated"]["lower_cost_supplier"] == (
        "International Timber Supplier"
    )

    assert result["decision_changed"] is True


def test_original_supplier_data_remains_unchanged():

    original_price = regional["unit_price_eur_per_tonne"]

    run_what_if(
        international,
        regional,
        regional_changes={
            "unit_price_eur_per_tonne": 440
        }
    )

    assert regional["unit_price_eur_per_tonne"] == original_price