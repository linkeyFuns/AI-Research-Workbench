"""Reference-list identifier checks against a standard's code tables."""

from __future__ import annotations

from pathlib import Path

import pytest

from research_workbench.compliance import check_reference_list
from research_workbench.standards import StandardRecord, find, load_registry

REPO_ROOT = Path(__file__).resolve().parents[2]

VALID = "[1] 张伯伟. 全唐五代诗格汇考[M]. 南京: 江苏古籍出版社, 2002: 288."
ONLINE = "[2] 萧钰. 出版业信息化迈入快车道[EB/OL]. (2001-12-19)[2002-04-15]. http://example.org."


def gbt():
    return find(load_registry(REPO_ROOT), "GB_T_7714_2025")


def statuses(report) -> list[tuple[int, str]]:
    return [(item.get("entry"), item["rule"]) for item in report["findings"]]


def test_standard_records_the_code_tables():
    record = gbt()
    assert record.reference_type_codes["图书"] == "M"
    assert record.reference_type_codes["预印本"] == "PP"
    assert record.carrier_type_codes["联机网络"] == "OL"


def test_valid_entries_produce_no_findings():
    report = check_reference_list(f"{VALID}\n{ONLINE}\n", gbt())
    assert report["entries"] == 2
    assert report["findings"] == []


def test_unknown_type_code_is_a_finding():
    report = check_reference_list("[1] 某文[XX]. 北京: 某社, 2020.\n", gbt())
    assert statuses(report) == [(1, "type_identifier")]
    assert "XX" in report["findings"][0]["detail"]


def test_unknown_carrier_code_is_a_finding():
    report = check_reference_list("[1] 某文[EB/ZZ]. 北京: 某社, 2020.\n", gbt())
    assert statuses(report) == [(1, "carrier_identifier")]


def test_entry_without_an_identifier_is_reported_with_the_exception():
    report = check_reference_list("[1] 无标识条目. 北京: 某社, 2020.\n", gbt())
    assert statuses(report) == [(1, "type_identifier")]
    assert "可选" in report["findings"][0]["detail"]


def test_sequence_numbers_and_dates_are_not_mistaken_for_identifiers():
    text = "[1] 某文[M]. [2024-01-01] 出版地不详 [S.l.]: 某社, 2020.\n"
    report = check_reference_list(text, gbt())
    assert report["findings"] == []


def test_blank_lines_are_ignored():
    report = check_reference_list(f"\n{VALID}\n\n\n{ONLINE}\n\n", gbt())
    assert report["entries"] == 2


def test_manual_checks_are_always_returned():
    report = check_reference_list(VALID, gbt())
    assert report["manual_checks"]
    assert "identifier codes only" in report["scope"]


def test_standard_without_code_tables_is_not_checkable():
    record = StandardRecord(id="plain", source_file="m", name="P", publisher="P", scope="s",
                            verified_date="2026-12-10", official_url="https://example.org",
                            source_location="S")
    report = check_reference_list(VALID, record)
    assert report["findings"][0]["status"] == "not_checkable"


def test_allowed_codes_are_reported_for_reference():
    report = check_reference_list(VALID, gbt())
    assert "M" in report["allowed_type_codes"]
    assert "OL" in report["allowed_carrier_codes"]
