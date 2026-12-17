/* ============================================================================
   02_staging.sql — staging tables and file loading
   Every column is NVARCHAR so that a dirty value cannot break the load.
   File paths are relative to the folder holding data/processed/*.csv; change
   @Root to the absolute path on your machine before running section B.
   ========================================================================== */
USE BLabanAnalytics;
GO

/* ---------- A. Staging tables ------------------------------------------- */
IF OBJECT_ID('staging.dim_date') IS NOT NULL DROP TABLE staging.dim_date;
CREATE TABLE staging.dim_date (
    date                NVARCHAR(30), quarter_label  NVARCHAR(10), month_number  NVARCHAR(10),
    month_name          NVARCHAR(30), day_name       NVARCHAR(30), season        NVARCHAR(30),
    date_key            NVARCHAR(20), month_start    NVARCHAR(30), month_start_key NVARCHAR(20),
    year_month          NVARCHAR(20), month_short    NVARCHAR(10), day_of_week   NVARCHAR(10),
    day_of_month        NVARCHAR(10), week_of_year    NVARCHAR(10), is_weekend_source NVARCHAR(5),
    is_weekend_eg       NVARCHAR(5)
);
GO

IF OBJECT_ID('staging.dim_product') IS NOT NULL DROP TABLE staging.dim_product;
CREATE TABLE staging.dim_product (
    product_id NVARCHAR(20), product_name NVARCHAR(100), category NVARCHAR(50),
    subcategory NVARCHAR(50), unit_price NVARCHAR(20), unit_cost NVARCHAR(20),
    unit_margin NVARCHAR(20), margin_pct NVARCHAR(20), price_band NVARCHAR(20),
    category_sort NVARCHAR(10)
);
GO

IF OBJECT_ID('staging.dim_branch') IS NOT NULL DROP TABLE staging.dim_branch;
CREATE TABLE staging.dim_branch (
    branch_id NVARCHAR(20), branch_name NVARCHAR(100), governorate NVARCHAR(50),
    city NVARCHAR(50), area NVARCHAR(50), region NVARCHAR(50),
    demand_index NVARCHAR(20), demand_band NVARCHAR(20), branch_label NVARCHAR(150)
);
GO

IF OBJECT_ID('staging.dim_customer') IS NOT NULL DROP TABLE staging.dim_customer;
CREATE TABLE staging.dim_customer (
    customer_id NVARCHAR(20), age_group NVARCHAR(20), customer_segment NVARCHAR(40),
    city NVARCHAR(50), acquisition_channel NVARCHAR(40), is_active NVARCHAR(5)
);
GO

IF OBJECT_ID('staging.dim_channel') IS NOT NULL DROP TABLE staging.dim_channel;
CREATE TABLE staging.dim_channel (
    channel_id NVARCHAR(20), channel_name NVARCHAR(50), base_share NVARCHAR(20),
    channel_group NVARCHAR(30)
);
GO

IF OBJECT_ID('staging.dim_payment') IS NOT NULL DROP TABLE staging.dim_payment;
CREATE TABLE staging.dim_payment (
    payment_id NVARCHAR(20), payment_method NVARCHAR(30), payment_group NVARCHAR(30)
);
GO

IF OBJECT_ID('staging.dim_promotion') IS NOT NULL DROP TABLE staging.dim_promotion;
CREATE TABLE staging.dim_promotion (
    promotion_id NVARCHAR(20), promotion_name NVARCHAR(100), promotion_type NVARCHAR(40),
    start_date NVARCHAR(30), end_date NVARCHAR(30), discount_rate NVARCHAR(20),
    duration_days NVARCHAR(10), is_always_on NVARCHAR(5), discount_pct NVARCHAR(20)
);
GO

IF OBJECT_ID('staging.dim_employee') IS NOT NULL DROP TABLE staging.dim_employee;
CREATE TABLE staging.dim_employee (
    employee_id NVARCHAR(20), branch_id NVARCHAR(20), role NVARCHAR(40), shift NVARCHAR(20)
);
GO

