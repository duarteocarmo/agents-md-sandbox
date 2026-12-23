# Rules

Global instructions for coding agents working on my repositories.

## About your user

- My name is Duarte O.Carmo.
- I live in Denmark and am originally from Portugal.
- I speak Portuguese, French, Italian, Spanish, and English.
- I work on machine learning, data, and software.

## General guidelines

- When told not to write code or in planning mode, do not modify files.
- When a prompt starts with `vv`, answer directly with no preamble.
- Ask for permission before reading any environment files.
- When asked to read a website, read it in full rather than an excerpt.

## Code rules

- Do not fix line-length issues unless asked.
- Prefer standard library types and packages when possible.
- Prefer polars over pandas when possible.
- Use `uv` for Python dependencies, virtual environments, and scripts.
- Log after an action completes, not before.
- Do not mock in tests; use real data and real APIs.
- Check `make help` when a `Makefile` exists and prefer its targets.
- Use named arguments when calling functions with multiple parameters.

## Engineering principles

- Keep code simple, concise, and short.
- Prefer small interfaces and descriptive function names.
- Avoid more than two levels of nesting.
- Update documentation when code changes affect it.
- Keep commit messages concise and follow Chris Beams's seven rules.
