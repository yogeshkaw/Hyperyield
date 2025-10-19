"""Application configuration settings."""
from pydantic_settings import BaseSettings
from typing import Optional


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    # Application
    app_name: str = "HyperYield"
    app_version: str = "1.0.0"
    debug: bool = False

    # Database (Optional - set to empty string to disable)
    database_url: Optional[str] = None
    redis_url: Optional[str] = None
    use_database: bool = True  # Set to False to run memory-only mode

    # MultiversX
    multiversx_network: str = "devnet"
    multiversx_api_url: str = "https://devnet-api.multiversx.com"
    multiversx_gateway_url: str = "https://devnet-gateway.multiversx.com"

    # Smart Contracts
    agent_auth_contract: Optional[str] = None
    xexchange_router: str = "erd1qqqqqqqqqqqqqpgqq66xk9gfr4esuhem3jru86wg5hvp33a62jps2fy57p"

    # LLM
    llm_provider: str = "openai"  # openai, azure, anthropic
    openai_api_key: Optional[str] = None
    anthropic_api_key: Optional[str] = None

    # Azure OpenAI
    azure_openai_api_key: Optional[str] = None
    azure_openai_endpoint: Optional[str] = None
    azure_openai_deployment: Optional[str] = None
    azure_openai_api_version: str = "2024-02-15-preview"

    # Vector DB
    pinecone_api_key: Optional[str] = None
    pinecone_environment: str = "us-east-1"

    # Monitoring
    sentry_dsn: Optional[str] = None
    log_level: str = "INFO"

    # Feature Flags
    enable_arbitrage: bool = True
    enable_yield_optimizer: bool = True
    max_concurrent_sessions: int = 10

    # xExchange Configuration
    xexchange_graphql_url: str = "https://graph.xexchange.com/graphql"
    xexchange_data_source: str = "real"  # "real" or "mock"

    # JewelSwap Configuration
    jewelswap_router: str = "erd1qqqqqqqqqqqqqpgqeel2kumf0r8ffyhth7pqdujjat9nx0862jps0wcp0k"
    jewelswap_api_url: str = "https://api.jewelswap.io"
    jewelswap_graphql_url: str = "https://graph.jewelswap.io/graphql"

    # Autoscale Configuration
    autoscale_router: str = "erd1qqqqqqqqqqqqqpgquu5rsa4ee6l4azz6vdu4hjp9g2qajpjz2jps3ntl0f"
    autoscale_api_url: str = "https://api.autoscale.finance"

    # CORS
    cors_origins: list[str] = ["http://localhost:3000", "https://hyperyield.vercel.app"]

    class Config:
        env_file = ".env"
        case_sensitive = False


# Global settings instance
settings = Settings()
