"""Command-line entry point for the project management tool."""

from __future__ import annotations

import argparse
from datetime import date

from rich.console import Console
from rich.table import Table

from utils.manager import Manager, ManagerError
from utils.storage import StorageError


console = Console()
error_console = Console(stderr=True)


def build_parser() -> argparse.ArgumentParser:
    """Build the argument parser for all supported commands."""
    parser = argparse.ArgumentParser(description="Manage users, projects, and tasks.")
    parser.add_argument(
        "--data-file", default="data/management.json", help="JSON storage path"
    )
    commands = parser.add_subparsers(dest="command", required=True)

    add_user = commands.add_parser("add-user", help="Add a user")
    add_user.add_argument("--name", required=True)
    add_user.add_argument("--email", default="")

    list_users = commands.add_parser("list-users", help="List users")
    list_users.add_argument("--user", help="Show one user by ID or exact name")

    update_user = commands.add_parser("update-user", help="Update a user")
    update_user.add_argument("--user", required=True, help="User ID or exact name")
    update_user.add_argument("--name")
    update_user.add_argument("--email")

    add_project = commands.add_parser("add-project", help="Add a project to a user")
    add_project.add_argument("--user", required=True, help="User ID or exact name")
    add_project.add_argument("--title", required=True)
    add_project.add_argument("--description", default="")
    add_project.add_argument("--due-date", help="Due date in YYYY-MM-DD format")

    list_projects = commands.add_parser("list-projects", help="List projects")
    list_projects.add_argument("--user", help="Filter by user ID or exact name")

    update_project = commands.add_parser("update-project", help="Update a project")
    update_project.add_argument("--project", required=True, help="Project ID or title")
    update_project.add_argument("--title")
    update_project.add_argument("--description")
    update_project.add_argument("--due-date", help="Due date in YYYY-MM-DD format")

    add_task = commands.add_parser("add-task", help="Add a task to a project")
    add_task.add_argument("--project", required=True, help="Project ID or exact title")
    add_task.add_argument("--title", required=True)
    add_task.add_argument("--assigned-to", help="Assignee's user ID or exact name")

    list_tasks = commands.add_parser("list-tasks", help="List tasks")
    list_tasks.add_argument("--project", help="Filter by project ID or exact title")

    update_task = commands.add_parser("update-task", help="Update a task")
    update_task.add_argument("--task", required=True, help="Task ID or exact title")
    update_task.add_argument("--title")
    update_task.add_argument("--status", choices=("todo", "in-progress", "done"))
    update_task.add_argument("--assigned-to", help="Assignee's user ID or exact name")
    update_task.add_argument(
        "--clear-assignee", action="store_true", help="Remove the current assignee"
    )

    complete_task = commands.add_parser("complete-task", help="Mark a task done")
    complete_task.add_argument("--task", required=True, help="Task ID or exact title")
    return parser


def _show_records(title: str, columns: tuple[str, ...], rows: list[tuple[str, ...]]) -> None:
    """Render records as a readable terminal table."""
    table = Table(title=title)
    for column in columns:
        table.add_column(column)
    for row in rows:
        table.add_row(*row)
    console.print(table)


def run(args: argparse.Namespace, manager: Manager) -> None:
    """Run one parsed CLI command against the supplied manager."""
    if args.command == "add-user":
        user = manager.add_user(args.name, args.email)
        console.print(f"Added user {user.name} ({user.id})")
    elif args.command == "list-users":
        users = [manager.get_user(args.user)] if args.user else manager.list_users()
        _show_records(
            "Users",
            ("ID", "Name", "Email", "Projects"),
            [(user.id, user.name, user.email, str(len(user.project_ids))) for user in users],
        )
    elif args.command == "update-user":
        user = manager.update_user(args.user, name=args.name, email=args.email)
        console.print(f"Updated user {user.name} ({user.id})")
    elif args.command == "add-project":
        if args.due_date:
            date.fromisoformat(args.due_date)
        project = manager.add_project(
            args.user, args.title, args.description, args.due_date
        )
        console.print(f"Added project {project.title} ({project.id})")
    elif args.command == "list-projects":
        projects = manager.list_projects(args.user)
        _show_records(
            "Projects",
            ("ID", "Title", "Owner", "Due date", "Tasks"),
            [
                (
                    project.id,
                    project.title,
                    manager.get_user(project.user_id).name,
                    project.due_date or "-",
                    str(len(project.task_ids)),
                )
                for project in projects
            ],
        )
    elif args.command == "update-project":
        if args.due_date:
            date.fromisoformat(args.due_date)
        project = manager.update_project(
            args.project,
            title=args.title,
            description=args.description,
            due_date=args.due_date,
        )
        console.print(f"Updated project {project.title} ({project.id})")
    elif args.command == "add-task":
        task = manager.add_task(args.project, args.title, args.assigned_to)
        console.print(f"Added task {task.title} ({task.id})")
    elif args.command == "list-tasks":
        tasks = manager.list_tasks(args.project)
        _show_records(
            "Tasks",
            ("ID", "Title", "Project", "Status", "Assigned to"),
            [
                (
                    task.id,
                    task.title,
                    manager.get_project(task.project_id).title,
                    task.status,
                    manager.get_user(task.assigned_to).name if task.assigned_to else "-",
                )
                for task in tasks
            ],
        )
    elif args.command == "update-task":
        if args.clear_assignee and args.assigned_to:
            raise ManagerError("Choose either --assigned-to or --clear-assignee")
        assignee = None if args.clear_assignee else args.assigned_to
        task = manager.update_task(
            args.task,
            title=args.title,
            status=args.status,
            assigned_to=assignee,
            clear_assignee=args.clear_assignee,
        )
        console.print(f"Updated task {task.title} ({task.id})")
    elif args.command == "complete-task":
        task = manager.update_task(args.task, status="done")
        console.print(f"Completed task {task.title} ({task.id})")


def main(argv: list[str] | None = None) -> int:
    """Parse arguments, execute the command, and report user-facing errors."""
    parser = build_parser()
    args = parser.parse_args(argv)
    try:
        run(args, Manager(args.data_file))
    except (ManagerError, StorageError, ValueError) as error:
        error_console.print(f"[red]Error:[/red] {error}")
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())