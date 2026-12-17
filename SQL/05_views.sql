/* ============================================================================
   05_views.sql — the analytical layer
   Each view answers one question area of the report, so the Power BI model and
   any ad-hoc SQL read the same definitions. Revenue always means completed
   orders only: Is_Revenue_Line = 1.
   ========================================================================== */
USE BLabanAnalytics;
GO

/* ---------- 1. Executive KPI -------------------------------------------- */
CREATE OR ALTER VIEW dw.vw_Executive_KPI
AS
SELECT
    d.Year_Month,
    d.Year,
    d.Month_Number,
    COUNT(DISTINCT CASE WHEN f.Is_Revenue_Line = 1 THEN f.Order_ID END)        AS Completed_Orders,
    SUM(CASE WHEN f.Is_Revenue_Line = 1 THEN f.Net_Sales ELSE 0 END)            AS Net_Sales,
    SUM(CASE WHEN f.Is_Revenue_Line = 1 THEN f.Gross_Sales ELSE 0 END)          AS Gross_Sales,
    SUM(CASE WHEN f.Is_Revenue_Line = 1 THEN f.Discount_Amount ELSE 0 END)      AS Discount_Amount,
    SUM(CASE WHEN f.Is_Revenue_Line = 1 THEN f.Gross_Profit ELSE 0 END)         AS Gross_Profit,
    SUM(CASE WHEN f.Is_Revenue_Line = 1 THEN f.Quantity ELSE 0 END)             AS Units_Sold,
    CAST(SUM(CASE WHEN f.Is_Revenue_Line = 1 THEN f.Gross_Profit ELSE 0 END) * 100.0
         / NULLIF(SUM(CASE WHEN f.Is_Revenue_Line = 1 THEN f.Net_Sales ELSE 0 END), 0)
         AS DECIMAL(6,2))                                                      AS Gross_Margin_Pct,
    CAST(SUM(CASE WHEN f.Is_Revenue_Line = 1 THEN f.Net_Sales ELSE 0 END)
         / NULLIF(COUNT(DISTINCT CASE WHEN f.Is_Revenue_Line = 1 THEN f.Order_ID END), 0)
         AS DECIMAL(12,2))                                                     AS Average_Order_Value
FROM dw.Fact_Sales f
JOIN dw.Dim_Date d ON d.Date_Key = f.Date_Key
GROUP BY d.Year_Month, d.Year, d.Month_Number;
GO

/* ---------- 2. Sales performance ---------------------------------------- */
CREATE OR ALTER VIEW dw.vw_Sales_Performance
AS
SELECT
    d.Year_Month,
    d.[Date],
    b.Region,
    b.Branch_ID,
    b.Branch_Name,
    p.Category,
    p.Product_ID,
    p.Product_Name,
    c.Channel_Group,
    f.Channel,
    f.Payment_Method,
    f.Order_Status_Final,
    COUNT(DISTINCT f.Order_ID)  AS Orders,
    COUNT(*)                    AS Sales_Lines,
    SUM(f.Quantity)             AS Units_Sold,
    SUM(f.Gross_Sales)          AS Gross_Sales,
    SUM(f.Discount_Amount)      AS Discount_Amount,
    SUM(f.Net_Sales)            AS Net_Sales,
    SUM(f.COGS)                 AS COGS,
    SUM(f.Gross_Profit)         AS Gross_Profit
FROM dw.Fact_Sales f
JOIN dw.Dim_Date    d ON d.Date_Key    = f.Date_Key
JOIN dw.Dim_Branch  b ON b.Branch_ID   = f.Branch_ID
JOIN dw.Dim_Product p ON p.Product_ID  = f.Product_ID
JOIN dw.Dim_Channel c ON c.Channel_Name = f.Channel
WHERE f.Is_Revenue_Line = 1
GROUP BY d.Year_Month, d.[Date], b.Region, b.Branch_ID, b.Branch_Name, p.Category,
         p.Product_ID, p.Product_Name, c.Channel_Group, f.Channel, f.Payment_Method,
         f.Order_Status_Final;
GO

