"""
catalog.py

The Catalog converts project manifests into Project objects.

Responsibilities
----------------
- Read manifest files.
- Parse YAML.
- Validate editorial catalogue metadata.
- Construct Project objects.
- Validate relationships between catalogue entries.

The Catalog does not know anything about Git, MkDocs or publishing.
Its responsibility ends once a valid collection of Project objects
has been created.
"""

from pathlib import Path
import re

import yaml

from .project import Project


COLLECTION_CATEGORIES = {
    "embedded-connected-systems",
    "developer-tools",
    "infrastructure-operations",
}

PROJECT_STATUSES = {
    "active",
    "planned",
    "archived",
}

PROJECT_ID_PATTERN = re.compile(r"^[a-z0-9]+(?:[-_][a-z0-9]+)*$")


class Catalog:
    """
    Represents the Library catalogue.

    The catalogue transforms manifest files into validated Project
    objects. A failed discovery never leaves a partially populated
    catalogue behind.
    """

    def __init__(self):
        self._projects: list[Project] = []

    @staticmethod
    def _required_text(data: dict, field: str, manifest: Path) -> str:
        value = data.get(field)

        if not isinstance(value, str) or not value.strip():
            raise ValueError(
                f"{manifest}: required field '{field}' must be a non-empty string"
            )

        return value.strip()

    @staticmethod
    def _optional_text(data: dict, field: str, manifest: Path) -> str | None:
        value = data.get(field)

        if value is None:
            return None

        if not isinstance(value, str) or not value.strip():
            raise ValueError(
                f"{manifest}: optional field '{field}' must be a non-empty string"
            )

        return value.strip()

    @staticmethod
    def _relationships(data: dict, manifest: Path, project_id: str) -> tuple[str, ...]:
        values = data.get("relationships", [])

        if not isinstance(values, list):
            raise ValueError(
                f"{manifest}: field 'relationships' must be a list of project IDs"
            )

        relationships = []

        for value in values:
            if not isinstance(value, str) or not value.strip():
                raise ValueError(
                    f"{manifest}: relationships must contain non-empty project IDs"
                )

            relationship = value.strip()

            if relationship == project_id:
                raise ValueError(
                    f"{manifest}: project '{project_id}' cannot relate to itself"
                )

            if relationship in relationships:
                raise ValueError(
                    f"{manifest}: duplicate relationship '{relationship}'"
                )

            relationships.append(relationship)

        return tuple(relationships)

    def discover(self, manifests: list[Path]) -> None:
        """
        Discover and validate Project objects from manifest files.

        Raises
        ------
        ValueError
            If a manifest is malformed, contains unsupported metadata,
            duplicates an ID, or refers to an unknown relationship.
        """
        self._projects = []
        projects: list[Project] = []
        known_ids: set[str] = set()

        for manifest in manifests:
            try:
                data = yaml.safe_load(manifest.read_text(encoding="utf-8"))
            except yaml.YAMLError as error:
                raise ValueError(f"{manifest}: invalid YAML: {error}") from error

            if not isinstance(data, dict):
                raise ValueError(f"{manifest}: manifest must contain a YAML mapping")

            project_id = self._required_text(data, "id", manifest)
            if not PROJECT_ID_PATTERN.fullmatch(project_id):
                raise ValueError(
                    f"{manifest}: field 'id' must be a lowercase project slug "
                    "containing only letters, numbers, hyphens, or underscores"
                )

            repository_id = self._required_text(data, "repository", manifest)
            category = self._required_text(data, "category", manifest)
            display_name = self._optional_text(data, "display_name", manifest)
            status = data.get("status", "active")

            if category not in COLLECTION_CATEGORIES:
                allowed = ", ".join(sorted(COLLECTION_CATEGORIES))
                raise ValueError(
                    f"{manifest}: unsupported category '{category}'. "
                    f"Expected one of: {allowed}"
                )

            if not isinstance(status, str) or status not in PROJECT_STATUSES:
                allowed = ", ".join(sorted(PROJECT_STATUSES))
                raise ValueError(
                    f"{manifest}: unsupported status '{status}'. "
                    f"Expected one of: {allowed}"
                )

            if project_id in known_ids:
                raise ValueError(
                    f"{manifest}: duplicate project ID '{project_id}'"
                )

            relationships = self._relationships(data, manifest, project_id)

            project = Project(
                id=project_id,
                repository_id=repository_id,
                category=category,
                status=status,
                relationships=relationships,
                display_name=display_name,
            )

            known_ids.add(project_id)
            projects.append(project)

        for project in projects:
            for relationship in project.relationships:
                if relationship not in known_ids:
                    raise ValueError(
                        f"project '{project.id}' refers to unknown project "
                        f"'{relationship}'"
                    )

        self._projects = projects

    @property
    def projects(self) -> list[Project]:
        """Return all discovered projects."""
        return self._projects

    @property
    def count(self) -> int:
        """Return the number of discovered projects."""
        return len(self._projects)

    @property
    def is_empty(self) -> bool:
        """True if the catalogue contains no projects."""
        return self.count == 0
