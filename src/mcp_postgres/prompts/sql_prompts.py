"""
MCP Prompts — reusable SQL helper prompts.
"""

from __future__ import annotations

from mcp.server.fastmcp import FastMCP


def register_prompts(mcp: FastMCP) -> None:

    @mcp.prompt()
    def explore_database() -> str:
        """Start here to explore an unknown database."""
        return (
            "Please explore this PostgreSQL database by:\n"
            "1. Calling list_schemas() to see available schemas.\n"
            "2. For each schema, calling list_tables(schema) to see all tables.\n"
            "3. For interesting tables, calling describe_table(table, schema) to understand the structure.\n"
            "4. Summarise the domain model and relationships you discover.\n"
        )

    @mcp.prompt()
    def analyse_table(table: str, schema: str = "public") -> str:
        """Deep-dive analysis of a specific table."""
        return (
            f"Analyse the table `{schema}.{table}` by:\n"
            f"1. describe_table('{table}', '{schema}') — column types and nullability.\n"
            f"2. list_indexes('{table}', '{schema}') — indexes and their purpose.\n"
            f"3. list_foreign_keys('{table}', '{schema}') — relationships.\n"
            f"4. get_table_stats('{table}', '{schema}') — row count and size.\n"
            f"5. execute_query('SELECT * FROM {schema}.{table} LIMIT 5') — sample data.\n"
            "Provide a clear summary of what this table stores and how it relates to others."
        )

    @mcp.prompt()
    def write_query(question: str) -> str:
        """Generate a SQL query from a natural-language question."""
        return (
            f"The user wants to answer: \"{question}\"\n\n"
            "Steps:\n"
            "1. Use list_tables() / describe_table() to understand available tables.\n"
            "2. Write a correct, efficient SQL SELECT query.\n"
            "3. Execute it with execute_query().\n"
            "4. Explain the results in plain language.\n"
        )

    @mcp.prompt()
    def optimise_query(sql: str) -> str:
        """Analyse and optimise an existing SQL query."""
        return (
            f"Optimise this SQL query:\n```sql\n{sql}\n```\n\n"
            "Steps:\n"
            "1. Execute EXPLAIN (ANALYZE, BUFFERS, FORMAT JSON) with the query via execute_query().\n"
            "2. Identify sequential scans, high row estimates, and expensive nodes.\n"
            "3. Check existing indexes with list_indexes().\n"
            "4. Suggest specific improvements (new indexes, rewriting CTEs, etc.).\n"
        )
