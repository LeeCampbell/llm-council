"""Model discovery service for fetching available models from providers."""

from typing import Dict, List
from .providers.anthropic_provider import AnthropicProvider
from .providers.openai_provider import OpenAIProvider
from .providers.google_provider import GoogleProvider
from .config import ANTHROPIC_API_KEY, OPENAI_API_KEY, GOOGLE_API_KEY

# Cache for discovered models
_models_by_provider: Dict[str, List[Dict[str, str]]] = {}
_model_provider_map: Dict[str, str] = {}


async def discover_models():
    """Fetch models from all available providers on startup."""
    global _models_by_provider, _model_provider_map

    _models_by_provider = {}
    _model_provider_map = {}

    print("Discovering available models...")

    # Anthropic
    if ANTHROPIC_API_KEY:
        try:
            provider = AnthropicProvider(ANTHROPIC_API_KEY)
            models = await provider.list_models()
            _models_by_provider["anthropic"] = models
            for m in models:
                _model_provider_map[m["id"]] = "anthropic"
            print(f"  Anthropic: {len(models)} models")
        except Exception as e:
            print(f"  Failed to fetch Anthropic models: {e}")
            _models_by_provider["anthropic"] = []
    else:
        print("  Anthropic: No API key configured")
        _models_by_provider["anthropic"] = []

    # OpenAI
    if OPENAI_API_KEY:
        try:
            provider = OpenAIProvider(OPENAI_API_KEY)
            models = await provider.list_models()
            _models_by_provider["openai"] = models
            for m in models:
                _model_provider_map[m["id"]] = "openai"
            print(f"  OpenAI: {len(models)} models")
        except Exception as e:
            print(f"  Failed to fetch OpenAI models: {e}")
            _models_by_provider["openai"] = []
    else:
        print("  OpenAI: No API key configured")
        _models_by_provider["openai"] = []

    # Google
    if GOOGLE_API_KEY:
        try:
            provider = GoogleProvider(GOOGLE_API_KEY)
            models = await provider.list_models()
            _models_by_provider["google"] = models
            for m in models:
                _model_provider_map[m["id"]] = "google"
            print(f"  Google: {len(models)} models")
        except Exception as e:
            print(f"  Failed to fetch Google models: {e}")
            _models_by_provider["google"] = []
    else:
        print("  Google: No API key configured")
        _models_by_provider["google"] = []

    total = sum(len(models) for models in _models_by_provider.values())
    print(f"Model discovery complete: {total} total models")


def get_models_by_provider() -> Dict[str, List[Dict[str, str]]]:
    """Get discovered models grouped by provider."""
    return _models_by_provider


def get_model_provider_map() -> Dict[str, str]:
    """Get mapping from model ID to provider name."""
    return _model_provider_map
