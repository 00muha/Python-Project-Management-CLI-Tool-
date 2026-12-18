"""Tests for JSON persistence and relationship-aware manager operations."""

import json
import tempfile
import unittest
from pathlib import Path

from utils.manager import Manager, ManagerError
from utils.storage import StorageError


class ManagerTests(unittest.TestCase):
    """Verify persistence, relationships, and storage failure handling."""

    def setUp(self) -> None:
        """Create a temporary location for each test database."""
        self.temporary_directory = tempfile.TemporaryDirectory()
        self.data_file = Path(self.temporary_directory.name) / "nested" / "store.json"
        self.manager = Manager(str(self.data_file))

    def tearDown(self) -> None:
        """Remove the temporary database after each test."""
        self.temporary_directory.cleanup()

    def test_relationships_persist_and_reload(self) -> None:
        """Users own projects, projects contain tasks, and IDs survive reload."""
        user = self.manager.add_user("Alex", "alex@example.com")
        project = self.manager.add_project(user.id, "CLI Tool", "Tracker", None)
        task = self.manager.add_task(project.id, "Implement task", user.id)

        loaded = Manager(str(self.data_file))
        self.assertEqual(loaded.get_user(user.id).project_ids, [project.id])
        self.assertEqual(loaded.get_project(project.id).task_ids, [task.id])
        self.assertEqual(loaded.get_task(task.id).assigned_to, user.id)

    def test_updates_and_duplicate_titles(self) -> None:
        """Task updates persist and ambiguous names require an ID."""
        user = self.manager.add_user("Alex", "alex@example.com")
        first_project = self.manager.add_project(user.id, "One", "", None)
        second_project = self.manager.add_project(user.id, "Two", "", None)
        first_task = self.manager.add_task(first_project.id, "Review")
        self.manager.add_task(second_project.id, "Review")

        with self.assertRaises(ManagerError):
            self.manager.get_task("Review")
        updated = self.manager.update_task(first_task.id, status="done", title="Reviewed")
        self.assertEqual(updated.status, "done")
        self.assertEqual(Manager(str(self.data_file)).get_task(first_task.id).title, "Reviewed")

    def test_malformed_json_is_reported(self) -> None:
        """Malformed JSON files raise a domain-specific storage error."""
        self.data_file.parent.mkdir(parents=True, exist_ok=True)
        self.data_file.write_text("{broken", encoding="utf-8")
        with self.assertRaises(StorageError):
            Manager(str(self.data_file))

    def test_broken_relationship_is_rejected(self) -> None:
        """Records pointing at absent parent entities are not loaded."""
        self.data_file.parent.mkdir(parents=True, exist_ok=True)
        self.data_file.write_text(
            json.dumps(
                {
                    "users": [],
                    "projects": [
                        {"id": "prj_1", "user_id": "missing", "title": "Orphan"}
                    ],
                    "tasks": [],
                }
            ),
            encoding="utf-8",
        )
        with self.assertRaises(StorageError):
            Manager(str(self.data_file))


if __name__ == "__main__":
    unittest.main()