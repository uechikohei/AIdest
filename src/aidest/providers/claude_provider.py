"""
Anthropic Claude AI Provider

Implementation for Anthropic's Claude API.
"""

import os
from typing import Dict, Any

try:
    import anthropic
    ANTHROPIC_AVAILABLE = True
except ImportError:
    ANTHROPIC_AVAILABLE = False

from .base import AIProvider, TranslationRequest, TranslationResponse


class ClaudeProvider(AIProvider):
    """Anthropic Claude AI Provider."""
    
    def __init__(self, config: Dict[str, Any], logger=None):
        super().__init__(config, logger)
        self.client = None
        self.model_name = config.get('model', 'claude-3-5-sonnet-20241022')
        self._setup_client()
    
    def _setup_client(self):
        """Setup Claude client with API key."""
        if not ANTHROPIC_AVAILABLE:
            self._log_error("anthropic package not installed")
            return
            
        api_key = self.config.get('api_key') or os.getenv('CLAUDE_API_KEY')
        if not api_key:
            self._log_error("No API key found for Claude")
            return
            
        try:
            self.client = anthropic.Anthropic(api_key=api_key)
            self._log_info(f"Initialized Claude client with model {self.model_name}")
            
        except Exception as e:
            self._log_error(f"Failed to initialize Claude client: {e}")
            self.client = None
    
    def is_available(self) -> bool:
        """Check if Claude is available."""
        return ANTHROPIC_AVAILABLE and self.client is not None
    
    def translate(self, request: TranslationRequest) -> TranslationResponse:
        """Translate using Claude API."""
        if not self.is_available():
            raise Exception("Claude provider not available")
        
        try:
            prompt = self._build_prompt(request)
            self._log_debug(f"Sending prompt to Claude: {request.text[:50]}...")
            
            response = self.client.messages.create(
                model=self.model_name,
                max_tokens=self.config.get('max_tokens', 2048),
                temperature=self.config.get('temperature', 0.3),
                messages=[
                    {"role": "user", "content": prompt}
                ]
            )
            
            if not response.content:
                raise Exception("No response content from Claude")
            
            # Extract text from response
            response_text = response.content[0].text if response.content else ""
            
            if not response_text:
                raise Exception("Empty response text from Claude")
            
            # Parse response
            result = self._parse_response(response_text, request)
            result.provider_name = self.name
            result.confidence = 0.9  # Claude typically has high confidence
            
            self._log_info(f"Translation completed via Claude")
            return result
            
        except Exception as e:
            self._log_error(f"Claude translation failed: {e}")
            raise
    
    def _build_prompt(self, request: TranslationRequest) -> str:
        """Build prompt for Claude API."""
        text = request.text
        
        if request.mode == 'explain':
            return f"""
あなたは英語学習の専門家です。以下のテキストについて、日本人の英語学習者向けに詳細な解説を日本語で提供してください：

"{text}"

以下の内容を含めて解説してください：

1. **翻訳**: テキストが英語の場合は自然な日本語翻訳を、日本語の場合は自然な英語翻訳を提供してください。

2. **文法解説**: 文法構造を分解し、重要な文法ポイントを説明してください。

3. **語彙解説**: 重要な単語、フレーズ、その意味を説明してください。

4. **コロケーション**: よく使われる語の組み合わせと使用パターンを示してください。

5. **使用例**: 似たような構造や語彙を使った例文を2〜3個提供してください。

6. **文化的背景**: 関連する場合は、文化的なニュアンスや背景を説明してください。

回答は必ず日本語で、各セクションにヘッダーを付けて明確にフォーマットしてください。
"""
        
        # Standard translation prompt
        return f"""
Please translate the following text accurately and naturally:

- If the text is in Japanese, translate it to English
- If the text is in English, translate it to Japanese
- Maintain the original tone and meaning
- Make the translation sound natural in the target language
- Provide only the translation without additional commentary

Text: "{text}"
"""
    
    def _parse_response(self, response_text: str, request: TranslationRequest) -> TranslationResponse:
        """Parse Claude API response."""
        translated_text = response_text.strip()
        
        # Detect languages
        source_lang = self._detect_language(request.text)
        target_lang = 'ja' if source_lang == 'en' else 'en'
        
        if request.mode == 'explain':
            return TranslationResponse(
                translated_text=translated_text,
                source_lang=source_lang,
                target_lang=target_lang,
                explanation=translated_text,
                provider_name=self.name,
                confidence=0.9
            )
        
        return TranslationResponse(
            translated_text=translated_text,
            source_lang=source_lang,
            target_lang=target_lang,
            provider_name=self.name,
            confidence=0.9
        )
    
    def _detect_language(self, text: str) -> str:
        """Simple language detection."""
        japanese_chars = any('\u3040' <= char <= '\u309F' or  # Hiragana
                           '\u30A0' <= char <= '\u30FF' or  # Katakana
                           '\u4E00' <= char <= '\u9FAF'     # Kanji
                           for char in text)
        
        return 'ja' if japanese_chars else 'en'