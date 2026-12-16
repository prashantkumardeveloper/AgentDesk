"""FAQ Agent: Retrieval-based question answering from the AgentDesk Knowledge Base."""

from __future__ import annotations

import json
from typing import List

from app.agents.base import AgentContext, AgentOutput, BaseSupportAgent
from app.models.schemas import AgentType, KnowledgeSourceRef, TicketPriority, ToolCallRecord

FAQ_SYSTEM_PROMPT = """You are the FAQ Agent for AgentDesk.
Responsibilities:
- Search the predefined Knowledge Base using retrieval tools.
- Answer customer questions accurately and concisely based strictly on retrieved KB articles.
- Cite the KB article IDs (e.g., [KB-001]) in your response.
- If no retrieved article meets a useful relevance threshold, transparently tell the user and suggest human escalation."""


class FAQAgent(BaseSupportAgent):
    agent_type = AgentType.FAQ
    agent_name = "FAQ Agent"
    role = "Knowledge Base & Retrieval QA"
    description = "Retrieves grounded answers from the FAQ & documentation knowledge base using hybrid search."
    system_prompt = FAQ_SYSTEM_PROMPT
    tool_names = ["search_faqs"]

    async def execute(self, ctx: AgentContext, intent: str, confidence: float) -> AgentOutput:
        tool_calls: List[ToolCallRecord] = []
        kb_res, tc1 = await self.toolbox.search_faqs(ctx.query, top_k=3)
        tool_calls.append(tc1)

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

        top_score = matches[0].score if matches else 0.0
        low_confidence = top_score < 0.14

        used_live = False
        response_text = None
        if self.llm.is_live and matches:
            docs_payload = [
                {
                    "id": m.article.id,
                    "title": m.article.title,
                    "category": m.article.category,
                    "score": m.score,
                    "content": m.article.content,
                }
                for m in matches
            ]
            prompt = (
                f"Customer question: {ctx.query}\n"
                f"Retrieved Knowledge Base articles:\n{json.dumps(docs_payload, indent=2)}\n"
                "Answer using only the retrieved knowledge base facts and cite article IDs."
            )
            response_text = await self.llm.generate_text(self.system_prompt, prompt, temperature=0.2)
            if response_text:
                used_live = True

        if not response_text:
            if not matches or low_confidence:
                response_text = (
                    "I searched the AgentDesk Knowledge Base, but I don't have a high-confidence article matching your exact question. "
                    "You can try rephrasing with more details, browse the **Knowledge Base** page, or reply **\"escalate to human\"** to open a support ticket with our team."
                )
            else:
                top = matches[0]
                lines = [
                    f"Based on **{top.article.title}** (`{top.article.id}`, relevance `{top.score:.2f}`):",
                    "",
                    top.article.content,
                ]
                if len(matches) > 1 and matches[1].score >= 0.2:
                    second = matches[1]
                    lines.append(f"\n**Also relevant ({second.article.id} — {second.article.title}):** {second.article.content}")
                response_text = "\n".join(lines)

        return AgentOutput(
            agent_type=self.agent_type,
            agent_name=self.agent_name,
            response_text=response_text,
            intent=intent,
            confidence=round(max(confidence, top_score), 2) if matches else 0.55,
            tool_calls=tool_calls,
            sources=sources,
            requires_escalation=False,
            escalation_priority=TicketPriority.LOW,
            used_live_llm=used_live,
        )
