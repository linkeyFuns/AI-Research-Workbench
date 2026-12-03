"""Find wavelength-window candidates; never assign spectral identities."""
import argparse
import csv
from decimal import Decimal, InvalidOperation
import hashlib
import io
import json
from pathlib import Path
import sys


def number(value, label):
    try:
        n = Decimal(value)
    except (InvalidOperation, ValueError, TypeError):
        raise ValueError(f'{label}: invalid number') from None
    if not n.is_finite() or n <= 0:
        raise ValueError(f'{label}: must be finite and positive')
    return n


def read_table(path, required):
    data = path.read_bytes()
    reader = csv.DictReader(io.StringIO(data.decode('utf-8-sig'), newline=''))
    if not reader.fieldnames or not set(required).issubset(reader.fieldnames):
        raise ValueError(f'{path.name}: required columns {required}')
    rows = list(reader)
    if not rows:
        raise ValueError(f'{path.name}: empty table')
    return data, rows


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--peaks', type=Path, required=True)
    ap.add_argument('--references', type=Path, required=True)
    ap.add_argument('--output', type=Path, required=True)
    ap.add_argument('--medium', choices=['air'], required=True)
    ap.add_argument('--reference-kind', choices=['observed', 'ritz'], required=True)
    ap.add_argument('--window-nm', required=True)
    args = ap.parse_args()
    try:
        window = number(args.window_nm, 'window_nm')
        peak_bytes, peaks = read_table(args.peaks, ['peak_id', 'wavelength_nm'])
        col = f'{args.reference_kind}_{args.medium}_nm'
        ref_bytes, refs = read_table(args.references, ['species', col])
        parsed_peaks, ids = [], set()
        for row in peaks:
            pid = (row.get('peak_id') or '').strip()
            if not pid or pid in ids:
                raise ValueError('peak_id must be nonempty and unique')
            ids.add(pid)
            parsed_peaks.append((pid, number(row.get('wavelength_nm'), f'peak {pid}')))
        parsed_refs, skipped = [], 0
        for row in refs:
            if not (row.get('species') or '').strip():
                raise ValueError('reference species must be nonempty')
            value = (row.get(col) or '').strip()
            if not value:
                skipped += 1
                continue
            parsed_refs.append((number(value, 'reference wavelength'), row))
        if not parsed_refs:
            raise ValueError('no reference wavelength available for selected column')
        results = []
        for pid, peak in parsed_peaks:
            matches = sorted(((abs(ref - peak), ref, row) for ref, row in parsed_refs if abs(ref - peak) <= window), key=lambda x: (x[0], x[1], x[2]['species']))
            if not matches:
                results.append([pid, str(peak), 'no_candidate', '', '', '', ''])
            for _, ref, row in matches:
                results.append([pid, str(peak), 'candidate_only', row['species'], str(ref), str(peak - ref), row.get('line_reference', '')])
        args.output.mkdir(parents=True, exist_ok=False)
        (args.output / 'peaks.csv').write_bytes(peak_bytes)
        (args.output / 'references.csv').write_bytes(ref_bytes)
        script_bytes = Path(__file__).read_bytes()
        (args.output / 'candidate_lines.py').write_bytes(script_bytes)
        with (args.output / 'candidates.csv').open('x', encoding='utf-8', newline='') as stream:
            writer = csv.writer(stream)
            writer.writerow(['peak_id', 'peak_nm', 'status', 'species', 'reference_nm', 'peak_minus_reference_nm', 'line_reference'])
            writer.writerows(results)
        provenance = {'medium': args.medium, 'reference_kind': args.reference_kind, 'window_nm': float(window),
                      'reference_column': col, 'skipped_missing_reference_wavelengths': skipped,
                      'peaks': {'file': 'peaks.csv', 'sha256': hashlib.sha256(peak_bytes).hexdigest()},
                      'references': {'file': 'references.csv', 'sha256': hashlib.sha256(ref_bytes).hexdigest()},
                      'script': {'file': 'candidate_lines.py', 'sha256': hashlib.sha256(script_bytes).hexdigest()},
                      'limitation': 'Wavelength proximity yields candidates only, not confirmed identifications.'}
        (args.output / 'provenance.json').write_text(json.dumps(provenance, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    except (ValueError, OSError, UnicodeError, csv.Error) as exc:
        print(f'Error: {exc}', file=sys.stderr)
        return 1
    return 0


if __name__ == '__main__':
    sys.exit(main())