/* ---------- 3. Product performance -------------------------------------- */
CREATE OR ALTER VIEW dw.vw_Product_Performance
AS
WITH base AS (
    SELECT
        p.Product_ID, p.Product_Name, p.Category, p.Subcategory, p.Price_Band,
        p.Unit_Price AS List_Price, p.Unit_Cost,
        SUM(f.Quantity)                AS Units_Sold,
        COUNT(DISTINCT f.Order_ID)     AS Orders,
        SUM(f.Net_Sales)               AS Net_Sales,
        SUM(f.Gross_Profit)            AS Gross_Profit,
        CAST(AVG(f.Unit_Price) AS DECIMAL(10,2)) AS Avg_Selling_Price
    FROM dw.Fact_Sales f
    JOIN dw.Dim_Product p ON p.Product_ID = f.Product_ID
    WHERE f.Is_Revenue_Line = 1
    GROUP BY p.Product_ID, p.Product_Name, p.Category, p.Subcategory, p.Price_Band,
             p.Unit_Price, p.Unit_Cost
)
SELECT
    Product_ID, Product_Name, Category, Subcategory, Price_Band, List_Price, Unit_Cost,
    Units_Sold, Orders, Net_Sales, Gross_Profit, Avg_Selling_Price,
    CAST(Gross_Profit * 100.0 / NULLIF(Net_Sales, 0) AS DECIMAL(6,2))              AS Gross_Margin_Pct,
    CAST(Net_Sales * 100.0 / NULLIF(SUM(Net_Sales) OVER (), 0) AS DECIMAL(6,2))    AS Revenue_Contribution_Pct,
    RANK() OVER (ORDER BY Net_Sales DESC)                                          AS Revenue_Rank,
    RANK() OVER (ORDER BY Gross_Profit DESC)                                       AS Profit_Rank
FROM base;
GO

/* ---------- 4. Branch performance --------------------------------------- */
CREATE OR ALTER VIEW dw.vw_Branch_Performance
AS
WITH base AS (
    SELECT
        b.Branch_ID, b.Branch_Name, b.Region, b.Governorate, b.City, b.Demand_Index, b.Demand_Band,
        COUNT(DISTINCT f.Order_ID)          AS Orders,
        COUNT(DISTINCT f.Customer_ID)       AS Customers,
        SUM(f.Quantity)                     AS Units_Sold,
        SUM(f.Net_Sales)                    AS Net_Sales,
        SUM(f.Gross_Profit)                 AS Gross_Profit,
        SUM(f.Discount_Amount)              AS Discount_Amount
    FROM dw.Fact_Sales f
    JOIN dw.Dim_Branch b ON b.Branch_ID = f.Branch_ID
    WHERE f.Is_Revenue_Line = 1
    GROUP BY b.Branch_ID, b.Branch_Name, b.Region, b.Governorate, b.City,
             b.Demand_Index, b.Demand_Band
)
SELECT
    Branch_ID, Branch_Name, Region, Governorate, City, Demand_Index, Demand_Band,
    Orders, Customers, Units_Sold, Net_Sales, Gross_Profit, Discount_Amount,
    CAST(Gross_Profit * 100.0 / NULLIF(Net_Sales, 0) AS DECIMAL(6,2))            AS Gross_Margin_Pct,
    CAST(Net_Sales / NULLIF(Orders, 0) AS DECIMAL(12,2))                         AS Average_Order_Value,
    CAST(Net_Sales / NULLIF(Customers, 0) AS DECIMAL(12,2))                      AS Revenue_Per_Customer,
    RANK() OVER (ORDER BY Net_Sales DESC)                                        AS Revenue_Rank,
    RANK() OVER (ORDER BY Gross_Profit DESC)                                     AS Profit_Rank,
    CAST(Net_Sales * 100.0 / NULLIF(SUM(Net_Sales) OVER (), 0) AS DECIMAL(6,2))  AS Branch_Share_Pct
FROM base;
GO

/* ---------- 5. Customer insights ---------------------------------------- */
CREATE OR ALTER VIEW dw.vw_Customer_Insights
AS
WITH per_customer AS (
    SELECT
        c.Customer_ID, c.Age_Group, c.Customer_Segment, c.City, c.Acquisition_Channel, c.Is_Active,
        COUNT(DISTINCT f.Order_ID)   AS Orders,
        SUM(f.Net_Sales)             AS Net_Sales,
        SUM(f.Gross_Profit)          AS Gross_Profit,
        MIN(f.Order_Date)            AS First_Order_Date,
        MAX(f.Order_Date)            AS Last_Order_Date
    FROM dw.Dim_Customer c
    LEFT JOIN dw.Fact_Sales f
           ON f.Customer_ID = c.Customer_ID AND f.Is_Revenue_Line = 1
    GROUP BY c.Customer_ID, c.Age_Group, c.Customer_Segment, c.City,
             c.Acquisition_Channel, c.Is_Active
)
SELECT
    Customer_ID, Age_Group, Customer_Segment, City, Acquisition_Channel, Is_Active,
    Orders, Net_Sales, Gross_Profit, First_Order_Date, Last_Order_Date,
    CAST(Net_Sales / NULLIF(Orders, 0) AS DECIMAL(12,2))   AS Average_Order_Value,
    CASE WHEN Orders >= 2 THEN 1 ELSE 0 END                AS Is_Repeat_Customer,
    DATEDIFF(DAY, First_Order_Date, Last_Order_Date)       AS Days_Between_First_Last
