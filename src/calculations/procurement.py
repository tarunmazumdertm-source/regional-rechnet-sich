def calculate_purchase_cost(
    annual_demand_tonnes,
    unit_price_eur_per_tonne
):
    """Calculate annual material purchase expenditure."""

    if annual_demand_tonnes < 0 or unit_price_eur_per_tonne < 0:
        raise ValueError("Demand and price cannot be negative.")

    return annual_demand_tonnes * unit_price_eur_per_tonne


def calculate_financial_tco(
    purchase_cost_eur,
    annual_freight_cost_eur,
    annual_holding_cost_eur,
    other_direct_costs_eur=0.0
):
    """
    Calculate simplified annual financial TCO-Lite.

    Environmental damage costs are deliberately excluded.
    """

    costs = {
        "purchase_cost_eur": purchase_cost_eur,
        "freight_cost_eur": annual_freight_cost_eur,
        "holding_cost_eur": annual_holding_cost_eur,
        "other_direct_costs_eur": other_direct_costs_eur
    }

    for name, value in costs.items():
        if value < 0:
            raise ValueError(f"{name} cannot be negative.")

    return sum(costs.values())