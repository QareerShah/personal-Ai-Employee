#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
File System Watcher - Monitors a drop folder for new files.

When files are added to the watched folder, this watcher:
1. Copies the file to the vault
2. Creates a metadata .md file in Needs_Action
3. Logs the action

This is the simplest watcher to set up - just drop files in a folder!

Usage:
    python filesystem_watcher.py --vault /path/to/vault --watch /path/to/drop

Args:
    --vault: Path to Obsidian vault (required)
    --watch: Path to folder to watch (default: ./drop_folder)
    --interval: Check interval in seconds (default: 5)
"""

import argparse
import shutil
import hashlib
from pathlib import Path
from datetime import datetime
from typing import List, Dict, Any

from base_watcher import BaseWatcher


class FileDropItem:
    """Represents a file dropped for processing."""
    
    def __init__(self, source_path: Path):
        self.source_path = source_path
        self.name = source_path.name
        self.size = source_path.stat().st_size
        self.modified = datetime.fromtimestamp(source_path.stat().st_mtime)
        self.content_hash = self._compute_hash()
    
    def _compute_hash(self) -> str:
        """Compute MD5 hash of file content."""
        hash_md5 = hashlib.md5()
        with open(self.source_path, "rb") as f:
            for chunk in iter(lambda: f.read(4096), b""):
                hash_md5.update(chunk)
        return hash_md5.hexdigest()
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            'name': self.name,
            'size': self.size,
            'modified': self.modified.isoformat(),
            'hash': self.content_hash,
            'source': str(self.source_path)
        }


class FileSystemWatcher(BaseWatcher):
    """
    Watches a folder for new files and creates action files.
    
    Uses polling (not watchdog) for simplicity - no additional dependencies needed.
    """
    
    def __init__(self, vault_path: str, watch_folder: str, check_interval: int = 5):
        """
        Initialize the file system watcher.
        
        Args:
            vault_path: Path to the Obsidian vault
            watch_folder: Path to folder to monitor for new files
            check_interval: Seconds between checks (default: 5)
        """
        super().__init__(vault_path, check_interval)
        
        self.watch_folder = Path(watch_folder)
        self.watch_folder.mkdir(parents=True, exist_ok=True)
        
        # Create a subfolder for processed files
        self.processed_folder = self.watch_folder / '.processed'
        self.processed_folder.mkdir(exist_ok=True)
        
        # Track file hashes instead of IDs
        self.processed_hashes: set = set()
        
        self.logger.info(f'Watching folder: {self.watch_folder}')

    def check_for_updates(self) -> List[FileDropItem]:
        """
        Check for new files in the watch folder.
        
        Returns:
            List of FileDropItem objects for new files
        """
        new_items = []
        
        # Get all files in watch folder (not directories, not .processed subfolder)
        try:
            files = [f for f in self.watch_folder.iterdir() 
                    if f.is_file() and not f.name.startswith('.')]
        except Exception as e:
            self.logger.error(f'Error reading watch folder: {e}')
            return []
        
        for file_path in files:
            try:
                item = FileDropItem(file_path)
                
                # Skip if already processed
                if item.content_hash in self.processed_hashes:
                    self.logger.debug(f'Skipping already processed: {item.name}')
                    continue
                
                new_items.append(item)
                self.processed_hashes.add(item.content_hash)
                
            except Exception as e:
                self.logger.error(f'Error processing file {file_path}: {e}')
        
        return new_items

    def create_action_file(self, item: FileDropItem) -> Path:
        """
        Create an action file for the dropped file.
        
        Args:
            item: FileDropItem to create action file for
            
        Returns:
            Path to created action file
        """
        # Copy file to vault
        dest_path = self.vault_path / 'Inbox' / f'FILE_{item.name}'
        shutil.copy2(item.source_path, dest_path)
        
        # Move original to processed folder
        processed_path = self.processed_folder / f'{datetime.now().strftime("%Y%m%d_%H%M%S")}_{item.name}'
        item.source_path.rename(processed_path)
        
        # Generate priority based on filename keywords
        priority = self._detect_priority(item.name)
        
        # Create metadata file in Needs_Action
        frontmatter = self.generate_frontmatter(
            item_type='file_drop',
            original_name=f'"{item.name}"',
            file_size=f'{item.size}',
            file_hash=f'"{item.content_hash}"',
            priority=priority,
            copied_to=f'"Inbox/FILE_{item.name}"'
        )
        
        content = f'''{frontmatter}

# File Drop: {item.name}

## File Details

- **Original Name:** {item.name}
- **Size:** {self._format_size(item.size)}
- **Modified:** {item.modified.strftime("%Y-%m-%d %H:%M:%S")}
- **Content Hash:** {item.content_hash}
- **Copied To:** `Inbox/FILE_{item.name}`

## Suggested Actions

- [ ] Review file content
- [ ] Categorize file
- [ ] Take necessary action
- [ ] Move to appropriate folder

## Notes

File was automatically detected and copied from the drop folder.

---
*Generated by FileSystemWatcher*
'''
        
        # Write action file
        action_path = self.needs_action / f'FILE_{item.name.replace(" ", "_")}.md'
        action_path.write_text(content)
        
        self.logger.info(f'Processed file: {item.name} -> {action_path.name}')
        
        return action_path

    def _detect_priority(self, filename: str) -> str:
        """
        Detect priority level from filename keywords.
        
        Args:
            filename: Name of the file
            
        Returns:
            Priority level string
        """
        filename_lower = filename.lower()
        
        # Critical keywords
        if any(kw in filename_lower for kw in ['urgent', 'asap', 'emergency', 'critical']):
            return 'critical'
        
        # High priority keywords
        if any(kw in filename_lower for kw in ['invoice', 'payment', 'contract', 'legal', 'tax']):
            return 'high'
        
        # Normal priority (default)
        return 'normal'

    def _format_size(self, size_bytes: int) -> str:
        """Format file size in human-readable format."""
        for unit in ['B', 'KB', 'MB', 'GB']:
            if size_bytes < 1024.0:
                return f'{size_bytes:.2f} {unit}'
            size_bytes /= 1024.0
        return f'{size_bytes:.2f} TB'


def main():
    """Main entry point for the filesystem watcher."""
    parser = argparse.ArgumentParser(
        description='Monitor a folder for new files and create action items'
    )
    parser.add_argument(
        '--vault', '-v',
        required=True,
        help='Path to Obsidian vault'
    )
    parser.add_argument(
        '--watch', '-w',
        default='./drop_folder',
        help='Path to folder to watch (default: ./drop_folder)'
    )
    parser.add_argument(
        '--interval', '-i',
        type=int,
        default=5,
        help='Check interval in seconds (default: 5)'
    )
    
    args = parser.parse_args()
    
    # Validate vault path
    vault_path = Path(args.vault)
    if not vault_path.exists():
        print(f'Error: Vault path does not exist: {vault_path}')
        print('Please create the vault directory first.')
        return 1
    
    # Create and run watcher
    watcher = FileSystemWatcher(
        vault_path=str(vault_path),
        watch_folder=args.watch,
        check_interval=args.interval
    )
    
    print(f'📁 FileSystemWatcher starting...')
    print(f'   Vault: {vault_path}')
    print(f'   Watch Folder: {args.watch}')
    print(f'   Check Interval: {args.interval}s')
    print(f'\nDrop files in "{args.watch}" to create action items.')
    print(f'Press Ctrl+C to stop.\n')
    
    watcher.run()
    
    return 0


if __name__ == '__main__':
    exit(main())
