/* ============================================================================
   B.Laban Business Intelligence & Data Analytics
   01_database.sql — database, schemas and load configuration
   Target: Microsoft SQL Server 2019 or later (compatibility level 150+)

   Run order: 01 -> 02 -> 03 -> 04 -> 05 -> 06 -> 07
   Prepared by: DA.HEMA  |  Project: B.Laban Analytics
   ========================================================================== */

IF DB_ID('BLabanAnalytics') IS NULL
BEGIN
    CREATE DATABASE BLabanAnalytics;
END;
GO

ALTER DATABASE BLabanAnalytics SET RECOVERY SIMPLE;
GO

USE BLabanAnalytics;
GO

/* Two schemas: staging holds exactly what the CSV files contain (all text),
   dw holds the typed star schema. The split means a failed type conversion
   never destroys data that already loaded. */
IF SCHEMA_ID('staging') IS NULL EXEC('CREATE SCHEMA staging;');
GO
IF SCHEMA_ID('dw') IS NULL EXEC('CREATE SCHEMA dw;');
GO

/* Helper used by the load scripts to report progress. */
IF OBJECT_ID('dw.usp_LogStep') IS NULL
    EXEC('CREATE PROCEDURE dw.usp_LogStep AS BEGIN SET NOCOUNT ON; END;');
GO
ALTER PROCEDURE dw.usp_LogStep
    @StepName NVARCHAR(200),
    @RowCount INT = NULL
AS
BEGIN
    SET NOCOUNT ON;
    PRINT CONCAT(CONVERT(NVARCHAR(19), SYSDATETIME(), 120), '  |  ',
                 @StepName, CASE WHEN @RowCount IS NULL THEN ''
                                 ELSE CONCAT('  |  rows: ', @RowCount) END);
END;
GO

PRINT 'Database BLabanAnalytics ready (schemas: staging, dw).';
GO
