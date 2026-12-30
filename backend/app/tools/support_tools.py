"""Specialized support tools invoked by Billing, Technical, FAQ, and Escalation agents."""

from __future__ import annotations

import time
from typing import Any, Dict, List, Optional

from app.database.repository import DatabaseRepository
from app.models.schemas import (
    SupportTicketModel,
    TicketPriority,
    TicketStatus,
    ToolCallRecord,
    utc_now,
)
from app.services.knowledge_service import KnowledgeService


class SupportToolbox:
    """Encapsulates all domain tools with execution timing and audit records."""

    def __init__(self, repo: DatabaseRepository, kb: KnowledgeService) -> None:
        self._repo = repo
        self._kb = kb

    async def get_customer_details(self, customer_id_or_email: str) -> tuple[Dict[str, Any], ToolCallRecord]:
        start = time.perf_counter()
        customer = await self._repo.get_customer(customer_id_or_email)
        elapsed = round((time.perf_counter() - start) * 1000, 2)
        if not customer:
            record = ToolCallRecord(
                tool_name="get_customer_details",
                arguments={"customer_id": customer_id_or_email},
                result_summary="Customer record not found",
                success=False,
                duration_ms=elapsed,
            )
            return {"found": False, "customer": None}, record

        record = ToolCallRecord(
            tool_name="get_customer_details",
            arguments={"customer_id": customer["customer_id"]},
            result_summary=f"Loaded {customer['name']} ({customer['plan']}, status={customer['subscription_status']})",
            data={"plan": customer["plan"], "subscription_status": customer["subscription_status"]},
            success=True,
            duration_ms=elapsed,
        )
        return {"found": True, "customer": customer}, record

    async def check_payment_status(
        self,
        customer_id: str,
        payment_id: Optional[str] = None,
    ) -> tuple[Dict[str, Any], ToolCallRecord]:
        start = time.perf_counter()
        payments = await self._repo.list_collection("payments", filters={"customer_id": customer_id})
        if payment_id:
            payments = [p for p in payments if p["payment_id"].lower() == payment_id.lower()]
        elapsed = round((time.perf_counter() - start) * 1000, 2)

        latest = payments[0] if payments else None
        summary = (
            f"Found {len(payments)} mock payment record(s); latest={latest['payment_id']} ({latest['status']}, ${latest['amount']})"
            if latest
            else "No mock payment records found for customer"
        )
        record = ToolCallRecord(
            tool_name="check_payment_status",
            arguments={"customer_id": customer_id, "payment_id": payment_id},
            result_summary=summary,
            data={"count": len(payments), "latest": latest, "is_mock": True},
            success=True,
            duration_ms=elapsed,
        )
        return {"payments": payments, "is_mock": True}, record

    async def get_invoices(self, customer_id: str) -> tuple[Dict[str, Any], ToolCallRecord]:
        start = time.perf_counter()
        invoices = await self._repo.list_collection("invoices", filters={"customer_id": customer_id})
        elapsed = round((time.perf_counter() - start) * 1000, 2)
        summary = (
            f"Retrieved {len(invoices)} mock invoice(s): "
            + ", ".join(f"{inv['invoice_id']} ({inv['status']})" for inv in invoices[:3])
            if invoices
            else "No mock invoices found"
        )
        record = ToolCallRecord(
            tool_name="get_invoices",
            arguments={"customer_id": customer_id},
            result_summary=summary,
            data={"count": len(invoices), "is_mock": True},
            success=True,
            duration_ms=elapsed,
        )
        return {"invoices": invoices, "is_mock": True}, record

    async def check_subscription_status(self, customer_id: str) -> tuple[Dict[str, Any], ToolCallRecord]:
        start = time.perf_counter()
        customer = await self._repo.get_customer(customer_id)
        elapsed = round((time.perf_counter() - start) * 1000, 2)
        if not customer:
            record = ToolCallRecord(
                tool_name="check_subscription_status",
                arguments={"customer_id": customer_id},
                result_summary="Subscription record not found",
                success=False,
                duration_ms=elapsed,
            )
            return {"found": False}, record

        sub_info = {
            "customer_id": customer["customer_id"],
            "plan": customer["plan"],
            "status": customer["subscription_status"],
            "billing_cycle": customer["billing_cycle"],
            "mrr": customer["mrr"],
            "next_billing_date": customer["next_billing_date"],
            "is_mock": True,
        }
        record = ToolCallRecord(
            tool_name="check_subscription_status",
            arguments={"customer_id": customer_id},
            result_summary=f"{sub_info['plan']} is {sub_info['status']} (${sub_info['mrr']}/{sub_info['billing_cycle']})",
            data=sub_info,
            success=True,
            duration_ms=elapsed,
        )
        return sub_info, record

    async def search_faqs(
        self,
        query: str,
        category: Optional[str] = None,
        top_k: int = 3,
    ) -> tuple[Dict[str, Any], ToolCallRecord]:
        start = time.perf_counter()
        matches = await self._kb.search(query=query, category=category, top_k=top_k)
        elapsed = round((time.perf_counter() - start) * 1000, 2)
        top_summary = (
            f"Matched {matches[0].article.id} ({matches[0].article.title}, score={matches[0].score})"
            if matches
            else "No relevant FAQ documents matched"
        )
        record = ToolCallRecord(
            tool_name="search_faqs",
            arguments={"query": query, "category": category},
            result_summary=top_summary,
            data={"match_count": len(matches)},
            success=True,
            duration_ms=elapsed,
        )
        return {"matches": matches}, record

    async def search_technical_kb(self, query: str, top_k: int = 3) -> tuple[Dict[str, Any], ToolCallRecord]:
        start = time.perf_counter()
        matches = await self._kb.search(query=query, category="technical", top_k=top_k)
        if not matches:
            matches = await self._kb.search(query=query, category=None, top_k=top_k)
        elapsed = round((time.perf_counter() - start) * 1000, 2)
        summary = (
            f"Found {len(matches)} technical runbook(s); top={matches[0].article.id} (score={matches[0].score})"
            if matches
            else "No matching technical runbooks found"
        )
        record = ToolCallRecord(
            tool_name="search_technical_kb",
            arguments={"query": query},
            result_summary=summary,
            data={"match_count": len(matches)},
            success=True,
            duration_ms=elapsed,
        )
        return {"matches": matches}, record

    async def run_account_diagnostics(self, customer_id: str) -> tuple[Dict[str, Any], ToolCallRecord]:
        start = time.perf_counter()
        customer = await self._repo.get_customer(customer_id)
        elapsed = round((time.perf_counter() - start) * 1000, 2)
        if not customer:
            record = ToolCallRecord(
                tool_name="run_account_diagnostics",
                arguments={"customer_id": customer_id},
                result_summary="Diagnostics unavailable: customer not found",
                success=False,
                duration_ms=elapsed,
            )
            return {"found": False}, record

        diagnostics = {
            "customer_id": customer["customer_id"],
            "account_health": customer.get("account_health", "healthy"),
            "recent_error": customer.get("recent_error"),
            "api_gateway_status": "operational",
            "auth_service_status": "operational",
            "is_mock": True,
        }
        summary = (
            f"Health={diagnostics['account_health']}; recent_error={diagnostics['recent_error'] or 'None'}"
        )
        record = ToolCallRecord(
            tool_name="run_account_diagnostics",
            arguments={"customer_id": customer_id},
            result_summary=summary,
            data=diagnostics,
            success=True,
            duration_ms=elapsed,
        )
        return diagnostics, record

    async def create_support_ticket(
        self,
        customer_id: str,
        conversation_id: str,
        subject: str,
        summary: str,
        priority: TicketPriority,
        escalation_reason: str,
        context_messages: List[Dict[str, str]],
        assigned_queue: str = "Tier-2 Human Support",
        owner_user_id: Optional[str] = None,
    ) -> tuple[SupportTicketModel, ToolCallRecord]:
        start = time.perf_counter()
        customer = await self._repo.get_customer(customer_id)
        ticket_id = await self._repo.next_ticket_id()
        now = utc_now()

        ticket = SupportTicketModel(
            ticket_id=ticket_id,
            conversation_id=conversation_id,
            owner_user_id=owner_user_id,
            customer_id=customer["customer_id"] if customer else customer_id,
            customer_name=customer["name"] if customer else "Guest Customer",
            customer_email=customer["email"] if customer else "guest@example.com",
            subject=subject[:180],
            summary=summary,
            priority=priority,
            status=TicketStatus.OPEN,
            assigned_queue=assigned_queue,
            escalation_reason=escalation_reason,
            context_messages=context_messages[-10:],
            created_at=now,
            updated_at=now,
        )
        await self._repo.insert_one("tickets", ticket.model_dump())
        elapsed = round((time.perf_counter() - start) * 1000, 2)

        record = ToolCallRecord(
            tool_name="create_support_ticket",
            arguments={"customer_id": ticket.customer_id, "priority": priority.value},
            result_summary=f"Created ticket {ticket.ticket_id} ({priority.value}) -> {assigned_queue}",
            data={"ticket_id": ticket.ticket_id, "priority": priority.value},
            success=True,
            duration_ms=elapsed,
        )
        return ticket, record

    async def escalate_conversation(
        self,
        conversation_id: str,
        ticket_id: str,
        reason: str,
    ) -> tuple[Dict[str, Any], ToolCallRecord]:
        start = time.perf_counter()
        updated = await self._repo.update_one(
            "conversations",
            "id",
            conversation_id,
            {
                "status": "escalated",
                "active_agent": "escalation",
                "escalated": True,
                "ticket_id": ticket_id,
                "updated_at": utc_now(),
            },
        )
        elapsed = round((time.perf_counter() - start) * 1000, 2)
        record = ToolCallRecord(
            tool_name="escalate_conversation",
            arguments={"conversation_id": conversation_id, "ticket_id": ticket_id},
            result_summary=f"Marked conversation {conversation_id} escalated (ticket {ticket_id})",
            data={"escalated": True, "reason": reason},
            success=updated is not None,
            duration_ms=elapsed,
        )
        return {"escalated": updated is not None, "ticket_id": ticket_id}, record
