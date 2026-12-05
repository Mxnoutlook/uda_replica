
import time
from dataclasses import dataclass
from typing import Any

from langchain_core.runnables import RunnableConfig
from langgraph.graph import END, START, StateGraph

from src.workflow.executors import BaseNodeExecutor
from src.workflow.factory import WorkFlowFactory
from src.workflow.models import ExecutionContext, ExecutionResult, WorkflowDefinition, WorkflowNode, WorkflowState


@dataclass(frozen=True)
class BuiltWorkFlow:
    workflow: WorkflowDefinition
    graph: Any


class WorkflowBuilder:
    def __init__(self, factory: WorkFlowFactory | None = None) -> None:
        self.factory = factory or WorkFlowFactory()

    def build(self, workflow: WorkflowDefinition) -> BuiltWorkFlow:
        graph = StateGraph(WorkflowState)

        for node in workflow.nodes:
            if workflow.is_end_node(node.id):
                continue
            executor = self.factory.create_executor(node.type)
            graph.add_node(node.id, self._make_node_function(node, executor))

        start_node = next(n for n in workflow.nodes if workflow.is_start_node(n.id))
        graph.add_edge(START, start_node.id)

        for edge in workflow.edges:
            target = END if workflow.is_end_node(edge.target) else edge.target
            graph.add_edge(edge.source, target)

        return BuiltWorkFlow(workflow=workflow, graph=graph.compile())

    def _make_node_function(self, node: WorkflowNode, executor: BaseNodeExecutor):
        """Create a function that executes the node using its executor."""

        async def node_function(state: WorkflowState, config: RunnableConfig) -> dict[str, Any]:
            ctx = config.get("configurable", {}).get("context", {})

            inputs: dict[str, Any] = dict(ctx.get("parameters", {}))
            for previous in state.get("node_results", []):
                if isinstance(previous, dict):
                    inputs.update(previous.get("outputs", {}))

            started = time.perf_counter()
            node_result = ExecutionContext(
                execution_id=ctx.get("execution_id", ""),
                workflow_id=ctx.get("workflow_id", ""),
                workflow_name=ctx.get("workflow_name", ""),
                node_id=node.id,
                node_name=node.name,
                inputs=inputs,
            )

            try:
                exec_result = await executor.execute(node_result)
            except Exception as exc:
                exec_result = ExecutionResult(success=False, error=str(exc))

            return {
                "node_results": [
                    {
                        "execution_id": node_result.execution_id,
                        "workflow_id": node_result.workflow_id,
                        "workflow_name": node_result.workflow_name,
                        "node_id": node_result.node_id,
                        "node_name": node_result.node_name,
                        "outputs": exec_result.outputs,
                        "success": exec_result.success,
                        "error": exec_result.error,
                        "elapsed_time": time.perf_counter() - started,
                    }
                ],
                "executed_nodes": [node.id],
            }

        return node_function