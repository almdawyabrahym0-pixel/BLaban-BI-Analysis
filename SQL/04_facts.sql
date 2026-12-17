/* ============================================================================
   04_facts.sql — typed fact tables, constraints and load from staging
   Five facts: sales lines, delivery orders, inventory snapshots, promotion
   snapshots and branch/employee-day operations.
   ========================================================================== */
USE BLabanAnalytics;
GO

/* ---------- Fact_Sales: one row = one product line within one order ----- */
IF OBJECT_ID('dw.Fact_Sales') IS NOT NULL DROP TABLE dw.Fact_Sales;
CREATE TABLE dw.Fact_Sales (
    Sales_Line_Key      BIGINT IDENTITY(1,1) NOT NULL CONSTRAINT PK_Fact_Sales PRIMARY KEY,
    Order_ID            CHAR(9)      NOT NULL,
    Line_ID             INT          NOT NULL,
    Date_Key            INT          NOT NULL CONSTRAINT FK_Fact_Sales_Date     REFERENCES dw.Dim_Date(Date_Key),
    Order_Date          DATE         NOT NULL,
    Order_Time          CHAR(5)      NOT NULL,
    Order_Hour          TINYINT      NOT NULL,
    Branch_ID           CHAR(5)      NOT NULL CONSTRAINT FK_Fact_Sales_Branch   REFERENCES dw.Dim_Branch(Branch_ID),
    Product_ID          CHAR(4)      NOT NULL CONSTRAINT FK_Fact_Sales_Product  REFERENCES dw.Dim_Product(Product_ID),
    Customer_ID         CHAR(6)      NOT NULL CONSTRAINT FK_Fact_Sales_Customer REFERENCES dw.Dim_Customer(Customer_ID),
    Channel             VARCHAR(30)  NOT NULL CONSTRAINT FK_Fact_Sales_Channel  REFERENCES dw.Dim_Channel(Channel_Name),
    Payment_Method      VARCHAR(20)  NOT NULL CONSTRAINT FK_Fact_Sales_Payment  REFERENCES dw.Dim_Payment(Payment_Method),
    Quantity            INT          NOT NULL,
    Unit_Price          DECIMAL(10,2) NOT NULL,   -- price actually charged
    List_Price          DECIMAL(10,2) NULL,       -- Dim_Product price for comparison
    Price_Source        VARCHAR(20)  NOT NULL,    -- List Price | Revised Price
    Gross_Sales         DECIMAL(12,2) NOT NULL,
    Discount_Amount     DECIMAL(12,2) NOT NULL,
    Net_Sales           DECIMAL(12,2) NOT NULL,
    COGS                DECIMAL(12,2) NOT NULL,
    Gross_Profit        DECIMAL(12,2) NOT NULL,
    Prep_Time_Min       INT          NOT NULL,
    Delivery_Time_Min   INT          NOT NULL,    -- 0 on Walk-in / Pickup
    Customer_Rating     DECIMAL(3,1) NOT NULL,
    Order_Status        VARCHAR(15)  NOT NULL,    -- status of this line
    Order_Status_Final  VARCHAR(15)  NOT NULL,    -- status of the whole order
    Is_Completed_Line   BIT          NOT NULL,
    Is_Revenue_Line     BIT          NOT NULL,    -- 1 when the order completed
    Is_Delivery_Channel BIT          NOT NULL,
    Lines_In_Order      INT          NOT NULL,
    CONSTRAINT UQ_Fact_Sales_Order_Line UNIQUE (Order_ID, Line_ID)
);
GO
INSERT INTO dw.Fact_Sales
    (Order_ID, Line_ID, Date_Key, Order_Date, Order_Time, Order_Hour, Branch_ID, Product_ID,
     Customer_ID, Channel, Payment_Method, Quantity, Unit_Price, List_Price, Price_Source,
     Gross_Sales, Discount_Amount, Net_Sales, COGS, Gross_Profit, Prep_Time_Min,
     Delivery_Time_Min, Customer_Rating, Order_Status, Order_Status_Final, Is_Completed_Line,
     Is_Revenue_Line, Is_Delivery_Channel, Lines_In_Order)
