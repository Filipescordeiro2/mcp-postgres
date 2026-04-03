"""
Test configuration.
Uses a real PostgreSQL database (integration tests).
Set TEST_DATABASE_URL or the POSTGRES_* env vars before running.
"""

from __future__ import annotations

import os
import pytest_asyncio

from mcp_postgres.database import get_db


@pytest_asyncio.fixture(scope="session", autouse=True)
async def db_pool():
    """Open/close the connection pool once per test session."""
    db = get_db()
    await db.connect()
    yield db
    await db.disconnect()
