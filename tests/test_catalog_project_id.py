import tempfile
import unittest
from pathlib import Path

from library.catalog import Catalog


class CatalogProjectIdTests(unittest.TestCase):
    def test_rejects_ids_that_are_not_safe_project_slugs(self):
        with tempfile.TemporaryDirectory() as directory:
            manifest = Path(directory) / "invalid.yml"
            manifest.write_text(
                """
id: ../outside
repository: MaliMrav/outside
category: developer-tools
""",
                encoding="utf-8",
            )

            with self.assertRaisesRegex(ValueError, "lowercase project slug"):
                Catalog().discover([manifest])


if __name__ == "__main__":
    unittest.main()
