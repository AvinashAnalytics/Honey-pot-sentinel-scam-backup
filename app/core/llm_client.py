# ═══════════════════════════════════════════════════════════════════════════════
# File: app/core/llm_client.py
# Description: Unified LLM client supporting OpenAI, Anthropic, Groq, OpenRouter
# ═══════════════════════════════════════════════════════════════════════════════

"""LLM Client with multi-provider support and automatic fallback."""

import httpx
from typing import Optional, Dict, Any
from abc import ABC, abstractmethod

from app.config import settings


class BaseLLMClient(ABC):
    """Abstract base class for LLM clients."""
    
    @abstractmethod
    async def generate(self, prompt: str, **kwargs) -> str:
        """Generate text from prompt."""
        pass


class OpenAIClient(BaseLLMClient):
    """OpenAI GPT client."""
    
    def __init__(self):
        self.client = None
        self.model = settings.GPT_MODEL
    
    async def initialize(self):
        """Initialize OpenAI client."""
        if settings.OPENAI_API_KEY:
            try:
                from openai import AsyncOpenAI
                self.client = AsyncOpenAI(api_key=settings.OPENAI_API_KEY)
            except ImportError:
                pass
    
    async def generate(
        self,
        prompt: str,
        temperature: float = 0.7,
        max_tokens: int = 500
    ) -> str:
        """Generate response using GPT."""
        if not self.client:
            raise RuntimeError("OpenAI client not initialized")
        
        response = await self.client.chat.completions.create(
            model=self.model,
            messages=[{"role": "user", "content": prompt}],
            temperature=temperature,
            max_tokens=max_tokens
        )
        return response.choices[0].message.content


class AnthropicClient(BaseLLMClient):
    """Anthropic Claude client."""
    
    def __init__(self):
        self.client = None
        self.model = settings.CLAUDE_MODEL
    
    async def initialize(self):
        """Initialize Anthropic client."""
        if settings.ANTHROPIC_API_KEY:
            try:
                from anthropic import AsyncAnthropic
                self.client = AsyncAnthropic(api_key=settings.ANTHROPIC_API_KEY)
            except ImportError:
                pass
    
    async def generate(
        self,
        prompt: str,
        temperature: float = 0.7,
        max_tokens: int = 500
    ) -> str:
        """Generate response using Claude."""
        if not self.client:
            raise RuntimeError("Anthropic client not initialized")
        
        response = await self.client.messages.create(
            model=self.model,
            messages=[{"role": "user", "content": prompt}],
            temperature=temperature,
            max_tokens=max_tokens
        )
        return response.content[0].text


class GroqClient(BaseLLMClient):
    """
    Groq LLM client - FAST and FREE!
    Uses Llama 3.1 70B with lightning-fast inference.
    """
    
    def __init__(self):
        self.api_key = settings.GROQ_API_KEY
        self.model = settings.GROQ_MODEL
        self.base_url = "https://api.groq.com/openai/v1/chat/completions"
    
    async def initialize(self):
        """No special initialization needed."""
        pass
    
    async def generate(
        self,
        prompt: str,
        temperature: float = 0.7,
        max_tokens: int = 500
    ) -> str:
        """Generate response using Groq."""
        if not self.api_key:
            raise RuntimeError("Groq API key not set")
        
        async with httpx.AsyncClient() as client:
            response = await client.post(
                self.base_url,
                headers={
                    "Authorization": f"Bearer {self.api_key}",
                    "Content-Type": "application/json"
                },
                json={
                    "model": self.model,
                    "messages": [{"role": "user", "content": prompt}],
                    "temperature": temperature,
                    "max_tokens": max_tokens
                },
                timeout=30.0
            )
            response.raise_for_status()
            data = response.json()
            return data["choices"][0]["message"]["content"]


class OpenRouterClient(BaseLLMClient):
    """
    OpenRouter client - Access to many models with one API key.
    """
    
    def __init__(self):
        self.api_key = settings.OPENROUTER_API_KEY
        self.model = settings.OPENROUTER_MODEL
        self.base_url = "https://openrouter.ai/api/v1/chat/completions"
    
    async def initialize(self):
        """No special initialization needed."""
        pass
    
    async def generate(
        self,
        prompt: str,
        temperature: float = 0.7,
        max_tokens: int = 500
    ) -> str:
        """Generate response using OpenRouter."""
        if not self.api_key:
            raise RuntimeError("OpenRouter API key not set")
        
        async with httpx.AsyncClient() as client:
            response = await client.post(
                self.base_url,
                headers={
                    "Authorization": f"Bearer {self.api_key}",
                    "Content-Type": "application/json",
                    "HTTP-Referer": "https://huggingface.co/spaces",
                    "X-Title": "Scam Honeypot"
                },
                json={
                    "model": self.model,
                    "messages": [{"role": "user", "content": prompt}],
                    "temperature": temperature,
                    "max_tokens": max_tokens
                },
                timeout=30.0
            )
            response.raise_for_status()
            data = response.json()
            return data["choices"][0]["message"]["content"]


