"""FastAPI REST API endpoints for AgentDesk with RBAC and ownership enforcement."""

from __future__ import annotations

import uuid
from typing import Any, Dict, List, Optional

from fastapi import APIRouter, Depends, HTTPException, Request, status

from app.agents.base import AgentContext
from app.core.config import get_settings
from app.core.security import client_ip, get_current_user, rate_limiter, require_admin
from app.models.schemas import (
    AgentActivityStep,
    AgentInfoResponse,
    AgentType,
    ChatRequest,
    ChatResponse,
    ConversationCreateRequest,
    ConversationModel,
    CustomerModel,
    HealthResponse,
    KBCreateRequest,
    KBSearchRequest,
    KBSearchResult,
    KnowledgeArticle,
    MessageModel,
    SupportTicketModel,
    TicketCreateRequest,
    TicketUpdateRequest,
    UserPublic,
    UserRole,
    utc_now,
)

router = APIRouter(prefix="/api", tags=["AgentDesk API"])


async def _services(request: Request) -> Dict[str, Any]:
    if not hasattr(request.app.state, "services") or not request.app.state.services:
        await request.app.state.init_services()
    return request.app.state.services


def _can_access_record(user: UserPublic, record: Dict[str, Any]) -> bool:
    if user.role == UserRole.ADMIN:
        return True
    owner = record.get("owner_user_id")
    if owner and owner == user.id:
        return True
    if record.get("customer_id") == user.customer_id:
        return True
    return False


@router.get("/health", response_model=HealthResponse, summary="System health & mode check")
async def health_check(request: Request) -> HealthResponse:
    svc = await _services(request)
    settings = get_settings()
    articles = await svc["kb"].list_articles()
    return HealthResponse(
        status="healthy",
        project=settings.project_name,
        version=settings.project_version,
        llm_mode=svc["llm"].provider_name,
        llm_model=svc["llm"].model_name,
        db_mode=svc["repo"].db_mode,
        agents_online=5,
        knowledge_articles=len(articles),
    )


@router.get("/customers", response_model=List[CustomerModel], summary="List authorized customer profiles")
async def list_customers(
    request: Request,
    user: UserPublic = Depends(get_current_user),
) -> List[CustomerModel]:
    repo = (await _services(request))["repo"]
    if user.role == UserRole.ADMIN:
        docs = await repo.list_collection("customers")
        return [CustomerModel(**d) for d in docs]

    own = await repo.get_customer(user.customer_id)
    return [CustomerModel(**own)] if own else []


@router.get("/conversations", response_model=List[ConversationModel], summary="List user conversations")
async def list_conversations(
    request: Request,
    user: UserPublic = Depends(get_current_user),
) -> List[ConversationModel]:
    repo = (await _services(request))["repo"]
    docs = await repo.list_collection("conversations", sort_field="updated_at")
    if user.role != UserRole.ADMIN:
        docs = [d for d in docs if _can_access_record(user, d)]
    return [ConversationModel(**d) for d in docs]


@router.post(
    "/conversations",
    response_model=ConversationModel,
    status_code=status.HTTP_201_CREATED,
    summary="Create a new customer conversation",
)
async def create_conversation(
    payload: ConversationCreateRequest,
    request: Request,
    user: UserPublic = Depends(get_current_user),
) -> ConversationModel:
    repo = (await _services(request))["repo"]
    target_customer_id = payload.customer_id if user.role == UserRole.ADMIN else user.customer_id
    customer = await repo.get_customer(target_customer_id)
    if not customer:
        raise HTTPException(status_code=404, detail=f"Customer '{target_customer_id}' not found")

    now = utc_now()
    conv = ConversationModel(
        id=f"CONV-{uuid.uuid4().hex[:8].upper()}",
        title=payload.title or f"Support Session — {customer['name']}",
        owner_user_id=user.id,
        customer_id=customer["customer_id"],
        customer_name=customer["name"],
        customer_email=customer["email"],
        status="active",
        active_agent=AgentType.ROUTER,
        escalated=False,
        message_count=0,
        created_at=now,
        updated_at=now,
    )
    await repo.insert_one("conversations", conv.model_dump())
    return conv


