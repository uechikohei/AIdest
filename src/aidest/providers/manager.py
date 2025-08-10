"""
AI Provider Manager

Manages multiple AI providers with automatic fallback functionality.
"""

from typing import Dict, Any, List, Optional
from .base import AIProvider, TranslationRequest, TranslationResponse
from .gemini_provider import GeminiProvider
from .claude_provider import ClaudeProvider


class AIProviderManager:
    """Manages multiple AI providers with fallback support."""
    
    def __init__(self, config: Dict[str, Any], logger=None):
        self.config = config
        self.logger = logger
        self.providers: Dict[str, AIProvider] = {}
        self.provider_order: List[str] = []
        
        self._initialize_providers()
    
    def _initialize_providers(self):
        """Initialize all configured providers."""
        provider_classes = {
            'gemini': GeminiProvider,
            'claude': ClaudeProvider
        }
        
        # Get provider priority order
        self.provider_order = self.config.get('provider_priority', ['gemini', 'claude'])
        
        # Initialize each provider
        for provider_name in self.provider_order:
            if provider_name in provider_classes:
                provider_config = self.config.get(provider_name, {})
                
                if provider_config.get('enabled', True):
                    try:
                        provider_class = provider_classes[provider_name]
                        provider = provider_class(provider_config, self.logger)
                        self.providers[provider_name] = provider
                        
                        if self.logger:
                            available = "✓" if provider.is_available() else "✗"
                            self.logger.info(f"[Manager] {provider_name}: {available}")
                            
                    except Exception as e:
                        if self.logger:
                            self.logger.error(f"[Manager] Failed to initialize {provider_name}: {e}")
    
    def get_available_providers(self) -> List[str]:
        """Get list of currently available providers."""
        return [name for name, provider in self.providers.items() 
                if provider.is_available()]
    
    def get_primary_provider(self) -> Optional[AIProvider]:
        """Get the primary (first available) provider."""
        for provider_name in self.provider_order:
            if provider_name in self.providers:
                provider = self.providers[provider_name]
                if provider.is_available():
                    return provider
        return None
    
    def translate(self, text: str, mode: str = 'auto') -> TranslationResponse:
        """
        Translate text using the first available provider.
        Automatically falls back to next provider if current one fails.
        """
        request = TranslationRequest(text=text, mode=mode)
        
        last_exception = None
        
        for provider_name in self.provider_order:
            if provider_name not in self.providers:
                continue
                
            provider = self.providers[provider_name]
            
            if not provider.is_available():
                if self.logger:
                    self.logger.debug(f"[Manager] {provider_name} not available, skipping")
                continue
            
            try:
                if self.logger:
                    self.logger.info(f"[Manager] Attempting translation with {provider_name}")
                
                response = provider.translate(request)
                
                if self.logger:
                    self.logger.info(f"[Manager] Translation successful with {provider_name}")
                
                return response
                
            except Exception as e:
                last_exception = e
                if self.logger:
                    self.logger.warning(f"[Manager] {provider_name} failed: {e}, trying next provider")
                continue
        
        # If we get here, all providers failed
        available_providers = self.get_available_providers()
        error_msg = f"All providers failed. Available: {available_providers}"
        
        if last_exception:
            error_msg += f" Last error: {last_exception}"
        
        raise Exception(error_msg)
    
    def explain(self, text: str) -> TranslationResponse:
        """Get explanation using the first available provider."""
        return self.translate(text, mode='explain')
    
    def get_provider_status(self) -> Dict[str, Dict[str, Any]]:
        """Get status information for all providers."""
        status = {}
        
        for name, provider in self.providers.items():
            status[name] = {
                'available': provider.is_available(),
                'class': provider.__class__.__name__,
                'config': {
                    'enabled': self.config.get(name, {}).get('enabled', True)
                }
            }
        
        return status
    
    def __str__(self) -> str:
        """String representation of manager status."""
        available = self.get_available_providers()
        total = len(self.providers)
        return f"AIProviderManager: {len(available)}/{total} providers available {available}"