IF OBJECT_ID('staging.fact_sales') IS NOT NULL DROP TABLE staging.fact_sales;
CREATE TABLE staging.fact_sales (
    order_id NVARCHAR(20), line_id NVARCHAR(10), order_date NVARCHAR(30), order_time NVARCHAR(10),
    branch_id NVARCHAR(20), product_id NVARCHAR(20), customer_id NVARCHAR(20),
    channel NVARCHAR(50), payment_method NVARCHAR(30), quantity NVARCHAR(10),
    unit_price NVARCHAR(20), discount NVARCHAR(20), net_sales NVARCHAR(20), cogs NVARCHAR(20),
    gross_profit NVARCHAR(20), prep_time_min NVARCHAR(10), delivery_time_min NVARCHAR(10),
    customer_rating NVARCHAR(10), order_status NVARCHAR(20), date_key NVARCHAR(20),
    order_hour NVARCHAR(5), order_minute NVARCHAR(5), order_ts NVARCHAR(30),
    gross_sales NVARCHAR(20), discount_amount NVARCHAR(20), order_status_final NVARCHAR(20),
    is_completed_line NVARCHAR(5), is_revenue_line NVARCHAR(5), is_delivery_channel NVARCHAR(5),
    list_price NVARCHAR(20), price_source NVARCHAR(30), lines_in_order NVARCHAR(10)
);
GO

IF OBJECT_ID('staging.fact_delivery') IS NOT NULL DROP TABLE staging.fact_delivery;
CREATE TABLE staging.fact_delivery (
    order_id NVARCHAR(20), order_date NVARCHAR(30), order_time NVARCHAR(10),
    branch_id NVARCHAR(20), customer_id NVARCHAR(20), channel NVARCHAR(50),
    delivery_partner NVARCHAR(50), distance_km NVARCHAR(20), prep_time_min NVARCHAR(10),
    delivery_time_min NVARCHAR(10), total_delivery_time_min NVARCHAR(10),
    delivery_status NVARCHAR(20), customer_rating NVARCHAR(10), date_key NVARCHAR(20),
    order_hour NVARCHAR(5), is_delivered NVARCHAR(5), is_on_time_status NVARCHAR(5),
    is_within_sla NVARCHAR(5), is_failure NVARCHAR(5), delivery_speed_band NVARCHAR(20)
);
GO

IF OBJECT_ID('staging.fact_inventory') IS NOT NULL DROP TABLE staging.fact_inventory;
CREATE TABLE staging.fact_inventory (
    snapshot_month NVARCHAR(30), branch_id NVARCHAR(20), product_id NVARCHAR(20),
    opening_stock NVARCHAR(10), received_qty NVARCHAR(10), sold_qty NVARCHAR(10),
    waste_qty NVARCHAR(10), closing_stock NVARCHAR(10), snapshot_date_key NVARCHAR(20),
    available_qty NVARCHAR(10), waste_rate NVARCHAR(20), stock_turnover NVARCHAR(20),
    stock_status NVARCHAR(20), is_low_stock NVARCHAR(5), closing_stock_value NVARCHAR(20)
);
GO

IF OBJECT_ID('staging.fact_promotions') IS NOT NULL DROP TABLE staging.fact_promotions;
CREATE TABLE staging.fact_promotions (
    snapshot_month NVARCHAR(30), promotion_id NVARCHAR(20), branch_id NVARCHAR(20),
    product_id NVARCHAR(20), discount_rate NVARCHAR(20), impressions NVARCHAR(10),
    redemptions NVARCHAR(10), expected_sales_uplift NVARCHAR(20), snapshot_date_key NVARCHAR(20),
    redemption_rate NVARCHAR(20), discount_pct NVARCHAR(20), promo_start_date NVARCHAR(30),
    promo_end_date NVARCHAR(30), is_in_window NVARCHAR(5)
);
GO

