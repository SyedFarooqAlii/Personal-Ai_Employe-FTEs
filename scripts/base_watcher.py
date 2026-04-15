"""
Base Watcher Module

Abstract base class for all Watcher scripts in the AI Employee system.
Watchers are lightweight Python scripts that run continuously, monitoring
various inputs and creating actionable files for Claude to process.
"""

import time
import logging
from pathlib import Path
from abc import ABC, abstractmethod
from datetime import datetime
from typing import List, Any, Optional


class BaseWatcher(ABC):
    """
    Abstract base class for all Watcher implementations.
    
    All Watchers follow the same pattern:
    1. Continuously monitor a data source (Gmail, WhatsApp, filesystem, etc.)
    2. Detect new items that require action
    3. Create .md files in the Needs_Action folder
    4. Track processed items to avoid duplicates
    """
    
    def __init__(self, vault_path: str, check_interval: int = 60):
        """
        Initialize the Watcher.
        
        Args:
            vault_path: Path to the Obsidian vault root directory
            check_interval: Seconds between checks (default: 60)
        """
        self.vault_path = Path(vault_path)
        self.needs_action = self.vault_path / 'Needs_Action'
        self.inbox = self.vault_path / 'Inbox'
        self.logs_dir = self.vault_path / 'Logs'
        self.check_interval = check_interval
        
        # Ensure directories exist
        self.needs_action.mkdir(parents=True, exist_ok=True)
        self.inbox.mkdir(parents=True, exist_ok=True)
        self.logs_dir.mkdir(parents=True, exist_ok=True)
        
        # Set up logging
        self._setup_logging()
        
        # Track processed items to avoid duplicates
        self.processed_ids: set = set()
        
        # State tracking
        self.running = False
        self.items_processed = 0
        
    def _setup_logging(self) -> None:
        """Set up logging to both file and console."""
        log_file = self.logs_dir / f'{datetime.now().strftime("%Y-%m-%d")}.log'
        
        # Create formatter
        formatter = logging.Formatter(
            '%(asctime)s - %(name)s - %(levelname)s - %(message)s',
            datefmt='%Y-%m-%d %H:%M:%S'
        )
        
        # File handler
        file_handler = logging.FileHandler(log_file)
        file_handler.setLevel(logging.DEBUG)
        file_handler.setFormatter(formatter)
        
        # Console handler
        console_handler = logging.StreamHandler()
        console_handler.setLevel(logging.INFO)
        console_handler.setFormatter(formatter)
        
        # Set up logger
        self.logger = logging.getLogger(self.__class__.__name__)
        self.logger.setLevel(logging.DEBUG)
        self.logger.addHandler(file_handler)
        self.logger.addHandler(console_handler)
        
    @abstractmethod
    def check_for_updates(self) -> List[Any]:
        """
        Check the data source for new items.
        
        Returns:
            List of new items that need processing
            
        Raises:
            Exception: If there's an error checking the data source
        """
        pass
    
    @abstractmethod
    def create_action_file(self, item: Any) -> Optional[Path]:
        """
        Create a .md action file in the Needs_Action folder.
        
        Args:
            item: The item to create an action file for
            
        Returns:
            Path to the created file, or None if creation failed
        """
        pass
    
    def process_item(self, item: Any) -> bool:
        """
        Process a single item by creating an action file.
        
        Args:
            item: The item to process
            
        Returns:
            True if processing succeeded, False otherwise
        """
        try:
            filepath = self.create_action_file(item)
            if filepath:
                self.items_processed += 1
                self.logger.info(f"Created action file: {filepath.name}")
                return True
            return False
        except Exception as e:
            self.logger.error(f"Error creating action file: {e}")
            return False
    
    def run(self) -> None:
        """
        Main run loop for the Watcher.
        
        Continuously checks for updates and processes new items.
        Runs until interrupted (Ctrl+C) or until stop() is called.
        """
        self.running = True
        self.logger.info(f"Starting {self.__class__.__name__}")
        self.logger.info(f"Vault path: {self.vault_path}")
        self.logger.info(f"Check interval: {self.check_interval} seconds")
        
        try:
            while self.running:
                try:
                    # Check for new items
                    items = self.check_for_updates()
                    
                    if items:
                        self.logger.info(f"Found {len(items)} new item(s) to process")
                        
                        for item in items:
                            self.process_item(item)
                    else:
                        self.logger.debug("No new items found")
                    
                except Exception as e:
                    self.logger.error(f"Error during check: {e}")
                
                # Wait before next check
                time.sleep(self.check_interval)
                
        except KeyboardInterrupt:
            self.logger.info(f"{self.__class__.__name__} interrupted by user")
        finally:
            self.running = False
            self.logger.info(f"{self.__class__.__name__} stopped")
            self.logger.info(f"Total items processed: {self.items_processed}")
    
    def stop(self) -> None:
        """Stop the Watcher gracefully."""
        self.running = False
        self.logger.info(f"Stop signal received for {self.__class__.__name__}")
    
    def get_item_id(self, item: Any) -> str:
        """
        Extract or generate a unique ID for an item.
        
        Override this method in subclasses to handle item-specific ID extraction.
        
        Args:
            item: The item to get an ID for
            
        Returns:
            Unique string identifier for the item
        """
        return str(hash(str(item)))
    
    def is_processed(self, item_id: str) -> bool:
        """
        Check if an item has already been processed.
        
        Args:
            item_id: The unique ID of the item
            
        Returns:
            True if already processed, False otherwise
        """
        return item_id in self.processed_ids
    
    def mark_processed(self, item_id: str) -> None:
        """
        Mark an item as processed.
        
        Args:
            item_id: The unique ID of the item
        """
        self.processed_ids.add(item_id)
        
        # Limit memory usage - keep only last 1000 IDs
        if len(self.processed_ids) > 1000:
            # Remove oldest items (approximation using set recreation)
            self.processed_ids = set(list(self.processed_ids)[-500:])
    
    def create_metadata_file(self, action_file: Path, metadata: dict) -> None:
        """
        Create a companion metadata file for an action file.
        
        Args:
            action_file: Path to the action file
            metadata: Dictionary of metadata to store
        """
        meta_path = action_file.with_suffix('.meta.json')
        import json
        
        meta_content = {
            'created': datetime.now().isoformat(),
            'watcher': self.__class__.__name__,
            **metadata
        }
        
        with open(meta_path, 'w') as f:
            json.dump(meta_content, f, indent=2)


if __name__ == "__main__":
    # Example usage / testing
    print("BaseWatcher is an abstract class.")
    print("Subclass it to create specific watchers (Gmail, WhatsApp, Filesystem, etc.)")
