"""
File System Watcher Module

Monitors a drop folder for new files and creates action files in the Needs_Action folder.
This is the simplest Watcher to set up and is perfect for Bronze Tier.

Usage:
    python filesystem_watcher.py /path/to/vault /path/to/drop_folder
"""

import sys
import shutil
import hashlib
from pathlib import Path
from datetime import datetime
from typing import List, Dict, Any, Optional

from base_watcher import BaseWatcher


class FileDropItem:
    """Represents a file that was dropped into the monitored folder."""
    
    def __init__(self, source_path: Path, vault_path: Path):
        self.source_path = source_path
        self.vault_path = vault_path
        self.name = source_path.name
        self.size = source_path.stat().st_size
        self.created = source_path.stat().st_ctime
        self.modified = source_path.stat().st_mtime
        
        # Generate unique ID based on file content
        self.id = self._generate_file_id()
        
    def _generate_file_id(self) -> str:
        """Generate a unique ID based on file path and modification time."""
        content = f"{self.source_path}:{self.modified}:{self.size}"
        return hashlib.md5(content.encode()).hexdigest()[:12]
    
    def __repr__(self) -> str:
        return f"FileDropItem(name={self.name}, size={self.size} bytes)"


class FilesystemWatcher(BaseWatcher):
    """
    Watches a drop folder for new files.
    
    When a file is detected:
    1. Copy it to the vault's Inbox folder
    2. Create an action file in Needs_Action with metadata
    3. Log the action
    """
    
    def __init__(self, vault_path: str, drop_folder: Optional[str] = None, check_interval: int = 30):
        """
        Initialize the Filesystem Watcher.
        
        Args:
            vault_path: Path to the Obsidian vault root directory
            drop_folder: Path to the folder to monitor (default: vault/Inbox/Drop)
            check_interval: Seconds between checks (default: 30)
        """
        super().__init__(vault_path, check_interval)
        
        # Set up drop folder
        if drop_folder:
            self.drop_folder = Path(drop_folder)
        else:
            self.drop_folder = self.inbox / 'Drop'
        
        # Create drop folder if it doesn't exist
        self.drop_folder.mkdir(parents=True, exist_ok=True)
        
        # Track processed files by their hash
        self.processed_files: Dict[str, str] = {}  # id -> destination path
        
        self.logger.info(f"Monitoring drop folder: {self.drop_folder}")
    
    def check_for_updates(self) -> List[FileDropItem]:
        """
        Check the drop folder for new files.
        
        Returns:
            List of new FileDropItem objects
        """
        new_items = []
        
        try:
            # Get all files in drop folder
            files = [f for f in self.drop_folder.iterdir() if f.is_file()]
            
            for file_path in files:
                item = FileDropItem(file_path, self.vault_path)
                
                # Skip if already processed
                if self.is_processed(item.id):
                    self.logger.debug(f"Skipping already processed file: {file_path.name}")
                    continue
                
                new_items.append(item)
                
        except Exception as e:
            self.logger.error(f"Error checking drop folder: {e}")
        
        return new_items
    
    def create_action_file(self, item: FileDropItem) -> Optional[Path]:
        """
        Create an action file for a dropped file.
        
        Args:
            item: The FileDropItem to create an action file for
            
        Returns:
            Path to the created action file
        """
        try:
            # Copy file to vault inbox
            dest_path = self.inbox / f"FILE_{item.id}_{item.name}"
            shutil.copy2(item.source_path, dest_path)
            
            # Remove original from drop folder
            item.source_path.unlink()
            
            # Create action file
            timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
            action_filename = f"FILE_{timestamp}_{item.name.replace(' ', '_')}.md"
            action_path = self.needs_action / action_filename
            
            # Determine file type hint
            file_type = self._guess_file_type(item.name)
            
            content = f"""---
type: file_drop
original_name: {item.name}
stored_as: {dest_path.name}
size: {self._format_size(item.size)}
size_bytes: {item.size}
file_type: {file_type}
received: {datetime.now().isoformat()}
status: pending
priority: normal
---

# File Drop: {item.name}

## File Information
- **Original Name:** {item.name}
- **Size:** {self._format_size(item.size)}
- **Type:** {file_type}
- **Received:** {datetime.now().strftime("%Y-%m-%d %H:%M")}
- **Stored At:** `Inbox/{dest_path.name}`

## Content Preview

"""
            
            # Add content preview for text files
            if file_type in ['text', 'markdown', 'code', 'json', 'csv']:
                try:
                    preview = self._get_text_preview(dest_path)
                    content += f"```\n{preview}\n```\n"
                except Exception as e:
                    content += f"*Could not preview: {e}*\n"
            else:
                content += f"*{file_type} file - open to view content*\n"
            
            content += f"""
## Suggested Actions

- [ ] Review file content
- [ ] Categorize file (move to appropriate folder)
- [ ] Take required action
- [ ] Move to Done when complete

## Notes

```
Add notes here...
```

---
*Created by FilesystemWatcher v0.1*
"""
            
            # Write action file
            action_path.write_text(content, encoding='utf-8')
            
            # Mark as processed
            self.mark_processed(item.id)
            self.processed_files[item.id] = str(dest_path)
            
            # Create metadata file
            self.create_metadata_file(action_path, {
                'source_path': str(item.source_path),
                'dest_path': str(dest_path),
                'file_size': item.size,
                'file_type': file_type
            })
            
            return action_path
            
        except Exception as e:
            self.logger.error(f"Error creating action file: {e}")
            return None
    
    def _guess_file_type(self, filename: str) -> str:
        """Guess the file type based on extension."""
        ext = Path(filename).suffix.lower()
        
        type_map = {
            '.txt': 'text',
            '.md': 'markdown',
            '.pdf': 'pdf',
            '.doc': 'document',
            '.docx': 'document',
            '.xls': 'spreadsheet',
            '.xlsx': 'spreadsheet',
            '.csv': 'csv',
            '.json': 'json',
            '.xml': 'xml',
            '.png': 'image',
            '.jpg': 'image',
            '.jpeg': 'image',
            '.gif': 'image',
            '.svg': 'image',
            '.mp3': 'audio',
            '.wav': 'audio',
            '.mp4': 'video',
            '.avi': 'video',
            '.zip': 'archive',
            '.rar': 'archive',
            '.py': 'code',
            '.js': 'code',
            '.ts': 'code',
            '.java': 'code',
            '.cpp': 'code',
            '.c': 'code',
            '.html': 'code',
            '.css': 'code',
        }
        
        return type_map.get(ext, 'unknown')
    
    def _format_size(self, size_bytes: int) -> str:
        """Format file size in human-readable format."""
        for unit in ['B', 'KB', 'MB', 'GB']:
            if size_bytes < 1024:
                return f"{size_bytes:.1f} {unit}"
            size_bytes /= 1024
        return f"{size_bytes:.1f} TB"
    
    def _get_text_preview(self, file_path: Path, max_lines: int = 20) -> str:
        """Get a preview of a text file."""
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                lines = []
                for i, line in enumerate(f):
                    if i >= max_lines:
                        lines.append(f"... ({max_lines} lines max preview)")
                        break
                    lines.append(line.rstrip())
                return '\n'.join(lines)
        except UnicodeDecodeError:
            # Try with latin-1 encoding
            with open(file_path, 'r', encoding='latin-1') as f:
                lines = []
                for i, line in enumerate(f):
                    if i >= max_lines:
                        break
                    lines.append(line.rstrip())
                return '\n'.join(lines)