@router.get("/conversations/{conversation_id}", summary="Get conversation details and messages")
async def get_conversation_detail(
    conversation_id: str,
    request: Request,
    user: UserPublic = Depends(get_current_user),
) -> Dict[str, Any]:
    repo = (await _services(request))["repo"]
    conv_doc = await repo.find_one("conversations", "id", conversation_id)
    if not conv_doc:
        raise HTTPException(status_code=404, detail="Conversation not found")
    if not _can_access_record(user, conv_doc):
        raise HTTPException(status_code=403, detail="You do not have access to this conversation.")

    msgs = await repo.list_collection(
        "messages",
        filters={"conversation_id": conversation_id},
        sort_field="created_at",
        descending=False,
    )
    activity = await repo.list_collection(
        "agent_activity",
        filters={"conversation_id": conversation_id},
        sort_field="timestamp",
        descending=False,
    )
    return {
        "conversation": ConversationModel(**conv_doc),
        "messages": [MessageModel(**m) for m in msgs],
        "activity_trace": [AgentActivityStep(**a) for a in activity],
    }


@router.delete("/conversations/{conversation_id}", summary="Delete a conversation")
async def delete_conversation(
    conversation_id: str,
    request: Request,
    user: UserPublic = Depends(get_current_user),
) -> Dict[str, Any]:
    repo = (await _services(request))["repo"]
    conv_doc = await repo.find_one("conversations", "id", conversation_id)
    if not conv_doc:
        raise HTTPException(status_code=404, detail="Conversation not found")
    if not _can_access_record(user, conv_doc):
        raise HTTPException(status_code=403, detail="You do not have permission to delete this conversation.")

    await repo.delete_many("conversations", {"id": conversation_id})
    await repo.delete_many("messages", {"conversation_id": conversation_id})
    await repo.delete_many("agent_activity", {"conversation_id": conversation_id})
    return {"deleted": True, "conversation_id": conversation_id}


