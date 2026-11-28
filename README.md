# Regional Rechnet Sich

**Beyond Purchase Price. Smarter Procurement Decisions.**

Regional Rechnet Sich is a procurement decision-support prototype for small and medium-sized enterprises (SMEs). It helps buyers compare an existing supplier with a potential regional alternative using a broader view of purchasing costs, inventory investment, delivery distance and transportation-related environmental impact.

> **Try the demo:** [regional-rechnet-sich-demo.streamlit.app](https://regional-rechnet-sich-demo.streamlit.app/)
>
> **Source code:** [github.com/tarunmazumdertm-source/regional-rechnet-sich](https://github.com/tarunmazumdertm-source/regional-rechnet-sich)

Access to the hosted demo may be restricted to invited viewers, depending on the app's sharing settings.

## 1. The business problem

Supplier decisions are often made by comparing product prices. However, the purchase price alone does not show the full cost of acquiring and holding materials. Freight expenses, inventory holding costs and working capital tied up in stock can change which supplier is more economical.

Regional sourcing may offer shorter road distances and more flexible replenishment, but it does not automatically produce the lowest total cost. The right choice depends on the supplier's price, delivery conditions and the buyer's operating assumptions.

**The central question:** Is the supplier with the lowest purchase price also the supplier with the lowest estimated procurement cost?

## 2. What the application does

The prototype compares an international supplier with a potential regional supplier. It combines supplier-location information with a configurable financial model and a separate environmental-impact view.

Current features include:

- **Supplier discovery:** Finds mapped sawmills around a selected company location using OpenStreetMap data queried through the Overpass API.
- **Road routing:** Calculates road distances and estimated driving durations to regional supplier candidates using OpenRouteService.
- **Financial TCO-Lite:** Estimates annual purchase expenditure, freight cost and inventory holding cost.
- **Inventory visibility:** Estimates average inventory quantity and the value of working capital tied up in stock.
- **Transportation emissions:** Estimates annual transport-related CO₂-equivalent emissions using a tonne-kilometre method and a selected emission factor.
- **Environmental valuation:** Converts estimated transport emissions into a separate monetary environmental value. This value is not added to the company's financial TCO.
- **Break-even regional price:** Estimates the maximum regional unit price at which the regional supplier remains financially competitive against the international option, under the selected assumptions.
- **What-If simulator:** Lets users change selected prices and inventory assumptions and see whether the financially preferred supplier changes.
- **Interactive dashboard:** Presents supplier inputs, financial comparison, sustainability results, break-even analysis and scenario simulation in Streamlit.

## 3. How the comparison works

### Financial TCO-Lite

The current simplified annual financial model is:

```text
Financial TCO-Lite = Annual Purchase Cost
                   + Annual Freight Cost
                   + Annual Inventory Holding Cost
                   + Other Direct Costs (where provided)
```

The main calculations are:

```text
Annual Purchase Cost = Annual Demand × Unit Purchase Price

Average Inventory Quantity = Annual Demand × Average Stock Days / 365

Average Inventory Value = Average Inventory Quantity × Unit Purchase Price

Annual Inventory Holding Cost = Average Inventory Value × Annual Holding Rate
```

Average inventory value is shown as a working-capital measure. It is not added again as an annual expense in the TCO calculation.

### Transportation emissions

The prototype estimates transportation emissions using:

```text
Annual CO₂e (tonnes) =
    Annual Transport Quantity (tonnes)
    × Transport Distance (km)
    × Emission Factor (g CO₂e / tonne-km)
    / 1,000,000
```

The estimated environmental value is calculated separately:

```text
Environmental Value (€) = Annual CO₂e (tonnes) × Selected Valuation Rate (€/tonne CO₂e)
```

This environmental valuation represents an estimated societal damage value. It is **not** necessarily a tax, supplier charge or cash expense paid by the company.

### Regional break-even price

The break-even calculator solves for the regional purchase price at which the two suppliers have the same financial TCO-Lite. It includes the effect of the regional unit price on the estimated inventory holding cost. Environmental valuation is excluded from this financial break-even calculation.

## 4. Data sources and data status

| Source | Use in the prototype | Data status |
|---|---|---|
| [OpenStreetMap](https://www.openstreetmap.org/) and [Overpass API](https://overpass-api.de/) | Discover mapped sawmills and retrieve available names, tags, coordinates and contact details | Live geographic records; coverage and completeness vary |
| [OpenRouteService](https://openrouteservice.org/) / HeiGIT | Calculate regional road distances and estimated driving durations | Live route results saved to the project outputs |
| Umweltbundesamt (UBA) reference material | Provides a basis for transport-emission factors and environmental-cost references | Reference values stored locally; verify source year and category before non-demo use |
| Synthetic CSV data | Supplier prices, freight costs, annual demand, stock days and holding-rate assumptions | Demo assumptions; not real supplier quotations |

### Important distinction

The demo uses a **hybrid dataset**:

- Regional supplier names, mapped coordinates and road routes are retrieved from OpenStreetMap and OpenRouteService.
- Supplier prices, freight expenses, annual demand and inventory assumptions are synthetic demonstration inputs.
- The international supplier distance in the current sample scenario is also synthetic.
- Emission factors and environmental valuation rates are stored in local reference CSV files and must be checked against the selected source, year and methodology before being used for a real procurement decision.

OSM records identify potential suppliers; they do not confirm current trading status, product specifications, available quantity, prices or willingness to supply. Those details must be checked with the supplier.

## 5. Technology stack

- **Language:** Python
- **Application:** Streamlit
- **Data processing:** Pandas, NumPy
- **Visualisation:** Plotly, Streamlit charts and PyDeck
- **Supplier discovery:** OpenStreetMap and Overpass API
- **Routing:** OpenRouteService Python client / HeiGIT API
- **Configuration:** python-dotenv
- **Testing:** pytest
- **Data storage for the prototype:** CSV files and generated local output files

## 6. Project structure

```text
regional-rechnet-sich/
│
├── app.py
├── requirements.txt
├── README.md
├── pytest.ini
├── .env.example
├── .gitignore
│
├── data/
│   ├── demo/
│   │   ├── supplier_inputs.csv
│   │   └── README.md
│   └── reference/
│       ├── emission_factors.csv
│       └── environmental_cost_rates.csv
│
├── src/
│   ├── data_sources/
│   │   ├── osm_sawmills.py
│   │   └── ors_routes.py
│   ├── calculations/
│   │   ├── procurement.py
│   │   ├── inventory.py
│   │   ├── emissions.py
│   │   ├── breakeven.py
│   │   └── what_if.py
│   └── utils/
│       ├── validation.py
│       └── config.py
│
├── tests/
│   ├── test_emissions.py
│   ├── test_breakeven.py
│   └── test_what_if.py
│
├── outputs/
│   ├── osm_sawmills.csv
│   ├── osm_sawmills_with_routes.csv
│   ├── tco_preview.csv
│   ├── emissions_preview.csv
│   ├── breakeven_preview.csv
│   └── live_geography_demo_comparison.csv
│
├── demo_live_supplier_comparison.py
└── test_ors_integration.py
```

Some folders may contain additional local files as development continues. Generated outputs can be recreated by running the data-discovery and routing steps.

## 7. Run the application locally

### Prerequisites

- Python 3.12 recommended
- Conda or Python virtual environment
- Git
- An OpenRouteService API key if you want to refresh road-route results

### 1. Clone the repository

```bash
git clone https://github.com/tarunmazumdertm-source/regional-rechnet-sich.git
cd regional-rechnet-sich
```

If the repository is private, your GitHub account must have access.

### 2. Create and activate an environment

Using Conda:

```bash
conda create -n regional-rechnet-sich python=3.12 -y
conda activate regional-rechnet-sich
```

### 3. Install dependencies

```bash
python -m pip install -r requirements.txt
```

### 4. Configure the OpenRouteService API key

Copy `.env.example` to `.env` and add your own API key:

```text
ORS_API_KEY=your_api_key_here
```

Keep `.env` private. It is excluded from Git by `.gitignore`; never commit API keys or other secrets.

### 5. Refresh regional supplier discovery (optional)

The following example searches for mapped sawmills within 30 km of the demo coordinates used for Furtwangen:

```bash
python - <<'PY'
from src.data_sources.osm_sawmills import find_nearby_sawmills

suppliers = find_nearby_sawmills(
    latitude=48.051,
    longitude=8.207,
    radius_km=30
)

suppliers.to_csv("outputs/osm_sawmills.csv", index=False)
print(suppliers.head(10).to_string(index=False))
PY
```

These coordinates are demonstration coordinates. Replace them with the buyer's actual business coordinates when configuring another location.

### 6. Refresh road routes (optional)

With `.env` configured and supplier discovery results saved, run:

```bash
python test_ors_integration.py
```

This writes `outputs/osm_sawmills_with_routes.csv`, which the Streamlit dashboard reads.

### 7. Start the dashboard

```bash
streamlit run app.py
```

Open the local URL printed by Streamlit, usually `http://localhost:8501`.

## 8. Run automated tests

From the repository root:

```bash
python -m pytest tests/ -v
```

The current test suite contains tests for transportation-emission calculations, environmental valuation, break-even price calculations and What-If behaviour. Test coverage will expand as the prototype develops.

## 9. Current limitations and assumptions

This application is a prototype and should not be treated as a production procurement or accounting system.

1. **Supplier verification:** OpenStreetMap data can be incomplete or out of date. Confirm each supplier's identity, operating status, product range, capacity and commercial terms independently.
2. **Commercial inputs:** Supplier prices, freight costs, annual demand, stock days and holding rates in the sample scenarios are synthetic. Replace them with verified company or supplier data for a real analysis.
3. **Transport scope:** The initial emissions model applies a selected tonne-kilometre factor to annual transported quantity and route distance. It does not yet model all transport legs, empty returns, vehicle utilisation, shipment consolidation or product life-cycle emissions.
4. **International routes:** The current international distance in the sample comparison is synthetic. International sea, rail and multi-leg transport require appropriate route distances and mode-specific emission factors.
5. **Inventory estimate:** Average inventory is estimated using annual demand and average stock days. A detailed inventory model would also consider order quantities, replenishment frequency, demand variability and safety stock.
6. **Freight costs:** Road distance and driving time do not determine actual freight charges. Use supplier quotations or an agreed, documented freight-cost model.
7. **Environmental valuation:** The environmental value is shown separately from financial TCO and should not be described as a direct company cost unless it is an actual charge applicable to that company.
8. **Route estimates:** OpenRouteService driving durations are route estimates, not supplier delivery lead times or guaranteed travel times.

## 10. Responsible use and attribution

- Map and supplier data are sourced from OpenStreetMap. Attribute the data as **© OpenStreetMap contributors** and follow the [OpenStreetMap copyright and licence guidance](https://www.openstreetmap.org/copyright).
- Routing is provided through OpenRouteService / HeiGIT. Follow the service's current [terms and usage policies](https://openrouteservice.org/).
- Check the applicable UBA publication, year, transport category and methodology before using reference values in business reporting.
- Do not publish API keys, private supplier quotations or confidential company data in the repository.

## 11. Future development

Potential next steps include:

- A more detailed supplier profile and verification workflow.
- Buyer-entered or quotation-based supplier prices, lead times and minimum order quantities.
- More complete inventory and safety-stock modelling.
- Better freight-cost estimation based on shipment and transport assumptions.
- International multi-leg route and emissions modelling.
- Exportable procurement comparison reports.
- AI-assisted quotation extraction, with human review of extracted values.
- Additional materials and supplier categories beyond sawmills.
- ERP and procurement-system integration.

## 12. Feedback

You can explore the hosted demo using the link at the top of this README. For questions, suggestions or issues, use the repository's GitHub Issues page if you have access.

---

**Regional Rechnet Sich** — helping SMEs look beyond purchase price and make more informed procurement decisions.
