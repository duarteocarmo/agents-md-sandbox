# Project instructions

- Run `make help` first and use `Makefile` targets for every operation.
- Run `make format`, `make check`, and `make test` after changes.
- Keep models, benchmark settings, and limits in `configs/*.yaml`, and `AGENTS.md`
  variants in `prompts/`.
- Do not add Python comments or module-level file header docstrings.
- Keep all source files under the line limit in `configs/policy.yaml`.
- Keep Markdown files short and free of long paragraphs; `rumdl` lints them.
- Put repeated operational workflows in `.agents/skills/<name>/SKILL.md`.
- Do not mock in tests; test against real config files and real policy checks.
- Do not commit `.envrc` or `.env`, and ask before reading environment files.