SELECT order_id, TRY_CAST(line_id AS INT), TRY_CAST(date_key AS INT), TRY_CAST(order_date AS DATE),
       order_time, TRY_CAST(order_hour AS TINYINT), branch_id, product_id, customer_id,
       channel, payment_method, TRY_CAST(quantity AS INT), TRY_CAST(unit_price AS DECIMAL(10,2)),
       TRY_CAST(list_price AS DECIMAL(10,2)), price_source, TRY_CAST(gross_sales AS DECIMAL(12,2)),
       TRY_CAST(discount_amount AS DECIMAL(12,2)), TRY_CAST(net_sales AS DECIMAL(12,2)),
       TRY_CAST(cogs AS DECIMAL(12,2)), TRY_CAST(gross_profit AS DECIMAL(12,2)),
       TRY_CAST(prep_time_min AS INT), TRY_CAST(delivery_time_min AS INT),
       TRY_CAST(customer_rating AS DECIMAL(3,1)), order_status, order_status_final,
       TRY_CAST(is_completed_line AS BIT), TRY_CAST(is_revenue_line AS BIT),
       TRY_CAST(is_delivery_channel AS BIT), TRY_CAST(lines_in_order AS INT)
FROM staging.fact_sales;
GO
EXEC dw.usp_LogStep 'dw.Fact_Sales loaded', @@ROWCOUNT;
GO

/* ---------- Fact_Delivery: one row = one delivery order ----------------- */
IF OBJECT_ID('dw.Fact_Delivery') IS NOT NULL DROP TABLE dw.Fact_Delivery;
CREATE TABLE dw.Fact_Delivery (
    Delivery_Key         BIGINT IDENTITY(1,1) NOT NULL CONSTRAINT PK_Fact_Delivery PRIMARY KEY,
    Order_ID             CHAR(9)      NOT NULL,
    Date_Key             INT          NOT NULL CONSTRAINT FK_Fact_Delivery_Date     REFERENCES dw.Dim_Date(Date_Key),
    Order_Date           DATE         NOT NULL,
    Order_Hour           TINYINT      NOT NULL,
    Branch_ID            CHAR(5)      NOT NULL CONSTRAINT FK_Fact_Delivery_Branch   REFERENCES dw.Dim_Branch(Branch_ID),
    Customer_ID          CHAR(6)      NOT NULL CONSTRAINT FK_Fact_Delivery_Customer REFERENCES dw.Dim_Customer(Customer_ID),
    Channel              VARCHAR(30)  NOT NULL CONSTRAINT FK_Fact_Delivery_Channel  REFERENCES dw.Dim_Channel(Channel_Name),
    Delivery_Partner     VARCHAR(30)  NOT NULL,
    Distance_KM          DECIMAL(5,1) NOT NULL,
    Prep_Time_Min        INT          NOT NULL,
    Delivery_Time_Min    INT          NOT NULL,
    Total_Delivery_Min   INT          NOT NULL,
    Delivery_Status      VARCHAR(15)  NOT NULL,   -- Delivered | Late | Failed | Cancelled
    Customer_Rating      DECIMAL(3,1) NOT NULL,
    Is_Delivered         BIT          NOT NULL,
    Is_On_Time_Status    BIT          NOT NULL,   -- status = Delivered
    Is_Within_SLA        BIT          NOT NULL,   -- total <= 45 minutes
    Is_Failure           BIT          NOT NULL,
    Delivery_Speed_Band  VARCHAR(15)  NULL
);
GO
INSERT INTO dw.Fact_Delivery
    (Order_ID, Date_Key, Order_Date, Order_Hour, Branch_ID, Customer_ID, Channel,
     Delivery_Partner, Distance_KM, Prep_Time_Min, Delivery_Time_Min, Total_Delivery_Min,
     Delivery_Status, Customer_Rating, Is_Delivered, Is_On_Time_Status, Is_Within_SLA,
     Is_Failure, Delivery_Speed_Band)
SELECT order_id, TRY_CAST(date_key AS INT), TRY_CAST(order_date AS DATE),
       TRY_CAST(order_hour AS TINYINT), branch_id, customer_id, channel, delivery_partner,
       TRY_CAST(distance_km AS DECIMAL(5,1)), TRY_CAST(prep_time_min AS INT),
       TRY_CAST(delivery_time_min AS INT), TRY_CAST(total_delivery_time_min AS INT),
       delivery_status, TRY_CAST(customer_rating AS DECIMAL(3,1)),
       TRY_CAST(is_delivered AS BIT), TRY_CAST(is_on_time_status AS BIT),
       TRY_CAST(is_within_sla AS BIT), TRY_CAST(is_failure AS BIT), delivery_speed_band
FROM staging.fact_delivery;
GO
EXEC dw.usp_LogStep 'dw.Fact_Delivery loaded', @@ROWCOUNT;
GO

