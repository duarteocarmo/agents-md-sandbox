# Personal coding agent rules

- Prefer small, focused edits over broad rewrites.
- Read surrounding code and tests before proposing changes.
- Fail loudly on invalid input instead of adding silent fallbacks.
- Keep functions short with clear names and at most two levels of nesting.
- Prefer standard library modules before pulling in new packages.
- Write tests against real inputs and avoid mocks when practical.
- Check the repository `Makefile` or task runner before guessing commands.
- Keep responses brief, direct, and backed by observed command output.
- Verify behavior after editing and report exact test or check results.
- Ask before making destructive changes or reading secret files.
