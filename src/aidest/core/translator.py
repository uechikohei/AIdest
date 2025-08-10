"""
Translation Engine

Core translation functionality with AI provider integration.
"""

import re
from typing import Dict, Any, Optional

from ..providers.manager import AIProviderManager
from ..utils.language_detector import LanguageDetector


class TranslationEngine:
    """Core translation engine with AI provider management."""
    
    def __init__(self, config: Dict[str, Any], logger=None):
        self.config = config
        self.logger = logger
        
        # Initialize AI provider manager
        self.ai_manager = AIProviderManager(config, logger)
        
        # Initialize language detector
        self.language_detector = LanguageDetector()
        
        if self.logger:
            self.logger.info(f"[Translator] Initialized with {self.ai_manager}")
    
    def translate(self, text: str, mode: str = 'auto') -> str:
        """
        Translate text between English and Japanese.
        
        Args:
            text: Text to translate
            mode: Translation mode ('auto', 'en2ja', 'ja2en')
            
        Returns:
            Translated text with formatting
        """
        if not text or not text.strip():
            return "⚠️  Please provide text to translate"
        
        text = text.strip()
        
        try:
            # Get translation from AI provider
            response = self.ai_manager.translate(text, mode)
            
            # Format response
            return self._format_translation_response(text, response)
            
        except Exception as e:
            error_msg = f"❌ Translation failed: {e}"
            if self.logger:
                self.logger.error(f"[Translator] {error_msg}")
            return error_msg
    
    def explain(self, text: str) -> str:
        """
        Provide detailed explanation of text for learning purposes.
        
        Args:
            text: Text to explain
            
        Returns:
            Detailed explanation with grammar, vocabulary, and examples
        """
        if not text or not text.strip():
            return "⚠️  Please provide text to explain"
        
        text = text.strip()
        
        try:
            # Get explanation from AI provider
            response = self.ai_manager.explain(text)
            
            # Format explanation response
            return self._format_explanation_response(text, response)
            
        except Exception as e:
            error_msg = f"❌ Explanation failed: {e}"
            if self.logger:
                self.logger.error(f"[Translator] {error_msg}")
            return error_msg
    
    def detect_language(self, text: str) -> str:
        """
        Detect the language of input text.
        
        Args:
            text: Text to analyze
            
        Returns:
            Language code ('en' or 'ja')
        """
        return self.language_detector.detect(text)
    
    def _format_translation_response(self, original_text: str, response) -> str:
        """Format translation response for CLI display."""
        # Detect input language for display
        source_lang = self.detect_language(original_text)
        lang_flag = "🇯🇵" if source_lang == "ja" else "🇺🇸"
        target_flag = "🇺🇸" if source_lang == "ja" else "🇯🇵"
        
        # Clean up translated text
        translated = response.translated_text.strip()
        
        # Basic formatting
        result = f"{target_flag} {translated}"
        
        # Add provider info if verbose logging
        if self.logger and hasattr(response, 'provider_name'):
            result += f"\n   (via {response.provider_name})"
        
        return result
    
    def _format_explanation_response(self, original_text: str, response) -> str:
        """Format explanation response for CLI display."""
        source_lang = self.detect_language(original_text)
        lang_flag = "🇯🇵" if source_lang == "ja" else "🇺🇸"
        
        explanation = response.explanation or response.translated_text
        
        # Add header
        result = f"📚 **Explanation for:** {lang_flag} \"{original_text}\"\n\n"
        result += explanation
        
        # Add provider info
        if hasattr(response, 'provider_name'):
            result += f"\n\n   (via {response.provider_name})"
        
        return result
    
    def get_provider_status(self) -> str:
        """Get current AI provider status for display."""
        status = self.ai_manager.get_provider_status()
        
        result = "🤖 **AI Provider Status:**\n"
        
        for name, info in status.items():
            status_icon = "✅" if info['available'] else "❌"
            result += f"   {status_icon} {name.title()}\n"
        
        available_providers = self.ai_manager.get_available_providers()
        result += f"\n📊 {len(available_providers)} of {len(status)} providers available"
        
        if available_providers:
            primary = self.ai_manager.get_primary_provider()
            if primary:
                result += f"\n🎯 Primary: {primary.name.title()}"
        
        return result
    
    def is_available(self) -> bool:
        """Check if translation service is available."""
        return len(self.ai_manager.get_available_providers()) > 0