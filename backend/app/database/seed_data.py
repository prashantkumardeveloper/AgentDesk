"""Realistic seed data for customers, mock billing records, KB articles, and initial tickets."""

from datetime import datetime, timedelta, timezone
from typing import Any, Dict, List


def _iso_days_ago(days: int, hours: int = 0) -> str:
    dt = datetime.now(timezone.utc) - timedelta(days=days, hours=hours)
    return dt.isoformat()


SEED_CUSTOMERS: List[Dict[str, Any]] = [
    {
        "customer_id": "CUST-101",
        "name": "Aarav Mehta",
        "email": "aarav.mehta@finpulse.io",
        "company": "FinPulse Labs",
        "plan": "Pro Plan",
        "subscription_status": "past_due",
        "billing_cycle": "monthly",
        "mrr": 99.0,
        "next_billing_date": "2026-12-20",
        "account_health": "warning",
        "recent_error": "PAYMENT_GATEWAY_TIMEOUT on card ending 4242",
    },
    {
        "customer_id": "CUST-102",
        "name": "Priya Sharma",
        "email": "priya.sharma@cloudscale.ai",
        "company": "CloudScale AI",
        "plan": "Enterprise Plan",
        "subscription_status": "active",
        "billing_cycle": "annual",
        "mrr": 499.0,
        "next_billing_date": "2027-06-01",
        "account_health": "degraded",
        "recent_error": "HTTP 429 API_RATE_LIMIT_EXCEEDED on /v2/events/ingest",
    },
    {
        "customer_id": "CUST-103",
        "name": "Liam Chen",
        "email": "liam.chen@novastudio.dev",
        "company": "Nova Studio",
        "plan": "Starter Plan",
        "subscription_status": "active",
        "billing_cycle": "monthly",
        "mrr": 29.0,
        "next_billing_date": "2027-01-05",
        "account_health": "healthy",
        "recent_error": None,
    },
    {
        "customer_id": "CUST-104",
        "name": "Sophia Patel",
        "email": "sophia.patel@vervecommerce.com",
        "company": "Verve Commerce",
        "plan": "Growth Plan",
        "subscription_status": "active",
        "billing_cycle": "monthly",
        "mrr": 199.0,
        "next_billing_date": "2026-12-28",
        "account_health": "warning",
        "recent_error": "WEBHOOK_DELIVERY_FAILED (504 Gateway Timeout on endpoint)",
    },
]

SEED_PAYMENTS: List[Dict[str, Any]] = [
    {
        "payment_id": "PAY-9001",
        "customer_id": "CUST-101",
        "amount": 99.0,
        "currency": "USD",
        "status": "failed",
        "method": "Visa •••• 4242",
        "date": "2026-12-14",
        "description": "Pro Plan Monthly Renewal (Mock Record)",
        "is_mock": True,
    },
    {
        "payment_id": "PAY-8842",
        "customer_id": "CUST-101",
        "amount": 99.0,
        "currency": "USD",
        "status": "paid",
        "method": "Visa •••• 4242",
        "date": "2026-11-14",
        "description": "Pro Plan Monthly Renewal (Mock Record)",
        "is_mock": True,
    },
    {
        "payment_id": "PAY-9015",
        "customer_id": "CUST-102",
        "amount": 5988.0,
        "currency": "USD",
        "status": "paid",
        "method": "Corporate ACH •••• 8810",
        "date": "2026-06-01",
        "description": "Enterprise Annual Subscription (Mock Record)",
        "is_mock": True,
    },
    {
        "payment_id": "PAY-9022",
        "customer_id": "CUST-103",
        "amount": 29.0,
        "currency": "USD",
        "status": "paid",
        "method": "Mastercard •••• 1190",
        "date": "2026-12-05",
        "description": "Starter Plan Monthly Renewal (Mock Record)",
        "is_mock": True,
    },
    {
        "payment_id": "PAY-9023",
        "customer_id": "CUST-103",
        "amount": 29.0,
        "currency": "USD",
        "status": "pending_review",
        "method": "Mastercard •••• 1190",
        "date": "2026-12-05",
        "description": "Duplicate authorization hold flagged for review (Mock Record)",
        "is_mock": True,
    },
    {
        "payment_id": "PAY-9030",
        "customer_id": "CUST-104",
        "amount": 199.0,
        "currency": "USD",
        "status": "paid",
        "method": "Amex •••• 3005",
        "date": "2026-11-28",
        "description": "Growth Plan Monthly Renewal (Mock Record)",
        "is_mock": True,
    },
]

