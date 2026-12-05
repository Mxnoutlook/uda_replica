from src.tasks.content_extract import ContentExtractExecutor
from src.tasks.data_sink import DataSinkExecutor
from src.tasks.llm_analyze import LlmAnalyzeExecutor
from src.tasks.replay import MockBlobDownloadExecutor, ReplayExecutor
from src.workflow.executors import BaseNodeExecutor, EndNodeExecutor, StartNodeExecutor

_DEFINE_EXECUTORS: list[type[BaseNodeExecutor]] = [
    StartNodeExecutor,
    EndNodeExecutor,
    ReplayExecutor,
    MockBlobDownloadExecutor,
    ContentExtractExecutor,
    LlmAnalyzeExecutor,
    DataSinkExecutor,
]

class WorkFlowFactory:
    def __init__(self)->None:
        self._registry: dict[str, type[BaseNodeExecutor]] = {}
        for executor_class in _DEFINE_EXECUTORS:
            self.register_node(executor_class.type, executor_class)

    def register_node(self,node_type:str, executor_class:type[BaseNodeExecutor]|None=None)->None:
        """Register a node type with its corresponding executor class."""
        if node_type is None or executor_class is None:
            raise ValueError("Both node_type and executor_class must be provided.")
        self._registry[node_type] = executor_class

    def create_executor(self, node_type: str) -> BaseNodeExecutor:
        """Create an executor instance for the given node type."""
        executor_class = self._registry.get(node_type)
        if executor_class is None:
            raise ValueError(f"No executor registered for node type: {node_type}")
        return executor_class()
    