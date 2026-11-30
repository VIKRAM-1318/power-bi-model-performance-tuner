"""Unit tests for scripts/validate_metadata_csv.py."""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

from validate_metadata_csv import main, validate_metadata_csv  # noqa: E402


def test_sample_model_metadata_is_valid() -> None:
    sample = ROOT / "sample_data" / "sample_model_metadata.csv"
    errors = validate_metadata_csv(sample)
    assert errors == []
    assert main(["--input", str(sample)]) == 0


def test_distinct_exceeding_row_count_fails(tmp_path: Path) -> None:
    bad_csv = tmp_path / "bad.csv"
    bad_csv.write_text(
        "table_name,column_name,data_type,row_count,distinct_count,relationship_type,"
        "cross_filter_direction,is_used_in_reports,is_partitioned\n"
        "Sales,CustomerID,Int64,100,250,many-to-one,single,true,false\n",
        encoding="utf-8",
    )
    errors = validate_metadata_csv(bad_csv)
    assert len(errors) == 1
    assert "exceeds row_count" in errors[0]
    assert main(["--input", str(bad_csv)]) == 1


def test_missing_column_fails(tmp_path: Path) -> None:
    bad_csv = tmp_path / "missing_col.csv"
    bad_csv.write_text("table_name,column_name\nSales,OrderID\n", encoding="utf-8")
    errors = validate_metadata_csv(bad_csv)
    assert len(errors) == 1
    assert "Missing required column" in errors[0]
