"""
Settings — resolução de configuração em três camadas (prioridade decrescente):

  1. DATABASE_URL  (DSN completo, ex: postgresql://user:pass@host:5432/db)
  2. POSTGRES_*    (vars individuais)
  3. valores padrão (localhost:5432/postgres)

Transporte MCP:
  MCP_TRANSPORT=stdio   → stdin/stdout  (Claude Code, Claude Desktop)
  MCP_TRANSPORT=sse     → HTTP SSE      (LangChain, LlamaIndex, agentes HTTP)
  MCP_TRANSPORT=streamable-http → HTTP streaming (agentes modernos)
"""

from __future__ import annotations

from urllib.parse import urlparse

from pydantic import Field, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

TRANSPORTS = {"stdio", "sse", "streamable-http"}


class DatabaseSettings(BaseSettings):
    # Aceita DSN completo OU vars individuais
    database_url: str | None = Field(None, alias="DATABASE_URL")

    host: str = Field("localhost", alias="POSTGRES_HOST")
    port: int = Field(5432, alias="POSTGRES_PORT")
    db: str = Field("postgres", alias="POSTGRES_DB")
    user: str = Field("postgres", alias="POSTGRES_USER")
    password: str = Field("", alias="POSTGRES_PASSWORD")

    min_pool_size: int = Field(2, alias="POSTGRES_MIN_POOL_SIZE")
    max_pool_size: int = Field(10, alias="POSTGRES_MAX_POOL_SIZE")
    command_timeout: int = Field(60, alias="POSTGRES_COMMAND_TIMEOUT")

    allowed_schemas_raw: str = Field("public", alias="POSTGRES_ALLOWED_SCHEMAS")
    allow_writes: bool = Field(False, alias="POSTGRES_ALLOW_WRITES")

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        populate_by_name=True,
        extra="ignore",
    )

    @model_validator(mode="after")
    def _parse_database_url(self) -> "DatabaseSettings":
        """Se DATABASE_URL fornecida, extrai host/port/db/user/password dela."""
        if not self.database_url:
            return self
        parsed = urlparse(self.database_url)
        if parsed.hostname:
            self.host = parsed.hostname
        if parsed.port:
            self.port = parsed.port
        if parsed.path and parsed.path.lstrip("/"):
            self.db = parsed.path.lstrip("/")
        if parsed.username:
            self.user = parsed.username
        if parsed.password:
            self.password = parsed.password
        return self

    @property
    def allowed_schemas(self) -> list[str]:
        return [s.strip() for s in self.allowed_schemas_raw.split(",") if s.strip()]

    @property
    def dsn(self) -> str:
        """DSN sempre derivado dos campos resolvidos — nunca hardcoded."""
        from urllib.parse import quote_plus
        return (
            f"postgresql://{quote_plus(self.user)}:{quote_plus(self.password)}"
            f"@{self.host}:{self.port}/{self.db}"
        )

    @property
    def safe_dsn(self) -> str:
        """DSN sem password — seguro para logs."""
        return f"postgresql://{self.user}:***@{self.host}:{self.port}/{self.db}"


class ServerSettings(BaseSettings):
    name: str = Field("postgres-mcp", alias="MCP_SERVER_NAME")
    log_level: str = Field("INFO", alias="MCP_LOG_LEVEL")

    # Transporte: stdio | sse | streamable-http
    transport: str = Field("stdio", alias="MCP_TRANSPORT")

    # Usado apenas quando transport != stdio
    host: str = Field("0.0.0.0", alias="MCP_HOST")
    port: int = Field(8080, alias="MCP_PORT")

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        populate_by_name=True,
        extra="ignore",
    )

    @model_validator(mode="after")
    def _validate_transport(self) -> "ServerSettings":
        if self.transport not in TRANSPORTS:
            raise ValueError(
                f"MCP_TRANSPORT='{self.transport}' inválido. "
                f"Opções: {', '.join(sorted(TRANSPORTS))}"
            )
        return self


class Settings(BaseSettings):
    database: DatabaseSettings = Field(default_factory=DatabaseSettings)
    server: ServerSettings = Field(default_factory=ServerSettings)

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )


_settings: Settings | None = None


def get_settings() -> Settings:
    global _settings
    if _settings is None:
        _settings = Settings()
    return _settings


def reset_settings() -> None:
    """Limpa o singleton — útil em testes para trocar configuração."""
    global _settings
    _settings = None
