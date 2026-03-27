"""
Base Watcher Module

Abstract base class for all watcher scripts in the AI Employee system.
All watchers inherit from this class and implement check_for_updates() and create_action_file().
"""

import time
import logging
from pathlib import Path
from abc import ABC, abstractmethod
from datetime import datetime
from typing import List, Dict, Any, Optional

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler(),
        logging.FileHandler('watchers.log', encoding='utf-8')
    ]
)


class BaseWatcher(ABC):
    """
    Abstract base class for all watcher scripts.
    
    Watchers monitor external sources (email, files, APIs) and create
    action files in the Needs_Action folder for Qwen Code to process.
    """
    
    def __init__(self, vault_path: str, check_interval: int = 60):
        """
        Initialize the watcher.
        
        Args:
            vault_path: Path to the Obsidian vault root
            check_interval: Seconds between checks (default: 60)
        """
        self.vault_path = Path(vault_path)
        self.needs_action = self.vault_path / 'Needs_Action'
        self.check_interval = check_interval
        self.logger = logging.getLogger(self.__class__.__name__)
        self.processed_ids: set = set()
        self.running = False
        
        # Ensure Needs_Action folder exists
        self.needs_action.mkdir(parents=True, exist_ok=True)
        
    @abstractmethod
    def check_for_updates(self) -> List[Dict[str, Any]]:
        """
        Check the external source for new items.
        
        Returns:
            List of dictionaries containing item data to process
        """
        pass
    
    @abstractmethod
    def create_action_file(self, item: Dict[str, Any]) -> Optional[Path]:
        """
        Create a markdown action file in the Needs_Action folder.
        
        Args:
            item: Dictionary containing item data
            
        Returns:
            Path to created file, or None if creation failed
        """
        pass
    
    def generate_filename(self, prefix: str, unique_id: str) -> str:
        """
        Generate a unique filename for an action file.
        
        Args:
            prefix: File prefix (e.g., 'EMAIL', 'FILE', 'WHATSAPP')
            unique_id: Unique identifier for the item
            
        Returns:
            Filename string
        """
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        # Sanitize unique_id for filesystem
        safe_id = ''.join(c if c.isalnum() or c in '-_' else '_' for c in unique_id[:50])
        return f"{prefix}_{safe_id}_{timestamp}.md"
    
    def run(self):
        """
        Main run loop for the watcher.
        Continuously checks for updates and creates action files.
        """
        self.running = True
        self.logger.info(f'Starting {self.__class__.__name__}')
        self.logger.info(f'Vault path: {self.vault_path}')
        self.logger.info(f'Check interval: {self.check_interval}s')
        
        try:
            while self.running:
                try:
                    items = self.check_for_updates()
                    self.logger.debug(f'Found {len(items)} new items')
                    
                    for item in items:
                        filepath = self.create_action_file(item)
                        if filepath:
                            self.logger.info(f'Created action file: {filepath.name}')
                            
                except Exception as e:
                    self.logger.error(f'Error checking for updates: {e}', exc_info=True)
                
                time.sleep(self.check_interval)
                
        except KeyboardInterrupt:
            self.logger.info('Watcher stopped by user')
        except Exception as e:
            self.logger.error(f'Fatal error: {e}', exc_info=True)
            raise
        finally:
            self.running = False
            self.logger.info(f'{self.__class__.__name__} stopped')
    
    def stop(self):
        """Stop the watcher loop."""
        self.running = False
        self.logger.info('Stop signal received')


def create_markdown_content(frontmatter: Dict[str, Any], body: str) -> str:
    """
    Create markdown content with YAML frontmatter.
    
    Args:
        frontmatter: Dictionary of frontmatter fields
        body: Markdown body content
        
    Returns:
        Complete markdown string
    """
    fm_lines = ['---']
    for key, value in frontmatter.items():
        if isinstance(value, list):
            fm_lines.append(f'{key}:')
            for item in value:
                fm_lines.append(f'  - {item}')
        elif isinstance(value, bool):
            fm_lines.append(f'{key}: {str(value).lower()}')
        elif isinstance(value, (int, float)):
            fm_lines.append(f'{key}: {value}')
        else:
            fm_lines.append(f'{key}: {value}')
    fm_lines.append('---')
    
    return '\n'.join(fm_lines) + '\n\n' + body
