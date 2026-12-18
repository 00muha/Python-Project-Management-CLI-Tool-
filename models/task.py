"""Task model and JSON conversion helpers."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass
class Task:
    """A task in a project with an optional user assignee."""

    id: str
    project_id: str
    title: str
    status: str = "todo"
    assigned_to: str | None = None
    ID_PREFIX = "tsk"
    STATUSES = ("todo", "in-progress", "done")

    def __post_init__(self) -> None:
        """Validate the title and supported workflow status."""
        self.title = self.title.strip()
        if not self.title:
            raise ValueError("Task title cannot be empty")
        if self.status not in self.STATUSES:
            raise ValueError(f"Status must be one of: {', '.join(self.STATUSES)}")

    @classmethod
    def from_dict(cls, data: dict) -> "Task":
        """Build a task from a JSON-compatible dictionary."""
        return cls(
            id=data["id"],
            project_id=data["project_id"],
            title=data["title"],
            status=data.get("status", "todo"),
            assigned_to=data.get("assigned_to"),
        )

    def to_dict(self) -> dict:
        """Return the task as JSON-compatible data."""
        return {
            "id": self.id,
            "project_id": self.project_id,
            "title": self.title,
            "status": self.status,
            "assigned_to": self.assigned_to,
        }

    def __str__(self) -> str:
        """Return a concise task description for terminal output."""
        return f"{self.title} [{self.status}]"