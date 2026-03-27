"""
Orchestrator Module

Main orchestration script for the AI Employee system.
Manages watcher processes, triggers Qwen Code for processing,
and updates the dashboard.

Usage:
    python orchestrator.py              # Run in foreground
    python orchestrator.py --status     # Check system status
    python orchestrator.py --process    # Process Needs_Action once
"""

import os
import sys
import json
import time
import signal
import logging
import subprocess
import argparse
from pathlib import Path
from datetime import datetime
from typing import List, Dict, Optional

# Add scripts directory to path
sys.path.insert(0, str(Path(__file__).parent))

from watchers.base_watcher import create_markdown_content

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler(),
        logging.FileHandler('orchestrator.log', encoding='utf-8')
    ]
)
logger = logging.getLogger('orchestrator')


class Orchestrator:
    """
    Main orchestrator for the AI Employee system.
    Coordinates watchers, Qwen Code processing, and dashboard updates.
    """
    
    def __init__(self, vault_path: str):
        """
        Initialize orchestrator.
        
        Args:
            vault_path: Path to Obsidian vault
        """
        self.vault_path = Path(vault_path)
        self.needs_action = self.vault_path / 'Needs_Action'
        self.done = self.vault_path / 'Done'
        self.plans = self.vault_path / 'Plans'
        self.logs = self.vault_path / 'Logs'
        self.dashboard = self.vault_path / 'Dashboard.md'
        
        # Ensure directories exist
        for directory in [self.needs_action, self.done, self.plans, self.logs]:
            directory.mkdir(parents=True, exist_ok=True)
        
        # Process state
        self.running = False
        self.watchers = {}
        self.processed_count = 0
        
        logger.info(f'Orchestrator initialized for vault: {self.vault_path}')
    
    def start_watchers(self, watchers: List[str] = None):
        """
        Start watcher processes.
        
        Args:
            watchers: List of watcher names to start (default: all)
        """
        if watchers is None:
            watchers = ['filesystem']  # Default to filesystem for Bronze tier
        
        for watcher_name in watchers:
            try:
                watcher_script = Path(__file__).parent / 'watchers' / f'{watcher_name}_watcher.py'
                
                if not watcher_script.exists():
                    logger.warning(f'Watcher script not found: {watcher_script}')
                    continue
                
                # Start watcher as subprocess
                process = subprocess.Popen(
                    [sys.executable, str(watcher_script), str(self.vault_path)],
                    stdout=subprocess.PIPE,
                    stderr=subprocess.PIPE
                )
                
                self.watchers[watcher_name] = process
                logger.info(f'Started watcher: {watcher_name} (PID: {process.pid})')
                
            except Exception as e:
                logger.error(f'Failed to start watcher {watcher_name}: {e}')
    
    def stop_watchers(self):
        """Stop all watcher processes."""
        for name, process in self.watchers.items():
            try:
                process.terminate()
                process.wait(timeout=5)
                logger.info(f'Stopped watcher: {name}')
            except Exception as e:
                logger.error(f'Error stopping watcher {name}: {e}')
                process.kill()
        
        self.watchers.clear()
    
    def check_watchers_health(self) -> Dict[str, bool]:
        """
        Check health of watcher processes.
        
        Returns:
            Dictionary of watcher name -> is_healthy
        """
        health = {}
        for name, process in self.watchers.items():
            health[name] = process.poll() is None
        return health
    
    def process_needs_action(self):
        """
        Process all files in Needs_Action folder using Qwen Code.
        This is a Bronze tier simplified version.
        """
        try:
            # Get all markdown files
            action_files = list(self.needs_action.glob('*.md'))
            
            if not action_files:
                logger.debug('No action files to process')
                return
            
            logger.info(f'Found {len(action_files)} action files to process')
            
            # Create a batch processing prompt for Qwen Code
            for action_file in action_files:
                self._process_single_file(action_file)
            
            # Update dashboard
            self.update_dashboard()
            
        except Exception as e:
            logger.error(f'Error processing Needs_Action: {e}')
    
    def _process_single_file(self, filepath: Path):
        """
        Process a single action file.
        
        Args:
            filepath: Path to action file
        """
        try:
            logger.info(f'Processing: {filepath.name}')
            
            # Read the action file
            content = filepath.read_text(encoding='utf-8')
            
            # Create a log entry
            log_entry = {
                'timestamp': datetime.now().isoformat(),
                'file': filepath.name,
                'action': 'processed',
                'status': 'pending_qwen'
            }
            
            # Write to log
            self._write_log(log_entry)
            
            # For Bronze tier: Mark as ready for Qwen Code processing
            # In production, this would call Qwen Code API or CLI
            logger.info(f'File ready for Qwen Code: {filepath.name}')
            
            # Create plan file
            self._create_plan(filepath)
            
            # Move to Done (for Bronze tier demo)
            # In higher tiers, Qwen Code would process first
            dest = self.done / filepath.name
            filepath.rename(dest)
            
            self.processed_count += 1
            logger.info(f'Processed: {filepath.name} -> {dest.name}')
            
        except Exception as e:
            logger.error(f'Error processing file {filepath}: {e}')
            self._write_log({
                'timestamp': datetime.now().isoformat(),
                'file': filepath.name,
                'action': 'process',
                'status': 'error',
                'error': str(e)
            })
    
    def _create_plan(self, action_file: Path):
        """
        Create a plan file for the action.
        
        Args:
            action_file: Path to action file
        """
        try:
            # Read action file frontmatter
            content = action_file.read_text(encoding='utf-8')
            
            # Extract type from frontmatter (simplified)
            action_type = 'unknown'
            for line in content.split('\n'):
                if line.startswith('type:'):
                    action_type = line.split(':')[1].strip()
                    break
            
            # Create plan
            plan_content = f"""---
created: {datetime.now().isoformat()}
status: completed
action_type: {action_type}
source_file: {action_file.name}
---

# Action Plan

## Source
{action_file.name}

## Status
✅ Processed (Bronze Tier - Simplified)

## Next Steps
- Review processed action in /Done folder
- Implement full Qwen Code integration for Silver tier

---
*Generated by Orchestrator v0.1 (Bronze Tier)*
"""
            
            plan_filename = f"PLAN_{action_file.stem}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.md"
            plan_path = self.plans / plan_filename
            plan_path.write_text(plan_content, encoding='utf-8')
            
        except Exception as e:
            logger.error(f'Error creating plan: {e}')
    
    def _write_log(self, entry: Dict):
        """
        Write log entry.
        
        Args:
            entry: Log entry dictionary
        """
        try:
            log_file = self.logs / f"{datetime.now().strftime('%Y-%m-%d')}.json"
            
            logs = []
            if log_file.exists():
                try:
                    logs = json.loads(log_file.read_text(encoding='utf-8'))
                except:
                    logs = []
            
            logs.append(entry)
            log_file.write_text(json.dumps(logs, indent=2), encoding='utf-8')
            
        except Exception as e:
            logger.error(f'Error writing log: {e}')
    
    def update_dashboard(self):
        """Update the dashboard with current status."""
        try:
            # Count items
            needs_action_count = len(list(self.needs_action.glob('*.md')))
            done_today = len([f for f in self.done.glob('*.md') 
                            if datetime.fromtimestamp(f.stat().st_mtime).date() == datetime.now().date()])
            
            # Check watcher health
            watcher_health = self.check_watchers_health()
            watcher_status = ''
            for name, healthy in watcher_health.items():
                icon = '✅' if healthy else '❌'
                watcher_status += f'| {name.title()} Watcher | {icon} {"Running" if healthy else "Stopped"} | - |\n'
            
            if not watcher_status:
                watcher_status = '| File Watcher | ⏳ Not Started | - |\n'
            
            # Read current dashboard
            if self.dashboard.exists():
                content = self.dashboard.read_text(encoding='utf-8')
                
                # Update stats section (simplified)
                content = content.replace(
                    '| Pending Tasks | 0 | ✅ Clear |',
                    f'| Pending Tasks | {needs_action_count} | {"✅ Clear" if needs_action_count == 0 else "⚠️ " + str(needs_action_count) + " pending"} |'
                )
                
                # Update system status
                lines = content.split('\n')
                new_lines = []
                in_watcher_section = False
                
                for line in lines:
                    if '| Component | Status |' in line:
                        in_watcher_section = True
                        new_lines.append(line)
                    elif in_watcher_section and line.startswith('|---') :
                        new_lines.append(line)
                        new_lines.append(watcher_status.rstrip())
                        in_watcher_section = False
                    elif in_watcher_section and line.startswith('|'):
                        continue  # Skip old watcher status lines
                    elif in_watcher_section and line == '':
                        in_watcher_section = False
                        new_lines.append(line)
                    else:
                        new_lines.append(line)
                
                content = '\n'.join(new_lines)
                
            else:
                # Create new dashboard
                content = f"""---
last_updated: {datetime.now().isoformat()}
status: active
---

# 🎯 AI Employee Dashboard

## 📊 Quick Stats

| Metric | Value | Status |
|--------|-------|--------|
| Pending Tasks | {needs_action_count} | {"✅ Clear" if needs_action_count == 0 else "⚠️ " + str(needs_action_count) + " pending"} |
| Processed Today | {done_today} | ✅ |
| System Status | Running | ✅ |

## 🔧 System Status

| Component | Status | Last Check |
|-----------|--------|------------|
{watcher_status}
---
*Generated by Orchestrator v0.1*
"""
            
            self.dashboard.write_text(content, encoding='utf-8')
            logger.info('Dashboard updated')
            
        except Exception as e:
            logger.error(f'Error updating dashboard: {e}')
    
    def run(self, check_interval: int = 30):
        """
        Main run loop.
        
        Args:
            check_interval: Seconds between processing cycles
        """
        self.running = True
        logger.info('Starting orchestrator main loop')
        
        try:
            # Start watchers
            self.start_watchers()
            
            # Initial dashboard update
            self.update_dashboard()
            
            # Main loop
            while self.running:
                # Process needs action
                self.process_needs_action()
                
                # Update dashboard
                self.update_dashboard()
                
                # Wait
                time.sleep(check_interval)
                
        except KeyboardInterrupt:
            logger.info('Orchestrator stopped by user')
        except Exception as e:
            logger.error(f'Fatal error in orchestrator: {e}', exc_info=True)
            raise
        finally:
            self.stop_watchers()
            self.running = False
            logger.info('Orchestrator stopped')
    
    def stop(self):
        """Signal orchestrator to stop."""
        self.running = False