SEED_INVOICES: List[Dict[str, Any]] = [
    {
        "invoice_id": "INV-2026-1201",
        "customer_id": "CUST-101",
        "amount": 99.0,
        "currency": "USD",
        "status": "unpaid",
        "issued_date": "2026-12-14",
        "due_date": "2026-12-21",
        "pdf_reference": "mock://invoices/INV-2026-1201.pdf",
        "is_mock": True,
    },
    {
        "invoice_id": "INV-2026-1101",
        "customer_id": "CUST-101",
        "amount": 99.0,
        "currency": "USD",
        "status": "paid",
        "issued_date": "2026-11-14",
        "due_date": "2026-11-21",
        "pdf_reference": "mock://invoices/INV-2026-1101.pdf",
        "is_mock": True,
    },
    {
        "invoice_id": "INV-2026-0602",
        "customer_id": "CUST-102",
        "amount": 5988.0,
        "currency": "USD",
        "status": "paid",
        "issued_date": "2026-06-01",
        "due_date": "2026-06-15",
        "pdf_reference": "mock://invoices/INV-2026-0602.pdf",
        "is_mock": True,
    },
    {
        "invoice_id": "INV-2026-1203",
        "customer_id": "CUST-103",
        "amount": 29.0,
        "currency": "USD",
        "status": "paid",
        "issued_date": "2026-12-05",
        "due_date": "2026-12-12",
        "pdf_reference": "mock://invoices/INV-2026-1203.pdf",
        "is_mock": True,
    },
    {
        "invoice_id": "INV-2026-1128",
        "customer_id": "CUST-104",
        "amount": 199.0,
        "currency": "USD",
        "status": "paid",
        "issued_date": "2026-11-28",
        "due_date": "2026-12-05",
        "pdf_reference": "mock://invoices/INV-2026-1128.pdf",
        "is_mock": True,
    },
]

