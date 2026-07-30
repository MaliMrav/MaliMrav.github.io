#!/usr/bin/env python3
"""
build-library.py

Version 0.1

Purpose:
    Discover the Library catalogue and report the projects that will be
    published.

This intentionally does not clone repositories or build documentation.
Those capabilities will be added incrementally.
"""

from pathlib import Path

try:
    import yaml
except ImportError:
    raise SystemExit("Please install PyYAML: pip install pyyaml")


def main() -> int:
    root = Path(__file__).resolve().parent.parent
    catalog = root / "catalog"

    if not catalog.exists():
        print("No catalog directory found.")
        return 1

    entries = sorted(catalog.glob("*.yml"))

    print("The MaliMrav Library")
    print("====================\n")

    if not entries:
        print("No catalogue entries found.")
        return 0

    print(f"Found {len(entries)} project(s):\n")

    for entry in entries:
        data = yaml.safe_load(entry.read_text()) or {}
        title = data.get("title", entry.stem)
        repo = data.get("repository", "<repository not specified>")
        print(f"• {title}")
        print(f"  Repository: {repo}\n")

    print("Publisher status: discovery complete.")
    print("Next milestone: retrieve repositories and assemble the ephemeral build tree.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
