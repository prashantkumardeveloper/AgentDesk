"""Technical Support Agent: Runs account diagnostics and retrieves technical KB runbooks."""

from __future__ import annotations

import json
from typing import List

from app.agents.base import AgentContext, AgentOutput, BaseSupportAgent
from app.models.schemas import AgentType, KnowledgeSourceRef, TicketPriority, ToolCallRecord

TECHNICAL_SYSTEM_PROMPT = """You are the Technical Support Agent for AgentDesk.
Responsibilities:
- Run account diagnostics and inspect recent technical errors on the customer's workspace.
- Search technical Knowledge Base runbooks for login/2FA, HTTP 429 rate limits, webhook 504 timeouts, SSO/SAML, and SDK authentication.
- Provide clear, numbered troubleshooting steps grounded in diagnostic results and KB citations.
- Recommend escalation if the customer reports a critical production outage or MFA lockout requiring Tier-2 intervention."""


class TechnicalSupportAgent(BaseSupportAgent):
    agent_type = AgentType.TECHNICAL
    agent_name = "Technical Support Agent"
    role = "Diagnostics & Troubleshooting"
    description = "Troubleshoots login, 2FA, API rate limits, webhooks, SSO, and application errors using diagnostics and KB runbooks."
    system_prompt = TECHNICAL_SYSTEM_PROMPT
    tool_names = [
        "get_customer_details",
        "run_account_diagnostics",
        "search_technical_kb",
    ]

    async def execute(self, ctx: AgentContext, intent: str, confidence: float) -> AgentOutput:
        tool_calls: List[ToolCallRecord] = []

        cust_res, tc1 = await self.toolbox.get_customer_details(ctx.customer_id)
        tool_calls.append(tc1)

        diag_res, tc2 = await self.toolbox.run_account_diagnostics(ctx.customer_id)
        tool_calls.append(tc2)

        # Enrich KB search query with recent diagnostic error if relevant
        search_query = ctx.query
        if diag_res.get("recent_error"):
            search_query = f"{ctx.query} {diag_res['recent_error']}"
        kb_res, tc3 = await self.toolbox.search_technical_kb(search_query, top_k=3)
        tool_calls.append(tc3)

        matches = kb_res.get("matches", [])
        sources = [
            KnowledgeSourceRef(
                article_id=m.article.id,
                title=m.article.title,
                category=m.article.category,
                score=m.score,
            )
            for m in matches
        ]

        customer = cust_res.get("customer") or {}
        text = ctx.query.lower()
        requires_escalation = any(
            phrase in text
            for phrase in ("lost backup codes", "locked out completely", "production down", "burst increase")
        )

        used_live = False
        response_text = None
        if self.llm.is_live:
            context_bundle = {
                "customer": customer,
                "diagnostics": diag_res,
                "kb_runbooks": [
                    {"id": m.article.id, "title": m.article.title, "content": m.article.content, "score": m.score}
                    for m in matches
                ],
            }
            prompt = (
                f"User technical issue: {ctx.query}\n"
                f"Diagnostics & Runbooks:\n{json.dumps(context_bundle, indent=2)}\n"
                "Provide actionable troubleshooting steps citing KB article IDs."
            )
            response_text = await self.llm.generate_text(self.system_prompt, prompt, temperature=0.2)
            if response_text:
                used_live = True

        if not response_text:
            response_text = self._build_deterministic_reply(customer, diag_res, matches, requires_escalation)

        return AgentOutput(
            agent_type=self.agent_type,
            agent_name=self.agent_name,
            response_text=response_text,
            intent=intent,
            confidence=confidence,
            tool_calls=tool_calls,
            sources=sources,
            requires_escalation=requires_escalation,
            escalation_priority=TicketPriority.HIGH if requires_escalation else TicketPriority.MEDIUM,
            escalation_reason=(
                "Technical issue requires Tier-2 Engineering / Security override."
                if requires_escalation
                else None
            ),
            used_live_llm=used_live,
        )

    def _build_deterministic_reply(
        self,
        customer: dict,
        diag_res: dict,
        matches: list,
        requires_escalation: bool,
    ) -> str:
        name = customer.get("name", "there")
        health = diag_res.get("account_health", "healthy")
        recent_err = diag_res.get("recent_error")

        lines = [f"Hi {name}, I ran workspace diagnostics for **{diag_res.get('customer_id', 'your account')}**:"]
        lines.append(
            f"- **Account Health:** `{health}` | API Gateway: `{diag_res.get('api_gateway_status', 'operational')}` | Auth Service: `{diag_res.get('auth_service_status', 'operational')}`"
        )
        if recent_err:
            lines.append(f"- **Detected Recent Signal:** `{recent_err}`")

        if matches:
            top = matches[0].article
            lines.append(f"\n**Recommended Runbook ({top.id} — {top.title}):**")
            lines.append(top.content)
            if len(matches) > 1:
                sec = matches[1].article
                lines.append(f"\n*Related reference: {sec.id} ({sec.title})*")
        else:
            lines.append(
                "\nI couldn't find an exact runbook match for that specific symptom. "
                "Please share the exact HTTP status code, timestamp, or request ID—or ask to **escalate to a human engineer**."
            )

        if requires_escalation:
            lines.append("\nBecause this requires a manual override or account-level intervention, I am creating a Tier-2 support ticket now.")

        return "\n".join(lines)
