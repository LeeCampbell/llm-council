"""Model discovery service for fetching available models from providers."""

from typing import Dict, List, Any
from .providers.anthropic_provider import AnthropicProvider
from .providers.openai_provider import OpenAIProvider
from .providers.google_provider import GoogleProvider
from .config import ANTHROPIC_API_KEY, OPENAI_API_KEY, GOOGLE_API_KEY

# Cache for discovered models
_models_by_provider: Dict[str, List[Dict[str, str]]] = {}
_model_provider_map: Dict[str, str] = {}
_models_flat: List[Dict[str, Any]] = []


def _classify_model_status(model_id: str, model_name: str) -> Dict[str, bool]:
    """Classify if model is beta/experimental/legacy based on name patterns.

    Args:
        model_id: Model identifier
        model_name: Model display name

    Returns:
        Dict with is_beta and is_legacy flags
    """
    model_lower = (model_id + model_name).lower()

    # Patterns indicating beta/experimental status
    beta_patterns = ["beta", "preview", "experimental", "exp-", "-exp"]

    # Patterns indicating legacy/older models
    legacy_patterns = ["claude-3-", "gpt-3.5", "gpt-4-", "gemini-1", "gemini-2.0"]

    is_beta = any(p in model_lower for p in beta_patterns)
    is_legacy = any(p in model_lower for p in legacy_patterns)

    return {"is_beta": is_beta, "is_legacy": is_legacy}


async def discover_models():
    """Fetch models from all available providers on startup."""
    global _models_by_provider, _model_provider_map, _models_flat

    _models_by_provider = {}
    _model_provider_map = {}
    _models_flat = []

    print("Discovering available models...")

    # Anthropic
    if ANTHROPIC_API_KEY:
        try:
            provider = AnthropicProvider(ANTHROPIC_API_KEY)
            models = await provider.list_models()
            _models_by_provider["anthropic"] = models
            for m in models:
                _model_provider_map[m["id"]] = "anthropic"
                status = _classify_model_status(m["id"], m["name"])
                _models_flat.append({
                    "id": m["id"],
                    "name": m["name"],
                    "provider": "anthropic",
                    **status
                })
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
                status = _classify_model_status(m["id"], m["name"])
                _models_flat.append({
                    "id": m["id"],
                    "name": m["name"],
                    "provider": "openai",
                    **status
                })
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
                status = _classify_model_status(m["id"], m["name"])
                _models_flat.append({
                    "id": m["id"],
                    "name": m["name"],
                    "provider": "google",
                    **status
                })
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


def get_models_flat() -> List[Dict[str, Any]]:
    """Get all models as a flat list with provider and status info.

    Returns:
        List of model dicts with id, name, provider, is_beta, is_legacy
    """
    return _models_flat
