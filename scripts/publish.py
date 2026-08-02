#!/usr/bin/env python3
"""
publish.py

The publisher for the MaliMrav Library.

Discovers projects from the catalogue and prepares them
for publication.

The publisher never owns documentation.

Projects remain the source of truth.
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
        project_id = data["id"]
        repo = data.get("repository", "<repository not specified>")
        print(f"• {project_id}")
        print(f"  Repository: {repo}\n")

    print("Publisher status: discovery complete.")
    print("Next milestone: retrieve repositories and assemble the ephemeral build tree.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
