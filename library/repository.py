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
from urllib.parse import urlparse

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


@dataclass(frozen=True)
class RepositoryReadme:
    """The authoritative README discovered from a GitHub repository."""

    path: str
    url: str
    content: str


class Repository:
    """Represents a project's source repository."""

    API_ROOT = "https://api.github.com"

    def __init__(self, project, location=None):
        self._project = project
        self._location = location
        self._metadata: RepositoryMetadata | None = None
        self._readme: RepositoryReadme | None = None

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

        self._metadata = RepositoryMetadata(
            name=name.strip(),
            full_name=full_name,
            url=repository_url,
            description=description.strip() if description else None,
            topics=tuple(topics),
            size=size,
            archived=archived,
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
