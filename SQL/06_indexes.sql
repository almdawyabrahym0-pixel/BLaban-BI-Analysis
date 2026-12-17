/* ============================================================================
   06_indexes.sql — indexing strategy
   Every fact carries one clustered columnstore index for analytical scans and
   a small set of narrow rowstore indexes for the point lookups the report
   filters do (date, branch, product, customer).
   ========================================================================== */
USE BLabanAnalytics;
GO

/* ---------- Fact_Sales --------------------------------------------------- */
IF NOT EXISTS (SELECT 1 FROM sys.indexes WHERE name = 'CCI_Fact_Sales' AND object_id = OBJECT_ID('dw.Fact_Sales'))
    CREATE CLUSTERED COLUMNSTORE INDEX CCI_Fact_Sales ON dw.Fact_Sales;
GO
IF NOT EXISTS (SELECT 1 FROM sys.indexes WHERE name = 'IX_Fact_Sales_Date' AND object_id = OBJECT_ID('dw.Fact_Sales'))
    CREATE NONCLUSTERED INDEX IX_Fact_Sales_Date
        ON dw.Fact_Sales (Date_Key) INCLUDE (Net_Sales, Gross_Profit, Quantity);
GO
IF NOT EXISTS (SELECT 1 FROM sys.indexes WHERE name = 'IX_Fact_Sales_Product' AND object_id = OBJECT_ID('dw.Fact_Sales'))
    CREATE NONCLUSTERED INDEX IX_Fact_Sales_Product ON dw.Fact_Sales (Product_ID) INCLUDE (Net_Sales, Gross_Profit);
GO
IF NOT EXISTS (SELECT 1 FROM sys.indexes WHERE name = 'IX_Fact_Sales_Branch' AND object_id = OBJECT_ID('dw.Fact_Sales'))
    CREATE NONCLUSTERED INDEX IX_Fact_Sales_Branch ON dw.Fact_Sales (Branch_ID) INCLUDE (Net_Sales, Gross_Profit);
GO
IF NOT EXISTS (SELECT 1 FROM sys.indexes WHERE name = 'IX_Fact_Sales_Customer' AND object_id = OBJECT_ID('dw.Fact_Sales'))
    CREATE NONCLUSTERED INDEX IX_Fact_Sales_Customer ON dw.Fact_Sales (Customer_ID);
GO
IF NOT EXISTS (SELECT 1 FROM sys.indexes WHERE name = 'IX_Fact_Sales_Channel' AND object_id = OBJECT_ID('dw.Fact_Sales'))
    CREATE NONCLUSTERED INDEX IX_Fact_Sales_Channel ON dw.Fact_Sales (Channel) INCLUDE (Net_Sales);
GO

/* ---------- Fact_Delivery ------------------------------------------------ */
IF NOT EXISTS (SELECT 1 FROM sys.indexes WHERE name = 'CCI_Fact_Delivery' AND object_id = OBJECT_ID('dw.Fact_Delivery'))
    CREATE CLUSTERED COLUMNSTORE INDEX CCI_Fact_Delivery ON dw.Fact_Delivery;
GO
IF NOT EXISTS (SELECT 1 FROM sys.indexes WHERE name = 'IX_Fact_Delivery_Date' AND object_id = OBJECT_ID('dw.Fact_Delivery'))
    CREATE NONCLUSTERED INDEX IX_Fact_Delivery_Date ON dw.Fact_Delivery (Date_Key)
        INCLUDE (Total_Delivery_Min, Is_On_Time_Status);
GO

/* ---------- Fact_Inventory ----------------------------------------------- */
IF NOT EXISTS (SELECT 1 FROM sys.indexes WHERE name = 'CCI_Fact_Inventory' AND object_id = OBJECT_ID('dw.Fact_Inventory'))
    CREATE CLUSTERED COLUMNSTORE INDEX CCI_Fact_Inventory ON dw.Fact_Inventory;
GO
IF NOT EXISTS (SELECT 1 FROM sys.indexes WHERE name = 'IX_Fact_Inventory_Product' AND object_id = OBJECT_ID('dw.Fact_Inventory'))
    CREATE NONCLUSTERED INDEX IX_Fact_Inventory_Product ON dw.Fact_Inventory (Product_ID)
        INCLUDE (Closing_Stock, Is_Low_Stock);
GO

/* ---------- Fact_Promotions ---------------------------------------------- */
IF NOT EXISTS (SELECT 1 FROM sys.indexes WHERE name = 'CCI_Fact_Promotions' AND object_id = OBJECT_ID('dw.Fact_Promotions'))
    CREATE CLUSTERED COLUMNSTORE INDEX CCI_Fact_Promotions ON dw.Fact_Promotions;
GO

/* ---------- Fact_Branch_Operations --------------------------------------- */
IF NOT EXISTS (SELECT 1 FROM sys.indexes WHERE name = 'IX_Fact_Ops_Employee' AND object_id = OBJECT_ID('dw.Fact_Branch_Operations'))
    CREATE NONCLUSTERED INDEX IX_Fact_Ops_Employee ON dw.Fact_Branch_Operations (Employee_ID)
        INCLUDE (Orders_Handled, Complaints);
GO

/* ---------- Dimension lookups -------------------------------------------- */
IF NOT EXISTS (SELECT 1 FROM sys.indexes WHERE name = 'IX_Dim_Product_Category' AND object_id = OBJECT_ID('dw.Dim_Product'))
    CREATE NONCLUSTERED INDEX IX_Dim_Product_Category ON dw.Dim_Product (Category, Subcategory);
GO
IF NOT EXISTS (SELECT 1 FROM sys.indexes WHERE name = 'IX_Dim_Branch_Region' AND object_id = OBJECT_ID('dw.Dim_Branch'))
    CREATE NONCLUSTERED INDEX IX_Dim_Branch_Region ON dw.Dim_Branch (Region);
GO
IF NOT EXISTS (SELECT 1 FROM sys.indexes WHERE name = 'IX_Dim_Customer_Segment' AND object_id = OBJECT_ID('dw.Dim_Customer'))
    CREATE NONCLUSTERED INDEX IX_Dim_Customer_Segment ON dw.Dim_Customer (Customer_Segment, Age_Group);
GO

/* ---------- Statistics --------------------------------------------------- */
UPDATE STATISTICS dw.Fact_Sales;
UPDATE STATISTICS dw.Fact_Delivery;
UPDATE STATISTICS dw.Fact_Inventory;
GO

PRINT 'Indexes created.';
GO
