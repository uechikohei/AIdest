"""
Session Management

Handles learning sessions, history, and Anki integration.
"""

import json
import os
import uuid
from datetime import datetime, timezone
from typing import Dict, Any, List, Optional
from dataclasses import dataclass, asdict


@dataclass
class Exchange:
    """Represents a single translation exchange."""
    id: int
    timestamp: str
    input_text: str
    output_text: str
    source_lang: str
    target_lang: str
    mode: str = 'translate'  # 'translate' or 'explain'
    provider: str = ''


@dataclass
class Session:
    """Represents a learning session."""
    session_id: str
    start_time: str
    exchanges: List[Exchange]
    persona: Optional[Dict[str, Any]] = None
    end_time: Optional[str] = None


class SessionManager:
    """Manages learning sessions and history."""
    
    def __init__(self, config: Dict[str, Any], logger=None):
        self.config = config
        self.logger = logger
        self.sessions_dir = self._get_sessions_directory()
        
        # Ensure sessions directory exists
        os.makedirs(self.sessions_dir, exist_ok=True)
        
        if self.logger:
            self.logger.info(f"[SessionManager] Sessions directory: {self.sessions_dir}")
    
    def _get_session_counter(self, timestamp: str) -> int:
        """Get the next available counter for a timestamp."""
        pattern = f"{timestamp}-*.json"
        existing = []
        
        if os.path.exists(self.sessions_dir):
            for filename in os.listdir(self.sessions_dir):
                if filename.startswith(f"{timestamp}-") and filename.endswith('.json'):
                    try:
                        # Extract counter from filename
                        counter_str = filename[len(timestamp)+1:-5]  # Remove timestamp- and .json
                        existing.append(int(counter_str))
                    except ValueError:
                        pass
        
        return max(existing, default=0) + 1
    
    def _get_sessions_directory(self) -> str:
        """Get sessions directory path."""
        # Try to use XDG_DATA_HOME or fallback to home directory
        if 'XDG_DATA_HOME' in os.environ:
            base_dir = os.environ['XDG_DATA_HOME']
        else:
            base_dir = os.path.expanduser("~/.local/share")
        
        return os.path.join(base_dir, "aidest", "sessions")
    
    def create_session(self) -> Session:
        """Create a new learning session."""
        # Generate session ID with timestamp format: yyyymmddhhmmss-xxx
        now = datetime.now(timezone.utc)
        timestamp = now.strftime('%Y%m%d%H%M%S')
        # Add a counter for multiple sessions in the same second
        counter = self._get_session_counter(timestamp)
        session_id = f"{timestamp}-{counter:03d}"
        
        start_time = now.isoformat()
        
        # Get user persona from config
        persona = self.config.get('persona', {})
        
        session = Session(
            session_id=session_id,
            start_time=start_time,
            exchanges=[],
            persona=persona
        )
        
        if self.logger:
            self.logger.info(f"[SessionManager] Created session {session_id}")
        
        return session
    
    def add_exchange(self, session: Session, input_text: str, output_text: str, 
                    exchange_id: int, mode: str = 'translate', 
                    source_lang: str = '', target_lang: str = '', provider: str = ''):
        """Add a translation exchange to the session."""
        exchange = Exchange(
            id=exchange_id,
            timestamp=datetime.now(timezone.utc).isoformat(),
            input_text=input_text,
            output_text=output_text,
            source_lang=source_lang,
            target_lang=target_lang,
            mode=mode,
            provider=provider
        )
        
        session.exchanges.append(exchange)
        
        if self.logger:
            self.logger.debug(f"[SessionManager] Added exchange {exchange_id} to session")
    
    def save_session(self, session: Session):
        """Save session to disk."""
        if not session.exchanges:
            # Don't save empty sessions
            return
        
        # Set end time
        session.end_time = datetime.now(timezone.utc).isoformat()
        
        # Save to file
        session_file = os.path.join(self.sessions_dir, f"{session.session_id}.json")
        
        try:
            with open(session_file, 'w', encoding='utf-8') as f:
                json.dump(asdict(session), f, ensure_ascii=False, indent=2)
            
            if self.logger:
                self.logger.info(f"[SessionManager] Saved session {session.session_id} ({len(session.exchanges)} exchanges)")
        
        except Exception as e:
            if self.logger:
                self.logger.error(f"[SessionManager] Failed to save session: {e}")
    
    def load_session(self, session_id: str) -> Optional[Session]:
        """Load session from disk."""
        session_file = os.path.join(self.sessions_dir, f"{session_id}.json")
        
        if not os.path.exists(session_file):
            return None
        
        try:
            with open(session_file, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            # Convert exchanges back to Exchange objects
            exchanges = [Exchange(**exchange) for exchange in data['exchanges']]
            
            session = Session(
                session_id=data['session_id'],
                start_time=data['start_time'],
                exchanges=exchanges,
                persona=data.get('persona'),
                end_time=data.get('end_time')
            )
            
            return session
        
        except Exception as e:
            if self.logger:
                self.logger.error(f"[SessionManager] Failed to load session {session_id}: {e}")
            return None
    
    def list_sessions(self, limit: int = 10) -> List[str]:
        """List recent sessions."""
        session_files = []
        
        if not os.path.exists(self.sessions_dir):
            return []
        
        for filename in os.listdir(self.sessions_dir):
            if filename.endswith('.json'):
                filepath = os.path.join(self.sessions_dir, filename)
                mtime = os.path.getmtime(filepath)
                session_files.append((filename, mtime))
        
        # Sort by modification time (newest first)
        session_files.sort(key=lambda x: x[1], reverse=True)
        
        # Format session info
        session_info = []
        for filename, mtime in session_files[:limit]:
            session_id = filename[:-5]  # Remove .json
            timestamp = datetime.fromtimestamp(mtime).strftime('%Y-%m-%d %H:%M')
            
            # Try to get exchange count
            try:
                session = self.load_session(session_id)
                exchange_count = len(session.exchanges) if session else 0
                session_info.append(f"{timestamp} - {session_id[:8]}... ({exchange_count} exchanges)")
            except:
                session_info.append(f"{timestamp} - {session_id[:8]}...")
        
        return session_info
    
    def clear_sessions(self):
        """Clear all session history."""
        if not os.path.exists(self.sessions_dir):
            return
        
        try:
            for filename in os.listdir(self.sessions_dir):
                if filename.endswith('.json'):
                    filepath = os.path.join(self.sessions_dir, filename)
                    os.remove(filepath)
            
            if self.logger:
                self.logger.info("[SessionManager] Cleared all sessions")
        
        except Exception as e:
            if self.logger:
                self.logger.error(f"[SessionManager] Failed to clear sessions: {e}")
    
    def export_to_anki(self, session: Session, exchange_id: int) -> str:
        """Export a specific exchange to Anki (placeholder implementation)."""
        # Find the exchange
        exchange = None
        for ex in session.exchanges:
            if ex.id == exchange_id:
                exchange = ex
                break
        
        if not exchange:
            raise ValueError(f"Exchange {exchange_id} not found in session")
        
        # TODO: Implement actual Anki Connect integration
        # For now, just return a success message
        
        if self.logger:
            self.logger.info(f"[SessionManager] Would export exchange {exchange_id} to Anki")
        
        return f"Exchange {exchange_id} ready for Anki export (feature coming soon)"
    
    def get_session_stats(self) -> Dict[str, Any]:
        """Get statistics about sessions."""
        if not os.path.exists(self.sessions_dir):
            return {
                'total_sessions': 0,
                'total_exchanges': 0,
                'recent_activity': None
            }
        
        session_files = [f for f in os.listdir(self.sessions_dir) if f.endswith('.json')]
        total_sessions = len(session_files)
        total_exchanges = 0
        
        # Count total exchanges
        for filename in session_files:
            try:
                session_id = filename[:-5]
                session = self.load_session(session_id)
                if session:
                    total_exchanges += len(session.exchanges)
            except:
                pass
        
        # Get most recent activity
        recent_activity = None
        if session_files:
            latest_file = max(session_files, 
                            key=lambda f: os.path.getmtime(os.path.join(self.sessions_dir, f)))
            recent_activity = datetime.fromtimestamp(
                os.path.getmtime(os.path.join(self.sessions_dir, latest_file))
            ).strftime('%Y-%m-%d %H:%M')
        
        return {
            'total_sessions': total_sessions,
            'total_exchanges': total_exchanges,
            'recent_activity': recent_activity
        }