def get_status(vault_path: Path) -> str:
    """
    Get system status summary.
    
    Args:
        vault_path: Path to vault
        
    Returns:
        Status string
    """
    status = []
    status.append('📊 AI Employee System Status')
    status.append('=' * 40)
    
    # Check vault
    if vault_path.exists():
        status.append(f'✅ Vault: {vault_path}')
    else:
        status.append(f'❌ Vault not found: {vault_path}')
        return '\n'.join(status)
    
    # Count files
    needs_action = len(list((vault_path / 'Needs_Action').glob('*.md')))
    done = len(list((vault_path / 'Done').glob('*.md')))
    plans = len(list((vault_path / 'Plans').glob('*.md')))
    
    status.append(f'📥 Needs Action: {needs_action}')
    status.append(f'✅ Done: {done}')
    status.append(f'📋 Plans: {plans}')
    
    # Check scripts
    scripts_dir = vault_path / 'scripts'
    if scripts_dir.exists():
        status.append(f'✅ Scripts directory exists')
        
        watchers_dir = scripts_dir / 'watchers'
        if watchers_dir.exists():
            watcher_files = list(watchers_dir.glob('*_watcher.py'))
            status.append(f'✅ {len(watcher_files)} watcher scripts found')
            for wf in watcher_files:
                status.append(f'   - {wf.name}')
    
    return '\n'.join(status)


