"""
Tests for CLI functionality.
"""

import pytest
from click.testing import CliRunner
from unittest.mock import Mock, patch

from aidest.cli import cli


class TestCLI:
    """Test cases for CLI commands."""
    
    def setup_method(self):
        """Set up test fixtures."""
        self.runner = CliRunner()
    
    def test_version_flag(self):
        """Test --version flag."""
        result = self.runner.invoke(cli, ['--version'])
        assert result.exit_code == 0
        assert 'AIdest' in result.output
    
    def test_help_command(self):
        """Test help command."""
        result = self.runner.invoke(cli, ['--help'])
        assert result.exit_code == 0
        assert 'AI Driven English Support Tools' in result.output
        assert 'translate' in result.output
        assert 'persona' in result.output
        assert 'session' in result.output
    
    @patch('aidest.cli.load_config')
    @patch('aidest.cli.setup_logger')
    def test_translate_help(self, mock_logger, mock_config):
        """Test translate command help."""
        mock_config.return_value = {}
        mock_logger.return_value = Mock()
        
        result = self.runner.invoke(cli, ['translate', '--help'])
        assert result.exit_code == 0
        assert 'Translate text between English and Japanese' in result.output
        assert '--mode' in result.output
    
    @patch('aidest.cli.load_config')
    @patch('aidest.cli.setup_logger')
    @patch('aidest.cli.TranslationEngine')
    @patch('aidest.cli.SessionManager')
    def test_translate_single_text(self, mock_session, mock_translator, mock_logger, mock_config):
        """Test single text translation."""
        # Mock configuration and logger
        mock_config.return_value = {}
        mock_logger.return_value = Mock()
        
        # Mock translation engine
        mock_engine = Mock()
        mock_engine.translate.return_value = "🇺🇸 Hello"
        mock_translator.return_value = mock_engine
        
        # Mock session manager
        mock_session.return_value = Mock()
        
        result = self.runner.invoke(cli, ['translate', 'こんにちは'])
        assert result.exit_code == 0
        assert "Hello" in result.output
        
        # Verify translation was called
        mock_engine.translate.assert_called_once_with('こんにちは', 'auto')
    
    @patch('aidest.cli.load_config')
    @patch('aidest.cli.setup_logger')
    def test_persona_show(self, mock_logger, mock_config):
        """Test persona display."""
        mock_config.return_value = {
            'persona': {
                'level': 'intermediate',
                'focus_areas': ['business', 'technical']
            }
        }
        mock_logger.return_value = Mock()
        
        result = self.runner.invoke(cli, ['persona'])
        assert result.exit_code == 0
        assert 'Current Persona Settings' in result.output
        assert 'intermediate' in result.output
    
    @patch('aidest.cli.load_config')
    @patch('aidest.cli.setup_logger')
    def test_persona_update(self, mock_logger, mock_config):
        """Test persona update."""
        mock_config.return_value = {'persona': {}}
        mock_logger.return_value = Mock()
        
        result = self.runner.invoke(cli, ['persona', '--level', 'advanced', '--focus', 'business'])
        assert result.exit_code == 0
        assert 'Persona updated' in result.output
        assert 'advanced' in result.output
        assert 'business' in result.output
    
    @patch('aidest.cli.load_config')
    @patch('aidest.cli.setup_logger')
    @patch('aidest.cli.SessionManager')
    def test_session_list(self, mock_session_class, mock_logger, mock_config):
        """Test session listing."""
        mock_config.return_value = {}
        mock_logger.return_value = Mock()
        
        # Mock session manager
        mock_session_manager = Mock()
        mock_session_manager.list_sessions.return_value = [
            '2025-08-10 10:30 - abcd1234... (5 exchanges)',
            '2025-08-09 15:20 - efgh5678... (3 exchanges)'
        ]
        mock_session_class.return_value = mock_session_manager
        
        result = self.runner.invoke(cli, ['session', '--list'])
        assert result.exit_code == 0
        assert 'Recent Sessions' in result.output
        assert '2025-08-10' in result.output
        assert 'abcd1234' in result.output
    
    @patch('aidest.cli.load_config')
    @patch('aidest.cli.setup_logger') 
    @patch('aidest.cli.SessionManager')
    def test_session_clear(self, mock_session_class, mock_logger, mock_config):
        """Test session clearing with confirmation."""
        mock_config.return_value = {}
        mock_logger.return_value = Mock()
        
        mock_session_manager = Mock()
        mock_session_class.return_value = mock_session_manager
        
        # Test with confirmation
        result = self.runner.invoke(cli, ['session', '--clear'], input='y\n')
        assert result.exit_code == 0
        mock_session_manager.clear_sessions.assert_called_once()
    
    def test_invalid_command(self):
        """Test invalid command handling."""
        result = self.runner.invoke(cli, ['invalid-command'])
        assert result.exit_code != 0
    
    @patch('aidest.cli.load_config')
    def test_config_loading_error(self, mock_config):
        """Test handling of configuration loading errors."""
        mock_config.side_effect = Exception("Config error")
        
        # --version should exit with 0 before config loading
        result = self.runner.invoke(cli, ['--version'])
        assert result.exit_code == 0


class TestCLIIntegration:
    """Integration tests for CLI."""
    
    def setup_method(self):
        """Set up test fixtures."""
        self.runner = CliRunner()
    
    def test_cli_structure(self):
        """Test overall CLI command structure."""
        result = self.runner.invoke(cli, ['--help'])
        
        # Check that all expected commands are present
        expected_commands = ['translate', 'persona', 'session']
        for cmd in expected_commands:
            assert cmd in result.output
        
        # Check that help text is informative
        assert 'AI Driven English Support Tools' in result.output