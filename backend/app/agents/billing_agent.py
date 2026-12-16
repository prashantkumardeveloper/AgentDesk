"""Billing Agent: Handles payments, invoices, subscriptions, and refund inquiries using mock tools."""

from __future__ import annotations

import json
from typing import List

from app.agents.base import AgentContext, AgentOutput, BaseSupportAgent
from app.models.schemas import AgentType, TicketPriority, ToolCallRecord

BILLING_SYSTEM_PROMPT = """You are the Billing Agent for AgentDesk.
Responsibilities:
- Inspect mock customer billing profiles, payment records, invoices, and subscription status using your tools.
- Answer billing, failed renewal, invoice, and refund policy questions clearly and empathetically.
- STRICT RULE: All billing records are mock/simulated. NEVER claim a real payment, charge, or refund has been processed.
- If a customer requests an actual refund execution or reports a duplicate charge dispute, explain the refund policy, summarize the mock payment record, and indicate that a Billing Operations human ticket is required."""


class BillingAgent(BaseSupportAgent):
    agent_type = AgentType.BILLING
    agent_name = "Billing Agent"
    role = "Payments, Invoices & Subscriptions"
    description = "Handles payment status, mock invoices, subscription status, and refund policy inquiries."
    system_prompt = BILLING_SYSTEM_PROMPT
    tool_names = [
        "get_customer_details",
        "check_payment_status",
        "get_invoices",
        "check_subscription_status",
    ]

    async def execute(self, ctx: AgentContext, intent: str, confidence: float) -> AgentOutput:
        tool_calls: List[ToolCallRecord] = []

        cust_res, tc1 = await self.toolbox.get_customer_details(ctx.customer_id)
        tool_calls.append(tc1)

        pay_res, tc2 = await self.toolbox.check_payment_status(ctx.customer_id)
        tool_calls.append(tc2)

        inv_res, tc3 = await self.toolbox.get_invoices(ctx.customer_id)
        tool_calls.append(tc3)

        sub_res, tc4 = await self.toolbox.check_subscription_status(ctx.customer_id)
        tool_calls.append(tc4)

        customer = cust_res.get("customer") or {}
        payments = pay_res.get("payments", [])
        invoices = inv_res.get("invoices", [])
        text = ctx.query.lower()

        wants_refund_action = any(
            phrase in text
            for phrase in ("refund", "money back", "chargeback", "charged twice", "duplicate charge")
        )
        has_pending_duplicate = any(p.get("status") == "pending_review" for p in payments)
        requires_escalation = wants_refund_action and (
            "please refund" in text
            or "issue a refund" in text
            or "give me a refund" in text
            or "duplicate" in text
            or has_pending_duplicate
        )

        used_live = False
        response_text = None
        if self.llm.is_live:
            tool_bundle = {
                "customer": customer,
                "payments": payments,
                "invoices": invoices,
                "subscription": sub_res,
                "note": "All records are mock data. Never claim a live refund or payment was processed.",
            }
            prompt = (
                f"User query: {ctx.query}\n"
                f"Tool outputs:\n{json.dumps(tool_bundle, indent=2)}\n"
                f"Requires human escalation for refund execution: {requires_escalation}\n"
                "Provide a concise, helpful response citing exact mock IDs (PAY-*, INV-*) and amounts."
            )
            response_text = await self.llm.generate_text(self.system_prompt, prompt, temperature=0.2)
            if response_text:
                used_live = True

        if not response_text:
            response_text = self._build_deterministic_reply(
                customer=customer,
                payments=payments,
                invoices=invoices,
                sub_res=sub_res,
                query_lower=text,
                requires_escalation=requires_escalation,
            )

        return AgentOutput(
            agent_type=self.agent_type,
            agent_name=self.agent_name,
            response_text=response_text,
            intent=intent,
            confidence=confidence,
            tool_calls=tool_calls,
            requires_escalation=requires_escalation,
            escalation_priority=TicketPriority.HIGH if requires_escalation else TicketPriority.MEDIUM,
            escalation_reason=(
                "Refund / duplicate charge verification requires Billing Operations human approval (AI agents do not execute monetary refunds)."
                if requires_escalation
                else None
            ),
            used_live_llm=used_live,
        )

    def _build_deterministic_reply(
        self,
        customer: dict,
        payments: list,
        invoices: list,
        sub_res: dict,
        query_lower: str,
        requires_escalation: bool,
    ) -> str:
        if not customer:
            return (
                "I could not locate a billing profile for your customer ID. "
                "Please select a valid customer profile or share your account email so I can check your mock billing records."
            )

        name = customer.get("name", "Customer")
        plan = sub_res.get("plan", customer.get("plan", "Unknown Plan"))
        sub_status = sub_res.get("status", customer.get("subscription_status", "unknown"))
        next_date = sub_res.get("next_billing_date", "N/A")

        lines = [
            f"Hi {name}, I reviewed your mock billing records for **{customer['customer_id']}** ({plan}, status: `{sub_status}`):"
        ]

        failed_payments = [p for p in payments if p.get("status") == "failed"]
        pending_payments = [p for p in payments if p.get("status") == "pending_review"]
        unpaid_invoices = [i for i in invoices if i.get("status") == "unpaid"]

        if failed_payments:
            fp = failed_payments[0]
            lines.append(
                f"- **Payment Alert:** Mock payment `{fp['payment_id']}` (${fp['amount']:.2f} via {fp['method']} on {fp['date']}) has status **`failed`**"
                + (f" (`{customer['recent_error']}`)." if customer.get("recent_error") else ".")
            )
            if unpaid_invoices:
                inv = unpaid_invoices[0]
                lines.append(
                    f"- **Open Invoice:** `{inv['invoice_id']}` (${inv['amount']:.2f}, due {inv['due_date']}). "
                    "Your workspace remains in a 7-day grace period—please update your payment method in **Settings > Billing** to retry."
                )
        elif pending_payments:
            pp = pending_payments[0]
            lines.append(
                f"- **Pending Review:** Mock payment `{pp['payment_id']}` (${pp['amount']:.2f} on {pp['date']}) is flagged **`pending_review`** ({pp['description']})."
            )
        elif payments and "invoice" not in query_lower:
            lp = payments[0]
            lines.append(
                f"- **Latest Payment:** Mock payment `{lp['payment_id']}` for ${lp['amount']:.2f} via {lp['method']} on {lp['date']} is **`{lp['status']}`**."
            )

        if "invoice" in query_lower and invoices:
            inv_lines = [
                f"- **{inv['invoice_id']}**: ${inv['amount']:.2f} {inv['currency']} — `{inv['status']}` (issued {inv['issued_date']}, ref: `{inv['pdf_reference']}`)"
                for inv in invoices[:3]
            ]
            lines.append("**Mock Invoices:**\n" + "\n".join(inv_lines))

        if "subscription" in query_lower or "plan" in query_lower or not (failed_payments or pending_payments or "invoice" in query_lower):
            lines.append(f"- **Subscription:** {plan} ({sub_res.get('billing_cycle', 'monthly')}, ${sub_res.get('mrr', 0):.2f}/mo), next billing date `{next_date}`.")

        if "refund" in query_lower or "duplicate" in query_lower:
            lines.append(
                "\n**Refund Policy Note:** Monthly plans are eligible within 14 days (<500 messages). "
                "*Note: AgentDesk operates on mock billing records and never processes live financial refunds directly.*"
            )
            if requires_escalation:
                lines.append("I am handing this over to our **Human Escalation System** so Billing Operations can verify and process any eligible adjustment.")

        return "\n".join(lines)
