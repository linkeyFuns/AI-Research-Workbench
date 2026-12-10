"""Data classification, secret detection and raw-data protection."""

from __future__ import annotations

import pytest

from research_workbench.errors import SafetyError
from research_workbench.models import DataClassification
from research_workbench.safety import (assert_raw_unchanged, assert_writable,
                                       check_external_transfer, redact, scan_paths,
                                       scan_text)


def test_secret_patterns_are_detected_without_echoing_the_value():
    text = 'token = "ghp_' + "a" * 36 + '"\n'
    findings = scan_text(text, "config.py")
    assert [item.rule for item in findings] == ["github-token"]
    assert "ghp_" not in findings[0].preview
    assert "redacted" in findings[0].preview


def test_ordinary_text_is_not_flagged():
    assert scan_text("tokenize the text and keep the tokenizer", "notes.md") == []


def test_scan_paths_reports_workspace_relative_paths(workspace):
    target = workspace.directory("references") / "credentials.env"
    # Written in parts so this source file does not itself look like a credential
    # to the repository scan; the file on disk still does.
    target.write_text("api_key=" + "abcdefghijklmnopqrstuvwx" + "\n", encoding="utf-8")
    findings = scan_paths([target], workspace.root)
    assert findings and findings[0].path == "references/credentials.env"


def test_redaction_masks_credentials_and_personal_paths():
    masked = redact('key sk-' + "b" * 24 + ' at C:\\Users\\someone\\secret')
    assert "sk-" not in masked
    assert "someone" not in masked


def test_external_transfer_is_denied_by_default(workspace):
    with pytest.raises(SafetyError):
        check_external_transfer(workspace, DataClassification.public, "figure.png")


def test_public_only_policy_allows_public_and_blocks_everything_else(workspace):
    workspace.config.external_transfer = "public_only"
    check_external_transfer(workspace, DataClassification.public, "figure.png")
    with pytest.raises(SafetyError):
        check_external_transfer(workspace, DataClassification.confidential, "raw.csv")
    with pytest.raises(SafetyError):
        check_external_transfer(workspace, None, "unknown.csv")


def test_raw_area_is_not_writable(workspace):
    with pytest.raises(SafetyError):
        assert_writable(workspace, "datasets/raw/new.csv")
    assert assert_writable(workspace, "datasets/processed/new.csv")


def test_raw_change_is_detected_against_the_recorded_digest(workspace):
    from research_workbench.hashing import sha256_file

    target = workspace.directory("datasets_raw") / "raw.csv"
    target.write_text("a,b\n1,2\n", encoding="utf-8")
    digest = sha256_file(target)
    assert_raw_unchanged(workspace, "datasets/raw/raw.csv", digest)
    target.write_text("a,b\n1,3\n", encoding="utf-8")
    with pytest.raises(SafetyError):
        assert_raw_unchanged(workspace, "datasets/raw/raw.csv", digest)
