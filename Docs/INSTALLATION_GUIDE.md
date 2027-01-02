# Installation Guide

## 1. Prerequisites

| Tool | Version | Needed for |
|---|---|---|
| Python | 3.10 or later | pipeline and app |
| Power BI Desktop | 2.159.1231.0 or later | the report |
| SQL Server | 2019 or later (optional) | the warehouse |
| Excel | any | viewing the raw workbook |

## 2. Python

```bash
cd BLABAN_DAHEMA_ANALYTICS
python -m venv .venv
# Windows
.venv\Scripts\activate
# macOS / Linux
source .venv/bin/activate

pip install -r requirements.txt
```

## 3. Run the pipeline

```bash
python src/run_pipeline.py
```

Expected: five stages, about 40 seconds, ending in `Pipeline SUCCESS`.
Outputs land in `data/processed/` (14 CSVs) and `data/quality_reports/` (five reports).

Verify:

```bash
python -c "import pandas as pd; print(pd.read_csv('data/processed/_manifest.csv').rows.sum())"
# 131742
```

## 4. Open the report

1. Open `power_bi/BLaban.pbip` in Power BI Desktop.
2. If prompted to upgrade the project format, accept.
3. **Transform data → Edit parameters → CsvRoot** — set it to your own
   `...\data\processed` path if the project is not at `C:\BLABAN_DAHEMA_ANALYTICS`.
4. **Refresh**. The model loads 14 tables.
5. Check **Modeling → Manage roles** shows the three RLS roles.
6. Capture the seven screenshots listed in `POWER_BI_DOCUMENTATION.md`.

## 5. Run the app

```bash
streamlit run streamlit/app.py
```

Opens on `http://localhost:8501`. It reads the same CSVs, so run the pipeline first.

## 6. SQL Server (optional)

The seven scripts (`01_database.sql` … `07_rls.sql`) are described in `SQL_DOCUMENTATION.md` but are not
included in this repository, so this section is a description of the layer, not a runnable recipe.

1. Open SQL Server Management Studio.
2. Edit `@Root` in `02_staging.sql` to your `data\processed` folder.
3. Run `01` → `07` in order.
4. Check `SELECT * FROM dw.vw_KPI_Snapshot;` against the figures in `README.md`.

## 7. Folder map

```
BLABAN_DAHEMA_ANALYTICS/
├── data/{raw,processed,quality_reports}
├── src/            NOT IN THIS REPOSITORY (inspect · clean · validate · profile · export · run_pipeline)
├── sql/            NOT IN THIS REPOSITORY (01 … 07)
├── power_bi/       BLaban.pbip · SemanticModel · Report · dax · themes · screenshots
├── streamlit/      app.py · assets · .streamlit/config.toml
├── presentation/   PPTX · PDF · charts · screenshots
├── documentation/  this folder
├── assets/         DA.HEMA wordmark (SVG + PNG) and the original JPEG
├── requirements.txt
├── run_project.bat
└── README.md
```
