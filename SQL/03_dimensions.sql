/* ============================================================================
   03_dimensions.sql — typed dimension tables and their load from staging
   Keys are natural business keys (the same keys the CSV files use), so the
   Power BI model and the database agree on every relationship.
   ========================================================================== */
USE BLabanAnalytics;
GO

/* ---------- Dim_Date ---------------------------------------------------- */
IF OBJECT_ID('dw.Dim_Date') IS NOT NULL DROP TABLE dw.Dim_Date;
CREATE TABLE dw.Dim_Date (
    Date_Key            INT           NOT NULL CONSTRAINT PK_Dim_Date PRIMARY KEY,
    [Date]              DATE          NOT NULL,
    Year                INT           NOT NULL,
    Quarter_Label       CHAR(2)       NOT NULL,
    Month_Number        TINYINT       NOT NULL,
    Month_Name          VARCHAR(20)   NOT NULL,
    Month_Short         CHAR(3)       NOT NULL,
    Year_Month          CHAR(7)       NOT NULL,
    Month_Start         DATE          NOT NULL,
    Month_Start_Key     INT           NOT NULL,
    Week_Of_Year        TINYINT       NOT NULL,
    Day_Name            VARCHAR(12)   NOT NULL,
    Day_Of_Week         TINYINT       NOT NULL,
    Day_Of_Month        TINYINT       NOT NULL,
    Season              VARCHAR(12)   NOT NULL,
    Is_Weekend_EG       BIT           NOT NULL,   -- Friday / Saturday
    Is_Weekend_Source   BIT           NOT NULL    -- as delivered (Fri / Sat / Sun)
);
GO
INSERT INTO dw.Dim_Date
    (Date_Key, [Date], Year, Quarter_Label, Month_Number, Month_Name, Month_Short, Year_Month,
     Month_Start, Month_Start_Key, Week_Of_Year, Day_Name, Day_Of_Week, Day_Of_Month, Season,
     Is_Weekend_EG, Is_Weekend_Source)
SELECT
    TRY_CAST(date_key AS INT), TRY_CAST([date] AS DATE), TRY_CAST(LEFT([date], 4) AS INT),
    quarter_label, TRY_CAST(month_number AS TINYINT), month_name, month_short, year_month,
    TRY_CAST(month_start AS DATE), TRY_CAST(month_start_key AS INT), TRY_CAST(week_of_year AS TINYINT),
    day_name, TRY_CAST(day_of_week AS TINYINT), TRY_CAST(day_of_month AS TINYINT), season,
    TRY_CAST(is_weekend_eg AS BIT), TRY_CAST(is_weekend_source AS BIT)
FROM staging.dim_date
WHERE TRY_CAST(date_key AS INT) IS NOT NULL;
GO
EXEC dw.usp_LogStep 'dw.Dim_Date loaded', @@ROWCOUNT;
GO

/* ---------- Dim_Product ------------------------------------------------- */
IF OBJECT_ID('dw.Dim_Product') IS NOT NULL DROP TABLE dw.Dim_Product;
CREATE TABLE dw.Dim_Product (
    Product_ID     CHAR(4)        NOT NULL CONSTRAINT PK_Dim_Product PRIMARY KEY,
    Product_Name   VARCHAR(80)    NOT NULL,
    Category       VARCHAR(30)    NOT NULL,
    Subcategory    VARCHAR(30)    NOT NULL,
    Unit_Price     DECIMAL(10,2)  NOT NULL,   -- list price at model build
    Unit_Cost      DECIMAL(10,2)  NOT NULL,
    Unit_Margin    DECIMAL(10,2)  NOT NULL,
    Margin_Pct     DECIMAL(6,2)   NOT NULL,
    Price_Band     VARCHAR(10)    NULL,
    Category_Sort  TINYINT        NULL
);
GO
INSERT INTO dw.Dim_Product
SELECT product_id, product_name, category, subcategory,
       TRY_CAST(unit_price AS DECIMAL(10,2)), TRY_CAST(unit_cost AS DECIMAL(10,2)),
       TRY_CAST(unit_margin AS DECIMAL(10,2)), TRY_CAST(margin_pct AS DECIMAL(6,2)),
       price_band, TRY_CAST(category_sort AS TINYINT)
