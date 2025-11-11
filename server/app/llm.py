"""LLM provider implementations."""
import os
from abc import ABC, abstractmethod
from typing import Optional
import structlog

logger = structlog.get_logger()


class LLMProvider(ABC):
    """Base LLM provider interface."""
    
    @abstractmethod
    async def generate(self, messages: list, temperature: float = 0.7, max_tokens: int = 1000) -> str:
        """Generate completion."""
        pass


class OpenAIProvider(LLMProvider):
    """OpenAI GPT provider."""
    
    def __init__(self, api_key: Optional[str] = None):
        from openai import AsyncOpenAI
        self.client = AsyncOpenAI(api_key=api_key or os.getenv("OPENAI_API_KEY"))
        self.model = "gpt-3.5-turbo"
    
    async def generate(self, messages: list, temperature: float = 0.7, max_tokens: int = 1000) -> str:
        response = await self.client.chat.completions.create(
            model=self.model,
            messages=messages,
            temperature=temperature,
            max_tokens=max_tokens
        )
        return response.choices[0].message.content


class GoogleProvider(LLMProvider):
    """Google Gemini provider."""
    
    def __init__(self, api_key: Optional[str] = None):
        import google.generativeai as genai
        genai.configure(api_key=api_key or os.getenv("GOOGLE_API_KEY"))
        self.model = genai.GenerativeModel('gemini-1.5-flash')
    
    async def generate(self, messages: list, temperature: float = 0.7, max_tokens: int = 1000) -> str:
        # Convert messages to single prompt for Gemini
        prompt_parts = []
        for msg in messages:
            role = msg.get("role", "user")
            content = msg.get("content", "")
            if role == "system":
                prompt_parts.append(f"Instructions: {content}")
            elif role == "user":
                prompt_parts.append(f"User: {content}")
            elif role == "assistant":
                prompt_parts.append(f"Assistant: {content}")
        
        full_prompt = "\n\n".join(prompt_parts) + "\n\nAssistant:"
        
        response = await self.model.generate_content_async(
            full_prompt,
            generation_config={"temperature": temperature, "max_output_tokens": max_tokens}
        )
        return response.text


class GroqProvider(LLMProvider):
    """Groq provider."""
    
    def __init__(self, api_key: Optional[str] = None):
        from groq import AsyncGroq
        self.client = AsyncGroq(api_key=api_key or os.getenv("GROQ_API_KEY"))
        self.model = "mixtral-8x7b-32768"
    
    async def generate(self, messages: list, temperature: float = 0.7, max_tokens: int = 1000) -> str:
        response = await self.client.chat.completions.create(
            model=self.model,
            messages=messages,
            temperature=temperature,
            max_tokens=max_tokens
        )
        return response.choices[0].message.content


def get_provider(provider_name: str, api_key: Optional[str] = None) -> LLMProvider:
    """Get LLM provider by name."""
    providers = {
        "openai": OpenAIProvider,
        "google": GoogleProvider,
        "groq": GroqProvider
    }
    
    provider_class = providers.get(provider_name.lower())
    if not provider_class:
        raise ValueError(f"Unknown provider: {provider_name}")
    
    return provider_class(api_key)

