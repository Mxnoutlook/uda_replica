import asyncio

from workflow.executors import BaseNodeExecutor
from workflow.models import ExecutionContext, ExecutionResult


def _read_json(file_path: str) -> dict:
    """Read a JSON file and return its content as a dictionary."""
    import json
    with open(file_path, 'r') as f:
        return json.load(f)


class ReplayExecutor(BaseNodeExecutor):
    """Executor for ReplayNode."""
    async def execute(self, context: ExecutionContext, error_info: str) -> ExecutionResult:
        """ read current step mock json and put it into outputs"""
        path=f"mock_data/{context.workflow_name}/{context.node_name}.json"
        if not path.exists(path):
            self.logger.error(f"Mock data file not found: {path}")
            return ExecutionResult(success=False, outputs={}, error_info=f"Mock data file not found: {path}")
        outputs = await asyncio.to_thread(_read_json, path)
        return ExecutionResult(success=True, outputs=outputs, error_info=None)

class MockBlobDownloadExecutor(BaseNodeExecutor):
    type="FILE_DOWNLOAD"    
    description="Download the file from Blob; set file_path to local path,keep origin_file_path'"
