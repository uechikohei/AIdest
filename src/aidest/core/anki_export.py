"""
Anki Export Functionality

Converts session data to Anki-compatible formats.
"""

import csv
import json
import os
from datetime import datetime, timedelta
from typing import List, Dict, Any, Optional
from dataclasses import dataclass


@dataclass
class AnkiCard:
    """Represents an Anki flashcard."""
    front: str
    back: str
    tags: List[str]
    context: Optional[str] = None
    created_at: Optional[str] = None


class AnkiExporter:
    """Exports session data to Anki formats."""
    
    def __init__(self, sessions_dir: str, logger=None):
        self.sessions_dir = sessions_dir
        self.logger = logger
    
    def export_session(self, session_id: str, output_format: str = 'csv') -> str:
        """
        Export a specific session to Anki format.
        
        Args:
            session_id: Session ID (can be partial, e.g., "20250810")
            output_format: 'csv' or 'json'
            
        Returns:
            Path to the exported file
        """
        # Find matching sessions
        sessions = self._find_sessions(session_id)
        
        if not sessions:
            raise ValueError(f"No sessions found matching: {session_id}")
        
        # Convert sessions to Anki cards
        cards = []
        for session_file in sessions:
            session_cards = self._extract_cards_from_session(session_file)
            cards.extend(session_cards)
        
        # Export based on format
        if output_format == 'csv':
            return self._export_to_csv(cards, session_id)
        elif output_format == 'json':
            return self._export_to_json(cards, session_id)
        else:
            raise ValueError(f"Unsupported format: {output_format}")
    
    def export_today(self, output_format: str = 'csv') -> str:
        """Export all sessions from today."""
        today = datetime.now().strftime('%Y%m%d')
        return self.export_session(today, output_format)
    
    def export_last_n_sessions(self, n: int, output_format: str = 'csv') -> str:
        """Export the last N sessions."""
        # Get all session files sorted by modification time
        sessions = []
        if os.path.exists(self.sessions_dir):
            for filename in os.listdir(self.sessions_dir):
                if filename.endswith('.json'):
                    filepath = os.path.join(self.sessions_dir, filename)
                    sessions.append((filepath, os.path.getmtime(filepath)))
        
        # Sort by modification time and take last N
        sessions.sort(key=lambda x: x[1], reverse=True)
        latest_sessions = sessions[:n]
        
        if not latest_sessions:
            raise ValueError("No sessions found")
        
        # Extract cards from these sessions
        cards = []
        for session_file, _ in latest_sessions:
            session_cards = self._extract_cards_from_session(session_file)
            cards.extend(session_cards)
        
        # Export
        timestamp = datetime.now().strftime('%Y%m%d%H%M%S')
        if output_format == 'csv':
            return self._export_to_csv(cards, f"last_{n}_{timestamp}")
        elif output_format == 'json':
            return self._export_to_json(cards, f"last_{n}_{timestamp}")
        else:
            raise ValueError(f"Unsupported format: {output_format}")
    
    def _find_sessions(self, pattern: str) -> List[str]:
        """Find session files matching the pattern."""
        sessions = []
        
        if not os.path.exists(self.sessions_dir):
            return sessions
        
        for filename in os.listdir(self.sessions_dir):
            if pattern in filename and filename.endswith('.json'):
                sessions.append(os.path.join(self.sessions_dir, filename))
        
        return sorted(sessions)
    
    def _extract_cards_from_session(self, session_file: str) -> List[AnkiCard]:
        """Extract Anki cards from a session file."""
        cards = []
        
        try:
            with open(session_file, 'r', encoding='utf-8') as f:
                session_data = json.load(f)
            
            exchanges = session_data.get('exchanges', [])
            session_id = session_data.get('session_id', 'unknown')
            
            for exchange in exchanges:
                # Create card based on exchange mode
                mode = exchange.get('mode', 'translate')
                
                if mode == 'translate':
                    # Translation card: original -> translated
                    card = AnkiCard(
                        front=exchange.get('input_text', ''),
                        back=exchange.get('output_text', ''),
                        tags=['aidest', 'translation', f'session_{session_id[:8]}'],
                        created_at=exchange.get('timestamp', '')
                    )
                    cards.append(card)
                    
                elif mode == 'explain':
                    # Explanation card: text -> detailed explanation
                    card = AnkiCard(
                        front=exchange.get('input_text', ''),
                        back=exchange.get('output_text', ''),
                        tags=['aidest', 'explanation', f'session_{session_id[:8]}'],
                        context="Detailed explanation",
                        created_at=exchange.get('timestamp', '')
                    )
                    cards.append(card)
            
            if self.logger:
                self.logger.info(f"[AnkiExporter] Extracted {len(cards)} cards from {session_file}")
        
        except Exception as e:
            if self.logger:
                self.logger.error(f"[AnkiExporter] Failed to extract cards from {session_file}: {e}")
        
        return cards
    
    def _export_to_csv(self, cards: List[AnkiCard], identifier: str) -> str:
        """Export cards to CSV format (Anki-compatible)."""
        # Create export directory
        export_dir = os.path.join(os.path.dirname(self.sessions_dir), "anki_exports")
        os.makedirs(export_dir, exist_ok=True)
        
        # Generate filename
        filename = f"anki_{identifier}.csv"
        filepath = os.path.join(export_dir, filename)
        
        # Write CSV
        with open(filepath, 'w', encoding='utf-8', newline='') as f:
            writer = csv.writer(f)
            
            # Write cards (Front, Back, Tags format for Anki)
            for card in cards:
                tags_str = ' '.join(card.tags)
                writer.writerow([card.front, card.back, tags_str])
        
        if self.logger:
            self.logger.info(f"[AnkiExporter] Exported {len(cards)} cards to {filepath}")
        
        return filepath
    
    def _export_to_json(self, cards: List[AnkiCard], identifier: str) -> str:
        """Export cards to JSON format."""
        # Create export directory
        export_dir = os.path.join(os.path.dirname(self.sessions_dir), "anki_exports")
        os.makedirs(export_dir, exist_ok=True)
        
        # Generate filename
        filename = f"anki_{identifier}.json"
        filepath = os.path.join(export_dir, filename)
        
        # Convert cards to dict format
        cards_data = []
        for card in cards:
            card_dict = {
                'front': card.front,
                'back': card.back,
                'tags': card.tags
            }
            if card.context:
                card_dict['context'] = card.context
            if card.created_at:
                card_dict['created_at'] = card.created_at
            cards_data.append(card_dict)
        
        # Write JSON
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump({
                'cards': cards_data,
                'exported_at': datetime.now().isoformat(),
                'total_cards': len(cards_data)
            }, f, ensure_ascii=False, indent=2)
        
        if self.logger:
            self.logger.info(f"[AnkiExporter] Exported {len(cards)} cards to {filepath}")
        
        return filepath