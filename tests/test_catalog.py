import tempfile
import unittest
from pathlib import Path

from library.catalog import Catalog


class CatalogTests(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.directory = Path(self.temp_dir.name)

    def tearDown(self):
        self.temp_dir.cleanup()

    def write_manifest(self, name: str, content: str) -> Path:
        path = self.directory / name
        path.write_text(content)
        return path

    def test_discovers_project_metadata_and_relationships(self):
        manifests = [
            self.write_manifest(
                "fieldnode.yml",
                """
id: fieldnode
repository: MaliMrav/FieldNode
category: embedded-connected-systems
relationships:
  - fieldgateway
""",
            ),
            self.write_manifest(
                "fieldgateway.yml",
                """
id: fieldgateway
repository: MaliMrav/fieldgateway
category: embedded-connected-systems
status: planned
relationships:
  - fieldnode
""",
            ),
        ]

        catalog = Catalog()
        catalog.discover(manifests)

        self.assertEqual(catalog.count, 2)
        fieldnode, fieldgateway = catalog.projects

        self.assertEqual(fieldnode.category, "embedded-connected-systems")
        self.assertEqual(fieldnode.status, "active")
        self.assertEqual(fieldnode.relationships, ("fieldgateway",))

        self.assertEqual(fieldgateway.status, "planned")
        self.assertEqual(fieldgateway.relationships, ("fieldnode",))

    def test_loads_current_library_catalogue(self):
        root = Path(__file__).resolve().parents[1]
        manifests = sorted((root / "catalog").glob("*.yml"))

        catalog = Catalog()
        catalog.discover(manifests)

        self.assertEqual(
            {project.id for project in catalog.projects},
            {
                "telemetry",
                "fieldnode",
                "fieldgateway",
                "archtree",
                "webex",
                "dyndns-update",
            },
        )
        self.assertEqual(catalog.count, 6)

        planned = [project for project in catalog.projects if project.status == "planned"]
        self.assertEqual([project.id for project in planned], ["fieldgateway"])

        fieldnode = next(project for project in catalog.projects if project.id == "fieldnode")
        self.assertEqual(fieldnode.relationships, ("fieldgateway",))

    def test_rejects_unknown_category(self):
        manifest = self.write_manifest(
            "invalid.yml",
            """
id: invalid
repository: MaliMrav/invalid
category: unknown
""",
        )

        with self.assertRaisesRegex(ValueError, "unsupported category"):
            Catalog().discover([manifest])

    def test_rejects_duplicate_project_ids(self):
        first = self.write_manifest(
            "first.yml",
            """
id: duplicate
repository: MaliMrav/first
category: developer-tools
""",
        )
        second = self.write_manifest(
            "second.yml",
            """
id: duplicate
repository: MaliMrav/second
category: developer-tools
""",
        )

        with self.assertRaisesRegex(ValueError, "duplicate project ID"):
            Catalog().discover([first, second])

    def test_rejects_unknown_relationships(self):
        manifest = self.write_manifest(
            "orphan.yml",
            """
id: orphan
repository: MaliMrav/orphan
category: developer-tools
relationships:
  - missing-project
""",
        )

        with self.assertRaisesRegex(ValueError, "unknown project"):
            Catalog().discover([manifest])

    def test_rejects_self_relationships(self):
        manifest = self.write_manifest(
            "self.yml",
            """
id: self
repository: MaliMrav/self
category: developer-tools
relationships:
  - self
""",
        )

        with self.assertRaisesRegex(ValueError, "cannot relate to itself"):
            Catalog().discover([manifest])


if __name__ == "__main__":
    unittest.main()
