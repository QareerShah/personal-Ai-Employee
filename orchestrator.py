#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Orchestrator - Master process for the AI Employee system.

The Orchestrator:
1. Monitors the Needs_Action folder for pending items
2. Triggers Qwen Code to process pending items
3. Updates the Dashboard.md with current status
4. Manages the approval workflow
5. Moves completed tasks to Done folder

Usage:
    python orchestrator.py --vault /path/to/vault

Args:
    --vault: Path to Obsidian vault (required)
    --interval: Dashboard update interval in seconds (default: 30)
    --qwen: Enable Qwen Code integration (default: False)
"""

import argparse
import subprocess
import json
from pathlib import Path
from datetime import datetime
from typing import Dict, List, Any, Optional
import logging


class Orchestrator:
    """
    Main orchestration process for the AI Employee system.

    Coordinates between watchers, Qwen Code, and the vault.
    """

    def __init__(self, vault_path: str, update_interval: int = 30, enable_qwen: bool = False):
        """
        Initialize the orchestrator.

        Args:
            vault_path: Path to the Obsidian vault
            update_interval: Seconds between dashboard updates (default: 30)
            enable_qwen: Whether to trigger Qwen Code processing (default: False)
        """
        self.vault_path = Path(vault_path)
        self.update_interval = update_interval
        self.enable_qwen = enable_qwen
        
        # Vault folders
        self.inbox = self.vault_path / 'Inbox'
        self.needs_action = self.vault_path / 'Needs_Action'
        self.plans = self.vault_path / 'Plans'
        self.pending_approval = self.vault_path / 'Pending_Approval'
        self.approved = self.vault_path / 'Approved'
        self.rejected = self.vault_path / 'Rejected'
        self.done = self.vault_path / 'Done'
        self.logs = self.vault_path / 'Logs'
        self.accounting = self.vault_path / 'Accounting'
        
        # Key files
        self.dashboard = self.vault_path / 'Dashboard.md'
        self.handbook = self.vault_path / 'Company_Handbook.md'
        self.business_goals = self.vault_path / 'Business_Goals.md'
        
        # Ensure all folders exist
        for folder in [self.inbox, self.needs_action, self.plans, 
                       self.pending_approval, self.approved, self.rejected,
                       self.done, self.logs, self.accounting]:
            folder.mkdir(parents=True, exist_ok=True)
        
        # Setup logging
        self.logger = self._setup_logging()
        
        # Statistics
        self.stats = {
            'tasks_processed': 0,
            'approvals_pending': 0,
            'approvals_completed': 0,
            'errors': 0
        }

    def _setup_logging(self) -> logging.Logger:
        """Setup logging to file and console."""
        logger = logging.getLogger('Orchestrator')
        logger.setLevel(logging.INFO)
        
        formatter = logging.Formatter(
            '%(asctime)s - %(name)s - %(levelname)s - %(message)s',
            datefmt='%Y-%m-%d %H:%M:%S'
        )
        
        # File handler
        log_file = self.logs / f'{datetime.now().strftime("%Y-%m-%d")}_orchestrator.log'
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

    def count_files(self, folder: Path) -> int:
        """Count .md files in a folder."""
        if not folder.exists():
            return 0
        return len([f for f in folder.iterdir() if f.suffix == '.md' and not f.name.startswith('.')])

    def get_pending_items(self) -> List[Path]:
        """Get list of pending action files."""
        if not self.needs_action.exists():
            return []
        return sorted([f for f in self.needs_action.iterdir() 
                      if f.suffix == '.md' and not f.name.startswith('.')])

    def get_approval_items(self) -> List[Path]:
        """Get list of items pending approval."""
        if not self.pending_approval.exists():
            return []
        return sorted([f for f in self.pending_approval.iterdir() 
                      if f.suffix == '.md' and not f.name.startswith('.')])

    def get_approved_items(self) -> List[Path]:
        """Get list of approved items ready for action."""
        if not self.approved.exists():
            return []
        return sorted([f for f in self.approved.iterdir() 
                      if f.suffix == '.md' and not f.name.startswith('.')])

    def update_dashboard(self):
        """Update the Dashboard.md with current status."""
        self.logger.debug('Updating dashboard...')
        
        # Count items in each folder
        inbox_count = self.count_files(self.inbox)
        needs_action_count = self.count_files(self.needs_action)
        pending_approval_count = self.count_files(self.pending_approval)
        approved_count = self.count_files(self.approved)
        done_today = self._count_done_today()
        done_week = self._count_done_this_week()
        
        # Get recent completed tasks
        recent_tasks = self._get_recent_completed_tasks(5)
        
        # Get pending items list
        pending_items = self._get_pending_items_summary()
        approval_items = self._get_approval_items_summary()
        
        # Generate timestamp
        now = datetime.now()
        timestamp = now.isoformat()
        today_str = now.strftime('%Y-%m-%d')
        
        # Build dashboard content
        content = f'''---
last_updated: {timestamp}
status: active
---

# 🎯 AI Employee Dashboard

## Quick Status

| Metric | Value | Status |
|--------|-------|--------|
| Pending Tasks | {needs_action_count} | {"⚠️ Action Needed" if needs_action_count > 0 else "✅ Clear"} |
| Awaiting Approval | {pending_approval_count} | {"⏳ Waiting" if pending_approval_count > 0 else "✅ Clear"} |
| Tasks Completed Today | {done_today} | {"✅ Active" if done_today > 0 else "-"} |
| Tasks Completed This Week | {done_week} | - |

---

## 📥 Inbox Summary

{self._format_inbox_summary(inbox_count)}

---

## 🚨 Needs Action

{pending_items if pending_items else "*No items requiring immediate attention*"}

---

## ⏳ Pending Approvals

{approval_items if approval_items else "*No items awaiting approval*"}

---

## 💰 Financial Snapshot

| Period | Revenue | Expenses | Net |
|--------|---------|----------|-----|
| This Week | $0 | $0 | $0 |
| This Month | $0 | $0 | $0 |

*Financial tracking not yet configured*

---

## 📋 Active Projects

*No active projects*

---

## ✅ Recent Completed Tasks

{recent_tasks if recent_tasks else "*No completed tasks yet*"}

---

## 📝 Today's Log

```
[{today_str}] Dashboard updated - {needs_action_count} pending, {pending_approval_count} awaiting approval
```

---

## 🔧 System Status

| Component | Status | Last Check |
|-----------|--------|------------|
| File Watcher | ⏸️ Not Started | {timestamp} |
| Orchestrator | ✅ Running | {timestamp} |
| Qwen Integration | {"🔌 Enabled" if self.enable_qwen else "⏸️ Disabled"} | - |

---

*Generated by Personal AI Employee v0.1 (Bronze Tier)*
'''

        # Write dashboard (with UTF-8 encoding for Unicode support)
        self.dashboard.write_text(content, encoding='utf-8')
        self.logger.info(f'Dashboard updated: {needs_action_count} pending, {pending_approval_count} approvals')

    def _count_done_today(self) -> int:
        """Count tasks completed today."""
        today = datetime.now().strftime('%Y-%m-%d')
        if not self.done.exists():
            return 0
        
        count = 0
        for f in self.done.iterdir():
            if f.suffix == '.md' and today in f.name:
                count += 1
        return count

    def _count_done_this_week(self) -> int:
        """Count tasks completed this week."""
        if not self.done.exists():
            return 0
        return len([f for f in self.done.iterdir() if f.suffix == '.md' and not f.name.startswith('.')])

    def _get_recent_completed_tasks(self, limit: int = 5) -> str:
        """Get summary of recently completed tasks."""
        if not self.done.exists():
            return ''
        
        files = sorted(
            [f for f in self.done.iterdir() if f.suffix == '.md' and not f.name.startswith('.')],
            key=lambda x: x.stat().st_mtime,
            reverse=True
        )[:limit]
        
        if not files:
            return ''
        
        lines = []
        for f in files:
            mtime = datetime.fromtimestamp(f.stat().st_mtime).strftime('%Y-%m-%d %H:%M')
            lines.append(f'- [{mtime}] {f.stem}')
        
        return '\n'.join(lines)

    def _get_pending_items_summary(self) -> str:
        """Get formatted summary of pending items."""
        items = self.get_pending_items()
        if not items:
            return ''
        
        lines = []
        for item in items[:10]:  # Limit to 10 items
            try:
                content = item.read_text()
                # Extract priority from frontmatter
                priority = 'normal'
                if 'priority: critical' in content:
                    priority = '🔴 critical'
                elif 'priority: high' in content:
                    priority = '🟠 high'
                elif 'priority: normal' in content:
                    priority = '🟢 normal'
                
                # Extract type
                item_type = 'unknown'
                if 'type: file_drop' in content:
                    item_type = 'file'
                elif 'type: email' in content:
                    item_type = 'email'
                elif 'type: whatsapp' in content:
                    item_type = 'whatsapp'
                
                lines.append(f'- [{priority}] `{item.name}` ({item_type})')
            except Exception as e:
                self.logger.error(f'Error reading pending item {item}: {e}')
        
        if len(items) > 10:
            lines.append(f'- ... and {len(items) - 10} more')
        
        return '\n'.join(lines)

    def _get_approval_items_summary(self) -> str:
        """Get formatted summary of approval items."""
        items = self.get_approval_items()
        if not items:
            return ''
        
        lines = []
        for item in items[:10]:
            lines.append(f'- `{item.name}`')
        
        if len(items) > 10:
            lines.append(f'- ... and {len(items) - 10} more')
        
        return '\n'.join(lines)

    def _format_inbox_summary(self, count: int) -> str:
        """Format inbox summary."""
        if count == 0:
            return '*No new items*'
        return f'{count} item(s) in inbox awaiting processing'

    def trigger_qwen_processing(self):
        """
        Trigger Qwen Code to process pending items.

        This is a placeholder that logs what would happen.
        In a real implementation, this would call Qwen Code API.
        """
        if not self.enable_qwen:
            return

        pending = self.get_pending_items()
        if not pending:
            self.logger.debug('No pending items for Qwen processing')
            return

        self.logger.info(f'Triggering Qwen Code to process {len(pending)} item(s)')

        # In a real implementation, this would:
        # 1. Build a prompt with the pending items
        # 2. Call Qwen Code API
        # 3. Process the response
        # 4. Create Plan.md files as needed

        # For now, we just log that we would do this
        for item in pending:
            self.logger.info(f'  Would process: {item.name}')

    def process_approvals(self):
        """
        Process approved items and move to Done.
        
        In a real implementation, this would:
        1. Read approved items
        2. Execute the approved actions via MCP
        3. Log the results
        4. Move to Done folder
        """
        approved = self.get_approved_items()
        if not approved:
            return
        
        self.logger.info(f'Processing {len(approved)} approved item(s)')
        
        for item in approved:
            try:
                # Log the action
                self._log_action(item, 'approved')
                
                # Move to Done
                dest = self.done / f'{datetime.now().strftime("%Y%m%d_%H%M%S")}_{item.name}'
                item.rename(dest)
                
                self.stats['approvals_completed'] += 1
                self.logger.info(f'Processed approval: {item.name}')
                
            except Exception as e:
                self.logger.error(f'Error processing approval {item}: {e}')
                self.stats['errors'] += 1

    def _log_action(self, item: Path, action_type: str):
        """Log an action to the logs folder."""
        log_entry = {
            'timestamp': datetime.now().isoformat(),
            'action_type': action_type,
            'item': item.name,
            'actor': 'orchestrator'
        }
        
        log_file = self.logs / f'{datetime.now().strftime("%Y-%m-%d")}.json'
        
        # Append to log file
        logs = []
        if log_file.exists():
            try:
                logs = json.loads(log_file.read_text())
            except:
                logs = []
        
        logs.append(log_entry)
        log_file.write_text(json.dumps(logs, indent=2))

    def run(self):
        """Main run loop."""
        self.logger.info('Starting Orchestrator')
        self.logger.info(f'Vault path: {self.vault_path}')
        self.logger.info(f'Qwen integration: {"enabled" if self.enable_qwen else "disabled"}')

        try:
            while True:
                # Update dashboard
                self.update_dashboard()

                # Trigger Qwen processing if enabled
                if self.enable_qwen:
                    self.trigger_qwen_processing()

                # Process any approved items
                self.process_approvals()

                # Wait for next cycle
                import time
                time.sleep(self.update_interval)

        except KeyboardInterrupt:
            self.logger.info('Orchestrator stopped by user')
        except Exception as e:
            self.logger.error(f'Fatal error: {e}')
            raise


def main():
    """Main entry point."""
    parser = argparse.ArgumentParser(
        description='Orchestrate AI Employee operations'
    )
    parser.add_argument(
        '--vault', '-v',
        required=True,
        help='Path to Obsidian vault'
    )
    parser.add_argument(
        '--interval', '-i',
        type=int,
        default=30,
        help='Dashboard update interval in seconds (default: 30)'
    )
    parser.add_argument(
        '--qwen', '-q',
        action='store_true',
        help='Enable Qwen Code integration'
    )

    args = parser.parse_args()

    vault_path = Path(args.vault)
    if not vault_path.exists():
        print(f'Error: Vault path does not exist: {vault_path}')
        return 1

    orchestrator = Orchestrator(
        vault_path=str(vault_path),
        update_interval=args.interval,
        enable_qwen=args.qwen
    )

    print(f'🤖 Orchestrator starting...')
    print(f'   Vault: {vault_path}')
    print(f'   Update Interval: {args.interval}s')
    print(f'   Qwen Integration: {"Enabled" if args.qwen else "Disabled"}')
    print(f'\nPress Ctrl+C to stop.\n')

    orchestrator.run()

    return 0


if __name__ == '__main__':
    exit(main())
