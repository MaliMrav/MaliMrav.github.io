"""
knowledgebase.py

The Library is the assembled, reader-facing view of catalogue projects.

It combines editorial project placement with repository metadata and
the source README without taking ownership of project documentation.
"""

from dataclasses import dataclass

from .project import Project
from .repository import RepositoryDocument, RepositoryMetadata, RepositoryReadme


@dataclass(frozen=True)
class LibraryProject:
    """A project as presented by the Library."""

    project: Project
    repository: RepositoryMetadata
    readme: RepositoryReadme | None = None
    documents: tuple[RepositoryDocument, ...] = ()

    @property
    def display_name(self) -> str:
        """Return the editorial name, or the repository's name."""
        return self.project.display_name or self.repository.name


class Library:
    """An assembled collection of projects grouped by primary category."""

    def __init__(self):
        self._projects: dict[str, LibraryProject] = {}
        self._categories: dict[str, tuple[LibraryProject, ...]] = {}

    def assemble(
        self,
        projects: list[Project],
        repositories: dict[str, RepositoryMetadata],
        readmes: dict[str, RepositoryReadme | None] | None = None,
        documents: dict[str, tuple[RepositoryDocument, ...]] | None = None,
    ) -> None:
        """
        Assemble projects into their primary collections.

        Every project must have repository metadata before the Library
        can be assembled. README content is optional: an empty or planned
        repository may not publish one yet.
        """
        readmes = readmes or {}
        documents = documents or {}
        assembled: dict[str, LibraryProject] = {}

        for project in projects:
            repository = repositories.get(project.id)
            if repository is None:
                raise ValueError(
                    f"Missing repository metadata for project '{project.id}'"
                )

            if not project.category:
                raise ValueError(
                    f"Project '{project.id}' has no Library category"
                )

            assembled[project.id] = LibraryProject(
                project=project,
                repository=repository,
                readme=readmes.get(project.id),
                documents=documents.get(project.id, ()),
            )

        categories: dict[str, list[LibraryProject]] = {}

        for entry in assembled.values():
            categories.setdefault(entry.project.category, []).append(entry)

        self._projects = assembled
        self._categories = {
            category: tuple(
                sorted(entries, key=lambda entry: entry.display_name.casefold())
            )
            for category, entries in categories.items()
        }

    def projects_for_category(self, category: str) -> tuple[LibraryProject, ...]:
        """Return projects assigned to a collection."""
        return self._categories.get(category, ())

    def get_project(self, project_id: str) -> LibraryProject | None:
        """Return a project by its stable catalogue ID."""
        return self._projects.get(project_id)

    @property
    def projects(self) -> tuple[LibraryProject, ...]:
        """Return all projects in deterministic display-name order."""
        return tuple(
            sorted(
                self._projects.values(),
                key=lambda entry: entry.display_name.casefold(),
            )
        )

    @property
    def count(self) -> int:
        """Return the number of assembled projects."""
        return len(self._projects)
