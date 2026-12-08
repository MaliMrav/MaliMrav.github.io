import unittest

from library.knowledgebase import Library
from library.project import Project
from library.repository import RepositoryMetadata


def metadata(name: str, description: str = "Project description") -> RepositoryMetadata:
    return RepositoryMetadata(
        name=name,
        full_name=f"MaliMrav/{name}",
        url=f"https://github.com/MaliMrav/{name}",
        description=description,
        topics=(),
        size=100,
        archived=False,
    )


class LibraryTests(unittest.TestCase):
    def test_assembles_and_sorts_projects_by_category(self):
        projects = [
            Project(
                id="telemetry",
                repository_id="MaliMrav/Telemetry",
                category="embedded-connected-systems",
            ),
            Project(
                id="fieldnode",
                repository_id="MaliMrav/FieldNode",
                category="embedded-connected-systems",
                display_name="FieldNode",
            ),
            Project(
                id="webex",
                repository_id="MaliMrav/webex",
                category="developer-tools",
            ),
        ]
        repositories = {
            "telemetry": metadata("Telemetry"),
            "fieldnode": metadata("FieldNode"),
            "webex": metadata("webex"),
        }

        library = Library()
        library.assemble(projects, repositories)

        self.assertEqual(library.count, 3)
        self.assertEqual(
            [entry.display_name for entry in library.projects_for_category(
                "embedded-connected-systems"
            )],
            ["FieldNode", "Telemetry"],
        )
        self.assertEqual(
            [entry.display_name for entry in library.projects_for_category(
                "developer-tools"
            )],
            ["webex"],
        )
        self.assertEqual(library.projects_for_category("unknown"), ())

    def test_uses_repository_name_when_no_override_exists(self):
        project = Project(
            id="webex",
            repository_id="MaliMrav/webex",
            category="developer-tools",
        )
        library = Library()
        library.assemble([project], {"webex": metadata("webex")})

        self.assertEqual(library.get_project("webex").display_name, "webex")

    def test_requires_repository_metadata(self):
        project = Project(
            id="missing",
            repository_id="MaliMrav/missing",
            category="developer-tools",
        )

        with self.assertRaisesRegex(ValueError, "Missing repository metadata"):
            Library().assemble([project], {})


if __name__ == "__main__":
    unittest.main()
