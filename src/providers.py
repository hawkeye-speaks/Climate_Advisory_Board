"""
Provider abstraction layer for multiple LLM APIs.
Add new providers by extending BaseProvider.
"""

import asyncio
from abc import ABC, abstractmethod
from typing import Optional
import os


class BaseProvider(ABC):
    """Abstract base class for LLM providers."""
    
    @abstractmethod
    async def query(self, system: str, user: str) -> str:
        """Send a query to the model and return the response."""
        pass
    
    @property
    @abstractmethod
    def name(self) -> str:
        """Return provider/model identifier."""
        pass


class AnthropicProvider(BaseProvider):
    """Anthropic Claude provider."""
    
    def __init__(self, api_key: str, model: str = "claude-sonnet-4-20250514"):
        try:
            import anthropic
            self.client = anthropic.AsyncAnthropic(api_key=api_key)
            self.model = model
        except ImportError:
            raise ImportError("Install anthropic: pip install anthropic")
    
    async def query(self, system: str, user: str) -> str:
        response = await self.client.messages.create(
            model=self.model,
            max_tokens=4096,
            system=system,
            messages=[{"role": "user", "content": user}]
        )
        return response.content[0].text
    
    @property
    def name(self) -> str:
        return f"anthropic/{self.model}"


class OpenAIProvider(BaseProvider):
    """OpenAI GPT provider."""
    
    def __init__(self, api_key: str, model: str = "gpt-4o"):
        try:
            from openai import AsyncOpenAI
            self.client = AsyncOpenAI(api_key=api_key)
            self.model = model
        except ImportError:
            raise ImportError("Install openai: pip install openai")
    
    async def query(self, system: str, user: str) -> str:
        response = await self.client.chat.completions.create(
            model=self.model,
            max_tokens=4096,
            messages=[
                {"role": "system", "content": system},
                {"role": "user", "content": user}
            ]
        )
        return response.choices[0].message.content
    
    @property
    def name(self) -> str:
        return f"openai/{self.model}"


class GoogleProvider(BaseProvider):
    """Google Gemini provider."""
    
    def __init__(self, api_key: str, model: str = "gemini-2.0-flash"):
        try:
            import google.generativeai as genai
            genai.configure(api_key=api_key)
            self.model_instance = genai.GenerativeModel(model)
            self.model = model
        except ImportError:
            raise ImportError("Install google-generativeai: pip install google-generativeai")
    
    async def query(self, system: str, user: str) -> str:
        # Gemini combines system + user in prompt
        combined = f"{system}\n\n---\n\nUser Query: {user}"
        response = await asyncio.to_thread(
            self.model_instance.generate_content, combined
        )
        return response.text
    
    @property
    def name(self) -> str:
        return f"google/{self.model}"


class DeepSeekProvider(BaseProvider):
    """DeepSeek provider (OpenAI-compatible API)."""
    
    def __init__(self, api_key: str, model: str = "deepseek-chat"):
        try:
            from openai import AsyncOpenAI
            self.client = AsyncOpenAI(
                api_key=api_key,
                base_url="https://api.deepseek.com/v1"
            )
            self.model = model
        except ImportError:
            raise ImportError("Install openai: pip install openai")
    
    async def query(self, system: str, user: str) -> str:
        response = await self.client.chat.completions.create(
            model=self.model,
            max_tokens=4096,
            messages=[
                {"role": "system", "content": system},
                {"role": "user", "content": user}
            ]
        )
        return response.choices[0].message.content
    
    @property
    def name(self) -> str:
        return f"deepseek/{self.model}"


class XAIProvider(BaseProvider):
    """xAI Grok provider (OpenAI-compatible API)."""
    
    def __init__(self, api_key: str, model: str = "grok-2"):
        try:
            from openai import AsyncOpenAI
            self.client = AsyncOpenAI(
                api_key=api_key,
                base_url="https://api.x.ai/v1"
            )
            self.model = model
        except ImportError:
            raise ImportError("Install openai: pip install openai")
    
    async def query(self, system: str, user: str) -> str:
        response = await self.client.chat.completions.create(
            model=self.model,
            max_tokens=4096,
            messages=[
                {"role": "system", "content": system},
                {"role": "user", "content": user}
            ]
        )
        return response.choices[0].message.content
    
    @property
    def name(self) -> str:
        return f"xai/{self.model}"


# Provider registry
PROVIDERS = {
    "anthropic": AnthropicProvider,
    "openai": OpenAIProvider,
    "google": GoogleProvider,
    "deepseek": DeepSeekProvider,
    "xai": XAIProvider,
}


def get_provider(provider_name: str, api_key: str, model: str) -> BaseProvider:
    """Factory function to get a provider instance."""
    if provider_name not in PROVIDERS:
        raise ValueError(f"Unknown provider: {provider_name}. Available: {list(PROVIDERS.keys())}")
    return PROVIDERS[provider_name](api_key, model)


def get_api_key(provider_name: str) -> Optional[str]:
    """Get API key from environment variables."""
    env_vars = {
        "anthropic": "ANTHROPIC_API_KEY",
        "openai": "OPENAI_API_KEY",
        "google": "GOOGLE_API_KEY",
        "deepseek": "DEEPSEEK_API_KEY",
        "xai": "XAI_API_KEY",
    }
    return os.environ.get(env_vars.get(provider_name, ""))
