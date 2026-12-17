"""
common.py — shared configuration, constants and helpers for the B.Laban pipeline.

Every module in src/ imports from here so that paths, sheet names, key
definitions and logging behave identically in every stage.
"""
from __future__ import annotations

import logging
import sys
from datetime import date, datetime
from pathlib import Path
from typing import Dict, List

import pandas as pd

# --------------------------------------------------------------------------
# Paths
# --------------------------------------------------------------------------
SRC_DIR = Path(__file__).resolve().parent
PROJECT_ROOT = SRC_DIR.parent
DATA_DIR = PROJECT_ROOT / "data"
RAW_DIR = DATA_DIR / "raw"
PROCESSED_DIR = DATA_DIR / "processed"
QUALITY_DIR = DATA_DIR / "quality_reports"

for _d in (RAW_DIR, PROCESSED_DIR, QUALITY_DIR):
    _d.mkdir(parents=True, exist_ok=True)

# --------------------------------------------------------------------------
# Source workbook
# --------------------------------------------------------------------------
DEFAULT_WORKBOOK = RAW_DIR / "BLaban_Analytics_Synthetic_Dataset.xlsx"

DATA_SHEETS: List[str] = [
    "Dim_Product",
    "Dim_Branch",
    "Dim_Customer",
    "Dim_Date",
    "Dim_Channel",
    "Dim_Payment",
    "Dim_Promotion",
    "Dim_Employee",
    "Fact_Sales",
    "Fact_Inventory",
    "Fact_Delivery",
    "Fact_Promotions",
    "Fact_Branch_Operations",
    "RLS_UserAccess",
]

#: Primary key of every table. Used by inspect, validate and the SQL DDL.
PRIMARY_KEYS: Dict[str, List[str]] = {
    "Dim_Product": ["Product_ID"],
    "Dim_Branch": ["Branch_ID"],
    "Dim_Customer": ["Customer_ID"],
    "Dim_Date": ["Date"],
    "Dim_Channel": ["Channel_ID"],
    "Dim_Payment": ["Payment_ID"],
    "Dim_Promotion": ["Promotion_ID"],
    "Dim_Employee": ["Employee_ID"],
    "RLS_UserAccess": ["UserEmail"],
    "Fact_Sales": ["Order_ID", "Line_ID"],
    "Fact_Inventory": ["Snapshot_Month", "Branch_ID", "Product_ID"],
    "Fact_Delivery": ["Order_ID"],
    "Fact_Promotions": ["Snapshot_Month", "Promotion_ID", "Branch_ID", "Product_ID"],
    "Fact_Branch_Operations": ["Date", "Branch_ID", "Employee_ID"],
}

#: (fact_table, fact_column, dim_table, dim_column)
FOREIGN_KEYS = [
    ("Fact_Sales", "Branch_ID", "Dim_Branch", "Branch_ID"),
    ("Fact_Sales", "Product_ID", "Dim_Product", "Product_ID"),
    ("Fact_Sales", "Customer_ID", "Dim_Customer", "Customer_ID"),
    ("Fact_Sales", "Order_Date", "Dim_Date", "Date"),
    ("Fact_Sales", "Channel", "Dim_Channel", "Channel_Name"),
    ("Fact_Sales", "Payment_Method", "Dim_Payment", "Payment_Method"),
    ("Fact_Inventory", "Branch_ID", "Dim_Branch", "Branch_ID"),
    ("Fact_Inventory", "Product_ID", "Dim_Product", "Product_ID"),
    ("Fact_Inventory", "Snapshot_Month", "Dim_Date", "Date"),
    ("Fact_Delivery", "Branch_ID", "Dim_Branch", "Branch_ID"),
    ("Fact_Delivery", "Customer_ID", "Dim_Customer", "Customer_ID"),
    ("Fact_Delivery", "Order_ID", "Fact_Sales", "Order_ID"),
    ("Fact_Delivery", "Order_Date", "Dim_Date", "Date"),
    ("Fact_Delivery", "Channel", "Dim_Channel", "Channel_Name"),
    ("Fact_Promotions", "Branch_ID", "Dim_Branch", "Branch_ID"),
    ("Fact_Promotions", "Product_ID", "Dim_Product", "Product_ID"),
    ("Fact_Promotions", "Promotion_ID", "Dim_Promotion", "Promotion_ID"),
    ("Fact_Promotions", "Snapshot_Month", "Dim_Date", "Date"),
    ("Fact_Branch_Operations", "Branch_ID", "Dim_Branch", "Branch_ID"),
    ("Fact_Branch_Operations", "Employee_ID", "Dim_Employee", "Employee_ID"),
    ("Fact_Branch_Operations", "Date", "Dim_Date", "Date"),
    ("Dim_Employee", "Branch_ID", "Dim_Branch", "Branch_ID"),
]

