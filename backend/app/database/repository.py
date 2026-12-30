"""Database repository supporting MongoDB (Motor) with seamless local Demo Store fallback."""

from __future__ import annotations

import copy
import json
from pathlib import Path
from typing import Any, Dict, List, Optional

from app.core.config import Settings, get_settings
from app.core.logging import logger
from app.database.seed_data import (
    SEED_ACTIVITY,
    SEED_CONVERSATIONS,
    SEED_CUSTOMERS,
    SEED_INVOICES,
    SEED_KNOWLEDGE_BASE,
    SEED_MESSAGES,
    SEED_PAYMENTS,
    SEED_TICKETS,
)

COLLECTIONS = (
    "users",
    "sessions",
    "password_resets",
    "email_verifications",
    "customers",
    "payments",
    "invoices",
    "knowledge_base",
    "conversations",
    "messages",
    "tickets",
    "agent_activity",
)


class DatabaseRepository:
    """Unified async repository over MongoDB or an in-memory/JSON demo store."""

    def __init__(self, settings: Optional[Settings] = None, persist_demo: Optional[bool] = None) -> None:
        self._settings = settings or get_settings()
        self._persist_demo = self._settings.persist_demo_store if persist_demo is None else persist_demo
        self._mongo_client = None
        self._db = None
        self._mode = "demo_store"
        self._store_path = Path(__file__).resolve().parents[2] / "data" / "runtime_store.json"
        self._memory: Dict[str, List[Dict[str, Any]]] = {}

    @property
    def db_mode(self) -> str:
        return self._mode

    async def initialize(self) -> None:
        """Connect to MongoDB if configured and reachable, otherwise initialize Demo Store."""
        if self._settings.is_mongodb_configured:
            try:
                from motor.motor_asyncio import AsyncIOMotorClient

                client = AsyncIOMotorClient(
                    self._settings.mongodb_uri,
                    serverSelectionTimeoutMS=2000,
                )
                await client.admin.command("ping")
                self._mongo_client = client
                self._db = client[self._settings.mongodb_db_name]
                self._mode = "mongodb"
                await self._seed_mongodb_if_empty()
                logger.info("Connected to MongoDB database '%s'.", self._settings.mongodb_db_name)
                return
            except Exception as exc:
                logger.warning("MongoDB unavailable (%s). Falling back to local Demo Store.", exc)

        self._mode = "demo_store"
        self._init_demo_store()
        logger.info("Initialized local Demo Store (persist=%s).", self._persist_demo)

    async def close(self) -> None:
        if self._mongo_client is not None:
            self._mongo_client.close()
            self._mongo_client = None

    def _default_seed_payload(self) -> Dict[str, List[Dict[str, Any]]]:
        return {
            "users": [],
            "sessions": [],
            "password_resets": [],
            "email_verifications": [],
            "customers": copy.deepcopy(SEED_CUSTOMERS),
            "payments": copy.deepcopy(SEED_PAYMENTS),
            "invoices": copy.deepcopy(SEED_INVOICES),
            "knowledge_base": copy.deepcopy(SEED_KNOWLEDGE_BASE),
            "conversations": copy.deepcopy(SEED_CONVERSATIONS),
            "messages": copy.deepcopy(SEED_MESSAGES),
            "tickets": copy.deepcopy(SEED_TICKETS),
            "agent_activity": copy.deepcopy(SEED_ACTIVITY),
        }

    def _init_demo_store(self) -> None:
        if self._persist_demo and self._store_path.exists():
            try:
                with self._store_path.open("r", encoding="utf-8") as fh:
                    loaded = json.load(fh)
                if all(col in loaded for col in COLLECTIONS):
                    self._memory = loaded
                    return
            except Exception as exc:
                logger.warning("Could not load runtime_store.json (%s), re-seeding.", exc)

        self._memory = self._default_seed_payload()
        self._flush_demo_store()

    def _flush_demo_store(self) -> None:
        if not self._persist_demo:
            return
        try:
            self._store_path.parent.mkdir(parents=True, exist_ok=True)
            with self._store_path.open("w", encoding="utf-8") as fh:
                json.dump(self._memory, fh, indent=2, default=str)
        except Exception as exc:
            logger.warning("Failed to persist runtime_store.json: %s", exc)

    async def _seed_mongodb_if_empty(self) -> None:
        seed = self._default_seed_payload()
        for col_name, docs in seed.items():
            col = self._db[col_name]
            count = await col.count_documents({})
            if count == 0 and docs:
                await col.insert_many(copy.deepcopy(docs))

        # Ensure key indexes exist for fast production queries & uniqueness
        try:
            await self._db["users"].create_index("email", unique=True)
            await self._db["users"].create_index("id", unique=True)
            await self._db["sessions"].create_index("session_id", unique=True)
            await self._db["conversations"].create_index("owner_user_id")
            await self._db["tickets"].create_index("owner_user_id")
            await self._db["tickets"].create_index("ticket_id", unique=True)
        except Exception as exc:
            logger.debug("MongoDB index creation note: %s", exc)

    @staticmethod
    def _clean_doc(doc: Optional[Dict[str, Any]]) -> Optional[Dict[str, Any]]:
        if doc is None:
            return None
        cleaned = dict(doc)
        cleaned.pop("_id", None)
        return cleaned

    # --- Generic CRUD helpers ---

    async def list_collection(
        self,
        collection: str,
        filters: Optional[Dict[str, Any]] = None,
        sort_field: Optional[str] = None,
        descending: bool = True,
        limit: int = 200,
    ) -> List[Dict[str, Any]]:
        filters = filters or {}
        if self._mode == "mongodb":
            cursor = self._db[collection].find(filters)
            if sort_field:
                cursor = cursor.sort(sort_field, -1 if descending else 1)
            docs = await cursor.to_list(length=limit)
            return [self._clean_doc(d) for d in docs if d is not None]

        items = [
            copy.deepcopy(d)
            for d in self._memory.get(collection, [])
            if all(d.get(k) == v for k, v in filters.items())
        ]
        if sort_field:
            items.sort(key=lambda x: str(x.get(sort_field, "")), reverse=descending)
        return items[:limit]

    async def find_one(self, collection: str, key: str, value: Any) -> Optional[Dict[str, Any]]:
        if self._mode == "mongodb":
            doc = await self._db[collection].find_one({key: value})
            return self._clean_doc(doc)

        for item in self._memory.get(collection, []):
            if item.get(key) == value:
                return copy.deepcopy(item)
        return None

    async def insert_one(self, collection: str, document: Dict[str, Any]) -> Dict[str, Any]:
        payload = json.loads(json.dumps(document, default=str))
        if self._mode == "mongodb":
            await self._db[collection].insert_one(dict(payload))
            return payload

        self._memory.setdefault(collection, []).append(payload)
        self._flush_demo_store()
        return copy.deepcopy(payload)

    async def update_one(
        self,
        collection: str,
        key: str,
        value: Any,
        updates: Dict[str, Any],
    ) -> Optional[Dict[str, Any]]:
        serialized_updates = json.loads(json.dumps(updates, default=str))
        if self._mode == "mongodb":
            await self._db[collection].update_one({key: value}, {"$set": serialized_updates})
            return await self.find_one(collection, key, value)

        for idx, item in enumerate(self._memory.get(collection, [])):
            if item.get(key) == value:
                item.update(serialized_updates)
                self._memory[collection][idx] = item
                self._flush_demo_store()
                return copy.deepcopy(item)
        return None

    async def delete_many(self, collection: str, filters: Dict[str, Any]) -> int:
        if self._mode == "mongodb":
            result = await self._db[collection].delete_many(filters)
            return result.deleted_count

        before = len(self._memory.get(collection, []))
        self._memory[collection] = [
            d
            for d in self._memory.get(collection, [])
            if not all(d.get(k) == v for k, v in filters.items())
        ]
        deleted = before - len(self._memory[collection])
        if deleted:
            self._flush_demo_store()
        return deleted

    # --- Domain convenience methods ---

    async def get_customer(self, customer_id_or_email: str) -> Optional[Dict[str, Any]]:
        by_id = await self.find_one("customers", "customer_id", customer_id_or_email)
        if by_id:
            return by_id
        all_customers = await self.list_collection("customers")
        needle = customer_id_or_email.strip().lower()
        for cust in all_customers:
            if cust.get("email", "").lower() == needle or needle in cust.get("name", "").lower():
                return cust
        return None

    async def next_ticket_id(self) -> str:
        tickets = await self.list_collection("tickets", limit=1000)
        max_num = 1000
        for t in tickets:
            tid = str(t.get("ticket_id", ""))
            if tid.startswith("TKT-") and tid[4:].isdigit():
                max_num = max(max_num, int(tid[4:]))
        return f"TKT-{max_num + 1}"
