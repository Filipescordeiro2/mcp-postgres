"""
Database connection pool manager — singleton pattern with asyncpg.
Provides a managed pool lifecycle tied to the MCP server lifespan.
"""

from __future__ import annotations

import logging
from contextlib import asynccontextmanager
from typing import AsyncIterator

import asyncpg

from mcp_postgres.config import get_settings

logger = logging.getLogger(__name__)


class DatabasePool:
    """Wraps asyncpg Pool with lifecycle management."""

    def __init__(self) -> None:
        self._pool: asyncpg.Pool | None = None

    async def connect(self) -> None:
        cfg = get_settings().database
        logger.info("Connecting to PostgreSQL at %s:%s/%s", cfg.host, cfg.port, cfg.db)
        self._pool = await asyncpg.create_pool(
            dsn=cfg.dsn,
            min_size=cfg.min_pool_size,
            max_size=cfg.max_pool_size,
            command_timeout=cfg.command_timeout,
        )
        logger.info("Connection pool established (min=%s, max=%s)", cfg.min_pool_size, cfg.max_pool_size)

    async def disconnect(self) -> None:
        if self._pool:
            await self._pool.close()
            logger.info("Connection pool closed")
            self._pool = None

    @property
    def pool(self) -> asyncpg.Pool:
        if self._pool is None:
            raise RuntimeError("Database pool is not initialised. Call connect() first.")
        return self._pool

    @asynccontextmanager
    async def acquire(self) -> AsyncIterator[asyncpg.Connection]:
        async with self.pool.acquire() as conn:
            yield conn  # type: ignore[misc]

    @asynccontextmanager
    async def transaction(self) -> AsyncIterator[asyncpg.Connection]:
        async with self.pool.acquire() as conn:
            async with conn.transaction():
                yield conn  # type: ignore[misc]


# Module-level singleton
_db_pool = DatabasePool()


def get_db() -> DatabasePool:
    return _db_pool
