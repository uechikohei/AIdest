"""
Google Gemini AI Provider

Implementation for Google's Gemini API.
"""

import os
from typing import Dict, Any

try:
    import google.generativeai as genai
    from google.generativeai.types import HarmCategory, HarmBlockThreshold
    GEMINI_AVAILABLE = True
except ImportError:
    GEMINI_AVAILABLE = False

from .base import AIProvider, TranslationRequest, TranslationResponse


class GeminiProvider(AIProvider):
    """Google Gemini AI Provider."""
    
    def __init__(self, config: Dict[str, Any], logger=None):
        super().__init__(config, logger)
        self.model = None
        self._setup_client()
    
    def _setup_client(self):
        """Setup Gemini client with API key."""
        if not GEMINI_AVAILABLE:
            self._log_error("google-generativeai package not installed")
            return
            
        api_key = self.config.get('api_key') or os.getenv('GEMINI_API_KEY')
        if not api_key:
            self._log_error("No API key found for Gemini")
            return
            
        try:
            genai.configure(api_key=api_key)
            model_name = self.config.get('model', 'gemini-1.5-flash')
            
            generation_config = {
                'temperature': self.config.get('temperature', 0.3),
                'max_output_tokens': self.config.get('max_tokens', 2048),
            }
            
            safety_settings = {
                HarmCategory.HARM_CATEGORY_HATE_SPEECH: HarmBlockThreshold.BLOCK_NONE,
                HarmCategory.HARM_CATEGORY_HARASSMENT: HarmBlockThreshold.BLOCK_NONE,
                HarmCategory.HARM_CATEGORY_SEXUALLY_EXPLICIT: HarmBlockThreshold.BLOCK_NONE,
                HarmCategory.HARM_CATEGORY_DANGEROUS_CONTENT: HarmBlockThreshold.BLOCK_NONE,
            }
            
            self.model = genai.GenerativeModel(
                model_name=model_name,
                generation_config=generation_config,
                safety_settings=safety_settings
            )
            self._log_info(f"Initialized with model {model_name}")
            
        except Exception as e:
            self._log_error(f"Failed to initialize Gemini client: {e}")
            self.model = None
    
    def is_available(self) -> bool:
        """Check if Gemini is available."""
        return GEMINI_AVAILABLE and self.model is not None
    
    def translate(self, request: TranslationRequest) -> TranslationResponse:
        """Translate using Gemini API."""
        if not self.is_available():
            raise Exception("Gemini provider not available")
        
        try:
            prompt = self._build_prompt(request)
            self._log_debug(f"Sending prompt: {prompt}")
            
            response = self.model.generate_content(prompt)
            
            if not response.text:
                raise Exception("No response text from Gemini")
            
            # Parse response
            result = self._parse_response(response.text, request)
            result.provider_name = self.name
            
            self._log_info(f"Translation completed: {request.text[:50]}...")
            return result
            
        except Exception as e:
            self._log_error(f"Translation failed: {e}")
            raise
    
    def _build_prompt(self, request: TranslationRequest) -> str:
        """Build prompt for Gemini API."""
        text = request.text
        
        if request.mode == 'explain':
            return f"""
以下のテキストについて、英語学習者向けに詳しい解説をしてください：
"{text}"

以下の内容を含めて解説してください：
1. 翻訳（日本語でない場合は日本語に、日本語の場合は英語に翻訳）
2. 文法解説（文構造、時制、語順など）
3. 重要な語彙とその意味
4. よく使われる表現やコロケーション
5. 使用例（2〜3個の例文）
6. 関連する文化的背景（該当する場合）

回答は日本語で、分かりやすく段落分けして説明してください。
"""
        
        # Auto-detection prompt
        return f"""
Translate the following text. If it's Japanese, translate to English. If it's English, translate to Japanese.
Provide only the translation without additional explanation.

Text: "{text}"
"""
    
    def _parse_response(self, response_text: str, request: TranslationRequest) -> TranslationResponse:
        """Parse Gemini API response."""
        # Simple parsing for now - can be enhanced later
        translated_text = response_text.strip()
        
        # Detect languages based on content
        source_lang = self._detect_language(request.text)
        target_lang = 'ja' if source_lang == 'en' else 'en'
        
        if request.mode == 'explain':
            # For explanation mode, return the full explanation
            return TranslationResponse(
                translated_text=translated_text,
                source_lang=source_lang,
                target_lang=target_lang,
                explanation=translated_text,
                provider_name=self.name
            )
        
        return TranslationResponse(
            translated_text=translated_text,
            source_lang=source_lang,
            target_lang=target_lang,
            provider_name=self.name
        )
    
    def _detect_language(self, text: str) -> str:
        """Simple language detection."""
        # Check for Japanese characters
        japanese_chars = any('\u3040' <= char <= '\u309F' or  # Hiragana
                           '\u30A0' <= char <= '\u30FF' or  # Katakana  
                           '\u4E00' <= char <= '\u9FAF'     # Kanji
                           for char in text)
        
        return 'ja' if japanese_chars else 'en'