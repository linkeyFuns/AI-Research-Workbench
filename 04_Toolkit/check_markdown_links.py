"""Check local relative Markdown file/image targets inside a workbench ZIP."""
import argparse
import json
from pathlib import PurePosixPath
import re
import urllib.parse
import zipfile


LINK = re.compile(
    r"(?<!!)\[[^\]]*\]\(([^\s)]+)(?:\s+[^)]*)?\)"
    r"|!\[[^\]]*\]\(([^\s)]+)(?:\s+[^)]*)?\)"
)
SKIPPED_SCHEMES = {
    "http", "https", "mailto", "library-file", "project-file", "visualize",
    "file", "data",
}
PREFIX = "AI-Research-Workbench/"


def resolve_relative(source: str, destination: str) -> str | None:
    parsed = urllib.parse.urlsplit(destination)
    if parsed.scheme.lower() in SKIPPED_SCHEMES:
        return None
    target = urllib.parse.unquote(parsed.path)
    if not target:
        return None  # fragment-only links do not reference a package file
    combined = PurePosixPath(source).parent.joinpath(target)
    parts = []
    for part in combined.parts:
        if part in ("", ".", "/"):
            continue
        if part == "..":
            if not parts:
                return "../" + "/".join(combined.parts)
            parts.pop()
        else:
            parts.append(part)
    return "/".join(parts)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", help="workbench ZIP containing AI-Research-Workbench/")
    args = parser.parse_args()
    checked = 0
    skipped = 0
    broken = []
    with zipfile.ZipFile(args.archive) as archive:
        members = set(archive.namelist())
        relative_files = {
            name[len(PREFIX):]
            for name in members
            if name.startswith(PREFIX) and not name.endswith("/")
        }
        markdown_files = sorted(
            name for name in relative_files if name.lower().endswith(".md")
        )
        for source in markdown_files:
            text = archive.read(PREFIX + source).decode("utf-8", errors="replace")
            for match in LINK.finditer(text):
                destination = match.group(1) or match.group(2)
                normalized = resolve_relative(source, destination)
                if normalized is None:
                    skipped += 1
                    continue
                checked += 1
                if normalized in relative_files:
                    continue
                if any(path.startswith(normalized.rstrip("/") + "/") for path in relative_files):
                    continue
                broken.append({"source": source, "target": destination, "resolved": normalized})
    result = {
        "archive": args.archive,
        "markdown_files": len(markdown_files),
        "checked_relative_links": checked,
        "external_or_fragment_links_skipped": skipped,
        "broken_count": len(broken),
        "broken": broken,
        "scope": "local relative file/image destination existence only; no anchor or remote URL validation",
    }
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 1 if broken else 0


if __name__ == "__main__":
    raise SystemExit(main())
