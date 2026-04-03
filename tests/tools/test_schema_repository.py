"""Integration tests for SchemaRepository."""

import pytest

from mcp_postgres.repositories import SchemaRepository


@pytest.mark.asyncio
async def test_list_schemas_returns_public():
    repo = SchemaRepository()
    schemas = await repo.list_schemas()
    names = [s["schema_name"] for s in schemas]
    assert "public" in names


@pytest.mark.asyncio
async def test_list_tables_is_list():
    repo = SchemaRepository()
    tables = await repo.list_tables("public")
    assert isinstance(tables, list)


@pytest.mark.asyncio
async def test_describe_nonexistent_table_returns_empty():
    repo = SchemaRepository()
    cols = await repo.describe_table("__no_such_table__", "public")
    assert cols == []
