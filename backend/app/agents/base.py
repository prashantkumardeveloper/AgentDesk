"""Base classes and shared structures for AgentDesk specialized agents."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional

from app.core.llm_provider import BaseLLMProvider
from app.models.schemas import (
    AgentType,
    KnowledgeSourceRef,
    SupportTicketModel,
    TicketPriority,
    ToolCallRecord,
)
from app.tools.support_tools import SupportToolbox


@dataclass
class AgentContext:
    conversation_id: str
    customer_id: str
    query: str
    owner_user_id: Optional[str] = None
    history: List[Dict[str, str]] = field(default_factory=list)
    customer_profile: Optional[Dict[str, Any]] = None


@dataclass
class AgentOutput:
    agent_type: AgentType
    agent_name: str
    response_text: str
    intent: str
    confidence: float
    tool_calls: List[ToolCallRecord] = field(default_factory=list)
    sources: List[KnowledgeSourceRef] = field(default_factory=list)
    requires_escalation: bool = False
    escalation_priority: TicketPriority = TicketPriority.MEDIUM
    escalation_reason: Optional[str] = None
    ticket: Optional[SupportTicketModel] = None
    used_live_llm: bool = False


class BaseSupportAgent:
    """Common foundation for all AgentDesk agents."""

    agent_type: AgentType
    agent_name: str
    role: str
    description: str
    system_prompt: str
    tool_names: List[str]

    def __init__(self, llm: BaseLLMProvider, toolbox: SupportToolbox) -> None:
        self.llm = llm
        self.toolbox = toolbox
