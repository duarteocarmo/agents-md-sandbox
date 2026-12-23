---
description: Run Terminal-Bench 2.0 evaluations with Pi on Modal and clean up sandboxes.
name: run-eval
---

# Run eval

1. Confirm `.envrc` exists with OpenRouter and Modal credentials before launching.

2. Check available models and conditions in `configs/models.yaml` and
   `configs/conditions.yaml`.

3. Run a small smoke check first:

   ```bash
   make run MODEL=glm-5.3-flash CONDITION=baseline LIMIT=2
   ```

4. Launch the full comparison pair:

   ```bash
   make run MODEL=glm-5.3-flash CONDITION=baseline
   make run MODEL=glm-5.3-flash CONDITION=personal
   ```

5. If a run aborts mid-flight, terminate leftover sandboxes:

   ```bash
   make modal-cleanup
   ```
