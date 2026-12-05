from src.workflow.executors import BaseNodeExecutor
from src.workflow.models import ExecutionContext, ExecutionResult


class ContentExtractExecutor(BaseNodeExecutor):
    type: str = "CONTENT_EXTRACT"
    description: str = "Extract content from a document."

    async def execute(self, context: ExecutionContext, error_info: str = "") -> ExecutionResult:
        self.logger.info(f"Executing content extract node: {context.node_name}")
        return ExecutionResult(success=True, outputs={"document_id": context.execution_id})
