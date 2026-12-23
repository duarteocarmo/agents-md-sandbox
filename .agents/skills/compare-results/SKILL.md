---
description: Inspect and compare Terminal-Bench .eval runs across AGENTS.md conditions.
name: compare-results
---

# Compare results

1. Launch the Inspect log viewer for interactive trace inspection:

   ```bash
   make view
   ```

2. Print a quick score summary across `results/terminal-bench-2/`:

   ```bash
   make summary
   ```

3. Compare accuracy, timeouts, and token usage between `baseline` and `personal` for the
   same model and benchmark revision.
