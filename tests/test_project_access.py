import tempfile
import unittest
from pathlib import Path

from app.project_access import (
    MAX_FILE_SIZE,
    ProjectAccessError,
    read_project_file,
    scan_project,
)


class TestProjectAccess(unittest.TestCase):

    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.project_path = Path(self.temp_dir.name)

    def tearDown(self):
        self.temp_dir.cleanup()

    def create_file(self, relative_path, content="sample content"):
        file_path = self.project_path / relative_path
        file_path.parent.mkdir(parents=True, exist_ok=True)
        file_path.write_text(content, encoding="utf-8")
        return file_path

    def test_scan_finds_supported_files(self):
        self.create_file("main.py", "print('hello')")
        self.create_file("README.md", "# Project")
        self.create_file("image.png", "not a source file")

        files = scan_project(self.project_path)
        paths = [item["path"] for item in files]

        self.assertIn("main.py", paths)
        self.assertIn("README.md", paths)
        self.assertNotIn("image.png", paths)

    def test_scan_ignores_unnecessary_directories(self):
        self.create_file("main.py")
        self.create_file(".git/config.py")
        self.create_file(".venv/lib.py")
        self.create_file("node_modules/package.js")
        self.create_file("__pycache__/module.py")

        files = scan_project(self.project_path)
        paths = [item["path"] for item in files]

        self.assertEqual(paths, ["main.py"])

    def test_scan_ignores_sensitive_files(self):
        self.create_file(".env", "SECRET=value")
        self.create_file(".env.local", "SECRET=value")
        self.create_file("credentials.txt", "private data")
        self.create_file("passwords.md", "private data")
        self.create_file("main.py", "print('safe')")

        files = scan_project(self.project_path)
        paths = [item["path"] for item in files]

        self.assertEqual(paths, ["main.py"])

    def test_scan_respects_file_limit(self):
        for number in range(5):
            self.create_file(f"file_{number}.py")

        files = scan_project(self.project_path, max_files=2)

        self.assertEqual(len(files), 2)

    def test_scan_rejects_invalid_file_limit(self):
        with self.assertRaises(ProjectAccessError):
            scan_project(self.project_path, max_files=0)

        with self.assertRaises(ProjectAccessError):
            scan_project(self.project_path, max_files=MAX_FILE_SIZE)

    def test_scan_rejects_boolean_file_limit(self):
        with self.assertRaises(ProjectAccessError):
            scan_project(self.project_path, max_files=True)

    def test_scan_skips_oversized_files(self):
        self.create_file("large.py", "x" * (MAX_FILE_SIZE + 1))

        files = scan_project(self.project_path)

        self.assertEqual(files, [])

    def test_read_project_file(self):
        self.create_file("src/main.py", "print('AKIRA')")

        content = read_project_file(
            self.project_path,
            "src/main.py",
        )

        self.assertEqual(content, "print('AKIRA')")

    def test_read_project_file_with_utf8_bom(self):
        file_path = self.project_path / "main.py"
        file_path.write_bytes(b"\xef\xbb\xbfprint('hello')")

        content = read_project_file(self.project_path, "main.py")

        self.assertEqual(content, "print('hello')")

    def test_read_rejects_parent_directory_traversal(self):
        outside_file = self.project_path.parent / "outside.py"
        outside_file.write_text("private", encoding="utf-8")

        with self.assertRaises(ProjectAccessError):
            read_project_file(self.project_path, "../outside.py")

    def test_read_rejects_absolute_paths(self):
        self.create_file("main.py")

        with self.assertRaises(ProjectAccessError):
            read_project_file(
                self.project_path,
                str(self.project_path / "main.py"),
            )

    def test_read_rejects_missing_files(self):
        with self.assertRaises(ProjectAccessError):
            read_project_file(self.project_path, "missing.py")

    def test_read_rejects_unsupported_file_types(self):
        self.create_file("image.png", "not an image")

        with self.assertRaises(ProjectAccessError):
            read_project_file(self.project_path, "image.png")

    def test_read_rejects_sensitive_files(self):
        self.create_file(".env", "SECRET=value")

        with self.assertRaises(ProjectAccessError):
            read_project_file(self.project_path, ".env")

    def test_read_rejects_oversized_files(self):
        self.create_file(
            "large.py",
            "x" * (MAX_FILE_SIZE + 1),
        )

        with self.assertRaises(ProjectAccessError):
            read_project_file(self.project_path, "large.py")

    def test_read_rejects_binary_files(self):
        file_path = self.project_path / "binary.py"
        file_path.write_bytes(b"print('hello')\x00binary")

        with self.assertRaises(ProjectAccessError):
            read_project_file(self.project_path, "binary.py")

    def test_read_rejects_invalid_utf8(self):
        file_path = self.project_path / "invalid.py"
        file_path.write_bytes(b"\xff\xfe\xfa")

        with self.assertRaises(ProjectAccessError):
            read_project_file(self.project_path, "invalid.py")

    def test_rejects_nonexistent_project_folder(self):
        missing_path = self.project_path / "missing"

        with self.assertRaises(ProjectAccessError):
            scan_project(missing_path)


if __name__ == "__main__":
    unittest.main()
