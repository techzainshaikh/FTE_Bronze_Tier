"""
File System Watcher Module

Monitors a drop folder for new files and creates action files in the Needs_Action folder.
Uses watchdog library for efficient file system event monitoring.

Use Cases:
- Drop PDFs for processing
- Add images for analysis
- Import CSV files for data processing
- Any file-based workflow automation
"""

import os
import sys
import shutil
import hashlib
import time
from pathlib import Path
from datetime import datetime
from typing import List, Dict, Any, Optional

from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler, FileCreatedEvent

# Handle both package import and direct script execution
try:
    from .base_watcher import BaseWatcher, create_markdown_content
except ImportError:
    from base_watcher import BaseWatcher, create_markdown_content


# File type categories for auto-classification
FILE_CATEGORIES = {
    'document': ['.pdf', '.doc', '.docx', '.txt', '.md', '.rtf'],
    'spreadsheet': ['.xls', '.xlsx', '.csv', '.ods'],
    'image': ['.jpg', '.jpeg', '.png', '.gif', '.bmp', '.svg', '.webp'],
    'archive': ['.zip', '.rar', '.7z', '.tar', '.gz'],
    'data': ['.json', '.xml', '.yaml', '.yml', '.sql'],
    'code': ['.py', '.js', '.ts', '.java', '.cpp', '.c', '.h', '.cs'],
}


class DropFolderHandler(FileSystemEventHandler):
    """
    Handles file system events for the drop folder.
    """
    
    def __init__(self, watcher: 'FileSystemWatcher'):
        self.watcher = watcher
        self.logger = watcher.logger
        
    def on_created(self, event):
        """Handle file creation events."""
        if isinstance(event, FileCreatedEvent) and not event.is_directory:
            self.watcher.process_file(Path(event.src_path))


