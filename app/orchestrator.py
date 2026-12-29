import uuid
from .agents import registry
from .schemas import AgentResult, TaskRequest, TaskResponse
from .storage import save_task
from .config import settings

def run_task(request: TaskRequest) -> TaskResponse:
    available = registry()
    selected = request.agents or ["analysis", "review"]
    unknown = sorted(set(selected) - set(available))
    if unknown:
        raise ValueError(f"Unknown agents: {', '.join(unknown)}")
    selected = list(dict.fromkeys(selected))[:settings.max_agent_steps]
    plan = [f"Delegate to {name}" for name in selected]
    results = []
    context = ""
    for name in selected:
        try:
            output = available[name].run(request.task, context)
            results.append(AgentResult(agent=name, status="completed", output=output))
            context = (context + "\n" + name + ": " + output)[-6000:]
        except Exception as exc:
            results.append(AgentResult(agent=name, status="failed", output=f"Agent failed: {type(exc).__name__}"))
    final_output = "\n\n".join(f"## {r.agent.title()}\n{r.output}" for r in results)
    task_id = str(uuid.uuid4())
    status = "awaiting_approval" if request.require_approval else "completed"
    response = TaskResponse(task_id=task_id, status=status, plan=plan, results=results,
                            final_output=final_output, approval_required=request.require_approval)
    save_task(task_id, request.task, status, response.model_dump())
    return response
