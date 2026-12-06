"""Run the workbench's existing review and evidence checks together."""
import argparse
from collections import Counter
import json
from pathlib import Path
import subprocess
import sys


CHECKS = (
    ('review_inventory', 'review_inventory.py'),
    ('evidence_hashes', 'verify_evidence_hashes.py'),
)


def run_check(root, name, script):
    command = [sys.executable, '-X', 'utf8', str(root / '04_Toolkit' / script), '--root', str(root)]
    try:
        process = subprocess.run(command, capture_output=True, text=True, encoding='utf-8', errors='replace')
    except OSError as exc:
        return {'name': name, 'status': 'error', 'detail': str(exc)}
    try:
        output = json.loads(process.stdout)
    except json.JSONDecodeError:
        return {'name': name, 'status': 'error', 'exit_code': process.returncode,
                'detail': process.stderr.strip() or process.stdout.strip() or '检查未输出 JSON'}
    status = {0: 'passed', 1: 'findings'}.get(process.returncode, 'error')
    if process.returncode == 0 and output.get('line_ending_equivalent_count'):
        status = 'passed_with_line_ending_variants'
    return {'name': name, 'status': status, 'exit_code': process.returncode,
            'report': output, 'stderr': process.stderr.strip()}


def summarize(root, results):
    checks = {item['name']: item for item in results}
    inventory = checks['review_inventory']
    hashes = checks['evidence_hashes']
    reviews = inventory.get('report', {}).get('reviews')
    if not isinstance(reviews, list):
        return {'review_status_counts': None, 'reviews_without_mapped_hash_checks': None}
    counts = Counter(str(item.get('overall') or 'unknown') for item in reviews)
    unmapped = None
    hash_checks = hashes.get('report', {}).get('checks')
    if hashes['status'] in {'passed', 'passed_with_line_ending_variants'} and isinstance(hash_checks, list):
        mapped = {(root / item['review']).resolve() for item in hash_checks if isinstance(item.get('review'), str)}
        unmapped = []
        for item in reviews:
            path = Path(item['file']).resolve()
            if path not in mapped:
                unmapped.append(path.relative_to(root).as_posix() if path.is_relative_to(root) else path.as_posix())
    return {'review_status_counts': dict(counts), 'reviews_without_mapped_hash_checks': unmapped}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', type=Path, default=Path(__file__).resolve().parent.parent)
    args = parser.parse_args()
    root = args.root.resolve()
    results = [run_check(root, name, script) for name, script in CHECKS]
    statuses = {item['status'] for item in results}
    report = {'scope': '审查记录结构及已映射证据摘要；允许的 LF/CRLF 等价项单独报告，不代替科学或投稿审查',
              'summary': summarize(root, results), 'checks': results}
    print(json.dumps(report, ensure_ascii=False, indent=2))
    if 'error' in statuses:
        return 2
    return 1 if 'findings' in statuses else 0


if __name__ == '__main__':
    sys.exit(main())
