"""Configuration for the LLM Council."""

import os
from dotenv import load_dotenv

load_dotenv()

# Provider API keys
ANTHROPIC_API_KEY = os.getenv("ANTHROPIC_API_KEY")
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY")

# Council members and chairman
# Use environment variable to control production vs testing models
USE_PRODUCTION_MODELS = os.getenv("USE_PRODUCTION_MODELS", "false").lower() == "true"

if USE_PRODUCTION_MODELS:
    # Production models - latest and most powerful
    COUNCIL_MODELS = [
        "claude-opus-4-5-20251101",    # $5/1M input - most powerful
        "gpt-5.2",                      # $1.75/1M input - latest GPT
        "gemini-3.0-pro",               # Google's flagship
    ]
    CHAIRMAN_MODEL = "claude-opus-4-5-20251101"  # Use the most powerful for synthesis
else:
    # Testing models (85-90% cheaper) for local development
    COUNCIL_MODELS = [
        "gpt-5-mini",                  # $0.25/1M input (86% cheaper)
        "gemini-2.5-flash-lite",       # ~90% cheaper
        "claude-haiku-4-5-20251001",   # $1/1M input (80% cheaper)
    ]
    CHAIRMAN_MODEL = "claude-haiku-4-5-20251001"

# Models grouped by provider (for UI selection)
MODELS_BY_PROVIDER = {
    "anthropic": [
        {"id": "claude-opus-4-5-20251101", "name": "Claude Opus 4.5"},
        {"id": "claude-sonnet-4-5-20250929", "name": "Claude Sonnet 4.5"},
        {"id": "claude-haiku-4-5-20251001", "name": "Claude Haiku 4.5"},
    ],
    "openai": [
        {"id": "gpt-5.2", "name": "GPT-5.2"},
        {"id": "gpt-5.2-instant", "name": "GPT-5.2 Instant"},
        {"id": "gpt-5-mini", "name": "GPT-5 Mini"},
    ],
    "google": [
        {"id": "gemini-3.0-pro", "name": "Gemini 3.0 Pro"},
        {"id": "gemini-3-pro-latest", "name": "Gemini 3 Pro Latest"},
        {"id": "gemini-2.5-flash-lite", "name": "Gemini 2.5 Flash Lite"},
    ],
}

# Model to provider mapping
MODEL_PROVIDER_MAP = {
    # OpenAI models
    "gpt-5.2": "openai",
    "gpt-5.2-instant": "openai",
    "gpt-5-mini": "openai",

    # Google models
    "gemini-3.0-pro": "google",
    "gemini-3-pro-latest": "google",
    "gemini-2.5-flash-lite": "google",

    # Anthropic models
    "claude-opus-4-5-20251101": "anthropic",
    "claude-sonnet-4-5-20250929": "anthropic",
    "claude-haiku-4-5-20251001": "anthropic",
}

# Data directory for conversation storage
DATA_DIR = "data/conversations"