@router.post("/chat", response_model=ChatResponse, summary="Send a message to the Multi-Agent Orchestrator")
async def chat_with_agents(
    payload: ChatRequest,
    request: Request,
    user: UserPublic = Depends(get_current_user),
) -> ChatResponse:
    rate_limiter.check(f"chat:{user.id}:{client_ip(request)}", max_requests=40, window_seconds=60)
    svc = await _services(request)
    repo = svc["repo"]
    orchestrator = svc["orchestrator"]
    llm = svc["llm"]

    if payload.conversation_id:
        conv_doc = await repo.find_one("conversations", "id", payload.conversation_id)
        if not conv_doc:
            raise HTTPException(status_code=404, detail="Conversation not found")
        if not _can_access_record(user, conv_doc):
            raise HTTPException(status_code=403, detail="You do not have access to this conversation.")
        conv = ConversationModel(**conv_doc)
    else:
        target_customer_id = payload.customer_id if user.role == UserRole.ADMIN else user.customer_id
        customer = await repo.get_customer(target_customer_id)
        if not customer:
            raise HTTPException(status_code=404, detail=f"Customer '{target_customer_id}' not found")
        now = utc_now()
        short_title = payload.message.strip().split("\n")[0][:48]
        conv = ConversationModel(
            id=f"CONV-{uuid.uuid4().hex[:8].upper()}",
            title=short_title or f"Support Session — {customer['name']}",
            owner_user_id=user.id,
            customer_id=customer["customer_id"],
            customer_name=customer["name"],
            customer_email=customer["email"],
            status="active",
            active_agent=AgentType.ROUTER,
            created_at=now,
            updated_at=now,
        )
        await repo.insert_one("conversations", conv.model_dump())

    prior_msgs = await repo.list_collection(
        "messages",
        filters={"conversation_id": conv.id},
        sort_field="created_at",
        descending=False,
    )
    history = [{"role": m["role"], "content": m["content"]} for m in prior_msgs[-8:]]

    user_msg = MessageModel(
        id=f"MSG-{uuid.uuid4().hex[:8].upper()}",
        conversation_id=conv.id,
        role="user",
        content=payload.message.strip(),
        llm_mode=llm.provider_name,
        created_at=utc_now(),
    )
    await repo.insert_one("messages", user_msg.model_dump())

    customer_profile = await repo.get_customer(conv.customer_id)
    ctx = AgentContext(
        conversation_id=conv.id,
        customer_id=conv.customer_id,
        owner_user_id=conv.owner_user_id or user.id,
        query=payload.message.strip(),
        history=history,
        customer_profile=customer_profile,
    )

    result = await orchestrator.process_query(ctx)
    routing = result["routing"]
    output = result["output"]
    effective_mode = "gemini" if result.get("used_live_llm") else "demo"

    assistant_msg = MessageModel(
        id=f"MSG-{uuid.uuid4().hex[:8].upper()}",
        conversation_id=conv.id,
        role="assistant",
        content=output.response_text,
        agent_type=output.agent_type,
        agent_name=output.agent_name,
        intent=output.intent,
        confidence=output.confidence,
        tool_calls=output.tool_calls,
        sources=output.sources,
        escalation_triggered=output.requires_escalation,
        ticket_id=output.ticket.ticket_id if output.ticket else None,
        llm_mode=effective_mode,
        created_at=utc_now(),
    )
    await repo.insert_one("messages", assistant_msg.model_dump())

    new_status = "escalated" if (output.requires_escalation or conv.escalated) else "resolved"
    new_ticket_id = output.ticket.ticket_id if output.ticket else conv.ticket_id
    updated_conv_doc = await repo.update_one(
        "conversations",
        "id",
        conv.id,
        {
            "status": new_status,
            "active_agent": output.agent_type.value,
            "escalated": output.requires_escalation or conv.escalated,
            "ticket_id": new_ticket_id,
            "message_count": len(prior_msgs) + 2,
            "updated_at": utc_now(),
        },
    )
    updated_conv = ConversationModel(**(updated_conv_doc or conv.model_dump()))

    return ChatResponse(
        conversation=updated_conv,
        user_message=user_msg,
        assistant_message=assistant_msg,
        routing=routing,
        activity_trace=result["activity_steps"],
        ticket=output.ticket,
        llm_mode=effective_mode,
        db_mode=repo.db_mode,
    )


# --- Support Tickets ---


@router.get("/tickets", response_model=List[SupportTicketModel], summary="List authorized support tickets")
async def list_tickets(
    request: Request,
    status_filter: Optional[str] = None,
    priority: Optional[str] = None,
    user: UserPublic = Depends(get_current_user),
) -> List[SupportTicketModel]:
    repo = (await _services(request))["repo"]
    filters: Dict[str, Any] = {}
    if status_filter:
        filters["status"] = status_filter
    if priority:
        filters["priority"] = priority
    docs = await repo.list_collection("tickets", filters=filters, sort_field="created_at")
    if user.role != UserRole.ADMIN:
        docs = [d for d in docs if _can_access_record(user, d)]
    return [SupportTicketModel(**d) for d in docs]


@router.post(
    "/tickets",
    response_model=SupportTicketModel,
    status_code=status.HTTP_201_CREATED,
    summary="Create a support ticket manually",
)
async def create_ticket(
    payload: TicketCreateRequest,
    request: Request,
    user: UserPublic = Depends(get_current_user),
) -> SupportTicketModel:
    svc = await _services(request)
    toolbox = svc["toolbox"]
    target_customer_id = payload.customer_id if user.role == UserRole.ADMIN else user.customer_id
    ticket, _ = await toolbox.create_support_ticket(
        customer_id=target_customer_id,
        conversation_id=payload.conversation_id or f"CONV-{uuid.uuid4().hex[:8].upper()}",
        subject=payload.subject,
        summary=payload.summary,
        priority=payload.priority,
        escalation_reason=payload.escalation_reason,
        context_messages=[],
        owner_user_id=user.id,
    )
    return ticket


