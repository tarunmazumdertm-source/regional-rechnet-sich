from numbers import Real


def calculate_break_even_price(
    annual_demand_tonnes,
    international_financial_tco_eur,
    regional_freight_cost_eur,
    regional_average_stock_days,
    regional_holding_rate,
    regional_other_direct_costs_eur=0.0
):
    """
    Calculate the maximum competitive regional supplier price.

    Supports standard Python and NumPy numeric values.
    """

    inputs = {
        "annual_demand_tonnes": annual_demand_tonnes,
        "international_financial_tco_eur": international_financial_tco_eur,
        "regional_freight_cost_eur": regional_freight_cost_eur,
        "regional_average_stock_days": regional_average_stock_days,
        "regional_holding_rate": regional_holding_rate,
        "regional_other_direct_costs_eur": regional_other_direct_costs_eur
    }

    for name, value in inputs.items():

        if isinstance(value, bool) or not isinstance(value, Real):
            raise ValueError(f"{name} must be numeric.")

        if value < 0:
            raise ValueError(f"{name} cannot be negative.")

    if annual_demand_tonnes <= 0:
        raise ValueError("Annual demand must be greater than zero.")

    if regional_average_stock_days > 365:
        raise ValueError("Stock days cannot exceed 365.")

    if regional_holding_rate > 1:
        raise ValueError("Holding rate must be between 0 and 1.")

    inventory_price_multiplier = (
        1 + (
            regional_average_stock_days / 365
        ) * regional_holding_rate
    )

    available_purchase_budget = (
        international_financial_tco_eur
        - regional_freight_cost_eur
        - regional_other_direct_costs_eur
    )

    break_even_price = (
        available_purchase_budget
        / (
            annual_demand_tonnes
            * inventory_price_multiplier
        )
    )

    return break_even_price