from src.workflow.executors import BaseNodeExecutor
from src.workflow.models import ExecutionContext, ExecutionResult


class LlmAnalyzeExecutor(BaseNodeExecutor):
    type: str = "LLM_ANALYZE"
    description: str = "Analyze content with an LLM."

    async def execute(self, context: ExecutionContext, error_info: str = "") -> ExecutionResult:
        self.logger.info(f"Executing LLM analyze node: {context.node_name}")
        return ExecutionResult(success=True, outputs={"document_id": context.execution_id})
