"""Base executor class """


from abc import ABC, abstractmethod
import logging
from symtable import Class
from rdflib import Node

from src.workflow.models import ExecutionContext, ExecutionResult


class BaseNodeExecutor(ABC):
    type: str
    description: str=""
    """Base executor class for node execution"""

    def __init__(self)-> None:
        self.logger= logging.getLogger(self.__class__.__name__)

    @abstractmethod
    async def execute(self, context:ExecutionContext,error_info:str)->ExecutionResult:
        ...

    async def on_exception(self, exception: Exception, node: Node):
        """Handle exceptions during node execution"""
        self.logger.error(f"Exception occurred while executing node {node}: {exception}")

class StartNodeExecutor(BaseNodeExecutor):
    type: str = "start"
    description: str = "Executor for start nodes"

    async def execute(self, context: ExecutionContext, error_info: str) -> ExecutionResult:
        self.logger.info(f"Executing start node: {context.node_name}")
        # Implement the logic for executing a start node
        return ExecutionResult(success=True, outputs={"document_id":context.execution_id}, error_info=None)

class EndNodeExecutor(BaseNodeExecutor):
    type: str = "end"
    description: str = "Executor for end nodes"

    async def execute(self, context: ExecutionContext, error_info: str) -> ExecutionResult:
        self.logger.info(f"Executing end node: {context.node_name}")
        # Implement the logic for executing an end node
        return ExecutionResult(success=True, outputs={"document_id":context.execution_id}, error_info=None)

