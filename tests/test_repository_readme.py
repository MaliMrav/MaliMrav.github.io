import base64
import unittest
from unittest.mock import Mock, patch

import requests

from library.project import Project
from library.repository import Repository


class RepositoryReadmeTests(unittest.TestCase):
    def setUp(self):
        self.project = Project(
            id="telemetry",
            repository_id="MaliMrav/Telemetry",
            category="embedded-connected-systems",
        )

    @patch("library.repository.requests.get")
    def test_discovers_and_decodes_repository_readme(self, get):
        response = Mock()
        response.status_code = 200
        response.raise_for_status.return_value = None
        response.json.return_value = {
            "path": "docs/README.md",
            "html_url": "https://github.com/MaliMrav/Telemetry/blob/main/docs/README.md",
            "content": base64.b64encode(b"# Telemetry\\n\\nProject overview.").decode(),
            "encoding": "base64",
        }
        get.return_value = response

        repository = Repository(self.project)
        readme = repository.discover_readme()

        self.assertEqual(readme.path, "docs/README.md")
        self.assertEqual(
            readme.url,
            "https://github.com/MaliMrav/Telemetry/blob/main/docs/README.md",
        )
        self.assertEqual(readme.content, "# Telemetry\\n\\nProject overview.")
        self.assertIs(repository.readme, readme)
        self.assertEqual(
            get.call_args.args[0],
            "https://api.github.com/repos/MaliMrav/Telemetry/readme",
        )

    @patch("library.repository.requests.get")
    def test_missing_readme_is_not_an_error(self, get):
        response = Mock()
        response.status_code = 404
        get.return_value = response

        repository = Repository(self.project)

        self.assertIsNone(repository.discover_readme())
        self.assertIsNone(repository.readme)

    @patch("library.repository.requests.get")
    def test_wraps_readme_request_errors(self, get):
        get.side_effect = requests.RequestException("network unavailable")

        with self.assertRaisesRegex(RuntimeError, "Unable to discover README"):
            Repository(self.project).discover_readme()

    @patch("library.repository.requests.get")
    def test_rejects_invalid_readme_source_url(self, get):
        response = Mock()
        response.status_code = 200
        response.raise_for_status.return_value = None
        response.json.return_value = {
            "path": "README.md",
            "html_url": "https://example.com/README.md",
            "content": base64.b64encode(b"# Telemetry").decode(),
            "encoding": "base64",
        }
        get.return_value = response

        with self.assertRaisesRegex(RuntimeError, "invalid source URL"):
            Repository(self.project).discover_readme()

    @patch("library.repository.requests.get")
    def test_rejects_invalid_base64_readme_content(self, get):
        response = Mock()
        response.status_code = 200
        response.raise_for_status.return_value = None
        response.json.return_value = {
            "path": "README.md",
            "html_url": "https://github.com/MaliMrav/Telemetry/blob/main/README.md",
            "content": "not-base64!",
            "encoding": "base64",
        }
        get.return_value = response

        with self.assertRaisesRegex(RuntimeError, "invalid README content"):
            Repository(self.project).discover_readme()


if __name__ == "__main__":
    unittest.main()
