"""
Base AI Provider Interface

Abstract base class for all AI service providers.
"""

from abc import ABC, abstractmethod
from typing import Dict, Any, Optional
from dataclasses import dataclass


@dataclass
class TranslationRequest:
    """Request for translation service."""
    text: str
    source_lang: Optional[str] = None
    target_lang: Optional[str] = None
    mode: str = 'auto'  # auto, en2ja, ja2en, explain


@dataclass 
class TranslationResponse:
    """Response from translation service."""
    translated_text: str
    source_lang: str
    target_lang: str
    confidence: float = 1.0
    explanation: Optional[str] = None
    provider_name: str = ""


class AIProvider(ABC):
    """Abstract base class for AI service providers."""
    
    def __init__(self, config: Dict[str, Any], logger=None):
        """Initialize the provider with configuration."""
        self.config = config
        self.logger = logger
        self.name = self.__class__.__name__.replace('Provider', '').lower()
    
    @abstractmethod
    def is_available(self) -> bool:
        """Check if the provider is available and properly configured."""
        pass
    
    @abstractmethod
    def translate(self, request: TranslationRequest) -> TranslationResponse:
        """
        Translate text using this provider.
        
        Args:
            request: Translation request containing text and parameters
            
        Returns:
            TranslationResponse with translated text and metadata
            
        Raises:
            Exception: If translation fails
        """
        pass
    
    def explain(self, request: TranslationRequest) -> TranslationResponse:
        """
        Provide detailed explanation of text (grammar, usage, etc.).
        Default implementation calls translate with explain mode.
        """
        request.mode = 'explain'
        return self.translate(request)
    
    def _log_info(self, message: str):
        """Log info message if logger available."""
        if self.logger:
            self.logger.info(f"[{self.name}] {message}")
    
    def _log_error(self, message: str):
        """Log error message if logger available."""
        if self.logger:
            self.logger.error(f"[{self.name}] {message}")
    
    def _log_debug(self, message: str):
        """Log debug message if logger available."""
        if self.logger:
            self.logger.debug(f"[{self.name}] {message}")
    
    def __str__(self) -> str:
        """String representation of the provider."""
        return f"{self.name} ({'available' if self.is_available() else 'unavailable'})"