from dataclasses import dataclass

from .repository import Repository


@dataclass(frozen=True)
class Project:
    """
    A project participating in the MaliMrav Library.
    """

    id: str
    repository_id: str

    @property
    def repository(self) -> Repository:
        """
        Return the project's Repository.
        """
        return Repository(self)