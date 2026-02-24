#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Quick test script to verify Bronze Tier functionality.

Tests:
1. FileSystemWatcher can detect and process files
2. Orchestrator can update dashboard
3. Action files are created correctly
"""

import sys
import time
import os
from pathlib import Path

# Fix Windows console encoding for Unicode
if sys.platform == 'win32':
    os.system('chcp 65001 >nul')

# Add project root to path
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))
sys.path.insert(0, str(project_root / 'watchers'))

from watchers.filesystem_watcher import FileSystemWatcher, FileDropItem
from orchestrator import Orchestrator


def test_filesystem_watcher():
    """Test the filesystem watcher."""
    print("[TEST] Testing FileSystemWatcher...")
    
    vault_path = project_root / 'AI_Employee_Vault'
    watch_folder = project_root / 'drop_folder'
    
    # Create watcher
    watcher = FileSystemWatcher(
        vault_path=str(vault_path),
        watch_folder=str(watch_folder),
        check_interval=1
    )
    
    # Check for updates
    items = watcher.check_for_updates()
    print(f"   Found {len(items)} item(s)")
    
    for item in items:
        print(f"   - {item.name} ({watcher._format_size(item.size)})")
        action_path = watcher.create_action_file(item)
        print(f"   -> Created: {action_path.name}")
    
    # Save state
    watcher._save_state()
    
    return len(items) > 0


def test_orchestrator():
    """Test the orchestrator dashboard update."""
    print("\n[TEST] Testing Orchestrator...")

    vault_path = project_root / 'AI_Employee_Vault'

    # Create orchestrator
    orchestrator = Orchestrator(
        vault_path=str(vault_path),
        update_interval=30,
        enable_qwen=False
    )
    
    # Update dashboard
    orchestrator.update_dashboard()
    
    # Check counts
    needs_action_count = orchestrator.count_files(orchestrator.needs_action)
    pending_approval_count = orchestrator.count_files(orchestrator.pending_approval)
    
    print(f"   Needs Action: {needs_action_count}")
    print(f"   Pending Approval: {pending_approval_count}")
    
    return True


def test_vault_structure():
    """Test that vault structure exists."""
    print("\n[TEST] Testing Vault Structure...")
    
    vault_path = project_root / 'AI_Employee_Vault'
    required_folders = [
        'Inbox', 'Needs_Action', 'Done', 'Plans',
        'Pending_Approval', 'Approved', 'Rejected',
        'Logs', 'Accounting', 'Briefings', 'Invoices'
    ]
    
    required_files = [
        'Dashboard.md',
        'Company_Handbook.md',
        'Business_Goals.md'
    ]
    
    all_good = True
    
    for folder in required_folders:
        folder_path = vault_path / folder
        if folder_path.exists() and folder_path.is_dir():
            print(f"   [OK] /{folder}")
        else:
            print(f"   [FAIL] /{folder} MISSING")
            all_good = False
    
    for file in required_files:
        file_path = vault_path / file
        if file_path.exists():
            print(f"   [OK] {file}")
        else:
            print(f"   [FAIL] {file} MISSING")
            all_good = False
    
    return all_good


def main():
    """Run all tests."""
    print("=" * 60)
    print("BRONZE TIER VERIFICATION")
    print("=" * 60)
    
    results = {
        'Vault Structure': test_vault_structure(),
        'FileSystemWatcher': test_filesystem_watcher(),
        'Orchestrator': test_orchestrator()
    }
    
    print("\n" + "=" * 60)
    print("RESULTS")
    print("=" * 60)
    
    all_passed = True
    for test_name, passed in results.items():
        status = "PASS" if passed else "FAIL"
        print(f"   {test_name}: {status}")
        if not passed:
            all_passed = False
    
    print("\n" + "=" * 60)
    if all_passed:
        print("ALL TESTS PASSED - Bronze Tier Complete!")
    else:
        print("SOME TESTS FAILED - Review above")
    print("=" * 60)
    
    return 0 if all_passed else 1


if __name__ == '__main__':
    exit(main())
