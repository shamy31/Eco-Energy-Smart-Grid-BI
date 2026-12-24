-- Eco Energy Project - Key Analytical SQL Queries

-- 1. Check Working Hours vs Nighttime & Weekend Consumption Realism
SELECT * FROM vw_Hourly_Work_vs_OffHours;

-- 2. Hourly Average Load vs Solar PV Generation Profile (0..23)
SELECT
    Hour,
    ROUND(AVG(Base_Load_kWh), 2) AS Avg_Base_Load,
    ROUND(AVG(Opt_Load_kWh), 2) AS Avg_Opt_Load,
    ROUND(AVG(Gross_PV_Generation_kWh), 2) AS Avg_PV_Gen,
    ROUND(AVG(BESS_Charge_kWh), 2) AS Avg_BESS_Charge,
    ROUND(AVG(BESS_Discharge_kWh), 2) AS Avg_BESS_Discharge
FROM Fact_Hourly_Energy
GROUP BY Hour
ORDER BY Hour;

-- 3. Monthly Peak Demand Shaving & Bill Savings
SELECT * FROM vw_Monthly_Performance;

-- 4. Compare All Operating Scenarios (CAPEX, Savings, Payback)
SELECT
    Scenario_ID,
    Scenario,
    Solar_Coverage_Pct,
    Peak_Grid_Demand_kW,
    Year1_Bill_USD,
    Year1_Savings_USD,
    System_CAPEX_USD,
    Simple_Payback_Years
FROM Dim_Scenario
ORDER BY Scenario_ID;

-- 5. Find Payback Breakeven Year from 25-Year Cash Flow
SELECT
    Year_Index,
    Calendar_Year,
    Cumulative_Cash_Flow_Baseline_USD,
    Cumulative_Cash_Flow_PuLP_Opt_USD
FROM Fact_Cash_Flow
WHERE Cumulative_Cash_Flow_PuLP_Opt_USD >= 0
ORDER BY Year_Index
LIMIT 5;

-- 6. Solar Self-Consumption Rate (Before vs After PuLP Optimization)
SELECT
    ROUND(SUM(CASE WHEN Base_Solar_to_Load_kWh > 0 THEN Base_Solar_to_Load_kWh ELSE 0 END) / SUM(Gross_PV_Generation_kWh) * 100.0, 2) AS Baseline_Self_Consumption_Pct,
    ROUND(SUM(CASE WHEN Opt_Solar_Used_kWh > 0 THEN Opt_Solar_Used_kWh ELSE 0 END) / SUM(Gross_PV_Generation_kWh) * 100.0, 2) AS PuLP_Self_Consumption_Pct
FROM Fact_Hourly_Energy;
