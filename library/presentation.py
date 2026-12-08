"""
presentation.py

Render Library collections and project overviews.

Collection placement, lifecycle status, and relationships come from
the Library catalogue. Project narratives come from the source
repository README discovered at build time.
"""

import re
from urllib.parse import urljoin, urlsplit, urlunsplit

from .knowledgebase import Library, LibraryProject as ProjectEntry
from .repository import RepositoryDocument, RepositoryReadme


CATEGORY_LABELS = {
    "embedded-connected-systems": "Embedded & Connected Systems",
    "developer-tools": "Developer Tools",
    "infrastructure-operations": "Infrastructure & Operations",
}


def _escape_markdown(value: str) -> str:
    """Escape repository-supplied plain text before placing it in Markdown."""
    special = "\\" + chr(96) + "*_{}[]<>()#+!|"
    escaped = []

    for character in value:
        if character in special:
            escaped.append("\\")
        escaped.append(character)

    return "".join(escaped).replace("\n", " ").replace("\r", " ").strip()


def _rewrite_target(target: str, readme: RepositoryReadme, image: bool = False) -> str:
    """Resolve README-relative links against the canonical GitHub source file."""
    target = target.strip()
    if target.startswith("<") and target.endswith(">"):
        target = target[1:-1]

    if not target or target.startswith("#") or target.startswith("//"):
        return target

    try:
        parsed = urlsplit(target)
    except ValueError:
        return "#"

    if parsed.scheme:
        if parsed.scheme.lower() in {"https", "http", "mailto", "tel"}:
            return target
        return "#"

    # GitHub README paths beginning with / are repository-root-relative,
    # not host-root-relative and not relative to a nested README directory.
    if target.startswith("/"):
        source = urlsplit(readme.url)
        marker = "/blob/"
        marker_index = source.path.find(marker)
        if marker_index < 0:
            return "#"
        branch_and_repo = source.path[marker_index + len(marker):].split("/", 1)
        if not branch_and_repo or not branch_and_repo[0]:
            return "#"
        repository_root = (
            source.path[:marker_index]
            + marker
            + branch_and_repo[0]
            + "/"
        )
        base = urlunsplit(
            (source.scheme, source.netloc, repository_root, "", "")
        )
        resolved = urljoin(base, target.lstrip("/"))
    else:
        resolved = urljoin(readme.url, target)

    if not image:
        return resolved

    parts = urlsplit(resolved)
    marker = "/blob/"
    marker_index = parts.path.find(marker)

    if parts.scheme == "https" and parts.netloc.lower() == "github.com" and marker_index >= 0:
        raw_path = (
            parts.path[:marker_index]
            + "/"
            + parts.path[marker_index + len(marker):]
        )
        return urlunsplit(
            ("https", "raw.githubusercontent.com", raw_path, parts.query, parts.fragment)
        )

    return resolved


_FENCED_BLOCK = re.compile(
    r"(?ms)^ {0,3}(?P<fence>\x60{3,}|~{3,})[^\n]*\n.*?^ {0,3}(?P=fence)[ \t]*$"
)
_MARKDOWN_LINK = re.compile(
    r"(?P<image>!)?\[(?P<label>[^\]]*)\]"
    r"\((?P<destination><[^>]+>|[^)\s]+)(?P<title>\s+(?:\"[^\"]*\"|'[^']*'))?\)"
)
_REFERENCE_LINK = re.compile(
    r"(?m)^(?P<prefix>\s*\[[^\]]+\]:\s*)"
    r"(?P<destination><[^>]+>|\S+)(?P<suffix>.*)$"
)
_HTML_URL = re.compile(
    r"\b(?P<attribute>src|href)(?P<equals>\s*=\s*)"
    r"(?P<quote>[\"'])(?P<destination>.*?)(?P=quote)",
    re.IGNORECASE,
)
_EVENT_HANDLER = re.compile(
    r"\s+on[a-z][\w:-]*\s*=\s*(?:\"[^\"]*\"|'[^']*'|[^\s>]+)",
    re.IGNORECASE,
)
_STYLE_ATTRIBUTE = re.compile(
    r"\s+style\s*=\s*(?:\"[^\"]*\"|'[^']*'|[^\s>]+)",
    re.IGNORECASE,
)


def _transform_readme_text(text: str, readme: RepositoryReadme) -> str:
    """Rewrite local document and image references and remove active HTML."""
    for tag in (
        "script", "style", "iframe", "object", "embed", "svg", "form",
        "meta", "base", "link",
    ):
        text = re.sub(
            rf"(?is)<{tag}\b[^>]*>.*?</{tag}\s*>",
            "",
            text,
        )
        text = re.sub(rf"(?is)<{tag}\b[^>]*/?>", "", text)

    text = _EVENT_HANDLER.sub("", text)
    text = _STYLE_ATTRIBUTE.sub("", text)

    def markdown_link(match):
        destination = match.group("destination")
        wrapped = destination.startswith("<") and destination.endswith(">")
        raw_destination = destination[1:-1] if wrapped else destination
        resolved = _rewrite_target(
            raw_destination,
            readme,
            image=bool(match.group("image")),
        )
        if wrapped:
            resolved = f"<{resolved}>"

        return (
            f"{match.group('image') or ''}[{match.group('label')}]"
            f"({resolved}{match.group('title') or ''})"
        )

    text = _MARKDOWN_LINK.sub(markdown_link, text)

    def reference_link(match):
        destination = match.group("destination")
        wrapped = destination.startswith("<") and destination.endswith(">")
        raw_destination = destination[1:-1] if wrapped else destination
        resolved = _rewrite_target(raw_destination, readme)
        if wrapped:
            resolved = f"<{resolved}>"
        return f"{match.group('prefix')}{resolved}{match.group('suffix')}"

    text = _REFERENCE_LINK.sub(reference_link, text)

    def html_url(match):
        attribute = match.group("attribute")
        destination = match.group("destination")
        resolved = _rewrite_target(
            destination,
            readme,
            image=attribute.lower() == "src",
        )
        return (
            f"{attribute}{match.group('equals')}"
            f"{match.group('quote')}{resolved}{match.group('quote')}"
        )

    return _HTML_URL.sub(html_url, text)


