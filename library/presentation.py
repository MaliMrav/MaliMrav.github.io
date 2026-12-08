"""
presentation.py

Render Library projects for collection landing pages.

All project descriptions and repository links come from discovered
GitHub metadata. Collection placement, status, display-name overrides,
and relationships come from the Library catalogue.
"""

from .knowledgebase import Library, LibraryProject


def _escape_markdown(value: str) -> str:
    """Escape repository-supplied text before placing it in Markdown."""
    special = "\\`*_{}[]<>()#+!|"
    escaped = []

    for character in value:
        if character in special:
            escaped.append("\\")
        escaped.append(character)

    return "".join(escaped).replace("\n", " ").replace("\r", " ").strip()


def render_collection(
    projects: tuple[LibraryProject, ...],
    library: Library,
) -> str:
    """
    Render the project entries assigned to one collection.

    Repository descriptions are treated as plain text, not trusted
    Markdown. Links are generated from the canonical GitHub repository
    URLs returned by the GitHub API.
    """
    if not projects:
        return "_No projects are currently assigned to this collection._"

    sections = []

    for entry in projects:
        project = entry.project
        repository = entry.repository
        title = _escape_markdown(entry.display_name)
        description = _escape_markdown(
            repository.description or "No repository description is available yet."
        )

        section = [
            f"### [{title}]({repository.url})",
            "",
            description,
            "",
            f"**Status:** {project.status.title()}",
        ]

        if repository.is_empty:
            section.extend([
                "",
                "_This repository does not contain project files yet._",
            ])

        if repository.archived and project.status != "archived":
            section.extend([
                "",
                "_GitHub currently marks this repository as archived._",
            ])

        related = []
        for related_id in project.relationships:
            related_entry = library.get_project(related_id)
            if related_entry is None:
                continue

            related_title = _escape_markdown(related_entry.display_name)
            related_url = related_entry.repository.url
            related.append(f"[{related_title}]({related_url})")

        if related:
            section.extend([
                "",
                f"**Related:** {', '.join(related)}",
            ])

        section.extend(["", f"[Open repository]({repository.url})"])
        sections.append("\n".join(section))

    return "\n\n---\n\n".join(sections)
