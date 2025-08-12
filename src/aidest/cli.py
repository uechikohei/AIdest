"""
AIdest CLI Entry Point

Main command-line interface for the AIdest English learning support tool.
"""

import sys
from typing import Optional

import click

from .core.translator import TranslationEngine
from .core.session import SessionManager
from .core.anki_export import AnkiExporter
from .utils.config import load_config
from .utils.logger import setup_logger


@click.group(invoke_without_command=True)
@click.option('--config', '-c', type=click.Path(exists=True), 
              help='Path to configuration file')
@click.option('--verbose', '-v', is_flag=True, 
              help='Enable verbose logging')
@click.option('--version', is_flag=True, 
              help='Show version information')
@click.pass_context
def cli(ctx: click.Context, config: Optional[str], verbose: bool, version: bool):
    """
    AIdest - AI Driven English Support Tools
    
    A terminal-based AI conversation assistant for English learning.
    """
    if version:
        from . import __version__
        click.echo(f"AIdest {__version__}")
        sys.exit(0)
    
    # Setup logging
    logger = setup_logger(verbose)
    
    # Load configuration
    ctx.ensure_object(dict)
    try:
        ctx.obj['config'] = load_config(config)
        ctx.obj['logger'] = logger
    except Exception as e:
        logger.error(f"Failed to load configuration: {e}")
        sys.exit(1)
    
    # If no subcommand provided, enter interactive mode
    if ctx.invoked_subcommand is None:
        ctx.invoke(translate)


@cli.command()
@click.argument('text', required=False)
@click.option('--mode', '-m', 
              type=click.Choice(['auto', 'en2ja', 'ja2en']), 
              default='auto',
              help='Translation mode')
@click.pass_context
def translate(ctx: click.Context, text: Optional[str], mode: str):
    """
    Translate text between English and Japanese.
    
    If no text is provided, enters interactive mode.
    """
    config = ctx.obj['config']
    logger = ctx.obj['logger']
    
    # Initialize translation engine
    translator = TranslationEngine(config, logger)
    session_manager = SessionManager(config, logger)
    
    if text:
        # Single translation mode
        result = translator.translate(text, mode)
        click.echo(f"{result}")
    else:
        # Interactive mode
        click.echo("🎯 AIdest Interactive Mode")
        click.echo("Type your text to translate, or 'quit' to exit.")
        click.echo("Commands: exp <text> (explanation), anki <id> (save to Anki)")
        click.echo("")
        
        session = session_manager.create_session()
        response_counter = 1
        
        try:
            while True:
                try:
                    user_input = click.prompt("", prompt_suffix=" > ", show_default=False)
                    
                    if user_input.lower() in ['quit', 'exit', 'q']:
                        break
                    
                    # Parse commands
                    if user_input.startswith('exp '):
                        # Explanation mode
                        text_to_explain = user_input[4:].strip()
                        result = translator.explain(text_to_explain)
                        click.echo(f"[{response_counter}] {result}")
                    elif user_input.startswith('anki '):
                        # Anki export mode
                        try:
                            anki_id = int(user_input[5:].strip())
                            result = session_manager.export_to_anki(session, anki_id)
                            click.echo(f"✅ {result}")
                        except ValueError:
                            click.echo("❌ Invalid Anki ID. Use: anki <number>")
                        except Exception as e:
                            click.echo(f"❌ Anki export failed: {e}")
                    else:
                        # Regular translation
                        result = translator.translate(user_input, mode)
                        session_manager.add_exchange(session, user_input, result, response_counter)
                        click.echo(f"[{response_counter}] {result}")
                        response_counter += 1
                        
                except KeyboardInterrupt:
                    click.echo("\n👋 Goodbye!")
                    break
                except EOFError:
                    click.echo("\n👋 Goodbye!")
                    break
                    
        finally:
            session_manager.save_session(session)


@cli.command()
@click.argument('text', required=True)
@click.pass_context
def exp(ctx: click.Context, text: str):
    """
    Get detailed explanation of text for learning purposes (in Japanese).
    
    Provides grammar analysis, vocabulary breakdown, and usage examples in Japanese
    for Japanese English learners.
    """
    config = ctx.obj['config']
    logger = ctx.obj['logger']
    
    # Initialize translation engine
    translator = TranslationEngine(config, logger)
    
    if not translator.is_available():
        click.echo("❌ No AI providers available. Please check your API configuration.")
        sys.exit(1)
    
    # Get explanation
    result = translator.explain(text)
    click.echo(result)


