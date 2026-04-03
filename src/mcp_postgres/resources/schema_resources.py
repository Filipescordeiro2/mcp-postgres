"""
MCP Resources — expose schema metadata as readable resources.
URI pattern: postgres://schema/{schema_name}/tables
"""

from __future__ import annotations

import json
import logging

from mcp.server.fastmcp import FastMCP

from mcp_postgres.repositories import SchemaRepository

logger = logging.getLogger(__name__)


def register_schema_resources(mcp: FastMCP) -> None:
    repo = SchemaRepository()

    @mcp.resource("postgres://schemas")
    async def schemas_resource() -> str:
        """All non-system schemas available in this database."""
        rows = await repo.list_schemas()
        return json.dumps(rows, default=str, indent=2)

    @mcp.resource("postgres://schema/{schema}/tables")
    async def tables_resource(schema: str) -> str:
        """Tables and views in the given schema."""
        rows = await repo.list_tables(schema)
        return json.dumps(rows, default=str, indent=2)

    @mcp.resource("postgres://schema/{schema}/table/{table}")
    async def table_resource(schema: str, table: str) -> str:
        """Full column definition for a specific table."""
        columns = await repo.describe_table(table, schema)
        indexes = await repo.list_indexes(table, schema)
        fks = await repo.list_foreign_keys(table, schema)
        stats = await repo.get_table_stats(table, schema)
        return json.dumps(
            {
                "columns": columns,
                "indexes": indexes,
                "foreign_keys": fks,
                "stats": stats,
            },
            default=str,
            indent=2,
        )
