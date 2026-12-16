"""Modular Knowledge Base service with TF-IDF + vector embedding retrieval."""

from __future__ import annotations

import math
import re
from collections import Counter
from typing import Dict, List, Optional

from app.core.llm_provider import BaseLLMProvider, deterministic_embedding
from app.database.repository import DatabaseRepository
from app.models.schemas import KBSearchResult, KnowledgeArticle

STOPWORDS = {
    "the", "a", "an", "is", "are", "was", "were", "in", "on", "at", "to", "for",
    "of", "and", "or", "with", "how", "what", "why", "can", "i", "my", "our", "we",
    "you", "your", "do", "does", "it", "this", "that", "from", "by", "be", "have",
}


def _tokenize(text: str) -> List[str]:
    tokens = re.findall(r"[a-z0-9]+", text.lower())
    return [t for t in tokens if len(t) > 1 and t not in STOPWORDS]


def _cosine_similarity(a: List[float], b: List[float]) -> float:
    if not a or not b or len(a) != len(b):
        return 0.0
    dot = sum(x * y for x, y in zip(a, b))
    na = math.sqrt(sum(x * x for x in a))
    nb = math.sqrt(sum(y * y for y in b))
    if na == 0 or nb == 0:
        return 0.0
    return max(0.0, min(1.0, dot / (na * nb)))


class KnowledgeService:
    """Retrieval-Augmented Generation (RAG) knowledge index over KB articles."""

    def __init__(self, repo: DatabaseRepository, llm_provider: BaseLLMProvider) -> None:
        self._repo = repo
        self._llm = llm_provider
        self._articles: List[KnowledgeArticle] = []
        self._idf: Dict[str, float] = {}
        self._tfidf_vectors: Dict[str, Dict[str, float]] = {}
        self._dense_vectors: Dict[str, List[float]] = {}

    async def refresh_index(self) -> int:
        """Load articles from repository and rebuild TF-IDF + dense vector index."""
        raw_docs = await self._repo.list_collection("knowledge_base", limit=500)
        self._articles = [KnowledgeArticle(**doc) for doc in raw_docs]
        self._build_tfidf()
        self._dense_vectors = {}
        for art in self._articles:
            combined = f"{art.title} {' '.join(art.tags)} {art.content}"
            self._dense_vectors[art.id] = deterministic_embedding(combined)
        return len(self._articles)

    def _build_tfidf(self) -> None:
        doc_count = max(1, len(self._articles))
        df: Counter[str] = Counter()
        doc_tokens: Dict[str, List[str]] = {}

        for art in self._articles:
            # Weight title and tags higher for accurate retrieval
            weighted_text = f"{art.title} {art.title} {' '.join(art.tags)} {' '.join(art.tags)} {art.content}"
            toks = _tokenize(weighted_text)
            doc_tokens[art.id] = toks
            for term in set(toks):
                df[term] += 1

        self._idf = {
            term: math.log((doc_count + 1) / (freq + 1)) + 1.0
            for term, freq in df.items()
        }

        self._tfidf_vectors = {}
        for art in self._articles:
            toks = doc_tokens[art.id]
            tf = Counter(toks)
            total = max(1, len(toks))
            vec = {term: (count / total) * self._idf.get(term, 1.0) for term, count in tf.items()}
            norm = math.sqrt(sum(v * v for v in vec.values()))
            if norm > 0:
                vec = {k: v / norm for k, v in vec.items()}
            self._tfidf_vectors[art.id] = vec

    async def list_articles(self, category: Optional[str] = None) -> List[KnowledgeArticle]:
        if not self._articles:
            await self.refresh_index()
        if category:
            return [a for a in self._articles if a.category == category]
        return list(self._articles)

    async def add_article(
        self,
        title: str,
        category: str,
        content: str,
        tags: List[str],
    ) -> KnowledgeArticle:
        existing = await self.list_articles()
        next_num = len(existing) + 1
        article_id = f"KB-{next_num:03d}"
        while any(a.id == article_id for a in existing):
            next_num += 1
            article_id = f"KB-{next_num:03d}"

        article = KnowledgeArticle(
            id=article_id,
            title=title,
            category=category,
            content=content,
            tags=tags,
        )
        await self._repo.insert_one("knowledge_base", article.model_dump())
        await self.refresh_index()
        return article

    async def search(
        self,
        query: str,
        category: Optional[str] = None,
        top_k: int = 3,
    ) -> List[KBSearchResult]:
        """Hybrid TF-IDF + dense vector cosine similarity retrieval."""
        if not self._articles:
            await self.refresh_index()

        q_tokens = _tokenize(query)
        q_tf = Counter(q_tokens)
        q_total = max(1, len(q_tokens))
        q_tfidf = {
            term: (count / q_total) * self._idf.get(term, 1.0)
            for term, count in q_tf.items()
        }
        q_norm = math.sqrt(sum(v * v for v in q_tfidf.values()))
        if q_norm > 0:
            q_tfidf = {k: v / q_norm for k, v in q_tfidf.items()}

        q_dense = deterministic_embedding(query)

        results: List[KBSearchResult] = []
        for art in self._articles:
            if category and art.category != category:
                continue

            doc_vec = self._tfidf_vectors.get(art.id, {})
            tfidf_score = sum(q_tfidf.get(t, 0.0) * w for t, w in doc_vec.items())
            dense_score = _cosine_similarity(q_dense, self._dense_vectors.get(art.id, []))

            # Exact tag/title substring boost
            lower_q = query.lower()
            tag_hits = [tag for tag in art.tags if tag.lower() in lower_q or any(tok in tag.lower() for tok in q_tokens)]
            matched_terms = sorted(set([t for t in q_tokens if t in doc_vec] + tag_hits))
            boost = min(0.25, 0.08 * len(tag_hits))

            score = min(0.99, (0.65 * tfidf_score) + (0.35 * dense_score) + boost)
            if score >= 0.08 or matched_terms:
                results.append(
                    KBSearchResult(
                        article=art,
                        score=round(score, 3),
                        matched_terms=matched_terms[:8],
                    )
                )

        results.sort(key=lambda r: r.score, reverse=True)
        return results[:top_k]
