import base64
import unittest
from pathlib import Path
from unittest.mock import Mock, patch

from library.publisher import Publisher


class PublisherTests(unittest.TestCase):
    @patch("library.repository.requests.get")
    def test_prepares_all_catalogue_projects_and_discovers_readmes(self, get):
        def response_for(url, **kwargs):
            if url.endswith("/readme"):
                repository_name = url.split("/")[-2]
                response = Mock()

                if repository_name == "fieldgateway":
                    response.status_code = 404
                    return response

                response.status_code = 200
                response.raise_for_status.return_value = None
                response.json.return_value = {
                    "path": "README.md",
                    "html_url": (
                        f"https://github.com/MaliMrav/{repository_name}"
                        "/blob/main/README.md"
                    ),
                    "content": base64.b64encode(
                        f"# {repository_name}\\n\\nSource README.".encode()
                    ).decode(),
                    "encoding": "base64",
                }
                return response

            repository_name = url.rsplit("/", 1)[-1]
            response = Mock()
            response.raise_for_status.return_value = None
            response.json.return_value = {
                "name": repository_name,
                "full_name": f"MaliMrav/{repository_name}",
                "html_url": f"https://github.com/MaliMrav/{repository_name}",
                "description": f"Description for {repository_name}",
                "topics": [],
                "size": 0 if repository_name == "fieldgateway" else 100,
                "archived": False,
            }
            return response

        get.side_effect = response_for

        root = Path(__file__).resolve().parents[1]
        library = Publisher(root=root).prepare_library()

        self.assertEqual(library.count, 6)
        self.assertEqual(
            len(library.projects_for_category("embedded-connected-systems")),
            3,
        )
        self.assertEqual(
            len(library.projects_for_category("developer-tools")),
            2,
        )
        self.assertEqual(
            len(library.projects_for_category("infrastructure-operations")),
            1,
        )
        self.assertEqual(get.call_count, 12)

        fieldgateway = library.get_project("fieldgateway")
        self.assertEqual(fieldgateway.display_name, "FieldGateway")
        self.assertEqual(fieldgateway.repository.size, 0)
        self.assertIsNone(fieldgateway.readme)

        telemetry = library.get_project("telemetry")
        self.assertEqual(telemetry.readme.content, "# Telemetry\\n\\nSource README.")


if __name__ == "__main__":
    unittest.main()
