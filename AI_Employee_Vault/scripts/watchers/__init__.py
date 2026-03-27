# AI Employee Watchers Package
"""
Watcher modules for AI Employee system.

This package contains watcher scripts that monitor various sources
and create action files for Qwen Code to process.

Available Watchers:
- filesystem_watcher: Monitors drop folder for new files
- gmail_watcher: Monitors Gmail for new emails
"""

from .base_watcher import BaseWatcher, create_markdown_content

__all__ = ['BaseWatcher', 'create_markdown_content']
