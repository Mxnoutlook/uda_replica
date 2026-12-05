from src.workflow.executors import BaseNodeExecutor
from src.workflow.models import ExecutionContext, ExecutionResult


class DataSinkExecutor(BaseNodeExecutor):
    type: str = "DATA_SINK"
    description: str = "Persist results to a sink."

    async def execute(self, context: ExecutionContext, error_info: str = "") -> ExecutionResult:
        self.logger.info(f"Executing data sink node: {context.node_name}")
        return ExecutionResult(success=True, outputs={"document_id": context.execution_id})
