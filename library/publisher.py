from .registry import Registry
from .catalog import Catalog
from .knowledgebase import Library

from pathlib import Path


class Publisher:
    """
    Coordinates the MaliMrav Library publication pipeline.
    """

    def __init__(self):

        root = Path(__file__).resolve().parents[1]

        self.registry = Registry(root / "catalog")
        self.catalog = Catalog()
        self.library = Library()

    def discover_catalogue(self):
        print("Stage 1 - Discover Catalogue")

        self.registry.discover()
        self.catalog.discover(self.registry.manifests)

        print(f"  Registry : {self.registry.count} manifest(s)")
        print(f"  Catalog  : {self.catalog.count} project(s)")

    def fetch_repositories(self):
        print("Stage 2 - Fetch Repositories")

    def discover_knowledge(self):
        print("Stage 3 - Discover Knowledge")

    def assemble_library(self):
        print("Stage 4 - Assemble Library")

    def generate_navigation(self):
        print("Stage 5 - Generate Navigation")

    def build_site(self):
        print("Stage 6 - Build MkDocs Site")

    def publish(self):
        print("Stage 7 - Publish")

    def run(self):

        self.discover_catalogue()

        self.fetch_repositories()

        self.discover_knowledge()

        self.assemble_library()

        self.generate_navigation()

        self.build_site()

        self.publish()