"""Table structure checks: what a program can decide, and what it cannot."""

from __future__ import annotations

from pathlib import Path

import pytest

from research_workbench.compliance import check_table_file
from research_workbench.errors import ValidationError
from research_workbench.standards import find, load_registry

REPO_ROOT = Path(__file__).resolve().parents[2]


def write(tmp_path, name, text):
    path = tmp_path / name
    path.write_text(text, encoding="utf-8", newline="\n")
    return path


def pku():
    return find(load_registry(REPO_ROOT), "pku_thesis")


def rules(report) -> list[str]:
    return [item["rule"] for item in report["findings"]]


def test_a_clean_table_has_no_findings(tmp_path):
    path = write(tmp_path, "t.csv", "温度 (°C),相组成,备注\n350,V2O5,ok\n500,VO2,ok\n")
    report = check_table_file(path, pku())
    assert report["findings"] == []
    assert report["rows"] == 2
    assert report["columns"] == 3


def test_a_ragged_row_is_reported(tmp_path):
    path = write(tmp_path, "t.csv", "a,b,c\n1,2,3\n4,5\n")
    report = check_table_file(path)
    assert "rectangular" in rules(report)
    # The header is line 1, so the short row is the third line of the file.
    assert "[3]" in report["findings"][0]["detail"]


def test_an_empty_header_cell_is_reported(tmp_path):
    path = write(tmp_path, "t.csv", "a,,c\n1,2,3\n")
    assert "header_present" in rules(check_table_file(path))


def test_duplicate_header_names_are_reported(tmp_path):
    path = write(tmp_path, "t.csv", "a,a,c\n1,2,3\n")
    assert "header_unique" in rules(check_table_file(path))


def test_a_numeric_column_without_a_unit_is_reported(tmp_path):
    path = write(tmp_path, "t.csv", "温度,备注\n350,ok\n500,ok\n")
    report = check_table_file(path)
    assert "column_unit" in rules(report)
    assert report["findings"][0]["requirement_level"] == "guidance"


def test_a_declared_unit_satisfies_the_check(tmp_path):
    for header in ("温度 (°C)", "温度（°C）", "温度 [°C]"):
        path = write(tmp_path, "t.csv", f"{header},备注\n350,ok\n")
        assert "column_unit" not in rules(check_table_file(path)), header


def test_empty_cells_are_reported_as_missing_data(tmp_path):
    path = write(tmp_path, "t.csv", "a,b\n1,\n,2\n")
    assert "empty_cells" in rules(check_table_file(path))


def test_standard_table_rules_appear_as_manual_checks(tmp_path):
    path = write(tmp_path, "t.csv", "温度 (°C),相\n350,V2O5\n")
    report = check_table_file(path, pku())
    assert any("表序及表名" in item for item in report["manual_checks"])


def test_scope_states_that_correctness_is_not_decided(tmp_path):
    path = write(tmp_path, "t.csv", "a,b\n1,2\n")
    report = check_table_file(path)
    assert "scientific correctness" in report["scope"]


def test_a_header_only_table_is_rejected(tmp_path):
    path = write(tmp_path, "t.csv", "a,b,c\n")
    with pytest.raises(ValidationError):
        check_table_file(path)


def test_non_csv_is_rejected_rather_than_guessed(tmp_path):
    path = write(tmp_path, "t.xlsx", "not really a spreadsheet")
    with pytest.raises(ValidationError) as error:
        check_table_file(path)
    assert "CSV" in str(error.value)