FROM per_customer;
GO

/* ---------- 6. Delivery performance ------------------------------------- */
CREATE OR ALTER VIEW dw.vw_Delivery_Performance
AS
SELECT
    d.Year_Month,
    b.Region,
    f.Branch_ID,
    b.Branch_Name,
    f.Channel,
    f.Delivery_Partner,
    f.Delivery_Status,
    f.Delivery_Speed_Band,
    COUNT(*)                                            AS Delivery_Orders,
    SUM(CAST(f.Is_Delivered AS INT))                    AS Delivered_Orders,
    SUM(CAST(f.Is_On_Time_Status AS INT))               AS On_Time_Orders,
    SUM(CAST(f.Is_Within_SLA AS INT))                   AS Within_SLA_Orders,
    SUM(CAST(f.Is_Failure AS INT))                      AS Failed_Orders,
    CAST(AVG(f.Total_Delivery_Min * 1.0) AS DECIMAL(6,1)) AS Avg_Total_Min,
    CAST(AVG(f.Prep_Time_Min * 1.0) AS DECIMAL(6,1))      AS Avg_Prep_Min,
    CAST(AVG(f.Delivery_Time_Min * 1.0) AS DECIMAL(6,1))  AS Avg_Transit_Min,
    CAST(AVG(f.Distance_KM) AS DECIMAL(6,2))            AS Avg_Distance_KM,
    CAST(AVG(f.Customer_Rating) AS DECIMAL(4,2))        AS Avg_Rating,
    CAST(SUM(CAST(f.Is_On_Time_Status AS INT)) * 100.0
         / NULLIF(COUNT(*), 0) AS DECIMAL(6,2))         AS On_Time_Rate_Pct
FROM dw.Fact_Delivery f
JOIN dw.Dim_Date   d ON d.Date_Key  = f.Date_Key
JOIN dw.Dim_Branch b ON b.Branch_ID = f.Branch_ID
GROUP BY d.Year_Month, b.Region, f.Branch_ID, b.Branch_Name, f.Channel,
         f.Delivery_Partner, f.Delivery_Status, f.Delivery_Speed_Band;
GO

/* ---------- 7. Inventory health ----------------------------------------- */
CREATE OR ALTER VIEW dw.vw_Inventory_Health
AS
SELECT
    d.Year_Month,
    b.Region,
    i.Branch_ID,
    b.Branch_Name,
    p.Category,
    i.Product_ID,
    p.Product_Name,
    i.Snapshot_Month,
    i.Opening_Stock,
    i.Received_Qty,
    i.Sold_Qty,
    i.Waste_Qty,
    i.Closing_Stock,
    i.Stock_Status,
    i.Is_Low_Stock,
    i.Waste_Rate,
    i.Stock_Turnover,
    i.Closing_Stock_Value
FROM dw.Fact_Inventory i
JOIN dw.Dim_Date    d ON d.Date_Key   = i.Snapshot_Date_Key
JOIN dw.Dim_Branch  b ON b.Branch_ID  = i.Branch_ID
JOIN dw.Dim_Product p ON p.Product_ID = i.Product_ID;
GO

/* ---------- 8. Promotion analysis --------------------------------------- */
CREATE OR ALTER VIEW dw.vw_Promotion_Analysis
AS
SELECT
    d.Year_Month,
    pr.Promotion_ID,
    pr.Promotion_Name,
    pr.Promotion_Type,
    pr.Discount_Pct,
    pr.Is_Always_On,
    f.Branch_ID,
    b.Region,
    p.Category,
    f.Product_ID,
    SUM(f.Impressions)                                  AS Impressions,
    SUM(f.Redemptions)                                  AS Redemptions,
    CAST(SUM(f.Redemptions) * 100.0 / NULLIF(SUM(f.Impressions), 0)
         AS DECIMAL(6,2))                               AS Redemption_Rate_Pct,
    CAST(AVG(f.Expected_Sales_Uplift) * 100.0 AS DECIMAL(6,2)) AS Expected_Uplift_Pct
FROM dw.Fact_Promotions f
JOIN dw.Dim_Promotion pr ON pr.Promotion_ID = f.Promotion_ID
JOIN dw.Dim_Date      d  ON d.Date_Key      = f.Snapshot_Date_Key
JOIN dw.Dim_Branch    b  ON b.Branch_ID     = f.Branch_ID
JOIN dw.Dim_Product   p  ON p.Product_ID    = f.Product_ID
GROUP BY d.Year_Month, pr.Promotion_ID, pr.Promotion_Name, pr.Promotion_Type,
         pr.Discount_Pct, pr.Is_Always_On, f.Branch_ID, b.Region, p.Category, f.Product_ID;
