from enum import Enum
from datetime import datetime
from pydantic import BaseModel
from typing import Any


class NodeType(str, Enum):
    decision = "Decision"
    bug = "Bug"
    fix = "Fix"
    convention = "Convention"
    person = "Person"
    feature = "Feature"


class EngramNode(BaseModel):
    id: str | None = None
    type: NodeType
    label: str
    summary: str
    source: str
    source_url: str = ""
    content: dict[str, Any] = {}
    created_at: datetime | None = None
    tags: list[str] = []


class EdgeDefinition(BaseModel):
    source_id: str
    target_id: str
    relationship: str
    weight: float = 1.0


class GraphResponse(BaseModel):
    nodes: list[EngramNode]
    edges: list[EdgeDefinition]


class QueryRequest(BaseModel):
    question: str


class QueryResponse(BaseModel):
    answer: str
    source_nodes: list[EngramNode]


class MemoryStats(BaseModel):
    total_nodes: int
    total_edges: int
    node_counts: dict[str, int]
    stale_count: int


class IntegrationStatus(str, Enum):
    configured = "configured"
    missing = "missing"
    error = "error"


class IntegrationField(BaseModel):
    key: str
    label: str
    type: str = "password"
    required: bool = True
    placeholder: str = ""
    help: str = ""


class IntegrationInfo(BaseModel):
    name: str
    display_name: str
    status: IntegrationStatus
    enabled: bool
    mock_mode: bool
    # True when the signed-in user has stored credentials for this source.
    connected: bool = False
    # True when the source is configured via server env (legacy fallback).
    via_env: bool = False
    # Fields the UI should collect to connect this source.
    fields: list[IntegrationField] = []
    docs_url: str = ""


class IntegrationsResponse(BaseModel):
    integrations: list[IntegrationInfo]


class IntegrationConnectRequest(BaseModel):
    secrets: dict[str, str]


class IntegrationConnectResponse(BaseModel):
    name: str
    connected: bool


class IntegrationToggleResponse(BaseModel):
    name: str
    enabled: bool


class IntegrationTestResponse(BaseModel):
    name: str
    success: bool
    message: str
