# agents-md-analysis

Benchmark whether an `AGENTS.md` changes coding agent performance on Terminal-Bench
2.0 with Pi on Modal sandboxes.

## Quickstart

Set `OPENROUTER_API_KEY`, `MODAL_TOKEN_ID`, and `MODAL_TOKEN_SECRET` in `.envrc`, then
run:

```bash
make install
make check
make test
make run LIMIT=2
make run CONDITION=personal LIMIT=2
make view
```

Run `make help` for every command.

## Configuration

| File | Purpose |
| --- | --- |
| `configs/benchmark.yaml` | Pinned benchmark ref, Pi version, timeouts, concurrency |
| `configs/models.yaml` | OpenRouter model and provider settings |
| `configs/conditions.yaml` | Named `AGENTS.md` experiment variants |
| `configs/policy.yaml` | Line, comment, header, and Markdown limits |
