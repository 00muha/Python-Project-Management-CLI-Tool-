# Project Management CLI

A local command-line tool for managing users, their projects, and project tasks. Records are stored in JSON and rendered as terminal tables with Rich.

## Setup

Use Python 3.9 or later. From the project root, install the runtime dependency:

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

## Commands

Run commands from the project root with `python main.py`. The default database is `data/management.json`; use the global `--data-file` option before the subcommand to select another JSON file.

```bash
python main.py add-user --name "Alex" --email alex@example.com
python main.py list-users
python main.py update-user --user Alex --email alex.work@example.com

python main.py add-project --user Alex --title "CLI Tool" --description "Project tracker" --due-date 2026-12-31
python main.py list-projects --user Alex
python main.py update-project --project "CLI Tool" --description "Local project tracker"

python main.py add-task --project "CLI Tool" --title "Implement add-task" --assigned-to Alex
python main.py list-tasks --project "CLI Tool"
python main.py update-task --task "Implement add-task" --status in-progress
python main.py complete-task --task "Implement add-task"
```

Names and titles can be used to select records when they are unique. Use the printed ID when duplicate names or titles exist. Task statuses are `todo`, `in-progress`, and `done`. Use `--clear-assignee` with `update-task` to unassign a task.

Email is optional when adding a user, so `python main.py add-user --name "Alex"` is also valid.

## Features

- One user can own multiple projects, and each project can contain multiple tasks.
- Tasks can be assigned to any existing user.
- Add, list, filter, and update users, projects, and tasks; complete tasks directly.
- JSON writes use a temporary file followed by an atomic replacement.
- Missing files are initialized automatically; malformed JSON or broken entity references produce a clear error.
- `unittest` covers model validation, JSON persistence, relationships, and CLI commands.

## Tests

```bash
python -m unittest discover -s tests -v
```

## Known limitations

- This is a local, single-user data store without authentication, concurrent-writer locking, or deletion commands.
- Due dates use ISO `YYYY-MM-DD` strings. Email validation checks for a basic `@` separator, not full RFC compliance.
- The included data file starts empty. Back up `data/management.json` before making manual edits.