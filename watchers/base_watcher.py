#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Base Watcher - Abstract base class for all watcher scripts.

All watchers follow the same pattern:
1. Monitor a data source (Gmail, WhatsApp, filesystem, etc.)
2. Detect new/changed items
3. Create action files in the Needs_Action folder

Usage:
    Subclass this and implement check_for_updates() and create_action_file()
"""

import time
import logging
from pathlib import Path
from abc import ABC, abstractmethod
from datetime import datetime
from typing import Optional


class BaseWatcher(ABC):
    """
    Abstract base class for all watcher scripts.
    
    Subclasses must implement:
    - check_for_updates(): Return list of new items to process
    - create_action_file(item): Create .md file in Needs_Action folder
    """

    def __init__(self, vault_path: str, check_interval: int = 60):
        """
        Initialize the watcher.
        
        Args:
            vault_path: Path to the Obsidian vault
            check_interval: Seconds between checks (default: 60)
        """
        self.vault_path = Path(vault_path)
        self.needs_action = self.vault_path / 'Needs_Action'
        self.inbox = self.vault_path / 'Inbox'
        self.logs = self.vault_path / 'Logs'
        self.check_interval = check_interval
        
        # Ensure directories exist
        self.needs_action.mkdir(parents=True, exist_ok=True)
        self.inbox.mkdir(parents=True, exist_ok=True)
        self.logs.mkdir(parents=True, exist_ok=True)
        
        # Setup logging
        self.logger = self._setup_logging()
        
        # Track processed items to avoid duplicates
        self.processed_ids: set = set()
        
        # State file for persistence across restarts
        self.state_file = self.vault_path / f'.state_{self.__class__.__name__.lower()}.json'
        self._load_state()

    def _setup_logging(self) -> logging.Logger:
        """Setup logging to both file and console."""
        logger = logging.getLogger(self.__class__.__name__)
        logger.setLevel(logging.INFO)
        
        # Create formatter
        formatter = logging.Formatter(
            '%(asctime)s - %(name)s - %(levelname)s - %(message)s',
            datefmt='%Y-%m-%d %H:%M:%S'
        )
        
        # File handler - log to vault
        log_file = self.logs / f'{datetime.now().strftime("%Y-%m-%d")}_{self.__class__.__name__.lower()}.log'
        file_handler = logging.FileHandler(log_file)
        file_handler.setLevel(logging.DEBUG)
        file_handler.setFormatter(formatter)
        
        # Console handler
        console_handler = logging.StreamHandler()
        console_handler.setLevel(logging.INFO)
        console_handler.setFormatter(formatter)
        
        logger.addHandler(file_handler)
        logger.addHandler(console_handler)
        
        return logger

    def _load_state(self):
        """Load processed IDs from state file."""
        import json
        if self.state_file.exists():
            try:
                with open(self.state_file, 'r') as f:
                    state = json.load(f)
                    self.processed_ids = set(state.get('processed_ids', []))
            except Exception as e:
                self.logger.warning(f'Could not load state file: {e}')
                self.processed_ids = set()

    def _save_state(self):
        """Save processed IDs to state file."""
        import json
        try:
            # Only keep last 1000 IDs to prevent unbounded growth
            ids_list = list(self.processed_ids)[-1000:]
            with open(self.state_file, 'w') as f:
                json.dump({'processed_ids': ids_list}, f)
        except Exception as e:
            self.logger.error(f'Could not save state file: {e}')

    @abstractmethod
    def check_for_updates(self) -> list:
        """
        Check for new items to process.
        
        Returns:
            List of new items (format depends on watcher type)
        """
        pass

    @abstractmethod
    def create_action_file(self, item) -> Path:
        """
        Create an action file for the item.
        
        Args:
            item: Item to create action file for
            
        Returns:
            Path to created file
        """
        pass

    def run(self):
        """
        Main run loop. Continuously monitors and creates action files.
        
        This method runs indefinitely until interrupted (Ctrl+C).
        """
        self.logger.info(f'Starting {self.__class__.__name__}')
        self.logger.info(f'Vault path: {self.vault_path}')
        self.logger.info(f'Check interval: {self.check_interval}s')
        
        try:
            while True:
                try:
                    items = self.check_for_updates()
                    if items:
                        self.logger.info(f'Found {len(items)} new item(s)')
                        for item in items:
                            try:
                                filepath = self.create_action_file(item)
                                self.logger.info(f'Created action file: {filepath.name}')
                            except Exception as e:
                                self.logger.error(f'Error creating action file: {e}')
                    else:
                        self.logger.debug('No new items')
                except Exception as e:
                    self.logger.error(f'Error in check loop: {e}')
                
                time.sleep(self.check_interval)
        except KeyboardInterrupt:
            self.logger.info(f'{self.__class__.__name__} stopped by user')
            self._save_state()
        except Exception as e:
            self.logger.error(f'Fatal error: {e}')
            self._save_state()
            raise

    def generate_frontmatter(self, item_type: str, **kwargs) -> str:
        """
        Generate YAML frontmatter for action files.
        
        Args:
            item_type: Type of item (email, whatsapp, file_drop, etc.)
            **kwargs: Additional metadata fields
            
        Returns:
            YAML frontmatter string
        """
        lines = ['---', f'type: {item_type}', f'created: {datetime.now().isoformat()}', 'status: pending']
        
        for key, value in kwargs.items():
            lines.append(f'{key}: {value}')
        
        lines.append('---')
        return '\n'.join(lines)
