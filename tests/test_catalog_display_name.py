import tempfile
import unittest
from pathlib import Path

from library.catalog import Catalog


class CatalogDisplayNameTests(unittest.TestCase):
    def test_reads_display_name_override(self):
        with tempfile.TemporaryDirectory() as directory:
            manifest = Path(directory) / "fieldgateway.yml"
            manifest.write_text(
                """
id: fieldgateway
repository: MaliMrav/fieldgateway
display_name: FieldGateway
category: embedded-connected-systems
status: planned
"""
            )

            catalog = Catalog()
            catalog.discover([manifest])

        self.assertEqual(catalog.count, 1)
        self.assertEqual(catalog.projects[0].display_name, "FieldGateway")

    def test_display_name_must_not_be_blank(self):
        with tempfile.TemporaryDirectory() as directory:
            manifest = Path(directory) / "invalid.yml"
            manifest.write_text(
                """
id: invalid
repository: MaliMrav/invalid
display_name: "  "
category: developer-tools
"""
            )

            with self.assertRaisesRegex(ValueError, "display_name"):
                Catalog().discover([manifest])


if __name__ == "__main__":
    unittest.main()