SEED_KNOWLEDGE_BASE: List[Dict[str, Any]] = [
    {
        "id": "KB-001",
        "title": "Subscription Plans & Pricing Overview",
        "category": "faq",
        "content": (
            "AgentDesk offers four tiers: Starter ($29/mo for up to 2,500 AI resolutions), "
            "Pro ($99/mo for up to 15,000 resolutions + custom knowledge base), "
            "Growth ($199/mo for up to 50,000 resolutions + webhooks & analytics), and "
            "Enterprise ($499/mo billed annually with dedicated SLA, SSO/SAML, and unlimited seats). "
            "Annual billing provides a 17% discount compared to monthly plans."
        ),
        "tags": ["pricing", "plans", "starter", "pro", "enterprise", "subscription"],
        "updated_at": _iso_days_ago(5),
    },
    {
        "id": "KB-002",
        "title": "Refund Policy & Duplicate Charge Handling",
        "category": "billing",
        "content": (
            "Monthly plans are eligible for a full refund within 14 days of initial purchase if usage is under 500 messages. "
            "Duplicate authorization holds typically drop automatically within 3-5 business days. "
            "Confirmed duplicate captures or billing disputes require verification by our Billing Operations team via a human escalation ticket. "
            "AI agents never execute live monetary refunds directly for security and audit compliance."
        ),
        "tags": ["refund", "duplicate", "charge", "billing", "dispute", "policy"],
        "updated_at": _iso_days_ago(4),
    },
    {
        "id": "KB-003",
        "title": "How to Download PDF Invoices & Update Payment Methods",
        "category": "billing",
        "content": (
            "Administrators can download VAT/GST-compliant PDF invoices from Settings > Billing > Invoices. "
            "To retry a failed renewal payment, update your credit card or ACH mandate under Payment Methods and click 'Retry Invoice'. "
            "Accounts remain in a 7-day grace period when a renewal payment fails before workspace features are paused."
        ),
        "tags": ["invoice", "pdf", "payment", "card", "retry", "failed", "past_due"],
        "updated_at": _iso_days_ago(3),
    },
    {
        "id": "KB-004",
        "title": "Troubleshooting Login Issues, Password Reset & 2FA Recovery",
        "category": "technical",
        "content": (
            "If you cannot log in: 1) Clear browser cookies or test an incognito window to eliminate stale session tokens. "
            "2) Use 'Forgot Password' to receive a 15-minute reset link. "
            "3) For 2FA/TOTP lockouts, enter one of your 8-digit backup recovery codes. If recovery codes are lost, "
            "an account owner must escalate to Tier-2 Security Support for identity-verified MFA reset."
        ),
        "tags": ["login", "password", "2fa", "mfa", "locked", "authentication", "sign in"],
        "updated_at": _iso_days_ago(6),
    },
    {
        "id": "KB-005",
        "title": "Resolving HTTP 429 API Rate Limit Errors",
        "category": "technical",
        "content": (
            "HTTP 429 (API_RATE_LIMIT_EXCEEDED) occurs when burst traffic exceeds your plan quota: Starter (60 req/min), "
            "Pro (300 req/min), Growth (1,000 req/min), Enterprise (5,000 req/min). "
            "Implement exponential backoff respecting the 'Retry-After' header, batch ingestion events via /v2/events/batch, "
            "and check X-RateLimit-Remaining headers. Enterprise customers can request a temporary quota burst via support escalation."
        ),
        "tags": ["429", "rate limit", "api", "throttle", "quota", "backoff"],
        "updated_at": _iso_days_ago(2),
    },
    {
        "id": "KB-006",
        "title": "Fixing Webhook Delivery Failures & 504 Timeouts",
        "category": "technical",
        "content": (
            "AgentDesk expects webhook endpoints to respond with HTTP 2xx within 5 seconds. "
            "A 504 Gateway Timeout or WEBHOOK_DELIVERY_FAILED error usually means synchronous processing on your server took too long. "
            "Acknowledge receipt immediately with HTTP 202 and process payloads asynchronously via a queue. "
            "Verify HMAC-SHA256 signatures using the X-AgentDesk-Signature header."
        ),
        "tags": ["webhook", "504", "timeout", "hmac", "signature", "delivery"],
        "updated_at": _iso_days_ago(2),
    },
    {
        "id": "KB-007",
        "title": "Configuring Enterprise SSO (SAML 2.0 & OIDC)",
        "category": "technical",
        "content": (
            "Enterprise workspaces support Okta, Azure AD / Entra ID, and Google Workspace via SAML 2.0 or OIDC. "
            "Navigate to Settings > Security > Single Sign-On, upload your IdP Metadata XML, map the 'email' and 'role' attributes, "
            "and test with a non-owner account before enforcing SSO-only login."
        ),
        "tags": ["sso", "saml", "oidc", "okta", "azure", "enterprise", "login"],
        "updated_at": _iso_days_ago(7),
    },
    {
        "id": "KB-008",
        "title": "Supported LLM Providers & Demo Mode Behavior",
        "category": "faq",
        "content": (
            "AgentDesk uses a modular LLM provider abstraction supporting Google Gemini (gemini-2.5-flash) out of the box. "
            "When no live GEMINI_API_KEY is configured, AgentDesk enters transparent Demo Mode using deterministic routing heuristics "
            "and real tool execution against the workspace store—clearly labeled so teams can evaluate workflows safely offline."
        ),
        "tags": ["gemini", "llm", "demo mode", "ai", "model", "provider"],
        "updated_at": _iso_days_ago(1),
    },
    {
        "id": "KB-009",
        "title": "Data Privacy, SOC 2 Compliance & Encryption Standards",
        "category": "security",
        "content": (
            "All customer payloads are encrypted in transit using TLS 1.3 and at rest with AES-256. "
            "AgentDesk is SOC 2 Type II aligned, supports GDPR data export and deletion requests within 72 hours, "
            "and never trains foundation models on private customer support transcripts."
        ),
        "tags": ["security", "soc2", "gdpr", "encryption", "privacy", "compliance"],
        "updated_at": _iso_days_ago(8),
    },
    {
        "id": "KB-010",
        "title": "Service Level Agreement (SLA) & Support Hours",
        "category": "faq",
        "content": (
            "AI agents respond 24/7 in under 2 seconds. Human escalation tickets are triaged by our engineering and billing specialists: "
            "Urgent (15-minute response for Enterprise, 1 hour for Growth/Pro), High (4 hours), Medium (1 business day), Low (2 business days)."
        ),
        "tags": ["sla", "hours", "support", "response time", "escalation", "human"],
        "updated_at": _iso_days_ago(9),
    },
    {
        "id": "KB-011",
        "title": "Exporting Conversation Logs & Support Tickets",
        "category": "faq",
        "content": (
            "You can export conversation transcripts, agent routing traces, and ticket history in JSON or CSV via the REST API "
            "(/api/conversations and /api/tickets) or directly from the Admin Analytics dashboard."
        ),
        "tags": ["export", "csv", "json", "transcripts", "api", "logs"],
        "updated_at": _iso_days_ago(6),
    },
    {
        "id": "KB-012",
        "title": "SDK Quickstart & Workspace API Keys",
        "category": "technical",
        "content": (
            "Generate scoped workspace API keys under Settings > Developer > API Keys. "
            "Pass the key in the Authorization: Bearer <token> header. Rotate keys every 90 days and store them only in server-side environment variables."
        ),
        "tags": ["sdk", "api key", "bearer", "developer", "integration"],
        "updated_at": _iso_days_ago(4),
    },
]

