"""JSON persistence for the project management entities."""

from __future__ import annotations

import json
import os
import tempfile
from pathlib import Path


EMPTY_DATABASE = {"users": [], "projects": [], "tasks": []}


class StorageError(Exception):
    """Raised when persistent data cannot be read or written safely."""


class JSONStorage:
    """Load and save the complete application database in one JSON file."""

    def __init__(self, path: str | Path) -> None:
        """Set the location of the JSON database."""
        self.path = Path(path)

    def load(self) -> dict:
        """Load data, initialize missing files, and reject malformed schemas."""
        if not self.path.exists():
            return {key: [] for key in EMPTY_DATABASE}
        try:
            with self.path.open("r", encoding="utf-8") as file:
                data = json.load(file)
        except (json.JSONDecodeError, UnicodeDecodeError) as error:
            raise StorageError(f"Invalid JSON in {self.path}: {error}") from error
        except OSError as error:
            raise StorageError(f"Cannot read {self.path}: {error}") from error
        if not isinstance(data, dict) or any(
            not isinstance(data.get(key, []), list) for key in EMPTY_DATABASE
        ):
            raise StorageError("Data file must contain users, projects, and tasks lists")
        return {key: data.get(key, []) for key in EMPTY_DATABASE}

    def save(self, data: dict) -> None:
        """Atomically replace the JSON file to avoid partial writes."""
        self.path.parent.mkdir(parents=True, exist_ok=True)
        temporary_path = None
        try:
            with tempfile.NamedTemporaryFile(
                "w", encoding="utf-8", dir=self.path.parent, delete=False
            ) as file:
                temporary_path = Path(file.name)
                json.dump(data, file, indent=2)
                file.write("\n")
            os.replace(temporary_path, self.path)
        except OSError as error:
            if temporary_path and temporary_path.exists():
                temporary_path.unlink()
            raise StorageError(f"Cannot write {self.path}: {error}") from error