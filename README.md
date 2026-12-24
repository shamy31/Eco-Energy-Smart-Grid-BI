# Eco Energy — Smart Energy Management & Digital Twin BI

![Eco Energy Home](screenshots/01_home.jpg)

An end-to-end **Smart Energy Analytics, Optimization & Digital Twin** solution modeling **8,760 hourly intervals** of a 4-bus building microgrid (**189 kWdc Rooftop Solar PV + 139.5 kWh BESS**). Combines **SQLite**, **Python (PuLP Linear Programming & Scikit-learn ML)**, and a **6-page Dark Mode Power BI Dashboard** with an interactive 4-bus Digital Twin.

> 🔗 **[Launch Live Interactive Power BI Dashboard](https://app.powerbi.com/view?r=eyJrIjoiNThmYjAwYzMtMjY1NS00OWIxLWI4M2YtNzg1OTZmNzJlNzA2IiwidCI6IjIwODJkZTQ2LTFhZmEtNGI2NC1hNDQwLTY1NThmODBlOTg0MCIsImMiOjh9)**
> 📄 **[Full Workflow & Technical Review Report](./06_Report/Eco_Project_Workflow_and_Review_Report.md)**

## Executive Results

| Metric | Result |
| :--- | :--- |
| **Annual Base Demand** | `767.08 MWh` (`241.18 kW` Grid-Only Peak) |
| **Optimal System Size** | `189.02 kWdc` Rooftop PV + `139.48 kWh` BESS (`$150.3K` CAPEX) |
| **Year-1 Electricity Savings** | **`$47,510`** (`-51.5%` vs. Grid-Only Baseline) |
| **Peak Demand Shaving** | **`59.9%`** (`241.18 kW -> 96.70 kW` via PuLP Optimization) |
| **Solar Self-Consumption** | **`90.3%`** (`358.11K / 396.53K kWh`) |
| **25-Year Cumulative Cash Flow** | **`$1.70M`** (Simple Payback: **`3.16 Years`**) |
| **ML Forecasting Accuracy** | Load Forecast Ridge **$R^2 = 96.5\%$** (`MAE 6.06 kWh`) · PV Ensemble **$R^2 = 94.1\%$** (`MAE 4.72 kWh`) |

## Repository Structure

```text
├── 01_Raw_Original/           # Raw hourly, monthly, cash flow, and 25-year datasets
├── 02_Cleaned_Data/           # Validated CSV & Excel tables (8,760 hourly records)
├── 03_SQL/                    # SQLite schema, views, analytical queries, and eco_energy.db
├── 04_Python_Notebooks/       # ETL, K-Means clustering, ML forecasting, and PuLP LP optimization
├── 05_PowerBI_Ready/          # Star schema master workbook, DAX measures, and Dark Neon theme JSON
├── 06_Report/                 # End-to-end technical workflow & review report
└── screenshots/               # All 6 Power BI dashboard pages + Scenario comparison view
```

## Dashboard Walkthrough

### 1. Executive Overview — Financial & Scenario Impact
![Executive Overview](screenshots/02_executive_overview.jpg)

### 2. Engineering & Financial Scenario Matrix
![Scenario Comparison](screenshots/03_scenario_comparison.jpg)

### 3. Hourly & Solar Operations
![Hourly & Solar Ops](screenshots/04_hourly_solar_ops.jpg)

### 4. BESS Dispatch & Peak Shaving
![BESS & Peak Shaving](screenshots/05_bess_peak_shaving.jpg)

### 5. ML Forecasting & K-Means Operating Regimes
![ML & Forecasting](screenshots/06_ml_forecasting.jpg)

### 6. Interactive 4-Bus Campus Digital Twin
![Digital Twin](screenshots/07_digital_twin.jpg)

## Tech Stack
`Power BI` · `DAX` · `Python` · `PuLP (Linear Programming)` · `Scikit-learn` · `SQLite / SQL` · `Digital Twin (Synoptic Panel)`
