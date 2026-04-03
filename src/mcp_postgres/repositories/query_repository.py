"""
QueryRepository — executes arbitrary SQL with safety guardrails.
"""

from __future__ import annotations

import re
from typing import Any

from mcp_postgres.config import get_settings
from mcp_postgres.repositories.base import BaseRepository, Row

# DML/DDL verbs that mutate state
_WRITE_PATTERN = re.compile(
    r"^\s*(INSERT|UPDATE|DELETE|TRUNCATE|DROP|CREATE|ALTER|GRANT|REVOKE|COPY)\b",
    re.IGNORECASE,
)


class QueryRepository(BaseRepository):
    def _guard_writes(self, sql: str) -> None:
        if _WRITE_PATTERN.match(sql) and not get_settings().database.allow_writes:
            raise PermissionError(
                "Write operations are disabled. Set POSTGRES_ALLOW_WRITES=true to enable."
            )

    async def run_query(
        self, sql: str, params: list[Any] | None = None
    ) -> list[Row]:
        self._guard_writes(sql)
        args = params or []
        return await self.fetch_all(sql, *args)

    async def run_query_one(
        self, sql: str, params: list[Any] | None = None
    ) -> Row | None:
        self._guard_writes(sql)
        args = params or []
        return await self.fetch_one(sql, *args)

    async def run_execute(
        self, sql: str, params: list[Any] | None = None
    ) -> str:
        self._guard_writes(sql)
        args = params or []
        return await self.execute(sql, *args)
