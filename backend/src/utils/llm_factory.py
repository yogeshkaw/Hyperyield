"""LLM Factory for multi-provider support."""
from typing import Optional
from langchain_openai import ChatOpenAI, AzureChatOpenAI
from langchain_anthropic import ChatAnthropic
import structlog

from src.config.settings import settings

logger = structlog.get_logger()


class LLMFactory:
    """
    Factory for creating LLM instances based on configuration.

    Supports:
    - OpenAI (ChatGPT)
    - Azure OpenAI
    - Anthropic (Claude)
    """

    @staticmethod
    def create_llm(
        provider: Optional[str] = None,
        model: Optional[str] = None,
        temperature: float = 0.7,
        **kwargs
    ):
        """
        Create LLM instance based on provider.

        Args:
            provider: LLM provider (openai, azure, anthropic). Defaults to settings.llm_provider
            model: Model name. Provider-specific defaults if not specified
            temperature: Sampling temperature (0.0-1.0)
            **kwargs: Additional provider-specific parameters

        Returns:
            Configured LLM instance

        Raises:
            ValueError: If provider is invalid or credentials are missing
        """
        provider = provider or settings.llm_provider

        logger.info(
            "Creating LLM instance",
            provider=provider,
            model=model,
            temperature=temperature
        )

        if provider == "openai":
            return LLMFactory._create_openai(model, temperature, **kwargs)
        elif provider == "azure":
            return LLMFactory._create_azure_openai(model, temperature, **kwargs)
        elif provider == "anthropic":
            return LLMFactory._create_anthropic(model, temperature, **kwargs)
        else:
            raise ValueError(
                f"Invalid LLM provider: {provider}. "
                f"Supported providers: openai, azure, anthropic"
            )

    @staticmethod
    def _create_openai(
        model: Optional[str] = None,
        temperature: float = 0.7,
        **kwargs
    ) -> ChatOpenAI:
        """Create OpenAI LLM instance."""
        if not settings.openai_api_key:
            raise ValueError(
                "OpenAI API key not configured. "
                "Set OPENAI_API_KEY in environment."
            )

        model = model or "gpt-4-turbo-preview"

        logger.info("Creating OpenAI LLM", model=model)

        return ChatOpenAI(
            api_key=settings.openai_api_key,
            model=model,
            temperature=temperature,
            **kwargs
        )

    @staticmethod
    def _create_azure_openai(
        model: Optional[str] = None,
        temperature: float = 0.7,
        **kwargs
    ) -> AzureChatOpenAI:
        """Create Azure OpenAI LLM instance."""
        if not settings.azure_openai_api_key:
            raise ValueError(
                "Azure OpenAI API key not configured. "
                "Set AZURE_OPENAI_API_KEY in environment."
            )

        if not settings.azure_openai_endpoint:
            raise ValueError(
                "Azure OpenAI endpoint not configured. "
                "Set AZURE_OPENAI_ENDPOINT in environment."
            )

        if not settings.azure_openai_deployment:
            raise ValueError(
                "Azure OpenAI deployment not configured. "
                "Set AZURE_OPENAI_DEPLOYMENT in environment."
            )

        # For Azure, model is typically the deployment name
        deployment = model or settings.azure_openai_deployment

        logger.info(
            "Creating Azure OpenAI LLM",
            deployment=deployment,
            endpoint=settings.azure_openai_endpoint
        )

        return AzureChatOpenAI(
            api_key=settings.azure_openai_api_key,
            azure_endpoint=settings.azure_openai_endpoint,
            deployment_name=deployment,
            api_version=settings.azure_openai_api_version,
            temperature=temperature,
            **kwargs
        )

    @staticmethod
    def _create_anthropic(
        model: Optional[str] = None,
        temperature: float = 0.7,
        **kwargs
    ) -> ChatAnthropic:
        """Create Anthropic LLM instance."""
        if not settings.anthropic_api_key:
            raise ValueError(
                "Anthropic API key not configured. "
                "Set ANTHROPIC_API_KEY in environment."
            )

        model = model or "claude-3-5-sonnet-20241022"

        logger.info("Creating Anthropic LLM", model=model)

        return ChatAnthropic(
            api_key=settings.anthropic_api_key,
            model=model,
            temperature=temperature,
            **kwargs
        )


# Convenience function for quick LLM creation
def get_llm(
    provider: Optional[str] = None,
    model: Optional[str] = None,
    temperature: float = 0.7,
    **kwargs
):
    """
    Get configured LLM instance.

    Convenience wrapper around LLMFactory.create_llm().

    Args:
        provider: LLM provider (openai, azure, anthropic)
        model: Model name
        temperature: Sampling temperature
        **kwargs: Additional parameters

    Returns:
        Configured LLM instance
    """
    return LLMFactory.create_llm(provider, model, temperature, **kwargs)
