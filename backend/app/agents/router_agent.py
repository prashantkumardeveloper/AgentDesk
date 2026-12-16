"""Router Agent: Classifies customer intent, detects escalation signals, and routes to specialists."""

from __future__ import annotations

import json
from typing import Dict, List, Tuple

from app.agents.base import AgentContext, BaseSupportAgent
from app.models.schemas import AgentType, RoutingDecision, TicketPriority

ROUTER_SYSTEM_PROMPT = """You are the central Router Agent for AgentDesk, a multi-agent AI customer support platform.
Your job is to:
1. Analyze the customer's latest message and recent conversation history.
2. Classify the primary intent accurately.
3. Select exactly one target agent:
   - "billing": failed payments, invoices, subscription status, card updates, charges, refund questions.
   - "technical": login/2FA issues, API 429 rate limits, webhook 504 timeouts, SSO/SAML, SDK/integration errors.
   - "faq": general product questions, pricing plan comparison, SLA hours, security/SOC2/GDPR, data export, how-to info.
   - "escalation": explicit request for a human agent, legal/security threat, severe outage/emergency, or unresolved anger.
4. Set requires_escalation=true if human intervention is strictly required immediately or alongside billing/technical checks.
Respond strictly in JSON with keys: target_agent, intent, confidence, reasoning, requires_escalation, escalation_priority, escalation_reason."""


ESCALATION_TRIGGERS = (
    "human agent",
    "speak to a human",
    "talk to a human",
    "real person",
    "representative",
    "supervisor",
    "manager",
    "escalate",
    "create a ticket",
    "open a ticket",
    "legal",
    "lawsuit",
    "gdpr deletion",
    "security breach",
    "hacked",
    "unauthorized access",
    "unacceptable",
    "emergency",
    "outage",
)

BILLING_KEYWORDS: Dict[str, float] = {
    "refund": 3.0,
    "invoice": 3.0,
    "invoices": 3.0,
    "payment": 2.8,
    "paid": 2.0,
    "failed": 2.0,
    "charge": 2.6,
    "charged": 2.8,
    "duplicate": 2.5,
    "card": 2.2,
    "visa": 2.0,
    "mastercard": 2.0,
    "subscription": 2.5,
    "past_due": 3.0,
    "past due": 3.0,
    "billing": 2.8,
    "renewal": 2.4,
    "cancel": 2.2,
    "receipt": 2.4,
    "mrr": 2.0,
}

TECHNICAL_KEYWORDS: Dict[str, float] = {
    "429": 3.5,
    "504": 3.5,
    "500": 3.0,
    "rate limit": 3.2,
    "webhook": 3.2,
    "timeout": 2.8,
    "login": 2.8,
    "log in": 2.8,
    "password": 2.8,
    "2fa": 3.2,
    "mfa": 3.2,
    "locked": 2.6,
    "sso": 3.0,
    "saml": 3.2,
    "oidc": 3.0,
    "api": 2.3,
    "sdk": 2.5,
    "error": 2.2,
    "bug": 2.5,
    "crash": 2.6,
    "troubleshoot": 2.8,
    "token": 2.0,
    "gateway": 2.2,
    "signature": 2.0,
}

FAQ_KEYWORDS: Dict[str, float] = {
    "pricing": 3.0,
    "plans": 2.8,
    "how much": 2.8,
    "cost": 2.5,
    "soc 2": 3.2,
    "soc2": 3.2,
    "compliance": 2.8,
    "gdpr": 2.8,
    "encrypted": 2.5,
    "encryption": 2.5,
    "sla": 3.0,
    "support hours": 3.0,
    "hours": 2.0,
    "export": 2.5,
    "demo mode": 3.0,
    "gemini": 2.5,
    "what is": 2.0,
    "overview": 2.2,
    "privacy": 2.4,
}


