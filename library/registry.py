"""
registry.py

The Registry represents the set of project manifests known to
the Publisher.

Responsibilities
----------------
- Locate the project manifest files.
- Discover participating projects.
- Return manifests in deterministic order.

The Registry does not understand YAML.

The Registry does not create Project objects.

The Registry does not know anything about Git repositories,
MkDocs, or publishing.

It is simply the Publisher's view of the catalogue.
"""

from pathlib import Path


class Registry:
    """
    Represents the catalogue registry.

    The Registry is responsible only for discovering manifest
    files. It intentionally knows nothing about the contents of
    those manifests.
    """

    def __init__(self, path: Path):
        """
        Create a Registry.

        Parameters
        ----------
        path
            Path to the catalogue directory.
        """
        self._path = path
        self._manifests: list[Path] = []

    def discover(self) -> None:
        """
        Discover all project manifests.

        The manifest list is always sorted to ensure deterministic
        publisher behaviour.
        """
        self._manifests = sorted(self._path.glob("*.yml"))

    @property
    def path(self) -> Path:
        """
        The registry directory.
        """
        return self._path

    @property
    def exists(self) -> bool:
        """
        True if the registry directory exists.
        """
        return self._path.is_dir()

    @property
    def manifests(self) -> list[Path]:
        """
        The discovered manifest files.

        The list is empty until discover() has been called.
        """
        return self._manifests

    @property
    def count(self) -> int:
        """
        The number of discovered manifest files.
        """
        return len(self._manifests)

    @property
    def is_empty(self) -> bool:
        """
        True if no manifests have been discovered.
        """
        return self.count == 0