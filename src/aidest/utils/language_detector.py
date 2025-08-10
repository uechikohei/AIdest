"""
Language Detection Utility

Simple but effective language detection for Japanese and English.
"""

import re
from typing import Dict, Any


class LanguageDetector:
    """Simple language detector for Japanese and English."""
    
    def __init__(self):
        # Unicode ranges for Japanese characters
        self.hiragana_pattern = re.compile(r'[\u3040-\u309F]')
        self.katakana_pattern = re.compile(r'[\u30A0-\u30FF]')
        self.kanji_pattern = re.compile(r'[\u4E00-\u9FAF]')
        
        # Common English patterns
        self.english_pattern = re.compile(r'[A-Za-z]')
        
        # Common Japanese particles and endings that strongly indicate Japanese
        self.japanese_indicators = [
            'です', 'である', 'だった', 'でした', 'ます', 'ました',
            'は', 'が', 'を', 'に', 'の', 'と', 'で', 'から', 'まで',
            'について', 'という', 'として', 'によって'
        ]
        
        # Common English words and patterns
        self.english_indicators = [
            'the', 'and', 'or', 'but', 'in', 'on', 'at', 'to', 'for',
            'of', 'with', 'by', 'from', 'about', 'this', 'that', 'these',
            'those', 'is', 'are', 'was', 'were', 'have', 'has', 'had',
            'will', 'would', 'could', 'should'
        ]
    
    def detect(self, text: str) -> str:
        """
        Detect if text is Japanese or English.
        
        Args:
            text: Input text to analyze
            
        Returns:
            'ja' for Japanese, 'en' for English
        """
        if not text or not text.strip():
            return 'en'  # Default to English for empty text
        
        text = text.strip()
        
        # Count character types
        scores = self._analyze_characters(text)
        
        # Additional pattern analysis
        pattern_scores = self._analyze_patterns(text.lower())
        
        # Combine scores
        total_ja_score = scores['japanese'] + pattern_scores['japanese'] * 0.5
        total_en_score = scores['english'] + pattern_scores['english'] * 0.5
        
        # Decision logic
        if total_ja_score > total_en_score:
            return 'ja'
        else:
            return 'en'
    
    def _analyze_characters(self, text: str) -> Dict[str, float]:
        """Analyze character composition of text."""
        total_chars = len(text)
        if total_chars == 0:
            return {'japanese': 0.0, 'english': 0.0}
        
        # Count Japanese characters
        hiragana_count = len(self.hiragana_pattern.findall(text))
        katakana_count = len(self.katakana_pattern.findall(text))
        kanji_count = len(self.kanji_pattern.findall(text))
        japanese_chars = hiragana_count + katakana_count + kanji_count
        
        # Count English characters
        english_chars = len(self.english_pattern.findall(text))
        
        # Calculate scores
        japanese_score = japanese_chars / total_chars
        english_score = english_chars / total_chars
        
        # Bonus for specific Japanese character types
        if hiragana_count > 0:
            japanese_score += 0.2  # Hiragana is very strong indicator
        if kanji_count > 0:
            japanese_score += 0.3  # Kanji is strongest indicator
        
        return {
            'japanese': min(japanese_score, 1.0),
            'english': min(english_score, 1.0)
        }
    
    def _analyze_patterns(self, text_lower: str) -> Dict[str, float]:
        """Analyze linguistic patterns in text."""
        japanese_score = 0.0
        english_score = 0.0
        
        # Check for Japanese indicators
        for indicator in self.japanese_indicators:
            if indicator in text_lower:
                japanese_score += 0.1
        
        # Check for English indicators
        words = text_lower.split()
        for word in words:
            if word in self.english_indicators:
                english_score += 0.1
        
        # Normalize by text length
        text_length = len(text_lower.split())
        if text_length > 0:
            japanese_score = min(japanese_score / text_length * 10, 1.0)
            english_score = min(english_score / text_length * 10, 1.0)
        
        return {
            'japanese': japanese_score,
            'english': english_score
        }
    
    def get_confidence(self, text: str) -> float:
        """
        Get confidence score for language detection.
        
        Args:
            text: Input text
            
        Returns:
            Confidence score between 0.0 and 1.0
        """
        if not text or not text.strip():
            return 0.0
        
        scores = self._analyze_characters(text)
        pattern_scores = self._analyze_patterns(text.lower())
        
        # Calculate total scores
        total_ja = scores['japanese'] + pattern_scores['japanese'] * 0.5
        total_en = scores['english'] + pattern_scores['english'] * 0.5
        
        # Confidence is the difference between the top two scores
        max_score = max(total_ja, total_en)
        min_score = min(total_ja, total_en)
        
        if max_score == 0:
            return 0.0
        
        confidence = (max_score - min_score) / max_score
        return min(confidence, 1.0)
    
    def analyze(self, text: str) -> Dict[str, Any]:
        """
        Perform detailed analysis of text.
        
        Args:
            text: Input text
            
        Returns:
            Dictionary with detection results and scores
        """
        detected_lang = self.detect(text)
        confidence = self.get_confidence(text)
        char_scores = self._analyze_characters(text)
        pattern_scores = self._analyze_patterns(text.lower())
        
        return {
            'detected_language': detected_lang,
            'confidence': confidence,
            'character_analysis': char_scores,
            'pattern_analysis': pattern_scores,
            'text_length': len(text),
            'word_count': len(text.split()) if text else 0
        }