FROM staging.dim_product;
GO
EXEC dw.usp_LogStep 'dw.Dim_Product loaded', @@ROWCOUNT;
GO

/* ---------- Dim_Branch -------------------------------------------------- */
IF OBJECT_ID('dw.Dim_Branch') IS NOT NULL DROP TABLE dw.Dim_Branch;
CREATE TABLE dw.Dim_Branch (
    Branch_ID     CHAR(5)       NOT NULL CONSTRAINT PK_Dim_Branch PRIMARY KEY,
    Branch_Name   VARCHAR(60)   NOT NULL,
    Governorate   VARCHAR(40)   NOT NULL,
    City          VARCHAR(40)   NOT NULL,
    Area          VARCHAR(40)   NOT NULL,
    Region        VARCHAR(30)   NOT NULL,
    Demand_Index  DECIMAL(5,2)  NOT NULL,
    Demand_Band   VARCHAR(10)   NULL,
    Branch_Label  VARCHAR(100)  NULL
);
GO
INSERT INTO dw.Dim_Branch
SELECT branch_id, branch_name, governorate, city, area, region,
       TRY_CAST(demand_index AS DECIMAL(5,2)), demand_band, branch_label
FROM staging.dim_branch;
GO
EXEC dw.usp_LogStep 'dw.Dim_Branch loaded', @@ROWCOUNT;
GO

/* ---------- Dim_Customer ------------------------------------------------ */
IF OBJECT_ID('dw.Dim_Customer') IS NOT NULL DROP TABLE dw.Dim_Customer;
CREATE TABLE dw.Dim_Customer (
    Customer_ID          CHAR(6)      NOT NULL CONSTRAINT PK_Dim_Customer PRIMARY KEY,
    Age_Group            VARCHAR(10)  NOT NULL,
    Customer_Segment     VARCHAR(30)  NOT NULL,
    City                 VARCHAR(40)  NOT NULL,
    Acquisition_Channel  VARCHAR(30)  NOT NULL,
    Is_Active            BIT          NOT NULL   -- 0 = no orders in the period
);
GO
INSERT INTO dw.Dim_Customer
SELECT customer_id, age_group, customer_segment, city, acquisition_channel,
       TRY_CAST(is_active AS BIT)
FROM staging.dim_customer;
GO
EXEC dw.usp_LogStep 'dw.Dim_Customer loaded', @@ROWCOUNT;
GO

/* ---------- Dim_Channel / Dim_Payment ----------------------------------- */
IF OBJECT_ID('dw.Dim_Channel') IS NOT NULL DROP TABLE dw.Dim_Channel;
CREATE TABLE dw.Dim_Channel (
    Channel_ID     CHAR(5)      NOT NULL CONSTRAINT PK_Dim_Channel PRIMARY KEY,
    Channel_Name   VARCHAR(30)  NOT NULL CONSTRAINT UQ_Dim_Channel_Name UNIQUE,
    Base_Share     DECIMAL(5,4) NOT NULL,
    Channel_Group  VARCHAR(20)  NOT NULL
);
GO
INSERT INTO dw.Dim_Channel
SELECT channel_id, channel_name, TRY_CAST(base_share AS DECIMAL(5,4)), channel_group
FROM staging.dim_channel;
GO

IF OBJECT_ID('dw.Dim_Payment') IS NOT NULL DROP TABLE dw.Dim_Payment;
CREATE TABLE dw.Dim_Payment (
    Payment_ID      CHAR(5)     NOT NULL CONSTRAINT PK_Dim_Payment PRIMARY KEY,
    Payment_Method  VARCHAR(20) NOT NULL CONSTRAINT UQ_Dim_Payment_Method UNIQUE,
    Payment_Group   VARCHAR(20) NOT NULL
);
GO
INSERT INTO dw.Dim_Payment
SELECT payment_id, payment_method, payment_group FROM staging.dim_payment;
GO

