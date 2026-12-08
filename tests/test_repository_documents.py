import unittest
from unittest.mock import Mock, patch

import requests

from library.project import Project
from library.repository import Repository, RepositoryDocument


class RepositoryDocumentTests(unittest.TestCase):
    def setUp(self):
        self.project = Project(
            id="fieldnode",
            repository_id="MaliMrav/FieldNode",
            category="embedded-connected-systems",
        )

    @patch("library.repository.requests.get")
    def test_discovers_curated_documentation_entry_points(self, get):
        response = Mock()
        response.status_code = 200
        response.raise_for_status.return_value = None
        response.json.return_value = {
            "truncated": False,
            "tree": [
                {"path": "README.md", "type": "blob"},
                {"path": "docs/index.md", "type": "blob"},
                {"path": "docs/ARCHITECTURE.md", "type": "blob"},
                {"path": "docs/architecture/README.md", "type": "blob"},
                {"path": "docs/firmware/README.md", "type": "blob"},
                {"path": "docs/How-We-Think.md", "type": "blob"},
                {"path": "docs/architecture/001-overview.md", "type": "blob"},
                {"path": "hardware/README.md", "type": "blob"},
                {"path": "hardware/rev-a/README.md", "type": "blob"},
                {"path": "ARCHITECTURAL_HISTORY.md", "type": "blob"},
                {"path": "CHANGELOG.md", "type": "blob"},
                {"path": "CONTRIBUTING.md", "type": "blob"},
                {"path": "LICENSE.md", "type": "blob"},
                {"path": "src/README.md", "type": "blob"},
                {"path": "docs/assets/board.png", "type": "blob"},
                {"path": "docs/symlink/README.md", "type": "blob", "mode": "120000"},
            ],
        }
        get.return_value = response

        repository = Repository(self.project)
        documents = repository.discover_documents("main")

        self.assertEqual(
            [(document.group, document.title) for document in documents],
            [
                ("Documentation", "Architecture"),
                ("Documentation", "Architecture guide"),
                ("Documentation", "Documentation index"),
                ("Documentation", "Firmware"),
                ("Documentation", "How We Think"),
                ("Hardware", "Hardware overview"),
                ("Hardware", "Rev A"),
                ("Project resources", "Architectural history"),
                ("Project resources", "Changelog"),
                ("Project resources", "Contributing"),
                ("Project resources", "Licence"),
            ],
        )
        self.assertIs(repository.documents, documents)
        self.assertEqual(
            documents[0],
            RepositoryDocument(
                path="docs/architecture/README.md",
                title="Architecture",
                group="Documentation",
                url=(
                    "https://github.com/MaliMrav/FieldNode/blob/main/"
                    "docs/architecture/README.md"
                ),
            ),
        )
        self.assertEqual(
            get.call_args.kwargs["params"],
            {"recursive": "1"},
        )

    @patch("library.repository.requests.get")
    def test_accepts_empty_repository_tree(self, get):
        response = Mock()
        response.status_code = 409
        get.return_value = response

        repository = Repository(self.project)

        self.assertEqual(repository.discover_documents(), ())
        self.assertEqual(repository.documents, ())

    @patch("library.repository.requests.get")
    def test_rejects_truncated_repository_tree(self, get):
        response = Mock()
        response.status_code = 200
        response.raise_for_status.return_value = None
        response.json.return_value = {"truncated": True, "tree": []}
        get.return_value = response

        with self.assertRaisesRegex(RuntimeError, "truncated repository tree"):
            Repository(self.project).discover_documents()

    @patch("library.repository.requests.get")
    def test_wraps_documentation_tree_request_errors(self, get):
        get.side_effect = requests.RequestException("network unavailable")

        with self.assertRaisesRegex(RuntimeError, "Unable to discover documentation"):
            Repository(self.project).discover_documents()


if __name__ == "__main__":
    unittest.main()
