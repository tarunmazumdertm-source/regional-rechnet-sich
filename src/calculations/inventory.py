def calculate_inventory_metrics(
    annual_demand_tonnes,
    unit_price_eur_per_tonne,
    average_stock_days,
    annual_holding_rate
):
    """
    Calculate average inventory quantity, inventory value,
    and annual inventory holding cost.

    Holding rate must be provided as a decimal.
    Example: 15% = 0.15
    """

    values = {
        "annual_demand_tonnes": annual_demand_tonnes,
        "unit_price_eur_per_tonne": unit_price_eur_per_tonne,
        "average_stock_days": average_stock_days,
        "annual_holding_rate": annual_holding_rate
    }

    for name, value in values.items():
        if not isinstance(value, (int, float)):
            raise ValueError(f"{name} must be numeric.")
        if value < 0:
            raise ValueError(f"{name} cannot be negative.")

    if annual_holding_rate > 1:
        raise ValueError("Holding rate must be between 0 and 1.")

    if average_stock_days > 365:
        raise ValueError("Average stock days cannot exceed 365.")

    average_inventory_tonnes = (
        annual_demand_tonnes * average_stock_days / 365
    )

    average_inventory_value_eur = (
        average_inventory_tonnes * unit_price_eur_per_tonne
    )

    annual_holding_cost_eur = (
        average_inventory_value_eur * annual_holding_rate
    )

    return {
        "average_inventory_tonnes": average_inventory_tonnes,
        "average_inventory_value_eur": average_inventory_value_eur,
        "annual_holding_cost_eur": annual_holding_cost_eur
    }