GO

/* ---------- 9. Workforce operations ------------------------------------- */
CREATE OR ALTER VIEW dw.vw_Workforce_Operations
AS
SELECT
    d.Year_Month,
    d.Day_Name,
    o.Is_Weekend_EG,
    o.Branch_ID,
    b.Branch_Name,
    b.Region,
    o.Employee_ID,
    e.[Role],
    e.[Shift],
    COUNT(*)                              AS Shifts_Worked,
    SUM(o.Orders_Handled)                 AS Orders_Handled,
    SUM(o.Complaints)                     AS Complaints,
    SUM(o.Staff_Hours)                    AS Staff_Hours,
    CAST(AVG(o.Avg_Prep_Time_Min) AS DECIMAL(6,2))  AS Avg_Prep_Time_Min,
    CAST(AVG(o.Waste_Rate) * 100 AS DECIMAL(6,2))   AS Avg_Waste_Rate_Pct,
    CAST(AVG(o.Stockout_Rate) * 100 AS DECIMAL(6,2)) AS Avg_Stockout_Rate_Pct,
    CAST(AVG(o.Orders_Per_Staff_Hour) AS DECIMAL(6,2)) AS Avg_Orders_Per_Staff_Hour
FROM dw.Fact_Branch_Operations o
JOIN dw.Dim_Date     d ON d.Date_Key   = o.Date_Key
JOIN dw.Dim_Branch   b ON b.Branch_ID  = o.Branch_ID
JOIN dw.Dim_Employee e ON e.Employee_ID = o.Employee_ID
GROUP BY d.Year_Month, d.Day_Name, o.Is_Weekend_EG, o.Branch_ID, b.Branch_Name,
         b.Region, o.Employee_ID, e.[Role], e.[Shift];
GO

/* ---------- 10. RLS branch map ------------------------------------------ */
CREATE OR ALTER VIEW dw.vw_RLS_BranchMap
AS
SELECT
    u.User_Email,
    u.[Role],
    u.Access_Value,
    u.Access_Scope,
    b.Branch_ID,
    b.Branch_Name,
    b.Region
FROM dw.RLS_UserAccess u
JOIN dw.Dim_Branch b
  ON (u.Access_Scope = 'All Branches')
  OR (u.Access_Scope = 'Region' AND b.Region = u.Access_Value)
  OR (u.Access_Scope = 'Branch' AND b.Branch_ID = u.Access_Value);
GO

/* ---------- 11. One-row KPI snapshot (used by the QA script) ------------ */
CREATE OR ALTER VIEW dw.vw_KPI_Snapshot
AS
SELECT
    SUM(CASE WHEN Is_Revenue_Line = 1 THEN Net_Sales ELSE 0 END)        AS Net_Sales,
    SUM(CASE WHEN Is_Revenue_Line = 1 THEN Gross_Profit ELSE 0 END)     AS Gross_Profit,
    CAST(SUM(CASE WHEN Is_Revenue_Line = 1 THEN Gross_Profit ELSE 0 END) * 100.0
         / NULLIF(SUM(CASE WHEN Is_Revenue_Line = 1 THEN Net_Sales ELSE 0 END), 0)
         AS DECIMAL(6,2))                                               AS Gross_Margin_Pct,
    COUNT(DISTINCT CASE WHEN Is_Revenue_Line = 1 THEN Order_ID END)     AS Completed_Orders,
    CAST(SUM(CASE WHEN Is_Revenue_Line = 1 THEN Net_Sales ELSE 0 END)
         / NULLIF(COUNT(DISTINCT CASE WHEN Is_Revenue_Line = 1 THEN Order_ID END), 0)
         AS DECIMAL(12,2))                                              AS Average_Order_Value,
    SUM(CASE WHEN Is_Revenue_Line = 1 THEN Quantity ELSE 0 END)         AS Units_Sold,
    COUNT(*)                                                            AS Sales_Lines
FROM dw.Fact_Sales;
GO

PRINT 'Analytical views created: vw_Executive_KPI, vw_Sales_Performance, vw_Product_Performance, vw_Branch_Performance, vw_Customer_Insights, vw_Delivery_Performance, vw_Inventory_Health, vw_Promotion_Analysis, vw_Workforce_Operations, vw_RLS_BranchMap, vw_KPI_Snapshot.';
GO

/* Sanity: the snapshot must equal the figures the Python layer reports. */
SELECT * FROM dw.vw_KPI_Snapshot;
GO
