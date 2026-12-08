"""
MkDocs hooks for the MaliMrav Library.

The hook prepares the Library for the lifetime of the MkDocs process,
generates one project overview page per catalogue entry, and inserts
dynamic project listings into the Library's collection and index pages.
"""

from pathlib import Path
import sys


ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from library.presentation import (
    render_collection,
    render_project,
    render_project_index,
)
from library.publisher import Publisher


PROJECT_LIST_MARKER = "<!-- library-project-list -->"
PROJECT_INDEX_MARKER = "<!-- library-project-index -->"

COLLECTION_PAGES = {
    "collections/embedded-connected-systems.md": "embedded-connected-systems",
    "collections/developer-tools.md": "developer-tools",
    "collections/infrastructure-operations.md": "infrastructure-operations",
}

_library = None


def on_pre_build(config):
    """
    Discover the catalogue and repository data before page rendering.

    The result is cached for the life of the MkDocs process. This keeps
    repeated mkdocs serve rebuilds from consuming the GitHub API quota.
    Restart the server to refresh repository metadata and READMEs after
    changing a repository description, README, or catalogue manifest.
    """
    global _library

    if _library is None:
        publisher = Publisher(root=ROOT)
        _library = publisher.prepare_library()


def on_files(files, config):
    """
    Add generated project overview pages to the MkDocs file collection.

    MkDocs 1.6 supports in-memory generated files, so no README or
    project overview is copied into the Library source tree.
    """
    if _library is None:
        raise RuntimeError(
            "The Library catalogue has not been prepared. "
            "Check that the catalogue hook is enabled in mkdocs.yml."
        )

    from mkdocs.structure.files import File

    for entry in _library.projects:
        source_uri = f"projects/{entry.project.id}.md"
        content = render_project(entry, _library)
        files.append(File.generated(config, source_uri, content=content))

    return files


def on_page_markdown(markdown, page, **kwargs):
    """Replace dynamic index and collection markers with assembled entries."""
    source_uri = page.file.src_uri

    if source_uri == "projects.md":
        if _library is None:
            raise RuntimeError(
                "The Library catalogue has not been prepared. "
                "Check that the catalogue hook is enabled in mkdocs.yml."
            )

        if PROJECT_INDEX_MARKER not in markdown:
            raise RuntimeError(
                f"Projects page '{source_uri}' is missing "
                f"the project-index marker '{PROJECT_INDEX_MARKER}'."
            )

        return markdown.replace(
            PROJECT_INDEX_MARKER,
            render_project_index(_library.projects),
            1,
        )

    category = COLLECTION_PAGES.get(source_uri)
    if category is None:
        return markdown

    if _library is None:
        raise RuntimeError(
            "The Library catalogue has not been prepared. "
            "Check that the catalogue hook is enabled in mkdocs.yml."
        )

    if PROJECT_LIST_MARKER not in markdown:
        raise RuntimeError(
            f"Collection page '{source_uri}' is missing "
            f"the project-list marker '{PROJECT_LIST_MARKER}'."
        )

    listing = render_collection(
        _library.projects_for_category(category),
        _library,
    )

    return markdown.replace(PROJECT_LIST_MARKER, listing, 1)
