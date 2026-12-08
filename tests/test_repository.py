import os
import unittest
from unittest.mock import Mock, patch

import requests

from library.project import Project
from library.repository import Repository


class RepositoryTests(unittest.TestCase):
    def setUp(self):
        self.project = Project(
            id="telemetry",
            repository_id="MaliMrav/Telemetry",
            category="embedded-connected-systems",
        )

    @patch.dict(os.environ, {"GITHUB_TOKEN": "test-token"})
    @patch("library.repository.requests.get")
    def test_discovers_repository_metadata(self, get):
        response = Mock()
        response.raise_for_status.return_value = None
        response.json.return_value = {
            "name": "Telemetry",
            "full_name": "MaliMrav/Telemetry",
            "html_url": "https://github.com/MaliMrav/Telemetry",
            "description": "An embedded observability framework.",
            "topics": ["embedded-systems", "iot"],
            "size": 1200,
            "archived": False,
            "default_branch": "develop",
        }
        get.return_value = response

        repository = Repository(self.project)
        metadata = repository.discover()

        self.assertEqual(metadata.name, "Telemetry")
        self.assertEqual(metadata.full_name, "MaliMrav/Telemetry")
        self.assertEqual(metadata.description, "An embedded observability framework.")
        self.assertEqual(metadata.topics, ("embedded-systems", "iot"))
        self.assertEqual(metadata.size, 1200)
        self.assertFalse(metadata.archived)
        self.assertEqual(metadata.default_branch, "develop")
        self.assertIs(repository.metadata, metadata)

        get.assert_called_once()
        self.assertEqual(
            get.call_args.kwargs["headers"]["Authorization"],
            "Bearer test-token",
        )

    @patch("library.repository.requests.get")
    def test_preserves_zero_repository_size(self, get):
        response = Mock()
        response.raise_for_status.return_value = None
        response.json.return_value = {
            "name": "fieldgateway",
            "full_name": "MaliMrav/fieldgateway",
            "html_url": "https://github.com/MaliMrav/fieldgateway",
            "description": "Data collection and distribution",
            "topics": [],
            "size": 0,
            "archived": False,
        }
        get.return_value = response

        metadata = Repository(
            Project(
                id="fieldgateway",
                repository_id="MaliMrav/fieldgateway",
                category="embedded-connected-systems",
                status="planned",
            )
        ).discover()

        self.assertEqual(metadata.size, 0)

    @patch("library.repository.requests.get")
    def test_wraps_github_request_errors(self, get):
        get.side_effect = requests.RequestException("network unavailable")

        with self.assertRaisesRegex(RuntimeError, "Unable to discover GitHub repository"):
            Repository(self.project).discover()

    @patch("library.repository.requests.get")
    def test_rejects_unexpected_repository_identity(self, get):
        response = Mock()
        response.raise_for_status.return_value = None
        response.json.return_value = {
            "name": "another-repo",
            "full_name": "someone/another-repo",
            "html_url": "https://github.com/someone/another-repo",
            "description": None,
            "topics": [],
            "size": 1,
            "archived": False,
        }
        get.return_value = response

        with self.assertRaisesRegex(RuntimeError, "unexpected repository identity"):
            Repository(self.project).discover()

    def test_rejects_invalid_repository_identifier(self):
        project = Project(
            id="invalid",
            repository_id="https://github.com/MaliMrav/Telemetry",
            category="embedded-connected-systems",
        )

        with self.assertRaisesRegex(ValueError, "Invalid repository identifier"):
            Repository(project).discover()


if __name__ == "__main__":
    unittest.main()