def _transform_outside_fenced_blocks(markdown: str, transform) -> str:
    """Apply a transformation to Markdown text, preserving fenced examples."""
    chunks = []
    position = 0

    for match in _FENCED_BLOCK.finditer(markdown):
        chunks.append(transform(markdown[position:match.start()]))
        chunks.append(match.group())
        position = match.end()

    chunks.append(transform(markdown[position:]))
    return "".join(chunks)


def _rewrite_readme_links(markdown: str, readme: RepositoryReadme) -> str:
    """Rewrite links outside fenced code blocks, leaving examples untouched."""
    return _transform_outside_fenced_blocks(
        markdown,
        lambda text: _transform_readme_text(text, readme),
    )


def _remove_readme_title(markdown: str) -> str:
    """Remove the source README H1 because the Library supplies the page title."""
    return re.sub(
        r"\A(?:\ufeff)?#\s+[^\n]*(?:\n+|$)",
        "",
        markdown,
        count=1,
    )


def _shift_readme_headings(markdown: str) -> str:
    """Shift source headings without altering code examples."""
    heading = re.compile(r"(?m)^( {0,3})(#{1,6})([ \t]+.*)$")

    def shift(match):
        level = min(len(match.group(2)) + 1, 6)
        return f"{match.group(1)}{'#' * level}{match.group(3)}"

    return _transform_outside_fenced_blocks(
        markdown,
        lambda text: heading.sub(shift, text),
    )


def render_collection(
    projects: tuple[ProjectEntry, ...],
    library: Library,
) -> str:
    """
    Render project entries assigned to one collection.

    The short description comes from GitHub repository metadata. Each
    name links to the generated Library overview, while the repository
    remains one click away as the canonical source.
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
            f"### [{title}](../projects/{project.id}.md)",
            "",
            description,
            "",
            f"**Status:** {project.status.title()}",
        ]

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
            related.append(
                f"[{related_title}](../projects/{related_id}.md)"
            )

        if related:
            section.extend([
                "",
                f"**Related:** {', '.join(related)}",
            ])

        section.extend([
            "",
            f"[Open repository]({repository.url})",
        ])
        sections.append("\n".join(section))

    return "\n\n---\n\n".join(sections)


def render_project_index(projects: tuple[ProjectEntry, ...]) -> str:
    """Render the dynamic overview index for the All Projects page."""
    if not projects:
        return "_No projects are currently published in the Library._"

    entries = []

    for entry in projects:
        title = _escape_markdown(entry.display_name)
        description = _escape_markdown(
            entry.repository.description or "No repository description is available yet."
        )
        status = entry.project.status.title()
        category = CATEGORY_LABELS.get(
            entry.project.category,
            entry.project.category or "Uncategorised",
        )
        entries.append(
            f"- [{title}](projects/{entry.project.id}.md) — "
            f"{description}  \n  "
            f"<small>{category} · {status}</small>"
        )

    return "\n".join(entries)


def _render_documentation_links(
    documents: tuple[RepositoryDocument, ...],
) -> list[str]:
    """Group discovered source links into readable project-resource sections."""
    if not documents:
        return []

    groups: dict[str, list[RepositoryDocument]] = {}
    for document in documents:
        groups.setdefault(document.group, []).append(document)

    lines = ["", "## Further documentation", ""]
    for group, entries in groups.items():
        lines.extend([f"### {group}", ""])
        for document in entries:
            title = _escape_markdown(document.title)
            lines.append(f"- [{title}]({document.url})")
        lines.append("")

    return lines


def render_project(entry: ProjectEntry, library: Library) -> str:
    """Render a reader-facing project page from its authoritative README."""
    project = entry.project
    repository = entry.repository
    title = _escape_markdown(entry.display_name)
    repository_name = _escape_markdown(repository.full_name)

    sections = [
        f"# {title}",
        "",
        f"**Status:** {project.status.title()}  ",
        f"**Repository:** [{repository_name}]({repository.url})",
    ]

    if entry.readme is not None:
        sections.extend([
            f"**Source README:** [View README on GitHub]({entry.readme.url})",
        ])

    related = []
    for related_id in project.relationships:
        related_entry = library.get_project(related_id)
        if related_entry is None:
            continue
        related_title = _escape_markdown(related_entry.display_name)
        related.append(f"[{related_title}]({related_id}.md)")

    if related:
        sections.extend([
            "",
            f"**Related projects:** {', '.join(related)}",
        ])

    sections.extend(["", "---", ""])

    if entry.readme is None:
        if repository.description:
            sections.append(_escape_markdown(repository.description))
            sections.append("")
        sections.append(
            "_A project README has not been published yet. "
            "This overview will grow from the source repository when its README becomes available._"
        )
    else:
        content = _remove_readme_title(entry.readme.content)
        content = _rewrite_readme_links(content, entry.readme)
        content = _shift_readme_headings(content)

        if content.strip():
            sections.append(content.strip())
        else:
            sections.append("_The source README is currently empty._")

    sections.extend(_render_documentation_links(entry.documents))

    return "\n".join(sections).strip() + "\n"