def main():
    """Main entry point."""
    parser = argparse.ArgumentParser(description='AI Employee Orchestrator')
    parser.add_argument('vault_path', nargs='?', default=None, help='Path to Obsidian vault')
    parser.add_argument('--status', action='store_true', help='Show system status')
    parser.add_argument('--process', action='store_true', help='Process Needs_Action once')
    parser.add_argument('--interval', type=int, default=30, help='Check interval in seconds')
    
    args = parser.parse_args()
    
    # Determine vault path
    if args.vault_path:
        vault_path = Path(args.vault_path)
    else:
        vault_path = Path(__file__).parent
    
    # Handle status command
    if args.status:
        print(get_status(vault_path))
        return
    
    # Handle process command
    if args.process:
        orchestrator = Orchestrator(str(vault_path))
        orchestrator.process_needs_action()
        orchestrator.update_dashboard()
        print('Processing complete')
        return
    
    # Run orchestrator
    print(f'🤖 AI Employee Orchestrator starting...')
    print(f'Vault: {vault_path}')
    print(f'Press Ctrl+C to stop\n')
    
    orchestrator = Orchestrator(str(vault_path))
    
    try:
        orchestrator.run(check_interval=args.interval)
    except KeyboardInterrupt:
        print('\n👋 Orchestrator stopped')


if __name__ == '__main__':
    main()
