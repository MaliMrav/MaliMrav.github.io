#!/usr/bin/env python3
"""
publish.py

Build the MaliMrav Library site.

The MkDocs hook loads the catalogue, discovers repository metadata,
and inserts project entries into their collection pages. This script
is a small command-line entry point for that build.
"""

from pathlib import Path
import subprocess
import sys


ROOT = Path(__file__).resolve().parents[1]


def main() -> int:
    """Build the static Library site with MkDocs."""
    command = [sys.executable, "-m", "mkdocs", "build"]
    result = subprocess.run(command, cwd=ROOT, check=False)
    return result.returncode


if __name__ == "__main__":
    raise SystemExit(main())
