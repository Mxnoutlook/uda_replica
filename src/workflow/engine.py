from datetime import datetime, timezone

from src.workflow.builder import BuiltWorkFlow, WorkflowBuilder
from src.workflow.factory import WorkFlowFactory
from src.workflow.models import WorkflowDefinition, WorkflowExecution, WorkflowStatus


class WorkflowEngine:
    def __init__(self, factory: WorkFlowFactory | None = None) -> None:
        self.builder = WorkflowBuilder(factory)

    def build_workflow(self, workflow: WorkflowDefinition) -> BuiltWorkFlow:
        """Build a workflow from its definition."""
        return self.builder.build(workflow)

    async def run_workflow(self, built: BuiltWorkFlow, initial_data: dict | None = None) -> WorkflowExecution:
        """Run a built workflow with the given initial data."""
        execution = WorkflowExecution(
            workflow=built.workflow,
            initial_data=initial_data or {},
            status=WorkflowStatus.RUNNING,
            start_time=datetime.now(timezone.utc),
        )

        parameters: dict = dict(built.workflow.parameters)
        parameters.update(execution.initial_data)

        config = {
            "configurable": {
                "context": {
                    "execution_id": execution.id,
                    "workflow_id": built.workflow.id,
                    "workflow_name": built.workflow.name,
                    "parameters": parameters,
                }
            }
        }

        result = await built.graph.ainvoke(
            {"execution_context": {}, "node_results": [], "executed_nodes": []},
            config=config,
        )

        execution.node_results = result.get("node_results", {})
        execution.executed_nodes = result.get("executed_nodes", [])
        execution.status = WorkflowStatus.COMPLETED
        execution.end_time = datetime.now(timezone.utc)
        return execution
