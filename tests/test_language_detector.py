"""
Tests for Language Detection functionality.
"""

import pytest
from aidest.utils.language_detector import LanguageDetector


class TestLanguageDetector:
    """Test cases for LanguageDetector."""
    
    def setup_method(self):
        """Set up test fixtures."""
        self.detector = LanguageDetector()
    
    def test_detect_english_simple(self):
        """Test detection of simple English text."""
        text = "Hello, how are you?"
        result = self.detector.detect(text)
        assert result == 'en'
    
    def test_detect_japanese_hiragana(self):
        """Test detection of Japanese text with hiragana."""
        text = "こんにちは、元気ですか？"
        result = self.detector.detect(text)
        assert result == 'ja'
    
    def test_detect_japanese_kanji(self):
        """Test detection of Japanese text with kanji."""
        text = "今日はいい天気ですね"
        result = self.detector.detect(text)
        assert result == 'ja'
    
    def test_detect_japanese_mixed(self):
        """Test detection of mixed Japanese text."""
        text = "私は東京に住んでいます"
        result = self.detector.detect(text)
        assert result == 'ja'
    
    def test_detect_english_with_punctuation(self):
        """Test detection of English with punctuation."""
        text = "Hello! How's it going? I'm fine, thank you."
        result = self.detector.detect(text)
        assert result == 'en'
    
    def test_detect_japanese_katakana(self):
        """Test detection of Japanese with katakana."""
        text = "コンピューターが好きです"
        result = self.detector.detect(text)
        assert result == 'ja'
    
    def test_detect_empty_string(self):
        """Test detection of empty string."""
        result = self.detector.detect("")
        assert result == 'en'  # Default to English
    
    def test_detect_whitespace_only(self):
        """Test detection of whitespace-only string."""
        result = self.detector.detect("   ")
        assert result == 'en'  # Default to English
    
    def test_confidence_high_japanese(self):
        """Test confidence score for clear Japanese text."""
        text = "これは日本語の文章です"
        confidence = self.detector.get_confidence(text)
        assert confidence > 0.8
    
    def test_confidence_high_english(self):
        """Test confidence score for clear English text."""
        text = "This is an English sentence"
        confidence = self.detector.get_confidence(text)
        assert confidence > 0.7
    
    def test_analyze_detailed(self):
        """Test detailed analysis function."""
        text = "こんにちは世界"
        analysis = self.detector.analyze(text)
        
        assert 'detected_language' in analysis
        assert 'confidence' in analysis
        assert 'character_analysis' in analysis
        assert 'pattern_analysis' in analysis
        
        assert analysis['detected_language'] == 'ja'
        assert analysis['text_length'] == len(text)
    
    def test_mixed_text_priority(self):
        """Test that Japanese characters take priority in mixed text."""
        text = "Hello こんにちは world"
        result = self.detector.detect(text)
        # Should detect as Japanese due to presence of hiragana
        assert result == 'ja'
    
    @pytest.mark.parametrize("text,expected", [
        ("Good morning", "en"),
        ("おはようございます", "ja"), 
        ("Artificial Intelligence", "en"),
        ("人工知能", "ja"),
        ("Thank you very much", "en"),
        ("ありがとうございました", "ja"),
        ("Computer Science", "en"),
        ("コンピュータサイエンス", "ja")
    ])
    def test_various_texts(self, text, expected):
        """Test detection with various text samples."""
        result = self.detector.detect(text)
        assert result == expected