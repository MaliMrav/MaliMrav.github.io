"""
repository.py

Represents a project's source repository.

The Publisher discovers repository metadata and the repository-owned
README. It does not clone the repository or maintain a local copy of
project documentation.
"""

from base64 import b64decode
import binascii
from dataclasses import dataclass
import os
import re
from pathlib import PurePosixPath
from urllib.parse import quote, urlparse

import requests


@dataclass(frozen=True)
class RepositoryMetadata:
    """Public repository metadata discovered from GitHub."""

    name: str
    full_name: str
    url: str
    description: str | None
    topics: tuple[str, ...]
    size: int
    archived: bool
    default_branch: str = "main"


@dataclass(frozen=True)
class RepositoryReadme:
    """The authoritative README discovered from a GitHub repository."""

    path: str
    url: str
    content: str


@dataclass(frozen=True)
class RepositoryDocument:
    """A useful documentation or resource entry discovered in a repository."""

    path: str
    title: str
    group: str
    url: str


class Repository:
    """Represents a project's source repository."""

    API_ROOT = "https://api.github.com"

    def __init__(self, project, location=None):
        self._project = project
        self._location = location
        self._metadata: RepositoryMetadata | None = None
        self._readme: RepositoryReadme | None = None
        self._documents: tuple[RepositoryDocument, ...] = ()

    @property
    def project(self):
        """Return the owning Project."""
        return self._project

    @property
    def location(self):
        """Return the local repository location, if one exists."""
        return self._location

    @property
    def exists(self) -> bool:
        """Return True if a local repository copy has been fetched."""
        return self._location is not None and self._location.exists()

    @property
    def metadata(self) -> RepositoryMetadata | None:
        """Return metadata from the most recent discovery."""
        return self._metadata

    @property
    def readme(self) -> RepositoryReadme | None:
        """Return the README from the most recent discovery."""
        return self._readme

    @property
    def documents(self) -> tuple[RepositoryDocument, ...]:
        """Return the useful documentation entries from the most recent discovery."""
        return self._documents

    def _repository_id(self) -> str:
        repository_id = self._project.repository_id

        if not isinstance(repository_id, str) or not re.fullmatch(
            r"[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+", repository_id
        ):
            raise ValueError(
                f"Invalid repository identifier for project "
                f"'{self._project.id}': {repository_id!r}"
            )

        return repository_id

    @staticmethod
    def _headers() -> dict[str, str]:
        headers = {
            "Accept": "application/vnd.github+json",
            "X-GitHub-Api-Version": "2022-11-28",
            "User-Agent": "MaliMrav-Library-Publisher",
        }

        token = os.getenv("GITHUB_TOKEN")
        if token:
            headers["Authorization"] = f"Bearer {token}"

        return headers

    def discover(self) -> RepositoryMetadata:
        """
        Discover public repository metadata through the GitHub REST API.

        A GITHUB_TOKEN environment variable may be supplied to increase
        the API rate limit for automated builds. Public repositories can
        otherwise be read without authentication.
        """
        repository_id = self._repository_id()
        url = f"{self.API_ROOT}/repos/{repository_id}"

        try:
            response = requests.get(url, headers=self._headers(), timeout=15)
            response.raise_for_status()
            payload = response.json()
        except requests.RequestException as error:
            raise RuntimeError(
                f"Unable to discover GitHub repository '{repository_id}' "
                f"for project '{self._project.id}': {error}"
            ) from error
        except ValueError as error:
            raise RuntimeError(
                f"GitHub returned invalid JSON for repository '{repository_id}'"
            ) from error

        if not isinstance(payload, dict):
            raise RuntimeError(
                f"GitHub returned an unexpected response for '{repository_id}'"
            )

        name = payload.get("name")
        full_name = payload.get("full_name")
        repository_url = payload.get("html_url")
        description = payload.get("description")
        size = payload.get("size")
        topics = payload.get("topics", [])
        archived = payload.get("archived", False)
        default_branch = payload.get("default_branch", "main")

        if not isinstance(name, str) or not name.strip():
            raise RuntimeError(f"GitHub response for '{repository_id}' has no name")

        if not isinstance(full_name, str) or full_name.lower() != repository_id.lower():
            raise RuntimeError(
                f"GitHub returned unexpected repository identity for '{repository_id}'"
            )

        parsed_url = urlparse(repository_url) if isinstance(repository_url, str) else None
        expected_path = f"/{full_name}".lower()

        if (
            parsed_url is None
            or parsed_url.scheme != "https"
            or parsed_url.netloc.lower() != "github.com"
            or parsed_url.path.rstrip("/").lower() != expected_path
            or parsed_url.query
            or parsed_url.fragment
        ):
            raise RuntimeError(
                f"GitHub response for '{repository_id}' has an invalid repository URL"
            )

        if description is not None and not isinstance(description, str):
            raise RuntimeError(
                f"GitHub response for '{repository_id}' has an invalid description"
            )

        if type(size) is not int or size < 0:
            raise RuntimeError(
                f"GitHub response for '{repository_id}' has an invalid repository size"
            )

        if not isinstance(topics, list) or any(
            not isinstance(topic, str) for topic in topics
        ):
            raise RuntimeError(
                f"GitHub response for '{repository_id}' has invalid topics"
            )

        if not isinstance(archived, bool):
            raise RuntimeError(
                f"GitHub response for '{repository_id}' has an invalid archived value"
            )

        if (
            not isinstance(default_branch, str)
            or not default_branch.strip()
            or any(character.isspace() or ord(character) < 32 for character in default_branch)
        ):
            raise RuntimeError(
                f"GitHub response for '{repository_id}' has an invalid default branch"
            )

        self._metadata = RepositoryMetadata(
            name=name.strip(),
            full_name=full_name,
            url=repository_url,
            description=description.strip() if description else None,
            topics=tuple(topics),
            size=size,
            archived=archived,
            default_branch=default_branch.strip(),
        )

        return self._metadata

    def discover_readme(self) -> RepositoryReadme | None:
        """
        Discover and decode the repository's README through GitHub.

        A 404 means that the repository does not currently publish a
        README. This is valid for an empty or planned repository.
        """
        repository_id = self._repository_id()
        url = f"{self.API_ROOT}/repos/{repository_id}/readme"

        try:
            response = requests.get(url, headers=self._headers(), timeout=15)

            if response.status_code == 404:
                self._readme = None
                return None

            response.raise_for_status()
            payload = response.json()
        except requests.RequestException as error:
            raise RuntimeError(
                f"Unable to discover README for GitHub repository '{repository_id}' "
                f"and project '{self._project.id}': {error}"
            ) from error
        except ValueError as error:
            raise RuntimeError(
                f"GitHub returned invalid README JSON for '{repository_id}'"
            ) from error

        if not isinstance(payload, dict):
            raise RuntimeError(
                f"GitHub returned an unexpected README response for '{repository_id}'"
            )

        path = payload.get("path")
        readme_url = payload.get("html_url")
        encoded_content = payload.get("content")
        encoding = payload.get("encoding")

        if not isinstance(path, str) or not path.strip():
            raise RuntimeError(f"GitHub README response for '{repository_id}' has no path")

        readme_path = PurePosixPath(path)
        if readme_path.is_absolute() or ".." in readme_path.parts:
            raise RuntimeError(
                f"GitHub README response for '{repository_id}' has an invalid path"
            )

        parsed_url = urlparse(readme_url) if isinstance(readme_url, str) else None
        expected_prefix = f"/{repository_id}/blob/".lower()

        if (
            parsed_url is None
            or parsed_url.scheme != "https"
            or parsed_url.netloc.lower() != "github.com"
            or not parsed_url.path.lower().startswith(expected_prefix)
            or parsed_url.query
            or parsed_url.fragment
        ):
            raise RuntimeError(
                f"GitHub README response for '{repository_id}' has an invalid source URL"
            )

        if not isinstance(encoded_content, str) or encoding != "base64":
            raise RuntimeError(
                f"GitHub README response for '{repository_id}' has unsupported content"
            )

        try:
            compact_content = "".join(encoded_content.split())
            content = b64decode(compact_content, validate=True).decode("utf-8")
        except (binascii.Error, UnicodeDecodeError, ValueError) as error:
            raise RuntimeError(
                f"GitHub returned invalid README content for '{repository_id}'"
            ) from error

        self._readme = RepositoryReadme(
            path=path,
            url=readme_url,
            content=content,
        )
        return self._readme


    @staticmethod
    def _document_details(path: str) -> tuple[str, str] | None:
        """Return the display group and title for a useful repository document."""
        from pathlib import PurePosixPath

        candidate = PurePosixPath(path)
        parts = candidate.parts
        lowered = path.casefold()

        if lowered.startswith("docs/") and candidate.suffix.casefold() == ".md":
            relative_parts = parts[1:]
            filename = relative_parts[-1].casefold()

            if filename == "index.md":
                return "Documentation", "Documentation index"

            if filename == "readme.md":
                if len(relative_parts) == 1:
                    return "Documentation", "Documentation overview"

                directory_parts = relative_parts[:-1]
                title = " / ".join(
                    part.replace("-", " ").replace("_", " ").title()
                    for part in directory_parts
                )
                return "Documentation", title

            if len(relative_parts) == 1:
                title = candidate.stem.replace("-", " ").replace("_", " ").title()
                if title.casefold() == "architecture":
                    title = "Architecture guide"
                return "Documentation", title

            return None

        if lowered.startswith("hardware/") and candidate.name.casefold() == "readme.md":
            directory_parts = parts[1:-1]
            if not directory_parts:
                return "Hardware", "Hardware overview"

            title = " / ".join(
                part.replace("-", " ").replace("_", " ").title()
                for part in directory_parts
            )
            return "Hardware", title

        root_resources = {
            "architectural_history.md": ("Project resources", "Architectural history"),
            "changelog.md": ("Project resources", "Changelog"),
            "changelog": ("Project resources", "Changelog"),
            "changes.md": ("Project resources", "Changes"),
            "history.md": ("Project resources", "Project history"),
            "roadmap.md": ("Project resources", "Roadmap"),
            "contributing.md": ("Project resources", "Contributing"),
            "license": ("Project resources", "Licence"),
            "license.md": ("Project resources", "Licence"),
            "license.txt": ("Project resources", "Licence"),
            "philosophy.md": ("Project resources", "Project philosophy"),
            "code_of_conduct.md": ("Project resources", "Code of conduct"),
            "security.md": ("Project resources", "Security policy"),
        }

        if len(parts) == 1:
            return root_resources.get(candidate.name.casefold())

        return None

    def discover_documents(
        self,
        default_branch: str | None = None,
    ) -> tuple[RepositoryDocument, ...]:
        """
        Discover documentation entry points from the Git repository tree.

        Only documentation landing pages, hardware README files, and
        selected top-level project resources are exposed. Individual
        implementation files and the repository README are not copied
        or listed here; all links point to their source in GitHub.
        """
        repository_id = self._repository_id()
        branch = default_branch or (
            self._metadata.default_branch if self._metadata else "main"
        )

        if (
            not isinstance(branch, str)
            or not branch.strip()
            or any(character.isspace() or ord(character) < 32 for character in branch)
        ):
            raise ValueError(
                f"Invalid default branch for project '{self._project.id}': {branch!r}"
            )

        branch = branch.strip()
        encoded_branch = quote(branch, safe="")
        url = f"{self.API_ROOT}/repos/{repository_id}/git/trees/{encoded_branch}"

        try:
            response = requests.get(
                url,
                headers=self._headers(),
                params={"recursive": "1"},
                timeout=20,
            )

            # GitHub returns 409 when the repository has no Git objects yet.
            if response.status_code == 409:
                self._documents = ()
                return self._documents

            response.raise_for_status()
            payload = response.json()
        except requests.RequestException as error:
            raise RuntimeError(
                f"Unable to discover documentation for GitHub repository "
                f"'{repository_id}' and project '{self._project.id}': {error}"
            ) from error
        except ValueError as error:
            raise RuntimeError(
                f"GitHub returned invalid repository tree JSON for '{repository_id}'"
            ) from error

        if not isinstance(payload, dict):
            raise RuntimeError(
                f"GitHub returned an unexpected repository tree for '{repository_id}'"
            )

        if payload.get("truncated") is True:
            raise RuntimeError(
                f"GitHub returned a truncated repository tree for '{repository_id}'; "
                "documentation discovery cannot be considered complete"
            )

        tree = payload.get("tree")
        if not isinstance(tree, list):
            raise RuntimeError(
                f"GitHub repository tree for '{repository_id}' has no valid tree list"
            )

        documents = []
        seen_paths: set[str] = set()

        for item in tree:
            if (
                not isinstance(item, dict)
                or item.get("type") != "blob"
                or item.get("mode") == "120000"
            ):
                continue

            path = item.get("path")
            if not isinstance(path, str) or not path:
                continue

            details = self._document_details(path)
            if details is None:
                continue

            group, title = details
            if path in seen_paths:
                continue
            seen_paths.add(path)

            encoded_path = quote(path, safe="/")
            source_url = (
                f"https://github.com/{repository_id}/blob/"
                f"{encoded_branch}/{encoded_path}"
            )
            documents.append(
                RepositoryDocument(
                    path=path,
                    title=title,
                    group=group,
                    url=source_url,
                )
            )

        group_order = {
            "Documentation": 0,
            "Hardware": 1,
            "Project resources": 2,
        }
        self._documents = tuple(
            sorted(
                documents,
                key=lambda document: (
                    group_order.get(document.group, 99),
                    document.title.casefold(),
                    document.path.casefold(),
                ),
            )
        )
        return self._documents

    def fetch(self) -> None:
        """
        Retrieve repository source.

        Cloning and local source discovery are intentionally deferred.
        """
        raise NotImplementedError(
            "Repository cloning is not implemented in this milestone"
        )

    def validate(self) -> None:
        """Validate a fetched local repository (not yet implemented)."""
        raise NotImplementedError(
            "Local repository validation is not implemented in this milestone"
        )