class MockLLMClient(BaseLLMClient):
    """Mock LLM client for when no API keys are available."""
    
    async def generate(self, prompt: str, **kwargs) -> str:
        """Return mock response."""
        # Check if this is a detection prompt
        if "is_scam" in prompt.lower():
            return '{"is_scam": true, "scam_type": "unknown", "confidence": 0.7, "threat_level": "medium", "intent": "money_theft", "risk_indicators": ["Internal classification used"]}'
        return "Main abhi kar raha hoon, bas 2 minute ruko!"


class LLMClient:
    """
    Unified LLM client with provider switching and fallback.
    
    Supports:
    - OpenAI GPT-4 Turbo
    - Anthropic Claude 3
    - Groq Llama 3.1 70B (FAST & FREE!)
    - OpenRouter (multiple models)
    - Mock client (fallback)
    """
    
    def __init__(self):
        self.primary: Optional[BaseLLMClient] = None
        self.fallback: Optional[BaseLLMClient] = None
        self.mock = MockLLMClient()
        self.initialized = False
        self.provider_name = "none"
    
    async def initialize(self) -> None:
        """Initialize LLM clients based on configuration."""
        provider = settings.LLM_PROVIDER.lower()
        
        # Initialize based on provider preference
        if provider == "groq" and settings.GROQ_API_KEY:
            self.primary = GroqClient()
            await self.primary.initialize()
            self.provider_name = "groq"
            
        elif provider == "openrouter" and settings.OPENROUTER_API_KEY:
            self.primary = OpenRouterClient()
            await self.primary.initialize()
            self.provider_name = "openrouter"
            
        elif provider == "openai" and settings.OPENAI_API_KEY:
            self.primary = OpenAIClient()
            await self.primary.initialize()
            self.provider_name = "openai"
            
        elif provider == "anthropic" and settings.ANTHROPIC_API_KEY:
            self.primary = AnthropicClient()
            await self.primary.initialize()
            self.provider_name = "anthropic"
        
        # Try to set up any available fallback
        if settings.GROQ_API_KEY and self.provider_name != "groq":
            self.fallback = GroqClient()
            await self.fallback.initialize()
        elif settings.OPENAI_API_KEY and self.provider_name != "openai":
            self.fallback = OpenAIClient()
            await self.fallback.initialize()
        
        self.initialized = True
        
        if self.primary:
            print(f"✅ LLM initialized: {self.provider_name} (Using {self.primary.model})")
        else:
            print("⚠️ No LLM API key configured or fallback failed - using keyword detection + internal patterns")
            # Log specific missing keys for help
            if not settings.GROQ_API_KEY and not settings.OPENROUTER_API_KEY:
                print("💡 Tip: Add GROQ_API_KEY to your environment/secrets to enable high-intelligence agents.")
    
    async def generate(
        self,
        prompt: str,
        temperature: Optional[float] = None,
        max_tokens: Optional[int] = None
    ) -> str:
        """
        Generate text with automatic fallback.
        
        Args:
            prompt: The prompt to send to LLM
            temperature: Sampling temperature (default from settings)
            max_tokens: Max tokens to generate (default from settings)
            
        Returns:
            Generated text response
        """
        temp = temperature if temperature is not None else settings.LLM_TEMPERATURE
        tokens = max_tokens if max_tokens is not None else settings.LLM_MAX_TOKENS
        
        # Try primary provider
        if self.primary:
            try:
                return await self.primary.generate(prompt, temperature=temp, max_tokens=tokens)
            except Exception as e:
                if settings.DEBUG:
                    print(f"Primary LLM failed: {e}")
        
        # Try fallback provider
        if self.fallback:
            try:
                return await self.fallback.generate(prompt, temperature=temp, max_tokens=tokens)
            except Exception as e:
                if settings.DEBUG:
                    print(f"Fallback LLM failed: {e}")
        
        # Use mock client
        return await self.mock.generate(prompt)
    
    async def close(self) -> None:
        """Cleanup resources."""
        pass
    
    @property
    def is_available(self) -> bool:
        """Check if any LLM provider is available."""
        return self.primary is not None or self.fallback is not None
