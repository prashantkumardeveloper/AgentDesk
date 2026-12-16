"""LangGraph-powered multi-agent orchestration layer for AgentDesk."""

from __future__ import annotations

import time
import uuid
from typing import Any, Dict, List, Optional, TypedDict

from langgraph.graph import END, START, StateGraph

from app.agents.base import AgentContext, AgentOutput
from app.agents.billing_agent import BillingAgent
from app.agents.escalation_agent import EscalationAgent
from app.agents.faq_agent import FAQAgent
from app.agents.router_agent import RouterAgent
from app.agents.technical_agent import TechnicalSupportAgent
from app.core.llm_provider import BaseLLMProvider
from app.database.repository import DatabaseRepository
from app.models.schemas import (
    AgentActivityStep,
    AgentInfoResponse,
    AgentStatusValue,
    AgentType,
    RoutingDecision,
    TicketPriority,
    utc_now,
)
from app.tools.support_tools import SupportToolbox


class OrchestrationState(TypedDict, total=False):
    context: AgentContext
    routing: RoutingDecision
    specialist_output: Optional[AgentOutput]
    final_output: AgentOutput
    activity_steps: List[AgentActivityStep]
    used_live_llm: bool


class MultiAgentOrchestrator:
    """Coordinates Router, Billing, Technical, FAQ, and Human Escalation agents via LangGraph."""

    def __init__(
        self,
        repo: DatabaseRepository,
        llm: BaseLLMProvider,
        toolbox: SupportToolbox,
    ) -> None:
        self._repo = repo
        self._llm = llm
        self._toolbox = toolbox

        self.router_agent = RouterAgent(llm, toolbox)
        self.billing_agent = BillingAgent(llm, toolbox)
        self.technical_agent = TechnicalSupportAgent(llm, toolbox)
        self.faq_agent = FAQAgent(llm, toolbox)
        self.escalation_agent = EscalationAgent(llm, toolbox)

        self._agents_map = {
            AgentType.ROUTER: self.router_agent,
            AgentType.BILLING: self.billing_agent,
            AgentType.TECHNICAL: self.technical_agent,
            AgentType.FAQ: self.faq_agent,
            AgentType.ESCALATION: self.escalation_agent,
        }

        self._graph = self._build_graph()

    def _build_graph(self):
        graph = StateGraph(OrchestrationState)

        graph.add_node("router", self._node_router)
        graph.add_node("billing", self._node_billing)
        graph.add_node("technical", self._node_technical)
        graph.add_node("faq", self._node_faq)
        graph.add_node("escalation", self._node_escalation)

        graph.add_edge(START, "router")
        graph.add_conditional_edges(
            "router",
            self._route_after_router,
            {
                "billing": "billing",
                "technical": "technical",
                "faq": "faq",
                "escalation": "escalation",
            },
        )
        graph.add_conditional_edges(
            "billing",
            self._route_after_specialist,
            {"escalation": "escalation", "end": END},
        )
        graph.add_conditional_edges(
            "technical",
            self._route_after_specialist,
            {"escalation": "escalation", "end": END},
        )
        graph.add_conditional_edges(
            "faq",
            self._route_after_specialist,
            {"escalation": "escalation", "end": END},
        )
        graph.add_edge("escalation", END)

        return graph.compile()

    @staticmethod
    def _make_activity(
        conversation_id: str,
        agent_type: AgentType,
        agent_name: str,
        status: AgentStatusValue,
        action: str,
        summary: str,
        confidence: Optional[float],
        duration_ms: float,
        tool_calls: Optional[list] = None,
    ) -> AgentActivityStep:
        return AgentActivityStep(
            id=f"ACT-{uuid.uuid4().hex[:8].upper()}",
            conversation_id=conversation_id,
            agent_type=agent_type,
            agent_name=agent_name,
            status=status,
            action=action,
            summary=summary,
            confidence=confidence,
            duration_ms=round(duration_ms, 2),
            tool_calls=tool_calls or [],
            timestamp=utc_now(),
        )

    async def _node_router(self, state: OrchestrationState) -> Dict[str, Any]:
        ctx = state["context"]
        start = time.perf_counter()
        decision, used_live = await self.router_agent.route(ctx)
        elapsed = (time.perf_counter() - start) * 1000

        action = "detected_escalation_intent" if decision.target_agent == AgentType.ESCALATION else "classified_intent"
        step = self._make_activity(
            conversation_id=ctx.conversation_id,
            agent_type=AgentType.ROUTER,
            agent_name=self.router_agent.agent_name,
            status=AgentStatusValue.COMPLETED,
            action=action,
            summary=f"Routed '{decision.intent}' -> {decision.target_agent.value} ({decision.confidence:.2f})",
            confidence=decision.confidence,
            duration_ms=elapsed,
        )
        return {
            "routing": decision,
            "activity_steps": [step],
            "used_live_llm": used_live,
        }

    async def _run_specialist(self, state: OrchestrationState, agent) -> Dict[str, Any]:
        ctx = state["context"]
        routing = state["routing"]
        start = time.perf_counter()
        output = await agent.execute(ctx, routing.intent, routing.confidence)
        elapsed = (time.perf_counter() - start) * 1000

        step = self._make_activity(
            conversation_id=ctx.conversation_id,
            agent_type=agent.agent_type,
            agent_name=agent.agent_name,
            status=AgentStatusValue.ESCALATED if output.requires_escalation else AgentStatusValue.COMPLETED,
            action=f"executed_{agent.agent_type.value}_workflow",
            summary=f"Executed {len(output.tool_calls)} tool(s); escalation={'yes' if output.requires_escalation else 'no'}",
            confidence=output.confidence,
            duration_ms=elapsed,
            tool_calls=output.tool_calls,
        )
        steps = list(state.get("activity_steps", [])) + [step]
        return {
            "specialist_output": output,
            "final_output": output,
            "activity_steps": steps,
            "used_live_llm": bool(state.get("used_live_llm")) or output.used_live_llm,
        }

    async def _node_billing(self, state: OrchestrationState) -> Dict[str, Any]:
        return await self._run_specialist(state, self.billing_agent)

    async def _node_technical(self, state: OrchestrationState) -> Dict[str, Any]:
        return await self._run_specialist(state, self.technical_agent)

    async def _node_faq(self, state: OrchestrationState) -> Dict[str, Any]:
        return await self._run_specialist(state, self.faq_agent)

    async def _node_escalation(self, state: OrchestrationState) -> Dict[str, Any]:
        ctx = state["context"]
        routing = state["routing"]
        specialist = state.get("specialist_output")

        priority = specialist.escalation_priority if specialist else routing.escalation_priority
        reason = (specialist.escalation_reason if specialist else None) or routing.escalation_reason
        specialist_notes = specialist.response_text if specialist else None

        start = time.perf_counter()
        esc_output = await self.escalation_agent.execute(
            ctx=ctx,
            intent=routing.intent,
            confidence=routing.confidence,
            priority=priority or TicketPriority.HIGH,
            reason=reason,
            specialist_notes=specialist_notes,
        )
        elapsed = (time.perf_counter() - start) * 1000

        # Preserve specialist tool calls & sources alongside escalation tool calls
        if specialist:
            esc_output.tool_calls = list(specialist.tool_calls) + list(esc_output.tool_calls)
            esc_output.sources = list(specialist.sources)

        ticket_id = esc_output.ticket.ticket_id if esc_output.ticket else "N/A"
        step = self._make_activity(
            conversation_id=ctx.conversation_id,
            agent_type=AgentType.ESCALATION,
            agent_name=self.escalation_agent.agent_name,
            status=AgentStatusValue.ESCALATED,
            action="created_support_ticket",
            summary=f"Created support ticket {ticket_id} ({esc_output.escalation_priority.value})",
            confidence=esc_output.confidence,
            duration_ms=elapsed,
            tool_calls=esc_output.tool_calls,
        )
        steps = list(state.get("activity_steps", [])) + [step]
        return {
            "final_output": esc_output,
            "activity_steps": steps,
            "used_live_llm": bool(state.get("used_live_llm")) or esc_output.used_live_llm,
        }

    @staticmethod
    def _route_after_router(state: OrchestrationState) -> str:
        target = state["routing"].target_agent
        if target in (AgentType.BILLING, AgentType.TECHNICAL, AgentType.FAQ, AgentType.ESCALATION):
            return target.value
        return "faq"

    @staticmethod
    def _route_after_specialist(state: OrchestrationState) -> str:
        specialist = state.get("specialist_output")
        routing = state["routing"]
        if (specialist and specialist.requires_escalation) or routing.requires_escalation:
            return "escalation"
        return "end"

    async def process_query(self, ctx: AgentContext) -> Dict[str, Any]:
        """Run the full multi-agent LangGraph workflow and persist activity trace."""
        initial_state: OrchestrationState = {
            "context": ctx,
            "activity_steps": [],
            "specialist_output": None,
            "used_live_llm": False,
        }
        result_state = await self._graph.ainvoke(initial_state)
        steps: List[AgentActivityStep] = result_state["activity_steps"]
        for step in steps:
            await self._repo.insert_one("agent_activity", step.model_dump())

        return {
            "routing": result_state["routing"],
            "output": result_state["final_output"],
            "activity_steps": steps,
            "used_live_llm": result_state.get("used_live_llm", False),
        }

    async def get_agents_status(self) -> List[AgentInfoResponse]:
        """Return metadata and live telemetry for all 5 specialized agents."""
        activity = await self._repo.list_collection("agent_activity", sort_field="timestamp", limit=500)
        infos: List[AgentInfoResponse] = []

        for atype in (
            AgentType.ROUTER,
            AgentType.BILLING,
            AgentType.TECHNICAL,
            AgentType.FAQ,
            AgentType.ESCALATION,
        ):
            agent = self._agents_map[atype]
            acts = [a for a in activity if a.get("agent_type") == atype.value]
            confs = [float(a["confidence"]) for a in acts if a.get("confidence") is not None]
            avg_conf = round((sum(confs) / len(confs)) * 100, 1) if confs else 92.0
            last_active = acts[0].get("timestamp") if acts else None
            latest_status = (
                AgentStatusValue(acts[0]["status"])
                if acts and acts[0].get("status") in {s.value for s in AgentStatusValue}
                else AgentStatusValue.IDLE
            )
            infos.append(
                AgentInfoResponse(
                    agent_type=atype,
                    name=agent.agent_name,
                    role=agent.role,
                    status=latest_status,
                    description=agent.description,
                    tools=agent.tool_names,
                    handled_count=len(acts),
                    avg_confidence=avg_conf,
                    last_active=last_active,
                )
            )
        return infos
