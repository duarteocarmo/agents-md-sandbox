from pathlib import Path

import pytest

from agents_md_analysis.config import (
    load_app_config,
    load_policy_config,
    resolve_condition,
)
from agents_md_analysis.run import build_parser


def test_app_config_references_valid_models_and_conditions() -> None:
    """Verify default model, default condition, and prompt files exist."""
    config = load_app_config()
    assert config.benchmark.default_model in config.models
    assert config.benchmark.default_condition in config.conditions
    for entry in config.conditions.values():
        if entry.agents_md is not None:
            assert (config.repo_root / entry.agents_md).is_file()


def test_resolve_condition_modes() -> None:
    """Verify baseline, named condition, and custom path resolution."""
    config = load_app_config()
    assert resolve_condition(config=config, condition=None, agents_md=None) == ("baseline", None)
    name, prompt_path = resolve_condition(config=config, condition="personal", agents_md=None)
    assert name == "personal"
    assert prompt_path == config.repo_root / "prompts" / "agents.md"
    custom = Path("prompts/custom.md")
    assert resolve_condition(config=config, condition=None, agents_md=custom) == (
        "custom",
        custom,
    )
    with pytest.raises(ValueError, match="not both"):
        resolve_condition(config=config, condition="baseline", agents_md=custom)


def test_cli_parser_defaults_from_config() -> None:
    """Verify CLI parser defaults come from configs/benchmark.yaml."""
    config = load_app_config()
    args = build_parser(config=config).parse_args([])
    assert args.model == config.benchmark.default_model
    assert args.max_samples == config.benchmark.max_samples


def test_policy_config_enforces_strict_defaults() -> None:
    """Verify configs/policy.yaml disables comments and header docstrings."""
    policy = load_policy_config()
    assert policy.max_file_lines > 0
    assert policy.max_markdown_lines > 0
    assert policy.max_markdown_paragraph_words > 0
    assert policy.allow_python_comments is False
    assert policy.allow_module_docstrings is False
