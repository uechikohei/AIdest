"""
Pytest configuration and shared fixtures.
"""

import pytest
import tempfile
import os
from unittest.mock import Mock


@pytest.fixture
def mock_logger():
    """Create a mock logger for testing."""
    logger = Mock()
    logger.info = Mock()
    logger.error = Mock()
    logger.warning = Mock()
    logger.debug = Mock()
    return logger


@pytest.fixture
def temp_config_file():
    """Create a temporary configuration file."""
    config_content = """
provider_priority:
  - gemini
  - ollama

gemini:
  enabled: true
  model: "gemini-1.5-flash"
  temperature: 0.3

ollama:
  enabled: true
  base_url: "http://localhost:11434"
  model: "aya:23b"

persona:
  level: "intermediate"
  focus_areas: ["general"]
"""
    
    with tempfile.NamedTemporaryFile(mode='w', suffix='.yaml', delete=False) as f:
        f.write(config_content)
        temp_path = f.name
    
    yield temp_path
    
    # Cleanup
    os.unlink(temp_path)


@pytest.fixture
def sample_config():
    """Provide a sample configuration for testing."""
    return {
        'provider_priority': ['gemini', 'ollama', 'claude'],
        'gemini': {
            'enabled': True,
            'api_key': 'test-gemini-key',
            'model': 'gemini-1.5-flash',
            'max_tokens': 2048,
            'temperature': 0.3
        },
        'ollama': {
            'enabled': True,
            'base_url': 'http://localhost:11434',
            'model': 'aya:23b',
            'max_tokens': 2048,
            'temperature': 0.3,
            'timeout': 30
        },
        'claude': {
            'enabled': False,
            'api_key': None,
            'model': 'claude-3-5-sonnet-20241022',
            'max_tokens': 2048,
            'temperature': 0.3
        },
        'persona': {
            'level': 'intermediate',
            'focus_areas': ['general'],
            'explanation_detail': 'medium'
        },
        'translation': {
            'auto_detect': True,
            'confidence_threshold': 0.8,
            'include_explanation': False
        }
    }


@pytest.fixture
def mock_ai_provider():
    """Create a mock AI provider for testing."""
    provider = Mock()
    provider.name = 'test_provider'
    provider.is_available.return_value = True
    provider.translate.return_value = Mock(
        translated_text="Test translation",
        source_lang="en",
        target_lang="ja",
        provider_name="test_provider",
        confidence=0.9
    )
    return provider