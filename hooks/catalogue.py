"""
MkDocs hooks for the MaliMrav Library.

The hook prepares the Library for the lifetime of the MkDocs process
and inserts catalogue-driven project listings into collection pages.
"""

from pathlib import Path
import sys


ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from library.presentation import render_collection
from library.publisher import Publisher


PROJECT_LIST_MARKER = "<!-- library-project-list -->"

COLLECTION_PAGES = {
    "collections/embedded-connected-systems.md": "embedded-connected-systems",
    "collections/developer-tools.md": "developer-tools",
    "collections/infrastructure-operations.md": "infrastructure-operations",
}

_library = None


def on_pre_build(config):
    """
    Discover the catalogue and repository metadata before page rendering.

    The result is cached for the life of the MkDocs process. This keeps
    repeated mkdocs serve rebuilds from consuming the GitHub API quota.
    Restart the server to refresh repository metadata after changing a
    repository description or catalogue manifest.
    """
    global _library

    if _library is None:
        publisher = Publisher(root=ROOT)
        _library = publisher.prepare_library()


def on_page_markdown(markdown, page, **kwargs):
    """
    Replace the project-list marker on each collection page.
    """
    category = COLLECTION_PAGES.get(page.file.src_uri)

    if category is None:
        return markdown

    if _library is None:
        raise RuntimeError(
            "The Library catalogue has not been prepared. "
            "Check that the catalogue hook is enabled in mkdocs.yml."
        )

    if PROJECT_LIST_MARKER not in markdown:
        raise RuntimeError(
            f"Collection page '{page.file.src_uri}' is missing "
            f"the project-list marker '{PROJECT_LIST_MARKER}'."
        )

    listing = render_collection(
        _library.projects_for_category(category),
        _library,
    )

    return markdown.replace(PROJECT_LIST_MARKER, listing, 1)