SEED_CONVERSATIONS: List[Dict[str, Any]] = [
    {
        "id": "CONV-9001",
        "title": "Pro Plan failed invoice retry",
        "customer_id": "CUST-101",
        "customer_name": "Aarav Mehta",
        "customer_email": "aarav.mehta@finpulse.io",
        "status": "resolved",
        "active_agent": "billing",
        "escalated": False,
        "ticket_id": None,
        "message_count": 2,
        "created_at": _iso_days_ago(2, 4),
        "updated_at": _iso_days_ago(2, 3),
    },
    {
        "id": "CONV-9002",
        "title": "Enterprise API 429 burst quota",
        "customer_id": "CUST-102",
        "customer_name": "Priya Sharma",
        "customer_email": "priya.sharma@cloudscale.ai",
        "status": "escalated",
        "active_agent": "escalation",
        "escalated": True,
        "ticket_id": "TKT-1001",
        "message_count": 2,
        "created_at": _iso_days_ago(1, 6),
        "updated_at": _iso_days_ago(1, 5),
    },
    {
        "id": "CONV-9003",
        "title": "SOC 2 compliance & data residency",
        "customer_id": "CUST-104",
        "customer_name": "Sophia Patel",
        "customer_email": "sophia.patel@vervecommerce.com",
        "status": "resolved",
        "active_agent": "faq",
        "escalated": False,
        "ticket_id": None,
        "message_count": 2,
        "created_at": _iso_days_ago(0, 8),
        "updated_at": _iso_days_ago(0, 7),
    },
]

