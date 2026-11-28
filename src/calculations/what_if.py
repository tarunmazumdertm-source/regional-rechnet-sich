from src.calculations.inventory import calculate_inventory_metrics
from src.calculations.procurement import (
    calculate_purchase_cost,
    calculate_financial_tco
)


def calculate_supplier_metrics(supplier):
    """
    Calculate financial procurement metrics for one supplier.
    """

    demand = float(supplier["annual_demand_tonnes"])
    price = float(supplier["unit_price_eur_per_tonne"])
    freight = float(supplier["annual_freight_cost_eur"])
    stock_days = float(supplier["average_stock_days"])
    holding_rate = float(supplier["annual_holding_rate"])

    purchase_cost = calculate_purchase_cost(
        demand,
        price
    )

    inventory = calculate_inventory_metrics(
        demand,
        price,
        stock_days,
        holding_rate
    )

    total_tco = calculate_financial_tco(
        purchase_cost,
        freight,
        inventory["annual_holding_cost_eur"],
        float(supplier.get("other_direct_costs_eur", 0))
    )

    return {
        "purchase_cost_eur": purchase_cost,
        "freight_cost_eur": freight,
        "average_inventory_value_eur":
            inventory["average_inventory_value_eur"],
        "holding_cost_eur":
            inventory["annual_holding_cost_eur"],
        "financial_tco_eur": total_tco
    }


def compare_suppliers(international, regional):
    """
    Compare two suppliers using financial TCO-Lite.
    """

    international_metrics = calculate_supplier_metrics(
        international
    )

    regional_metrics = calculate_supplier_metrics(
        regional
    )

    difference = (
        regional_metrics["financial_tco_eur"]
        - international_metrics["financial_tco_eur"]
    )

    if difference < -0.000001:
        winner = regional["supplier_name"]
        savings = -difference

    elif difference > 0.000001:
        winner = international["supplier_name"]
        savings = difference

    else:
        winner = "Equal financial cost"
        savings = 0.0

    return {
        "international_supplier": international["supplier_name"],
        "regional_supplier": regional["supplier_name"],
        "international_metrics": international_metrics,
        "regional_metrics": regional_metrics,
        "cost_difference_eur": difference,
        "lower_cost_supplier": winner,
        "saving_vs_other_option_eur": savings
    }


def run_what_if(
    international,
    regional,
    international_changes=None,
    regional_changes=None
):
    """
    Compare the original supplier situation with a modified
    scenario.

    Supported changes:
    - unit_price_eur_per_tonne
    - annual_freight_cost_eur
    - average_stock_days
    - annual_holding_rate

    Original supplier dictionaries remain unchanged.
    """

    allowed_changes = {
        "unit_price_eur_per_tonne",
        "annual_freight_cost_eur",
        "average_stock_days",
        "annual_holding_rate"
    }

    def apply_changes(supplier, changes):
        updated = supplier.copy()

        if changes:
            unknown = set(changes) - allowed_changes

            if unknown:
                raise ValueError(
                    f"Unsupported changes: {unknown}"
                )

            updated.update(changes)

        return updated

    # Original situation
    baseline = compare_suppliers(
        international,
        regional
    )

    # Modified situation
    updated_international = apply_changes(
        international,
        international_changes
    )

    updated_regional = apply_changes(
        regional,
        regional_changes
    )

    simulated = compare_suppliers(
        updated_international,
        updated_regional
    )

    return {
        "baseline": baseline,
        "simulated": simulated,
        "decision_changed": (
            baseline["lower_cost_supplier"]
            != simulated["lower_cost_supplier"]
        )
    }