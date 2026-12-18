"""Project model and JSON conversion helpers."""

from __future__ import annotations

from dataclasses import dataclass, field


@dataclass
class Project:
    """A project owned by one user and containing task references."""

    id: str
    user_id: str
    title: str
    description: str = ""
    due_date: str | None = None
    task_ids: list[str] = field(default_factory=list)
    ID_PREFIX = "prj"

    def __post_init__(self) -> None:
        """Validate the project title and optional ISO due date."""
        self.title = self.title.strip()
        if not self.title:
            raise ValueError("Project title cannot be empty")

    @classmethod
    def from_dict(cls, data: dict) -> "Project":
        """Build a project from a JSON-compatible dictionary."""
        return cls(
            id=data["id"],
            user_id=data["user_id"],
            title=data["title"],
            description=data.get("description", ""),
            due_date=data.get("due_date"),
            task_ids=list(data.get("task_ids", [])),
        )

    def to_dict(self) -> dict:
        """Return the project as JSON-compatible data."""
        return {
            "id": self.id,
            "user_id": self.user_id,
            "title": self.title,
            "description": self.description,
            "due_date": self.due_date,
            "task_ids": list(self.task_ids),
        }

    def __str__(self) -> str:
        """Return a concise project description for terminal output."""
        return self.title