import sys
from pathlib import Path

from inspect_ai.log import read_eval_log

from agents_md_analysis.config import load_app_config


def format_log_row(*, path: Path, root: Path) -> str:
    """Format a single .eval log header into a tab-separated summary line."""
    header = read_eval_log(str(path), header_only=True)
    score = "n/a"
    if header.results is not None and header.results.scores:
        accuracy = header.results.scores[0].metrics.get("accuracy")
        if accuracy is not None:
            score = f"{accuracy.value:.3f}"
    return f"{path.relative_to(root)}\t{header.status}\t{score}"


def main() -> int:
    """Print status and accuracy for all .eval files under results/."""
    config = load_app_config()
    root = config.repo_root / config.benchmark.results_dir / config.benchmark.benchmark_name
    paths = sorted(root.rglob("*.eval")) if root.exists() else []
    if not paths:
        sys.stdout.write(f"No .eval files found in {root}\n")
        return 0
    rows = [format_log_row(path=path, root=root) for path in paths]
    sys.stdout.write("\n".join(rows) + "\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
