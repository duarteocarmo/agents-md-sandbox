from pathlib import Path
from typing import Literal

import yaml
from pydantic import BaseModel, ConfigDict

REPO_ROOT = Path(__file__).resolve().parents[2]
DisplayMode = Literal["full", "conversation", "rich", "plain", "log", "none"]


class BenchmarkConfig(BaseModel):
    """Benchmark and runner settings loaded from configs/benchmark.yaml."""

    model_config = ConfigDict(frozen=True)

    benchmark_name: str
    terminal_bench_ref: str
    pi_version: str
    sandbox_env_name: str
    default_model: str
    default_condition: str
    max_samples: int
    model_attempt_timeout: int
    retry_on_error: int
    fail_on_error: bool
    display: DisplayMode
    results_dir: str


class ModelConfig(BaseModel):
    """OpenRouter model pinned to a single provider."""

    model_config = ConfigDict(frozen=True)

    name: str
    provider: str
    allow_fallbacks: bool = False
    max_context_size: int | None = None


class ConditionConfig(BaseModel):
    """Named AGENTS.md experiment condition."""

    model_config = ConfigDict(frozen=True)

    agents_md: str | None = None


class PolicyConfig(BaseModel):
    """Repository file, comment, header, and Markdown limits."""

    model_config = ConfigDict(frozen=True)

    max_file_lines: int
    max_markdown_lines: int
    max_markdown_paragraph_words: int
    allow_python_comments: bool
    allow_module_docstrings: bool


class AppConfig(BaseModel):
    """Top-level configuration assembled from configs/*.yaml."""

    model_config = ConfigDict(frozen=True)

    repo_root: Path
    benchmark: BenchmarkConfig
    models: dict[str, ModelConfig]
    conditions: dict[str, ConditionConfig]


def load_yaml_mapping(*, path: Path) -> dict[str, object]:
    """Load a YAML mapping from disk."""
    raw = yaml.safe_load(path.read_text(encoding="utf-8"))
    if not isinstance(raw, dict):
        message = f"{path} must contain a YAML mapping"
        raise TypeError(message)
    return {str(key): value for key, value in raw.items()}


def load_policy_config(*, repo_root: Path = REPO_ROOT) -> PolicyConfig:
    """Load repository policy limits from configs/policy.yaml."""
    raw = load_yaml_mapping(path=repo_root / "configs" / "policy.yaml")
    return PolicyConfig.model_validate(raw)


def load_app_config(*, repo_root: Path = REPO_ROOT) -> AppConfig:
    """Load benchmark, model, and condition configs from configs/."""
    configs_dir = repo_root / "configs"
    benchmark = BenchmarkConfig.model_validate(
        load_yaml_mapping(path=configs_dir / "benchmark.yaml"),
    )
    models = {
        key: ModelConfig.model_validate(value)
        for key, value in load_yaml_mapping(path=configs_dir / "models.yaml").items()
    }
    conditions = {
        key: ConditionConfig.model_validate(value)
        for key, value in load_yaml_mapping(path=configs_dir / "conditions.yaml").items()
    }
    return AppConfig(
        repo_root=repo_root,
        benchmark=benchmark,
        models=models,
        conditions=conditions,
    )


def resolve_condition(
    *,
    config: AppConfig,
    condition: str | None,
    agents_md: Path | None,
) -> tuple[str, Path | None]:
    """Resolve the condition label and optional AGENTS.md path."""
    if condition is not None and agents_md is not None:
        message = "Pass either --condition or --agents-md, not both"
        raise ValueError(message)
    if agents_md is not None:
        return agents_md.stem, agents_md
    name = condition or config.benchmark.default_condition
    entry = config.conditions[name]
    if entry.agents_md is None:
        return name, None
    return name, config.repo_root / entry.agents_md