class FileSystemWatcher(BaseWatcher):
    """
    Watches a drop folder for new files.
    Creates action files for Qwen Code to process.
    """
    
    def __init__(self, vault_path: str, drop_folder: str = None, check_interval: int = 5):
        """
        Initialize File System Watcher.
        
        Args:
            vault_path: Path to Obsidian vault
            drop_folder: Path to drop folder (default: vault/Inbox)
            check_interval: Seconds between checks (default: 5)
        """
        super().__init__(vault_path, check_interval)
        
        # Set drop folder path
        if drop_folder is None:
            drop_folder = self.vault_path / 'Inbox'
        self.drop_folder = Path(drop_folder)
        
        # Ensure drop folder exists
        self.drop_folder.mkdir(parents=True, exist_ok=True)
        
        # Track processed files by hash
        self.processed_files: Dict[str, str] = {}  # hash -> filename
        
        # File system observer
        self.observer = None
        self.event_handler = DropFolderHandler(self)
        
        # Keywords for priority classification
        self.priority_keywords = ['urgent', 'invoice', 'contract', 'payment', 'deadline']
        
    def _calculate_file_hash(self, filepath: Path) -> str:
        """
        Calculate SHA256 hash of a file.
        
        Args:
            filepath: Path to file
            
        Returns:
            Hex string of file hash
        """
        sha256_hash = hashlib.sha256()
        with open(filepath, "rb") as f:
            for byte_block in iter(lambda: f.read(4096), b""):
                sha256_hash.update(byte_block)
        return sha256_hash.hexdigest()
    
    def _get_file_category(self, filepath: Path) -> str:
        """
        Categorize file by extension.
        
        Args:
            filepath: Path to file
            
        Returns:
            Category string
        """
        ext = filepath.suffix.lower()
        
        for category, extensions in FILE_CATEGORIES.items():
            if ext in extensions:
                return category
        
        return 'other'
    
    def _is_priority(self, filename: str) -> bool:
        """
        Check if filename indicates priority content.
        
        Args:
            filename: Name of file
            
        Returns:
            True if priority
        """
        filename_lower = filename.lower()
        return any(kw in filename_lower for kw in self.priority_keywords)
    
    def process_file(self, filepath: Path):
        """
        Process a newly detected file.
        
        Args:
            filepath: Path to the new file
        """
        try:
            # Skip hidden files and temp files
            if filepath.name.startswith('.') or filepath.name.endswith('.tmp'):
                self.logger.debug(f'Skipping temp/hidden file: {filepath.name}')
                return
            
            # Wait for file to be fully written
            time.sleep(0.5)
            
            # Calculate hash
            file_hash = self._calculate_file_hash(filepath)
            
            # Check if already processed
            if file_hash in self.processed_files.values():
                self.logger.debug(f'File already processed: {filepath.name}')
                return
            
            # Create action file
            item = {
                'filepath': str(filepath),
                'filename': filepath.name,
                'size': filepath.stat().st_size,
                'category': self._get_file_category(filepath),
                'priority': self._is_priority(filepath.name),
                'hash': file_hash,
                'modified': datetime.fromtimestamp(filepath.stat().st_mtime).isoformat()
            }
            
            action_path = self.create_action_file(item)
            if action_path:
                self.logger.info(f'Processed file: {filepath.name}')
                # Update dashboard after creating action file
                self._update_dashboard()
                
        except Exception as e:
            self.logger.error(f'Error processing file {filepath}: {e}')
    
    def _update_dashboard(self):
        """Update the dashboard with current status."""
        try:
            dashboard_path = self.vault_path / 'Dashboard.md'
            
            self.logger.debug(f'Vault path: {self.vault_path}')
            self.logger.debug(f'Dashboard path: {dashboard_path}')
            self.logger.debug(f'Dashboard exists: {dashboard_path.exists()}')

            if not dashboard_path.exists():
                self.logger.debug('Dashboard.md not found, skipping update')
                return

            # Count items
            needs_action_count = len(list(self.needs_action.glob('*.md')))
            self.logger.debug(f'Needs_Action path: {self.needs_action}')
            self.logger.debug(f'Needs_Action count: {needs_action_count}')

            # Read current dashboard
            content = dashboard_path.read_text(encoding='utf-8')

            # Update pending tasks count using line-by-line replacement
            lines = content.split('\n')
            new_lines = []
            updated = False
            for line in lines:
                if 'Pending Tasks' in line and line.strip().startswith('|'):
                    # Replace the entire line (match with or without extra spaces)
                    status_icon = "⚠️ " + str(needs_action_count) + " pending" if needs_action_count > 0 else "✅ Clear"
                    new_line = f'| Pending Tasks | {needs_action_count} | {status_icon} |'
                    self.logger.debug(f'Updating line: {line} -> {new_line}')
                    new_lines.append(new_line)
                    updated = True
                else:
                    new_lines.append(line)
            content = '\n'.join(new_lines)
            
            self.logger.debug(f'Line updated: {updated}')

            # Update last modified timestamp in frontmatter
            import re
            content = re.sub(
                r'last_updated: \d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}',
                f'last_updated: {datetime.now().strftime("%Y-%m-%dT%H:%M:%S")}',
                content
            )

            # Write updated dashboard
            dashboard_path.write_text(content, encoding='utf-8')
            self.logger.info(f'Dashboard updated (Pending Tasks: {needs_action_count})')

        except Exception as e:
            self.logger.error(f'Error updating dashboard: {e}', exc_info=True)
    
    def check_for_updates(self) -> List[Dict[str, Any]]:
        """
        This method is not used for filesystem watcher.
        The event handler processes files in real-time.
        
        Returns:
            Empty list
        """
        return []
    
    def create_action_file(self, item: Dict[str, Any]) -> Optional[Path]:
        """
        Create markdown action file for dropped file.
        
        Args:
            item: File data dictionary
            
        Returns:
            Path to created file or None
        """
        try:
            filepath = Path(item['filepath'])
            
            # Create frontmatter
            frontmatter = {
                'type': 'file_drop',
                'original_name': item['filename'],
                'file_path': str(filepath),
                'category': item['category'],
                'size': item['size'],
                'size_human': self._format_size(item['size']),
                'received': datetime.now().isoformat(),
                'modified': item['modified'],
                'priority': 'high' if item['priority'] else 'normal',
                'status': 'pending',
                'file_hash': item['hash']
            }
            
            # Create body
            body = f"""## File Information

**Original Name:** {item['filename']}  
**Category:** {item['category'].title()}  
**Size:** {self._format_size(item['size'])}  
**Received:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}  
**Priority:** {'HIGH ⚠️' if item['priority'] else 'Normal'}

---

## Suggested Actions

"""
            
            # Add category-specific actions
            if item['category'] == 'document':
                body += "- [ ] Read and summarize document\n"
                body += "- [ ] Extract key information\n"
                body += "- [ ] File in appropriate folder\n"
            elif item['category'] == 'spreadsheet':
                body += "- [ ] Analyze data\n"
                body += "- [ ] Generate summary/report\n"
                body += "- [ ] Update dashboard if needed\n"
            elif item['category'] == 'image':
                body += "- [ ] Analyze image content\n"
                body += "- [ ] Extract text if applicable (OCR)\n"
                body += "- [ ] Store in appropriate location\n"
            elif item['category'] == 'data':
                body += "- [ ] Parse and validate data\n"
                body += "- [ ] Process according to schema\n"
                body += "- [ ] Update relevant records\n"
            elif item['category'] == 'archive':
                body += "- [ ] Extract archive contents\n"
                body += "- [ ] Process extracted files\n"
                body += "- [ ] Clean up archive\n"
            else:
                body += "- [ ] Review file content\n"
                body += "- [ ] Determine appropriate action\n"
                body += "- [ ] Process and file accordingly\n"
            
            body += "\n## Notes\n\n*Add processing notes here*\n\n"
            body += "---\n*File will be moved to /Done after processing*\n"
            
            # Generate filename
            filename = self.generate_filename('FILE', item['filename'])
            filepath = self.needs_action / filename
            
            # Write file
            content = create_markdown_content(frontmatter, body)
            filepath.write_text(content, encoding='utf-8')
            
            return filepath
            
        except Exception as e:
            self.logger.error(f'Error creating action file: {e}')
            return None
    
    def _format_size(self, size_bytes: int) -> str:
        """
        Format file size in human-readable format.
        
        Args:
            size_bytes: Size in bytes
            
        Returns:
            Formatted size string
        """
        for unit in ['B', 'KB', 'MB', 'GB']:
            if size_bytes < 1024:
                return f"{size_bytes:.1f} {unit}"
            size_bytes /= 1024
        return f"{size_bytes:.1f} TB"
    
    def run(self):
        """
        Main run loop for the file system watcher.
        Uses watchdog Observer for efficient file monitoring.
        """
        self.running = True
        self.logger.info(f'Starting {self.__class__.__name__}')
        self.logger.info(f'Watching folder: {self.drop_folder}')
        
        try:
            # Set up observer
            self.observer = Observer()
            self.observer.schedule(self.event_handler, str(self.drop_folder), recursive=False)
            self.observer.start()
            self.logger.info(f'File watcher started, monitoring {self.drop_folder}')
            
            # Keep running
            while self.running:
                time.sleep(self.check_interval)
                
        except KeyboardInterrupt:
            self.logger.info('Watcher stopped by user')
        except Exception as e:
            self.logger.error(f'Fatal error: {e}', exc_info=True)
            raise
        finally:
            if self.observer:
                self.observer.stop()
                self.observer.join()
            self.running = False
            self.logger.info(f'{self.__class__.__name__} stopped')


def main():
    """Main entry point for running File System Watcher standalone."""
    import sys
    import time
    
    # Default vault path
    vault_path = Path(__file__).parent.parent
    
    # Allow override from command line
    if len(sys.argv) > 1:
        vault_path = Path(sys.argv[1])
    
    print(f"📁 File System Watcher starting...")
    print(f"Drop folder: {vault_path / 'Inbox'}")
    print(f"Press Ctrl+C to stop\n")
    
    watcher = FileSystemWatcher(str(vault_path), check_interval=5)
    
    try:
        watcher.run()
    except KeyboardInterrupt:
        print("\n👋 File System Watcher stopped")


if __name__ == '__main__':
    main()
