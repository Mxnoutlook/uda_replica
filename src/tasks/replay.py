import asyncio
from pathlib import Path

from src.workflow.executors import BaseNodeExecutor
from src.workflow.models import ExecutionContext, ExecutionResult


def _read_json(file_path: str) -> dict:
    """Read a JSON file and return its content as a dictionary."""
    import json
    with open(file_path, 'r', encoding='utf-8') as f:
        return json.load(f)


class ReplayExecutor(BaseNodeExecutor):
    """Executor that replays mock JSON outputs from disk."""

    type: str = "REPLAY"
    description: str = "Read a mock JSON file and expose it as node outputs."

    async def execute(self, context: ExecutionContext, error_info: str = "") -> ExecutionResult:
        path = Path("mock_data") / context.workflow_name / f"{context.node_name}.json"
        if not path.exists():
            self.logger.error(f"Mock data file not found: {path}")
            return ExecutionResult(success=False, outputs={}, error=f"Mock data file not found: {path}")
        outputs = await asyncio.to_thread(_read_json, str(path))
        return ExecutionResult(success=True, outputs=outputs)


class MockBlobDownloadExecutor(BaseNodeExecutor):
    """Executor that simulates downloading a file from Blob storage."""

    type: str = "FILE_DOWNLOAD"
    description: str = "Download the file from Blob; set file_path to local path, keep origin_file_path."

    async def execute(self, context: ExecutionContext, error_info: str = "") -> ExecutionResult:
        file_path = context.inputs.get("file_path", "")
        return ExecutionResult(success=True, outputs={"file_path": file_path, "origin_file_path": file_path})