@cli.command()
@click.option('--level', type=click.Choice(['beginner', 'intermediate', 'advanced']),
              help='Learning level')
@click.option('--focus', multiple=True, 
              type=click.Choice(['business', 'technical', 'casual', 'academic']),
              help='Focus areas')
@click.pass_context
def persona(ctx: click.Context, level: Optional[str], focus: tuple):
    """
    Configure learning persona settings.
    """
    config = ctx.obj['config']
    
    if level or focus:
        # Update persona settings
        if 'persona' not in config:
            config['persona'] = {}
        
        if level:
            config['persona']['level'] = level
        if focus:
            config['persona']['focus_areas'] = list(focus)
            
        # Save configuration (implementation needed)
        click.echo(f"✅ Persona updated: Level={level}, Focus={list(focus)}")
    else:
        # Show current persona
        persona = config.get('persona', {})
        click.echo("Current Persona Settings:")
        click.echo(f"  Level: {persona.get('level', 'not set')}")
        click.echo(f"  Focus Areas: {persona.get('focus_areas', 'not set')}")


@cli.command()
@click.option('--list', 'list_sessions', is_flag=True, help='List recent sessions')
@click.option('--clear', is_flag=True, help='Clear session history')
@click.pass_context
def session(ctx: click.Context, list_sessions: bool, clear: bool):
    """
    Manage learning sessions.
    """
    config = ctx.obj['config']
    logger = ctx.obj['logger']
    
    session_manager = SessionManager(config, logger)
    
    if list_sessions:
        sessions = session_manager.list_sessions()
        click.echo("Recent Sessions:")
        for session_info in sessions:
            click.echo(f"  {session_info}")
    elif clear:
        if click.confirm("Are you sure you want to clear all session history?"):
            session_manager.clear_sessions()
            click.echo("✅ Session history cleared")
    else:
        click.echo("Use --list to show sessions or --clear to clear history")


@cli.command()
@click.argument('session_id', required=False)
@click.option('--today', is_flag=True, help='Export all sessions from today')
@click.option('--last', type=int, help='Export last N sessions')
@click.option('--format', type=click.Choice(['csv', 'json']), default='csv',
              help='Export format (csv for Anki import, json for processing)')
@click.pass_context
def anki(ctx: click.Context, session_id: Optional[str], today: bool, last: Optional[int], format: str):
    """
    Export session data to Anki-compatible format.
    
    Examples:
        aidest anki 20250810           # Export all sessions from Aug 10, 2025
        aidest anki 20250810134500-001  # Export specific session
        aidest anki --today             # Export today's sessions
        aidest anki --last 5            # Export last 5 sessions
    """
    config = ctx.obj['config']
    logger = ctx.obj['logger']
    
    # Get sessions directory from session manager
    session_manager = SessionManager(config, logger)
    sessions_dir = session_manager.sessions_dir
    
    # Initialize Anki exporter
    exporter = AnkiExporter(sessions_dir, logger)
    
    try:
        if today:
            output_file = exporter.export_today(format)
            click.echo(f"✅ Exported today's sessions to: {output_file}")
        elif last:
            output_file = exporter.export_last_n_sessions(last, format)
            click.echo(f"✅ Exported last {last} sessions to: {output_file}")
        elif session_id:
            output_file = exporter.export_session(session_id, format)
            click.echo(f"✅ Exported session(s) to: {output_file}")
        else:
            # Show available sessions
            sessions = session_manager.list_sessions(limit=20)
            if sessions:
                click.echo("Available sessions:")
                for session_info in sessions:
                    click.echo(f"  {session_info}")
                click.echo("\nUse: aidest anki <session_id> to export")
            else:
                click.echo("No sessions found. Start using 'aidest translate' to create sessions.")
    
    except Exception as e:
        click.echo(f"❌ Export failed: {e}")
        if logger:
            logger.error(f"[CLI] Anki export failed: {e}")


def main():
    """Entry point for the aidest command."""
    cli()


if __name__ == "__main__":
    main()