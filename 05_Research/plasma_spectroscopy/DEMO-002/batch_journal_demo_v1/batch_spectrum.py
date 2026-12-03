"""Run independent spectrum plots from a JSON manifest into a new directory."""

import argparse
import hashlib
import json
import math
import re
import subprocess
import sys
from pathlib import Path

PLOTTER = Path(__file__).resolve().parents[1] / "02_Templates/figures/spectrum_plot.py"
JOURNAL_DIR = Path(__file__).resolve().parents[1] / "00_Standards/journals"
REQUIRED = ("id", "input", "wavelength_unit", "medium", "intensity_label", "source_kind")
SAFE_ID = re.compile(r"[A-Za-z0-9][A-Za-z0-9_-]{0,63}\Z")


def run_batch(manifest_path, output):
    raw = manifest_path.read_bytes()
    runner_data = Path(__file__).read_bytes()
    manifest = json.loads(raw.decode("utf-8-sig"))
    jobs = manifest.get("jobs") if isinstance(manifest, dict) else None
    if not isinstance(jobs, list) or not jobs:
        raise ValueError("Manifest jobs must be a non-empty list")
    seen = set()
    journal_profiles = {}
    selected_widths = {}
    for job in jobs:
        if not isinstance(job, dict) or not isinstance(job.get("id"), str) or not SAFE_ID.fullmatch(job["id"]):
            raise ValueError("Invalid job id; use letters, digits, underscores or hyphens")
        if job["id"].casefold() in seen:
            raise ValueError("Duplicate job id")
        seen.add(job["id"].casefold())
        if any(not isinstance(job.get(k), str) or not job[k].strip() for k in REQUIRED):
            raise ValueError(f"Missing or invalid field in job {job['id']}")
        for key in ("width_mm", "height_mm", "text_size_pt"):
            if key in job and (isinstance(job[key], bool) or not isinstance(job[key], (int, float))
                               or not math.isfinite(job[key]) or job[key] <= 0):
                raise ValueError(f"Invalid {key} in job {job['id']}")
        if 'journal' in job or 'column' in job:
            journal, column = job.get('journal'), job.get('column')
            if journal not in ('PST', 'PSST') or column not in ('single', 'double'):
                raise ValueError(f"Invalid journal or column in job {job['id']}")
            if 'width_mm' in job:
                raise ValueError(f"Conflicting width_mm and journal in job {job['id']}")
            if journal not in journal_profiles:
                try:
                    import yaml
                    data = (JOURNAL_DIR / f'{journal}.yaml').read_bytes()
                    profile = yaml.safe_load(data)['profile']
                    guidance = profile['figure_guidance']
                    widths = {key: guidance[f'typical_{key}_column_width_mm'] for key in ('single', 'double')}
                    if any(isinstance(value, bool) or not isinstance(value, (int, float))
                           or not math.isfinite(value) or value <= 0 for value in widths.values()):
                        raise ValueError('invalid width')
                    journal_profiles[journal] = {'data': data, 'widths': widths,
                        'source_url': profile['source_url'], 'verified_date': profile['verified_date']}
                except ImportError as exc:
                    raise ValueError('Journal selection requires PyYAML') from exc
                except (KeyError, TypeError, ValueError, yaml.YAMLError) as exc:
                    raise ValueError(f'Invalid journal profile {journal}: {exc}') from exc
            selected_widths[job['id']] = journal_profiles[journal]['widths'][column]
    output.mkdir(parents=True, exist_ok=False)
    (output / "manifest.json").write_bytes(raw)
    (output / "batch_spectrum.py").write_bytes(runner_data)
    if journal_profiles:
        source_dir = output / 'journal_sources'
        source_dir.mkdir()
        for journal, profile in journal_profiles.items():
            (source_dir / f'{journal}.yaml').write_bytes(profile['data'])
    report = {"manifest_sha256": hashlib.sha256(raw).hexdigest(),
              "runner_sha256": hashlib.sha256(runner_data).hexdigest(),
              "journal_profiles": {name: {'sha256': hashlib.sha256(p['data']).hexdigest(),
                  'source_url': p['source_url'], 'verified_date': p['verified_date'],
                  'snapshot': f'journal_sources/{name}.yaml'} for name, p in journal_profiles.items()},
              "state": "running", "jobs": [{"id": job["id"], "status": "pending"} for job in jobs]}

    def checkpoint():
        temporary = output / ".batch_report.tmp"
        temporary.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        temporary.replace(output / "batch_report.json")

    checkpoint()
    for index, job in enumerate(jobs):
        input_path = Path(job["input"])
        if not input_path.is_absolute():
            input_path = manifest_path.resolve().parent / input_path
        item = report["jobs"][index]
        item.update({"input": str(input_path.resolve()), "status": "running"})
        if job['id'] in selected_widths:
            item.update({'journal': job['journal'], 'column': job['column'],
                         'selected_width_mm': selected_widths[job['id']]})
        checkpoint()
        command = [sys.executable, str(PLOTTER), str(input_path), "--out", str(output / job["id"]),
                   "--wavelength-unit", job["wavelength_unit"], "--medium", job["medium"],
                   "--intensity-label", job["intensity_label"], "--source-kind", job["source_kind"]]
        for key, option in (("width_mm", "--width-mm"), ("height_mm", "--height-mm"),
                            ("text_size_pt", "--text-size-pt")):
            if key in job:
                command.extend((option, str(job[key])))
        if job['id'] in selected_widths:
            command.extend(('--width-mm', str(selected_widths[job['id']])))
        result = subprocess.run(command, capture_output=True, text=True, encoding="utf-8", errors="replace")
        item.update({"status": "success" if result.returncode == 0 else "failed",
                     "exit_code": result.returncode, "error": result.stderr.strip()})
        checkpoint()
    report["state"] = "completed"
    checkpoint()
    return 1 if any(job["status"] == "failed" for job in report["jobs"]) else 0


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--manifest", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    try:
        return run_batch(args.manifest, args.out)
    except (OSError, ValueError, json.JSONDecodeError) as exc:
        print(f"Batch error: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
