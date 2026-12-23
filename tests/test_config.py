import pytest

from agents_md_analysis.config import (
    list_prompt_names,
    load_app_config,
    load_policy_config,
    resolve_agents_md,
)
from agents_md_analysis.run import build_parser


def test_app_config_references_valid_models_and_prompts() -> None:
    """Verify default model and built-in prompt files exist."""
    config = load_app_config()
    assert config.benchmark.default_model in config.models
    prompt_names = list_prompt_names(config=config)
    assert "personal" in prompt_names
    assert "sanglard" in prompt_names


def test_resolve_agents_md_modes() -> None:
    """Verify empty, named prompt, and unknown prompt resolution."""
    config = load_app_config()
    assert resolve_agents_md(config=config, name=None) == ("no-agents-md", None)
    assert resolve_agents_md(config=config, name="") == ("no-agents-md", None)
    label, prompt_path = resolve_agents_md(config=config, name="personal")
    assert label == "personal"
    assert prompt_path == config.repo_root / "prompts" / "personal.md"
    label, prompt_path = resolve_agents_md(config=config, name="sanglard")
    assert label == "sanglard"
    assert prompt_path == config.repo_root / "prompts" / "sanglard.md"
    with pytest.raises(ValueError, match="Unknown prompt"):
        resolve_agents_md(config=config, name="missing")


def test_cli_parser_defaults_from_config() -> None:
    """Verify CLI parser defaults come from configs/benchmark.yaml."""
    config = load_app_config()
    args = build_parser(config=config).parse_args([])
    assert args.model == config.benchmark.default_model
    assert args.agents_md is None
    assert args.max_samples == config.benchmark.max_samples
    parsed = build_parser(config=config).parse_args(["--agents-md", "sanglard"])
    assert parsed.agents_md == "sanglard"


def test_policy_config_enforces_strict_defaults() -> None:
    """Verify configs/policy.yaml disables comments and header docstrings."""
    policy = load_policy_config()
    assert policy.max_file_lines > 0
    assert policy.max_markdown_lines > 0
    assert policy.max_markdown_paragraph_words > 0
    assert policy.allow_python_comments is False
    assert policy.allow_module_docstrings is False
