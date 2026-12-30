"""Human Escalation System: Creates tickets with conversation context and marks conversations escalated."""

from __future__ import annotations

from typing import List, Optional

from app.agents.base import AgentContext, AgentOutput, BaseSupportAgent
from app.models.schemas import AgentType, TicketPriority, ToolCallRecord

ESCALATION_SYSTEM_PROMPT = """You are the Human Escalation System for AgentDesk.
Responsibilities:
- Detect and handle queries requiring human intervention (disputes, refunds, security, persistent failures, explicit human requests).
- Assign appropriate priority (urgent, high, medium, low) and routing queue.
- Create a structured Support Ticket preserving conversation context.
- Communicate ticket ID, queue assignment, and expected SLA clearly to the customer."""


class EscalationAgent(BaseSupportAgent):
    agent_type = AgentType.ESCALATION
    agent_name = "Human Escalation System"
    role = "Ticket Creation & Human Handoff"
    description = "Escalates unresolved or sensitive issues, generates unique support tickets with full context, and notifies the customer."
    system_prompt = ESCALATION_SYSTEM_PROMPT
    tool_names = ["create_support_ticket", "escalate_conversation"]

    def _select_queue(self, reason: str, query: str) -> str:
        combined = f"{reason} {query}".lower()
        if any(w in combined for w in ("refund", "billing", "duplicate", "charge", "invoice", "payment")):
            return "Billing Operations"
        if any(w in combined for w in ("security", "breach", "hacked", "2fa", "mfa", "gdpr")):
            return "Tier-2 Security Support"
        if any(w in combined for w in ("429", "api", "webhook", "504", "enterprise", "outage")):
            return "Tier-2 Enterprise Engineering"
        return "Tier-2 Human Support"

    async def execute(
        self,
        ctx: AgentContext,
        intent: str,
        confidence: float,
        priority: TicketPriority = TicketPriority.HIGH,
        reason: Optional[str] = None,
        specialist_notes: Optional[str] = None,
    ) -> AgentOutput:
        tool_calls: List[ToolCallRecord] = []
        escalation_reason = reason or "Customer query requires human specialist review"
        queue = self._select_queue(escalation_reason, ctx.query)

        subject = ctx.query.strip().split("\n")[0][:90]
        if len(subject) < 8:
            subject = f"Escalated Support Request ({ctx.customer_id})"

        summary_parts = [f"Customer query: {ctx.query}", f"Escalation reason: {escalation_reason}"]
        if specialist_notes:
            summary_parts.append(f"AI Specialist findings: {specialist_notes[:500]}")
        summary = "\n".join(summary_parts)

        context_messages = list(ctx.history) + [{"role": "user", "content": ctx.query}]

        ticket, tc1 = await self.toolbox.create_support_ticket(
            customer_id=ctx.customer_id,
            conversation_id=ctx.conversation_id,
            subject=subject,
            summary=summary,
            priority=priority,
            escalation_reason=escalation_reason,
            context_messages=context_messages,
            assigned_queue=queue,
            owner_user_id=ctx.owner_user_id,
        )
        tool_calls.append(tc1)

        _, tc2 = await self.toolbox.escalate_conversation(
            conversation_id=ctx.conversation_id,
            ticket_id=ticket.ticket_id,
            reason=escalation_reason,
        )
        tool_calls.append(tc2)

        sla_map = {
            TicketPriority.URGENT: "15 minutes – 1 hour",
            TicketPriority.HIGH: "under 4 hours",
            TicketPriority.MEDIUM: "1 business day",
            TicketPriority.LOW: "2 business days",
        }
        sla_window = sla_map.get(priority, "under 4 hours")

        used_live = False
        response_text = None
        if self.llm.is_live:
            prompt = (
                f"Write a brief, reassuring escalation confirmation for customer {ticket.customer_name}.\n"
                f"Ticket ID: {ticket.ticket_id}\n"
                f"Priority: {priority.value}\n"
                f"Assigned Queue: {queue}\n"
                f"Expected SLA: {sla_window}\n"
                f"Reason: {escalation_reason}"
            )
            response_text = await self.llm.generate_text(self.system_prompt, prompt, temperature=0.2)
            if response_text and ticket.ticket_id in response_text:
                used_live = True
            else:
                response_text = None

        if not response_text:
            prefix = f"{specialist_notes}\n\n---\n" if specialist_notes else ""
            response_text = (
                f"{prefix}I have escalated your request to **{queue}** and generated support ticket **{ticket.ticket_id}**.\n"
                f"- **Priority:** `{priority.value.upper()}`\n"
                f"- **Status:** `open` (full conversation context attached)\n"
                f"- **Expected Human Response:** {sla_window}\n\n"
                "You can track live updates anytime on the **Support Tickets** page."
            )

        return AgentOutput(
            agent_type=self.agent_type,
            agent_name=self.agent_name,
            response_text=response_text,
            intent=intent,
            confidence=confidence,
            tool_calls=tool_calls,
            requires_escalation=True,
            escalation_priority=priority,
            escalation_reason=escalation_reason,
            ticket=ticket,
            used_live_llm=used_live,
        )
