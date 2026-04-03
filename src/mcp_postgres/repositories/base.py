"""
Base repository — encapsulates raw asyncpg calls, returns typed dicts.
All domain repositories extend this class.
"""

from __future__ import annotations

import logging
from typing import Any

import asyncpg

from mcp_postgres.database import get_db

logger = logging.getLogger(__name__)

Row = dict[str, Any]


class BaseRepository:
    def __init__(self) -> None:
        self._db = get_db()

    async def fetch_all(self, query: str, *args: Any) -> list[Row]:
        async with self._db.acquire() as conn:
            rows = await conn.fetch(query, *args)
            return [dict(r) for r in rows]

    async def fetch_one(self, query: str, *args: Any) -> Row | None:
        async with self._db.acquire() as conn:
            row = await conn.fetchrow(query, *args)
            return dict(row) if row else None

    async def fetch_val(self, query: str, *args: Any) -> Any:
        async with self._db.acquire() as conn:
            return await conn.fetchval(query, *args)

    async def execute(self, query: str, *args: Any) -> str:
        """Returns the command tag (e.g. 'INSERT 0 1')."""
        async with self._db.acquire() as conn:
            return await conn.execute(query, *args)  # type: ignore[return-value]

    async def execute_many(self, query: str, args_list: list[tuple[Any, ...]]) -> None:
        async with self._db.acquire() as conn:
            await conn.executemany(query, args_list)

    async def execute_in_transaction(self, queries: list[tuple[str, list[Any]]]) -> list[str]:
        """Execute multiple queries atomically. Returns list of command tags."""
        tags: list[str] = []
        async with self._db.transaction() as conn:
            for query, params in queries:
                tag = await conn.execute(query, *params)
                tags.append(tag)
        return tags
