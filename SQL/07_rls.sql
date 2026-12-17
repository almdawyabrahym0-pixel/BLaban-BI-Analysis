/* ============================================================================
   07_rls.sql — Row-Level Security
   Three access levels, all driven by one mapping table:
     HQ                 Access_Scope = 'All Branches'  -> sees every branch
     Regional Manager   Access_Scope = 'Region'        -> sees their region
     Branch Manager     Access_Scope = 'Branch'        -> sees their branch
   Adding a user is an INSERT into dw.RLS_UserAccess; no new role is needed.
   The same pattern is implemented in Power BI (power_bi/dax/RLS_Roles.dax).
   ========================================================================== */
USE BLabanAnalytics;
GO

/* ---------- 1. The predicate -------------------------------------------
   Returns one row (Granted = 1) when the caller may see the given branch.
   USER_NAME() is the database principal; if you deploy with contained users
   whose names are email addresses, replace it with USERPRINCIPALNAME().
   ---------------------------------------------------------------------- */
CREATE OR ALTER FUNCTION dw.fn_BranchFilter (@Branch_ID CHAR(5))
RETURNS TABLE
WITH SCHEMABINDING
AS
RETURN
    SELECT 1 AS Granted
    WHERE EXISTS (
        SELECT 1
        FROM dw.RLS_UserAccess u
        JOIN dw.Dim_Branch b ON b.Branch_ID = @Branch_ID
        WHERE u.User_Email = CAST(USER_NAME() AS VARCHAR(120))
          AND (    u.Access_Scope = 'All Branches'
                OR (u.Access_Scope = 'Region' AND b.Region      = u.Access_Value)
                OR (u.Access_Scope = 'Branch' AND b.Branch_ID   = u.Access_Value) )
    );
GO

/* ---------- 2. Apply it to every branch-keyed table -------------------- */
IF EXISTS (SELECT 1 FROM sys.security_policies WHERE name = 'SalesBranchPolicy')
    DROP SECURITY POLICY dw.SalesBranchPolicy;
GO
CREATE SECURITY POLICY dw.SalesBranchPolicy
    ADD FILTER PREDICATE dw.fn_BranchFilter(Branch_ID) ON dw.Fact_Sales,
    ADD FILTER PREDICATE dw.fn_BranchFilter(Branch_ID) ON dw.Fact_Delivery,
    ADD FILTER PREDICATE dw.fn_BranchFilter(Branch_ID) ON dw.Fact_Inventory,
    ADD FILTER PREDICATE dw.fn_BranchFilter(Branch_ID) ON dw.Fact_Promotions,
    ADD FILTER PREDICATE dw.fn_BranchFilter(Branch_ID) ON dw.Fact_Branch_Operations,
    ADD FILTER PREDICATE dw.fn_BranchFilter(Branch_ID) ON dw.Dim_Branch
    WITH (STATE = ON);
GO

/* ---------- 3. Users ---------------------------------------------------
   Adapt the login names to your environment. Contained users are shown;
   for Windows/AD accounts use CREATE USER [DOMAIN\name] FROM LOGIN [...].
   ---------------------------------------------------------------------- */
-- CREATE USER [hq@blaban-demo.local]        WITH PASSWORD = 'ChangeThis!2026';
-- CREATE USER [cairo@blaban-demo.local]     WITH PASSWORD = 'ChangeThis!2026';
-- CREATE USER [br001@blaban-demo.local]     WITH PASSWORD = 'ChangeThis!2026';
-- CREATE ROLE dw_reader;
-- GRANT SELECT ON SCHEMA::dw TO dw_reader;
-- ALTER ROLE dw_reader ADD MEMBER [hq@blaban-demo.local];
-- ALTER ROLE dw_reader ADD MEMBER [cairo@blaban-demo.local];
-- ALTER ROLE dw_reader ADD MEMBER [br001@blaban-demo.local];
GO

/* ---------- 4. Verification -------------------------------------------
   Which branches does each configured user resolve to? This must match the
   Access_Value in dw.RLS_UserAccess, and it is the table shown on the
   "Workforce Operations" page of the report.
   ---------------------------------------------------------------------- */
SELECT * FROM dw.vw_RLS_BranchMap ORDER BY User_Email, Branch_ID;
GO

/* To prove the filter works, run these as two different users:
   EXECUTE AS USER = 'br001@blaban-demo.local';
   SELECT Branch_ID, SUM(Net_Sales) FROM dw.Fact_Sales GROUP BY Branch_ID;  -- 1 branch
   REVERT;
   EXECUTE AS USER = 'hq@blaban-demo.local';
   SELECT COUNT(DISTINCT Branch_ID) FROM dw.Fact_Sales;                     -- 30 branches
   REVERT;
*/
