import pytest

from src.calculations.breakeven import (
    calculate_break_even_price
)


def test_break_even_price_s01():

    result = calculate_break_even_price(
        annual_demand_tonnes=100,
        international_financial_tco_eur=43904.109589041094,
        regional_freight_cost_eur=400,
        regional_average_stock_days=15,
        regional_holding_rate=0.15
    )

    assert result == pytest.approx(432.38, abs=0.01)


def test_zero_demand():

    with pytest.raises(ValueError):

        calculate_break_even_price(
            annual_demand_tonnes=0,
            international_financial_tco_eur=40000,
            regional_freight_cost_eur=400,
            regional_average_stock_days=15,
            regional_holding_rate=0.15
        )


def test_invalid_holding_rate():

    with pytest.raises(ValueError):

        calculate_break_even_price(
            annual_demand_tonnes=100,
            international_financial_tco_eur=40000,
            regional_freight_cost_eur=400,
            regional_average_stock_days=15,
            regional_holding_rate=1.5
        )