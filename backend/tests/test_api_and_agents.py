"""Comprehensive backend tests for AgentDesk Auth, RBAC, Multi-Agent Routing, Tools, RAG KB, and Escalation."""

from __future__ import annotations

import pytest
from fastapi.testclient import TestClient

from app.core.config import Settings
from app.core.security import rate_limiter
from app.main import create_app


@pytest.fixture()
def app_instance():
    rate_limiter._buckets.clear()
    test_settings = Settings(
        llm_provider="demo",
        gemini_api_key="",
        mongodb_uri="",
        persist_demo_store=False,
        auth_secret="test-secret-key-for-pytest-only",
        admin_emails="admin@agentdesk.ai",
    )
    return create_app(settings_override=test_settings, persist_demo=False)


@pytest.fixture()
def client(app_instance):
    with TestClient(app_instance) as c:
        yield c


def _register_and_login(c: TestClient, name: str, email: str, password: str = "StrongPass123!"):
    res = c.post(
        "/api/auth/register",
        json={
            "name": name,
            "email": email,
            "password": password,
            "confirm_password": password,
        },
    )
    assert res.status_code == 201
    return res.json()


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


def test_auth_signup_login_logout_reset_and_duplicate_checks(app_instance):
    with TestClient(app_instance) as c:
        # Unauthenticated /api/auth/me -> 401
        assert c.get("/api/auth/me").status_code == 401
        assert c.get("/api/conversations").status_code == 401

        # Password mismatch -> 400
        bad = c.post(
            "/api/auth/register",
            json={
                "name": "Alice",
                "email": "alice@example.com",
                "password": "Password123!",
                "confirm_password": "Different123!",
            },
        )
        assert bad.status_code == 400

        # Valid registration -> 201 + HTTP-only cookie session
        reg = _register_and_login(c, "Alice", "alice@example.com", "Password123!")
        assert reg["user"]["role"] == "customer"
        assert reg["user"]["email"] == "alice@example.com"
        assert "password_hash" not in reg["user"]
        verify_token = reg["verification_token_preview"]

        # Verify email
        ver = c.post("/api/auth/verify-email", json={"token": verify_token})
        assert ver.status_code == 200
        assert c.get("/api/auth/me").json()["email_verified"] is True

        # Duplicate email -> 409
        dup = c.post(
            "/api/auth/register",
            json={
                "name": "Alice 2",
                "email": "alice@example.com",
                "password": "Password123!",
                "confirm_password": "Password123!",
            },
        )
        assert dup.status_code == 409

        # Logout -> clears session
        assert c.post("/api/auth/logout").status_code == 200
        assert c.get("/api/auth/me").status_code == 401

        # Invalid password -> 401
        bad_login = c.post(
            "/api/auth/login",
            json={"email": "alice@example.com", "password": "WrongPassword!"},
        )
        assert bad_login.status_code == 401

        # Valid login -> 200
        ok_login = c.post(
            "/api/auth/login",
            json={"email": "alice@example.com", "password": "Password123!", "remember_me": True},
        )
        assert ok_login.status_code == 200
        assert c.get("/api/auth/me").status_code == 200

        # Forgot & reset password
        fp = c.post("/api/auth/forgot-password", json={"email": "alice@example.com"})
        assert fp.status_code == 200
        reset_tok = fp.json()["reset_token_preview"]

        rp = c.post(
            "/api/auth/reset-password",
            json={
                "token": reset_tok,
                "new_password": "NewPassword456!",
                "confirm_password": "NewPassword456!",
            },
        )
        assert rp.status_code == 200
        # Sessions invalidated after password reset
        assert c.get("/api/auth/me").status_code == 401
        assert (
            c.post(
                "/api/auth/login",
                json={"email": "alice@example.com", "password": "NewPassword456!"},
            ).status_code
            == 200
        )


def test_rbac_customer_isolation_and_admin_privileges(app_instance):
    with TestClient(app_instance) as cust_a, TestClient(app_instance) as cust_b, TestClient(app_instance) as admin_c:
        _register_and_login(cust_a, "Cust A", "custa@example.com")
        _register_and_login(cust_b, "Cust B", "custb@example.com")
        _register_and_login(admin_c, "Admin", "admin@agentdesk.ai")

        # Customer A cannot access admin analytics or admin user list
        assert cust_a.get("/api/analytics").status_code == 403
        assert cust_a.get("/api/admin/users").status_code == 403
        assert cust_a.get("/api/agents/activity").status_code == 403

        # Customer A creates conversation & escalates ticket
        chat_a = cust_a.post(
            "/api/chat",
            json={"message": "Please escalate me to a human agent right now!"},
        )
        assert chat_a.status_code == 200
        conv_id = chat_a.json()["conversation"]["id"]
        ticket_id = chat_a.json()["ticket"]["ticket_id"]

        # Customer B cannot read or delete Customer A's conversation or ticket
        assert cust_b.get(f"/api/conversations/{conv_id}").status_code == 403
        assert cust_b.delete(f"/api/conversations/{conv_id}").status_code == 403
        assert cust_b.get(f"/api/tickets/{ticket_id}").status_code == 403
        assert cust_a.patch(f"/api/tickets/{ticket_id}", json={"status": "resolved"}).status_code == 403

        # Admin CAN view analytics, users, and update ticket status
        assert admin_c.get("/api/analytics").status_code == 200
        assert len(admin_c.get("/api/admin/users").json()) >= 3
        patch = admin_c.patch(
            f"/api/tickets/{ticket_id}",
            json={"status": "resolved", "resolution_notes": "Resolved by admin"},
        )
        assert patch.status_code == 200
        assert patch.json()["status"] == "resolved"


def test_billing_agent_routing_and_no_fake_refund_claim(client: TestClient):
    _register_and_login(client, "Admin", "admin@agentdesk.ai")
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
    _register_and_login(client, "Admin", "admin@agentdesk.ai")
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
    _register_and_login(client, "Admin", "admin@agentdesk.ai")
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
    _register_and_login(client, "Admin", "admin@agentdesk.ai")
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


def test_knowledge_base_search_and_admin_create(client: TestClient):
    search_res = client.post(
        "/api/knowledge-base/search",
        json={"query": "webhook 504 gateway timeout", "top_k": 3},
    )
    assert search_res.status_code == 200
    hits = search_res.json()
    assert len(hits) >= 1
    assert hits[0]["article"]["id"] == "KB-006"

    _register_and_login(client, "Admin", "admin@agentdesk.ai")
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