class RouterAgent(BaseSupportAgent):
    agent_type = AgentType.ROUTER
    agent_name = "Router Agent"
    role = "Intent Classifier & Orchestrator"
    description = "Understands incoming customer queries, classifies intent, detects escalation signals, and routes to specialized agents."
    system_prompt = ROUTER_SYSTEM_PROMPT
    tool_names = ["intent_classifier", "escalation_detector", "context_router"]

    async def route(self, ctx: AgentContext) -> tuple[RoutingDecision, bool]:
        """Classify intent using Gemini when live, falling back to deterministic multi-signal routing."""
        if self.llm.is_live:
            history_preview = json.dumps(ctx.history[-4:])
            prompt = (
                f"Customer ID: {ctx.customer_id}\n"
                f"Recent history: {history_preview}\n"
                f"Latest message: {ctx.query}\n"
                "Classify this message now."
            )
            parsed = await self.llm.generate_json(self.system_prompt, prompt, temperature=0.1)
            if parsed and parsed.get("target_agent") in {a.value for a in AgentType if a != AgentType.ROUTER}:
                try:
                    decision = RoutingDecision(
                        target_agent=AgentType(parsed["target_agent"]),
                        intent=str(parsed.get("intent", "general_support")),
                        confidence=min(1.0, max(0.0, float(parsed.get("confidence", 0.9)))),
                        reasoning=str(parsed.get("reasoning", "Classified by Gemini Router Agent")),
                        requires_escalation=bool(parsed.get("requires_escalation", False)),
                        escalation_priority=TicketPriority(parsed.get("escalation_priority", "medium")),
                        escalation_reason=parsed.get("escalation_reason"),
                    )
                    return decision, True
                except Exception:
                    pass

        return self._deterministic_route(ctx), False

    def _deterministic_route(self, ctx: AgentContext) -> RoutingDecision:
        text = ctx.query.lower().strip()

        # 1. Check immediate escalation triggers
        matched_escalation = [kw for kw in ESCALATION_TRIGGERS if kw in text]
        if matched_escalation:
            is_urgent = any(w in text for w in ("emergency", "outage", "breach", "hacked", "lawsuit", "production"))
            priority = TicketPriority.URGENT if is_urgent else TicketPriority.HIGH
            return RoutingDecision(
                target_agent=AgentType.ESCALATION,
                intent="explicit_human_escalation",
                confidence=0.96,
                reasoning=f"Detected explicit escalation signal(s): {', '.join(matched_escalation[:3])}.",
                requires_escalation=True,
                escalation_priority=priority,
                escalation_reason=f"Customer query matched escalation trigger: {', '.join(matched_escalation[:3])}",
            )

        # 2. Score domain specialists
        def score_map(weights: Dict[str, float]) -> Tuple[float, List[str]]:
            total = 0.0
            hits: List[str] = []
            for kw, weight in weights.items():
                if kw in text:
                    total += weight
                    hits.append(kw)
            return total, hits

        b_score, b_hits = score_map(BILLING_KEYWORDS)
        t_score, t_hits = score_map(TECHNICAL_KEYWORDS)
        f_score, f_hits = score_map(FAQ_KEYWORDS)

        # Distinguish general pricing FAQ vs account-specific billing
        if "pricing" in text or "plans" in text or "how much" in text:
            if not any(w in text for w in ("my invoice", "my payment", "refund", "charged", "failed", "past due")):
                f_score += 2.5

        # Repeated conversation frustration check
        user_turns = [m for m in ctx.history if m.get("role") == "user"]
        still_broken = any(w in text for w in ("still not working", "still broken", "still failing", "did not work", "doesn't work"))
        if len(user_turns) >= 2 and still_broken:
            return RoutingDecision(
                target_agent=AgentType.ESCALATION,
                intent="unresolved_multi_turn_escalation",
                confidence=0.91,
                reasoning="Issue persisted across multiple turns; escalating to human specialist.",
                requires_escalation=True,
                escalation_priority=TicketPriority.HIGH,
                escalation_reason="Customer reported unresolved issue after prior troubleshooting turns",
            )

        scores = [
            (AgentType.BILLING, b_score, b_hits, "billing_and_payments"),
            (AgentType.TECHNICAL, t_score, t_hits, "technical_troubleshooting"),
            (AgentType.FAQ, f_score, f_hits, "knowledge_base_faq"),
        ]
        scores.sort(key=lambda item: item[1], reverse=True)
        best_agent, best_score, best_hits, best_intent = scores[0]

        if best_score <= 0.5:
            # Default to FAQ Agent for general/unclear inquiries; FAQ will check KB and offer escalation if needed
            return RoutingDecision(
                target_agent=AgentType.FAQ,
                intent="general_information_faq",
                confidence=0.72,
                reasoning="No strong billing/technical markers detected; routing to FAQ Agent for knowledge retrieval.",
                requires_escalation=False,
            )

        confidence = min(0.97, round(0.76 + (best_score / 18.0), 2))
        return RoutingDecision(
            target_agent=best_agent,
            intent=best_intent,
            confidence=confidence,
            reasoning=f"Matched {best_agent.value} signals ({', '.join(best_hits[:4])}) with confidence {confidence}.",
            requires_escalation=False,
        )
