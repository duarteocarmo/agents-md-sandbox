import ast
import io
import os
import sys
import tokenize
from pathlib import Path

from agents_md_analysis.config import PolicyConfig, load_policy_config


def check_python_source(*, path: Path, source: str, policy: PolicyConfig) -> list[str]:
    """Check Python source for disallowed comments and module header docstrings."""
    errors: list[str] = []
    if not policy.allow_python_comments:
        tokens = tokenize.generate_tokens(io.StringIO(source).readline)
        errors.extend(
            f"{path}:{token.start[0]}: Python comment not allowed"
            for token in tokens
            if token.type == tokenize.COMMENT
        )
    if not policy.allow_module_docstrings:
        tree = ast.parse(source, filename=str(path))
        if ast.get_docstring(tree) is not None:
            errors.append(f"{path}:1: module header docstring not allowed")
    return errors


def strip_frontmatter(*, lines: list[str]) -> tuple[list[str], int]:
    """Drop leading YAML frontmatter and return remaining lines with 1-based start line."""
    if not lines or lines[0].strip() != "---":
        return lines, 1
    for index, line in enumerate(lines[1:], start=1):
        if line.strip() == "---":
            return lines[index + 1 :], index + 2
    return lines, 1


def is_prose_line(*, stripped: str) -> bool:
    """Return whether a stripped Markdown line belongs to a prose paragraph."""
    prefixes = ("#", "-", "*", "|", ">", "```", "~~~")
    if not stripped or stripped.startswith(prefixes):
        return False
    first_token = stripped.split(maxsplit=1)[0]
    return not (first_token.endswith(".") and first_token[:-1].isdigit())


def iter_markdown_paragraphs(*, source: str) -> list[tuple[int, int]]:
    """Return (start_line, word_count) pairs for Markdown prose paragraphs."""
    lines, start_offset = strip_frontmatter(lines=source.splitlines())
    paragraphs: list[tuple[int, int]] = []
    in_fence = False
    start_line = 0
    words = 0
    for index, line in enumerate(lines, start=start_offset):
        stripped = line.strip()
        if stripped.startswith(("```", "~~~")):
            if words:
                paragraphs.append((start_line, words))
                words = 0
            in_fence = not in_fence
            continue
        if in_fence or not is_prose_line(stripped=stripped):
            if words:
                paragraphs.append((start_line, words))
                words = 0
            continue
        if not words:
            start_line = index
        words += len(stripped.split())
    if words:
        paragraphs.append((start_line, words))
    return paragraphs


def check_markdown_source(*, path: Path, source: str, policy: PolicyConfig) -> list[str]:
    """Check Markdown line count and paragraph word limits."""
    errors: list[str] = []
    line_count = len(source.splitlines())
    if line_count > policy.max_markdown_lines:
        errors.append(f"{path}: {line_count} lines exceeds max {policy.max_markdown_lines}")
    for start_line, word_count in iter_markdown_paragraphs(source=source):
        if word_count > policy.max_markdown_paragraph_words:
            errors.append(
                f"{path}:{start_line}: paragraph has {word_count} words "
                f"(max {policy.max_markdown_paragraph_words})",
            )
    return errors


def check_file(*, path: Path, policy: PolicyConfig) -> list[str]:
    """Validate a single repository file against configured policies."""
    if path.name == "uv.lock" or path.is_symlink() or not path.is_file():
        return []
    data = path.read_bytes()
    if b"\0" in data:
        return []
    errors: list[str] = []
    line_count = len(data.splitlines())
    if line_count > policy.max_file_lines:
        errors.append(f"{path}: {line_count} lines exceeds max {policy.max_file_lines}")
    if path.suffix == ".py":
        errors.extend(check_python_source(path=path, source=data.decode(), policy=policy))
    if path.suffix == ".md" and Path("prompts") not in path.parents:
        errors.extend(check_markdown_source(path=path, source=data.decode(), policy=policy))
    return errors


def main() -> int:
    """Check all null-delimited file paths from stdin against configs/policy.yaml."""
    policy = load_policy_config()
    errors: list[str] = []
    for raw_name in sys.stdin.buffer.read().split(b"\0"):
        if not raw_name:
            continue
        path = Path(os.fsdecode(raw_name))
        errors.extend(check_file(path=path, policy=policy))
    if errors:
        sys.stderr.write("\n".join(errors) + "\n")
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
