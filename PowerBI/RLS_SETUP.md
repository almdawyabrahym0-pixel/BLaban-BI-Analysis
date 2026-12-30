# Row-level security: what exists and how to switch it on

**State of the repository (checked 30 December 2026):** the semantic model in
`BLaban.SemanticModel/model.bim` has no `roles` collection, so opening `BLaban.pbip` enforces no row-level
security. The security design itself is complete in two places:

- `DAX/RLS_Roles.dax` holds the three filter expressions and the test identities.
- `SQL/07_rls.sql` creates `dw.RLS_UserAccess`, the mapping table the expressions read.
- `Data/rls_useraccess.csv` is the exported mapping, 8 rows.

Power BI Desktop was not available where this project was built, so the roles could not be created and tested
there. Adding them to the model by hand without opening it risks a malformed PBIP, so this page records exactly
what to add instead of guessing at the file.

## The three roles

| Role | Filter on `Dim Branch` | Who it covers |
|---|---|---|
| HQ | `TRUE()` (all branches) | head office |
| Regional Manager | `'Dim Branch'[Region] = <the user's Access Value where Access Scope = "Region">` | a regional manager |
| Branch Manager | `'Dim Branch'[Branch ID] = <the user's Access Value where Access Scope = "Branch">` | one branch |

The exact expressions are in `DAX/RLS_Roles.dax`, copied from there:

```
-- Regional Manager
VAR UserEmail = USERPRINCIPALNAME()
VAR UserRegion =
    CALCULATE(
        SELECTEDVALUE( 'RLS User Access'[Access Value] ),
        'RLS User Access'[User Email] = UserEmail,
        'RLS User Access'[Access Scope] = "Region"
    )
RETURN
    'Dim Branch'[Region] = UserRegion

-- Branch Manager
VAR UserEmail = USERPRINCIPALNAME()
VAR UserBranch =
    CALCULATE(
        SELECTEDVALUE( 'RLS User Access'[Access Value] ),
        'RLS User Access'[User Email] = UserEmail,
        'RLS User Access'[Access Scope] = "Branch"
    )
RETURN
    'Dim Branch'[Branch ID] = UserBranch
```

## Steps in Power BI Desktop

1. Open `PowerBI/BLaban.pbip`.
2. Modeling -> Manage roles -> New role, three times: `HQ`, `Regional Manager`, `Branch Manager`.
3. For each role, select the table `Dim Branch` and paste the matching expression from `DAX/RLS_Roles.dax`.
4. Modeling -> View as role, and test with the three identities below.
5. Save, then publish the report with the roles.

## Test identities

| Identity | Expected result |
|---|---|
| `hq@blaban-demo.local` | all 30 branches |
| `cairo@blaban-demo.local` | the 6 Cairo branches |
| `br001@blaban-demo.local` | `BR001` only |

## Behaviour worth knowing

`SELECTEDVALUE` returns blank when a user has no row in `RLS User Access`, and `'Dim Branch'[Region] = BLANK()`
is false for every row, so an unmapped user sees nothing. That is fail-closed, which is the safe direction, but a
new starter sees an empty report until their row is added.

## The TMSL shape, if you add the roles with a tool instead of Desktop

This is the structure the model would carry. It is written from the expressions above and has **not** been applied
to `model.bim` or validated in Desktop.

```json
"roles": [
  {
    "name": "HQ",
    "modelPermission": "read",
    "tablePermissions": [
      { "name": "Dim Branch", "filterExpression": "TRUE()" }
    ]
  },
  {
    "name": "Regional Manager",
    "modelPermission": "read",
    "tablePermissions": [
      { "name": "Dim Branch", "filterExpression": "VAR UserEmail = USERPRINCIPALNAME() VAR UserRegion = CALCULATE( SELECTEDVALUE( 'RLS User Access'[Access Value] ), 'RLS User Access'[User Email] = UserEmail, 'RLS User Access'[Access Scope] = \"Region\" ) RETURN 'Dim Branch'[Region] = UserRegion" }
    ]
  },
  {
    "name": "Branch Manager",
    "modelPermission": "read",
    "tablePermissions": [
      { "name": "Dim Branch", "filterExpression": "VAR UserEmail = USERPRINCIPALNAME() VAR UserBranch = CALCULATE( SELECTEDVALUE( 'RLS User Access'[Access Value] ), 'RLS User Access'[User Email] = UserEmail, 'RLS User Access'[Access Scope] = \"Branch\" ) RETURN 'Dim Branch'[Branch ID] = UserBranch" }
    ]
  }
]
```
