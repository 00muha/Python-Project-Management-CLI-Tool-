"""Tests for model validation and serialization."""

import unittest

from models import Project, Task, User
from models.person import Person


class ModelTests(unittest.TestCase):
    """Verify entity properties, constraints, and JSON conversions."""

    def test_user_inherits_person_and_round_trips(self) -> None:
        """Users retain validated person fields and project references."""
        user = User(id="usr_1", name=" Alex ", email="alex@example.com")
        self.assertIsInstance(user, Person)
        self.assertEqual(user.name, "Alex")
        self.assertEqual(User.from_dict(user.to_dict()), user)

    def test_user_property_rejects_empty_name_and_invalid_email(self) -> None:
        """User property setters prevent invalid names and email addresses."""
        user = User(id="usr_1", name="Alex", email="")
        with self.assertRaises(ValueError):
            user.name = "  "
        with self.assertRaises(ValueError):
            user.email = "not-an-email"

    def test_project_and_task_round_trip(self) -> None:
        """Projects and tasks preserve their relationship identifiers."""
        project = Project("prj_1", "usr_1", "CLI Tool", due_date="2026-12-31")
        task = Task("tsk_1", project.id, "Write tests", assigned_to="usr_1")
        self.assertEqual(Project.from_dict(project.to_dict()), project)
        self.assertEqual(Task.from_dict(task.to_dict()), task)

    def test_task_rejects_unknown_status(self) -> None:
        """Tasks accept only the documented workflow states."""
        with self.assertRaises(ValueError):
            Task("tsk_1", "prj_1", "Bad status", status="blocked")


if __name__ == "__main__":
    unittest.main()