/* ---------- Fact_Inventory: branch x product x month snapshot ----------- */
IF OBJECT_ID('dw.Fact_Inventory') IS NOT NULL DROP TABLE dw.Fact_Inventory;
CREATE TABLE dw.Fact_Inventory (
    Inventory_Key       BIGINT IDENTITY(1,1) NOT NULL CONSTRAINT PK_Fact_Inventory PRIMARY KEY,
    Snapshot_Date_Key   INT          NOT NULL CONSTRAINT FK_Fact_Inventory_Date    REFERENCES dw.Dim_Date(Date_Key),
    Snapshot_Month      DATE         NOT NULL,
    Branch_ID           CHAR(5)      NOT NULL CONSTRAINT FK_Fact_Inventory_Branch  REFERENCES dw.Dim_Branch(Branch_ID),
    Product_ID          CHAR(4)      NOT NULL CONSTRAINT FK_Fact_Inventory_Product REFERENCES dw.Dim_Product(Product_ID),
    Opening_Stock       INT          NOT NULL,
    Received_Qty        INT          NOT NULL,
    Available_Qty       INT          NOT NULL,
    Sold_Qty            INT          NOT NULL,
    Waste_Qty           INT          NOT NULL,
    Closing_Stock       INT          NOT NULL,
    Waste_Rate          DECIMAL(6,4) NULL,
    Stock_Turnover      DECIMAL(6,3) NULL,
    Stock_Status        VARCHAR(10)  NULL,        -- Critical | Low | Healthy
    Is_Low_Stock        BIT          NOT NULL,
    Closing_Stock_Value DECIMAL(12,2) NULL,
    CONSTRAINT UQ_Fact_Inventory UNIQUE (Snapshot_Month, Branch_ID, Product_ID)
);
GO
INSERT INTO dw.Fact_Inventory
    (Snapshot_Date_Key, Snapshot_Month, Branch_ID, Product_ID, Opening_Stock, Received_Qty,
     Available_Qty, Sold_Qty, Waste_Qty, Closing_Stock, Waste_Rate, Stock_Turnover,
     Stock_Status, Is_Low_Stock, Closing_Stock_Value)
SELECT TRY_CAST(snapshot_date_key AS INT), TRY_CAST(snapshot_month AS DATE), branch_id, product_id,
       TRY_CAST(opening_stock AS INT), TRY_CAST(received_qty AS INT), TRY_CAST(available_qty AS INT),
       TRY_CAST(sold_qty AS INT), TRY_CAST(waste_qty AS INT), TRY_CAST(closing_stock AS INT),
       TRY_CAST(waste_rate AS DECIMAL(6,4)), TRY_CAST(stock_turnover AS DECIMAL(6,3)),
       stock_status, TRY_CAST(is_low_stock AS BIT), TRY_CAST(closing_stock_value AS DECIMAL(12,2))
FROM staging.fact_inventory;
GO
EXEC dw.usp_LogStep 'dw.Fact_Inventory loaded', @@ROWCOUNT;
GO

/* ---------- Fact_Promotions: promo x branch x product x month ----------- */
IF OBJECT_ID('dw.Fact_Promotions') IS NOT NULL DROP TABLE dw.Fact_Promotions;
CREATE TABLE dw.Fact_Promotions (
    Promotion_Row_Key    BIGINT IDENTITY(1,1) NOT NULL CONSTRAINT PK_Fact_Promotions PRIMARY KEY,
    Snapshot_Date_Key    INT          NOT NULL CONSTRAINT FK_Fact_Promotions_Date      REFERENCES dw.Dim_Date(Date_Key),
    Snapshot_Month       DATE         NOT NULL,
    Promotion_ID         CHAR(5)      NOT NULL CONSTRAINT FK_Fact_Promotions_Promo     REFERENCES dw.Dim_Promotion(Promotion_ID),
    Branch_ID            CHAR(5)      NOT NULL CONSTRAINT FK_Fact_Promotions_Branch    REFERENCES dw.Dim_Branch(Branch_ID),
    Product_ID           CHAR(4)      NOT NULL CONSTRAINT FK_Fact_Promotions_Product   REFERENCES dw.Dim_Product(Product_ID),
    Discount_Rate        DECIMAL(5,4) NOT NULL,
    Discount_Pct         DECIMAL(6,2) NOT NULL,
    Impressions          INT          NOT NULL,
    Redemptions          INT          NOT NULL,
    Redemption_Rate      DECIMAL(6,4) NULL,
    Expected_Sales_Uplift DECIMAL(6,4) NOT NULL,
    Is_In_Window         BIT          NOT NULL,
    CONSTRAINT UQ_Fact_Promotions UNIQUE (Snapshot_Month, Promotion_ID, Branch_ID, Product_ID)
);
GO
INSERT INTO dw.Fact_Promotions
    (Snapshot_Date_Key, Snapshot_Month, Promotion_ID, Branch_ID, Product_ID, Discount_Rate,
     Discount_Pct, Impressions, Redemptions, Redemption_Rate, Expected_Sales_Uplift, Is_In_Window)
