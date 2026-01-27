"""Google Gemini provider integration using google-genai v1.x SDK."""

from typing import List, Dict
from google import genai
from google.genai import types
from .base import Provider, ProviderResponse


class GoogleProvider(Provider):
    """Provider for Google's Gemini models."""

    def __init__(self, api_key: str):
        """Initialize Google provider.

        Args:
            api_key: Google API key
        """
        super().__init__(api_key)
        self.client = genai.Client(api_key=api_key)

    async def query(
        self,
        model: str,
        messages: List[Dict[str, str]],
        timeout: float = 120.0
    ) -> ProviderResponse:
        """Query Gemini API.

        Args:
            model: Gemini model identifier (e.g., 'gemini-3.0-pro', 'gemini-2.5-flash-lite')
            messages: List of message dicts with 'role' and 'content'
            timeout: Request timeout in seconds

        Returns:
            ProviderResponse with normalized response
        """
        try:
            # Convert messages to google-genai Content format
            contents = []
            for msg in messages:
                role = "model" if msg["role"] == "assistant" else msg["role"]
                contents.append(types.Content(
                    role=role,
                    parts=[types.Part(text=msg["content"])]
                ))

            # Use async API
            response = await self.client.aio.models.generate_content(
                model=model,
                contents=contents,
                config=types.GenerateContentConfig(
                    http_options=types.HttpOptions(timeout=int(timeout * 1000))
                )
            )

            content = response.text if response.text else ""

            return ProviderResponse(
                content=content,
                model=model,
                provider="google",
                reasoning=None,
                error=None
            )

        except Exception as e:
            error_msg = f"Google API error: {str(e)}"
            print(error_msg)
            return ProviderResponse(
                content="",
                model=model,
                provider="google",
                reasoning=None,
                error=error_msg
            )

    def get_provider_name(self) -> str:
        """Get provider name.

        Returns:
            'google'
        """
        return "google"

    async def list_models(self) -> List[Dict[str, str]]:
        """List available Gemini models.

        Returns:
            List of dicts with 'id' and 'name' keys
        """
        result = []
        # Exclude patterns for non-chat models
        exclude_patterns = ["tts", "image", "robotics", "computer-use"]

        async for model in await self.client.aio.models.list():
            # Filter for chat-capable Gemini models
            supported = model.supported_actions or []
            if "generateContent" not in supported:
                continue
            model_id = model.name.replace("models/", "") if model.name else ""
            if not model_id.startswith("gemini-"):
                continue
            # Skip models with excluded patterns
            if any(pattern in model_id.lower() for pattern in exclude_patterns):
                continue
            result.append({
                "id": model_id,
                "name": model.display_name if model.display_name else model_id
            })

        # Sort by id for consistent ordering (newest first)
        result.sort(key=lambda x: x["id"], reverse=True)
        return result
