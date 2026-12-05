from pathlib import Path

from src.workflow.engine import WorkflowEngine
from src.workflow.models import WorkflowDefinition


async def main() -> None:
    workflow_path = Path(__file__).parent / "src" / "workflow" / "workflow_definition.json"
    workflow = WorkflowDefinition.model_validate_json(workflow_path.read_text(encoding="utf-8"))

    engine = WorkflowEngine()
    built = engine.build_workflow(workflow)
    execution = await engine.run_workflow(built, initial_data={"input_data": "Hello, World!"})

    print("workflow:", execution.workflow.name)
    print("status:", execution.status.value)
    print("executed_nodes:", execution.executed_nodes)
    for result in execution.node_results:
        print(f"  - {result['node_name']}: success={result['success']}")


if __name__ == "__main__":
    import asyncio

    asyncio.run(main())