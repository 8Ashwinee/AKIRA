
"""Find relevant source files in an explicitly selected project."""

import re
from pathlib import Path

from app.project_access import ProjectAccessError, scan_project, read_project_file


MAX_SEARCH_FILES = 200
MAX_SEARCH_FILE_SIZE = 32 * 1024
MAX_SEARCH_BYTES = 2 * 1024 * 1024

MAX_CONTEXT_FILES = 4
MAX_CONTEXT_CHARS = 12000

IGNORED_WORDS = {
    "about", "after", "again", "also", "and", "are", "can",
    "could", "does", "for", "from", "have", "into", "that",
    "the", "their", "then", "there", "this", "what", "when",
    "where", "which", "with", "would",
}


def _get_search_terms(query: str) -> list[str]:
    """Extract useful search terms from a question."""

    if not isinstance(query, str):
        raise ValueError("Search query must be a string.")

    terms = re.findall(r"[a-zA-Z_][a-zA-Z0-9_]{1,}", query.lower())

    return [
        term
        for term in dict.fromkeys(terms)
        if term not in IGNORED_WORDS
    ]


def search_project(
    project_path: str | Path,
    query: str,
    max_results: int = MAX_CONTEXT_FILES,
) -> list[dict[str, str | int]]:
    """Find relevant files using bounded path and content searches."""

    if not isinstance(max_results, int) or isinstance(max_results, bool):
        raise ValueError("Result limit must be an integer.")

    if not 1 <= max_results <= MAX_CONTEXT_FILES:
        raise ValueError(
            f"Result limit must be between 1 and {MAX_CONTEXT_FILES}."
        )

    terms = _get_search_terms(query)

    if not terms:
        return []

    project_files = scan_project(project_path)
    candidates = []

    for item in project_files:
        path = item["path"].lower()
        path_score = sum(path.count(term) for term in terms)
        candidates.append((path_score, item))

    candidates.sort(
        key=lambda candidate: (
            -candidate[0],
            candidate[1]["path"],
        )
    )

    results = []
    total_bytes_read = 0

    for path_score, item in candidates[:MAX_SEARCH_FILES]:
        file_path = Path(project_path) / item["path"]

        try:
            file_size = file_path.stat().st_size
        except OSError:
            continue

        if file_size > MAX_SEARCH_FILE_SIZE:
            continue

        if total_bytes_read + file_size > MAX_SEARCH_BYTES:
            continue

        try:
            content = read_project_file(project_path, item["path"])
        except ProjectAccessError:
            continue

        total_bytes_read += file_size

        lowered_content = content.lower()
        content_score = sum(
            lowered_content.count(term)
            for term in terms
        )

        score = path_score * 3 + content_score

        if score == 0:
            continue

        results.append(
            {
                "path": item["path"],
                "score": score,
                "content": content,
            }
        )

    results.sort(
        key=lambda result: (
            -result["score"],
            result["path"],
        )
    )

    return results[:max_results]


def build_project_context(
    results: list[dict[str, str | int]],
) -> str:
    """Build a size-limited context block from search results."""

    if not results:
        return ""

    sections = []
    remaining_chars = MAX_CONTEXT_CHARS
    truncation_marker = "\n[File content truncated.]"

    for result in results[:MAX_CONTEXT_FILES]:
        path = str(result["path"])
        content = str(result["content"])

        separator = "\n" if sections else ""
        section_header = f"--- Project file: {path} ---\n"

        available_chars = (
            remaining_chars
            - len(separator)
            - len(section_header)
        )

        if available_chars <= 0:
            break

        if len(content) > available_chars:
            if available_chars >= len(truncation_marker):
                content = (
                    content[:available_chars - len(truncation_marker)]
                    + truncation_marker
                )
            else:
                content = content[:available_chars]

        section = separator + section_header + content
        sections.append(section)
        remaining_chars -= len(section)

        if remaining_chars <= 0:
            break

    return "".join(sections)