@router.get("/tickets/{ticket_id}", response_model=SupportTicketModel, summary="Get ticket by ID")
async def get_ticket(
    ticket_id: str,
    request: Request,
    user: UserPublic = Depends(get_current_user),
) -> SupportTicketModel:
    repo = (await _services(request))["repo"]
    doc = await repo.find_one("tickets", "ticket_id", ticket_id)
    if not doc:
        raise HTTPException(status_code=404, detail="Ticket not found")
    if not _can_access_record(user, doc):
        raise HTTPException(status_code=403, detail="You do not have access to this ticket.")
    return SupportTicketModel(**doc)


@router.patch("/tickets/{ticket_id}", response_model=SupportTicketModel, summary="Update ticket status or priority (Admin only)")
async def update_ticket(
    ticket_id: str,
    payload: TicketUpdateRequest,
    request: Request,
    admin: UserPublic = Depends(require_admin),
) -> SupportTicketModel:
    repo = (await _services(request))["repo"]
    updates = payload.model_dump(exclude_none=True)
    if not updates:
        raise HTTPException(status_code=400, detail="No update fields supplied")
    updates["updated_at"] = utc_now()
    updated = await repo.update_one("tickets", "ticket_id", ticket_id, updates)
    if not updated:
        raise HTTPException(status_code=404, detail="Ticket not found")
    return SupportTicketModel(**updated)


# --- Agents & Activity ---


@router.get("/agents/status", response_model=List[AgentInfoResponse], summary="Get live agent roster & statuses")
async def get_agents_status(request: Request) -> List[AgentInfoResponse]:
    orchestrator = (await _services(request))["orchestrator"]
    return await orchestrator.get_agents_status()


@router.get("/agents/activity", response_model=List[AgentActivityStep], summary="List recent agent execution activity (Admin only)")
async def get_agents_activity(
    request: Request,
    limit: int = 50,
    admin: UserPublic = Depends(require_admin),
) -> List[AgentActivityStep]:
    repo = (await _services(request))["repo"]
    docs = await repo.list_collection("agent_activity", sort_field="timestamp", limit=min(limit, 200))
    return [AgentActivityStep(**d) for d in docs]


# --- Analytics ---


@router.get("/analytics", summary="Get admin dashboard analytics (Admin only)")
async def get_analytics(
    request: Request,
    admin: UserPublic = Depends(require_admin),
) -> Dict[str, Any]:
    analytics = (await _services(request))["analytics"]
    return await analytics.get_dashboard_analytics()


# --- Knowledge Base ---


@router.get("/knowledge-base", response_model=List[KnowledgeArticle], summary="List all Knowledge Base articles")
async def list_kb_articles(request: Request, category: Optional[str] = None) -> List[KnowledgeArticle]:
    kb = (await _services(request))["kb"]
    return await kb.list_articles(category=category)


@router.post("/knowledge-base/search", response_model=List[KBSearchResult], summary="Semantic & TF-IDF KB search")
async def search_kb(payload: KBSearchRequest, request: Request) -> List[KBSearchResult]:
    kb = (await _services(request))["kb"]
    return await kb.search(query=payload.query, category=payload.category, top_k=payload.top_k)


@router.post(
    "/knowledge-base",
    response_model=KnowledgeArticle,
    status_code=status.HTTP_201_CREATED,
    summary="Add a Knowledge Base article (Admin only)",
)
async def create_kb_article(
    payload: KBCreateRequest,
    request: Request,
    admin: UserPublic = Depends(require_admin),
) -> KnowledgeArticle:
    kb = (await _services(request))["kb"]
    return await kb.add_article(
        title=payload.title,
        category=payload.category,
        content=payload.content,
        tags=payload.tags,
    )
