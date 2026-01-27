"""OpenAI GPT provider integration."""

from typing import List, Dict
from openai import AsyncOpenAI
from .base import Provider, ProviderResponse


class OpenAIProvider(Provider):
    """Provider for OpenAI's GPT models."""

    # Models that require the Responses API instead of Chat Completions
    RESPONSES_API_PATTERNS = ["-pro"]

    def __init__(self, api_key: str):
        """Initialize OpenAI provider.

        Args:
            api_key: OpenAI API key
        """
        super().__init__(api_key)
        self.client = AsyncOpenAI(api_key=api_key)

    def _uses_responses_api(self, model: str) -> bool:
        """Check if a model requires the Responses API."""
        model_lower = model.lower()
        return any(p in model_lower for p in self.RESPONSES_API_PATTERNS)

    async def query(
        self,
        model: str,
        messages: List[Dict[str, str]],
        timeout: float = 120.0
    ) -> ProviderResponse:
        """Query OpenAI API.

        Routes to Chat Completions or Responses API based on the model.

        Args:
            model: OpenAI model identifier (e.g., 'gpt-5.2', 'gpt-5.2-pro')
            messages: List of message dicts with 'role' and 'content'
            timeout: Request timeout in seconds

        Returns:
            ProviderResponse with normalized response
        """
        try:
            if self._uses_responses_api(model):
                return await self._query_responses_api(model, messages, timeout)
            else:
                return await self._query_chat_completions(model, messages, timeout)
        except Exception as e:
            error_msg = f"OpenAI API error: {str(e)}"
            print(error_msg)
            return ProviderResponse(
                content="",
                model=model,
                provider="openai",
                reasoning=None,
                error=error_msg
            )

    async def _query_chat_completions(
        self,
        model: str,
        messages: List[Dict[str, str]],
        timeout: float
    ) -> ProviderResponse:
        """Query using the Chat Completions API."""
        response = await self.client.chat.completions.create(
            model=model,
            messages=messages,
            timeout=timeout
        )

        content = response.choices[0].message.content or ""

        # Check for reasoning content (o-series models)
        reasoning = None
        if hasattr(response.choices[0].message, 'reasoning_content'):
            reasoning = response.choices[0].message.reasoning_content

        return ProviderResponse(
            content=content,
            model=model,
            provider="openai",
            reasoning=reasoning,
            error=None
        )

    async def _query_responses_api(
        self,
        model: str,
        messages: List[Dict[str, str]],
        timeout: float
    ) -> ProviderResponse:
        """Query using the Responses API (for -pro models)."""
        # Separate system instructions from conversation messages
        instructions = None
        input_messages = []
        for msg in messages:
            if msg["role"] == "system":
                instructions = msg["content"]
            else:
                input_messages.append({
                    "role": msg["role"],
                    "content": msg["content"]
                })

        kwargs = {
            "model": model,
            "input": input_messages,
            "timeout": timeout,
        }
        if instructions:
            kwargs["instructions"] = instructions

        response = await self.client.responses.create(**kwargs)
        content = response.output_text or ""

        return ProviderResponse(
            content=content,
            model=model,
            provider="openai",
            reasoning=None,
            error=None
        )

    def get_provider_name(self) -> str:
        """Get provider name.

        Returns:
            'openai'
        """
        return "openai"

    async def list_models(self) -> List[Dict[str, str]]:
        """List available GPT models.

        Returns:
            List of dicts with 'id' and 'name' keys
        """
        models = await self.client.models.list()
        result = []
        # Exclude patterns for non-chat models
        exclude_patterns = [
            "instruct", "vision", "audio", "realtime", "tts",
            "transcribe", "search", "image", "embedding", "codex",
        ]
        for model in models.data:
            model_id = model.id.lower()
            # Filter for GPT chat models only
            if not model.id.startswith("gpt-"):
                continue
            # Skip models with excluded patterns
            if any(pattern in model_id for pattern in exclude_patterns):
                continue
            # Create display name from id
            name = model.id.replace("-", " ").replace(".", " ").title()
            result.append({"id": model.id, "name": name})
        # Sort by id for consistent ordering
        result.sort(key=lambda x: x["id"], reverse=True)
        return result
