"""Tests for explicit, unambiguous LF/CRLF evidence equivalence."""
from __future__ import annotations

import hashlib
from pathlib import Path
import tempfile
import unittest

from verify_evidence_hashes import line_ending_equivalent_hashes


class EvidenceLineEndingTest(unittest.TestCase):
    def test_plain_text_reports_both_equivalent_hashes(self):
        with tempfile.TemporaryDirectory() as temporary:
            path = Path(temporary) / "notes.md"
            raw = b"first line\r\nsecond line\r\n"
            path.write_bytes(raw)

            hashes = line_ending_equivalent_hashes(path, raw)

            self.assertEqual(hashes["lf"], hashlib.sha256(b"first line\nsecond line\n").hexdigest())
            self.assertEqual(hashes["crlf"], hashlib.sha256(raw).hexdigest())

    def test_ambiguous_mixed_or_binary_content_is_not_normalized(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            mixed = root / "mixed.txt"
            mixed_raw = b"first\r\nsecond\n"
            mixed.write_bytes(mixed_raw)
            binary = root / "binary.svg"
            binary_raw = b"<svg>\0</svg>"
            binary.write_bytes(binary_raw)

            self.assertEqual(line_ending_equivalent_hashes(mixed, mixed_raw), {})
            self.assertEqual(line_ending_equivalent_hashes(binary, binary_raw), {})

    def test_csv_with_embedded_line_breaks_is_not_normalized(self):
        with tempfile.TemporaryDirectory() as temporary:
            path = Path(temporary) / "quoted.csv"
            raw = b'value,note\r\n1,"first line\r\nsecond line"\r\n'
            path.write_bytes(raw)

            self.assertEqual(line_ending_equivalent_hashes(path, raw), {})


if __name__ == "__main__":
    unittest.main()
