import sys
import unittest
from types import ModuleType, SimpleNamespace
from unittest.mock import patch

from hooks import catalogue
from library.knowledgebase import Library
from library.project import Project
from library.repository import RepositoryMetadata


class CollectionHookTests(unittest.TestCase):
    def setUp(self):
        project = Project(
            id="archtree",
            repository_id="MaliMrav/archtree",
            category="developer-tools",
        )
        metadata = RepositoryMetadata(
            name="archtree",
            full_name="MaliMrav/archtree",
            url="https://github.com/MaliMrav/archtree",
            description="A source tree viewer for software architecture.",
            topics=("developer-tools",),
            size=200,
            archived=False,
        )
        self.library = Library()
        self.library.assemble([project], {"archtree": metadata})
        self.previous_library = catalogue._library
        catalogue._library = self.library

    def tearDown(self):
        catalogue._library = self.previous_library

    def page(self, src_uri: str):
        return SimpleNamespace(file=SimpleNamespace(src_uri=src_uri))

    def test_inserts_project_listing_into_collection_page(self):
        markdown = "# Developer Tools\\n\\n## Projects\\n\\n<!-- library-project-list -->"
        rendered = catalogue.on_page_markdown(
            markdown,
            self.page("collections/developer-tools.md"),
        )

        self.assertNotIn(catalogue.PROJECT_LIST_MARKER, rendered)
        self.assertIn("[archtree](../projects/archtree.md)", rendered)
        self.assertIn("A source tree viewer for software architecture.", rendered)

    def test_inserts_project_index_into_all_projects_page(self):
        markdown = "# Projects\\n\\n## Project overviews\\n\\n<!-- library-project-index -->"
        rendered = catalogue.on_page_markdown(markdown, self.page("projects.md"))

        self.assertNotIn(catalogue.PROJECT_INDEX_MARKER, rendered)
        self.assertIn("[archtree](projects/archtree.md)", rendered)

    def test_adds_generated_project_pages_to_mkdocs_files(self):
        class FakeFile:
            @staticmethod
            def generated(config, src_uri, content):
                return SimpleNamespace(
                    src_uri=src_uri,
                    content=content,
                    config=config,
                )

        mkdocs = ModuleType("mkdocs")
        structure = ModuleType("mkdocs.structure")
        file_module = ModuleType("mkdocs.structure.files")
        file_module.File = FakeFile

        collected = []
        config = {"site_name": "The MaliMrav Library"}

        with patch.dict(
            sys.modules,
            {
                "mkdocs": mkdocs,
                "mkdocs.structure": structure,
                "mkdocs.structure.files": file_module,
            },
        ):
            returned = catalogue.on_files(collected, config)

        self.assertIs(returned, collected)
        self.assertEqual(len(collected), 1)
        self.assertEqual(collected[0].src_uri, "projects/archtree.md")
        self.assertIn("# archtree", collected[0].content)

    def test_leaves_non_collection_pages_unchanged(self):
        markdown = "# About\\n\\n<!-- not a project marker -->"

        self.assertEqual(
            catalogue.on_page_markdown(markdown, self.page("about/index.md")),
            markdown,
        )

    def test_fails_when_collection_marker_is_missing(self):
        with self.assertRaisesRegex(RuntimeError, "missing the project-list marker"):
            catalogue.on_page_markdown(
                "# Developer Tools",
                self.page("collections/developer-tools.md"),
            )

    def test_prebuild_caches_the_library_for_the_process(self):
        previous_library = catalogue._library
        catalogue._library = None

        try:
            with patch.object(catalogue, "Publisher") as publisher:
                publisher.return_value.prepare_library.return_value = self.library

                catalogue.on_pre_build({})
                catalogue.on_pre_build({})

                publisher.assert_called_once_with(root=catalogue.ROOT)
                publisher.return_value.prepare_library.assert_called_once_with()
                self.assertIs(catalogue._library, self.library)
        finally:
            catalogue._library = previous_library


if __name__ == "__main__":
    unittest.main()
