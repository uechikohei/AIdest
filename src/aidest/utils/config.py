"""
Configuration Management

Handles loading and parsing of configuration files.
"""

import os
import yaml
from typing import Dict, Any, Optional


def load_config(config_path: Optional[str] = None) -> Dict[str, Any]:
    """
    Load configuration from YAML file and environment variables.
    
    Args:
        config_path: Optional path to config file
        
    Returns:
        Configuration dictionary
    """
    config = get_default_config()
    
    # Load from config file if specified or found
    yaml_config = load_yaml_config(config_path)
    if yaml_config:
        merge_configs(config, yaml_config)
    
    # Override with environment variables
    apply_env_overrides(config)
    
    return config


def get_default_config() -> Dict[str, Any]:
    """Get default configuration."""
    return {
        'provider_priority': ['gemini', 'claude'],
        
        'gemini': {
            'enabled': True,
            'api_key': None,
            'model': 'gemini-1.5-flash',
            'max_tokens': 2048,
            'temperature': 0.3
        },
        
        'claude': {
            'enabled': False,  # Disabled by default (paid service)
            'api_key': None,
            'model': 'claude-3-5-sonnet-20241022',
            'max_tokens': 2048,
            'temperature': 0.3
        },
        
        'persona': {
            'level': 'intermediate',
            'focus_areas': ['general'],
            'explanation_detail': 'medium',
            'output_language': 'auto'
        },
        
        'translation': {
            'auto_detect': True,
            'confidence_threshold': 0.8,
            'include_explanation': False,
            'maintain_session_context': True,
            'max_context_messages': 10
        },
        
        'logging': {
            'level': 'INFO',
            'file': None  # None means log to console only
        }
    }


def load_yaml_config(config_path: Optional[str] = None) -> Optional[Dict[str, Any]]:
    """Load configuration from YAML file."""
    # Determine config file path
    if config_path:
        yaml_path = config_path
    else:
        # Look for config in standard locations
        possible_paths = [
            'config/ai_providers.yaml',
            'ai_providers.yaml',
            os.path.expanduser('~/.config/aidest/config.yaml'),
            os.path.expanduser('~/.aidest.yaml')
        ]
        
        yaml_path = None
        for path in possible_paths:
            if os.path.exists(path):
                yaml_path = path
                break
    
    if not yaml_path or not os.path.exists(yaml_path):
        return None
    
    try:
        with open(yaml_path, 'r', encoding='utf-8') as f:
            config = yaml.safe_load(f)
        return config
    except Exception as e:
        raise Exception(f"Failed to load config from {yaml_path}: {e}")


def merge_configs(base_config: Dict[str, Any], override_config: Dict[str, Any]):
    """Recursively merge configuration dictionaries."""
    for key, value in override_config.items():
        if key in base_config and isinstance(base_config[key], dict) and isinstance(value, dict):
            merge_configs(base_config[key], value)
        else:
            base_config[key] = value


def apply_env_overrides(config: Dict[str, Any]):
    """Apply environment variable overrides to configuration."""
    env_mappings = {
        # API Keys
        'GEMINI_API_KEY': ['gemini', 'api_key'],
        'CLAUDE_API_KEY': ['claude', 'api_key'],
        'ANTHROPIC_API_KEY': ['claude', 'api_key'],  # Alternative name
        
        
        # Gemini settings
        'GEMINI_MODEL': ['gemini', 'model'],
        
        # Claude settings
        'CLAUDE_MODEL': ['claude', 'model'],
        
        # Logging
        'AIDEST_LOG_LEVEL': ['logging', 'level'],
        'AIDEST_LOG_FILE': ['logging', 'file']
    }
    
    for env_var, config_path in env_mappings.items():
        value = os.getenv(env_var)
        if value:
            set_nested_config(config, config_path, value)


def set_nested_config(config: Dict[str, Any], path: list, value: str):
    """Set nested configuration value from path list."""
    current = config
    for key in path[:-1]:
        if key not in current:
            current[key] = {}
        current = current[key]
    
    # Convert string values to appropriate types
    final_key = path[-1]
    if isinstance(current.get(final_key), bool):
        # Convert string to boolean
        current[final_key] = value.lower() in ('true', '1', 'yes', 'on')
    elif isinstance(current.get(final_key), int):
        # Convert string to integer
        try:
            current[final_key] = int(value)
        except ValueError:
            current[final_key] = value
    elif isinstance(current.get(final_key), float):
        # Convert string to float
        try:
            current[final_key] = float(value)
        except ValueError:
            current[final_key] = value
    else:
        current[final_key] = value


def save_config(config: Dict[str, Any], config_path: str):
    """Save configuration to YAML file."""
    # Ensure directory exists
    os.makedirs(os.path.dirname(config_path), exist_ok=True)
    
    # Remove sensitive keys before saving
    safe_config = remove_sensitive_data(config.copy())
    
    try:
        with open(config_path, 'w', encoding='utf-8') as f:
            yaml.dump(safe_config, f, default_flow_style=False, allow_unicode=True)
    except Exception as e:
        raise Exception(f"Failed to save config to {config_path}: {e}")


def remove_sensitive_data(config: Dict[str, Any]) -> Dict[str, Any]:
    """Remove sensitive data (API keys) from config for saving."""
    sensitive_keys = ['api_key']
    
    def clean_dict(d):
        if isinstance(d, dict):
            cleaned = {}
            for key, value in d.items():
                if key in sensitive_keys:
                    cleaned[key] = "${" + key.upper() + "}"  # Placeholder
                elif isinstance(value, dict):
                    cleaned[key] = clean_dict(value)
                else:
                    cleaned[key] = value
            return cleaned
        return d
    
    return clean_dict(config)