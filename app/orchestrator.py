import uuid

from .agents import registry
from .config import settings
from .schemas import AgentResult, TaskRequest, TaskResponse
from .storage import save_task


def run_task(request: TaskRequest) -> TaskResponse:
    available = registry()
    selected = list(dict.fromkeys(request.agents or ["analysis", "review"]))
    unknown = sorted(set(selected) - set(available))
    if unknown:
        raise ValueError(f"Unknown agents: {', '.join(unknown)}")
    if len(selected) > settings.max_agent_steps:
        raise ValueError(
            f"Too many agents requested: maximum is {settings.max_agent_steps}"
        )

    plan = [f"Delegate to {name}" for name in selected]
    results = []
    context = ""
    for name in selected:
        try:
            output = available[name].run(request.task, context)
            results.append(
                AgentResult(agent=name, status="completed", output=output)
            )
            context = (context + "\n" + name + ": " + output)[-6000:]
        except Exception as exc:
            results.append(
                AgentResult(
                    agent=name,
                    status="failed",
                    output=f"Agent failed: {type(exc).__name__}",
                )
            )

    successful = sum(result.status == "completed" for result in results)
    if successful == 0:
        status = "failed"
    elif request.require_approval:
        status = "awaiting_approval"
    elif successful != len(results):
        status = "completed_with_errors"
    else:
        status = "completed"

    final_output = "\n\n".join(
        f"## {result.agent.title()}\n{result.output}" for result in results
    )
    task_id = str(uuid.uuid4())
    response = TaskResponse(
        task_id=task_id,
        status=status,
        plan=plan,
        results=results,
        final_output=final_output,
        approval_required=status == "awaiting_approval",
    )
    save_task(task_id, request.task, status, response.model_dump())
    return response
