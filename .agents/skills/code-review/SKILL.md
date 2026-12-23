---
description: Review git diffs, commits, or pull requests for bugs, fail-fast error handling, clean code, and config discipline.
name: code-review
---

# Code review

Review the requested diff (`git diff`, staged changes, branch diff, or PR) as an
independent engineer. Flag only issues introduced by the change.

## What to flag

1. Bugs affecting benchmark correctness, Modal sandbox resources, timeouts, or scoring.
2. Hardcoded model, prompt, timeout, or policy settings that belong in `configs/*.yaml`.
3. Duplicated logic, one-off wrapper helpers, or abstractions without a concrete need.
4. Defensive fallbacks or silent error recovery that hide failures.
5. Changes that skip `make check` or `make test`, or introduce mocks in tests.
6. Any credential leakage, `.envrc` exposure, or unpinned dependency bypasses.

## Fail-fast error handling

1. Inspect every added or changed `try`/`except`: confirm why handling belongs there.
2. Prefer propagation over local recovery; rethrow with context instead of returning
   fallback values (`None`, `[]`, `False`) or logging and continuing.
3. YAML, JSON, and config parsing must fail loudly on invalid or missing fields.
4. Boundary entrypoints (`run.py`, `scripts/`) may exit nonzero, never pretend success.

## Review style

- State why each finding matters and the exact trigger scenario in at most one
  paragraph.
- Reference exact diff locations (`path:line`) with minimal line ranges.
- Keep inline code snippets under 3 lines; do not rewrite the whole PR.
- Ignore style nitpicks already enforced by `make check`.

## Priority levels

- `[P0]` Blocking defect or broken benchmark/security guarantee; fix immediately.
- `[P1]` High-impact bug or silent failure; fix before merge.
- `[P2]` Normal maintainability, config, or edge-case issue.
- `[P3]` Low-priority improvement.

## Output format

1. **Findings:** list every qualifying issue with `[P0]`–`[P3]`, `path:line`, brief
   explanation, and optional short suggestion. If none, state the diff looks good.
2. **Verdict:** `correct` (no blocking issues) or `needs attention`.
3. **Human reviewer callouts (non-blocking):** include only applicable items (or
   `- (none)`):
   - **Dependency or lockfile change:** `<files/packages>`
   - **Config or prompt default change:** `<files/keys>`
   - **Modal sandbox or cost/timeout change:** `<scope>`
   - **CLI or `Makefile` contract change:** `<targets/flags>`
   - **Credentials or environment handling change:** `<files/vars>`
