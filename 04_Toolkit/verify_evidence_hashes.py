"""Compare mapped evidence files with SHA-256 values in saved reviews."""
import argparse
import csv
import hashlib
import json
from pathlib import Path
import re
import sys

import yaml


TEXT_EXTENSIONS = {'.csv', '.json', '.md', '.py', '.svg', '.txt', '.yaml', '.yml'}


def sha256_bytes(data):
    return hashlib.sha256(data).hexdigest()


def csv_has_embedded_line_breaks(path):
    try:
        with path.open(encoding='utf-8-sig', newline='') as stream:
            return any('\r' in cell or '\n' in cell
                       for row in csv.reader(stream) for cell in row)
    except (OSError, UnicodeError, csv.Error):
        return True


def line_ending_equivalent_hashes(path, raw):
    """Return LF/CRLF hashes only for opted-in, unambiguous text evidence."""
    if path.suffix.lower() not in TEXT_EXTENSIONS or b'\0' in raw:
        return {}
    without_crlf = raw.replace(b'\r\n', b'')
    if b'\r\n' in raw:
        if b'\r' in without_crlf or b'\n' in without_crlf:
            return {}
    elif b'\r' in raw:
        return {}
    if path.suffix.lower() == '.csv' and csv_has_embedded_line_breaks(path):
        return {}
    lf = raw.replace(b'\r\n', b'\n')
    crlf = lf.replace(b'\n', b'\r\n')
    return {'lf': sha256_bytes(lf), 'crlf': sha256_bytes(crlf)}


def local_file(root, value):
    if not isinstance(value, str) or not value:
        raise ValueError('路径必须为非空字符串')
    path = (root / value).resolve()
    if not path.is_relative_to(root):
        raise ValueError('路径超出工作站目录')
    return path


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', type=Path, default=Path(__file__).resolve().parent.parent)
    parser.add_argument('--manifest', type=Path, default=Path(__file__).with_name('evidence_hashes.yaml'))
    args = parser.parse_args()
    root = args.root.resolve()
    try:
        manifest = yaml.safe_load(args.manifest.read_text(encoding='utf-8-sig'))
        entries = manifest['entries']
        if not isinstance(entries, list) or not entries:
            raise ValueError('映射清单必须包含非空 entries 列表')
    except (OSError, UnicodeError, yaml.YAMLError, KeyError, TypeError, ValueError) as exc:
        print(f'无法读取映射清单: {exc}', file=sys.stderr)
        return 2
    results = []
    for entry in entries:
        try:
            review_path = local_file(root, entry['review'])
            review = yaml.safe_load(review_path.read_text(encoding='utf-8-sig'))['review']
            checks = entry['checks']
            if not isinstance(checks, list) or not checks:
                raise ValueError('checks 必须为非空列表')
        except (OSError, UnicodeError, yaml.YAMLError, KeyError, TypeError, ValueError) as exc:
            results.append({'review': str(entry), 'status': 'error', 'detail': str(exc)})
            continue
        for check in checks:
            try:
                expected = review
                for part in check['field'].split('.'):
                    expected = expected[part]
                if not isinstance(expected, str) or not re.fullmatch(r'[0-9a-fA-F]{64}', expected):
                    raise ValueError('审查记录中的 SHA-256 格式无效')
                target = local_file(root, check['file'])
                raw = target.read_bytes()
                actual = sha256_bytes(raw)
                expected = expected.lower()
                result = {'review': entry['review'], 'field': check['field'], 'file': check['file'],
                          'status': 'match' if actual == expected else 'mismatch',
                          'expected': expected, 'actual': actual}
                if result['status'] == 'mismatch' and check.get('allow_line_ending_only_difference') is True:
                    variants = line_ending_equivalent_hashes(target, raw)
                    equivalent = next((name for name, digest in variants.items() if digest == expected), None)
                    if equivalent:
                        result['status'] = 'line_ending_equivalent'
                        result['line_ending_equivalent_as'] = equivalent
                        result['line_ending_equivalent_sha256'] = expected
                results.append(result)
            except (OSError, KeyError, TypeError, ValueError, AttributeError) as exc:
                results.append({'review': entry.get('review'), 'check': check, 'status': 'error', 'detail': str(exc)})
    exact_matches = sum(item['status'] == 'match' for item in results)
    line_ending_equivalents = sum(item['status'] == 'line_ending_equivalent' for item in results)
    failed = sum(item['status'] not in {'match', 'line_ending_equivalent'} for item in results)
    print(json.dumps({'scope': '核对映射文件摘要；显式允许的文本证据可单独报告 LF/CRLF 等价',
                      'checks': results, 'total': len(results), 'exact_matches': exact_matches,
                      'line_ending_equivalent_count': line_ending_equivalents, 'failed': failed},
                     ensure_ascii=False, indent=2))
    return 1 if failed else 0


if __name__ == '__main__':
    sys.exit(main())
