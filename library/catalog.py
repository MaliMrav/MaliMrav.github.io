"""
catalog.py

The Catalog converts project manifests into Project objects.

Responsibilities
----------------
- Read manifest files.
- Parse YAML.
- Construct Project objects.

The Catalog does not know anything about Git,
MkDocs or publishing.

Its responsibility ends once a collection of
Project objects has been created.
"""

from pathlib import Path

import yaml

from .project import Project


class Catalog:
    """
    Represents the Library catalogue.

    The catalogue transforms manifest files into
    Project objects.
    """

    def __init__(self):
        self._projects: list[Project] = []

    def discover(self, manifests: list[Path]) -> None:
        """
        Discover Project objects from manifest files.
        """
        self._projects = []

        for manifest in manifests:

            data = yaml.safe_load(manifest.read_text()) or {}

            project = Project(
                id=data["id"],
                repository_id=data["repository"],
            )

            self._projects.append(project)

    @property
    def projects(self) -> list[Project]:
        """
        Return all discovered projects.
        """
        return self._projects

    @property
    def count(self) -> int:
        """
        Return the number of projects.
        """
        return len(self._projects)

    @property
    def is_empty(self) -> bool:
        """
        True if the catalogue contains no projects.
        """
        return self.count == 0