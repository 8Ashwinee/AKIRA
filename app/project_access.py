"""Safe, read-only access to explicitly selected project folders."""

import os
from pathlib import Path


IGNORED_DIRECTORIES = {
    ".git",
    ".venv",
    "venv",
    "env",
    "__pycache__",
    "node_modules",
    ".idea",
    ".vscode",
    ".pytest_cache",
    ".mypy_cache",
    ".ruff_cache",
    "dist",
    "build",
    "coverage",
}

ALLOWED_EXTENSIONS = {
    ".py", ".js", ".jsx", ".ts", ".tsx",
    ".json", ".md", ".txt", ".toml",
    ".yaml", ".yml", ".html", ".css",
    ".scss", ".sql", ".sh", ".ps1",
    ".bat", ".c", ".h", ".cpp", ".hpp",
    ".java", ".go", ".rs", ".rb",
    ".php", ".xml", ".ini", ".cfg",
}

ALLOWED_FILENAMES = {
    "dockerfile",
    "makefile",
    "readme",
    "license",
    "requirements",
    ".gitignore",
    ".dockerignore",
    ".editorconfig",
}

MAX_FILES = 2000
MAX_FILE_SIZE = 512 * 1024


class ProjectAccessError(Exception):
    """Raised when safe project access cannot be completed."""


def _validate_project_root(project_path: str | Path) -> Path:
    """Resolve and validate the selected project directory."""

    try:
        root = Path(project_path).expanduser().resolve(strict=True)
    except (OSError, RuntimeError, TypeError, ValueError) as error:
        raise ProjectAccessError(
            "The selected project folder does not exist or is inaccessible."
        ) from error

    if not root.is_dir():
        raise ProjectAccessError(
            "The selected project path must be a directory."
        )

    return root


def _is_allowed_file(path: Path) -> bool:
    """Check whether a file is suitable for text-based inspection."""

    name = path.name.lower()

    if name.startswith(".env"):
        return False

    if any(
        sensitive_word in name
        for sensitive_word in ("credential", "secret", "password", "token")
    ):
        return False

    if path.suffix.lower() in ALLOWED_EXTENSIONS:
        return True

    return name in ALLOWED_FILENAMES


def scan_project(
    project_path: str | Path,
    max_files: int = MAX_FILES,
) -> list[dict[str, str | int]]:
    """List supported project files without opening or executing them."""

    if not isinstance(max_files, int) or isinstance(max_files, bool):
        raise ProjectAccessError("The file limit must be an integer.")

    if not 1 <= max_files <= MAX_FILES:
        raise ProjectAccessError(
            f"The file limit must be between 1 and {MAX_FILES}."
        )

    root = _validate_project_root(project_path)
    results = []

    for current_root, directories, filenames in os.walk(
        root,
        topdown=True,
        followlinks=False,
    ):
        current_path = Path(current_root)

        directories[:] = sorted(
            directory
            for directory in directories
            if directory not in IGNORED_DIRECTORIES
            and not directory.startswith(".")
            and not (current_path / directory).is_symlink()
        )

        for filename in sorted(filenames):
            file_path = current_path / filename

            if file_path.is_symlink() or not _is_allowed_file(file_path):
                continue

            try:
                size = file_path.stat().st_size
                relative_path = file_path.relative_to(root).as_posix()
            except (OSError, ValueError):
                continue

            if size > MAX_FILE_SIZE:
                continue

            results.append(
                {
                    "path": relative_path,
                    "size_bytes": size,
                    "extension": file_path.suffix.lower() or "none",
                }
            )

            if len(results) >= max_files:
                return results

    return results


def read_project_file(
    project_path: str | Path,
    relative_path: str,
) -> str:
    """Read one supported text file inside the selected project."""

    root = _validate_project_root(project_path)

    if not isinstance(relative_path, str) or not relative_path.strip():
        raise ProjectAccessError("A relative file path is required.")

    requested_path = Path(relative_path)

    if requested_path.is_absolute() or ".." in requested_path.parts:
        raise ProjectAccessError(
            "Only relative paths inside the project are allowed."
        )

    candidate = root / requested_path

    try:
        resolved = candidate.resolve(strict=True)
        resolved.relative_to(root)
    except (OSError, RuntimeError, ValueError) as error:
        raise ProjectAccessError(
            "The requested file is outside the project or does not exist."
        ) from error

    current = root

    for part in requested_path.parts:
        current = current / part

        if current.is_symlink():
            raise ProjectAccessError(
                "Symbolic links cannot be read."
            )

    if not resolved.is_file():
        raise ProjectAccessError("The requested path is not a file.")

    if not _is_allowed_file(resolved):
        raise ProjectAccessError(
            "This file type is not allowed for project inspection."
        )

    try:
        if resolved.stat().st_size > MAX_FILE_SIZE:
            raise ProjectAccessError(
                "The file is too large to inspect (512 KB maximum)."
            )

        content = resolved.read_bytes()

    except OSError as error:
        raise ProjectAccessError(
            "The requested file could not be read."
        ) from error

    if b"\x00" in content:
        raise ProjectAccessError("Binary files cannot be read.")

    try:
        return content.decode("utf-8-sig")
    except UnicodeDecodeError as error:
        raise ProjectAccessError(
            "The file is not valid UTF-8 text."
        ) from error
