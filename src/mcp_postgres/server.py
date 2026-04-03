"""
MCP Server entry point.

Transportes suportados (via MCP_TRANSPORT):
  stdio           → stdin/stdout  — Claude Code, Claude Desktop, qualquer agente local
  sse             → HTTP SSE      — LangChain, LlamaIndex, agentes HTTP legados
  streamable-http → HTTP stream   — agentes MCP modernos via HTTP

Lifecycle:
  startup  → open asyncpg pool
  serve    → handle MCP messages
  shutdown → close pool gracefully
"""

from __future__ import annotations

import logging
from contextlib import asynccontextmanager
from typing import AsyncIterator

from mcp.server.fastmcp import FastMCP

from mcp_postgres.config import get_settings
from mcp_postgres.database import get_db
from mcp_postgres.prompts import register_prompts
from mcp_postgres.resources import register_schema_resources
from mcp_postgres.tools import register_query_tools, register_schema_tools

logger = logging.getLogger(__name__)


def _configure_logging() -> None:
    level = get_settings().server.log_level.upper()
    logging.basicConfig(
        level=getattr(logging, level, logging.INFO),
        format="%(asctime)s [%(levelname)s] %(name)s — %(message)s",
    )


@asynccontextmanager
async def _lifespan(_: FastMCP) -> AsyncIterator[None]:
    cfg = get_settings().database
    logger.info("Conectando a %s", cfg.safe_dsn)
    db = get_db()
    await db.connect()
    try:
        yield
    finally:
        await db.disconnect()


def create_server() -> FastMCP:
    _configure_logging()
    settings = get_settings()

    mcp = FastMCP(
        name=settings.server.name,
        lifespan=_lifespan,
    )

    register_query_tools(mcp)
    register_schema_tools(mcp)
    register_schema_resources(mcp)
    register_prompts(mcp)

    return mcp


def main() -> None:
    server = create_server()
    cfg = get_settings().server

    if cfg.transport == "stdio":
        server.run(transport="stdio")

    elif cfg.transport == "sse":
        logger.info(
            "Iniciando SSE em http://%s:%s/sse  (MCP via HTTP)",
            cfg.host, cfg.port,
        )
        server.run(transport="sse", host=cfg.host, port=cfg.port)

    elif cfg.transport == "streamable-http":
        logger.info(
            "Iniciando streamable-http em http://%s:%s/mcp  (MCP via HTTP)",
            cfg.host, cfg.port,
        )
        server.run(transport="streamable-http", host=cfg.host, port=cfg.port)


if __name__ == "__main__":
    main()
