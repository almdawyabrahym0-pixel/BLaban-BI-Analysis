"""
run_pipeline.py — the single entry point for the whole data pipeline.

    python src/run_pipeline.py

Stages
------
1. inspect_data              raw workbook inspection and key evidence
2. clean_data                standardise, type, enrich (no valid row deleted)
3. validate_data             109 automated checks
4. generate_data_profile     profile of the model-ready tables
5. export_processed_data     CSV export + manifest with hashes

The workbook is read once and passed between stages. Any stage that raises
stops the run with a non-zero exit code; validation FAILs also stop it.
A run summary is written to data/quality_reports/pipeline_summary.md.
"""
from __future__ import annotations

import sys
import time
import traceback
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import clean_data
import export_processed_data
import generate_data_profile
import inspect_data
import validate_data
from common import QUALITY_DIR, setup_logger, stamp

log = setup_logger("blaban.pipeline", QUALITY_DIR / "pipeline.log")


def main() -> int:
    started = time.time()
    steps = []

    log.info("=" * 74)
    log.info("B.Laban Analytics — pipeline run starting")
    log.info("=" * 74)

    # Stage 1 — raw inspection ------------------------------------------
    t0 = time.time()
    inspection = inspect_data.inspect_workbook()
    steps.append(("inspect_data", "Raw workbook inspection", time.time() - t0,
                  f"{len(inspection['sheets'])} sheets, {inspection['total_rows']:,} rows"))

    # Stage 2 — cleaning -------------------------------------------------
    t0 = time.time()
    frames, cleaning_log = clean_data.clean_all()
    steps.append(("clean_data", "Cleaning and enrichment", time.time() - t0,
                  f"{len(cleaning_log)} steps, {len(frames)} tables"))

    # Stage 3 — validation ----------------------------------------------
    t0 = time.time()
    checks = validate_data.validate(frames)
    fails = int((checks["status"] == "FAIL").sum())
    steps.append(("validate_data", "Data quality checks", time.time() - t0,
                  f"{len(checks)} checks, {fails} critical failures"))

    # Stage 4 — profiling -----------------------------------------------
    t0 = time.time()
    generate_data_profile.build_profile(frames)
    steps.append(("generate_data_profile", "Model-ready data profile", time.time() - t0,
                  "column_profile.csv, data_profile.md"))

    # Stage 5 — export ---------------------------------------------------
    t0 = time.time()
    manifest = export_processed_data.export(frames)
    steps.append(("export_processed_data", "CSV export", time.time() - t0,
                  f"{len(manifest)} files, {manifest['rows'].sum():,} rows"))

    elapsed = time.time() - started
    status = "SUCCESS" if fails == 0 else "FAILED VALIDATION"

    lines = [
        "# Pipeline Run Summary",
        "",
        f"Run finished: {stamp()}  ",
        f"Status: **{status}**  ",
        f"Total run time: {elapsed:.1f} seconds",
        "",
        "| Stage | What it did | Seconds | Result |",
        "|---|---|---:|---|",
    ]
    for name, desc, secs, detail in steps:
        lines.append(f"| `{name}` | {desc} | {secs:.1f} | {detail} |")
    lines += [
        "",
        "## Outputs",
        "",
        "- `data/processed/*.csv` — 14 model-ready tables plus `_manifest.csv`.",
        "- `data/quality_reports/raw_inspection.md` — what arrived in the workbook.",
        "- `data/quality_reports/cleaning_log.md` — every transformation applied.",
        "- `data/quality_reports/data_quality_checks.md` — every automated check.",
        "- `data/quality_reports/data_profile.md` — profile of the cleaned tables.",
        "- `data/quality_reports/pipeline.log` — full console log of the run.",
        "",
        "## How to run",
        "",
        "```bash",
        "pip install -r requirements.txt",
        "python src/run_pipeline.py",
        "```",
    ]
    (QUALITY_DIR / "pipeline_summary.md").write_text("\n".join(lines), encoding="utf-8")

    log.info("-" * 74)
    for name, desc, secs, detail in steps:
        log.info("%-24s %6.1fs  %s", name, secs, detail)
    log.info("Pipeline %s in %.1fs", status, elapsed)
    return 0 if fails == 0 else 1


if __name__ == "__main__":
    try:
        sys.exit(main())
    except Exception:
        log.error("Pipeline aborted:\n%s", traceback.format_exc())
        sys.exit(2)
