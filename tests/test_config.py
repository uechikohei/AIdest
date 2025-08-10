"""
Tests for Configuration Management.
"""

import os
import tempfile
import pytest
import yaml
from aidest.utils.config import (
    load_config, get_default_config, merge_configs, 
    apply_env_overrides, load_yaml_config
)


class TestConfigManagement:
    """Test cases for configuration management."""
    
    def test_get_default_config(self):
        """Test that default configuration is properly structured."""
        config = get_default_config()
        
        # Check required top-level keys
        assert 'provider_priority' in config
        assert 'gemini' in config
        assert 'ollama' in config
        assert 'claude' in config
        assert 'persona' in config
        assert 'translation' in config
        
        # Check provider priority
        assert isinstance(config['provider_priority'], list)
        assert 'gemini' in config['provider_priority']
        
        # Check provider configs
        assert 'enabled' in config['gemini']
        assert 'model' in config['gemini']
        assert 'temperature' in config['gemini']
    
    def test_merge_configs(self):
        """Test configuration merging."""
        base = {
            'gemini': {
                'enabled': True,
                'model': 'old-model',
                'temperature': 0.5
            },
            'persona': {
                'level': 'beginner'
            }
        }
        
        override = {
            'gemini': {
                'model': 'new-model',
                'api_key': 'test-key'
            },
            'persona': {
                'focus_areas': ['technical']
            }
        }
        
        merge_configs(base, override)
        
        # Check merged values
        assert base['gemini']['enabled'] is True  # Preserved
        assert base['gemini']['model'] == 'new-model'  # Overridden
        assert base['gemini']['api_key'] == 'test-key'  # Added
        assert base['gemini']['temperature'] == 0.5  # Preserved
        
        assert base['persona']['level'] == 'beginner'  # Preserved
        assert base['persona']['focus_areas'] == ['technical']  # Added
    
    def test_apply_env_overrides(self):
        """Test environment variable overrides."""
        config = get_default_config()
        
        # Set some environment variables
        test_env = {
            'GEMINI_API_KEY': 'test-gemini-key',
            'CLAUDE_MODEL': 'test-claude-model',
            'OLLAMA_BASE_URL': 'http://test:1234',
            'AIDEST_LOG_LEVEL': 'DEBUG'
        }
        
        # Temporarily set environment variables
        original_env = {}
        for key, value in test_env.items():
            original_env[key] = os.environ.get(key)
            os.environ[key] = value
        
        try:
            apply_env_overrides(config)
            
            # Check that values were applied
            assert config['gemini']['api_key'] == 'test-gemini-key'
            assert config['claude']['model'] == 'test-claude-model'
            assert config['ollama']['base_url'] == 'http://test:1234'
            assert config['logging']['level'] == 'DEBUG'
            
        finally:
            # Restore environment
            for key, original_value in original_env.items():
                if original_value is None:
                    os.environ.pop(key, None)
                else:
                    os.environ[key] = original_value
    
    def test_load_yaml_config(self):
        """Test loading YAML configuration file."""
        test_config = {
            'provider_priority': ['ollama', 'gemini'],
            'gemini': {
                'enabled': False,
                'model': 'custom-model'
            },
            'persona': {
                'level': 'advanced',
                'focus_areas': ['business', 'technical']
            }
        }
        
        # Create temporary YAML file
        with tempfile.NamedTemporaryFile(mode='w', suffix='.yaml', delete=False) as f:
            yaml.dump(test_config, f)
            temp_path = f.name
        
        try:
            loaded_config = load_yaml_config(temp_path)
            
            assert loaded_config is not None
            assert loaded_config['provider_priority'] == ['ollama', 'gemini']
            assert loaded_config['gemini']['enabled'] is False
            assert loaded_config['gemini']['model'] == 'custom-model'
            assert loaded_config['persona']['level'] == 'advanced'
            
        finally:
            os.unlink(temp_path)
    
    def test_load_yaml_config_not_found(self):
        """Test loading non-existent YAML file."""
        result = load_yaml_config('/nonexistent/path/config.yaml')
        assert result is None
    
    def test_load_config_integration(self):
        """Test complete configuration loading process."""
        # Create test YAML config
        test_config = {
            'gemini': {
                'model': 'yaml-model',
                'temperature': 0.7
            },
            'persona': {
                'level': 'expert'
            }
        }
        
        with tempfile.NamedTemporaryFile(mode='w', suffix='.yaml', delete=False) as f:
            yaml.dump(test_config, f)
            temp_path = f.name
        
        # Set environment variable
        os.environ['GEMINI_API_KEY'] = 'env-api-key'
        
        try:
            config = load_config(temp_path)
            
            # Should have default values
            assert 'provider_priority' in config
            assert 'translation' in config
            
            # Should have YAML overrides
            assert config['gemini']['model'] == 'yaml-model'
            assert config['gemini']['temperature'] == 0.7
            assert config['persona']['level'] == 'expert'
            
            # Should have environment overrides
            assert config['gemini']['api_key'] == 'env-api-key'
            
        finally:
            os.unlink(temp_path)
            os.environ.pop('GEMINI_API_KEY', None)
    
    def test_load_config_no_file(self):
        """Test loading config when no file exists."""
        config = load_config('/nonexistent/path.yaml')
        
        # Should return default configuration
        default_config = get_default_config()
        assert config['provider_priority'] == default_config['provider_priority']
        assert config['gemini']['model'] == default_config['gemini']['model']