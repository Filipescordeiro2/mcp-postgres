"""
MCP Tools — Schema introspection.
"""

from __future__ import annotations

import json
import logging

from mcp.server.fastmcp import FastMCP

from mcp_postgres.repositories import SchemaRepository

logger = logging.getLogger(__name__)


def register_schema_tools(mcp: FastMCP) -> None:
    repo = SchemaRepository()

    @mcp.tool()
    async def list_schemas() -> str:
        """List all non-system schemas in the database."""
        try:
            rows = await repo.list_schemas()
            return json.dumps(rows, default=str, indent=2)
        except Exception as e:
            logger.exception("list_schemas failed")
            return f"[ERROR] {e}"

    @mcp.tool()
    async def list_tables(schema: str = "public") -> str:
        """
        List tables and views in a schema.

        Args:
            schema: Target schema name (default: public).
        """
        try:
            rows = await repo.list_tables(schema)
            return json.dumps(rows, default=str, indent=2)
        except Exception as e:
            logger.exception("list_tables failed")
            return f"[ERROR] {e}"

    @mcp.tool()
    async def describe_table(table: str, schema: str = "public") -> str:
        """
        Show column definitions for a table.

        Args:
            table: Table name.
            schema: Schema name (default: public).
        """
        try:
            rows = await repo.describe_table(table, schema)
            return json.dumps(rows, default=str, indent=2)
        except Exception as e:
            logger.exception("describe_table failed")
            return f"[ERROR] {e}"

    @mcp.tool()
    async def list_indexes(table: str, schema: str = "public") -> str:
        """
        List indexes on a table including uniqueness and covered columns.

        Args:
            table: Table name.
            schema: Schema name (default: public).
        """
        try:
            rows = await repo.list_indexes(table, schema)
            return json.dumps(rows, default=str, indent=2)
        except Exception as e:
            logger.exception("list_indexes failed")
            return f"[ERROR] {e}"

    @mcp.tool()
    async def list_foreign_keys(table: str, schema: str = "public") -> str:
        """
        List foreign key constraints for a table.

        Args:
            table: Table name.
            schema: Schema name (default: public).
        """
        try:
            rows = await repo.list_foreign_keys(table, schema)
            return json.dumps(rows, default=str, indent=2)
        except Exception as e:
            logger.exception("list_foreign_keys failed")
            return f"[ERROR] {e}"

    @mcp.tool()
    async def get_table_stats(table: str, schema: str = "public") -> str:
        """
        Return row count, dead tuples, vacuum/analyze timestamps, and total size.

        Args:
            table: Table name.
            schema: Schema name (default: public).
        """
        try:
            row = await repo.get_table_stats(table, schema)
            return json.dumps(row, default=str, indent=2)
        except Exception as e:
            logger.exception("get_table_stats failed")
            return f"[ERROR] {e}"
