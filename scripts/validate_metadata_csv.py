"""Showcase schema validator for Power BI model-metadata CSV files (stdlib only).

Validates required columns, non-negative integer row/distinct counts,
distinct_count <= row_count consistency, and allowed relationship/filter enums.
"""

from __future__ import annotations

import argparse
import csv
import sys
from pathlib import Path

REQUIRED_COLUMNS = (
    "table_name",
    "column_name",
    "data_type",
    "row_count",
    "distinct_count",
    "relationship_type",
    "cross_filter_direction",
    "is_used_in_reports",
    "is_partitioned",
)
VALID_REL_TYPES = {"none", "one-to-many", "many-to-one", "many-to-many", "one-to-one"}
VALID_FILTER_DIRS = {"none", "single", "both"}
VALID_BOOLS = {"true", "false"}


def validate_metadata_csv(path: Path) -> list[str]:
    """Return a list of schema/consistency error messages (empty list if valid)."""
    if not path.exists():
        return [f"Input file not found: {path}"]

    errors: list[str] = []
    with path.open("r", encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle)
        if not reader.fieldnames:
            return ["CSV file is empty or missing header row."]

        missing_cols = [c for c in REQUIRED_COLUMNS if c not in reader.fieldnames]
        if missing_cols:
            return [f"Missing required column(s): {', '.join(missing_cols)}"]

        row_total = 0
        for row_num, row in enumerate(reader, start=2):
            row_total += 1
            table = (row.get("table_name") or "").strip()
            col = (row.get("column_name") or "").strip()
            if not table or not col:
                errors.append(f"Row {row_num}: table_name and column_name must be non-empty.")

            try:
                rows_val = int((row.get("row_count") or "").strip())
                distinct_val = int((row.get("distinct_count") or "").strip())
                if rows_val < 0 or distinct_val < 0:
                    errors.append(f"Row {row_num}: row_count and distinct_count must be >= 0.")
                elif distinct_val > rows_val:
                    errors.append(
                        f"Row {row_num}: distinct_count ({distinct_val}) exceeds row_count ({rows_val})."
                    )
            except ValueError:
                errors.append(f"Row {row_num}: row_count and distinct_count must be integers.")

            rel = (row.get("relationship_type") or "").strip().lower()
            if rel not in VALID_REL_TYPES:
                errors.append(f"Row {row_num}: invalid relationship_type '{rel}'.")

            flt = (row.get("cross_filter_direction") or "").strip().lower()
            if flt not in VALID_FILTER_DIRS:
                errors.append(f"Row {row_num}: invalid cross_filter_direction '{flt}'.")

            for bool_col in ("is_used_in_reports", "is_partitioned"):
                bval = (row.get(bool_col) or "").strip().lower()
                if bval not in VALID_BOOLS:
                    errors.append(f"Row {row_num}: {bool_col} must be 'true' or 'false' (got '{bval}').")

        if row_total == 0:
            errors.append("CSV contains header only and no data rows.")

    return errors


def main(argv: list[str] | None = None) -> int:
    """CLI entrypoint for validating a model-metadata CSV."""
    parser = argparse.ArgumentParser(
        description="Validate Power BI model-metadata CSV schema before tuning."
    )
    parser.add_argument("--input", required=True, type=Path, help="Path to model-metadata CSV.")
    args = parser.parse_args(argv)

    errors = validate_metadata_csv(args.input)
    if errors:
        for err in errors:
            print(f"FAIL: {err}", file=sys.stderr)
        return 1

    print(f"PASS: {args.input} matches the model-metadata schema (0 errors).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
