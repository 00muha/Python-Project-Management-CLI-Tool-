"""Application operations for users, projects, and tasks."""

from __future__ import annotations

from uuid import uuid4

from models import Project, Task, User
from utils.storage import JSONStorage, StorageError


class ManagerError(Exception):
    """Raised when an operation references invalid or ambiguous data."""


class Manager:
    """Coordinate model relationships and persist every mutation."""

    def __init__(self, data_file: str = "data/management.json") -> None:
        """Load all records from the configured JSON file."""
        self.storage = JSONStorage(data_file)
        data = self.storage.load()
        try:
            self.users = {item["id"]: User.from_dict(item) for item in data["users"]}
            self.projects = {
                item["id"]: Project.from_dict(item) for item in data["projects"]
            }
            self.tasks = {item["id"]: Task.from_dict(item) for item in data["tasks"]}
            self._validate_relationships()
        except (KeyError, TypeError, ValueError) as error:
            raise StorageError(f"Invalid entity data in {data_file}: {error}") from error

    def _validate_relationships(self) -> None:
        """Ensure every persisted project, task, and assignee reference exists."""
        for project in self.projects.values():
            if project.user_id not in self.users:
                raise ValueError(f"Project {project.id} references an unknown user")
        for task in self.tasks.values():
            if task.project_id not in self.projects:
                raise ValueError(f"Task {task.id} references an unknown project")
            if task.assigned_to and task.assigned_to not in self.users:
                raise ValueError(f"Task {task.id} references an unknown assignee")

    def _save(self) -> None:
        """Persist current records and keep relationship indexes in sync."""
        for user in self.users.values():
            user.project_ids = [
                project.id
                for project in self.projects.values()
                if project.user_id == user.id
            ]
        for project in self.projects.values():
            project.task_ids = [
                task.id
                for task in self.tasks.values()
                if task.project_id == project.id
            ]
        self.storage.save(
            {
                "users": [item.to_dict() for item in self.users.values()],
                "projects": [item.to_dict() for item in self.projects.values()],
                "tasks": [item.to_dict() for item in self.tasks.values()],
            }
        )

    def _resolve(self, records: dict, identifier: str, label: str, attribute: str):
        """Find one record by ID or exact display value."""
        if identifier in records:
            return records[identifier]
        matches = [
            record for record in records.values() if getattr(record, attribute) == identifier
        ]
        if not matches:
            raise ManagerError(f"{label} not found: {identifier}")
        if len(matches) > 1:
            raise ManagerError(f"Multiple {label.lower()}s match '{identifier}'; use an ID")
        return matches[0]

    def get_user(self, identifier: str) -> User:
        """Retrieve a user by ID or exact name."""
        return self._resolve(self.users, identifier, "User", "name")

    def get_project(self, identifier: str) -> Project:
        """Retrieve a project by ID or exact title."""
        return self._resolve(self.projects, identifier, "Project", "title")

    def get_task(self, identifier: str) -> Task:
        """Retrieve a task by ID or exact title."""
        return self._resolve(self.tasks, identifier, "Task", "title")

    def add_user(self, name: str, email: str) -> User:
        """Create and persist a user."""
        user = User(id=f"{User.ID_PREFIX}_{uuid4().hex[:8]}", name=name, email=email)
        self.users[user.id] = user
        self._save()
        return user

    def list_users(self) -> list[User]:
        """Return users in insertion order."""
        return list(self.users.values())

    def update_user(self, identifier: str, name: str | None, email: str | None) -> User:
        """Update a user's supplied fields and persist the change."""
        user = self.get_user(identifier)
        if name is not None:
            user.name = name
        if email is not None:
            user.email = email
        self._save()
        return user

    def add_project(
        self, user_identifier: str, title: str, description: str, due_date: str | None
    ) -> Project:
        """Create a project owned by the selected user."""
        user = self.get_user(user_identifier)
        project = Project(
            id=f"{Project.ID_PREFIX}_{uuid4().hex[:8]}",
            user_id=user.id,
            title=title,
            description=description,
            due_date=due_date,
        )
        self.projects[project.id] = project
        self._save()
        return project

    def list_projects(self, user_identifier: str | None = None) -> list[Project]:
        """Return all projects, optionally filtered by their owner."""
        if user_identifier is None:
            return list(self.projects.values())
        user = self.get_user(user_identifier)
        return [project for project in self.projects.values() if project.user_id == user.id]

    def update_project(
        self,
        identifier: str,
        title: str | None = None,
        description: str | None = None,
        due_date: str | None = None,
    ) -> Project:
        """Update supplied project fields and persist the change."""
        project = self.get_project(identifier)
        if title is not None:
            project.title = title.strip()
            if not project.title:
                raise ValueError("Project title cannot be empty")
        if description is not None:
            project.description = description
        if due_date is not None:
            project.due_date = due_date
        self._save()
        return project

    def add_task(
        self, project_identifier: str, title: str, assignee_identifier: str | None = None
    ) -> Task:
        """Create a task in a project and optionally assign it to a user."""
        project = self.get_project(project_identifier)
        assignee = self.get_user(assignee_identifier) if assignee_identifier else None
        task = Task(
            id=f"{Task.ID_PREFIX}_{uuid4().hex[:8]}",
            project_id=project.id,
            title=title,
            assigned_to=assignee.id if assignee else None,
        )
        self.tasks[task.id] = task
        self._save()
        return task

    def list_tasks(self, project_identifier: str | None = None) -> list[Task]:
        """Return all tasks, optionally filtered by project."""
        if project_identifier is None:
            return list(self.tasks.values())
        project = self.get_project(project_identifier)
        return [task for task in self.tasks.values() if task.project_id == project.id]

    def update_task(
        self,
        identifier: str,
        title: str | None = None,
        status: str | None = None,
        assigned_to: str | None = None,
        clear_assignee: bool = False,
    ) -> Task:
        """Update task title, status, or assignee and persist the change."""
        task = self.get_task(identifier)
        if title is not None:
            cleaned_title = title.strip()
            if not cleaned_title:
                raise ValueError("Task title cannot be empty")
            task.title = cleaned_title
        if status is not None:
            if status not in Task.STATUSES:
                raise ValueError(f"Status must be one of: {', '.join(Task.STATUSES)}")
            task.status = status
        if clear_assignee:
            task.assigned_to = None
        elif assigned_to is not None:
            task.assigned_to = self.get_user(assigned_to).id
        self._save()
        return task