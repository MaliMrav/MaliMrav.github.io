from pathlib import Path

from .catalog import Catalog
from .knowledgebase import Library
from .registry import Registry
from .repository import RepositoryMetadata, RepositoryReadme


class Publisher:
    """
    Coordinates discovery and assembly for the MaliMrav Library.

    The Publisher discovers repository metadata and each project's
    authoritative README. It does not clone repositories or maintain
    a second copy of project documentation in the Library source tree.
    """

    def __init__(self, root: Path | None = None):
        self.root = root or Path(__file__).resolve().parents[1]

        self.registry = Registry(self.root / "catalog")
        self.catalog = Catalog()
        self.library = Library()
        self.repository_metadata: dict[str, RepositoryMetadata] = {}
        self.readmes: dict[str, RepositoryReadme | None] = {}

    def discover_catalogue(self) -> None:
        """Read and validate the project manifests."""
        self.registry.discover()
        self.catalog.discover(self.registry.manifests)

    def fetch_repositories(self) -> None:
        """
        Discover current repository metadata for each catalogue project.

        This reads GitHub metadata only. It does not clone source
        repositories or import project documentation.
        """
        self.repository_metadata = {}

        for project in self.catalog.projects:
            self.repository_metadata[project.id] = project.repository.discover()

    def fetch_documentation(self) -> None:
        """
        Discover each repository's README without copying it into the repo.

        The GitHub README endpoint returns the current source content and
        its canonical source URL. Missing READMEs are represented as None.
        """
        self.readmes = {}

        for project in self.catalog.projects:
            self.readmes[project.id] = project.repository.discover_readme()

    def assemble_library(self) -> None:
        """Group discovered projects into their primary collections."""
        self.library.assemble(
            self.catalog.projects,
            self.repository_metadata,
            self.readmes,
        )

    def prepare_library(self) -> Library:
        """Run the discovery and assembly stages required for presentation."""
        self.discover_catalogue()
        self.fetch_repositories()
        self.fetch_documentation()
        self.assemble_library()
        return self.library
