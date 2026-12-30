"""Pydantic schemas for AgentDesk API, agents, tools, and persistence."""

from datetime import datetime, timezone
from enum import Enum
from typing import Any, Dict, List, Optional

from pydantic import BaseModel, Field


def utc_now() -> datetime:
    """Return current UTC timestamp."""
    return datetime.now(timezone.utc)


class AgentType(str, Enum):
    ROUTER = "router"
    BILLING = "billing"
    TECHNICAL = "technical"
    FAQ = "faq"
    ESCALATION = "escalation"


class AgentStatusValue(str, Enum):
    IDLE = "idle"
    ACTIVE = "active"
    COMPLETED = "completed"
    ESCALATED = "escalated"
    ERROR = "error"


class TicketPriority(str, Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    URGENT = "urgent"


class TicketStatus(str, Enum):
    OPEN = "open"
    IN_PROGRESS = "in_progress"
    RESOLVED = "resolved"
    CLOSED = "closed"


class UserRole(str, Enum):
    CUSTOMER = "customer"
    ADMIN = "admin"


class ToolCallRecord(BaseModel):
    tool_name: str
    arguments: Dict[str, Any] = Field(default_factory=dict)
    result_summary: str
    data: Optional[Dict[str, Any]] = None
    success: bool = True
    duration_ms: float = 0.0


class AgentActivityStep(BaseModel):
    id: str
    conversation_id: str
    agent_type: AgentType
    agent_name: str
    status: AgentStatusValue
    action: str
    summary: str
    confidence: Optional[float] = None
    duration_ms: float = 0.0
    tool_calls: List[ToolCallRecord] = Field(default_factory=list)
    timestamp: datetime = Field(default_factory=utc_now)


class KnowledgeSourceRef(BaseModel):
    article_id: str
    title: str
    category: str
    score: float


class MessageModel(BaseModel):
    id: str
    conversation_id: str
    role: str  # "user" | "assistant" | "system"
    content: str
    agent_type: Optional[AgentType] = None
    agent_name: Optional[str] = None
    intent: Optional[str] = None
    confidence: Optional[float] = None
    tool_calls: List[ToolCallRecord] = Field(default_factory=list)
    sources: List[KnowledgeSourceRef] = Field(default_factory=list)
    escalation_triggered: bool = False
    ticket_id: Optional[str] = None
    llm_mode: str = "demo"
    created_at: datetime = Field(default_factory=utc_now)


class ConversationModel(BaseModel):
    id: str
    title: str
    owner_user_id: Optional[str] = None
    customer_id: str
    customer_name: str
    customer_email: str
    status: str = "active"  # active | resolved | escalated
    active_agent: AgentType = AgentType.ROUTER
    escalated: bool = False
    ticket_id: Optional[str] = None
    message_count: int = 0
    created_at: datetime = Field(default_factory=utc_now)
    updated_at: datetime = Field(default_factory=utc_now)


class SupportTicketModel(BaseModel):
    ticket_id: str
    conversation_id: str
    owner_user_id: Optional[str] = None
    customer_id: str
    customer_name: str
    customer_email: str
    subject: str
    summary: str
    priority: TicketPriority = TicketPriority.MEDIUM
    status: TicketStatus = TicketStatus.OPEN
    assigned_queue: str = "Tier-2 Human Support"
    escalation_reason: str
    context_messages: List[Dict[str, str]] = Field(default_factory=list)
    resolution_notes: Optional[str] = None
    created_at: datetime = Field(default_factory=utc_now)
    updated_at: datetime = Field(default_factory=utc_now)


class CustomerModel(BaseModel):
    customer_id: str
    name: str
    email: str
    company: str
    plan: str
    subscription_status: str
    billing_cycle: str
    mrr: float
    next_billing_date: str
    account_health: str
    recent_error: Optional[str] = None


class PaymentRecord(BaseModel):
    payment_id: str
    customer_id: str
    amount: float
    currency: str = "USD"
    status: str
    method: str
    date: str
    description: str
    is_mock: bool = True


class InvoiceRecord(BaseModel):
    invoice_id: str
    customer_id: str
    amount: float
    currency: str = "USD"
    status: str
    issued_date: str
    due_date: str
    pdf_reference: str
    is_mock: bool = True


class KnowledgeArticle(BaseModel):
    id: str
    title: str
    category: str  # "faq" | "technical" | "billing" | "security"
    content: str
    tags: List[str] = Field(default_factory=list)
    updated_at: datetime = Field(default_factory=utc_now)


class KBSearchResult(BaseModel):
    article: KnowledgeArticle
    score: float
    matched_terms: List[str] = Field(default_factory=list)


class RoutingDecision(BaseModel):
    target_agent: AgentType
    intent: str
    confidence: float = Field(ge=0.0, le=1.0)
    reasoning: str
    requires_escalation: bool = False
    escalation_priority: TicketPriority = TicketPriority.MEDIUM
    escalation_reason: Optional[str] = None


# --- Request / Response Schemas ---


class ChatRequest(BaseModel):
    message: str = Field(min_length=1, max_length=4000)
    conversation_id: Optional[str] = None
    customer_id: str = Field(default="CUST-101")


class ChatResponse(BaseModel):
    conversation: ConversationModel
    user_message: MessageModel
    assistant_message: MessageModel
    routing: RoutingDecision
    activity_trace: List[AgentActivityStep]
    ticket: Optional[SupportTicketModel] = None
    llm_mode: str
    db_mode: str


class ConversationCreateRequest(BaseModel):
    title: Optional[str] = None
    customer_id: str = Field(default="CUST-101")


class TicketCreateRequest(BaseModel):
    conversation_id: Optional[str] = None
    customer_id: str = Field(default="CUST-101")
    subject: str = Field(min_length=3, max_length=200)
    summary: str = Field(min_length=5, max_length=2000)
    priority: TicketPriority = TicketPriority.MEDIUM
    escalation_reason: str = Field(default="Manual support ticket creation")


class TicketUpdateRequest(BaseModel):
    status: Optional[TicketStatus] = None
    priority: Optional[TicketPriority] = None
    resolution_notes: Optional[str] = None
    assigned_queue: Optional[str] = None


class KBSearchRequest(BaseModel):
    query: str = Field(min_length=1, max_length=500)
    category: Optional[str] = None
    top_k: int = Field(default=5, ge=1, le=20)


class KBCreateRequest(BaseModel):
    title: str = Field(min_length=3, max_length=200)
    category: str = Field(pattern="^(faq|technical|billing|security)$")
    content: str = Field(min_length=10, max_length=5000)
    tags: List[str] = Field(default_factory=list)


class AgentInfoResponse(BaseModel):
    agent_type: AgentType
    name: str
    role: str
    status: AgentStatusValue
    description: str
    tools: List[str]
    handled_count: int = 0
    avg_confidence: float = 0.0
    last_active: Optional[datetime] = None


class HealthResponse(BaseModel):
    status: str
    project: str
    version: str
    llm_mode: str
    llm_model: str
    db_mode: str
    agents_online: int
    knowledge_articles: int


# --- Auth & User Schemas ---


class UserPublic(BaseModel):
    id: str
    name: str
    email: str
    role: UserRole = UserRole.CUSTOMER
    customer_id: str
    email_verified: bool = False
    created_at: datetime = Field(default_factory=utc_now)


class RegisterRequest(BaseModel):
    name: str = Field(min_length=2, max_length=100)
    email: str = Field(min_length=5, max_length=200)
    password: str = Field(min_length=8, max_length=128)
    confirm_password: str = Field(min_length=8, max_length=128)


class LoginRequest(BaseModel):
    email: str = Field(min_length=5, max_length=200)
    password: str = Field(min_length=1, max_length=128)
    remember_me: bool = False


class AuthResponse(BaseModel):
    user: UserPublic
    message: str
    verification_token_preview: Optional[str] = None


class ForgotPasswordRequest(BaseModel):
    email: str = Field(min_length=5, max_length=200)


class ResetPasswordRequest(BaseModel):
    token: str = Field(min_length=10, max_length=256)
    new_password: str = Field(min_length=8, max_length=128)
    confirm_password: str = Field(min_length=8, max_length=128)


class VerifyEmailRequest(BaseModel):
    token: str = Field(min_length=10, max_length=256)


class UserRoleUpdateRequest(BaseModel):
    role: UserRole
