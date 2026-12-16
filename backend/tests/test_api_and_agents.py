"""Comprehensive backend tests for AgentDesk API, multi-agent routing, tools, RAG KB, and escalation."""

from __future__ import annotations

import pytest
from fastapi.testclient import TestClient

from app.core.config import Settings
from app.main import create_app


@pytest.fixture()
def client():
    test_settings = Settings(
        llm_provider="demo",
        gemini_api_key="",
        mongodb_uri="",
        persist_demo_store=False,
    )
    app = create_app(settings_override=test_settings, persist_demo=False)
    with TestClient(app) as c:
        yield c


def test_health_endpoint_reports_demo_modes(client: TestClient):
    res = client.get("/api/health")
    assert res.status_code == 200
    data = res.json()
    assert data["status"] == "healthy"
    assert data["project"] == "AgentDesk"
    assert data["llm_mode"] == "demo"
    assert data["db_mode"] == "demo_store"
    assert data["agents_online"] == 5
    assert data["knowledge_articles"] >= 12


def test_billing_agent_routing_and_no_fake_refund_claim(client: TestClient):
    res = client.post(
        "/api/chat",
        json={
            "message": "Why did my payment fail and what is my unpaid invoice?",
            "customer_id": "CUST-101",
        },
    )
    assert res.status_code == 200
    body = res.json()
    assert body["routing"]["target_agent"] == "billing"
    assert body["assistant_message"]["agent_type"] == "billing"
    assert "PAY-9001" in body["assistant_message"]["content"]
    assert "INV-2026-1201" in body["assistant_message"]["content"]
    tool_names = [t["tool_name"] for t in body["assistant_message"]["tool_calls"]]
    assert "check_payment_status" in tool_names
    assert "get_invoices" in tool_names
    assert "check_subscription_status" in tool_names


def test_billing_refund_request_triggers_escalation_without_fake_refund(client: TestClient):
    res = client.post(
        "/api/chat",
        json={
            "message": "I was charged twice! Please issue a refund for my duplicate charge.",
            "customer_id": "CUST-103",
        },
    )
    assert res.status_code == 200
    body = res.json()
    assert body["assistant_message"]["escalation_triggered"] is True
    assert body["ticket"] is not None
    assert body["ticket"]["ticket_id"].startswith("TKT-")
    assert "never processes live financial refunds" in body["assistant_message"]["content"].lower() or "mock" in body["assistant_message"]["content"].lower()


def test_technical_support_agent_diagnostics_and_runbook(client: TestClient):
    res = client.post(
        "/api/chat",
        json={
            "message": "We are getting HTTP 429 API rate limit errors on ingestion.",
            "customer_id": "CUST-102",
        },
    )
    assert res.status_code == 200
    body = res.json()
    assert body["routing"]["target_agent"] == "technical"
    assert body["assistant_message"]["agent_type"] == "technical"
    assert "KB-005" in body["assistant_message"]["content"]
    tool_names = [t["tool_name"] for t in body["assistant_message"]["tool_calls"]]
    assert "run_account_diagnostics" in tool_names
    assert "search_technical_kb" in tool_names


def test_faq_agent_rag_retrieval(client: TestClient):
    res = client.post(
        "/api/chat",
        json={
            "message": "What are your pricing plans and how much does Pro cost?",
            "customer_id": "CUST-103",
        },
    )
    assert res.status_code == 200
    body = res.json()
    assert body["routing"]["target_agent"] == "faq"
    assert body["assistant_message"]["agent_type"] == "faq"
    assert "KB-001" in body["assistant_message"]["content"]
    assert len(body["assistant_message"]["sources"]) >= 1
    assert body["assistant_message"]["sources"][0]["article_id"] == "KB-001"


def test_explicit_human_escalation_creates_ticket_and_updates_conversation(client: TestClient):
    res = client.post(
        "/api/chat",
        json={
            "message": "Please let me speak to a human agent right now about an urgent outage!",
            "customer_id": "CUST-104",
        },
    )
    assert res.status_code == 200
    body = res.json()
    assert body["routing"]["target_agent"] == "escalation"
    assert body["conversation"]["escalated"] is True
    assert body["conversation"]["status"] == "escalated"
    assert body["ticket"] is not None
    ticket_id = body["ticket"]["ticket_id"]

    # Verify ticket exists via GET and can be updated via PATCH
    t_get = client.get(f"/api/tickets/{ticket_id}")
    assert t_get.status_code == 200
    assert t_get.json()["customer_id"] == "CUST-104"

    t_patch = client.patch(
        f"/api/tickets/{ticket_id}",
        json={"status": "resolved", "resolution_notes": "Resolved by test SRE"},
    )
    assert t_patch.status_code == 200
    assert t_patch.json()["status"] == "resolved"


def test_knowledge_base_search_and_create(client: TestClient):
    search_res = client.post(
        "/api/knowledge-base/search",
        json={"query": "webhook 504 gateway timeout", "top_k": 3},
    )
    assert search_res.status_code == 200
    hits = search_res.json()
    assert len(hits) >= 1
    assert hits[0]["article"]["id"] == "KB-006"

    create_res = client.post(
        "/api/knowledge-base",
        json={
            "title": "Custom GraphQL Endpoint Guide",
            "category": "technical",
            "content": "Use /graphql with Bearer token authentication and persisted queries.",
            "tags": ["graphql", "api", "auth"],
        },
    )
    assert create_res.status_code == 201
    created = create_res.json()
    assert created["id"].startswith("KB-")

    search_new = client.post(
        "/api/knowledge-base/search",
        json={"query": "graphql persisted queries", "top_k": 2},
    )
    assert search_new.status_code == 200
    assert any(h["article"]["id"] == created["id"] for h in search_new.json())


def test_conversations_lifecycle_and_analytics_and_agents_status(client: TestClient):
    create_conv = client.post(
        "/api/conversations",
        json={"title": "Test Session", "customer_id": "CUST-101"},
    )
    assert create_conv.status_code == 201
    conv_id = create_conv.json()["id"]

    chat_res = client.post(
        "/api/chat",
        json={"conversation_id": conv_id, "message": "How do I reset my 2FA?", "customer_id": "CUST-101"},
    )
    assert chat_res.status_code == 200

    detail = client.get(f"/api/conversations/{conv_id}")
    assert detail.status_code == 200
    assert len(detail.json()["messages"]) == 2
    assert len(detail.json()["activity_trace"]) >= 2

    agents_res = client.get("/api/agents/status")
    assert agents_res.status_code == 200
    assert len(agents_res.json()) == 5

    analytics_res = client.get("/api/analytics")
    assert analytics_res.status_code == 200
    analytics = analytics_res.json()
    assert analytics["summary"]["total_conversations"] >= 4
    assert len(analytics["resolution_trend"]) == 7

    del_res = client.delete(f"/api/conversations/{conv_id}")
    assert del_res.status_code == 200
