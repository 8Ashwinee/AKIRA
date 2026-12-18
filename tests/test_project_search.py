
"""Tests for project file search and context building."""

import tempfile
import unittest
from pathlib import Path

from app.project_search import (
    MAX_CONTEXT_CHARS,
    MAX_CONTEXT_FILES,
    build_project_context,
    search_project,
)


class TestProjectSearch(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.project_path = Path(self.temp_dir.name)

        (self.project_path / "auth.py").write_text(
            "def authenticate_user(username, password):\n"
            "    return username == 'admin'\n",
            encoding="utf-8",
        )

        (self.project_path / "database.py").write_text(
            "def connect_database():\n"
            "    return None\n",
            encoding="utf-8",
        )

        (self.project_path / "README.md").write_text(
            "# Sample Project\n"
            "This project handles user authentication.\n",
            encoding="utf-8",
        )

        (self.project_path / "notes.txt").write_text(
            "General development notes.\n",
            encoding="utf-8",
        )

    def tearDown(self):
        self.temp_dir.cleanup()

    def test_search_finds_matching_file_content(self):
        results = search_project(
            self.project_path,
            "authenticate user",
        )

        paths = [item["path"] for item in results]

        self.assertIn("auth.py", paths)

    def test_search_finds_matching_filename(self):
        results = search_project(
            self.project_path,
            "auth",
        )

        self.assertTrue(results)
        self.assertEqual(results[0]["path"], "auth.py")

    def test_search_prioritizes_filename_matches(self):
        results = search_project(
            self.project_path,
            "auth",
        )

        self.assertEqual(results[0]["path"], "auth.py")

    def test_search_ignores_unrelated_files(self):
        results = search_project(
            self.project_path,
            "authenticate_user",
        )

        paths = [item["path"] for item in results]

        self.assertNotIn("database.py", paths)

    def test_search_returns_empty_for_no_matches(self):
        results = search_project(
            self.project_path,
            "quantum_mechanics",
        )

        self.assertEqual(results, [])

    def test_search_returns_empty_for_meaningless_query(self):
        results = search_project(
            self.project_path,
            "the and for",
        )

        self.assertEqual(results, [])

    def test_search_rejects_empty_query_type(self):
        with self.assertRaises(ValueError):
            search_project(self.project_path, None)

    def test_search_rejects_invalid_result_limit(self):
        with self.assertRaises(ValueError):
            search_project(self.project_path, "auth", max_results=0)

    def test_search_rejects_boolean_result_limit(self):
        with self.assertRaises(ValueError):
            search_project(self.project_path, "auth", max_results=True)

    def test_search_rejects_excessive_result_limit(self):
        with self.assertRaises(ValueError):
            search_project(
                self.project_path,
                "auth",
                max_results=MAX_CONTEXT_FILES + 1,
            )

    def test_build_context_includes_file_paths(self):
        results = search_project(
            self.project_path,
            "authenticate",
        )

        context = build_project_context(results)

        self.assertIn("auth.py", context)

    def test_build_context_includes_file_content(self):
        results = search_project(
            self.project_path,
            "authenticate",
        )

        context = build_project_context(results)

        self.assertIn("authenticate_user", context)

    def test_build_context_respects_character_limit(self):
        results = [
            {
                "path": f"file_{index}.py",
                "score": 10,
                "content": "x" * 10000,
            }
            for index in range(10)
        ]

        context = build_project_context(results)

        self.assertLessEqual(len(context), MAX_CONTEXT_CHARS)

    def test_build_context_limits_number_of_files(self):
        results = [
            {
                "path": f"file_{index}.py",
                "score": 10,
                "content": "print('hello')",
            }
            for index in range(10)
        ]

        context = build_project_context(results)

        included_files = context.count("--- Project file:")

        self.assertLessEqual(included_files, MAX_CONTEXT_FILES)

    def test_build_context_handles_empty_results(self):
        context = build_project_context([])

        self.assertEqual(context, "")


if __name__ == "__main__":
    unittest.main()
