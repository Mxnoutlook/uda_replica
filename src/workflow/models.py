"""
Workflow engine data models.
"""
from dataclasses import dataclass, field
from datetime import datetime, timezone
from enum import Enum
from operator import add
from typing import Annotated, Any, Dict, List, Optional, TypedDict, Union
from uuid import UUID, uuid4
from pydantic import BaseModel, Field, ConfigDict, field_validator, model_validator

class NodeType(str, Enum):
    """Types of workflow nodes."""
    START = "START"
    END = "END"
    CONDITION = "CONDITION"
    DELAY = "DELAY"

class WorkflowStatus(str, Enum):
    """Workflow execution statuses."""
    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"
    PAUSED = "paused"


class WorkflowNode(BaseModel):
    """Represents a single node in a workflow."""
    id: str = Field(..., description="Unique identifier for the node")
    name: str | None = Field(default=None, description="Name of the node")
    type: str = Field(..., description="Type of the node")
    x: int = Field(..., description="X coordinate of the node")
    y: int = Field(..., description="Y coordinate of the node")
    parameter: str | None = Field(default=None, description="Parameter for the node")
    data: dict = Field(default_factory=dict, description="arbitrary data of the node")
    config: dict = Field(default_factory=dict, description="Node-specific configuration")

class WorkflowEdge(BaseModel):
    """Represents an edge/connection between workflow nodes."""
    id: str = Field(..., description="Unique identifier for the edge")
    source: str = Field(..., description="The source node of the edge")
    target: str = Field(..., description="The target node of the edge")
   

class WorkflowDefinition(BaseModel):
    id: str | None = Field(default=None, description="Unique identifier for the workflow")
    name: str = Field(..., description="Name of the workflow")
    description: str | None = Field(default=None, description="Description of the workflow")
    updated_at: datetime = Field(default_factory=datetime.now, description="The timestamp that the workflow updated")
    nodes: list[WorkflowNode] = Field(default_factory=list, description="Nodes of the workflows")
    edges: list[WorkflowEdge] = Field(default_factory=list, description="Edges of the workflow nodes")
    parameters: dict[str, Any] = Field(default_factory=dict, description="Parameters for each workflow node")

    @field_validator("nodes")
    @classmethod
    def validate_nodes(cls, nodes):
        """Validate that workflow has proper node structure."""
        if not nodes:
            raise ValueError("Workflow template should have at least START and END node")
        start_nodes = [n for n in nodes if n.type == NodeType.START.value]
        end_nodes = [n for n in nodes if n.type == NodeType.END.value]
        if len(start_nodes) != 1 or len(end_nodes) != 1:
            raise ValueError("Workflow should have exactly one START and one END node")
        return nodes
    
    @field_validator("edges")
    @classmethod
    def validate_edges(cls, edges):
        """Validate that workflow has proper edge structure."""
        if not edges:
            raise ValueError("Workflow should have at least one edge")
        return edges
    
    @model_validator(mode="after")
    def validate_edge_nodes(self):
        """Validate that each edge has valid source and target nodes"""
        for edge in self.edges:
            source_node = self._get_node(edge.source)
            target_node = self._get_node(edge.target)
            if not source_node or not target_node:
                raise ValueError("Workflow edges must have valid source and target nodes")
        return self
    
    def _get_node(self, node_id: str) -> Optional[WorkflowNode]:
        """Get a node by its ID."""
        for node in self.nodes:
            if node.id == node_id:
                return node
        return None
    def is_condition_node(self, node_id: str) -> bool:
        node = self._get_node(node_id)
        return node is not None and node.type == NodeType.CONDITION.value
    def is_start_node(self, node_id: str) -> bool:
        node = self._get_node(node_id)
        return node is not None and node.type == NodeType.START.value
    def is_end_node(self, node_id: str) -> bool:
        node = self._get_node(node_id)
        return node is not None and node.type == NodeType.END.value
    def add_node(self, node: WorkflowNode):
        self.nodes.append(node)
    def add_edge(self, edge: WorkflowEdge):
        self.edges.append(edge)
@dataclass
class WorkflowExecution:
    """Represents a workflow execution instance."""
    workflow: WorkflowDefinition
    id: str = field(default_factory=lambda: str(uuid4()))
    status: WorkflowStatus = WorkflowStatus.PENDING
    start_time: Optional[datetime] = None
    end_time: Optional[datetime] = None
    # Execution context and results
    initial_data: dict[str, Any] = field(default_factory=dict)
    node_results: dict[str, Any] = field(default_factory=dict)
    executed_nodes: list[str] = field(default_factory=list)
    error_message: Optional[str] = None
    # False when the run failed because a node refused the document; another attempt would fail the same way.
    retryable: bool = True
@dataclass
class ExecutionContext:
    """Context object passed between workflow nodes during execution."""
    execution_id: str
    workflow_id: str
    workflow_name: str
    node_id: str
    node_name: str | None = None
    node_summary: dict[str, Any] = field(default_factory=dict)
    # all input parameters
    inputs: dict[str, Any] = field(default_factory=dict)
@dataclass
class ExecutionResult:
    """Result of node execution."""
    success: bool
    outputs: dict[str, Any] = field(default_factory=dict)
    error: str | None = None
    refused: bool = False
class WorkflowState(TypedDict):
    """The state for a workflow graph execution."""
    execution_context: dict[str, Any]
    executed_nodes: Annotated[list[str], add]
    node_results: Annotated[list[dict[str, Any]], add]
class WorkflowExecutor(TypedDict):
    type: str
    description: str
