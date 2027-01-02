# Runbook: from nothing to the dashboard

Every command below is written to run from a fresh clone on Windows, macOS or Linux. Where a step
needs the full dataset, it says so.

## 1. Prerequisites

- Python 3.10 or newer.
- Microsoft SQL Server with ODBC Driver 17 for the warehouse half.
- Power BI Desktop 2.159.1231.0 or later to open the PBIP.

## 2. Get the code

```bash
git clone https://github.com/almdawyabrahym0-pixel/BLaban-BI-Analysis.git
cd BLaban-BI-Analysis
```

## 3. Python environment

```bash
python -m venv .venv
# Windows
.venv\Scripts\activate
# macOS / Linux
source .venv/bin/activate
```

## 4. Install dependencies

```bash
pip install -r Python/requirements.txt
pip install -r App/requirements.txt   # Streamlit portal
```

## 5. Get the data

Nothing to download: the ETL generates the 14 tables from the workbook that ships with the project and writes them into `Data/`. Re-running it reproduces the same files and the same manifest hashes.

## 6. Run the pipeline

```bash
python src/run_pipeline.py               # ~40 s: inspect, clean, validate, profile, export (pipeline not in this repository)
python Scripts/build_dashboard.py --data Data   # rebuild index.html
```

## 7. Load the model (SQL Server, optional)

Run `SQL/` in order: database, staging, dimensions, facts, views, indexes, then the row-level security script. The scripts expect the CSVs in `Data/` and a SQL Server instance you control.

## 8. Rebuild the dashboard page

```bash
python Scripts/build_dashboard.py --data Data
```

## 9. Open it

- Portal: `cd App && streamlit run app.py`
- Static page: open `index.html`, or the [published version](https://almdawyabrahym0-pixel.github.io/BLaban-BI-Analysis/).
- Power BI: File -> Open -> `PowerBI/BLaban.pbip`, then point the connection at your SQL Server instance.

## Troubleshooting

- **`run_pipeline.py` cannot find the workbook.** Run it from the repository root; the paths are relative.
- **The PBIP opens without data.** The semantic model expects the tables on SQL Server; set the connection first.
- **A manifest hash mismatch.** Re-export rather than editing a CSV by hand: the manifest is the contract.