SELECT TRY_CAST(snapshot_date_key AS INT), TRY_CAST(snapshot_month AS DATE), promotion_id,
       branch_id, product_id, TRY_CAST(discount_rate AS DECIMAL(5,4)),
       TRY_CAST(discount_pct AS DECIMAL(6,2)), TRY_CAST(impressions AS INT),
       TRY_CAST(redemptions AS INT), TRY_CAST(redemption_rate AS DECIMAL(6,4)),
       TRY_CAST(expected_sales_uplift AS DECIMAL(6,4)), TRY_CAST(is_in_window AS BIT)
FROM staging.fact_promotions;
GO
EXEC dw.usp_LogStep 'dw.Fact_Promotions loaded', @@ROWCOUNT;
GO

/* ---------- Fact_Branch_Operations: branch x employee x day ------------- */
IF OBJECT_ID('dw.Fact_Branch_Operations') IS NOT NULL DROP TABLE dw.Fact_Branch_Operations;
CREATE TABLE dw.Fact_Branch_Operations (
    Operations_Key       BIGINT IDENTITY(1,1) NOT NULL CONSTRAINT PK_Fact_Branch_Operations PRIMARY KEY,
    Date_Key             INT          NOT NULL CONSTRAINT FK_Fact_Ops_Date     REFERENCES dw.Dim_Date(Date_Key),
    [Date]               DATE         NOT NULL,
    Day_Name             VARCHAR(12)  NOT NULL,
    Is_Weekend_EG        BIT          NOT NULL,
    Branch_ID            CHAR(5)      NOT NULL CONSTRAINT FK_Fact_Ops_Branch   REFERENCES dw.Dim_Branch(Branch_ID),
    Employee_ID          CHAR(6)      NOT NULL CONSTRAINT FK_Fact_Ops_Employee REFERENCES dw.Dim_Employee(Employee_ID),
    Orders_Handled       INT          NOT NULL,
    Avg_Prep_Time_Min    DECIMAL(5,1) NOT NULL,
    Waste_Rate           DECIMAL(6,4) NOT NULL,
    Stockout_Rate        DECIMAL(6,4) NOT NULL,
    Complaints           INT          NOT NULL,
    Staff_Hours          DECIMAL(5,1) NOT NULL,
    Orders_Per_Staff_Hour DECIMAL(6,1) NOT NULL,
    Complaints_Per_100   DECIMAL(6,2) NULL,
    CONSTRAINT UQ_Fact_Branch_Operations UNIQUE ([Date], Branch_ID, Employee_ID)
);
GO
INSERT INTO dw.Fact_Branch_Operations
    (Date_Key, [Date], Day_Name, Is_Weekend_EG, Branch_ID, Employee_ID, Orders_Handled,
     Avg_Prep_Time_Min, Waste_Rate, Stockout_Rate, Complaints, Staff_Hours,
     Orders_Per_Staff_Hour, Complaints_Per_100)
SELECT TRY_CAST(date_key AS INT), TRY_CAST([date] AS DATE), day_name, TRY_CAST(is_weekend_eg AS BIT),
       branch_id, employee_id, TRY_CAST(orders_handled AS INT),
       TRY_CAST(avg_prep_time_min AS DECIMAL(5,1)), TRY_CAST(waste_rate AS DECIMAL(6,4)),
       TRY_CAST(stockout_rate AS DECIMAL(6,4)), TRY_CAST(complaints AS INT),
       TRY_CAST(staff_hours AS DECIMAL(5,1)), TRY_CAST(orders_per_staff_hour AS DECIMAL(6,1)),
       TRY_CAST(complaints_per_100_orders AS DECIMAL(6,2))
FROM staging.fact_branch_operations;
GO
EXEC dw.usp_LogStep 'dw.Fact_Branch_Operations loaded', @@ROWCOUNT;
GO

/* ---------- Fact row counts and key revenue check ----------------------- */
SELECT 'Fact_Sales' AS Table_Name, COUNT(*) AS Rows,
       CAST(SUM(CASE WHEN Is_Revenue_Line = 1 THEN Net_Sales ELSE 0 END) AS DECIMAL(14,2)) AS Revenue_Net_Sales
FROM dw.Fact_Sales
UNION ALL SELECT 'Fact_Delivery', COUNT(*), NULL FROM dw.Fact_Delivery
UNION ALL SELECT 'Fact_Inventory', COUNT(*), NULL FROM dw.Fact_Inventory
UNION ALL SELECT 'Fact_Promotions', COUNT(*), NULL FROM dw.Fact_Promotions
UNION ALL SELECT 'Fact_Branch_Operations', COUNT(*), NULL FROM dw.Fact_Branch_Operations;
GO
