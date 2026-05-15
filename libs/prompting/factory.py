from libs.config import settings
from libs.prompting.ollama_client import OllamaClient
from libs.prompting.gemini_client import GeminiClient


def create_llm_client():
    """
    Create and return the configured LLM client.
    """

    provider = settings.generation_provider.lower()

    if provider == "gemini":
        return GeminiClient()

    if provider == "ollama":
        return OllamaClient()

    raise ValueError(
        f"Unsupported generation provider: {provider}"
    )