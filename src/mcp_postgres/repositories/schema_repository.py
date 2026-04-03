"""
SchemaRepository — introspection queries against information_schema and pg_catalog.
"""

from __future__ import annotations

from mcp_postgres.config import get_settings
from mcp_postgres.repositories.base import BaseRepository, Row


class SchemaRepository(BaseRepository):
    def _schema_filter(self) -> tuple[str, list[str]]:
        allowed = get_settings().database.allowed_schemas
        if not allowed:
            return "", []
        placeholders = ", ".join(f"${i+1}" for i in range(len(allowed)))
        return f"AND table_schema IN ({placeholders})", allowed

    async def list_schemas(self) -> list[Row]:
        return await self.fetch_all(
            """
            SELECT schema_name
            FROM information_schema.schemata
            WHERE schema_name NOT IN ('pg_catalog', 'information_schema', 'pg_toast')
            ORDER BY schema_name
            """
        )

    async def list_tables(self, schema: str = "public") -> list[Row]:
        return await self.fetch_all(
            """
            SELECT
                t.table_schema,
                t.table_name,
                t.table_type,
                obj_description(
                    (quote_ident(t.table_schema) || '.' || quote_ident(t.table_name))::regclass,
                    'pg_class'
                ) AS description
            FROM information_schema.tables t
            WHERE t.table_schema = $1
              AND t.table_type IN ('BASE TABLE', 'VIEW')
            ORDER BY t.table_name
            """,
            schema,
        )

    async def describe_table(self, table: str, schema: str = "public") -> list[Row]:
        return await self.fetch_all(
            """
            SELECT
                c.column_name,
                c.data_type,
                c.character_maximum_length,
                c.is_nullable,
                c.column_default,
                col_description(
                    (quote_ident(c.table_schema) || '.' || quote_ident(c.table_name))::regclass,
                    c.ordinal_position
                ) AS description
            FROM information_schema.columns c
            WHERE c.table_schema = $1
              AND c.table_name   = $2
            ORDER BY c.ordinal_position
            """,
            schema,
            table,
        )

    async def list_indexes(self, table: str, schema: str = "public") -> list[Row]:
        return await self.fetch_all(
            """
            SELECT
                i.relname   AS index_name,
                ix.indisunique AS is_unique,
                ix.indisprimary AS is_primary,
                array_agg(a.attname ORDER BY x.ordinality) AS columns
            FROM pg_index ix
            JOIN pg_class t  ON t.oid  = ix.indrelid
            JOIN pg_class i  ON i.oid  = ix.indexrelid
            JOIN pg_namespace n ON n.oid = t.relnamespace
            JOIN LATERAL unnest(ix.indkey) WITH ORDINALITY AS x(attnum, ordinality)
                ON true
            JOIN pg_attribute a ON a.attrelid = t.oid AND a.attnum = x.attnum
            WHERE n.nspname = $1
              AND t.relname = $2
            GROUP BY i.relname, ix.indisunique, ix.indisprimary
            ORDER BY i.relname
            """,
            schema,
            table,
        )

    async def list_foreign_keys(self, table: str, schema: str = "public") -> list[Row]:
        return await self.fetch_all(
            """
            SELECT
                tc.constraint_name,
                kcu.column_name,
                ccu.table_schema AS foreign_schema,
                ccu.table_name   AS foreign_table,
                ccu.column_name  AS foreign_column
            FROM information_schema.table_constraints tc
            JOIN information_schema.key_column_usage kcu
                ON tc.constraint_name = kcu.constraint_name
               AND tc.table_schema    = kcu.table_schema
            JOIN information_schema.constraint_column_usage ccu
                ON ccu.constraint_name = tc.constraint_name
            WHERE tc.constraint_type = 'FOREIGN KEY'
              AND tc.table_schema    = $1
              AND tc.table_name      = $2
            ORDER BY tc.constraint_name
            """,
            schema,
            table,
        )

    async def get_table_stats(self, table: str, schema: str = "public") -> Row | None:
        return await self.fetch_one(
            """
            SELECT
                relname        AS table_name,
                n_live_tup     AS live_rows,
                n_dead_tup     AS dead_rows,
                last_vacuum,
                last_autovacuum,
                last_analyze,
                last_autoanalyze,
                pg_size_pretty(pg_total_relation_size(
                    quote_ident($1) || '.' || quote_ident($2)
                )) AS total_size
            FROM pg_stat_user_tables
            WHERE schemaname = $1
              AND relname    = $2
            """,
            schema,
            table,
        )