SEED_MESSAGES: List[Dict[str, Any]] = [
    {
        "id": "MSG-9001-1",
        "conversation_id": "CONV-9001",
        "role": "user",
        "content": "Why did my Pro Plan renewal fail yesterday?",
        "created_at": _iso_days_ago(2, 4),
    },
    {
        "id": "MSG-9001-2",
        "conversation_id": "CONV-9001",
        "role": "assistant",
        "content": (
            "I checked your mock billing profile (CUST-101). Payment PAY-9001 for $99.00 on Visa •••• 4242 failed due to "
            "`PAYMENT_GATEWAY_TIMEOUT`, leaving invoice INV-2026-1201 unpaid. Your account is in its 7-day grace period—please retry via Settings > Billing."
        ),
        "agent_type": "billing",
        "agent_name": "Billing Agent",
        "intent": "payment_failure_inquiry",
        "confidence": 0.94,
        "tool_calls": [
            {
                "tool_name": "check_payment_status",
                "arguments": {"customer_id": "CUST-101"},
                "result_summary": "Found failed mock payment PAY-9001 ($99.00)",
                "success": True,
                "duration_ms": 14.2,
            }
        ],
        "sources": [],
        "escalation_triggered": False,
        "llm_mode": "demo",
        "created_at": _iso_days_ago(2, 3),
    },
    {
        "id": "MSG-9002-1",
        "conversation_id": "CONV-9002",
        "role": "user",
        "content": "Our production ingestion pipeline is hitting HTTP 429 errors. Please escalate for an emergency burst increase.",
        "created_at": _iso_days_ago(1, 6),
    },
    {
        "id": "MSG-9002-2",
        "conversation_id": "CONV-9002",
        "role": "assistant",
        "content": (
            "I detected an Enterprise production rate-limit issue (`HTTP 429 API_RATE_LIMIT_EXCEEDED`) and escalated this directly to Tier-2 Human Support. "
            "Support ticket **TKT-1001** (Urgent priority) has been created with your account diagnostics."
        ),
        "agent_type": "escalation",
        "agent_name": "Human Escalation System",
        "intent": "emergency_quota_escalation",
        "confidence": 0.97,
        "tool_calls": [
            {
                "tool_name": "create_support_ticket",
                "arguments": {"customer_id": "CUST-102", "priority": "urgent"},
                "result_summary": "Created ticket TKT-1001 in Tier-2 Enterprise Queue",
                "success": True,
                "duration_ms": 18.5,
            }
        ],
        "sources": [],
        "escalation_triggered": True,
        "ticket_id": "TKT-1001",
        "llm_mode": "demo",
        "created_at": _iso_days_ago(1, 5),
    },
    {
        "id": "MSG-9003-1",
        "conversation_id": "CONV-9003",
        "role": "user",
        "content": "Is AgentDesk SOC 2 compliant and encrypted?",
        "created_at": _iso_days_ago(0, 8),
    },
    {
        "id": "MSG-9003-2",
        "conversation_id": "CONV-9003",
        "role": "assistant",
        "content": (
            "Yes. According to our security documentation (KB-009), AgentDesk encrypts all data in transit with TLS 1.3 and at rest with AES-256, "
            "is SOC 2 Type II aligned, and never trains foundation models on private customer transcripts."
        ),
        "agent_type": "faq",
        "agent_name": "FAQ Agent",
        "intent": "security_compliance_faq",
        "confidence": 0.92,
        "tool_calls": [
            {
                "tool_name": "search_faqs",
                "arguments": {"query": "SOC 2 compliance encryption"},
                "result_summary": "Matched KB-009 (score 0.89)",
                "success": True,
                "duration_ms": 9.4,
            }
        ],
        "sources": [
            {
                "article_id": "KB-009",
                "title": "Data Privacy, SOC 2 Compliance & Encryption Standards",
                "category": "security",
                "score": 0.89,
            }
        ],
        "escalation_triggered": False,
        "llm_mode": "demo",
        "created_at": _iso_days_ago(0, 7),
    },
]

SEED_TICKETS: List[Dict[str, Any]] = [
    {
        "ticket_id": "TKT-1001",
        "conversation_id": "CONV-9002",
        "customer_id": "CUST-102",
        "customer_name": "Priya Sharma",
        "customer_email": "priya.sharma@cloudscale.ai",
        "subject": "Enterprise API 429 Emergency Burst Quota",
        "summary": "Customer hitting HTTP 429 API_RATE_LIMIT_EXCEEDED on /v2/events/ingest in production. Requested temporary quota burst.",
        "priority": "urgent",
        "status": "in_progress",
        "assigned_queue": "Tier-2 Enterprise Engineering",
        "escalation_reason": "Production Enterprise API rate limit bottleneck requiring human quota override",
        "context_messages": [
            {
                "role": "user",
                "content": "Our production ingestion pipeline is hitting HTTP 429 errors. Please escalate for an emergency burst increase.",
            }
        ],
        "resolution_notes": "Assigned to on-call SRE to review burst ceiling.",
        "created_at": _iso_days_ago(1, 5),
        "updated_at": _iso_days_ago(0, 10),
    },
    {
        "ticket_id": "TKT-1002",
        "conversation_id": "CONV-9000-HIST",
        "customer_id": "CUST-103",
        "customer_name": "Liam Chen",
        "customer_email": "liam.chen@novastudio.dev",
        "subject": "Duplicate Authorization Hold Review (PAY-9023)",
        "summary": "Customer noticed two $29.00 entries on 2026-12-05 (PAY-9022 paid, PAY-9023 pending_review). Escalated for Billing Ops verification.",
        "priority": "high",
        "status": "open",
        "assigned_queue": "Billing Operations",
        "escalation_reason": "Monetary duplicate charge verification requires human billing specialist",
        "context_messages": [
            {
                "role": "user",
                "content": "I was charged twice for my Starter plan on December 5th. Please refund the duplicate.",
            }
        ],
        "resolution_notes": None,
        "created_at": _iso_days_ago(3, 2),
        "updated_at": _iso_days_ago(3, 2),
    },
    {
        "ticket_id": "TKT-1003",
        "conversation_id": "CONV-8995-HIST",
        "customer_id": "CUST-104",
        "customer_name": "Sophia Patel",
        "customer_email": "sophia.patel@vervecommerce.com",
        "subject": "Webhook 504 Timeout on Order Sync",
        "summary": "Growth workspace experiencing recurring 504 timeouts on webhook endpoint despite async queue advice.",
        "priority": "medium",
        "status": "resolved",
        "assigned_queue": "Tier-2 Technical Support",
        "escalation_reason": "Persistent webhook timeout across 3 troubleshooting turns",
        "context_messages": [
            {
                "role": "user",
                "content": "Our webhook endpoint is returning 504 errors intermittently.",
            }
        ],
        "resolution_notes": "Customer moved HMAC verification to background worker; delivery stabilized.",
        "created_at": _iso_days_ago(4, 1),
        "updated_at": _iso_days_ago(2, 6),
    },
]

