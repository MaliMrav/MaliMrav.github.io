#!/usr/bin/env python3
"""
publish.py

Entry point for the MaliMrav Library Publisher.

The publisher assembles the MaliMrav Library from the
catalogue of participating projects.

Responsibilities
----------------
This file intentionally contains almost no implementation.

Its only responsibility is to create the Publisher and
start the publication pipeline.

All publication logic belongs inside the library package.

Architecture
------------
publish.py
      │
      ▼
Publisher
      │
      ├── Registry
      ├── Catalog
      ├── Library
      └── Project
"""

from library.publisher import Publisher


def main() -> int:
    """
    Execute the publication pipeline.
    """
    publisher = Publisher()
    publisher.run()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())