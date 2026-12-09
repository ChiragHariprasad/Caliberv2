from functools import lru_cache

from pydantic import AliasChoices, Field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


DEFAULT_LOCAL_CORS_ORIGINS = "http://localhost:5173,http://127.0.0.1:5173,http://localhost:3000"
_LOCAL_DEV_ENVS = frozenset({"development", "dev", "local", "test"})
_EXTERNAL_ENVS = frozenset({"production", "prod", "staging", "external"})
_LOOPBACK_HOSTS = frozenset({"127.0.0.1", "localhost", "::1"})
_WEAK_API_KEYS = frozenset({"changeme", "default", "secret", "password", "test", "pulse", "demo", "dev-key"})


class Settings(BaseSettings):
    """Runtime configuration. Kafka is the default operational transport."""

    model_config = SettingsConfigDict(
        env_file=(".env", "../.env", "../../.env"),
        env_prefix="PULSE_",
        extra="ignore"
    )

    env: str = "development"
    host: str = Field(
        default="127.0.0.1",
        description="Bind host for HTTP server (non-loopback requires API key & explicit CORS)",
        validation_alias=AliasChoices("PULSE_HOST", "HOST"),
    )
    port: int = Field(
        default=8000,
        ge=1,
        le=65535,
        validation_alias=AliasChoices("PULSE_PORT", "PORT"),
    )
    log_level: str = "INFO"
    transport_mode: str = Field(
        default="KAFKA",
        description="Transport mode: KAFKA (fail-fast if broker unavailable), MEMORY (unit tests), SIMULATOR",
        validation_alias=AliasChoices("PULSE_TRANSPORT_MODE", "TRANSPORT_MODE"),
    )
    kafka_bootstrap_servers: str = Field(
        # 1-broker demo (docker-compose.kafka.yml default). Resilience profile: localhost:19092,localhost:19093,localhost:19094
        default="localhost:9092",
        validation_alias=AliasChoices("CALIBRE_KAFKA_BOOTSTRAP", "PULSE_KAFKA_BOOTSTRAP_SERVERS", "KAFKA_BOOTSTRAP_SERVERS")
    )
    kafka_group_id: str = "pulse-api-v1"
    kafka_required: bool = True
    kafka_auto_create_topics: bool = False
    driver_partitions: int = Field(
        default=3,  # justified from measured throughput in docs/REMEDIATION_LOG.md (Phase 3)
        validation_alias=AliasChoices("CALIBRE_DRIVER_PARTITIONS", "DRIVER_PARTITIONS")
    )
    flink_kafka_bootstrap: str = Field(
        default="kafka:29092",  # as seen from inside the Flink containers
        validation_alias=AliasChoices("PULSE_FLINK_KAFKA_BOOTSTRAP", "FLINK_KAFKA_BOOTSTRAP"),
    )
    flink_rest_url: str = Field(
        default="http://127.0.0.1:8081",
        validation_alias=AliasChoices("PULSE_FLINK_REST_URL", "FLINK_REST_URL"),
    )
    container_prefix: str = Field(
        default="", validation_alias="CALIBRE_CONTAINER_PREFIX", pattern=r"^(?:[a-zA-Z0-9][a-zA-Z0-9_.-]*)?$"
    )
    flink_enabled: bool = True
    flink_required: bool = Field(
        default=False,
        description="Whether a running Flink cluster is strictly required in KAFKA mode",
        validation_alias=AliasChoices("PULSE_FLINK_REQUIRED", "FLINK_REQUIRED"),
    )
    sia_wal_path: str | None = Field(
        default="data/sia_ledger.sqlite",
        description="SQLite WAL persistence path for SIA Core v3 ledger & hash chains (None disables disk WAL)",
        validation_alias=AliasChoices("PULSE_SIA_WAL_PATH", "SIA_WAL_PATH"),
    )
    cors_origins: str = DEFAULT_LOCAL_CORS_ORIGINS
    control_api_key: str = Field(
        default="",
        description="API key required for mutating control routes when non-empty or required by posture",
        validation_alias=AliasChoices("PULSE_API_KEY", "PULSE_CONTROL_API_KEY"),
    )
    require_control_auth: bool = Field(
        default=False,
        description="Fail closed on startup and control mutations unless a strong control API key is configured",
        validation_alias=AliasChoices("PULSE_REQUIRE_CONTROL_AUTH", "PULSE_REQUIRE_AUTH"),
    )
    max_sse_listeners: int = Field(default=64, ge=1, le=500)
    default_replay_speed: float = Field(default=1.0, gt=0, le=32)
    # LLM / Race Analyst. Single source of truth: these defaults + pulse/llm/registry.py; `.env.example` must agree
    # (tests/test_llm_infrastructure.py). The LLM is off by default and the app never needs it.
    llm_enabled: bool = False
    llm_model: str = "openai/gpt-oss-120b"
    llm_daily_spend_cap_usd: float | None = Field(default=None, ge=0)
    groq_api_key: str = Field(
        default="", repr=False,  # never in repr/log lines of the settings object
        validation_alias=AliasChoices("PULSE_GROQ_API_KEY", "GROQ_API_KEY")
    )
    analyst_enabled: bool = False
    analyst_log_prompts: bool = False
    analyst_audit_dir: str = "data/analyst_audit"

    @field_validator("llm_model", mode="before")
    @classmethod
    def _registered_model(cls, v: object) -> str:
        from pulse.llm.registry import DEFAULT_MODEL, MODELS, entry_for_model_id

        v = str(v or "").strip() or DEFAULT_MODEL
        if v in MODELS:  # registry key form, e.g. groq:gpt-oss-120b
            v = MODELS[v].model_id
        if entry_for_model_id(v) is None:
            raise ValueError(f"PULSE_LLM_MODEL={v!r} is not in pulse/llm/registry.py")
        return v

    @field_validator("llm_daily_spend_cap_usd", mode="before")
    @classmethod
    def _blank_cap(cls, v: object) -> object:
        return None if isinstance(v, str) and not v.strip() else v

    @property
    def cors_origin_list(self) -> list[str]:
        return [origin.strip() for origin in self.cors_origins.split(",") if origin.strip()]

    @property
    def is_local_dev_env(self) -> bool:
        return self.env.strip().lower() in _LOCAL_DEV_ENVS

    @property
    def is_external_env(self) -> bool:
        return self.env.strip().lower() in _EXTERNAL_ENVS

    @property
    def is_non_loopback_host(self) -> bool:
        return self.host.strip().lower() not in _LOOPBACK_HOSTS

    @property
    def requires_control_auth(self) -> bool:
        return self.require_control_auth or not self.is_local_dev_env or self.is_non_loopback_host

    def validate_security_posture(self) -> None:
        """Fail closed when auth is required or when exposed externally with local dev defaults."""
        origins = self.cors_origin_list
        if "*" in origins:
            raise ValueError("Security configuration error: wildcard CORS origin '*' is forbidden with credentialed endpoints")
        if not origins:
            raise ValueError("Security configuration error: PULSE_CORS_ORIGINS cannot be empty")

        key = (self.control_api_key or "").strip()
        if self.requires_control_auth:
            if not key:
                raise ValueError(
                    "Security configuration error: PULSE_API_KEY / PULSE_CONTROL_API_KEY must be configured "
                    f"when authentication is required (env={self.env!r}, host={self.host!r}, "
                    f"require_control_auth={self.require_control_auth})"
                )
            if len(key) < 16 or key.lower() in _WEAK_API_KEYS:
                raise ValueError(
                    "Security configuration error: PULSE_API_KEY / PULSE_CONTROL_API_KEY must be at least "
                    "16 non-placeholder characters when authentication is required"
                )

        if self.is_external_env or self.is_non_loopback_host:
            if self.cors_origins.strip() == DEFAULT_LOCAL_CORS_ORIGINS:
                raise ValueError(
                    "Security configuration error: externally exposed or non-loopback configuration cannot "
                    "run with default permissive local-development CORS origins; set explicit PULSE_CORS_ORIGINS"
                )
        if self.is_external_env:
            if any("localhost" in o.lower() or "127.0.0.1" in o or "[::1]" in o for o in origins):
                raise ValueError(
                    "Security configuration error: localhost CORS origins are forbidden in production/staging/external env"
                )


@lru_cache
def get_settings() -> Settings:
    return Settings()
