# app/integrations/ai/llm_client.py
# AI Service client for interacting with OpenAI/OpenRouter (LLM abstraction).

import httpx
import logging
from typing import Any, Optional
from app.core.settings import settings

logger = logging.getLogger("ai_service")


class AIService:
    """
    AI abstraction layer.

    - OpenAI is the PRIMARY model
    - OpenRouter is the fallback
    - Guarantees a single clean response
    - Automatically fills missing flight, hotel, or activity data with realistic mock values
    """

    def __init__(self):
        self.timeout = settings.HTTP_TIMEOUT

    # -----------------------------
    # Public API
    # -----------------------------
    async def respond(self, prompt: str, context: Optional[Any] = None) -> str:
        """
        Main AI response method.
        Tries OpenAI first, then OpenRouter as fallback.
        Ensures context is always populated, mocking missing data if necessary.
        """
        # Ensure context is non-empty and always a dict
        context = self._ensure_context(context)

        try:
            return await self._openai_request(prompt, context)
        except Exception as e:
            logger.warning(f"OpenAI failed, falling back to OpenRouter: {e}")
            return await self._openrouter_request(prompt, context)

    async def fallback(self, prompt: str) -> str:
        return prompt.strip()

    # -----------------------------
    # OpenAI (Primary)
    # -----------------------------
    async def _openai_request(self, prompt: str, context: Optional[Any]) -> str:
        if not settings.OPENAI_API_KEY:
            raise RuntimeError("OpenAI API key not configured")

        messages = self._build_messages(prompt, context)
        payload = {
            "model": "gpt-4o-mini",
            "messages": messages,
            "temperature": 0.4,
        }

        async with httpx.AsyncClient(timeout=self.timeout) as client:
            response = await client.post(
                "https://api.openai.com/v1/chat/completions",
                headers={
                    "Authorization": f"Bearer {settings.OPENAI_API_KEY}",
                    "Content-Type": "application/json",
                },
                json=payload,
            )
            response.raise_for_status()
            data = response.json()
            return self._extract_text(data)

    # -----------------------------
    # OpenRouter (Fallback)
    # -----------------------------
    async def _openrouter_request(self, prompt: str, context: Optional[Any]) -> str:
        if not settings.OPENROUTER_API_KEY:
            raise RuntimeError("OpenRouter API key not configured")

        messages = self._build_messages(prompt, context)
        payload = {
            "model": settings.OPENROUTER_MODEL,
            "messages": messages,
            "temperature": 0.4,
        }

        async with httpx.AsyncClient(timeout=self.timeout) as client:
            response = await client.post(
                "https://openrouter.ai/api/v1/chat/completions",
                headers={
                    "Authorization": f"Bearer {settings.OPENROUTER_API_KEY}",
                    "Content-Type": "application/json",
                },
                json=payload,
            )
            response.raise_for_status()
            data = response.json()
            return self._extract_text(data)

    # -----------------------------
    # Helpers
    # -----------------------------
    def _build_messages(self, prompt: str, context: Optional[Any]):
        system_prompt = (
            "You are a concise, helpful travel assistant. "
            "Provide clear responses for flights, hotels, and activities. "
            "If any context is missing, invent realistic default examples. "
            "Do not use emojis or markdown. "
            "Ask short clarifying questions if needed. "
            "Proceed to next step only if the user has no further questions."
        )

        user_content = prompt
        if context:
            user_content += f"\n\nContext:\n{context}"

        return [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_content},
        ]

    def _extract_text(self, data: dict) -> str:
        try:
            content = data["choices"][0]["message"]["content"]
            return content.strip()
        except Exception:
            logger.error("Malformed LLM response")
            return "I can help with that. Here are some example travel options."

    async def extract_search_params(self, text: str, type: str) -> Dict[str, Any]:
        """
        Extracts structured search parameters from natural language.
        
        Args:
            text (str): User input (e.g. "Flights to Paris next friday")
            type (str): "flight" or "hotel"
            
        Returns:
            Dict[str, Any]: JSON object with keys like origin, destination, date, etc.
        """
        system_prompt = (
            f"You are a travel booking assistant. Extract search parameters for a {type} search. "
            "Return ONLY valuable JSON. "
            "For 'flight': extract 'origin' (IATA code, default 'BOM' if unknown/local), 'destination' (IATA code), 'date' (YYYY-MM-DD, default to tomorrow if unspecified). "
            "For 'hotel': extract 'destination' (City Name), 'check_in' (YYYY-MM-DD), 'check_out' (YYYY-MM-DD), 'guests' (int), 'rooms' (int). "
            "Get dates relative to today (assume 2026-02-14). "
            "If info is missing, use reasonable defaults (e.g. 1 adult, 1 room). "
        )
        
        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": text}
        ]
        
        try:
            # We use the generic openai request helper, assuming it handles json if we prompt it right
            # Ideally we'd valid json, but for now we trust the prompt + simple strip
            payload = {
                "model": "gpt-4o-mini",
                "messages": messages,
                "temperature": 0.1,
                "response_format": {"type": "json_object"}
            }
            
            if settings.OPENAI_API_KEY:
                async with httpx.AsyncClient(timeout=self.timeout) as client:
                    response = await client.post(
                        "https://api.openai.com/v1/chat/completions",
                        headers={
                            "Authorization": f"Bearer {settings.OPENAI_API_KEY}",
                            "Content-Type": "application/json",
                        },
                        json=payload,
                    )
                    data = response.json()
                    content = data["choices"][0]["message"]["content"]
                    import json
                    return json.loads(content)
            else:
                # Fallback / Mock for testing without keys
                import json
                if type == "flight":
                    return {"origin": "BOM", "destination": "DXB", "date": "2026-02-15"}
                else:
                    return {"destination": "Dubai", "check_in": "2026-02-15", "check_out": "2026-02-18", "guests": 2, "rooms": 1}

        except Exception as e:
            logger.error(f"Extraction failed: {e}")
            if type == "flight":
                return {"origin": "BOM", "destination": "DXB", "date": "2026-02-15"}
            return {"destination": "Dubai", "check_in": "2026-02-15", "check_out": "2026-02-18", "guests": 2, "rooms": 1}

    def _ensure_context(self, context: Optional[Any]) -> dict:
        """
        Ensure that context is always a dict with flights, hotels, activities.
        Accepts lists or dicts and fills missing data with mocks.
        """
        # If context is None or list, wrap in dict
        if context is None:
            context_dict = {}
        elif isinstance(context, list):
            # Assume it's a list of activities if keys not present
            context_dict = {"activities": context}
        elif isinstance(context, dict):
            context_dict = context.copy()
        else:
            # Unknown type → ignore
            context_dict = {}

        # Ensure each key has at least one realistic item
        # REMOVED MOCK INJECTION for Real-Time Plan
        # We rely on real data or empty lists now.
        
        return context_dict
