from dataclasses import dataclass

from .repository import Repository


@dataclass(frozen=True)
class Project:
    """
    A project participating in the MaliMrav Library.

    Catalogue metadata describes the Library's editorial placement.
    Repository-owned project information is discovered separately.
    """

    id: str
    repository_id: str
    category: str | None = None
    status: str = "active"
    relationships: tuple[str, ...] = ()
    display_name: str | None = None

    @property
    def repository(self) -> Repository:
        """
        Return the project's Repository.
        """
        return Repository(self)
