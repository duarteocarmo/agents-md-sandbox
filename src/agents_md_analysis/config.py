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
    prompts_dir: str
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
    """Load benchmark and model configs from configs/."""
    configs_dir = repo_root / "configs"
    benchmark = BenchmarkConfig.model_validate(
        load_yaml_mapping(path=configs_dir / "benchmark.yaml"),
    )
    models = {
        key: ModelConfig.model_validate(value)
        for key, value in load_yaml_mapping(path=configs_dir / "models.yaml").items()
    }
    return AppConfig(
        repo_root=repo_root,
        benchmark=benchmark,
        models=models,
    )


def list_prompt_names(*, config: AppConfig) -> list[str]:
    """Return sorted prompt names discovered in prompts/*.md."""
    prompts_dir = config.repo_root / config.benchmark.prompts_dir
    if not prompts_dir.is_dir():
        return []
    return sorted(path.stem for path in prompts_dir.glob("*.md"))


def resolve_agents_md(*, config: AppConfig, name: str | None) -> tuple[str, Path | None]:
    """Resolve an optional prompt name from prompts/ to (label, path)."""
    if name is None or name == "":
        return "no-agents-md", None
    prompt_path = config.repo_root / config.benchmark.prompts_dir / f"{name}.md"
    if not prompt_path.is_file():
        available = ", ".join(list_prompt_names(config=config))
        message = f"Unknown prompt '{name}'; expected one of: {available}"
        raise ValueError(message)
    return name, prompt_path
