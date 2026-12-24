-- Eco Energy Project - Analytical Views for Power BI / Reporting

CREATE VIEW IF NOT EXISTS vw_Hourly_Work_vs_OffHours AS
SELECT
    CASE
        WHEN Is_Weekend = 1 THEN 'Weekend (Fri-Sat)'
        WHEN Hour BETWEEN 8 AND 16 THEN 'Working Hours (08:00-16:00)'
        ELSE 'Weekday Off-Hours'
    END AS Time_Segment,
    COUNT(*) AS Hours_Count,
    ROUND(AVG(Base_Load_kWh), 2) AS Avg_Base_Load_kWh,
    ROUND(AVG(Opt_Load_kWh), 2) AS Avg_Opt_Load_kWh,
    ROUND(AVG(Gross_PV_Generation_kWh), 2) AS Avg_PV_kWh,
    ROUND(SUM(Base_Grid_Import_kWh), 2) AS Total_Base_Grid_kWh,
    ROUND(SUM(Opt_Grid_Import_kWh), 2) AS Total_Opt_Grid_kWh
FROM Fact_Hourly_Energy
GROUP BY Time_Segment;

CREATE VIEW IF NOT EXISTS vw_Monthly_Performance AS
SELECT
    m.Month_Key,
    m.Month_Name,
    m.Quarter,
    m.Season,
    f.Monthly_Load_Base_kWh,
    f.Gross_PV_Generation_kWh,
    f.BESS_Discharged_kWh,
    f.Demand_Peak_No_System_kW,
    f.Demand_Peak_With_PV_kW,
    f.Demand_Peak_PuLP_Opt_kW,
    ROUND((f.Demand_Peak_No_System_kW - f.Demand_Peak_PuLP_Opt_kW) / f.Demand_Peak_No_System_kW * 100.0, 2) AS Peak_Reduction_Pct,
    f.Bill_Without_System_USD,
    f.Bill_With_PV_Baseline_USD,
    f.Bill_With_PV_BESS_PuLP_USD,
    f.Savings_PV_Baseline_USD,
    f.Savings_PuLP_Optimized_USD
FROM Fact_Monthly_Savings f
JOIN Dim_Month m ON f.Month_Key = m.Month_Key
ORDER BY m.Month_Key;

CREATE VIEW IF NOT EXISTS vw_Cluster_Summary AS
SELECT
    c.ML_Cluster_ID,
    c.ML_Cluster_Name,
    COUNT(h.Timestamp) AS Hours_Count,
    ROUND(AVG(h.Base_Load_kWh), 2) AS Avg_Load_kWh,
    ROUND(AVG(h.Gross_PV_Generation_kWh), 2) AS Avg_PV_kWh,
    ROUND(SUM(h.BESS_Charge_kWh), 2) AS Total_BESS_Charge_kWh,
    ROUND(SUM(h.BESS_Discharge_kWh), 2) AS Total_BESS_Discharge_kWh
FROM Fact_Hourly_Energy h
JOIN Dim_ML_Clusters c ON h.ML_Cluster_ID = c.ML_Cluster_ID
GROUP BY c.ML_Cluster_ID, c.ML_Cluster_Name;
