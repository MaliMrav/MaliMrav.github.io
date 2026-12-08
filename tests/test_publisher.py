import unittest
from pathlib import Path
from unittest.mock import Mock, patch

from library.publisher import Publisher


class PublisherTests(unittest.TestCase):
    @patch("library.repository.requests.get")
    def test_prepares_all_catalogue_projects(self, get):
        def response_for(url, **kwargs):
            repository_name = url.rsplit("/", 1)[-1]
            name = repository_name
            size = 0 if repository_name == "fieldgateway" else 100

            response = Mock()
            response.raise_for_status.return_value = None
            response.json.return_value = {
                "name": name,
                "full_name": f"MaliMrav/{repository_name}",
                "html_url": f"https://github.com/MaliMrav/{repository_name}",
                "description": f"Description for {repository_name}",
                "topics": [],
                "size": size,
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
        self.assertEqual(get.call_count, 6)

        fieldgateway = library.get_project("fieldgateway")
        self.assertEqual(fieldgateway.display_name, "FieldGateway")
        self.assertEqual(fieldgateway.repository.size, 0)


if __name__ == "__main__":
    unittest.main()
