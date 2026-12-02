from dataclasses import dataclass
from typing import TYPE_CHECKING, Any

from app.models.responses import CandidateBatch, CritiqueReport

if TYPE_CHECKING:
    from app.config import Settings


@dataclass
class ModelSuite:
    generator: Any
    critic: Any
    refiner: Any


def _base_model(settings: "Settings", temperature: float) -> Any:
    provider = settings.llm_provider
    if provider == "openai":
        from langchain_openai import ChatOpenAI
        return ChatOpenAI(
            model=settings.llm_model,
            api_key=settings.llm_api_key,
            temperature=temperature,
            timeout=settings.request_timeout_seconds,
        )
    if provider == "azure_openai":
        from langchain_openai import AzureChatOpenAI
        if not settings.azure_openai_endpoint or not settings.azure_openai_deployment:
            raise ValueError("AZURE_OPENAI_ENDPOINT and AZURE_OPENAI_DEPLOYMENT are required")
        return AzureChatOpenAI(
            azure_endpoint=settings.azure_openai_endpoint,
            azure_deployment=settings.azure_openai_deployment,
            api_version=settings.azure_openai_api_version,
            api_key=settings.llm_api_key,
            temperature=temperature,
            timeout=settings.request_timeout_seconds,
        )
    if provider == "anthropic":
        try:
            from langchain_anthropic import ChatAnthropic
        except ImportError as exc:
            raise RuntimeError("Install the 'anthropic' project extra") from exc
        return ChatAnthropic(
            model=settings.llm_model,
            api_key=settings.llm_api_key,
            temperature=temperature,
            timeout=settings.request_timeout_seconds,
        )
    if provider == "google":
        try:
            from langchain_google_genai import ChatGoogleGenerativeAI
        except ImportError as exc:
            raise RuntimeError("Install the 'google' project extra") from exc
        if not settings.llm_api_key:
            raise ValueError(
                "LLM_API_KEY is required when LLM_PROVIDER=google. "
                "Create a Gemini API key in Google AI Studio and set it in .env."
            )
        return ChatGoogleGenerativeAI(
            model=settings.llm_model,
            google_api_key=settings.llm_api_key,
            temperature=temperature,
        )
    raise ValueError(f"Unsupported provider: {provider}")


def build_model_suite(settings: "Settings") -> ModelSuite:
    generator = _base_model(settings, settings.generation_temperature)
    critic = _base_model(settings, settings.critic_temperature)
    refiner = _base_model(settings, settings.generation_temperature)
    return ModelSuite(
        generator=generator.with_structured_output(CandidateBatch),
        critic=critic.with_structured_output(CritiqueReport),
        refiner=refiner.with_structured_output(CandidateBatch),
    )
