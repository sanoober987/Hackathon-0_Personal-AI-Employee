"""
Base Watcher - Abstract base class for all watcher scripts.

All watchers follow this pattern:
1. Monitor a specific input source (Gmail, WhatsApp, filesystem, etc.)
2. Detect new items requiring action
3. Create .md files in the /Needs_Action folder
4. AI Employee processes these files autonomously
"""

import time
import logging
from pathlib import Path
from abc import ABC, abstractmethod
from datetime import datetime


class BaseWatcher(ABC):
    """
    Abstract base class for all watcher implementations.
    
    Subclasses must implement:
    - check_for_updates(): Return list of new items to process
    - create_action_file(item): Create .md file in Needs_Action folder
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
        self.inbox = self.vault_path / 'Inbox'
        self.check_interval = check_interval
        
        # Ensure directories exist
        self.needs_action.mkdir(parents=True, exist_ok=True)
        self.inbox.mkdir(parents=True, exist_ok=True)
        
        # Setup logging
        self.logger = logging.getLogger(self.__class__.__name__)
        self.logger.setLevel(logging.INFO)
        
        # Track processed items to avoid duplicates
        self.processed_ids = set()
        
        # Create logs directory
        logs_dir = self.vault_path.parent / 'logs'
        logs_dir.mkdir(parents=True, exist_ok=True)
        
        # Setup file handler
        log_file = logs_dir / f'{self.__class__.__name__.lower()}.log'
        file_handler = logging.FileHandler(log_file)
        file_handler.setLevel(logging.INFO)
        
        # Create formatter
        formatter = logging.Formatter(
            '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
        )
        file_handler.setFormatter(formatter)
        self.logger.addHandler(file_handler)
        
        # Also log to console
        console_handler = logging.StreamHandler()
        console_handler.setLevel(logging.INFO)
        console_handler.setFormatter(formatter)
        self.logger.addHandler(console_handler)

    @abstractmethod
    def check_for_updates(self) -> list:
        """
        Check for new items that require action.
        
        Returns:
            list: List of new items to process
        """
        pass

    @abstractmethod
    def create_action_file(self, item) -> Path:
        """
        Create a .md action file in the Needs_Action folder.
        
        Args:
            item: The item to create an action file for
            
        Returns:
            Path: Path to the created file
        """
        pass

    def run(self):
        """
        Main run loop. Continuously monitors for new items.
        
        This method runs indefinitely until interrupted (Ctrl+C).
        """
        self.logger.info(f'Starting {self.__class__.__name__}')
        self.logger.info(f'Vault path: {self.vault_path}')
        self.logger.info(f'Check interval: {self.check_interval}s')
        
        try:
            while True:
                try:
                    items = self.check_for_updates()
                    for item in items:
                        try:
                            filepath = self.create_action_file(item)
                            self.logger.info(f'Created action file: {filepath.name}')
                        except Exception as e:
                            self.logger.error(f'Error creating action file: {e}')
                except Exception as e:
                    self.logger.error(f'Error in check loop: {e}')
                
                time.sleep(self.check_interval)
        except KeyboardInterrupt:
            self.logger.info(f'{self.__class__.__name__} stopped by user')
        except Exception as e:
            self.logger.error(f'Fatal error: {e}')
            raise

    def generate_frontmatter(self, item_type: str, **kwargs) -> str:
        """
        Generate YAML frontmatter for action files.
        
        Args:
            item_type: Type of item (email, file_drop, whatsapp, etc.)
            **kwargs: Additional metadata fields
            
        Returns:
            str: YAML frontmatter string
        """
        frontmatter = [
            '---',
            f'type: {item_type}',
            f'created: {datetime.now().isoformat()}',
            'status: pending',
            'priority: normal',
        ]
        
        # Add custom fields
        for key, value in kwargs.items():
            frontmatter.append(f'{key}: {value}')
        
        frontmatter.append('---')
        return '\n'.join(frontmatter)

    def mark_processed(self, item_id: str):
        """
        Mark an item as processed to avoid duplicates.
        
        Args:
            item_id: Unique identifier for the item
        """
        self.processed_ids.add(item_id)

    def is_processed(self, item_id: str) -> bool:
        """
        Check if an item has already been processed.
        
        Args:
            item_id: Unique identifier for the item
            
        Returns:
            bool: True if already processed
        """
        return item_id in self.processed_ids

    def clear_processed_cache(self, max_age_hours: int = 24):
        """
        Clear old processed items from cache.
        
        Args:
            max_age_hours: Keep items for this many hours (default: 24)
        """
        # Implementation depends on persistence strategy
        # For now, just limit cache size
        if len(self.processed_ids) > 1000:
            # Clear oldest half
            self.processed_ids = set(list(self.processed_ids)[-500:])
