from inspect_ai import Task, task, task_with
from inspect_ai.agent import as_solver
from inspect_ai.dataset import Dataset
from inspect_ai.solver import Generate, Solver, TaskState, solver
from inspect_ai.util import ComposeConfig, time_limit
from inspect_harbor import terminal_bench_2
from inspect_swe import pi

from agents_md_analysis.config import BenchmarkConfig


@solver
def pi_agent(
    *,
    pi_version: str,
    max_context_size: int | None = None,
    timeout: float | None = None,
    agents_md: str | None = None,
) -> Solver:
    """Build a Pi solver bounded by a per-sample timeout."""
    pi_solver = as_solver(
        pi(version=pi_version, max_context_size=max_context_size, agents_md=agents_md),
    )

    async def solve(state: TaskState, generate: Generate) -> TaskState:
        seconds = (
            timeout
            if timeout is not None
            else state.metadata["harbor_config"]["agent"]["timeout_sec"]
        )
        with time_limit(seconds):
            return await pi_solver(state, generate)

    return solve


@task
def terminal_bench(
    *,
    benchmark: BenchmarkConfig,
    task_names: list[str] | None = None,
    max_context_size: int | None = None,
    timeout: float | None = None,
    agents_md: str | None = None,
) -> Task:
    """Create the Terminal-Bench 2.0 task configured for Pi."""
    task_spec = terminal_bench_2(
        ref=benchmark.terminal_bench_ref,
        dataset_task_names=task_names,
        sandbox_env_name=benchmark.sandbox_env_name,
    )
    use_task_spec_resources(dataset=task_spec.dataset)
    task_spec.dataset.sort(
        reverse=True,
        key=lambda sample: (sample.metadata or {})["harbor_config"]["agent"]["timeout_sec"],
    )
    return task_with(
        task_spec,
        solver=pi_agent(
            pi_version=benchmark.pi_version,
            max_context_size=max_context_size,
            timeout=timeout,
            agents_md=agents_md,
        ),
    )


def use_task_spec_resources(*, dataset: Dataset) -> None:
    """Size each Compose sandbox from its Harbor task metadata."""
    for sample in dataset:
        config = sample.sandbox.config if sample.sandbox else None
        if not isinstance(config, ComposeConfig) or sample.metadata is None:
            message = f"{sample.id} has no compose sandbox or metadata"
            raise TypeError(message)
        environment = sample.metadata["harbor_config"]["environment"]
        service = next(iter(config.services.values()))
        service.cpus = environment["cpus"] / 2
        service.mem_limit = f"{environment['memory_mb']}m"
