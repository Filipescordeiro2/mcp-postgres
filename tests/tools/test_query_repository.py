"""
Integration tests for QueryRepository.
Requires a live PostgreSQL connection (configure via .env).
"""

import pytest

from mcp_postgres.repositories import QueryRepository


@pytest.mark.asyncio
async def test_select_one():
    repo = QueryRepository()
    row = await repo.run_query_one("SELECT 1 AS value")
    assert row == {"value": 1}


@pytest.mark.asyncio
async def test_select_all():
    repo = QueryRepository()
    rows = await repo.run_query("SELECT generate_series(1, 3) AS n")
    assert [r["n"] for r in rows] == [1, 2, 3]


@pytest.mark.asyncio
async def test_write_blocked_by_default():
    repo = QueryRepository()
    with pytest.raises(PermissionError):
        await repo.run_execute("CREATE TABLE _test_blocked (id int)")


@pytest.mark.asyncio
async def test_parameterised_query():
    repo = QueryRepository()
    rows = await repo.run_query("SELECT $1::text AS name", ["postgres"])
    assert rows[0]["name"] == "postgres"
