"""Integration-style tests for argparse commands and terminal output."""

import io
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from rich.console import Console

import main as cli


class CLITests(unittest.TestCase):
    """Exercise the complete add, list, update, and complete CLI workflow."""

    def test_commands_create_and_complete_task(self) -> None:
        """CLI commands persist linked records and report useful output."""
        with tempfile.TemporaryDirectory() as directory:
            data_file = Path(directory) / "management.json"
            output = io.StringIO()
            test_console = Console(file=output, force_terminal=False, width=120)
            with patch.object(cli, "console", test_console):
                self.assertEqual(
                    cli.main(["--data-file", str(data_file), "add-user", "--name", "Alex"]),
                    0,
                )
                self.assertEqual(
                    cli.main(
                        [
                            "--data-file",
                            str(data_file),
                            "add-project",
                            "--user",
                            "Alex",
                            "--title",
                            "CLI Tool",
                        ]
                    ),
                    0,
                )
                self.assertEqual(
                    cli.main(
                        [
                            "--data-file",
                            str(data_file),
                            "add-task",
                            "--project",
                            "CLI Tool",
                            "--title",
                            "Implement add-task",
                        ]
                    ),
                    0,
                )
                self.assertEqual(
                    cli.main(
                        [
                            "--data-file",
                            str(data_file),
                            "complete-task",
                            "--task",
                            "Implement add-task",
                        ]
                    ),
                    0,
                )
                cli.main(
                    ["--data-file", str(data_file), "list-tasks", "--project", "CLI Tool"]
                )

            self.assertIn("Completed task Implement add-task", output.getvalue())
            self.assertIn("done", output.getvalue())

    def test_invalid_date_returns_error_code(self) -> None:
        """Invalid ISO due dates are surfaced as a normal CLI error."""
        with tempfile.TemporaryDirectory() as directory:
            data_file = Path(directory) / "management.json"
            output = io.StringIO()
            test_console = Console(file=output, force_terminal=False, width=120)
            with patch.object(cli, "console", test_console), patch.object(
                cli, "error_console", test_console
            ):
                cli.main(["--data-file", str(data_file), "add-user", "--name", "Alex"])
                result = cli.main(
                    [
                        "--data-file",
                        str(data_file),
                        "add-project",
                        "--user",
                        "Alex",
                        "--title",
                        "CLI Tool",
                        "--due-date",
                        "not-a-date",
                    ]
                )
            self.assertEqual(result, 2)
            self.assertIn("Error:", output.getvalue())


if __name__ == "__main__":
    unittest.main()