SEED_ACTIVITY: List[Dict[str, Any]] = [
    {
        "id": "ACT-001",
        "conversation_id": "CONV-9001",
        "agent_type": "router",
        "agent_name": "Router Agent",
        "status": "completed",
        "action": "classified_intent",
        "summary": "Routed payment failure inquiry to Billing Agent (confidence 0.94)",
        "confidence": 0.94,
        "duration_ms": 18.0,
        "tool_calls": [],
        "timestamp": _iso_days_ago(2, 3),
    },
    {
        "id": "ACT-002",
        "conversation_id": "CONV-9001",
        "agent_type": "billing",
        "agent_name": "Billing Agent",
        "status": "completed",
        "action": "resolved_billing_query",
        "summary": "Checked mock payment PAY-9001 & invoice INV-2026-1201 for Aarav Mehta",
        "confidence": 0.94,
        "duration_ms": 31.5,
        "tool_calls": [],
        "timestamp": _iso_days_ago(2, 3),
    },
    {
        "id": "ACT-003",
        "conversation_id": "CONV-9002",
        "agent_type": "router",
        "agent_name": "Router Agent",
        "status": "completed",
        "action": "detected_escalation_intent",
        "summary": "Detected urgent production API 429 escalation request (confidence 0.97)",
        "confidence": 0.97,
        "duration_ms": 16.4,
        "tool_calls": [],
        "timestamp": _iso_days_ago(1, 5),
    },
    {
        "id": "ACT-004",
        "conversation_id": "CONV-9002",
        "agent_type": "escalation",
        "agent_name": "Human Escalation System",
        "status": "escalated",
        "action": "created_support_ticket",
        "summary": "Generated ticket TKT-1001 (Urgent) for Priya Sharma",
        "confidence": 0.97,
        "duration_ms": 24.8,
        "tool_calls": [],
        "timestamp": _iso_days_ago(1, 5),
    },
    {
        "id": "ACT-005",
        "conversation_id": "CONV-9003",
        "agent_type": "router",
        "agent_name": "Router Agent",
        "status": "completed",
        "action": "classified_intent",
        "summary": "Routed compliance question to FAQ Agent (confidence 0.92)",
        "confidence": 0.92,
        "duration_ms": 14.1,
        "tool_calls": [],
        "timestamp": _iso_days_ago(0, 7),
    },
    {
        "id": "ACT-006",
        "conversation_id": "CONV-9003",
        "agent_type": "faq",
        "agent_name": "FAQ Agent",
        "status": "completed",
        "action": "retrieved_kb_answer",
        "summary": "Retrieved KB-009 (SOC 2 Compliance) with relevance score 0.89",
        "confidence": 0.92,
        "duration_ms": 22.0,
        "tool_calls": [],
        "timestamp": _iso_days_ago(0, 7),
    },
]
