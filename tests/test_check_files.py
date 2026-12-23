from pathlib import Path

from scripts.check_files import check_file, check_markdown_source, check_python_source

from agents_md_analysis.config import PolicyConfig

STRICT_POLICY = PolicyConfig(
    max_file_lines=10,
    max_markdown_lines=6,
    max_markdown_paragraph_words=5,
    allow_python_comments=False,
    allow_module_docstrings=False,
)


def test_python_checker_rejects_comments_and_module_headers() -> None:
    """Verify comments and module docstrings fail policy checks."""
    comment_errors = check_python_source(
        path=Path("sample.py"),
        source="value = 1  # inline comment\n",
        policy=STRICT_POLICY,
    )
    header_errors = check_python_source(
        path=Path("sample.py"),
        source='"""File header."""\n\nvalue = 1\n',
        policy=STRICT_POLICY,
    )
    clean_errors = check_python_source(
        path=Path("sample.py"),
        source="def add(*, left: int, right: int) -> int:\n    return left + right\n",
        policy=STRICT_POLICY,
    )
    assert len(comment_errors) == 1
    assert len(header_errors) == 1
    assert clean_errors == []


def test_markdown_checker_rejects_long_files_and_paragraphs() -> None:
    """Verify Markdown line count and paragraph word limits are enforced."""
    long_paragraph = "one two three four five six\n"
    long_doc = "\n".join(f"- item {index}" for index in range(8)) + "\n"
    clean_doc = "---\nname: demo\n---\n# Title\n\nShort paragraph here.\n"
    fenced_doc = "One two three\n```sh\necho hi\n```\nFour five six\n"
    assert (
        len(
            check_markdown_source(path=Path("doc.md"), source=long_paragraph, policy=STRICT_POLICY),
        )
        == 1
    )
    assert (
        len(
            check_markdown_source(path=Path("doc.md"), source=long_doc, policy=STRICT_POLICY),
        )
        == 1
    )
    assert check_markdown_source(path=Path("doc.md"), source=clean_doc, policy=STRICT_POLICY) == []
    assert check_markdown_source(path=Path("doc.md"), source=fenced_doc, policy=STRICT_POLICY) == []


def test_check_file_enforces_max_file_lines(tmp_path: Path) -> None:
    """Verify generic text files exceeding max_file_lines are flagged."""
    target = tmp_path / "big.txt"
    target.write_text("\n".join(str(index) for index in range(12)) + "\n", encoding="utf-8")
    errors = check_file(path=target, policy=STRICT_POLICY)
    assert len(errors) == 1
