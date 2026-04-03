"""
MCP Tools — SQL query execution.
Registered on the FastMCP server instance.
"""

from __future__ import annotations

import json
import logging
from typing import Any

from mcp.server.fastmcp import FastMCP

from mcp_postgres.repositories import QueryRepository

logger = logging.getLogger(__name__)


def register_query_tools(mcp: FastMCP) -> None:
    repo = QueryRepository()

    @mcp.tool()
    async def execute_query(sql: str, params: list[Any] | None = None) -> str:
        """
        Execute a SELECT query and return results as JSON.

        Args:
            sql: SQL SELECT statement to execute.
            params: Optional list of positional parameters ($1, $2, ...).

        Returns:
            JSON array of row objects.
        """
        try:
            rows = await repo.run_query(sql, params)
            return json.dumps(rows, default=str, indent=2)
        except PermissionError as e:
            return f"[PERMISSION DENIED] {e}"
        except Exception as e:
            logger.exception("Query failed")
            return f"[ERROR] {type(e).__name__}: {e}"

    @mcp.tool()
    async def execute_query_one(sql: str, params: list[Any] | None = None) -> str:
        """
        Execute a query and return only the first row as JSON.

        Args:
            sql: SQL statement to execute.
            params: Optional positional parameters.

        Returns:
            JSON object of the first row, or null.
        """
        try:
            row = await repo.run_query_one(sql, params)
            return json.dumps(row, default=str, indent=2)
        except PermissionError as e:
            return f"[PERMISSION DENIED] {e}"
        except Exception as e:
            logger.exception("Query one failed")
            return f"[ERROR] {type(e).__name__}: {e}"

    @mcp.tool()
    async def execute_statement(sql: str, params: list[Any] | None = None) -> str:
        """
        Execute an INSERT, UPDATE, DELETE or DDL statement (requires POSTGRES_ALLOW_WRITES=true).

        Args:
            sql: SQL write statement.
            params: Optional positional parameters.

        Returns:
            PostgreSQL command tag (e.g. 'UPDATE 3').
        """
        try:
            tag = await repo.run_execute(sql, params)
            return f"OK — {tag}"
        except PermissionError as e:
            return f"[PERMISSION DENIED] {e}"
        except Exception as e:
            logger.exception("Statement failed")
            return f"[ERROR] {type(e).__name__}: {e}"