/* ---------- Dim_Promotion ----------------------------------------------- */
IF OBJECT_ID('dw.Dim_Promotion') IS NOT NULL DROP TABLE dw.Dim_Promotion;
CREATE TABLE dw.Dim_Promotion (
    Promotion_ID    CHAR(5)      NOT NULL CONSTRAINT PK_Dim_Promotion PRIMARY KEY,
    Promotion_Name  VARCHAR(60)  NOT NULL,
    Promotion_Type  VARCHAR(30)  NOT NULL,
    Start_Date      DATE         NOT NULL,
    End_Date        DATE         NOT NULL,
    Discount_Rate   DECIMAL(5,4) NOT NULL,
    Discount_Pct    DECIMAL(6,2) NOT NULL,
    Duration_Days   INT          NULL,
    Is_Always_On    BIT          NOT NULL
);
GO
INSERT INTO dw.Dim_Promotion
SELECT promotion_id, promotion_name, promotion_type,
       TRY_CAST(start_date AS DATE), TRY_CAST(end_date AS DATE),
       TRY_CAST(discount_rate AS DECIMAL(5,4)), TRY_CAST(discount_pct AS DECIMAL(6,2)),
       TRY_CAST(duration_days AS INT), TRY_CAST(is_always_on AS BIT)
FROM staging.dim_promotion;
GO
EXEC dw.usp_LogStep 'dw.Dim_Promotion loaded', @@ROWCOUNT;
GO

/* ---------- Dim_Employee ------------------------------------------------ */
IF OBJECT_ID('dw.Dim_Employee') IS NOT NULL DROP TABLE dw.Dim_Employee;
CREATE TABLE dw.Dim_Employee (
    Employee_ID  CHAR(6)     NOT NULL CONSTRAINT PK_Dim_Employee PRIMARY KEY,
    Branch_ID    CHAR(5)     NOT NULL CONSTRAINT FK_Dim_Employee_Branch REFERENCES dw.Dim_Branch(Branch_ID),
    [Role]       VARCHAR(30) NOT NULL,
    [Shift]      VARCHAR(20) NOT NULL
);
GO
INSERT INTO dw.Dim_Employee (Employee_ID, Branch_ID, [Role], [Shift])
SELECT employee_id, branch_id, role, shift FROM staging.dim_employee;
GO
EXEC dw.usp_LogStep 'dw.Dim_Employee loaded', @@ROWCOUNT;
GO

/* ---------- RLS_UserAccess ---------------------------------------------- */
IF OBJECT_ID('dw.RLS_UserAccess') IS NOT NULL DROP TABLE dw.RLS_UserAccess;
CREATE TABLE dw.RLS_UserAccess (
    User_Email    VARCHAR(120) NOT NULL CONSTRAINT PK_RLS_UserAccess PRIMARY KEY,
    [Role]        VARCHAR(40)  NOT NULL,
    Access_Value  VARCHAR(40)  NOT NULL,
    Access_Scope  VARCHAR(20)  NOT NULL   -- ALL | Region | Branch
);
GO
INSERT INTO dw.RLS_UserAccess
SELECT user_email, role, access_value, access_scope FROM staging.rls_useraccess;
GO
EXEC dw.usp_LogStep 'dw.RLS_UserAccess loaded', @@ROWCOUNT;
GO

/* ---------- Verification: dimension row counts -------------------------- */
SELECT 'Dim_Date' AS Table_Name, COUNT(*) AS Rows FROM dw.Dim_Date
UNION ALL SELECT 'Dim_Product', COUNT(*) FROM dw.Dim_Product
UNION ALL SELECT 'Dim_Branch', COUNT(*) FROM dw.Dim_Branch
UNION ALL SELECT 'Dim_Customer', COUNT(*) FROM dw.Dim_Customer
UNION ALL SELECT 'Dim_Channel', COUNT(*) FROM dw.Dim_Channel
UNION ALL SELECT 'Dim_Payment', COUNT(*) FROM dw.Dim_Payment
UNION ALL SELECT 'Dim_Promotion', COUNT(*) FROM dw.Dim_Promotion
UNION ALL SELECT 'Dim_Employee', COUNT(*) FROM dw.Dim_Employee
UNION ALL SELECT 'RLS_UserAccess', COUNT(*) FROM dw.RLS_UserAccess;
GO
