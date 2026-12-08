import unittest

from library.knowledgebase import Library
from library.presentation import render_collection
from library.project import Project
from library.repository import RepositoryMetadata


def repo(name: str, description: str, size: int = 100) -> RepositoryMetadata:
    return RepositoryMetadata(
        name=name,
        full_name=f"MaliMrav/{name}",
        url=f"https://github.com/MaliMrav/{name}",
        description=description,
        topics=(),
        size=size,
        archived=False,
    )


class PresentationTests(unittest.TestCase):
    def test_renders_repository_data_status_and_relationships(self):
        fieldnode = Project(
            id="fieldnode",
            repository_id="MaliMrav/FieldNode",
            category="embedded-connected-systems",
            relationships=("fieldgateway",),
            display_name="FieldNode",
        )
        fieldgateway = Project(
            id="fieldgateway",
            repository_id="MaliMrav/fieldgateway",
            category="embedded-connected-systems",
            status="planned",
            relationships=("fieldnode",),
            display_name="FieldGateway",
        )

        library = Library()
        library.assemble(
            [fieldnode, fieldgateway],
            {
                "fieldnode": repo(
                    "FieldNode",
                    "A low-power, modular wireless sensor platform."
                ),
                "fieldgateway": repo(
                    "fieldgateway",
                    "Data collection and distribution",
                    size=0,
                ),
            },
        )

        listing = render_collection(
            library.projects_for_category("embedded-connected-systems"),
            library,
        )

        self.assertIn(
            "### [FieldGateway](https://github.com/MaliMrav/fieldgateway)",
            listing,
        )
        self.assertIn("**Status:** Planned", listing)
        self.assertIn("does not contain project files yet", listing)
        self.assertIn("**Related:** [FieldNode]", listing)
        self.assertIn("A low-power, modular wireless sensor platform.", listing)
        self.assertIn("**Status:** Active", listing)

    def test_escapes_repository_description_markdown(self):
        project = Project(
            id="webex",
            repository_id="MaliMrav/webex",
            category="developer-tools",
        )
        library = Library()
        library.assemble(
            [project],
            {"webex": repo("webex", "A *tool* with [unsafe](link) text.")},
        )

        listing = render_collection(
            library.projects_for_category("developer-tools"),
            library,
        )

        self.assertIn(r"A \*tool\* with \[unsafe\]\(link\) text.", listing)

    def test_renders_empty_collection_message(self):
        self.assertEqual(
            render_collection((), Library()),
            "_No projects are currently assigned to this collection._",
        )


if __name__ == "__main__":
    unittest.main()