#: Columns that must never be null in the cleaned output.
REQUIRED_COLUMNS = {
    "Dim_Product": ["Product_ID", "Product_Name", "Category", "Unit_Price", "Unit_Cost"],
    "Dim_Branch": ["Branch_ID", "Branch_Name", "Region"],
    "Dim_Customer": ["Customer_ID", "Customer_Segment"],
    "Dim_Date": ["Date"],
    "Dim_Channel": ["Channel_ID", "Channel_Name"],
    "Dim_Payment": ["Payment_ID", "Payment_Method"],
    "Dim_Promotion": ["Promotion_ID", "Promotion_Name"],
    "Dim_Employee": ["Employee_ID", "Branch_ID"],
    "Fact_Sales": [
        "Order_ID", "Line_ID", "Order_Date", "Branch_ID", "Product_ID",
        "Customer_ID", "Quantity", "Unit_Price", "Net_Sales", "COGS", "Gross_Profit",
    ],
    "Fact_Inventory": ["Snapshot_Month", "Branch_ID", "Product_ID", "Closing_Stock"],
    "Fact_Delivery": ["Order_ID", "Branch_ID", "Delivery_Status", "Total_Delivery_Time_Min"],
    "Fact_Promotions": ["Snapshot_Month", "Promotion_ID", "Branch_ID", "Product_ID"],
    "Fact_Branch_Operations": ["Date", "Branch_ID", "Employee_ID", "Orders_Handled"],
    "RLS_UserAccess": ["UserEmail", "Role", "Access_Value"],
}

# --------------------------------------------------------------------------
# Business constants (documented assumptions, see DATA_QUALITY_REPORT.md)
# --------------------------------------------------------------------------
EGYPT_WEEKEND_DAYS = ("Friday", "Saturday")   # Egypt's official weekend
DELIVERY_SLA_MINUTES = 45                      # internal on-time threshold
LOW_STOCK_THRESHOLD = 50                       # units at month end
CRITICAL_STOCK_THRESHOLD = 30                  # units at month end
DELIVERY_CHANNELS = ("Delivery", "Website/App", "Call Center")
ON_PREMISE_CHANNELS = ("Walk-in", "Pickup")
DATA_START = date(2025, 1, 1)
DATA_END = date(2025, 12, 31)


# --------------------------------------------------------------------------
# Logging
# --------------------------------------------------------------------------
def setup_logger(name: str = "blaban", log_file: Path | None = None, level: int = logging.INFO) -> logging.Logger:
    """Return a logger that writes to the console and (optionally) to a file."""
    logger = logging.getLogger(name)
    logger.setLevel(level)
    logger.handlers.clear()
    fmt = logging.Formatter("%(asctime)s | %(levelname)-7s | %(name)s | %(message)s", "%H:%M:%S")

    console = logging.StreamHandler(stream=sys.stdout)
    console.setFormatter(fmt)
    logger.addHandler(console)

    if log_file is not None:
        log_file.parent.mkdir(parents=True, exist_ok=True)
        file_handler = logging.FileHandler(log_file, mode="a", encoding="utf-8")
        file_handler.setFormatter(fmt)
        logger.addHandler(file_handler)
    return logger


# --------------------------------------------------------------------------
# Loading helpers
# --------------------------------------------------------------------------
def find_workbook(path: Path | str | None = None) -> Path:
    """Return the source workbook, falling back to the first .xlsx in data/raw."""
    if path:
        p = Path(path)
        if p.exists():
            return p
        raise FileNotFoundError(f"Workbook not found: {p}")
    if DEFAULT_WORKBOOK.exists():
        return DEFAULT_WORKBOOK
    candidates = sorted(RAW_DIR.glob("*.xlsx"))
    if not candidates:
        raise FileNotFoundError(
            f"No .xlsx workbook found in {RAW_DIR}. Place the B.Laban dataset there."
        )
    return candidates[0]


def read_raw_workbook(path: Path | str | None = None) -> Dict[str, pd.DataFrame]:
    """Read every data sheet of the workbook into a dict of DataFrames."""
    workbook = find_workbook(path)
    frames: Dict[str, pd.DataFrame] = {}
    with pd.ExcelFile(workbook) as xl:
        available = set(xl.sheet_names)
        for sheet in DATA_SHEETS:
            if sheet in available:
                frames[sheet] = xl.parse(sheet)
    missing = [s for s in DATA_SHEETS if s not in frames]
    if missing:
        raise ValueError(f"Workbook is missing required sheets: {missing}")
    return frames


def read_processed(name: str) -> pd.DataFrame:
    """Read one processed CSV produced by export_processed_data.py."""
    path = PROCESSED_DIR / f"{name}.csv"
    if not path.exists():
        raise FileNotFoundError(
            f"{path.name} not found. Run `python src/run_pipeline.py` first."
        )
    return pd.read_csv(path, parse_dates=["Date"] if name == "dim_date" else None)


def stamp() -> str:
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")
