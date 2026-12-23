import argparse
import hashlib
from pathlib import Path

from inspect_ai import eval as inspect_eval
from inspect_ai.model import GenerateConfig, get_model

from agents_md_analysis.config import AppConfig, load_app_config, resolve_condition
from agents_md_analysis.tasks import terminal_bench


def build_parser(*, config: AppConfig) -> argparse.ArgumentParser:
    """Create the CLI argument parser from loaded config choices."""
    parser = argparse.ArgumentParser(description="Run Terminal-Bench 2.0 with Pi.")
    parser.add_argument(
        "--model",
        choices=sorted(config.models),
        default=config.benchmark.default_model,
    )
    parser.add_argument(
        "--condition",
        choices=sorted(config.conditions),
        default=None,
    )
    parser.add_argument("--agents-md", type=Path, default=None)
    parser.add_argument("--task-names", nargs="+", default=None)
    parser.add_argument("--limit", type=int, default=None)
    parser.add_argument(
        "--max-samples",
        type=int,
        default=config.benchmark.max_samples,
    )
    parser.add_argument("--timeout", type=float, default=None)
    return parser


def main() -> None:
    """Run Terminal-Bench 2.0 with Pi using YAML configuration."""
    config = load_app_config()
    args = build_parser(config=config).parse_args()
    model_config = config.models[args.model]
    condition, agents_md_path = resolve_condition(
        config=config,
        condition=args.condition,
        agents_md=args.agents_md,
    )
    agents_md = agents_md_path.read_text(encoding="utf-8") if agents_md_path else None
    agents_md_sha256 = (
        hashlib.sha256(agents_md.encode()).hexdigest() if agents_md is not None else None
    )
    log_dir = config.repo_root / config.benchmark.results_dir / config.benchmark.benchmark_name
    logs = inspect_eval(
        tasks=terminal_bench(
            benchmark=config.benchmark,
            task_names=args.task_names,
            max_context_size=model_config.max_context_size,
            timeout=args.timeout,
            agents_md=agents_md,
        ),
        model=get_model(
            model_config.name,
            config=GenerateConfig(attempt_timeout=config.benchmark.model_attempt_timeout),
            provider={
                "order": [model_config.provider],
                "allow_fallbacks": model_config.allow_fallbacks,
            },
        ),
        log_dir=str(log_dir / args.model / condition),
        max_samples=args.max_samples,
        max_connections=args.max_samples,
        limit=args.limit,
        sample_shuffle=args.limit is not None or None,
        retry_on_error=config.benchmark.retry_on_error,
        fail_on_error=config.benchmark.fail_on_error,
        tags=[condition],
        metadata={
            "agents_md_path": str(agents_md_path) if agents_md_path else None,
            "agents_md_sha256": agents_md_sha256,
        },
        display=config.benchmark.display,
    )
    if any(log.status != "success" for log in logs):
        raise SystemExit(1)


if __name__ == "__main__":
    main()