IF OBJECT_ID('staging.fact_branch_operations') IS NOT NULL DROP TABLE staging.fact_branch_operations;
CREATE TABLE staging.fact_branch_operations (
    date NVARCHAR(30), branch_id NVARCHAR(20), employee_id NVARCHAR(20),
    orders_handled NVARCHAR(10), avg_prep_time_min NVARCHAR(20), waste_rate NVARCHAR(20),
    stockout_rate NVARCHAR(20), complaints NVARCHAR(10), staff_hours NVARCHAR(20),
    orders_per_staff_hour NVARCHAR(20), date_key NVARCHAR(20), day_name NVARCHAR(20),
    is_weekend_eg NVARCHAR(5), complaints_per_100_orders NVARCHAR(20)
);
GO

IF OBJECT_ID('staging.rls_useraccess') IS NOT NULL DROP TABLE staging.rls_useraccess;
CREATE TABLE staging.rls_useraccess (
    user_email NVARCHAR(120), role NVARCHAR(40), access_value NVARCHAR(40), access_scope NVARCHAR(30)
);
GO

/* ---------- B. Loading the CSV files -----------------------------------
   Set @Root to the absolute path of the project's data\processed folder.
   BULK INSERT needs read permission on that folder for the SQL Server
   service account, and the server must be able to see the path (a local
   drive, or a share for a named instance). If BULK INSERT is blocked by
   policy, use the Import Flat File wizard into the same staging tables.
   ---------------------------------------------------------------------- */
DECLARE @Root NVARCHAR(400) = N'C:\BLABAN_DAHEMA_ANALYTICS\data\processed\';
DECLARE @Sql NVARCHAR(MAX) = N'';

DECLARE @files TABLE (tbl SYSNAME, file SYSNAME);
INSERT INTO @files (tbl, file) VALUES
 ('dim_date','dim_date.csv'), ('dim_product','dim_product.csv'), ('dim_branch','dim_branch.csv'),
 ('dim_customer','dim_customer.csv'), ('dim_channel','dim_channel.csv'),
 ('dim_payment','dim_payment.csv'), ('dim_promotion','dim_promotion.csv'),
 ('dim_employee','dim_employee.csv'), ('fact_sales','fact_sales.csv'),
 ('fact_delivery','fact_delivery.csv'), ('fact_inventory','fact_inventory.csv'),
 ('fact_promotions','fact_promotions.csv'), ('fact_branch_operations','fact_branch_operations.csv'),
 ('rls_useraccess','rls_useraccess.csv');

DECLARE @tbl SYSNAME, @file SYSNAME;
DECLARE cur CURSOR LOCAL FAST_FORWARD FOR SELECT tbl, file FROM @files;
OPEN cur;
FETCH NEXT FROM cur INTO @tbl, @file;
WHILE @@FETCH_STATUS = 0
BEGIN
    SET @Sql = N'TRUNCATE TABLE staging.' + QUOTENAME(@tbl) + N';
        BULK INSERT staging.' + QUOTENAME(@tbl) + N' FROM ''' + @Root + @file + N'''
        WITH (FORMAT = ''CSV'', FIRSTROW = 2, FIELDQUOTE = ''"'', TABLOCK,
              CODEPAGE = ''65001'', ROWTERMINATOR = ''0x0a'');';
    BEGIN TRY
        EXEC sp_executesql @Sql;
        EXEC dw.usp_LogStep @StepName = N'loaded staging.' + @tbl;
    END TRY
    BEGIN CATCH
        PRINT CONCAT('FAILED loading staging.', @tbl, ': ', ERROR_MESSAGE());
    END CATCH;
    FETCH NEXT FROM cur INTO @tbl, @file;
END
CLOSE cur; DEALLOCATE cur;
GO

/* Quick row-count check: these must match data/processed/_manifest.csv */
SELECT 'staging.fact_sales' AS tbl, COUNT(*) AS rows FROM staging.fact_sales
UNION ALL SELECT 'staging.fact_delivery', COUNT(*) FROM staging.fact_delivery
UNION ALL SELECT 'staging.fact_inventory', COUNT(*) FROM staging.fact_inventory
UNION ALL SELECT 'staging.fact_promotions', COUNT(*) FROM staging.fact_promotions
UNION ALL SELECT 'staging.fact_branch_operations', COUNT(*) FROM staging.fact_branch_operations
UNION ALL SELECT 'staging.dim_customer', COUNT(*) FROM staging.dim_customer;
GO
