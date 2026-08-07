"""
repository.py

Represents a project's source repository.

A Repository provides access to the knowledge owned
by a Project.

Responsibilities

- Represent a project's source repository.
- Retrieve repository contents.
- Validate repository structure.
- Discover project knowledge.

The Repository does not organise or publish knowledge.
"""

from pathlib import Path


class Repository:
    """
    Represents a project's source repository.
    """

    def __init__(self, project, location: Path | None = None):

        self._project = project
        self._location = location

    @property
    def project(self):
        """Return the owning Project."""
        return self._project

    @property
    def location(self) -> Path | None:
        """Return the local repository location."""
        return self._location

    @property
    def exists(self) -> bool:
        """
        Return True if the repository has been fetched.
        """
        return (
            self._location is not None
            and self._location.exists()
        )

    def fetch(self) -> None:
        """
        Retrieve the repository.

        This is a placeholder.

        Git support will be introduced later.
        """
        pass

    def validate(self) -> None:
        """
        Validate the repository structure.

        Placeholder.
        """
        pass

    def discover(self):
        """
        Discover knowledge contained within the repository.

        Placeholder.
        """
        return []
    