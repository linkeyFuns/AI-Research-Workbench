"""Compare mapped evidence files with SHA-256 values in saved reviews."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import sys

import yaml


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
                with target.open('rb') as stream:
                    if hasattr(hashlib, 'file_digest'):
                        actual = hashlib.file_digest(stream, 'sha256').hexdigest()
                    else:
                        digest = hashlib.sha256()
                        for chunk in iter(lambda: stream.read(1024 * 1024), b''):
                            digest.update(chunk)
                        actual = digest.hexdigest()
                status = 'match' if actual == expected.lower() else 'mismatch'
                results.append({'review': entry['review'], 'field': check['field'], 'file': check['file'],
                                'status': status, 'expected': expected, 'actual': actual})
            except (OSError, KeyError, TypeError, ValueError, AttributeError) as exc:
                results.append({'review': entry.get('review'), 'check': check, 'status': 'error', 'detail': str(exc)})
    failed = sum(item['status'] != 'match' for item in results)
    print(json.dumps({'scope': '仅核对清单中映射的文件摘要', 'checks': results,
                      'total': len(results), 'failed': failed}, ensure_ascii=False, indent=2))
    return 1 if failed else 0


if __name__ == '__main__':
    sys.exit(main())
