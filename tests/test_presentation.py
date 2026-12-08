import unittest

from library.knowledgebase import Library
from library.presentation import (
    render_collection,
    render_project,
    render_project_index,
)
from library.project import Project
from library.repository import RepositoryDocument, RepositoryMetadata, RepositoryReadme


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
            "### [FieldGateway](../projects/fieldgateway.md)",
            listing,
        )
        self.assertIn("**Status:** Planned", listing)
        self.assertIn("**Related:** [FieldNode](../projects/fieldnode.md)", listing)
        self.assertIn("A low-power, modular wireless sensor platform.", listing)
        self.assertIn("**Status:** Active", listing)
        self.assertIn("[Open repository](https://github.com/MaliMrav/FieldNode)", listing)

    def test_escapes_repository_description_markdown(self):
        project = Project(
            id="webex",
            repository_id="MaliMrav/webex",
            category="developer-tools",
        )
        library = Library()
        library.assemble(
            [project], {"webex": repo("webex", "A *tool* with [unsafe](link) text.")}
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

    def test_renders_project_overview_from_source_readme(self):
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
            display_name="FieldGateway",
        )
        source_readme = RepositoryReadme(
            path="README.md",
            url="https://github.com/MaliMrav/FieldNode/blob/main/README.md",
            content="""# FieldNode

A reusable wireless sensor platform.

## Design documentation

[Architecture](docs/architecture/README.md)

![Board](hardware/fieldnode.png)

[External](https://example.com)

~~~text
![Example](images/example.png)
## This is code, not a heading
~~~
""",
        )

        library = Library()
        library.assemble(
            [fieldnode, fieldgateway],
            {
                "fieldnode": repo(
                    "FieldNode",
                    "A low-power, modular wireless sensor platform.",
                ),
                "fieldgateway": repo(
                    "fieldgateway",
                    "Data collection and distribution",
                    size=0,
                ),
            },
            {"fieldnode": source_readme},
        )

        page = render_project(library.get_project("fieldnode"), library)

        self.assertIn("# FieldNode", page)
        self.assertIn("**Status:** Active", page)
        self.assertIn(
            "**Source README:** [View README on GitHub](https://github.com/MaliMrav/FieldNode/blob/main/README.md)",
            page,
        )
        self.assertIn("[Architecture](https://github.com/MaliMrav/FieldNode/blob/main/docs/architecture/README.md)", page)
        self.assertIn(
            "![Board](https://raw.githubusercontent.com/MaliMrav/FieldNode/main/hardware/fieldnode.png)",
            page,
        )
        self.assertIn("[External](https://example.com)", page)
        self.assertIn("### Design documentation", page)
        self.assertIn("[Example](images/example.png)", page)
        self.assertIn("## This is code, not a heading", page)
        self.assertIn("[FieldGateway](fieldgateway.md)", page)
        self.assertNotIn("# FieldNode\n\nA reusable", page)

    def test_resolves_repository_root_relative_links_from_nested_readme(self):
        project = Project(
            id="fieldnode",
            repository_id="MaliMrav/FieldNode",
            category="embedded-connected-systems",
        )
        readme = RepositoryReadme(
            path="docs/README.md",
            url="https://github.com/MaliMrav/FieldNode/blob/main/docs/README.md",
            content="""# FieldNode

[Root documentation](/docs/architecture/overview.md)

![Board](/docs/assets/fieldnode.png)
""",
        )
        library = Library()
        library.assemble(
            [project],
            {"fieldnode": repo("FieldNode", "A sensor node.")},
            {"fieldnode": readme},
        )

        page = render_project(library.get_project("fieldnode"), library)

        self.assertIn(
            "[Root documentation](https://github.com/MaliMrav/FieldNode/blob/main/docs/architecture/overview.md)",
            page,
        )
        self.assertIn(
            "![Board](https://raw.githubusercontent.com/MaliMrav/FieldNode/main/docs/assets/fieldnode.png)",
            page,
        )

    def test_renders_discovered_documentation_groups(self):
        project = Project(
            id="fieldnode",
            repository_id="MaliMrav/FieldNode",
            category="embedded-connected-systems",
        )
        documents = (
            RepositoryDocument(
                path="docs/architecture/README.md",
                title="Architecture",
                group="Documentation",
                url="https://github.com/MaliMrav/FieldNode/blob/main/docs/architecture/README.md",
            ),
            RepositoryDocument(
                path="hardware/README.md",
                title="Hardware overview",
                group="Hardware",
                url="https://github.com/MaliMrav/FieldNode/blob/main/hardware/README.md",
            ),
            RepositoryDocument(
                path="CHANGELOG.md",
                title="Changelog",
                group="Project resources",
                url="https://github.com/MaliMrav/FieldNode/blob/main/CHANGELOG.md",
            ),
        )
        library = Library()
        library.assemble(
            [project],
            {"fieldnode": repo("FieldNode", "A sensor node.")},
            documents={"fieldnode": documents},
        )

        page = render_project(library.get_project("fieldnode"), library)

        self.assertIn("## Further documentation", page)
        self.assertIn("### Documentation", page)
        self.assertIn("[Architecture](https://github.com/MaliMrav/FieldNode/blob/main/docs/architecture/README.md)", page)
        self.assertIn("### Hardware", page)
        self.assertIn("[Hardware overview](https://github.com/MaliMrav/FieldNode/blob/main/hardware/README.md)", page)
        self.assertIn("### Project resources", page)
        self.assertIn("[Changelog](https://github.com/MaliMrav/FieldNode/blob/main/CHANGELOG.md)", page)

    def test_renders_a_clear_placeholder_for_a_project_without_readme(self):
        project = Project(
            id="fieldgateway",
            repository_id="MaliMrav/fieldgateway",
            category="embedded-connected-systems",
            status="planned",
            display_name="FieldGateway",
        )
        library = Library()
        library.assemble(
            [project],
            {"fieldgateway": repo("fieldgateway", "Data collection and distribution", 0)},
        )

        page = render_project(library.get_project("fieldgateway"), library)

        self.assertIn("# FieldGateway", page)
        self.assertIn("**Status:** Planned", page)
        self.assertIn("Data collection and distribution", page)
        self.assertIn("A project README has not been published yet", page)

    def test_sanitises_active_html_in_source_readme(self):
        project = Project(
            id="webex",
            repository_id="MaliMrav/webex",
            category="developer-tools",
        )
        readme = RepositoryReadme(
            path="README.md",
            url="https://github.com/MaliMrav/webex/blob/main/README.md",
            content='''# webex

<script>alert("unsafe")</script>
<img src="javascript:alert(1)" onerror="alert(1)">
''',
        )
        library = Library()
        library.assemble(
            [project],
            {"webex": repo("webex", "A web extraction tool.")},
            {"webex": readme},
        )

        page = render_project(library.get_project("webex"), library)

        self.assertNotIn("<script>", page)
        self.assertNotIn("unsafe", page)
        self.assertNotIn("onerror", page)
        self.assertIn('src="#"', page)

    def test_renders_dynamic_project_index(self):
        project = Project(
            id="archtree",
            repository_id="MaliMrav/archtree",
            category="developer-tools",
        )
        library = Library()
        library.assemble(
            [project],
            {"archtree": repo("archtree", "A source tree viewer for software architecture.")},
        )

        index = render_project_index(library.projects)

        self.assertIn("[archtree](projects/archtree.md)", index)
        self.assertIn("Developer Tools · Active", index)


if __name__ == "__main__":
    unittest.main()
