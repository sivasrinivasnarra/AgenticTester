"""LLM provider abstraction for different language models."""

from abc import ABC, abstractmethod
from typing import List, Dict, Any, Optional
import openai
import google.generativeai as genai
from loguru import logger

import sys
from pathlib import Path
sys.path.append(str(Path(__file__).parent.parent))

from config import settings


class LLMProvider(ABC):
    """Abstract base class for LLM providers."""
    
    @abstractmethod
    def generate_response(self, prompt: str, **kwargs) -> str:
        """Generate response from the LLM."""
        pass
    
    @abstractmethod
    def is_available(self) -> bool:
        """Check if the LLM provider is available."""
        pass


class OpenAIProvider(LLMProvider):
    """OpenAI GPT provider."""
    
    def __init__(self, api_key: str = None, model: str = "gpt-4-turbo-preview"):
        self.api_key = api_key or settings.openai_api_key
        self.model = model
        self.client = None
        
        if self.api_key:
            self.client = openai.OpenAI(api_key=self.api_key)
    
    def is_available(self) -> bool:
        """Check if OpenAI API is available."""
        return self.client is not None and self.api_key is not None
    
    def generate_response(self, prompt: str, **kwargs) -> str:
        """Generate response using OpenAI API."""
        if not self.is_available():
            raise ValueError("OpenAI API key not configured")
        
        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": "You are an expert in 3GPP telecommunications standards and test case generation."},
                    {"role": "user", "content": prompt}
                ],
                max_tokens=kwargs.get('max_tokens', settings.max_tokens),
                temperature=kwargs.get('temperature', settings.temperature),
                top_p=kwargs.get('top_p', 1.0),
                frequency_penalty=kwargs.get('frequency_penalty', 0.0),
                presence_penalty=kwargs.get('presence_penalty', 0.0)
            )
            
            return response.choices[0].message.content
            
        except Exception as e:
            logger.error(f"Error generating response with OpenAI: {e}")
            raise


class GoogleProvider(LLMProvider):
    """Google Gemini provider."""
    
    def __init__(self, api_key: str = None, model: str = "gemini-pro"):
        self.api_key = api_key or settings.google_api_key
        self.model = model
        self.client = None
        
        if self.api_key:
            genai.configure(api_key=self.api_key)
            self.client = genai.GenerativeModel(self.model)
    
    def is_available(self) -> bool:
        """Check if Google API is available."""
        return self.client is not None and self.api_key is not None
    
    def generate_response(self, prompt: str, **kwargs) -> str:
        """Generate response using Google Gemini API."""
        if not self.is_available():
            raise ValueError("Google API key not configured")
        
        try:
            response = self.client.generate_content(
                prompt,
                generation_config=genai.types.GenerationConfig(
                    max_output_tokens=kwargs.get('max_tokens', settings.max_tokens),
                    temperature=kwargs.get('temperature', settings.temperature),
                    top_p=kwargs.get('top_p', 1.0),
                    top_k=kwargs.get('top_k', 1)
                )
            )
            
            return response.text
            
        except Exception as e:
            logger.error(f"Error generating response with Google: {e}")
            raise


class LLMFactory:
    """Factory for creating LLM providers."""
    
    @staticmethod
    def create_provider(provider_name: str = None, **kwargs) -> LLMProvider:
        """Create an LLM provider instance."""
        provider_name = provider_name or settings.default_llm_provider
        
        if provider_name.lower() == "openai":
            return OpenAIProvider(**kwargs)
        elif provider_name.lower() == "google":
            return GoogleProvider(**kwargs)
        else:
            raise ValueError(f"Unsupported LLM provider: {provider_name}")
    
    @staticmethod
    def get_available_providers() -> List[str]:
        """Get list of available LLM providers."""
        available = []
        
        # Check OpenAI
        try:
            openai_provider = OpenAIProvider()
            if openai_provider.is_available():
                available.append("openai")
        except:
            pass
        
        # Check Google
        try:
            google_provider = GoogleProvider()
            if google_provider.is_available():
                available.append("google")
        except:
            pass
        
        return available


class LLMManager:
    """Manager for LLM operations with fallback support."""
    
    def __init__(self, primary_provider: str = None):
        self.primary_provider = primary_provider or settings.default_llm_provider
        self.providers = {}
        self._initialize_providers()
    
    def _initialize_providers(self):
        """Initialize available LLM providers."""
        available_providers = LLMFactory.get_available_providers()
        
        for provider_name in available_providers:
            try:
                provider = LLMFactory.create_provider(provider_name)
                self.providers[provider_name] = provider
                logger.info(f"Initialized {provider_name} provider")
            except Exception as e:
                logger.warning(f"Failed to initialize {provider_name}: {e}")
    
    def generate_response(self, prompt: str, provider: str = None, **kwargs) -> str:
        """Generate response with fallback support."""
        # Try specified provider first
        if provider and provider in self.providers:
            try:
                return self.providers[provider].generate_response(prompt, **kwargs)
            except Exception as e:
                logger.warning(f"Primary provider {provider} failed: {e}")
        
        # Try primary provider
        if self.primary_provider in self.providers:
            try:
                return self.providers[self.primary_provider].generate_response(prompt, **kwargs)
            except Exception as e:
                logger.warning(f"Primary provider {self.primary_provider} failed: {e}")
        
        # Try any available provider
        for provider_name, provider_instance in self.providers.items():
            try:
                return provider_instance.generate_response(prompt, **kwargs)
            except Exception as e:
                logger.warning(f"Provider {provider_name} failed: {e}")
        
        raise RuntimeError("No LLM providers available")
    
    def get_available_providers(self) -> List[str]:
        """Get list of available providers."""
        return list(self.providers.keys())
    
    def is_available(self) -> bool:
        """Check if any provider is available."""
        return len(self.providers) > 0