def main():
    """Main entry point for running the Filesystem Watcher."""
    if len(sys.argv) < 2:
        print("Usage: python filesystem_watcher.py <vault_path> [drop_folder]")
        print("")
        print("Arguments:")
        print("  vault_path   - Path to your Obsidian vault")
        print("  drop_folder  - Path to folder to monitor (optional, default: vault/Inbox/Drop)")
        print("")
        print("Example:")
        print("  python filesystem_watcher.py C:/Users/YourName/Documents/AI_Vault")
        print("  python filesystem_watcher.py C:/Users/YourName/Documents/AI_Vault C:/Downloads")
        sys.exit(1)
    
    vault_path = sys.argv[1]
    drop_folder = sys.argv[2] if len(sys.argv) > 2 else None
    
    # Validate vault path
    if not Path(vault_path).exists():
        print(f"Error: Vault path does not exist: {vault_path}")
        sys.exit(1)
    
    # Create and run watcher
    watcher = FilesystemWatcher(vault_path, drop_folder, check_interval=30)
    
    print(f"[Filesystem Watcher] Starting...")
    print(f"   Vault: {vault_path}")
    print(f"   Drop Folder: {watcher.drop_folder}")
    print(f"   Check Interval: {watcher.check_interval}s")
    print(f"")
    print(f"   Drop files into the drop folder to create action items.")
    print(f"   Press Ctrl+C to stop.")
    print(f"")
    
    try:
        watcher.run()
    except KeyboardInterrupt:
        print(f"\n\n⏹️  Filesystem Watcher stopped.")
        print(f"   Total items processed: {watcher.items_processed}")


if __name__ == "__main__":
    main()
