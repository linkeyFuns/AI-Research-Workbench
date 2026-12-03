"""Summarize existing quality reviews and flag incomplete review records."""

import argparse
import json
from pathlib import Path
import sys

import yaml


DIMENSIONS = ('scientific_correctness', 'academic_compliance', 'visual_communication',
              'editability', 'reproducibility', 'research_integrity')
STATUSES = {'pass', 'needs_revision', 'fail', 'not_applicable', 'pending'}


def inspect_review(path, root):
    issues = []
    try:
        document = yaml.safe_load(path.read_text(encoding='utf-8-sig'))
        review = document['review']
        if not isinstance(review, dict):
            raise ValueError('review must be a mapping')
    except (OSError, UnicodeError, yaml.YAMLError, KeyError, TypeError, ValueError) as error:
        return {'file': str(path), 'issues': [f'无法读取审查记录: {error}']}

    for field in ('asset_id', 'asset_version', 'reviewer', 'date', 'purpose_and_scope',
                  'target_standard_and_version', 'overall'):
        if not review.get(field):
            issues.append(f'缺少字段 {field}')
    dimensions = review.get('dimensions')
    if not isinstance(dimensions, dict):
        issues.append('dimensions 不是映射')
        dimensions = {}
    for name in DIMENSIONS:
        dimension = dimensions.get(name)
        if not isinstance(dimension, dict):
            issues.append(f'缺少维度 {name}')
            continue
        status = dimension.get('status')
        if not isinstance(status, str) or status not in STATUSES:
            issues.append(f'{name} 状态无效')
        if not dimension.get('evidence'):
            issues.append(f'{name} 缺少证据说明')
        if status == 'not_applicable':
            if name in ('scientific_correctness', 'research_integrity'):
                issues.append(f'{name} 适用于所有科研成果，不能标记为不适用')
            if not dimension.get('not_applicable_reason'):
                issues.append(f'{name} 标记为不适用但缺少不适用理由')
    overall = review.get('overall')
    if not isinstance(overall, str) or overall not in STATUSES:
        issues.append('整体状态无效')
    veto = any(isinstance(dimensions.get(name), dict) and dimensions[name].get('status') == 'fail'
               for name in ('scientific_correctness', 'research_integrity'))
    if veto and overall != 'fail':
        issues.append('科学正确性或科研诚信否决与整体状态冲突')
    if overall == 'pass' and any(isinstance(d, dict) and d.get('status') in ('pending', 'needs_revision', 'fail')
                                 for d in dimensions.values()):
        issues.append('整体通过与维度状态冲突')
    evidence_paths = review.get('evidence_paths', [])
    if not isinstance(evidence_paths, list):
        issues.append('evidence_paths 不是列表')
    else:
        for item in evidence_paths:
            try:
                exists = isinstance(item, str) and (root / item).is_file()
            except (OSError, ValueError):
                exists = False
            if not exists:
                issues.append(f'证据路径不存在: {item}')
    return {'file': str(path), 'asset_id': review.get('asset_id'), 'asset_version': review.get('asset_version'),
            'overall': overall, 'issues': issues}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', type=Path, default=Path(__file__).resolve().parent.parent)
    parser.add_argument('--review-dir', type=Path, help='审查记录目录，默认使用工作站的 07_Quality_Reviews')
    args = parser.parse_args()
    root = args.root.resolve()
    directory = args.review_dir or root / '07_Quality_Reviews'
    if not directory.is_dir():
        print(f'审查目录不存在: {directory}', file=sys.stderr)
        return 2
    files = sorted(directory.glob('*.yaml')) + sorted(directory.glob('*.yml'))
    if not files:
        print(f'审查目录没有 YAML 文件: {directory}', file=sys.stderr)
        return 2
    reviews = [inspect_review(path, root) for path in files]
    report = {'scope': '审查记录完整性与状态一致性检查，未复核科学证据', 'reviews': reviews,
              'records': len(reviews), 'records_with_issues': sum(bool(r['issues']) for r in reviews)}
    print(json.dumps(report, ensure_ascii=False, indent=2, default=str))
    return 1 if report['records_with_issues'] else 0


if __name__ == '__main__':
    sys.exit(main())
