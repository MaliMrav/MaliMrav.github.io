from pathlib import Path

from .catalog import Catalog
from .knowledgebase import Library
from .registry import Registry


class Publisher:
    """
    Coordinates discovery and assembly for the MaliMrav Library.

    This milestone implements the catalogue-to-Library path used by
    the MkDocs presentation hook. Cloning project repositories,
    importing their full documentation, and deployment remain later
    Publisher capabilities.
    """

    def __init__(self, root: Path | None = None):
        self.root = root or Path(__file__).resolve().parents[1]

        self.registry = Registry(self.root / "catalog")
        self.catalog = Catalog()
        self.library = Library()
        self.repository_metadata = {}

    def discover_catalogue(self) -> None:
        """Read and validate the project manifests."""
        self.registry.discover()
        self.catalog.discover(self.registry.manifests)

    def fetch_repositories(self) -> None:
        """
        Discover current repository metadata for each catalogue project.

        This reads GitHub metadata only. It does not clone repositories
        or import their README and documentation.
        """
        self.repository_metadata = {}

        for project in self.catalog.projects:
            self.repository_metadata[project.id] = project.repository.discover()

    def assemble_library(self) -> None:
        """Group discovered projects into their primary collections."""
        self.library.assemble(
            self.catalog.projects,
            self.repository_metadata,
        )

    def prepare_library(self) -> Library:
        """
        Run the discovery and assembly stages required for presentation.
        """
        self.discover_catalogue()
        self.fetch_repositories()
        self.assemble_library()
        return self.library

    def run(self) -> None:
        """
        Run the currently implemented discovery and assembly pipeline.

        Site generation and deployment are intentionally not triggered
        here; MkDocs owns the site build.
        """
        self.prepare_library()
