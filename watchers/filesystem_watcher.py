"""
File System Watcher - Monitors a drop folder for new files.

When files are added to the drop folder, this watcher:
1. Copies the file to /Needs_Action folder
2. Creates a metadata .md file with file information
3. AI Employee processes the file autonomously

Usage:
    python filesystem_watcher.py /path/to/vault /path/to/drop_folder
"""

import sys
import shutil
import hashlib
from pathlib import Path
from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler, FileCreatedEvent

from base_watcher import BaseWatcher


class DropFolderHandler(FileSystemEventHandler):
    """
    Handles file system events for the drop folder.
    """
    
    def __init__(self, watcher: 'FileSystemWatcher'):
        """
        Initialize the handler.
        
        Args:
            watcher: The parent FileSystemWatcher instance
        """
        self.watcher = watcher
        self.logger = watcher.logger

    def on_created(self, event):
        """
        Handle file creation events.
        
        Args:
            event: FileCreatedEvent from watchdog
        """
        if event.is_directory:
            return
        
        source = Path(event.src_path)
        self.logger.info(f'New file detected: {source.name}')
        
        try:
            # Generate unique ID based on file content
            file_id = self._get_file_hash(source)
            
            # Check if already processed
            if self.watcher.is_processed(file_id):
                self.logger.info(f'File already processed: {source.name}')
                return
            
            # Copy file to Needs_Action folder
            dest = self.watcher.needs_action / f'FILE_{source.name}'
            shutil.copy2(source, dest)
            
            # Create metadata file
            meta_path = self.watcher.create_action_file({
                'source': source,
                'dest': dest,
                'file_id': file_id
            })
            
            # Mark as processed
            self.watcher.mark_processed(file_id)
            
            self.logger.info(f'Processed file: {source.name} -> {meta_path.name}')
            
        except Exception as e:
            self.logger.error(f'Error processing file {source.name}: {e}')

    def _get_file_hash(self, filepath: Path) -> str:
        """
        Generate a hash of the file content for deduplication.
        
        Args:
            filepath: Path to the file
            
        Returns:
            str: SHA256 hash of file content
        """
        hasher = hashlib.sha256()
        with open(filepath, 'rb') as f:
            # Read in chunks for large files
            for chunk in iter(lambda: f.read(8192), b''):
                hasher.update(chunk)
        return hasher.hexdigest()[:16]  # Use first 16 chars for brevity


class FileSystemWatcher(BaseWatcher):
    """
    Watches a drop folder for new files and creates action files.
    """
    
    def __init__(self, vault_path: str, drop_folder: str, check_interval: int = 5):
        """
        Initialize the file system watcher.
        
        Args:
            vault_path: Path to the Obsidian vault root
            drop_folder: Path to the folder to monitor
            check_interval: Seconds between checks (default: 5)
        """
        super().__init__(vault_path, check_interval)
        
        self.drop_folder = Path(drop_folder)
        self.drop_folder.mkdir(parents=True, exist_ok=True)
        
        self.logger.info(f'Drop folder: {self.drop_folder}')

    def check_for_updates(self) -> list:
        """
        This method is not used for watchdog-based watching.
        The watchdog observer handles real-time events.
        
        Returns:
            list: Empty list (watchdog handles events directly)
        """
        return []

    def create_action_file(self, item: dict) -> Path:
        """
        Create a metadata .md file for the dropped file.
        
        Args:
            item: Dictionary containing source, dest, and file_id
            
        Returns:
            Path: Path to the created metadata file
        """
        source = item['source']
        dest = item['dest']
        file_id = item['file_id']
        
        # Get file stats
        stat = source.stat()
        
        # Generate frontmatter
        frontmatter = self.generate_frontmatter(
            item_type='file_drop',
            original_name=f'"{source.name}"',
            file_id=f'"{file_id}"',
            size=stat.st_size,
            copied_to=f'"{dest.name}"'
        )
        
        # Create content
        content = f'''{frontmatter}

# File Drop for Processing

## File Information
- **Original Name:** {source.name}
- **Size:** {self._format_size(stat.st_size)}
- **Detected:** {self._format_timestamp(stat.st_ctime)}
- **Copied To:** {dest.name}

## Instructions for AI Employee
1. Review the dropped file
2. Determine required action
3. Process accordingly
4. Move original file and this metadata to /Done when complete

## Action Log
- [ ] File reviewed
- [ ] Action determined
- [ ] Processing complete
- [ ] Moved to /Done

---
*Auto-generated by FileSystemWatcher*
'''
        
        # Write metadata file
        meta_path = self.needs_action / f'META_{source.stem}.md'
        meta_path.write_text(content)
        
        return meta_path

    def run(self):
        """
        Start the watchdog observer.
        """
        self.logger.info(f'Starting FileSystemWatcher')
        self.logger.info(f'Drop folder: {self.drop_folder}')
        
        # Create event handler and observer
        event_handler = DropFolderHandler(self)
        observer = Observer()
        observer.schedule(event_handler, str(self.drop_folder), recursive=False)
        
        # Start observer
        observer.start()
        self.logger.info('Watcher started. Press Ctrl+C to stop.')
        
        try:
            while True:
                # Keep alive and check for processed cache cleanup
                self.clear_processed_cache()
                import time
                time.sleep(60)  # Cleanup every minute
        except KeyboardInterrupt:
            self.logger.info('Stopping watcher...')
            observer.stop()
        except Exception as e:
            self.logger.error(f'Fatal error: {e}')
            observer.stop()
        
        observer.join()
        self.logger.info('Watcher stopped')

    @staticmethod
    def _format_size(size_bytes: int) -> str:
        """
        Format file size in human-readable format.
        
        Args:
            size_bytes: Size in bytes
            
        Returns:
            str: Formatted size string
        """
        for unit in ['B', 'KB', 'MB', 'GB']:
            if size_bytes < 1024:
                return f'{size_bytes:.1f} {unit}'
            size_bytes /= 1024
        return f'{size_bytes:.1f} TB'

    @staticmethod
    def _format_timestamp(timestamp: float) -> str:
        """
        Format Unix timestamp as ISO format string.
        
        Args:
            timestamp: Unix timestamp
            
        Returns:
            str: Formatted timestamp
        """
        from datetime import datetime
        return datetime.fromtimestamp(timestamp).isoformat()


def main():
    """
    Main entry point for the filesystem watcher.
    """
    if len(sys.argv) < 3:
        print('Usage: python filesystem_watcher.py <vault_path> <drop_folder>')
        print('')
        print('Arguments:')
        print('  vault_path   - Path to your Obsidian vault root')
        print('  drop_folder  - Path to the folder to monitor for new files')
        print('')
        print('Example:')
        print('  python filesystem_watcher.py ./AI_Employee_Vault ./drop_folder')
        sys.exit(1)
    
    vault_path = sys.argv[1]
    drop_folder = sys.argv[2]
    
    # Validate vault path
    if not Path(vault_path).exists():
        print(f'Error: Vault path does not exist: {vault_path}')
        sys.exit(1)
    
    # Create and run watcher
    watcher = FileSystemWatcher(vault_path, drop_folder)
    watcher.run()


if __name__ == '__main__':
    main()
