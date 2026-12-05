"""Base executor class """


import logging
from abc import ABC, abstractmethod
from typing import Any

from src.workflow.models import ExecutionContext, ExecutionResult


class BaseNodeExecutor(ABC):
    """Base executor class for node execution."""

    type: str = ""
    description: str = ""

    def __init__(self) -> None:
        self.logger = logging.getLogger(self.__class__.__name__)

    @abstractmethod
    async def execute(self, context: ExecutionContext, error_info: str = "") -> ExecutionResult:
        ...

    async def on_exception(self, exception: Exception, node: Any) -> None:
        """Handle exceptions during node execution"""
        self.logger.error(f"Exception occurred while executing node {node}: {exception}")

class StartNodeExecutor(BaseNodeExecutor):
    type: str = "START"
    description: str = "Executor for start nodes"

    async def execute(self, context: ExecutionContext, error_info: str = "") -> ExecutionResult:
        self.logger.info(f"Executing start node: {context.node_name}")
        return ExecutionResult(success=True, outputs={"document_id": context.execution_id})

class EndNodeExecutor(BaseNodeExecutor):
    type: str = "END"
    description: str = "Executor for end nodes"

    async def execute(self, context: ExecutionContext, error_info: str = "") -> ExecutionResult:
        self.logger.info(f"Executing end node: {context.node_name}")
        return ExecutionResult(success=True, outputs={"document_id": context.execution_id})

